# C2-B2A2 Implementation Source Excerpts


## modules/voice/backend/tts_engine.py :: imports + backend_paths resolver
- line range: 18-35
- sha256: 0247334ef89dc043f8a84cfd3ff6cdaf0a5495ae9dafa652dd913a5698f3fe47
- bytes: 33967

```python
18: from config import (
19:     PIPER_DIR, OUTPUT_DIR, PIPER_SAMPLE_RATE, CROSS_FADE_MS, CUSTOM_DICT_DIR,
20:     FFMPEG_EXECUTABLE, FFPROBE_EXECUTABLE, setup_hf_env,
21: )
22: from backend_paths import TaskPathError, resolve_task_dir, resolve_task_file
23: 
24: 
25: AudioSegment.converter = str(FFMPEG_EXECUTABLE)
26: AudioSegment.ffprobe = str(FFPROBE_EXECUTABLE)
27: os.environ["PATH"] = os.pathsep.join([str(Path(AudioSegment.converter).parent), str(Path(AudioSegment.ffprobe).parent), os.environ.get("PATH", "")])
28: 
29: 
30: _NORMALIZER_CACHE = {}
31: 
32: def invalidate_normalizer_cache() -> None:
33:     """Force the next normalized request to load the current custom dictionaries."""
34:     _NORMALIZER_CACHE.clear()
35: 
```

## modules/voice/backend/tts_engine.py :: TaskManager validation + manifest containment + restore
- line range: 646-730
- sha256: 0247334ef89dc043f8a84cfd3ff6cdaf0a5495ae9dafa652dd913a5698f3fe47
- bytes: 33967

```python
646: 
647: 
648: class TaskManager:
649:     def __init__(self):
650:         self._tasks: dict[str, dict] = {}
651:         self._lock = asyncio.Lock()
652: 
653:     def _validate_task_id(self, task_id: str) -> str:
654:         # Reuse backend_paths contract (^[0-9a-f]{12}$ + canonical containment).
655:         # Resolve is pure (no mkdir/write); only proves task dir is inside OUTPUT_DIR.
656:         resolve_task_dir(OUTPUT_DIR, task_id)
657:         return task_id
658: 
659:     def _manifest_path(self, task_id: str) -> Path:
660:         task_id = self._validate_task_id(task_id)
661:         return resolve_task_file(OUTPUT_DIR, task_id, "tts_task_manifest.json")
662: 
663:     def _task_dir_path(self, task_id: str) -> Path:
664:         return resolve_task_dir(OUTPUT_DIR, self._validate_task_id(task_id))
665: 
666:     def _persist_unlocked(self, task_id: str) -> None:
667:         task_id = self._validate_task_id(task_id)
668:         task = self._tasks.get(task_id)
669:         if not task:
670:             return
671:         path = self._manifest_path(task_id)
672:         path.parent.mkdir(parents=True, exist_ok=True)
673:         temp = path.with_suffix(".tmp")
674:         temp.write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
675:         os.replace(temp, path)
676: 
677:     def _restore_unlocked(self, task_id: str) -> Optional[dict]:
678:         task_id = self._validate_task_id(task_id)
679:         path = self._manifest_path(task_id)
680:         if not path.exists():
681:             return None
682:         try:
683:             task = json.loads(path.read_text(encoding="utf-8"))
684:         except (OSError, ValueError):
685:             return None
686:         schema_version = int(task.get("schema_version", 1) or 1)
687:         for chunk in task.get("chunks", []):
688:             # Version 1 segment WAVs included pause_after.  Preserve that fact
689:             # so old tasks can Resume/merge without adding silence twice.
690:             if "pause_baked_in" not in chunk:
691:                 chunk["pause_baked_in"] = schema_version < 2
692:             if "speech_duration" not in chunk:
693:                 duration = float(chunk.get("duration", 0) or 0)
694:                 baked_pause = float(chunk.get("pause_after", 0) or 0) if chunk["pause_baked_in"] else 0.0
695:                 chunk["speech_duration"] = max(0.0, round(duration - baked_pause, 3))
696:             if chunk.get("status") in ("processing", "generating"):
697:                 chunk["status"] = "pending"
698:             audio_path = chunk.get("audio_path") or ""
699:             filename = audio_path.split("?path=")[-1].replace("\\", "/").split("/")[-1] if audio_path else ""
700:             wav = None
701:             if filename:
702:                 try:
703:                     wav = resolve_task_file(OUTPUT_DIR, task_id, filename)
704:                 except TaskPathError:
705:                     wav = None
706:             if chunk.get("status") == "done" and (not wav or not wav.exists() or wav.stat().st_size == 0):
707:                 chunk.update(status="pending", audio_path=None, duration=0, error="File WAV bị thiếu; cần Resume")
708:         if task.get("status") in ("processing", "pending"):
709:             task.update(status="paused", stage="paused_after_restart")
710:         self._tasks[task_id] = task
711:         self._persist_unlocked(task_id)
712:         return task
713: 
714:     async def create(self, text: str, voice_mode: str, voice_id: str, output_format: str = "mp3", normalize: bool = False, clean: bool = False, normalize_audio: bool = True, speed: float = 1.0, pitch: float = 0.0, volume: float = 0.0, split_segments: bool = True, split_mode: str = "default", planned_segments: list[dict] | None = None) -> str:
715:         task_id = uuid.uuid4().hex[:12]
716:         # Chunking is mode-dependent and is performed once by _run_generation.
717:         chunks = []
718:         async with self._lock:
719:             self._tasks[task_id] = {
720:                 "schema_version": 2, "created_at": time.time(),
721:                 "task_id": task_id, "text": text, "voice_mode": voice_mode,
722:                 "voice_id": voice_id, "output_format": output_format,
723:                 "normalize": normalize, "clean": clean, "normalize_audio": normalize_audio,
724:                 "speed": speed, "pitch": pitch, "volume": volume,
725:                 "split_segments": split_segments, "split_mode": split_mode,
726:                 "planned_segments": planned_segments or [],
727:                 "chunks": chunks, "status": "pending", "progress": 0,
728:                 "stage": "queued", "audio_url": None, "duration": None, "error": None,
729:             }
730:             self._persist_unlocked(task_id)
```

## modules/voice/backend/tts_engine.py :: TaskManager public mutators with validation
- line range: 731-805
- sha256: 0247334ef89dc043f8a84cfd3ff6cdaf0a5495ae9dafa652dd913a5698f3fe47
- bytes: 33967

```python
731:         return task_id
732: 
733:     async def update(self, task_id: str, **kwargs):
734:         task_id = self._validate_task_id(task_id)
735:         async with self._lock:
736:             if task_id in self._tasks:
737:                 self._tasks[task_id].update(kwargs)
738:                 self._persist_unlocked(task_id)
739: 
740:     async def get(self, task_id: str) -> Optional[dict]:
741:         task_id = self._validate_task_id(task_id)
742:         async with self._lock:
743:             task = self._tasks.get(task_id)
744:             return task if task is not None else self._restore_unlocked(task_id)
745: 
746:     async def update_chunk(self, task_id: str, chunk_index: int, **kwargs):
747:         task_id = self._validate_task_id(task_id)
748:         async with self._lock:
749:             task = self._tasks.get(task_id)
750:             if task and chunk_index < len(task["chunks"]):
751:                 task["chunks"][chunk_index].update(kwargs)
752:                 self._persist_unlocked(task_id)
753: 
754:     async def set_chunk_audio(self, task_id: str, chunk_index: int, audio_path: str, duration: float = 0):
755:         task_id = self._validate_task_id(task_id)
756:         async with self._lock:
757:             task = self._tasks.get(task_id)
758:             if task and chunk_index < len(task["chunks"]):
759:                 task["chunks"][chunk_index]["audio_path"] = audio_path
760:                 task["chunks"][chunk_index]["duration"] = duration
761:                 task["chunks"][chunk_index]["status"] = "done"
762:                 self._persist_unlocked(task_id)
763: 
764:     async def set_chunk_audio_with_quality(self, task_id: str, chunk_index: int, audio_path: str, duration: float, quality: dict):
765:         task_id = self._validate_task_id(task_id)
766:         async with self._lock:
767:             task = self._tasks.get(task_id)
768:             if task and chunk_index < len(task["chunks"]):
769:                 chunk = task["chunks"][chunk_index]
770:                 chunk["audio_path"] = audio_path
771:                 chunk["duration"] = duration
772:                 chunk["issues"] = quality["issues"]
773:                 chunk["quality_metrics"] = quality["metrics"]
774:                 chunk["can_export"] = quality["can_export"]
775:                 chunk["should_recommend_retry"] = quality["should_recommend_retry"]
776:                 if quality["status"] == "failed":
777:                     chunk["status"] = "error"
778:                     chunk["error"] = quality["issues"][0]["message"] if quality["issues"] else "Quality check failed"
779:                     chunk["warning"] = False
780:                 elif quality["status"] == "warning":
781:                     chunk["status"] = "done"
782:                     chunk["warning"] = True
783:                 else:
784:                     chunk["status"] = "done"
785:                     chunk["warning"] = False
786:                 self._persist_unlocked(task_id)
787: 
788:     async def set_chunk_error(self, task_id: str, chunk_index: int, error: str):
789:         task_id = self._validate_task_id(task_id)
790:         async with self._lock:
791:             task = self._tasks.get(task_id)
792:             if task and chunk_index < len(task["chunks"]):
793:                 task["chunks"][chunk_index]["status"] = "error"
794:                 task["chunks"][chunk_index]["error"] = error
795:                 self._persist_unlocked(task_id)
796: 
797:     async def recalc_progress(self, task_id: str, extra_pct: int = 0):
798:         task_id = self._validate_task_id(task_id)
799:         async with self._lock:
800:             task = self._tasks.get(task_id)
801:             if not task or not task["chunks"]:
802:                 return
803:             total = len(task["chunks"])
804:             done = sum(1 for c in task["chunks"] if c["status"] == "done")
805:             pct = 5 + int(80 * (done / total)) + extra_pct
```

## modules/voice/backend/main.py :: trash/open library validation order
- line range: 1860-1892
- sha256: 81cff5142fc09fc0a4cf45d47036b45c76dd91d785771c043d35a9bcd67b4d34
- bytes: 85917

```python
1860:     task = await task_manager.get(task_id)
1861:     if task:
1862:         await task_manager.update(task_id, display_name=req.display_name.strip()[:120])
1863:     return task_summary(path, "active")
1864: 
1865: 
1866: @app.post("/tts/library/{task_id}/trash")
1867: async def trash_library_task(task_id: str):
1868:     # Validate/contain task_id before any TaskManager manifest read/restore side effect.
1869:     try:
1870:         task_id = _task_id_or_400(task_id)
1871:     except HTTPException:
1872:         raise
1873:     task = await task_manager.get(task_id)
1874:     if _task_is_busy(task):
1875:         raise HTTPException(409, "Khong the xoa task dang Generate, ghep hoac regenerate")
1876:     async with TASK_MUTATION_LOCK:
1877:         try:
1878:             _, target = move_task(OUTPUT_DIR, TRASH_DIR, task_id)
1879:         except ValueError as exc:
1880:             raise HTTPException(400, str(exc)) from exc
1881:         except FileNotFoundError as exc:
1882:             raise HTTPException(404, "Khong tim thay task") from exc
1883:         except FileExistsError as exc:
1884:             raise HTTPException(409, "Task da co trong thung rac") from exc
1885:         await task_manager.reset(task_id)
1886:     return {"status": "trashed", "task_id": task_id, "size": directory_size(target)}
1887: 
1888: 
1889: @app.post("/tts/library/{task_id}/open-folder")
1890: async def open_library_task_folder(task_id: str):
1891:     try:
1892:         target = safe_task_path(OUTPUT_DIR, task_id)
```

## modules/voice/backend/backend_paths.py :: backend_paths task validation/containment helpers
- line range: 56-105
- sha256: a83b5a210ba8e3a139462b53f507a0cbf9c01104f5e762dbf015b93495395366
- bytes: 6846

```python
56: def _validate_task_id(task_id: str) -> str:
57:     if not isinstance(task_id, str) or not _TASK_ID_RE.fullmatch(task_id):
58:         raise TaskPathError("Task ID khong hop le")
59:     return task_id
60: 
61: 
62: def _validate_relative_path(value: str, label: str = "path") -> str:
63:     if not isinstance(value, str) or not value.strip():
64:         raise TaskPathError(f"{label} is required")
65:     raw = value.strip()
66:     if "\x00" in raw:
67:         raise TaskPathError(f"{label} contains a NUL byte")
68:     if os.path.isabs(raw) or raw.startswith(("\\\\", "//")):
69:         raise TaskPathError(f"{label} must be relative")
70:     if len(raw) >= 2 and raw[1] == ":" and raw[0].isalpha():
71:         raise TaskPathError(f"{label} must not be drive-qualified")
72:     normalized = raw.replace("\\", "/")
73:     if any(part in ("", ".", "..") for part in normalized.split("/")):
74:         raise TaskPathError(f"{label} contains an unsafe path segment")
75:     return normalized
76: 
77: 
78: def _contained_path(root: str | Path, relative: str) -> Path:
79:     root_path = Path(root).resolve()
80:     target = (root_path / relative).resolve()
81:     if not _is_within(target, root_path):
82:         raise TaskPathError(f"path escapes root: {target}")
83:     return target
84: 
85: 
86: def resolve_task_dir(audio_root: str | Path, task_id: str) -> Path:
87:     """Resolve a task directory without creating it."""
88:     _validate_task_id(task_id)
89:     return _contained_path(audio_root, task_id)
90: 
91: 
92: def resolve_task_file(audio_root: str | Path, task_id: str, filename: str) -> Path:
93:     """Resolve one file directly inside a task directory without creating it."""
94:     _validate_task_id(task_id)
95:     normalized = _validate_relative_path(filename, "filename")
96:     if "/" in normalized:
97:         raise TaskPathError("filename must be a single path segment")
98:     return _contained_path(audio_root, f"{task_id}/{normalized}")
99: 
100: 
101: def resolve_audio_path(audio_root: str | Path, relative_path: str) -> Path:
102:     """Resolve a relative audio path and prove canonical containment."""
103:     normalized = _validate_relative_path(relative_path)
104:     return _contained_path(audio_root, normalized)
105: 
```

# C2-B2A2 Preflight Source Excerpts

Static read-only excerpts. No runtime execution/import of voice backend.

## modules/voice/backend/config.py :: config path resolve + OUTPUT_DIR/side effects
- line range: 1-176
- sha256: 0a85d04fecfdaa3513243ea0ae454a4eae6e8ded1c19eb6f121f343fa583b29a
- bytes: 12651

```python
1: """V2-local voice runtime configuration.
2: 
3: Copied from TaoGiongDoc backend_cpu/config.py.  The only intentional changes are
4: root resolution (V2 module root instead of the external project) and FFmpeg
5: resolution through V2 configuration/PATH.  Timings, limits and algorithms stay
6: with the copied runtime.
7: 
8: C2-B1 path foundation: resolve voice-backend config-owned paths via PathManager.
9: - Development default remains identical (same paths, same import-time behavior).
10: - QA mode is explicit opt-in (AMS_PATH_MODE=qa + AMS_QA_ROOT + AMS_QA_RUN_ID).
11: - Invalid/partial QA config fails closed BEFORE any mkdir/write/env side effect.
12: - Resolve is pure (no mkdir/write). Side effects happen only after successful
13:   validation and only inside the resolved target root.
14: """
15: 
16: import json
17: import os
18: import shutil
19: import sys
20: from pathlib import Path
21: 
22: PROJECT_ROOT = Path(__file__).resolve().parents[3]
23: VOICE_ROOT = Path(__file__).resolve().parent.parent
24: 
25: QA_WORKER_START_BLOCKED = "QA_WORKER_START_BLOCKED_UNTIL_BACKEND_ISOLATION"
26: 
27: 
28: class VoiceBackendPathError(ValueError):
29:     """Invalid/unsafe voice backend path config. Fail closed before side effects."""
30: 
31: 
32: def _import_path_manager():
33:     try:
34:         from path_manager import PathManager  # type: ignore
35:         return PathManager
36:     except Exception:
37:         tools_dir = PROJECT_ROOT / "tools"
38:         if str(tools_dir) not in sys.path:
39:             sys.path.insert(0, tools_dir)
40:         from path_manager import PathManager  # type: ignore
41:         return PathManager
42: 
43: 
44: def _norm_mode_env(env=None):
45:     env = os.environ if env is None else env
46:     mode_raw = (env.get("AMS_PATH_MODE") or "").strip()
47:     qa_root = (env.get("AMS_QA_ROOT") or "").strip()
48:     run_id = (env.get("AMS_QA_RUN_ID") or "").strip()
49:     return mode_raw, qa_root, run_id
50: 
51: 
52: def resolve_voice_backend_paths(env=None, project_root=None):
53:     """Resolve config-owned backend paths. PURE: no mkdir, no writes, no env mutation."""
54:     env = os.environ if env is None else env
55:     project_root = PROJECT_ROOT if project_root is None else Path(project_root).resolve()
56:     mode_raw, qa_root, run_id = _norm_mode_env(env)
57:     has_qa = bool(qa_root or run_id)
58: 
59:     # Shared immutable roots
60:     voice_root = project_root / "modules" / "voice"
61:     resource_dir = voice_root / "models"
62:     tools_dir = voice_root / "tools"
63:     piper_dir = resource_dir / "piper"
64: 
65:     if not mode_raw:
66:         if has_qa:
67:             raise VoiceBackendPathError("partial QA path config without AMS_PATH_MODE=qa")
68:         data_dir = voice_root / "data"
69:         return {
70:             "mode": "development",
71:             "source": "default",
72:             "project_root": str(project_root),
73:             "voice_root": str(voice_root),
74:             "resource_dir": str(resource_dir),
75:             "tools_dir": str(tools_dir),
76:             "piper_dir": str(piper_dir),
77:             "data_dir": str(data_dir),
78:             "custom_dict_dir": str(data_dir / "custom_dict"),
79:             "output_dir": str(data_dir / "audio"),
80:             "settings_file": str(data_dir / "settings.json"),
81:             "cache_dir": str(data_dir / "cache"),
82:             "hf_cache_dir": str(data_dir / "huggingface"),
83:             "logs_dir": str(voice_root / "logs"),
84:             "trash_dir": str(data_dir / "trash"),
85:             "qa_root": None,
86:             "run_id": None,
87:         }
88: 
89:     mode = mode_raw.lower()
90:     if mode in ("development", "dev"):
91:         if has_qa:
92:             raise VoiceBackendPathError("QA path config is not allowed when AMS_PATH_MODE=development")
93:         data_dir = voice_root / "data"
94:         return {
95:             "mode": "development",
96:             "source": "explicit-development",
97:             "project_root": str(project_root),
98:             "voice_root": str(voice_root),
99:             "resource_dir": str(resource_dir),
100:             "tools_dir": str(tools_dir),
101:             "piper_dir": str(piper_dir),
102:             "data_dir": str(data_dir),
103:             "custom_dict_dir": str(data_dir / "custom_dict"),
104:             "output_dir": str(data_dir / "audio"),
105:             "settings_file": str(data_dir / "settings.json"),
106:             "cache_dir": str(data_dir / "cache"),
107:             "hf_cache_dir": str(data_dir / "huggingface"),
108:             "logs_dir": str(voice_root / "logs"),
109:             "trash_dir": str(data_dir / "trash"),
110:             "qa_root": None,
111:             "run_id": None,
112:         }
113: 
114:     if mode != "qa":
115:         raise VoiceBackendPathError(f"invalid AMS_PATH_MODE: {mode_raw!r}")
116:     if not qa_root or not run_id:
117:         raise VoiceBackendPathError("AMS_PATH_MODE=qa requires AMS_QA_ROOT and AMS_QA_RUN_ID")
118:     if not os.path.isabs(qa_root):
119:         raise VoiceBackendPathError("AMS_QA_ROOT must be an absolute path")
120:     if not os.path.isdir(qa_root):
121:         raise VoiceBackendPathError("AMS_QA_ROOT must exist and be a directory")
122: 
123:     PathManager = _import_path_manager()
124:     try:
125:         pm = PathManager.for_qa(str(project_root), qa_root, run_id)
126:     except Exception as e:
127:         raise VoiceBackendPathError(f"invalid QA path config: {e}") from e
128: 
129:     data_dir = Path(pm.get("voice_data_root"))
130:     return {
131:         "mode": "qa",
132:         "source": "qa",
133:         "project_root": pm.get("source_project_root"),
134:         "voice_root": pm.get("source_voice_module_dir"),
135:         "resource_dir": pm.get("source_voice_models_dir"),
136:         "tools_dir": str(Path(pm.get("source_voice_module_dir")) / "tools"),
137:         "piper_dir": str(Path(pm.get("source_voice_models_dir")) / "piper"),
138:         "data_dir": str(data_dir),
139:         "custom_dict_dir": pm.get("voice_custom_dict_root"),
140:         "output_dir": pm.get("voice_audio_root"),
141:         "settings_file": pm.get("voice_settings_file"),
142:         "cache_dir": pm.get("voice_cache_root"),
143:         "hf_cache_dir": pm.get("voice_hf_cache_root"),
144:         "logs_dir": pm.get("voice_logs_root"),
145:         "trash_dir": pm.get("voice_trash_root"),
146:         "qa_root": str(pm.roots.qa_root),
147:         "run_id": pm.roots.run_id,
148:     }
149: 
150: 
151: # Resolve paths first (fail closed before side effects).
152: try:
153:     _VOICE_PATHS = resolve_voice_backend_paths(env=os.environ, project_root=PROJECT_ROOT)
154: except VoiceBackendPathError:
155:     raise
156: except Exception as _e:
157:     raise VoiceBackendPathError(f"invalid voice backend path config: {_e}") from _e
158: 
159: VOICE_MODE = _VOICE_PATHS["mode"]
160: VOICE_RUN_ID = _VOICE_PATHS["run_id"]
161: VOICE_QA_ROOT = _VOICE_PATHS["qa_root"]
162: VOICE_PATHS = dict(_VOICE_PATHS)
163: 
164: DATA_DIR = Path(_VOICE_PATHS["data_dir"])
165: RESOURCE_DIR = Path(_VOICE_PATHS["resource_dir"])
166: TOOLS_DIR = Path(_VOICE_PATHS["tools_dir"])
167: CUSTOM_DICT_DIR = Path(_VOICE_PATHS["custom_dict_dir"])
168: OUTPUT_DIR = Path(_VOICE_PATHS["output_dir"])
169: # Maintenance 04 — preview cache retention (env overridable, no scattered literals).
170: PREVIEW_CACHE_MAX_BYTES = int(os.environ.get("V2_PREVIEW_CACHE_MAX_BYTES", str(32 * 1024 * 1024)))
171: PREVIEW_CACHE_MAX_AGE_SECONDS = int(os.environ.get("V2_PREVIEW_CACHE_MAX_AGE_SECONDS", str(24 * 3600)))
172: PREVIEW_CACHE_MAX_FILES = int(os.environ.get("V2_PREVIEW_CACHE_MAX_FILES", "50"))
173: 
174: SETTINGS_FILE = Path(_VOICE_PATHS["settings_file"])
175: 
176: 
```

## modules/voice/backend/backend_paths.py :: backend_paths resolver/containment (no task manifest resolver)
- line range: 1-178
- sha256: a83b5a210ba8e3a139462b53f507a0cbf9c01104f5e762dbf015b93495395366
- bytes: 6846

```python
1: """Pure path resolution and containment for the voice backend.
2: 
3: The resolver is side-effect free: it creates no directory, opens no file, and
4: does not mutate the environment. Callers must resolve first and only create
5: directories when they actually write.
6: 
7: Development keeps the legacy locations:
8: - logs: modules/voice/logs
9: - preview cleanup record: modules/voice/data/cache/m4-preview-cleanup-record.json
10: - task audio: modules/voice/data/audio
11: 
12: QA moves all of them under <qa_root>/<run_id>/ through PathManager and fails
13: closed on invalid input. There is no production fallback.
14: """
15: 
16: from __future__ import annotations
17: 
18: import os
19: import re
20: import sys
21: from logging.handlers import RotatingFileHandler
22: from pathlib import Path
23: from typing import Mapping
24: 
25: WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
26: TOOLS_DIR = WORKSPACE_ROOT / "tools"
27: if str(TOOLS_DIR) not in sys.path:
28:     sys.path.insert(0, str(TOOLS_DIR))
29: 
30: from m4_storage_lifecycle import PREVIEW_RECORD  # noqa: E402
31: from path_manager import PathManager  # noqa: E402
32: 
33: 
34: class BackendWritePathError(ValueError):
35:     """Invalid write-path configuration. Fail closed before any side effect."""
36: 
37: 
38: class TaskPathError(ValueError):
39:     """Invalid task ID, filename, or audio path. Never resolve outside its root."""
40: 
41: 
42: # Mirrors taogiongdoc.storage.TASK_ID_RE; task IDs are generated with
43: # uuid.uuid4().hex[:12]. Keep this contract exact rather than widening it.
44: _TASK_ID_RE = re.compile(r"^[0-9a-f]{12}$")
45: 
46: 
47: def _is_within(path: Path, root: Path) -> bool:
48:     try:
49:         child = os.path.normcase(os.path.realpath(str(path)))
50:         parent = os.path.normcase(os.path.realpath(str(root)))
51:         return os.path.commonpath([child, parent]) == parent
52:     except ValueError:
53:         return False
54: 
55: 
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
106: 
107: def resolve_backend_write_paths(paths: Mapping[str, object]) -> dict:
108:     """Resolve LOG_DIR and the preview cleanup record path. No filesystem writes."""
109:     if not isinstance(paths, Mapping):
110:         raise BackendWritePathError("path mapping is required")
111: 
112:     mode = str(paths.get("mode") or "").strip().lower()
113:     project_root = str(paths.get("project_root") or "").strip()
114:     if not project_root:
115:         raise BackendWritePathError("project_root is required")
116: 
117:     try:
118:         if mode in ("development", "dev"):
119:             if paths.get("qa_root") or paths.get("run_id"):
120:                 raise BackendWritePathError(
121:                     "QA path config is not allowed in development mode")
122:             pm = PathManager.for_development(project_root)
123:         elif mode == "qa":
124:             qa_root = str(paths.get("qa_root") or "").strip()
125:             run_id = str(paths.get("run_id") or "").strip()
126:             if not qa_root or not run_id:
127:                 raise BackendWritePathError(
128:                     "QA mode requires qa_root and run_id")
129:             if not os.path.isabs(qa_root):
130:                 raise BackendWritePathError("qa_root must be absolute")
131:             if not os.path.isdir(qa_root):
132:                 raise BackendWritePathError(
133:                     "qa_root must exist and be a directory")
134:             pm = PathManager.for_qa(project_root, qa_root, run_id)
135:         else:
136:             raise BackendWritePathError(f"invalid path mode: {mode!r}")
137:     except BackendWritePathError:
138:         raise
139:     except Exception as exc:
140:         raise BackendWritePathError(f"invalid write-path config: {exc}") from exc
141: 
142:     log_dir = Path(pm.get("voice_logs_root"))
143:     record_file = Path(pm.get("voice_cache_root")) / PREVIEW_RECORD
144:     task_audio_root = Path(pm.get("voice_audio_root"))
145: 
146:     if pm.roots.mode == PathManager.MODE_QA:
147:         qa_run_root = Path(pm.roots.qa_root) / str(pm.roots.run_id)
148:         for label, target in (
149:             ("log_dir", log_dir),
150:             ("preview_cleanup_record_file", record_file),
151:             ("task_audio_root", task_audio_root),
152:         ):
153:             if not _is_within(target, qa_run_root):
154:                 raise BackendWritePathError(
155:                     f"QA {label} escapes QA run root: {target}")
156: 
157:     return {
158:         "mode": pm.roots.mode,
159:         "project_root": pm.roots.project_root,
160:         "qa_root": pm.roots.qa_root,
161:         "run_id": pm.roots.run_id,
162:         "log_dir": str(log_dir),
163:         "preview_cleanup_record_file": str(record_file),
164:         "task_audio_root": str(task_audio_root),
165:     }
166: 
167: 
168: class LazyRotatingFileHandler(RotatingFileHandler):
169:     """RotatingFileHandler that opens its file and creates its directory only on first emit."""
170: 
171:     def __init__(self, filename, **kwargs):
172:         kwargs["delay"] = True
173:         super().__init__(filename, **kwargs)
174: 
175:     def emit(self, record):
176:         if self.stream is None:
177:             Path(self.baseFilename).parent.mkdir(parents=True, exist_ok=True)
178:         super().emit(record)
```

## modules/voice/backend/tts_engine.py :: TaskManager class, _manifest_path, persist/restore/get/update/create
- line range: 646-760
- sha256: a5466eef2dc79f8fa1a3b093f72c11e3f4c69b7b8c9ed4007f668e9d4ed31acc
- bytes: 31859

```python
646: class TaskManager:
647:     def __init__(self):
648:         self._tasks: dict[str, dict] = {}
649:         self._lock = asyncio.Lock()
650: 
651:     def _manifest_path(self, task_id: str) -> Path:
652:         return OUTPUT_DIR / task_id / "tts_task_manifest.json"
653: 
654:     def _persist_unlocked(self, task_id: str) -> None:
655:         task = self._tasks.get(task_id)
656:         if not task:
657:             return
658:         path = self._manifest_path(task_id)
659:         path.parent.mkdir(parents=True, exist_ok=True)
660:         temp = path.with_suffix(".tmp")
661:         temp.write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
662:         os.replace(temp, path)
663: 
664:     def _restore_unlocked(self, task_id: str) -> Optional[dict]:
665:         path = self._manifest_path(task_id)
666:         if not path.exists():
667:             return None
668:         try:
669:             task = json.loads(path.read_text(encoding="utf-8"))
670:         except (OSError, ValueError):
671:             return None
672:         schema_version = int(task.get("schema_version", 1) or 1)
673:         for chunk in task.get("chunks", []):
674:             # Version 1 segment WAVs included pause_after.  Preserve that fact
675:             # so old tasks can Resume/merge without adding silence twice.
676:             if "pause_baked_in" not in chunk:
677:                 chunk["pause_baked_in"] = schema_version < 2
678:             if "speech_duration" not in chunk:
679:                 duration = float(chunk.get("duration", 0) or 0)
680:                 baked_pause = float(chunk.get("pause_after", 0) or 0) if chunk["pause_baked_in"] else 0.0
681:                 chunk["speech_duration"] = max(0.0, round(duration - baked_pause, 3))
682:             if chunk.get("status") in ("processing", "generating"):
683:                 chunk["status"] = "pending"
684:             audio_path = chunk.get("audio_path") or ""
685:             filename = audio_path.split("?path=")[-1].split("/")[-1] if audio_path else ""
686:             wav = path.parent / filename if filename else None
687:             if chunk.get("status") == "done" and (not wav or not wav.exists() or wav.stat().st_size == 0):
688:                 chunk.update(status="pending", audio_path=None, duration=0, error="File WAV bị thiếu; cần Resume")
689:         if task.get("status") in ("processing", "pending"):
690:             task.update(status="paused", stage="paused_after_restart")
691:         self._tasks[task_id] = task
692:         self._persist_unlocked(task_id)
693:         return task
694: 
695:     async def create(self, text: str, voice_mode: str, voice_id: str, output_format: str = "mp3", normalize: bool = False, clean: bool = False, normalize_audio: bool = True, speed: float = 1.0, pitch: float = 0.0, volume: float = 0.0, split_segments: bool = True, split_mode: str = "default", planned_segments: list[dict] | None = None) -> str:
696:         task_id = uuid.uuid4().hex[:12]
697:         # Chunking is mode-dependent and is performed once by _run_generation.
698:         chunks = []
699:         async with self._lock:
700:             self._tasks[task_id] = {
701:                 "schema_version": 2, "created_at": time.time(),
702:                 "task_id": task_id, "text": text, "voice_mode": voice_mode,
703:                 "voice_id": voice_id, "output_format": output_format,
704:                 "normalize": normalize, "clean": clean, "normalize_audio": normalize_audio,
705:                 "speed": speed, "pitch": pitch, "volume": volume,
706:                 "split_segments": split_segments, "split_mode": split_mode,
707:                 "planned_segments": planned_segments or [],
708:                 "chunks": chunks, "status": "pending", "progress": 0,
709:                 "stage": "queued", "audio_url": None, "duration": None, "error": None,
710:             }
711:             self._persist_unlocked(task_id)
712:         return task_id
713: 
714:     async def update(self, task_id: str, **kwargs):
715:         async with self._lock:
716:             if task_id in self._tasks:
717:                 self._tasks[task_id].update(kwargs)
718:                 self._persist_unlocked(task_id)
719: 
720:     async def get(self, task_id: str) -> Optional[dict]:
721:         async with self._lock:
722:             task = self._tasks.get(task_id)
723:             return task if task is not None else self._restore_unlocked(task_id)
724: 
725:     async def update_chunk(self, task_id: str, chunk_index: int, **kwargs):
726:         async with self._lock:
727:             task = self._tasks.get(task_id)
728:             if task and chunk_index < len(task["chunks"]):
729:                 task["chunks"][chunk_index].update(kwargs)
730:                 self._persist_unlocked(task_id)
731: 
732:     async def set_chunk_audio(self, task_id: str, chunk_index: int, audio_path: str, duration: float = 0):
733:         async with self._lock:
734:             task = self._tasks.get(task_id)
735:             if task and chunk_index < len(task["chunks"]):
736:                 task["chunks"][chunk_index]["audio_path"] = audio_path
737:                 task["chunks"][chunk_index]["duration"] = duration
738:                 task["chunks"][chunk_index]["status"] = "done"
739:                 self._persist_unlocked(task_id)
740: 
741:     async def set_chunk_audio_with_quality(self, task_id: str, chunk_index: int, audio_path: str, duration: float, quality: dict):
742:         async with self._lock:
743:             task = self._tasks.get(task_id)
744:             if task and chunk_index < len(task["chunks"]):
745:                 chunk = task["chunks"][chunk_index]
746:                 chunk["audio_path"] = audio_path
747:                 chunk["duration"] = duration
748:                 chunk["issues"] = quality["issues"]
749:                 chunk["quality_metrics"] = quality["metrics"]
750:                 chunk["can_export"] = quality["can_export"]
751:                 chunk["should_recommend_retry"] = quality["should_recommend_retry"]
752:                 if quality["status"] == "failed":
753:                     chunk["status"] = "error"
754:                     chunk["error"] = quality["issues"][0]["message"] if quality["issues"] else "Quality check failed"
755:                     chunk["warning"] = False
756:                 elif quality["status"] == "warning":
757:                     chunk["status"] = "done"
758:                     chunk["warning"] = True
759:                 else:
760:                     chunk["status"] = "done"
```

## modules/voice/backend/tts_engine.py :: TaskManager mutators/reset/set_chunks
- line range: 761-796
- sha256: a5466eef2dc79f8fa1a3b093f72c11e3f4c69b7b8c9ed4007f668e9d4ed31acc
- bytes: 31859

```python
761:                     chunk["warning"] = False
762:                 self._persist_unlocked(task_id)
763: 
764:     async def set_chunk_error(self, task_id: str, chunk_index: int, error: str):
765:         async with self._lock:
766:             task = self._tasks.get(task_id)
767:             if task and chunk_index < len(task["chunks"]):
768:                 task["chunks"][chunk_index]["status"] = "error"
769:                 task["chunks"][chunk_index]["error"] = error
770:                 self._persist_unlocked(task_id)
771: 
772:     async def recalc_progress(self, task_id: str, extra_pct: int = 0):
773:         async with self._lock:
774:             task = self._tasks.get(task_id)
775:             if not task or not task["chunks"]:
776:                 return
777:             total = len(task["chunks"])
778:             done = sum(1 for c in task["chunks"] if c["status"] == "done")
779:             pct = 5 + int(80 * (done / total)) + extra_pct
780:             task["progress"] = min(pct, 100)
781:             self._persist_unlocked(task_id)
782: 
783:     async def reset(self, task_id: str) -> bool:
784:         async with self._lock:
785:             return self._tasks.pop(task_id, None) is not None
786: 
787:     async def set_chunks(self, task_id: str, chunks: list[dict]) -> bool:
788:         async with self._lock:
789:             task = self._tasks.get(task_id)
790:             if task:
791:                 task["chunks"] = chunks
792:                 self._persist_unlocked(task_id)
793:                 return True
794:             return False
```

## modules/voice/backend/main.py :: main imports backend_paths/config/task manager
- line range: 47-75
- sha256: 8870745a0f93dbd972b008c6b1e6c95cd8d0929f9826287b61465eecbfecc764
- bytes: 83745

```python
47:     OUTPUT_DIR, CUSTOM_DICT_DIR, PIPER_DIR, FFMPEG_DIR, FFMPEG_EXECUTABLE,
48:     FFPROBE_EXECUTABLE, PREVIEW_CACHE_MAX_BYTES, PREVIEW_CACHE_MAX_AGE_SECONDS,
49:     PREVIEW_CACHE_MAX_FILES, MAX_TEXT_LENGTH,
50:     MAX_PLAN_TEXT_LENGTH, MAX_PLAN_SEGMENTS, MAX_SEGMENT_LENGTH,
51:     get_resource_dir, set_resource_dir, get_default_resource_dir, get_voices_dir,
52:     get_use_mirror, set_use_mirror, setup_hf_env, VOICE_PATHS,
53: )
54: from backend_paths import (
55:     LazyRotatingFileHandler, TaskPathError, resolve_audio_path,
56:     resolve_backend_write_paths, resolve_task_dir, resolve_task_file,
57: )
58: from tts_quality_checker import evaluate_segment_quality
59: from tts_engine import (
60:     PiperEngine, VieneuEngine, TaskManager,
61:     chunk_text_sentences, merge_audio_segments,
62:     normalize_vietnamese, invalidate_normalizer_cache, clean_text,
63:     _chunk_hybrid, get_chunk_config,
64: )
65: 
66: _BACKEND_WRITE_PATHS = resolve_backend_write_paths(VOICE_PATHS)
67: TASK_AUDIO_ROOT = Path(_BACKEND_WRITE_PATHS["task_audio_root"])
68: LOG_DIR = Path(_BACKEND_WRITE_PATHS["log_dir"])
69: PREVIEW_CLEANUP_RECORD = Path(_BACKEND_WRITE_PATHS["preview_cleanup_record_file"])
70: logger = logging.getLogger("taogiongdoc")
71: if not logger.handlers:
72:     logger.setLevel(logging.INFO)
73:     handler = LazyRotatingFileHandler(LOG_DIR / "backend.log", maxBytes=5_000_000, backupCount=3, encoding="utf-8")
74:     handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
75:     logger.addHandler(handler)
```

## modules/voice/backend/main.py :: main instantiates TaskManager
- line range: 225-236
- sha256: 8870745a0f93dbd972b008c6b1e6c95cd8d0929f9826287b61465eecbfecc764
- bytes: 83745

```python
225:         return _synth(text.strip() or " ", voice_id)
226:     return result
227: 
228: 
229: piper_engine = PiperEngine()
230: vieneu_engine = VieneuEngine()
231: task_manager = TaskManager()
232: 
233: _load_lock = asyncio.Lock()
234: _load_state = {
235:     "turbo": {"loaded": False, "loading": False, "progress": 0, "message": "", "error": False},
236: }
```

## modules/voice/backend/main.py :: library rename/trash/open/restore/delete endpoints
- line range: 1851-1915
- sha256: 8870745a0f93dbd972b008c6b1e6c95cd8d0929f9826287b61465eecbfecc764
- bytes: 83745

```python
1851: @app.patch("/tts/library/{task_id}/name")
1852: async def rename_library_task(task_id: str, req: RenameTaskRequest):
1853:     try:
1854:         path = safe_task_path(OUTPUT_DIR, task_id)
1855:         write_display_name(path, req.display_name)
1856:     except ValueError as exc:
1857:         raise HTTPException(400, str(exc)) from exc
1858:     except FileNotFoundError as exc:
1859:         raise HTTPException(404, "Khong tim thay task") from exc
1860:     task = await task_manager.get(task_id)
1861:     if task:
1862:         await task_manager.update(task_id, display_name=req.display_name.strip()[:120])
1863:     return task_summary(path, "active")
1864: 
1865: 
1866: @app.post("/tts/library/{task_id}/trash")
1867: async def trash_library_task(task_id: str):
1868:     task = await task_manager.get(task_id)
1869:     if _task_is_busy(task):
1870:         raise HTTPException(409, "Khong the xoa task dang Generate, ghep hoac regenerate")
1871:     async with TASK_MUTATION_LOCK:
1872:         try:
1873:             _, target = move_task(OUTPUT_DIR, TRASH_DIR, task_id)
1874:         except ValueError as exc:
1875:             raise HTTPException(400, str(exc)) from exc
1876:         except FileNotFoundError as exc:
1877:             raise HTTPException(404, "Khong tim thay task") from exc
1878:         except FileExistsError as exc:
1879:             raise HTTPException(409, "Task da co trong thung rac") from exc
1880:         await task_manager.reset(task_id)
1881:     return {"status": "trashed", "task_id": task_id, "size": directory_size(target)}
1882: 
1883: 
1884: @app.post("/tts/library/{task_id}/open-folder")
1885: async def open_library_task_folder(task_id: str):
1886:     try:
1887:         target = safe_task_path(OUTPUT_DIR, task_id)
1888:     except ValueError as exc:
1889:         raise HTTPException(400, str(exc)) from exc
1890:     if not target.is_dir():
1891:         raise HTTPException(404, "Khong tim thay task")
1892:     if os.name != "nt" or not hasattr(os, "startfile"):
1893:         raise HTTPException(501, "Mo thu muc chi ho tro launcher Windows")
1894:     os.startfile(str(target))
1895:     return {"status": "opened"}
1896: 
1897: 
1898: @app.post("/tts/library/{task_id}/restore")
1899: async def restore_library_task(task_id: str):
1900:     async with TASK_MUTATION_LOCK:
1901:         try:
1902:             _, target = move_task(TRASH_DIR, OUTPUT_DIR, task_id)
1903:         except ValueError as exc:
1904:             raise HTTPException(400, str(exc)) from exc
1905:         except FileNotFoundError as exc:
1906:             raise HTTPException(404, "Khong tim thay task trong thung rac") from exc
1907:         except FileExistsError as exc:
1908:             raise HTTPException(409, "Task dang ton tai trong thu vien") from exc
1909:     return {"status": "restored", "task": task_summary(target, "active")}
1910: 
1911: 
1912: @app.delete("/tts/library/{task_id}/permanent")
1913: async def permanently_delete_library_task(task_id: str, confirm: bool = Query(False)):
1914:     if not confirm:
1915:         raise HTTPException(400, "Can xac nhan xoa vinh vien")
```

## modules/voice/taogiongdoc/storage.py :: storage task id validation and move_task
- line range: 1-101
- sha256: 4d933b1acadd5b8cf3eddaa0a80c9b76de162a1dd955660fe98f890da649f58e
- bytes: 3578

```python
1: """Safe, ID-based storage helpers for TaoGiongDoc task data."""
2: 
3: from __future__ import annotations
4: 
5: import json
6: import re
7: import shutil
8: from datetime import datetime, timezone
9: from pathlib import Path
10: 
11: 
12: TASK_ID_RE = re.compile(r"^[0-9a-f]{12}$")
13: 
14: 
15: def valid_task_id(task_id: str) -> str:
16:     if not TASK_ID_RE.fullmatch(task_id or ""):
17:         raise ValueError("Task ID khong hop le")
18:     return task_id
19: 
20: 
21: def directory_size(path: Path) -> int:
22:     if not path.exists():
23:         return 0
24:     return sum(item.stat().st_size for item in path.rglob("*") if item.is_file())
25: 
26: 
27: def safe_task_path(root: Path, task_id: str) -> Path:
28:     valid_task_id(task_id)
29:     root = root.resolve()
30:     candidate = (root / task_id).resolve()
31:     if candidate.parent != root:
32:         raise ValueError("Duong dan task khong an toan")
33:     return candidate
34: 
35: 
36: def read_manifest(task_dir: Path) -> dict:
37:     path = task_dir / "tts_task_manifest.json"
38:     if not path.is_file():
39:         return {}
40:     try:
41:         value = json.loads(path.read_text(encoding="utf-8"))
42:         return value if isinstance(value, dict) else {}
43:     except (OSError, ValueError):
44:         return {}
45: 
46: 
47: def task_summary(task_dir: Path, location: str) -> dict:
48:     manifest = read_manifest(task_dir)
49:     chunks = manifest.get("chunks", [])
50:     files = {}
51:     for name in ("final.wav", "final.mp3", "final.srt"):
52:         file = task_dir / name
53:         if file.is_file():
54:             files[name] = {"size": file.stat().st_size, "url": f"/tts/download_file?path={task_dir.name}/{name}" if location == "active" else None}
55:     created = manifest.get("created_at")
56:     if not created:
57:         created = datetime.fromtimestamp(task_dir.stat().st_ctime, timezone.utc).isoformat()
58:     elif isinstance(created, (int, float)):
59:         created = datetime.fromtimestamp(created, timezone.utc).isoformat()
60:     return {
61:         "task_id": task_dir.name,
62:         "display_name": manifest.get("display_name") or f"Task {task_dir.name}",
63:         "voice_id": manifest.get("voice_id"),
64:         "created_at": created,
65:         "segments": len(chunks),
66:         "duration": manifest.get("duration"),
67:         "status": manifest.get("status", "unknown"),
68:         "size": directory_size(task_dir),
69:         "files": files,
70:         "location": location,
71:         "can_resume": manifest.get("status") in {"paused", "partial", "error", "chunks_done"},
72:     }
73: 
74: 
75: def list_tasks(root: Path, location: str) -> list[dict]:
76:     if not root.exists():
77:         return []
78:     tasks = [task_summary(item, location) for item in root.iterdir() if item.is_dir() and TASK_ID_RE.fullmatch(item.name)]
79:     return sorted(tasks, key=lambda item: item["created_at"], reverse=True)
80: 
81: 
82: def move_task(source_root: Path, target_root: Path, task_id: str) -> tuple[Path, Path]:
83:     source = safe_task_path(source_root, task_id)
84:     target = safe_task_path(target_root, task_id)
85:     if not source.is_dir():
86:         raise FileNotFoundError(task_id)
87:     if target.exists():
88:         raise FileExistsError(task_id)
89:     target_root.mkdir(parents=True, exist_ok=True)
90:     shutil.move(str(source), str(target))
91:     return source, target
92: 
93: 
94: def write_display_name(task_dir: Path, display_name: str) -> None:
95:     manifest = read_manifest(task_dir)
96:     if not manifest:
97:         raise FileNotFoundError("Manifest khong ton tai")
98:     manifest["display_name"] = display_name.strip()[:120] or f"Task {task_dir.name}"
99:     temp = task_dir / "tts_task_manifest.tmp"
100:     temp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
101:     temp.replace(task_dir / "tts_task_manifest.json")
```

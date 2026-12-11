# C2-B2B Symlink/Junction Audit - Source Excerpts

## modules/voice/taogiongdoc/storage.py
### safe_task_path/move_task/write_display_name (lines 1-120)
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
## modules/voice/backend/main.py
### TRASH_DIR/CACHE_DIR/AUDIO_CACHE_DIR resolution (lines 127-170)
```python
127: def _resolve_voice_runtime_dir(key: str, legacy: Path, *, qa_suffix: str = "") -> Path:
128:     # Development keeps the exact legacy path. QA uses config-resolved PathManager root.
129:     # Fail closed on missing/invalid QA config; never fall back to production.
130:     mode = str(VOICE_PATHS.get("mode") or "").strip().lower()
131:     if mode == "qa":
132:         raw = VOICE_PATHS.get(key)
133:         if not isinstance(raw, str) or not raw.strip():
134:             raise RuntimeError(f"Missing QA voice path config: {key}")
135:         base = Path(raw)
136:         if not base.is_absolute():
137:             raise RuntimeError(f"QA voice path must be absolute: {key}")
138:         resolved = (base / qa_suffix) if qa_suffix else base
139:         # Canonical containment under QA run root when available.
140:         qa_root = VOICE_PATHS.get("qa_root")
141:         run_id = VOICE_PATHS.get("run_id")
142:         if qa_root and run_id:
143:             qa_run = (Path(str(qa_root)) / str(run_id)).resolve()
144:             rr = resolved.resolve()
145:             if os.path.commonpath([str(rr), str(qa_run)]) != str(qa_run):
146:                 raise RuntimeError(f"QA voice path escapes QA run root: {key}")
147:         return resolved
148:     if mode in ("development", "dev", ""):
149:         return legacy
150:     raise RuntimeError(f"Invalid voice path mode: {mode}")
151: 
152: # Trash: QA -> <voice_trash_root>/tasks (inside QA run root). Dev keeps legacy production path.
153: TRASH_DIR = _resolve_voice_runtime_dir("trash_dir", PROJECT_ROOT / "data" / "trash" / "tasks", qa_suffix="tasks")
154: # Cache: QA -> voice_cache_root (for snapshot) and voice_cache_root/audio (for audio-cache cleanup). Dev keeps legacy.
155: CACHE_DIR = _resolve_voice_runtime_dir("cache_dir", PROJECT_ROOT / "data" / "cache")
156: AUDIO_CACHE_DIR = _resolve_voice_runtime_dir("cache_dir", PROJECT_ROOT / "data" / "cache" / "audio", qa_suffix="audio")
157: PREVIEW_DIR = OUTPUT_DIR / "_preview"
158: TASK_MUTATION_LOCK = asyncio.Lock()
159: BUSY_TASKS: set[str] = set()
160: 
161: 
162: def _merge_pause_config(cfg: dict) -> dict:
163:     enabled = bool(cfg.get("enabled", True))
164:     pauses = dict(PAUSE_DEFAULTS["pauses"])
165:     pauses.update(cfg.get("pauses", {}))
166:     valid_keys = {".", ",", ";", ":", "?", "!", "linebreak"}
167:     validated_pauses = {k: max(0, float(v)) for k, v in pauses.items() if k in valid_keys}
168:     return {"enabled": enabled, "pauses": validated_pauses}
169: 
170: 
```
## modules/voice/backend/main.py
### trash/restore/permanent-delete/cleanup (lines 1866-1975)
```python
1866: 
1867: 
1868: @app.get("/tts/library")
1869: async def audio_library():
1870:     try:
1871:         return {
1872:             "active": list_tasks(OUTPUT_DIR, "active"),
1873:             "trash": list_tasks(TRASH_DIR, "trash"),
1874:             "storage": _storage_snapshot(),
1875:         }
1876:     except Exception as exc:
1877:         logger.exception("Unable to read audio library")
1878:         raise HTTPException(500, "Khong the doc thu vien du lieu; xem backend log de biet chi tiet") from exc
1879: 
1880: 
1881: @app.patch("/tts/library/{task_id}/name")
1882: async def rename_library_task(task_id: str, req: RenameTaskRequest):
1883:     try:
1884:         path = safe_task_path(OUTPUT_DIR, task_id)
1885:         write_display_name(path, req.display_name)
1886:     except ValueError as exc:
1887:         raise HTTPException(400, str(exc)) from exc
1888:     except FileNotFoundError as exc:
1889:         raise HTTPException(404, "Khong tim thay task") from exc
1890:     task = await task_manager.get(task_id)
1891:     if task:
1892:         await task_manager.update(task_id, display_name=req.display_name.strip()[:120])
1893:     return task_summary(path, "active")
1894: 
1895: 
1896: @app.post("/tts/library/{task_id}/trash")
1897: async def trash_library_task(task_id: str):
1898:     # Validate/contain task_id before any TaskManager manifest read/restore side effect.
1899:     try:
1900:         task_id = _task_id_or_400(task_id)
1901:     except HTTPException:
1902:         raise
1903:     task = await task_manager.get(task_id)
1904:     if _task_is_busy(task):
1905:         raise HTTPException(409, "Khong the xoa task dang Generate, ghep hoac regenerate")
1906:     async with TASK_MUTATION_LOCK:
1907:         try:
1908:             _, target = move_task(OUTPUT_DIR, TRASH_DIR, task_id)
1909:         except ValueError as exc:
1910:             raise HTTPException(400, str(exc)) from exc
1911:         except FileNotFoundError as exc:
1912:             raise HTTPException(404, "Khong tim thay task") from exc
1913:         except FileExistsError as exc:
1914:             raise HTTPException(409, "Task da co trong thung rac") from exc
1915:         await task_manager.reset(task_id)
1916:     return {"status": "trashed", "task_id": task_id, "size": directory_size(target)}
1917: 
1918: 
1919: @app.post("/tts/library/{task_id}/open-folder")
1920: async def open_library_task_folder(task_id: str):
1921:     try:
1922:         target = safe_task_path(OUTPUT_DIR, task_id)
1923:     except ValueError as exc:
1924:         raise HTTPException(400, str(exc)) from exc
1925:     if not target.is_dir():
1926:         raise HTTPException(404, "Khong tim thay task")
1927:     if os.name != "nt" or not hasattr(os, "startfile"):
1928:         raise HTTPException(501, "Mo thu muc chi ho tro launcher Windows")
1929:     os.startfile(str(target))
1930:     return {"status": "opened"}
1931: 
1932: 
1933: @app.post("/tts/library/{task_id}/restore")
1934: async def restore_library_task(task_id: str):
1935:     async with TASK_MUTATION_LOCK:
1936:         try:
1937:             _, target = move_task(TRASH_DIR, OUTPUT_DIR, task_id)
1938:         except ValueError as exc:
1939:             raise HTTPException(400, str(exc)) from exc
1940:         except FileNotFoundError as exc:
1941:             raise HTTPException(404, "Khong tim thay task trong thung rac") from exc
1942:         except FileExistsError as exc:
1943:             raise HTTPException(409, "Task dang ton tai trong thu vien") from exc
1944:     return {"status": "restored", "task": task_summary(target, "active")}
1945: 
1946: 
1947: @app.delete("/tts/library/{task_id}/permanent")
1948: async def permanently_delete_library_task(task_id: str, confirm: bool = Query(False)):
1949:     if not confirm:
1950:         raise HTTPException(400, "Can xac nhan xoa vinh vien")
1951:     async with TASK_MUTATION_LOCK:
1952:         try:
1953:             target = safe_task_path(TRASH_DIR, task_id)
1954:         except ValueError as exc:
1955:             raise HTTPException(400, str(exc)) from exc
1956:         if not target.is_dir():
1957:             raise HTTPException(404, "Task khong nam trong thung rac")
1958:         before = directory_size(target)
1959:         shutil.rmtree(target)
1960:     return {"status": "deleted_permanently", "task_id": task_id, "freed_bytes": before}
1961: 
1962: 
1963: @app.post("/tts/library/cleanup")
1964: async def cleanup_storage(req: CleanupRequest):
1965:     allowed = {"previews", "audio_cache", "trash"}
1966:     categories = set(req.categories) & allowed
1967:     candidates: list[Path] = []
1968:     if "previews" in categories and PREVIEW_DIR.exists():
1969:         candidates.extend(item for item in PREVIEW_DIR.iterdir() if item.is_file())
1970:     cache_audio = AUDIO_CACHE_DIR
1971:     if "audio_cache" in categories and cache_audio.exists():
1972:         candidates.extend(item for item in cache_audio.rglob("*") if item.is_file())
1973:     trash_targets: list[Path] = []
1974:     if "trash" in categories:
1975:         ids = req.task_ids or [item.name for item in TRASH_DIR.iterdir() if item.is_dir()] if TRASH_DIR.exists() else []
```
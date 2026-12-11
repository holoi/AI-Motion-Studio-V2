# C2-B2B Trash Path Audit - Source Excerpts

## modules/voice/backend/main.py
- sha256: 81cff5142fc09fc0a4cf45d47036b45c76dd91d785771c043d35a9bcd67b4d34
- bytes: 85917
### TRASH_DIR/PREVIEW_DIR hardcoded globals (lines 120-140)
```python
120: SPEED_PRESETS = {"very_slow": 0.80, "slow": 0.90, "natural": 1.00, "fast": 1.10, "very_fast": 1.20}
121: PAUSE_PRESETS = {
122:     "short": {",": 0.12, ".": 0.25, "linebreak": 0.40},
123:     "normal": {",": 0.25, ".": 0.50, "linebreak": 0.80},
124:     "long": {",": 0.40, ".": 0.80, "linebreak": 1.30},
125:     "very_long": {",": 0.60, ".": 1.20, "linebreak": 2.00},
126: }
127: TRASH_DIR = PROJECT_ROOT / "data" / "trash" / "tasks"
128: PREVIEW_DIR = OUTPUT_DIR / "_preview"
129: TASK_MUTATION_LOCK = asyncio.Lock()
130: BUSY_TASKS: set[str] = set()
131: 
132: 
133: def _merge_pause_config(cfg: dict) -> dict:
134:     enabled = bool(cfg.get("enabled", True))
135:     pauses = dict(PAUSE_DEFAULTS["pauses"])
136:     pauses.update(cfg.get("pauses", {}))
137:     valid_keys = {".", ",", ";", ":", "?", "!", "linebreak"}
138:     validated_pauses = {k: max(0, float(v)) for k, v in pauses.items() if k in valid_keys}
139:     return {"enabled": enabled, "pauses": validated_pauses}
140: 
```
### storage snapshot + library/trash/restore/open/permanent-delete/cleanup (lines 1815-1975)
```python
1815:         return True
1816:     if task.get("status") in {"processing", "merging"}:
1817:         return True
1818:     return any(chunk.get("status") == "generating" for chunk in task.get("chunks", []))
1819: 
1820: 
1821: def _storage_snapshot() -> dict:
1822:     active_bytes = directory_size(OUTPUT_DIR)
1823:     preview_bytes = directory_size(PREVIEW_DIR)
1824:     trash_bytes = directory_size(TRASH_DIR)
1825:     cache_bytes = directory_size(PROJECT_ROOT / "data" / "cache")
1826:     model_bytes = directory_size(PROJECT_ROOT / "TTS_Resource")
1827:     safe_cleanup = preview_bytes + directory_size(PROJECT_ROOT / "data" / "cache" / "audio") + trash_bytes
1828:     return {
1829:         "audio_bytes": max(0, active_bytes - preview_bytes),
1830:         "preview_bytes": preview_bytes,
1831:         "cache_bytes": cache_bytes,
1832:         "trash_bytes": trash_bytes,
1833:         "model_bytes": model_bytes,
1834:         "safe_cleanup_bytes": safe_cleanup,
1835:     }
1836: 
1837: 
1838: @app.get("/tts/library")
1839: async def audio_library():
1840:     try:
1841:         return {
1842:             "active": list_tasks(OUTPUT_DIR, "active"),
1843:             "trash": list_tasks(TRASH_DIR, "trash"),
1844:             "storage": _storage_snapshot(),
1845:         }
1846:     except Exception as exc:
1847:         logger.exception("Unable to read audio library")
1848:         raise HTTPException(500, "Khong the doc thu vien du lieu; xem backend log de biet chi tiet") from exc
1849: 
1850: 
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
1893:     except ValueError as exc:
1894:         raise HTTPException(400, str(exc)) from exc
1895:     if not target.is_dir():
1896:         raise HTTPException(404, "Khong tim thay task")
1897:     if os.name != "nt" or not hasattr(os, "startfile"):
1898:         raise HTTPException(501, "Mo thu muc chi ho tro launcher Windows")
1899:     os.startfile(str(target))
1900:     return {"status": "opened"}
1901: 
1902: 
1903: @app.post("/tts/library/{task_id}/restore")
1904: async def restore_library_task(task_id: str):
1905:     async with TASK_MUTATION_LOCK:
1906:         try:
1907:             _, target = move_task(TRASH_DIR, OUTPUT_DIR, task_id)
1908:         except ValueError as exc:
1909:             raise HTTPException(400, str(exc)) from exc
1910:         except FileNotFoundError as exc:
1911:             raise HTTPException(404, "Khong tim thay task trong thung rac") from exc
1912:         except FileExistsError as exc:
1913:             raise HTTPException(409, "Task dang ton tai trong thu vien") from exc
1914:     return {"status": "restored", "task": task_summary(target, "active")}
1915: 
1916: 
1917: @app.delete("/tts/library/{task_id}/permanent")
1918: async def permanently_delete_library_task(task_id: str, confirm: bool = Query(False)):
1919:     if not confirm:
1920:         raise HTTPException(400, "Can xac nhan xoa vinh vien")
1921:     async with TASK_MUTATION_LOCK:
1922:         try:
1923:             target = safe_task_path(TRASH_DIR, task_id)
1924:         except ValueError as exc:
1925:             raise HTTPException(400, str(exc)) from exc
1926:         if not target.is_dir():
1927:             raise HTTPException(404, "Task khong nam trong thung rac")
1928:         before = directory_size(target)
1929:         shutil.rmtree(target)
1930:     return {"status": "deleted_permanently", "task_id": task_id, "freed_bytes": before}
1931: 
1932: 
1933: @app.post("/tts/library/cleanup")
1934: async def cleanup_storage(req: CleanupRequest):
1935:     allowed = {"previews", "audio_cache", "trash"}
1936:     categories = set(req.categories) & allowed
1937:     candidates: list[Path] = []
1938:     if "previews" in categories and PREVIEW_DIR.exists():
1939:         candidates.extend(item for item in PREVIEW_DIR.iterdir() if item.is_file())
1940:     cache_audio = PROJECT_ROOT / "data" / "cache" / "audio"
1941:     if "audio_cache" in categories and cache_audio.exists():
1942:         candidates.extend(item for item in cache_audio.rglob("*") if item.is_file())
1943:     trash_targets: list[Path] = []
1944:     if "trash" in categories:
1945:         ids = req.task_ids or [item.name for item in TRASH_DIR.iterdir() if item.is_dir()] if TRASH_DIR.exists() else []
1946:         for task_id in ids:
1947:             try:
1948:                 path = safe_task_path(TRASH_DIR, task_id)
1949:             except ValueError as exc:
1950:                 raise HTTPException(400, str(exc)) from exc
1951:             if path.is_dir():
1952:                 trash_targets.append(path)
1953:     reclaimable = sum(item.stat().st_size for item in candidates if item.is_file()) + sum(directory_size(item) for item in trash_targets)
1954:     if req.action != "execute":
1955:         return {"action": "preflight", "reclaimable_bytes": reclaimable, "files": len(candidates), "tasks": len(trash_targets)}
1956:     if not req.confirm:
1957:         raise HTTPException(400, "Can xac nhan truoc khi don dep")
1958:     before = _storage_snapshot()
1959:     async with TASK_MUTATION_LOCK:
1960:         for item in candidates:
1961:             if item.is_file():
1962:                 item.unlink()
1963:         for item in trash_targets:
1964:             shutil.rmtree(item)
1965:     after = _storage_snapshot()
1966:     actual = sum(before[key] - after[key] for key in ("preview_bytes", "trash_bytes") if before[key] >= after[key])
1967:     if "audio_cache" in categories:
1968:         actual += max(0, before["cache_bytes"] - after["cache_bytes"])
1969:     return {"action": "executed", "estimated_bytes": reclaimable, "freed_bytes": actual, "storage": after}
1970: 
1971: 
1972: # V2 integration: the voice worker is API-only.  The user-facing UI is always
1973: # the V2 shell; no TaoGiongDoc frontend is copied, mounted or exposed here.
1974: 
1975: 
```
## modules/voice/taogiongdoc/storage.py
- sha256: 4d933b1acadd5b8cf3eddaa0a80c9b76de162a1dd955660fe98f890da649f58e
- bytes: 3578
### task id validation + safe_task_path + move_task + write_display_name (lines 1-102)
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
## tools/m4_storage_lifecycle.py
- sha256: 8be7c6ccfdecb8d21a9853b847981359564cd6ed86c4bad1865b1fadc4508efc
- bytes: 17922
### preview/cleanup storage lifecycle context (not trash task ops) (lines 1-120)
```python
1: """Maintenance 04 — production storage lifecycle helpers.
2: 
3: Scope guards (all operations):
4:   * workspace-owned paths only, canonicalized and re-checked;
5:   * explicit ownership manifest for every destructive operation;
6:   * no symlink / junction / reparse traversal, no wildcards outside a root;
7:   * bounded file count and bounded time budget, one retry at most;
8:   * RENDER_STATUS and CLEANUP_STATUS are always reported separately.
9: 
10: Read-only audits never delete anything.
11: """
12: 
13: import ctypes
14: import hashlib
15: import json
16: import os
17: import shutil
18: import stat
19: import time
20: from pathlib import Path
21: 
22: MANIFEST_NAME = 'm4-cleanup-manifest.json'
23: RECORD_NAME = 'm4-cleanup-record.json'
24: PREVIEW_RECORD = 'm4-preview-cleanup-record.json'
25: MAX_FILES = 50
26: TIMEOUT_SECONDS = 20
27: FILE_SHARE_READ = 0x00000001
28: FILE_SHARE_WRITE = 0x00000002
29: OPEN_EXISTING = 3
30: FILE_FLAG_NO_FOLLOW = 0x00200000
31: INVALID_HANDLE = -1
32: 
33: 
34: def utc():
35:     return time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())
36: 
37: 
38: def sha256_file(path):
39:     digest = hashlib.sha256()
40:     with open(path, 'rb') as handle:
41:         for block in iter(lambda: handle.read(1024 * 1024), b''):
42:             digest.update(block)
43:     return digest.hexdigest()
44: 
45: 
46: def canonical(path, root):
47:     """Return resolved path only when it stays inside root; else None."""
48:     try:
49:         root_r = Path(root).resolve(strict=True)
50:         p = Path(path)
51:         if p.is_symlink():
52:             return None
53:         if os.name == 'nt' and p.exists():
54:             attrs = ctypes.windll.kernel32.GetFileAttributesW(str(p))
55:             if attrs != INVALID_HANDLE and attrs & 0x00000400:  # REPARSE_POINT
56:                 return None
57:         p_r = p.resolve(strict=False)
58:         if os.name == 'nt':
59:             import ntpath
60:             common = ntpath.commonpath([str(root_r).lower(), str(p_r).lower()])
61:             inside = common == str(root_r).lower()
62:         else:
63:             inside = os.path.commonpath([str(root_r), str(p_r)]) == str(root_r)
64:         return p_r if inside and p_r != root_r else None
65:     except (OSError, ValueError):
66:         return None
67: 
68: 
69: def is_locked(path):
70:     """Windows: a file opened without FILE_SHARE_DELETE is in use."""
71:     if os.name != 'nt':
72:         return False
73:     handle = ctypes.windll.kernel32.CreateFileW(
74:         str(path), 0, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, FILE_FLAG_NO_FOLLOW, None)
75:     if handle == INVALID_HANDLE:
76:         return True
77:     ctypes.windll.kernel32.CloseHandle(handle)
78:     return False
79: 
80: 
81: def _write_json(path, data):
82:     path.parent.mkdir(parents=True, exist_ok=True)
83:     target = path.with_suffix(path.suffix + '.tmp')
84:     target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
85:     os.replace(target, path)
86: 
87: 
88: def _safe_remove(path, root, manifest):
89:     target = canonical(path, root)
90:     if target is None or not target.is_file() or target.is_symlink():
91:         return 'SKIPPED_OUTSIDE_ROOT_OR_NOT_REGULAR'
92:     rel = target.relative_to(Path(root).resolve()).as_posix()
93:     if rel not in manifest.get('paths', []):
94:         return 'SKIPPED_NOT_OWNED'
95:     if is_locked(target):
96:         return 'IN_USE'
97:     try:
98:         target.unlink()
99:         return 'REMOVED'
100:     except OSError:
101:         return 'FAILED'
102: 
103: 
104: # ---------------------------------------------------------------------------
105: # Phase 1 — Render intermediate lifecycle
106: # ---------------------------------------------------------------------------
107: 
108: RENDER_INTERMEDIATES = ('joined.mp4', 'concat.txt')
109: 
110: 
111: def render_finish(out_dir, render_status, final_output=None, owner=None, job_id=None,
112:                   dry_run=False, max_files=MAX_FILES, timeout=TIMEOUT_SECONDS):
113:     """Classify and clean only joined.mp4 / concat.txt owned by a finished job.
114: 
115:     Scene `parts/` are deliberately retained: render_project() reuses them for
116:     incremental resume and failed/cancelled recovery. Final MP4 is never touched.
117:     """
118:     root = Path(out_dir).resolve()
119:     started = time.time()
120:     owned = []
```
## modules/voice/backend/config.py
- sha256: 0a85d04fecfdaa3513243ea0ae454a4eae6e8ded1c19eb6f121f343fa583b29a
- bytes: 12651
### QA output_dir resolved via PathManager; dev uses project data/audio (lines 120-175)
```python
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
```
## modules/voice/backend/backend_paths.py
- sha256: a83b5a210ba8e3a139462b53f507a0cbf9c01104f5e762dbf015b93495395366
- bytes: 6846
### resolve_task_dir/file/audio_path containment (lines 86-120)
```python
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
```
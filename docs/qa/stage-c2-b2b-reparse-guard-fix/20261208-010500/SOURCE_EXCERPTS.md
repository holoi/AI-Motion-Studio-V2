# C2-B2B Reparse Guard Fix - Source Excerpts

## modules/voice/taogiongdoc/storage.py
### safe_task_path reparse guard + move/list_tasks (lines 1-170)
```text
1: """Safe, ID-based storage helpers for TaoGiongDoc task data."""
2: 
3: from __future__ import annotations
4: 
5: import json
6: import os
7: import re
8: import shutil
9: import stat
10: from datetime import datetime, timezone
11: from pathlib import Path
12: 
13: 
14: TASK_ID_RE = re.compile(r"^[0-9a-f]{12}$")
15: 
16: 
17: def valid_task_id(task_id: str) -> str:
18:     if not TASK_ID_RE.fullmatch(task_id or ""):
19:         raise ValueError("Task ID khong hop le")
20:     return task_id
21: 
22: 
23: def _is_reparse_point(path: Path, st: os.stat_result | None = None) -> bool:
24:     """Detect symlink/junction/reparse point without following the final entry."""
25:     try:
26:         if path.is_symlink():
27:             return True
28:     except OSError:
29:         return True
30:     try:
31:         if hasattr(path, "is_junction") and path.is_junction():
32:             return True
33:     except OSError:
34:         return True
35:     if st is None:
36:         try:
37:             st = os.lstat(path)
38:         except FileNotFoundError:
39:             return False
40:         except OSError:
41:             return True
42:     attrs = getattr(st, "st_file_attributes", 0)
43:     reparse_attr = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
44:     if reparse_attr and (attrs & reparse_attr):
45:         return True
46:     # POSIX symlink fallback (lstat mode)
47:     try:
48:         if stat.S_ISLNK(st.st_mode):
49:             return True
50:     except Exception:
51:         return True
52:     return False
53: 
54: 
55: def directory_size(path: Path) -> int:
56:     if not path.exists():
57:         return 0
58:     return sum(item.stat().st_size for item in path.rglob("*") if item.is_file())
59: 
60: 
61: def safe_task_path(root: Path, task_id: str) -> Path:
62:     valid_task_id(task_id)
63:     root = root.resolve()
64:     # Lexical candidate: task ID is already strict [0-9a-f]{12}, but keep explicit.
65:     candidate = root / task_id
66:     if candidate.parent != root:
67:         raise ValueError("Duong dan task khong an toan")
68: 
69:     # Inspect the actual entry itself first (no follow) when it exists.
70:     try:
71:         st = os.lstat(candidate)
72:     except FileNotFoundError:
73:         st = None
74:     except OSError as exc:
75:         raise ValueError("Duong dan task khong an toan") from exc
76: 
77:     if st is not None:
78:         if _is_reparse_point(candidate, st):
79:             raise ValueError("Duong dan task khong an toan")
80:         # Real existing entry: canonical containment must still hold.
81:         try:
82:             resolved = candidate.resolve()
83:         except OSError as exc:
84:             raise ValueError("Duong dan task khong an toan") from exc
85:         if resolved.parent != root or resolved.name != task_id:
86:             raise ValueError("Duong dan task khong an toan")
87:         return resolved
88: 
89:     # Destination may not exist yet (e.g. move target). Allow only a safe lexical
90:     # in-root path; never return a path that resolves to a different task.
91:     try:
92:         resolved = candidate.resolve()
93:     except OSError as exc:
94:         raise ValueError("Duong dan task khong an toan") from exc
95:     if resolved.parent != root or resolved.name != task_id:
96:         raise ValueError("Duong dan task khong an toan")
97:     return resolved
98: 
99: 
100: def read_manifest(task_dir: Path) -> dict:
101:     path = task_dir / "tts_task_manifest.json"
102:     if not path.is_file():
103:         return {}
104:     try:
105:         value = json.loads(path.read_text(encoding="utf-8"))
106:         return value if isinstance(value, dict) else {}
107:     except (OSError, ValueError):
108:         return {}
109: 
110: 
111: def task_summary(task_dir: Path, location: str) -> dict:
112:     manifest = read_manifest(task_dir)
113:     chunks = manifest.get("chunks", [])
114:     files = {}
115:     for name in ("final.wav", "final.mp3", "final.srt"):
116:         file = task_dir / name
117:         if file.is_file():
118:             files[name] = {"size": file.stat().st_size, "url": f"/tts/download_file?path={task_dir.name}/{name}" if location == "active" else None}
119:     created = manifest.get("created_at")
120:     if not created:
121:         created = datetime.fromtimestamp(task_dir.stat().st_ctime, timezone.utc).isoformat()
122:     elif isinstance(created, (int, float)):
123:         created = datetime.fromtimestamp(created, timezone.utc).isoformat()
124:     return {
125:         "task_id": task_dir.name,
126:         "display_name": manifest.get("display_name") or f"Task {task_dir.name}",
127:         "voice_id": manifest.get("voice_id"),
128:         "created_at": created,
129:         "segments": len(chunks),
130:         "duration": manifest.get("duration"),
131:         "status": manifest.get("status", "unknown"),
132:         "size": directory_size(task_dir),
133:         "files": files,
134:         "location": location,
135:         "can_resume": manifest.get("status") in {"paused", "partial", "error", "chunks_done"},
136:     }
137: 
138: 
139: def list_tasks(root: Path, location: str) -> list[dict]:
140:     if not root.exists():
141:         return []
142:     tasks = []
143:     root_resolved = root.resolve()
144:     for item in root.iterdir():
145:         if not TASK_ID_RE.fullmatch(item.name):
146:             continue
147:         try:
148:             st = os.lstat(item)
149:         except OSError:
150:             continue
151:         # Never follow/return symlink/junction/reparse-point task entries.
152:         if _is_reparse_point(item, st):
153:             continue
154:         if not stat.S_ISDIR(st.st_mode):
155:             continue
156:         # Defense in depth: ensure the real entry resolves inside root with same id.
157:         try:
158:             resolved = item.resolve()
159:         except OSError:
160:             continue
161:         if resolved.parent != root_resolved or resolved.name != item.name:
162:             continue
163:         tasks.append(task_summary(item, location))
164:     return sorted(tasks, key=lambda item: item["created_at"], reverse=True)
165: 
166: 
167: def move_task(source_root: Path, target_root: Path, task_id: str) -> tuple[Path, Path]:
168:     source = safe_task_path(source_root, task_id)
169:     target = safe_task_path(target_root, task_id)
170:     if not source.is_dir():
```
## modules/voice/backend/main.py
### trash preflight + cleanup trash guard (lines 1895-2015)
```text
1895: 
1896: 
1897: @app.post("/tts/library/{task_id}/trash")
1898: async def trash_library_task(task_id: str):
1899:     # Validate/contain task_id before any TaskManager manifest read/restore side effect.
1900:     try:
1901:         task_id = _task_id_or_400(task_id)
1902:     except HTTPException:
1903:         raise
1904:     # Preflight real directory entry (reject symlink/junction/reparse) before task_manager.get().
1905:     try:
1906:         safe_task_path(OUTPUT_DIR, task_id)
1907:     except ValueError as exc:
1908:         raise HTTPException(400, str(exc)) from exc
1909:     task = await task_manager.get(task_id)
1910:     if _task_is_busy(task):
1911:         raise HTTPException(409, "Khong the xoa task dang Generate, ghep hoac regenerate")
1912:     async with TASK_MUTATION_LOCK:
1913:         try:
1914:             _, target = move_task(OUTPUT_DIR, TRASH_DIR, task_id)
1915:         except ValueError as exc:
1916:             raise HTTPException(400, str(exc)) from exc
1917:         except FileNotFoundError as exc:
1918:             raise HTTPException(404, "Khong tim thay task") from exc
1919:         except FileExistsError as exc:
1920:             raise HTTPException(409, "Task da co trong thung rac") from exc
1921:         await task_manager.reset(task_id)
1922:     return {"status": "trashed", "task_id": task_id, "size": directory_size(target)}
1923: 
1924: 
1925: @app.post("/tts/library/{task_id}/open-folder")
1926: async def open_library_task_folder(task_id: str):
1927:     try:
1928:         target = safe_task_path(OUTPUT_DIR, task_id)
1929:     except ValueError as exc:
1930:         raise HTTPException(400, str(exc)) from exc
1931:     if not target.is_dir():
1932:         raise HTTPException(404, "Khong tim thay task")
1933:     if os.name != "nt" or not hasattr(os, "startfile"):
1934:         raise HTTPException(501, "Mo thu muc chi ho tro launcher Windows")
1935:     os.startfile(str(target))
1936:     return {"status": "opened"}
1937: 
1938: 
1939: @app.post("/tts/library/{task_id}/restore")
1940: async def restore_library_task(task_id: str):
1941:     async with TASK_MUTATION_LOCK:
1942:         try:
1943:             _, target = move_task(TRASH_DIR, OUTPUT_DIR, task_id)
1944:         except ValueError as exc:
1945:             raise HTTPException(400, str(exc)) from exc
1946:         except FileNotFoundError as exc:
1947:             raise HTTPException(404, "Khong tim thay task trong thung rac") from exc
1948:         except FileExistsError as exc:
1949:             raise HTTPException(409, "Task dang ton tai trong thu vien") from exc
1950:     return {"status": "restored", "task": task_summary(target, "active")}
1951: 
1952: 
1953: @app.delete("/tts/library/{task_id}/permanent")
1954: async def permanently_delete_library_task(task_id: str, confirm: bool = Query(False)):
1955:     if not confirm:
1956:         raise HTTPException(400, "Can xac nhan xoa vinh vien")
1957:     async with TASK_MUTATION_LOCK:
1958:         try:
1959:             target = safe_task_path(TRASH_DIR, task_id)
1960:         except ValueError as exc:
1961:             raise HTTPException(400, str(exc)) from exc
1962:         if not target.is_dir():
1963:             raise HTTPException(404, "Task khong nam trong thung rac")
1964:         before = directory_size(target)
1965:         shutil.rmtree(target)
1966:     return {"status": "deleted_permanently", "task_id": task_id, "freed_bytes": before}
1967: 
1968: 
1969: @app.post("/tts/library/cleanup")
1970: async def cleanup_storage(req: CleanupRequest):
1971:     allowed = {"previews", "audio_cache", "trash"}
1972:     categories = set(req.categories) & allowed
1973:     candidates: list[Path] = []
1974:     if "previews" in categories and PREVIEW_DIR.exists():
1975:         candidates.extend(item for item in PREVIEW_DIR.iterdir() if item.is_file())
1976:     cache_audio = AUDIO_CACHE_DIR
1977:     if "audio_cache" in categories and cache_audio.exists():
1978:         candidates.extend(item for item in cache_audio.rglob("*") if item.is_file())
1979:     trash_targets: list[Path] = []
1980:     if "trash" in categories:
1981:         # When task_ids explicitly provided: validate each (fail-closed) and reject unsafe entries.
1982:         # When cleaning all: enumerate names but skip unsafe/non-canonical entries (never resolve/delete target).
1983:         if req.task_ids:
1984:             ids = req.task_ids
1985:             strict = True
1986:         else:
1987:             ids = [item.name for item in TRASH_DIR.iterdir()] if TRASH_DIR.exists() else []
1988:             strict = False
1989:         for task_id in ids:
1990:             try:
1991:                 valid_task_id(task_id)
1992:             except ValueError as exc:
1993:                 if strict:
1994:                     raise HTTPException(400, str(exc)) from exc
1995:                 continue
1996:             try:
1997:                 path = safe_task_path(TRASH_DIR, task_id)
1998:             except ValueError as exc:
1999:                 if strict:
2000:                     raise HTTPException(400, str(exc)) from exc
2001:                 continue
2002:             # Only real existing directories; safe_task_path already rejects reparse/symlink/junction.
2003:             try:
2004:                 st = os.lstat(path)
2005:             except OSError:
2006:                 continue
2007:             if not path.is_dir() or path.is_symlink():
2008:                 if strict:
2009:                     raise HTTPException(400, "Duong dan task khong an toan")
2010:                 continue
2011:             # Extra guard: reject reparse-point attribute even if surfaced oddly.
2012:             attrs = getattr(st, "st_file_attributes", 0)
2013:             if attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
2014:                 if strict:
2015:                     raise HTTPException(400, "Duong dan task khong an toan")
```
## docs/qa/stage-c2-b2b-symlink-audit/20261208-001500/SYMLINK_JUNCTION_AUDIT_REPORT.md
### prior audit result reference (lines 1-80)
```text
1: # C2-B2B Symlink/Junction Safety Audit (Read-only source audit + real temp FS tests)
2: 
3: - Run: `20261208-001500`
4: - Repo: `D:\AI-Motion-Studio-V2` (master @ `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`)
5: - Mode: READ-ONLY source audit + real temporary filesystem tests. **No source/config/test changes.**
6: - No production Trash/Cache touched. No API calls. No worker/8130/TTS/FFmpeg/render.
7: 
8: ## Scope (only)
9: 
10: - `modules/voice/taogiongdoc/storage.py`: `safe_task_path()`, `move_task()`
11: - `modules/voice/backend/main.py`: `permanently_delete_library_task()`, `cleanup_storage()` trash branch, `restore_library_task()`
12: - Direct helpers used by those flows.
13: 
14: Not re-audited: Task/Audio, WAV restore, Path Manager, Trash/Cache routing, full repo.
15: 
16: ## Source audit (key logic)
17: 
18: `storage.safe_task_path(root, task_id)` (`storage.py:27-33`):
19: - validates `TASK_ID_RE` (`^[0-9a-f]{12}$`)
20: - `root = root.resolve()`
21: - `candidate = (root / task_id).resolve()`  (**follows symlink/junction/reparse target**)
22: - accepts only if `candidate.parent == root`
23: - returns `candidate` (the **resolved** path, not the original link path)
24: 
25: `move_task()` (`storage.py:82-91`): uses `safe_task_path` for both source and target; rejects if target exists; then `shutil.move(str(source), str(target))` on resolved paths.
26: 
27: `permanently_delete_library_task()` (`main.py:1917-1930`): `safe_task_path(TRASH_DIR, task_id)` -> 404 if missing/not dir -> `shutil.rmtree(target)`.
28: 
29: `cleanup_storage()` trash (`main.py:1943-1964`): for selected/iterated task ids, `safe_task_path(TRASH_DIR, task_id)` then `shutil.rmtree(item)`.
30: 
31: `restore_library_task()` (`main.py:1903-1914`): `move_task(TRASH_DIR, OUTPUT_DIR, task_id)`.
32: 
33: ## Real Windows temp-fs tests (executed)
34: 
35: Temp base: `%TEMP%\opencode_c2b2b_symlink_audit` (created and cleaned by test; external sentinel checked before/after). Two independent roots: `temporary_trash_root` / `temporary_external_root`. Task IDs are 12-hex. Cleanup removed junctions/symlinks before deleting roots; external sentinel remained intact.
36: 
37: Raw logs: `TEST_LOGS/real_link_tests.jsonl`, `TEST_LOGS/console.txt`.
38: 
39: ### Results
40: 
41: | Case | Result |
42: |---|---|
43: | A. Normal real directory | **PASS** |
44: | B. Directory symlink -> sibling inside trash | **NOT_VERIFIED** (WinError 1314 privilege not held; no mutation) |
45: | C. Windows Junction -> sibling inside trash | **FAIL ? SIBLING_JUNCTION_DELETE_RISK** |
46: | D1. Directory symlink -> outside trash root | **NOT_VERIFIED** (WinError 1314) |
47: | D2. Windows Junction -> outside trash root | **PASS** (rejected by safe_task_path; no mutation; sentinel intact) |
48: | E1. Restore normal dir | **PASS** |
49: | E2. Restore symlink sibling source | **NOT_VERIFIED** (WinError 1314) |
50: | E3. Restore junction sibling source | **FAIL ? SIBLING_JUNCTION_MOVE_RISK** |
51: | E4. Restore symlink outside source | **NOT_VERIFIED** (WinError 1314) |
52: | F1. Cleanup trash junction sibling | **FAIL ? SIBLING_JUNCTION_DELETE_RISK** |
53: | F2. Cleanup trash symlink sibling | **NOT_VERIFIED** (WinError 1314) |
54: 
55: External sentinel final: **present, unchanged** (`EXTERNAL_SAFE`).
56: 
57: ## Critical finding (FAIL)
58: 
59: ### SIBLING_JUNCTION_DELETE_RISK / MOVE_RISK (Windows Junction)
60: 
61: Because `safe_task_path()` does `candidate.resolve()` then checks only `candidate.parent == root`, a junction named as a valid task id that points to a *sibling real task directory inside the same trash root* resolves to that sibling. The resolved sibling's parent is still the same root, so the helper **accepts** it and returns the **sibling's real path**.
62: 
63: Observed (real test):
64: - **C (permanent delete path):** requested delete of junction task `cccc3333dddd` (A) which pointed to real sibling `dddd3333eeee` (B, had sentinel). `safe_task_path` accepted and returned B's resolved path. `shutil.rmtree(target)` deleted **B**. B sentinel lost. Wrong task deleted.
65: - **E3 (restore/move path):** junction source A resolved to sibling B; `shutil.move` moved **B** to destination as `A` (`dst/ddee3344ff00` became real dir with B's content; B removed from source). Wrong object moved/renamed; source task identity corrupted.
66: - **F1 (cleanup trash loop):** both junction A and real B were iterated; both resolved to B's real path (targets contained B twice). First `rmtree` deleted B; second errored ENOENT. B sentinel lost.
67: 
68: This confirms the risk is real on Windows with Junctions (no admin privilege required; junction creation succeeded).
69: 
70: ### Why outside-root junction was safe
71: D2: junction to external root resolved outside trash root; `parent==root` was false; helper rejected (`ValueError: Duong dan task khong an toan`). External sentinel intact.
72: 
73: ### Symlink cases
74: Directory symlink creation failed with `WinError 1314 A required privilege is not held by the client` in this environment. No symlink mutation was performed. **Symlink sibling/outside cases are NOT_VERIFIED** (not PASS).
75: 
76: ## Root cause
77: 
78: `safe_task_path()` validates containment of the *resolved target* but does not reject when the input path component is itself a reparse point/symlink/junction whose resolved target is a different object. For sibling-inside-root links, resolved target passes parent==root, so the helper authorizes mutation of the wrong object.
79: 
80: ## Risk classification
```
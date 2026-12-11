# C2-B2B QA Root Routing Fix - Source Excerpts

## modules/voice/backend/config.py
- sha256: 0a85d04fecfdaa3513243ea0ae454a4eae6e8ded1c19eb6f121f343fa583b29a
- bytes: 12651
### resolve_voice_backend_paths trash/cache roots (existing, reused) (lines 60-150)
```python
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
```
### hf cache + side effects (existing) (lines 311-326)
```python
311:     hf_dir = Path(_VOICE_PATHS["hf_cache_dir"])
312:     hf_hub = hf_dir / "hub"
313:     hf_hub.mkdir(parents=True, exist_ok=True)
314:     os.environ["HF_HOME"] = str(hf_dir)
315:     os.environ["HUGGINGFACE_HUB_CACHE"] = str(hf_hub)
316:     if get_use_mirror():
317:         os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
318:     else:
319:         os.environ.pop("HF_ENDPOINT", None)
320: 
321: 
322: # Apply side effects after validation.
323: _ensure_config_side_effects(_VOICE_PATHS)
324: setup_hf_env()
```
## modules/voice/backend/main.py
- sha256: 2bf0a935745d5ccd073522d359c28bce42d1c7da3cf30e99f07a9b590a2af831
- bytes: 87706
### resolved TRASH_DIR/CACHE_DIR/AUDIO_CACHE_DIR/PREVIEW_DIR (lines 120-170)
```python
120: SPEED_PRESETS = {"very_slow": 0.80, "slow": 0.90, "natural": 1.00, "fast": 1.10, "very_fast": 1.20}
121: PAUSE_PRESETS = {
122:     "short": {",": 0.12, ".": 0.25, "linebreak": 0.40},
123:     "normal": {",": 0.25, ".": 0.50, "linebreak": 0.80},
124:     "long": {",": 0.40, ".": 0.80, "linebreak": 1.30},
125:     "very_long": {",": 0.60, ".": 1.20, "linebreak": 2.00},
126: }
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
### _storage_snapshot + library + trash routing (lines 1820-1875)
```python
1820: 
1821: @app.delete("/tts/history/{history_id}")
1822: async def delete_history(history_id: str):
1823:     history = []
1824:     if HISTORY_FILE.exists():
1825:         try:
1826:             history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
1827:         except Exception:
1828:             pass
1829:     history = [h for h in history if h.get("id") != history_id]
1830:     HISTORY_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
1831:     return {"status": "deleted"}
1832: 
1833: 
1834: @app.delete("/tts/history")
1835: async def clear_history():
1836:     HISTORY_FILE.write_text("[]", encoding="utf-8")
1837:     return {"status": "cleared"}
1838: 
1839: 
1840: def _task_is_busy(task: dict | None) -> bool:
1841:     if not task:
1842:         return False
1843:     if str(task.get("task_id", "")) in BUSY_TASKS:
1844:         return True
1845:     if task.get("status") in {"processing", "merging"}:
1846:         return True
1847:     return any(chunk.get("status") == "generating" for chunk in task.get("chunks", []))
1848: 
1849: 
1850: def _storage_snapshot() -> dict:
1851:     active_bytes = directory_size(OUTPUT_DIR)
1852:     preview_bytes = directory_size(PREVIEW_DIR)
1853:     trash_bytes = directory_size(TRASH_DIR)
1854:     cache_bytes = directory_size(CACHE_DIR)
1855:     # Shared immutable model source root (not a QA cleanup target).
1856:     model_bytes = directory_size(PROJECT_ROOT / "TTS_Resource")
1857:     safe_cleanup = preview_bytes + directory_size(AUDIO_CACHE_DIR) + trash_bytes
1858:     return {
1859:         "audio_bytes": max(0, active_bytes - preview_bytes),
1860:         "preview_bytes": preview_bytes,
1861:         "cache_bytes": cache_bytes,
1862:         "trash_bytes": trash_bytes,
1863:         "model_bytes": model_bytes,
1864:         "safe_cleanup_bytes": safe_cleanup,
1865:     }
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
```
### cleanup uses AUDIO_CACHE_DIR/TRASH_DIR (lines 1930-1975)
```python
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
## tools/path_manager.py
- sha256: d887e8a87a78b2363f72c02849ded77f8dd5648c63a50f9ff3c920a39c005abe
- bytes: 18427
### voice_trash_root/voice_cache_root QA mappings (lines 175-215)
```python
175:         "render_jobs_root": ("v2", "render", "jobs"),
176:         "output_root": ("v2", "output"),
177:         # voice mutable/runtime data
178:         "voice_data_root": ("modules", "voice", "data"),
179:         "voice_audio_root": ("modules", "voice", "data", "audio"),
180:         "voice_trash_root": ("modules", "voice", "data", "trash"),
181:         "voice_preview_cache_root": ("modules", "voice", "data", "audio", "_preview"),
182:         "voice_cache_root": ("modules", "voice", "data", "cache"),
183:         "voice_hf_cache_root": ("modules", "voice", "data", "huggingface"),
184:         "voice_custom_dict_root": ("modules", "voice", "data", "custom_dict"),
185:         "voice_settings_file": ("modules", "voice", "data", "settings.json"),
186:         "voice_registry_file": ("modules", "voice", "registry", "voices.json"),
187:         "voice_logs_root": ("modules", "voice", "logs"),
188:         # runtime / temp
189:         "run_root": ("run",),
190:         "voice_worker_state_file": ("run", "voice-service.json"),
191:         "voice_worker_log_file": ("run", "voice.log"),
192:         "projects_lock_file": ("v2", "projects", ".m5-projects.lock"),
193:     }
194: 
195:     # For QA mode, mutable paths are remapped under <qa_root>/<run_id>/...
196:     # The relative layout keeps the same semantic shape to ease future integration.
197:     _MUTABLE_REL_QA: Dict[str, Tuple[str, ...]] = {
198:         "projects_root": ("v2", "projects"),
199:         "projects_trash_root": ("v2", "projects", ".trash"),
200:         "director_projects_root": ("v2", "data", "director", "projects"),
201:         "scene_compositions_root": ("v2", "scenes"),
202:         "scene_audio_root": ("v2", "scenes", "audio"),
203:         "render_root": ("v2", "render"),
204:         "render_director_root": ("v2", "render", "director"),
205:         "render_jobs_root": ("v2", "render", "jobs"),
206:         "output_root": ("v2", "output"),
207:         "voice_data_root": ("modules", "voice", "data"),
208:         "voice_audio_root": ("modules", "voice", "data", "audio"),
209:         "voice_trash_root": ("modules", "voice", "data", "trash"),
210:         "voice_preview_cache_root": ("modules", "voice", "data", "audio", "_preview"),
211:         "voice_cache_root": ("modules", "voice", "data", "cache"),
212:         "voice_hf_cache_root": ("modules", "voice", "data", "huggingface"),
213:         "voice_custom_dict_root": ("modules", "voice", "data", "custom_dict"),
214:         "voice_settings_file": ("modules", "voice", "data", "settings.json"),
215:         "voice_registry_file": ("modules", "voice", "registry", "voices.json"),
```
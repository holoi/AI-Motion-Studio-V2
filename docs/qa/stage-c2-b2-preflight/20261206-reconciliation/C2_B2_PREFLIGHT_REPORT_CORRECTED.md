# C2-B2 Preflight Report ? Voice Backend Runtime Path Audit & Safe Implementation Plan

## 1) Status

> **Reconciliation note (20261206-reconciliation):** This corrected report fixes line-count and dirty-diff summary inconsistencies found in the original preflight report. Original evidence remains unchanged in `../20261206-185105/`.

- **C2-B2 Preflight: PASS (audit + plan only).**
- **No code changed.** No runtime files modified by this preflight. No imports/execution of voice backend. No worker/server/TTS/model download/render/FFmpeg/taskkill.
- `modules/voice/backend/main.py` was confirmed **pre-existing dirty (unstaged)** before audit and was **not modified**.

## 2) Mandatory pre-audit dirty-state check (main.py)
Evidence: `GIT_BEFORE.txt`, `MAIN_PY_EXISTING_DIFF.txt`, `MAIN_PY_EXISTING_DIFF_CACHED.txt`, `MAIN_PY_EXISTING_DIFF_AUDIT.md`.

- `git status --short` showed ` M modules/voice/backend/main.py` (unstaged). Also many other unrelated dirty/untracked files existed (pre-existing worktree state).
- `git diff --name-only -- modules/voice/backend/main.py` => `modules/voice/backend/main.py`.
- `git diff --cached --name-only -- modules/voice/backend/main.py` => empty.
- Classification: **PRE-EXISTING / ORIGIN NOT VERIFIED** (not C2-B1; C2-B1 only touched `modules/voice/backend/config.py` + C2-B1 test/evidence).

### Existing unstaged main.py diff summary (corrected; evidence = `MAIN_PY_EXISTING_DIFF.txt`)
The actual unstaged Git diff shows only:
- Adds `import m4_storage_lifecycle`.
- Extends config import with `PREVIEW_CACHE_MAX_BYTES`, `PREVIEW_CACHE_MAX_AGE_SECONDS`, `PREVIEW_CACHE_MAX_FILES`.
- In `preview_tts()` (`/api/preview` flow): after exporting preview audio, calls `m4_storage_lifecycle.preview_plan(...)` / `preview_apply(...)` with `protected=[preview_filename]` and `max_files=PREVIEW_CACHE_MAX_FILES`; on exception logs warning.
- `preview_apply(...)` writes cleanup record to hardcoded `PROJECT_ROOT / "data" / "cache" / "m4-preview-cleanup-record.json"`.

**Not evidenced by the Git diff** (therefore must NOT be claimed as added by this dirty diff): `PREVIEW_DIR` constant, `PREVIEW_FILE_RE`, `cleanup_preview_cache()`, `POST /api/preview/cleanup` endpoint, regex validation in `/api/preview/{filename}`. These may exist in working-tree source or HEAD for other reasons; origin/attribution is **NOT VERIFIED** by this preflight.

**Risk in pre-existing diff (confirmed):** hardcoded production project-cache write `PROJECT_ROOT/data/cache/m4-preview-cleanup-record.json` (UNMAPPED, escapes voice QA root).

## 3) Sources audited (static only)
- `modules/voice/backend/main.py` (working tree, current source of truth)
- `modules/voice/backend/config.py` (post C2-B1)
- `tools/path_manager.py`
- `tools/m5_voice_service.py`, `tools/m5_voice_proxy.py` (C2-A block context)
- `docs/architecture/PATH_MANAGER_DESIGN.md`
- C2 preflight evidence: `docs/qa/stage-c2-preflight/20261206-120000/*`
- C2-B1 evidence: `docs/qa/stage-c2-b1-voice-backend-config/20261206-114956/*`

No module imports were performed for audit (config/main import have side effects).

## 4) main.py inventory (static)
- File size: 1957 lines (consistent with `MAIN_PY_FUNCTION_INVENTORY.json` / `_scan.json` total_lines=1957).
- Endpoints detected: 44 (`@app.get/post/delete...`).
- Functions/handlers scanned: 79 top-level defs + module scope.
- Filesystem/subprocess/temp/path-operation findings (regex + line review): 70 raw scan findings; condensed into 52 matrix operation rows (see `../20261206-reconciliation/SCAN_TO_MATRIX_RECONCILIATION.json`).
See `MAIN_PY_FUNCTION_INVENTORY.json` and `_scan.json`.

## 5) Filesystem operation audit (required)
Full matrix: `FILESYSTEM_OPERATION_MATRIX.json` (line-referenced). Required columns included:
`function_or_endpoint, operation, current_path, read_write_type, config_source, path_manager_key, qa_target, risk, status`.

### High-risk / blocker findings
1. **Hardcoded LOG_DIR mkdir on import** (`main.py:64`, `PROJECT_ROOT/modules/voice/logs`) ? bypasses config/PathManager; QA would create production logs. (`voice_logs_root` exists but not used).
2. **Hardcoded preview cleanup record write** (pre-existing dirty diff, confirmed): `PROJECT_ROOT/data/cache/m4-preview-cleanup-record.json` in `preview_tts()` retention apply call ? UNMAPPED, production fallback, escapes voice data root. (Original report overstated diff contents; see corrected diff audit.)
3. **Model/resource download path mutates source models** (`_download_resource`, uses `get_resource_dir()` / source models): mkdir + download/write into source model tree. **Must remain blocked in QA / no-download.**
4. **`open_folder` endpoint** accepts user path and does mkdir + subprocess open ? arbitrary path risk; needs strict allowlist/containment or QA disable.
5. **Config helper side effects under source models**: `get_resource_dir()`, `get_voices_dir()`, `set_resource_dir()` mkdir/write in source/immutable model/settings areas (see config helper audit).
6. **Recursive delete/trash operations need containment proof**: `permanently_delete_library_task` (`shutil.rmtree`), `cleanup_storage` unlink/rmtree over preview/cache/trash candidates. TRASH_DIR/cache_audio exact roots need line-confirmation before implementation.
7. **Path-param traversal/containment risk**: `voice_audio` serves `OUTPUT_DIR/filename` where filename is path param; task_id joins also lack explicit containment guard in helper.

### Areas partially mapped by C2-B1 config (but still need main.py integration/hardening)
- Task/audio outputs (`OUTPUT_DIR`/`task_dir`), history JSON (`OUTPUT_DIR/generation_history.json`), segments/meta, export/reset/download: follow `config.OUTPUT_DIR` (now QA-resolvable by C2-B1) but main.py still owns path joins and deletion behavior.
- Custom dict (`CUSTOM_DICT_DIR`) reads/writes including pause config and CSV ops: follow config path.
- Settings/mirror/resource helpers: path resolution improved by C2-B1, but helper semantics still include side effects/env mutation.
- Worker-error log truncation uses `DATA_DIR/'worker-error.log'` (config-mapped) but policy/key ambiguous vs `voice_logs_root`.

## 6) Config helper side effect audit
See `CONFIG_HELPER_SIDE_EFFECT_AUDIT.json`.
- `setup_hf_env`: mkdir HF cache dirs + env mutation; C2-B1 contains paths, but still side-effecting.
- `get_resource_dir` / `get_voices_dir`: **mkdir under source models dir** (immutable) ? side-effect risk.
- `set_resource_dir`: **mkdir + settings write + env/path mutation semantics**; rejects non-internal but still risky/blocker for QA.
- `get_use_mirror` / `set_use_mirror`: settings read/write + HF_ENDPOINT env mutation.
- `_ensure_config_side_effects`: C2-B1 foundation; safe only when QA config valid (fail-closed).

## 7) PathManager mapping / gaps
See `PATH_MANAGER_MAPPING.json`.

Mapped by C2-B1 config: `voice_data_root`, `voice_audio_root`, `voice_custom_dict_root`, `voice_settings_file`, `source_voice_models_dir`, `voice_hf_cache_root`, `voice_cache_root`, `voice_logs_root` (available), `voice_trash_root` (available).

Unmapped/hardcoded in main.py (must fix in implementation slices):
- `LOG_DIR` hardcoded to project modules/voice/logs (should use config/path manager key).
- `PROJECT_ROOT/data/cache/m4-preview-cleanup-record.json` hardcoded (needs QA-contained key/policy).
- `TRASH_DIR` / `cache_audio` exact sources need confirmation then mapping to `voice_trash_root` / `voice_cache_root`.
- `open_folder` user path needs allowlist/containment policy or QA disable.

Policy/key decisions needed before coding:
- Preview cleanup record location/key (QA-contained).
- Worker-error log location (DATA_DIR vs voice_logs_root).
- Temp ffmpeg workdir policy (OS temp ok if outputs contained).
- `open_folder` policy (deny in QA / strict allowlist).
- Path param containment (`task_id`, filename/path) for all file joins.

## 8) Proposed safe implementation slices (plan only ? NOT IMPLEMENTED)

### C2-B2A ? Task/audio output + path containment guards
- Scope: `task_dir`, `voice_audio`, `download_file`, `export_srt`, `reset_task`, `delete_task`, segments/meta helpers; add containment checks for task_id/filename.
- Files allowed: `modules/voice/backend/main.py` (+ tests/evidence only; config/path_manager only if strictly needed).
- Keys: `voice_audio_root` (existing), possibly `voice_data_root`.
- Tests: path resolution/containment with temp dirs, traversal rejection, QA root confinement, no production writes.
- Must fail-closed: invalid QA config, path traversal/escape, unresolved QA root.
- Not opened: model download, preview cleanup record outside scope except where required, trash permanent delete.

### C2-B2B ? Preview/cache/history/log path integration
- Scope: `PREVIEW_DIR`/preview endpoints/cleanup, history file ops, `LOG_DIR` hardcode removal, worker-error log location decision.
- Files allowed: `main.py` (+ maybe small path-manager key addition only if justified), tests/evidence.
- Keys: `voice_preview_cache_root`, `voice_audio_root`, `voice_logs_root`/`voice_data_root`, new key/policy for preview cleanup record.
- Tests: QA preview/history/log writes stay in QA root; hardcoded project cache record eliminated; no prod data/cache writes.
- Must fail-closed: missing key/policy for cleanup record in QA, invalid paths.
- Not opened: model download, open_folder arbitrary path.

### C2-B2C ? Trash/restore/custom dict/registry integration
- Scope: `cleanup_storage`, `permanently_delete_library_task`, trash dir resolution, custom dict CSV/pause flows, any registry path usage in main.py.
- Files allowed: `main.py`, tests/evidence.
- Keys: `voice_trash_root`, `voice_custom_dict_root`, `voice_cache_root`, `voice_preview_cache_root`.
- Tests: delete/rmtree/unlink containment, no prod trash/custom_dict mutation, traversal-safe IDs.
- Must fail-closed: unknown/uncontained delete target.
- Not opened: model download.

### C2-B2D ? Download/model management & remaining risky endpoints
- Scope: `_download_resource`, model status/open resource folder, `open_folder`, `set_resource_dir`/mirror settings semantics, HF env side effects.
- Files allowed: `main.py`, possibly `config.py`/path manager **only with explicit plan** (separate approval), tests/evidence.
- Keys: `source_voice_models_dir` (immutable), `voice_settings_file`, `voice_hf_cache_root`.
- Tests: QA blocks model download/mutation of source models; settings writes confined; open_folder denied/allowlisted.
- Must fail-closed: any QA model download, any source-model mutation, arbitrary path open/mkdir.
- Not opened: real worker start (C2-A block remains).

## 9) Safety / compliance
- No runtime code changed. No `config.py`/PathManager/service/proxy edits.
- No voice backend import/execution. No tests run that import/start backend.
- No worker/server/TTS/audio/model download/compile/render/FFmpeg/taskkill.
- No production data read/write/delete/cleanup performed.
- Pre-existing dirty `main.py` preserved.

## 10) Acceptance decision
**PASS (C2-B2 Preflight audit/plan only).**

Caveats (must remain explicit):
- Voice backend is **NOT fully isolated**.
- QA worker start remains **BLOCKED** (C2-A guard).
- Stage 1B remains **BLOCKED**.
- This preflight is static audit; line-level confirmation is still required at implementation time for `TRASH_DIR`/`cache_audio` exact definitions and any dynamic path constructions not matched by regex.

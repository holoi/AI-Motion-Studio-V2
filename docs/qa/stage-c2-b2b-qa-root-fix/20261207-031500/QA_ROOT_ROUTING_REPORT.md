# C2-B2B QA Root Routing Hotfix Report

- Stage: `C2-B2B-QA-ROOT-FIX` (narrow implementation + targeted tests)
- Run: `20261207-031500`
- Repo: `D:\AI-Motion-Studio-V2`
- Branch: `master`
- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`

## Scope (narrow)

Only fixed confirmed QA production path leaks from `docs/qa/stage-c2-b2b-trash-path-audit/20261207-024500/`:
- `TRASH_DIR` hardcoded to production in `modules/voice/backend/main.py`
- audio cache cleanup/snapshot hardcoded to production cache paths in `modules/voice/backend/main.py`

No changes to `backend_paths.py`, `tools/path_manager.py`, `tts_engine.py`, `storage.py`, `m5_dialogue.py`, voice registry, custom dict, model download, or unrelated modules. No config.py contract change required (reused existing `VOICE_PATHS` keys).

## Existing config contract reused (verified)

`modules/voice/backend/config.py` already exposes (QA-resolved via PathManager when QA mode):
- `VOICE_PATHS["trash_dir"]` = `pm.get("voice_trash_root")` (QA) / `data_dir/"trash"` (dev default) / `modules/voice/data/trash` (dev pm branch)
- `VOICE_PATHS["cache_dir"]` = `pm.get("voice_cache_root")` (QA: `<qa_run>/modules/voice/data/cache`)
- `VOICE_PATHS["mode"]`, `VOICE_PATHS["qa_root"]`, `VOICE_PATHS["run_id"]`
- QA config resolves and validates containment under QA run root and `mkdir`s side-effect dirs (including `trash_dir`, `cache_dir`).

`tools/path_manager.py` mapping (verified): `voice_trash_root = modules/voice/data/trash`, `voice_cache_root = modules/voice/data/cache` (QA + dev maps).

**Cache structure (verified, not guessed):** cache root is `voice_cache_root` (`.../cache`). Audio-cache cleanup legacy path was `.../cache/audio` (subdir). Snapshot previously counted whole `.../cache` and safe-cleanup counted `.../cache/audio` + trash + previews. Fix preserves this split: `CACHE_DIR` = cache root (for cache_bytes), `AUDIO_CACHE_DIR` = cache root + `audio` (for cleanup/safe-cleanup only).

## Implementation

File changed (new diff only): `modules/voice/backend/main.py`

1. Added `_resolve_voice_runtime_dir(key, legacy, *, qa_suffix="")`:
   - Dev/dev-empty mode: returns exact legacy path (no behavior change).
   - QA mode: requires `VOICE_PATHS[key]` present, string, absolute; resolves `base/qa_suffix`; enforces canonical containment under `<qa_root>/<run_id>` when available; **fail-closed** on missing/invalid/escaped config; **no fallback to production**.
   - Invalid mode: fail-closed.
2. Replaced hardcoded globals:
   - `TRASH_DIR = _resolve_voice_runtime_dir("trash_dir", PROJECT_ROOT/"data"/"trash"/"tasks", qa_suffix="tasks")`
   - `CACHE_DIR = _resolve_voice_runtime_dir("cache_dir", PROJECT_ROOT/"data"/"cache")`
   - `AUDIO_CACHE_DIR = _resolve_voice_runtime_dir("cache_dir", PROJECT_ROOT/"data"/"cache"/"audio", qa_suffix="audio")`
   - `PREVIEW_DIR` unchanged (`OUTPUT_DIR/_preview`, OUTPUT_DIR already QA-routed).
3. `_storage_snapshot()` now uses QA-routed `TRASH_DIR`, `CACHE_DIR`, `AUDIO_CACHE_DIR`:
   - `trash_bytes` = QA trash in QA mode
   - `cache_bytes` = QA cache root in QA mode (same scope as before: whole cache root)
   - `safe_cleanup_bytes` = preview + QA `AUDIO_CACHE_DIR` + QA trash
   - `model_bytes` still reads `PROJECT_ROOT/"TTS_Resource"` (shared immutable model source; not cleanup target; unchanged)
4. `cleanup_storage()` audio_cache branch now uses `AUDIO_CACHE_DIR` (not hardcoded prod). Trash branch already uses `TRASH_DIR` global, now QA-routed.
5. All trash flows use the same resolved `TRASH_DIR`: `audio_library`, `_storage_snapshot`, `trash_library_task`, `restore_library_task`, `permanently_delete_library_task`, `cleanup_storage` trash.

## Trash/Cache path matrix (required)

| Path/flow | Development (preserved exact) | QA (resolved) | Fail-closed | Prod fallback |
|---|---|---|---|---|
| TRASH_DIR | `PROJECT_ROOT/data/trash/tasks` | `VOICE_PATHS[trash_dir]/tasks` under QA run root | yes | no |
| CACHE_DIR (snapshot scope) | `PROJECT_ROOT/data/cache` | `VOICE_PATHS[cache_dir]` under QA run root | yes | no |
| AUDIO_CACHE_DIR (cleanup scope) | `PROJECT_ROOT/data/cache/audio` | `VOICE_PATHS[cache_dir]/audio` under QA run root | yes | no |
| audio_library trash list | uses TRASH_DIR | QA TRASH_DIR | yes | no |
| trash move destination | uses TRASH_DIR | QA TRASH_DIR | yes | no |
| restore source | uses TRASH_DIR | QA TRASH_DIR | yes | no |
| permanent delete | uses TRASH_DIR | QA TRASH_DIR | yes | no |
| cleanup trash | uses TRASH_DIR | QA TRASH_DIR | yes | no |
| cleanup audio_cache | uses AUDIO_CACHE_DIR | QA AUDIO_CACHE_DIR | yes | no |
| snapshot trash/cache/safe_cleanup | TRASH_DIR/CACHE_DIR/AUDIO_CACHE_DIR | QA-routed | yes | no |

## Tests (targeted, temp roots only)

No production data touched. No real Trash/Restore/Delete API on production. No worker/8130/TTS/FFmpeg/render.

1. `py -3 -m unittest -v tools.tests.test_c2b2b_qa_root_routing` ? **PASS (4/4)**
   - static: no hardcoded prod trash/cache in ops; new resolver used
   - QA routing/import with heavy deps stubbed: TRASH_DIR/CACHE_DIR/AUDIO_CACHE_DIR/PREVIEW_DIR resolve under temp QA run root; trash endswith `tasks`; audio cache endswith `audio`; temp production sentinel files untouched
   - dev legacy paths preserved (static contract)
   - missing QA config fails closed (resolver raises, no prod fallback)
2. `py -3 -m unittest -v tools.tests.test_c2b2b_qa_root_routing_ops` ? **PASS (1/1)**
   - temp QA root + temp prod sentinel root (both temp, not real prod dirs)
   - QA active task moved to QA trash; QA trash restored to QA active; restore-overwrite blocked (FileExistsError, matches existing contract)
   - permanent delete removed only QA trash task (safe_task_path + rmtree pattern)
   - audio cache cleanup deleted only QA `AUDIO_CACHE_DIR` file; QA cache-root sibling kept (scope check); prod cache/trash sentinels unchanged
   - snapshot reflects QA dirs/sizes

## Explicit confirmations

- Development Trash path preserved exactly: `PROJECT_ROOT/data/trash/tasks` ? YES (static + resolver contract).
- Development audio cache path preserved exactly: `PROJECT_ROOT/data/cache/audio` ? YES.
- No QA->prod fallback ? YES (fail-closed resolver).
- No automatic migration/copy of prod trash/cache to QA ? YES.
- No manifest format / API response schema change ? YES.
- No production data moved/deleted ? YES (temp-only tests).
- Existing dirty/unrelated files preserved.

## Status (as requested)

- Task/Audio path isolation: **SCOPED PASS**.
- WAV restore: **SCOPED PASS**.
- Trash/Cache QA isolation: **PENDING FIX -> SCOPED PASS (targeted; QA runtime worker not proven)**.
- Voice Backend isolation: **PARTIAL / NOT PROVEN**.
- QA Worker start: **BLOCKED**.
- Stage 1B: **BLOCKED**.

No M5.15.

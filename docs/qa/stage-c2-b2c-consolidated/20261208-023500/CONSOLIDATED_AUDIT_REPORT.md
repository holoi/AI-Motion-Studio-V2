# Consolidated C2-B2C/D/E Audit+Fix Report

- Run: `20261208-023500`
- Branch/HEAD: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Baseline dirty worktree preserved (see GIT_BEFORE/AFTER).

## Changes (this pass only)
- `modules/voice/backend/config.py`: removed import-time side effects; added explicit `ensure_runtime_paths()`; QA guards prevent mkdir/mutation of shared model source; HF cache setup validates QA containment.
- `modules/voice/backend/main.py`: calls `ensure_runtime_paths()` in FastAPI lifespan (runtime only); removed import-time `CUSTOM_DICT_DIR.mkdir`; open_folder/open_resource_folder fail-closed in QA (no mkdir/fallback); start_download blocked in QA (403); minor guard for resource dir resolution.
- `tools/m5_voice_registry.py`: QA routing via PathManager (`voice_registry_file` under QA run root), shared piper models remain source path; fail-closed invalid QA config; atomic write creates parent.
- `tools/tests/test_c2b2c_consolidated_path_isolation.py`: targeted tests.

## Root causes handled
- C2-B2C: config/main had import-time mkdir side effects and dict/history/settings paths needed QA-safe handling.
- C2-B2D: registry wrote fixed prod path; model download could mutate shared/prod model dirs.
- C2-B2E: open_folder/open_resource_folder could mkdir/open outside QA-safe constraints.

## Not fully solved
- Real model download/install staging isolation not implemented (downloads blocked in QA instead). Shared model source remains read-only dependency.
- Old C2-B1 tests T05/T07 now fail because they assert old import-side-effect behavior; intentional contract change documented.
- No runtime worker start, no real endpoint exercise, no TTS/FFmpeg.
- Symlink runtime NOT_VERIFIED; TOCTOU remains.

## Production data
No production data mutation intended. Registry test confirmed prod voices.json hash unchanged. No downloads executed.

## Status
See table in chat/report summary.

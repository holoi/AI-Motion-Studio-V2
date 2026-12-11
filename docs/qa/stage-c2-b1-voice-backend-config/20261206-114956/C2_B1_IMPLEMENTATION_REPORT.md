# C2-B1 Voice Backend Config Path Isolation Foundation

- Stage: `C2-B1` (config path foundation only)
- Evidence dir: `docs/qa/stage-c2-b1-voice-backend-config/20261206-114956/`
- Scope implemented: `modules/voice/backend/config.py` (+ new test `tools/tests/test_c2b1_voice_backend_config.py` + this evidence)
- Not modified: `tools/path_manager.py` (unchanged, hash recorded), `tools/m5_voice_service.py` (unchanged), `tools/m5_voice_proxy.py` (unchanged), `modules/voice/backend/main.py`, endpoints/task/audio/history/dict/model download flows.

## What was audited (before code change)

- `modules/voice/backend/config.py` owned paths: `VOICE_ROOT`, `DATA_DIR`, `RESOURCE_DIR` (models), `TOOLS_DIR`, `CUSTOM_DICT_DIR`, `OUTPUT_DIR` (audio), `SETTINGS_FILE`, `PIPER_DIR`; also resolves FFmpeg; defines limits; creates `CUSTOM_DICT_DIR`/`OUTPUT_DIR` at import time; `get_resource_dir()` mkdirs resource dir; `set_resource_dir()` writes settings; `get_voices_dir()` mkdirs f5 voice dir; `setup_hf_env()` creates HF cache dirs and sets `HF_HOME`/`HUGGINGFACE_HUB_CACHE` at import time.
- `main.py` (read-only audit): imports many config paths and performs broad mutable operations (tasks/audio/preview/cache/trash/history/dict/logs/download). These remain OUT OF SCOPE for C2-B1.
- PathManager already has voice keys needed for config foundation: `voice_data_root`, `voice_audio_root`, `voice_custom_dict_root`, `voice_cache_root`, `voice_hf_cache_root`, `voice_logs_root`, `voice_trash_root`, `voice_settings_file`, `voice_registry_file`, plus immutable `source_voice_models_dir/module_dir`.

## Implementation (config-only)

`modules/voice/backend/config.py` now:
- Resolves config-owned paths via PathManager in QA mode; dev defaults unchanged.
- **Fail-closed before side effects**: partial/invalid QA env, missing/relative/nonexistent QA root, project-root-inside QA root, bad run_id, invalid mode => `VoiceBackendPathError` before mkdir/write/env mutation.
- **Resolve is pure**: `resolve_voice_backend_paths()` does no mkdir/write/env mutation.
- **Side effects after validation only**: `_ensure_config_side_effects()` + `setup_hf_env()` run after successful resolve.
- **QA containment**: QA mutable config dirs/files (`custom_dict`, `audio/output`, `cache`, `hf cache`, `logs`, `trash`, `settings`) resolve under `<QA_ROOT>/<run_id>/...` using PathManager; containment re-checked before mkdir. Models remain source/immutable (`modules/voice/models`).
- **Dev behavior preserved**: same default paths; same import-time mkdir for `custom_dict` and `output`; same HF env setup behavior.
- **No model download/copy/delete**. No endpoint changes.

## Tests (temp dirs + subprocess mocks only; no worker/server/TTS/model download/render)

Command:
```bat
py -3 -m unittest -v tools.tests.test_c2b1_voice_backend_config
```

Result: **PASS (9/9)**. See `VOICE_BACKEND_PATH_TESTS.json` / `VOICE_BACKEND_PATH_TEST_STDOUT.txt`.

Covered:
- T01 dev path compatibility (pure resolver)
- T02 QA path resolution / no side effect from resolve()
- T03 missing QA env fail-closed
- T04 invalid QA root/run_id fail-closed
- T05 QA import creates only in QA root
- T06 invalid import no production side effect
- T07 settings/cache not production in QA (includes HF_HOME/HUGGINGFACE_HUB_CACHE)
- T08 resolve pure no side effect
- T09 C2-A worker start block still intact

## Production safety

- No voice worker/server started. No TTS/model download/render/FFmpeg.
- `modules/voice/data` production snapshot AFTER test run captured (`PRODUCTION_DATA_AFTER.json`). A separate pre-run BEFORE snapshot file was not captured before test execution in this turn; however every test enforces production snapshot equality in setup/teardown and T06 explicitly asserts invalid import causes no production side effect. Post-run snapshot shows no unexpected mutation.
- C2-A worker start block remains intact (T09).

## Not isolated / out of scope (C2-B2+)

- `modules/voice/backend/main.py` still contains mutable task/audio/preview/history/trash/dict/log/download operations using config paths and direct logic; endpoint-level isolation NOT proven.
- Voice registry/voices store, download flows, model manager, storage runtime, and any direct filesystem ops in main/helpers not integrated.
- `m5_dialogue.py`, `m5_projects.py`, `serve.py`, director/compile/render, scene/project/runtime data remain untouched.
- QA worker start remains blocked by C2-A guard.

## Honest status

**C2-B1 = PARTIAL PASS (config path foundation only).**

- IMPLEMENTED: config-owned path resolution + fail-closed QA validation + QA-contained config side effects/import env.
- TESTED: 9/9 targeted subprocess/temp-dir tests PASS.
- NOT IMPLEMENTED / NOT PROVEN: full voice backend runtime/endpoint data isolation, QA worker safe start, QA TTS, Stage 1B readiness.

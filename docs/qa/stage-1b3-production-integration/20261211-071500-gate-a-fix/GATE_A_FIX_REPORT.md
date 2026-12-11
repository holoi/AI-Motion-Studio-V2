# Gate A Fix Report — Lazy Hugging Face API Initialization

## Result
**GATE_A_PASS** (this task scope = Gate A only). No worker/TTS/render started.

## 1) File / code changed (this task)
- `modules/voice/backend/main.py` (minimal, localized)
  - Replaced module-scope `_hf_api = HfApi()` with:
    - `_hf_api = None`
    - `_get_hf_api()` lazy initializer (creates `HfApi()` only on first real HF metadata/download use)
  - Replaced `_hf_api.get_paths_info(...)` call sites with `_get_hf_api().get_paths_info(...)` (2 call sites in `_get_file_sizes`).
  - No other refactor; no resource catalog/path structure changes.

## 2) How lazy init works
- Importing `main` no longer constructs `HfApi()`.
- `_resource_defs()` / catalog / health/readiness/import do not call `_get_hf_api()`.
- On first actual HF metadata call (`_get_file_sizes` -> `get_paths_info`), `_get_hf_api()` creates one `HfApi()` instance and caches it in module-global `_hf_api`.
- Subsequent calls reuse the same instance (singleton-per-process).
- Import remains safe; any HF init error would occur only at real-use call site (not at import).

## 3) Tests

### A1 Fresh subprocess import — PASS
Evidence: `IMPORT_ISOLATION.json`, `A1_IMPORT_ISOLATION_RAW.json`
- QA env: `AMS_PATH_MODE=qa`, `AMS_QA_ROOT=D:\AMS_QA_STAGE1B3`, `AMS_QA_RUN_ID=20261211-071500`, no `AMS_QA_ALLOW_WORKER_START`
- Monkeypatched `pathlib.Path.home()` and `huggingface_hub.HfApi.__init__` before import
- Imported `config`, imported `main`, called `_resource_defs()`
- Results:
  - `home_calls = 0`
  - `hf_api_init = 0`
  - `main_import_error = null`
  - `resource_defs_count = 3` (ids: vieneu, piper, f5_voices)
  - `prod_changed = []`
  - `qa_run_files = []`

### A2 Lazy initialization behavior — PASS
Evidence: `LAZY_INIT_TESTS.json`, `A2_LAZY_INIT_RAW.json`
- Fresh subprocess; `HfApi.__init__` mocked (no network)
- `init_before_helper = 0`
- first `_get_hf_api()` => `init_after_first_call = 1`
- second `_get_hf_api()` => `init_after_second_call = 1` (reused same instance)
- mocked `_get_file_sizes()` worked via lazy client (`{'a/b.txt': 123}`)
- no real network/model download

### A3 Regression — PASS
Evidence: `TEST_RESULTS.txt`, `TEST_RESULTS.json`
Command:
`python -m pytest tools/tests/test_c2b1_voice_backend_config.py tools/tests/test_c2b2b1_voice_backend_write_paths.py tools/tests/test_stage1b3_audio_trim.py tools/tests/test_stage1b3_caption_layout.py -q`
Result: `32 passed, 1 warning, 35 subtests passed`

Notes: Covered requested voice backend config + write-path tests and existing Stage 1B.3 tests. No dedicated resource-catalog/download unit test filename found; A2 provides mocked lazy-helper coverage for `_get_hf_api()` / `_get_file_sizes()` with no network.

## 4) Production integrity
- No worker started. No TTS/FFmpeg/render run. No model/dependency download.
- A1 production snapshot unchanged (`prod_changed=[]`).
- No production files created/modified by Gate A probe.
- Source change is minimal and scoped to HF API lazy init only.

## 5) Git status before/after
- Before: `SOURCE_GIT_STATUS_BEFORE.txt` (dirty worktree already existed; includes many pre-existing modified/untracked files).
- After: `SOURCE_GIT_STATUS_AFTER.txt` (same dirty worktree; this task only touched `modules/voice/backend/main.py` for lazy init plus docs evidence files).
- `SOURCE_DIFF.patch` = full current `git diff` for `modules/voice/backend/main.py` vs HEAD (includes pre-existing dirty changes in that file plus this Gate A lazy-init change; see the small `_hf_api` hunk).

## 6) Dirty-worktree preservation statement
I did not reset/restore/checkout/clean/stash or overwrite unrelated files. I only changed the `_hf_api` lazy-init lines in `main.py`. Pre-existing dirty changes remain; I cannot claim full source preservation beyond this scoped change and the recorded git status/diff evidence.

## Gate decision
**GATE_A_PASS**. Stop here (do not proceed to Gate B automatically).

# Stage 1B.3 Controlled Real QA Render Report

## Overall
**BLOCKED (Gate A FAIL).** No QA worker started. No TTS/merge/render executed.

Visual Review: **PENDING_USER**. Audio Listening Review: **PENDING_USER**. User Acceptance: **PENDING_USER**.

## Evidence
- `IMPORT_ISOLATION.json` / `IMPORT_ISOLATION_RAW.json`
- `WORKER_LIFECYCLE.json`
- `AUDIO_TIMING.json`
- `VIDEO_PROBE.json`
- `TEST_RESULTS.json`
- `SOURCE_GIT_STATUS.txt`
- `SHA256SUMS.txt`

## Gate A — QA import isolation (RUNTIME) — **FAIL / STOP**

Method (real subprocess, QA env set):
- `AMS_PATH_MODE=qa`, `AMS_QA_ROOT=D:\AMS_QA_STAGE1B3`, `AMS_QA_RUN_ID=20261211-061500` (no `AMS_QA_ALLOW_WORKER_START`)
- Monkeypatched `pathlib.Path.home()` to count calls.
- Monkeypatched `huggingface_hub.HfApi.__init__` to count API object creation.
- Imported `config`, then imported `main` and called `_resource_defs()`.

Results:
- `home_calls = 0` (**PASS**)
- `hf_api_init = 1` (**FAIL**) — stack: `modules/voice/backend/main.py` line 1466: `_hf_api = HfApi()` executed at import/module scope.
- `main_import_error = null` (import completed)
- Production snapshot changed keys: `[]` (**PASS**)
- QA run root existed after import: `true` (directory), QA run files: `[]` (**PASS** no files created)
- QA config resolved to QA root for output/cache/hf_cache/logs/trash/settings/custom_dict/data; `resource_dir` points to shared project models (`D:\AI-Motion-Studio-V2\modules\voice\models`) as expected for read-only model access.

Decision: **STOP**. Gate A requires no Hugging Face API/network in import/catalog; module-level `HfApi()` instantiation fails this gate. Worker not started.

## Gate B — QA worker lifecycle — **NOT RUN**
Blocked by Gate A. No port bound, no worker started, no production port 8130 touched.

## Gate C — Real TTS — **NOT RUN**
Blocked by Gate A.

## Gate D — Merge/timeline — **NOT RUN**
Blocked by Gate A.

## Gate E — Portrait render — **NOT RUN**
Blocked by Gate A.

## Gate F — Landscape regression — **NOT RUN**
Blocked by Gate A (no code change made; existing targeted caption test passed in prior session, but this gate was not re-run as part of render flow).

## Worker cleanup — **PASS (N/A)**
No worker process started.

## Production integrity — **PASS (for this run)**
No source edits. No production worker started. No QA worker started. No production files changed by import probe.

## Recommended next step (smallest safe fix)
- Make `_hf_api = HfApi()` lazy (construct only when download/HF operations are actually requested), or guard behind explicit runtime action; keep QA import side-effect free.
- Re-run Gate A after fix; only then proceed to Gate B with controlled QA worker lifecycle.

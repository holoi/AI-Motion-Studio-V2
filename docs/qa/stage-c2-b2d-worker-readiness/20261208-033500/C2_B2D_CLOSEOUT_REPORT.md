# C2-B2D Closeout Report

- Run: `20261208-033500`
- Workspace: `D:\AI-Motion-Studio-V2`
- Baseline: `master` @ `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (dirty preserved)

## 1) Git safety
- Captured GIT_BEFORE/AFTER/HEAD/BRANCH. No reset/clean/checkout/restore/commit/push/stage.

## 2) C2-B1 regression contract update
- Updated `tools/tests/test_c2b1_voice_backend_config.py` T05/T07 to new contract (no import side effects; explicit `ensure_runtime_paths()`).
- Did not remove tests or weaken key assertions.
- Results:
  - `test_c2b1_voice_backend_config`: **9/9 PASS** (Ran 9 tests in 5.342s, exit 0)
  - `test_c2b2c_consolidated_path_isolation`: **5/5 PASS** (Ran 5 tests in 0.856s, exit 0)

## 3) Evidence inconsistency
- See `EVIDENCE_INCONSISTENCY_ADDENDUM.md`. Original inconsistent record retained; root cause = harness missing `json` import in inner probe; rerun PASS with consistent exit/output.

## 4) C2-B2D Model READ-ONLY / Registry / HF cache
- Decision: **Case A (existing models read-only)** viable for existing Piper models.
- Registry QA isolation: PASS (scoped).
- HF cache QA routing: PASS (resolved under QA run root; setup validates containment).
- Model source: shared read-only project path; QA does not mkdir/mutate source.
- Download: `/tts/start_download` blocked in QA (403). No download executed.
- Residual: `vieneu` resource def has hardcoded `Path.home()` cache local_dir metadata; irrelevant while blocked but means download path not fully QA-isolated if unblocked. Real model-load/TTS inference not run.

## 5) FastAPI lifespan QA
- `ensure_runtime_paths()` exercised directly and via FastAPI `TestClient` lifespan with mocked background loader.
- QA runtime dirs created only inside QA run root. `/tts/settings` returned 200 under TestClient.
- No real uvicorn worker process, no port bind, no TTS/FFmpeg.

## 6) Controlled QA Worker Startup
- **NOT RUN / BLOCKED**.
- `tools/m5_voice_service.py` still blocks QA start (`QA_WORKER_START_BLOCKED_UNTIL_BACKEND_ISOLATION`). Did not bypass.
- Blockers: guard still active; model download/staging not fully QA-routed (blocked instead); no real model-load smoke; no QA-specific worker service wiring/port proof.

## 7) Production integrity
- No model download, no worker start, no TTS, no FFmpeg, no render.
- Production registry/data snapshot captured in `PRODUCTION_INTEGRITY.json`.
- Prior scoped test confirmed prod `voices.json` hash unchanged during QA registry atomic write.

## Conclusion
- C2-B2D model read-only/readiness is **PARTIAL/PASS for existing Piper read-only path**; download remains blocked in QA.
- Worker startup isolation/readiness not fully proven; QA Worker runtime NOT RUN.

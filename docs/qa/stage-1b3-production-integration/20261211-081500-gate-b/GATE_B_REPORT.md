# Gate B Report — Controlled QA Worker Lifecycle

## Result
**GATE_B_PASS** (scope: worker lifecycle only). No TTS, no merge, no render, no model download.

## Scope / constraints
- No source changes. No reset/restore/checkout/clean/stash. No commit/push/stage.
- Used existing service manager: `tools/m5_voice_service.py` (start/status/health/stop).
- New QA root only: `D:\AMS_QA_STAGE1B3\20261211-081500-gate-b` (not reused).
- New port: `18131` (not 8130; verified free before start). Port 8130 was closed before/after.
- `AMS_QA_ALLOW_WORKER_START=1` set only for start-process env.
- No `/tts/generate`, `/tts/merge`, `/tts/load_model` calls.

## 1) Preflight
Evidence: `PREFLIGHT.json`
- Git status captured before/after: `SOURCE_GIT_STATUS_BEFORE.txt`, `SOURCE_GIT_STATUS_AFTER.txt` (unchanged by this gate; pre-existing dirty worktree remains).
- HEAD: `master @ a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`.
- QA root did not exist before run.
- Python venv present: `modules/voice/.venv/Scripts/python.exe`.
- Piper models present (read-only shared): `minhquang.onnx/.json`, `ngochuyen.onnx/.json`.
- Port 8130 open before: false. Selected port 18131 open before: false.
- Service manager status before (QA env): blocked/no state.

## 2) QA worker start (service manager)
Evidence: `WORKER_START.json`
- Command: `python tools/m5_voice_service.py start` (with QA env)
- Env: `AMS_PATH_MODE=qa`, `AMS_QA_ROOT=D:\AMS_QA_STAGE1B3\20261211-081500-gate-b`, `AMS_QA_RUN_ID=20261211-081500-gate-b`, `V2_VOICE_PORT=18131`, `AMS_QA_ALLOW_WORKER_START=1`
- Result: `started`, pid `4560`, port `18131`.
- Startup health returned ready=true and both Piper voices ready (model paths point to shared read-only `modules/voice/models/piper/...`).

## 3) Health / readiness / ownership
Evidence: `HEALTH_READINESS.json`
- Direct HTTP `GET /tts/health` on 127.0.0.1:18131 => `200`, `ready=true`.
- Service manager `status` => owned=true, healthHttp=200, pid/port match.
- Service manager `health` command returned HTTP 200/ready.
- Process command line (CIM): `D:\AI-Motion-Studio-V2\modules\voice\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 18131 --app-dir D:\AI-Motion-Studio-V2\modules\voice\backend` (pid 4560).
- Ownership confirmed by service manager + command line + QA state.

## 4) Path isolation
Evidence: `PATH_ISOLATION.json`, `PRODUCTION_SNAPSHOT.json`
- Production snapshot before/after (run/, modules/voice/data/, modules/voice/logs/): **no changes**.
- QA files observed while running: only QA run state/log under QA root.
- No files created in production run/data/logs.
- Shared model dir used read-only (health reported existing model paths; no model download/write).

Observation (non-blocking): service state reported `stateFile/logFile` as `D:\AMS_QA_STAGE1B3\20261211-081500-gate-b\20261211-081500-gate-b\run\...` (duplicated run-id segment) while actual file observed was `D:\AMS_QA_STAGE1B3\20261211-081500-gate-b\run\voice-service.json`. Both locations are under the QA root; no production path used. This should be reviewed later, but it did not break isolation/ownership/stop in this run.

## 5) Stop / cleanup verification
Evidence: `WORKER_STOP.json`
- Stop command via service manager: `python tools/m5_voice_service.py stop` (same QA env, no allow-start needed)
- Result: `stopped`, pid 4560, taskkill rc 0, mode qa.
- Post-stop checks: pid alive=false, port 18131 open=false, port 8130 open=false.
- Service status after stop: nothing-to-stop/blocked (QA state removed by manager).
- No manual taskkill used.

## 6) Production integrity
- No production snapshot changes.
- No model downloads. No HF API init check in this gate (Gate A already fixed); no TTS/model-load endpoints called.
- QA root retained for evidence (not deleted).

## Gate decision
**GATE_B_PASS**. Stop here. Do not proceed to Gate C/D/E/F.

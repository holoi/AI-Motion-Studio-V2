# Gate B Reconciliation

## Scope
Read-only reconciliation of Gate B evidence at `docs/qa/stage-1b3-production-integration/20261211-081500-gate-b/`.
No source changes. No worker started. No TTS/merge/render. No QA root modified/deleted.

## A) Health command blocked vs HTTP/status PASS — EXPLAINED (CLI/policy mismatch)

Evidence:
- `HEALTH_READINESS.json`: `service_health_command` returned `{"mode":"qa","http":null,"health":null,"blocked":true,"code":"QA_WORKER_START_BLOCKED_UNTIL_BACKEND_ISOLATION"}` (rc 0).
- Same capture shows `service_status` => `owned=true`, `healthHttp=200`, `health.ready=true`, state pid 4560 port 18131.
- Direct HTTP `GET /tts/health` => status 200, `ready=true`.
- `WORKER_START.json` => started with ready health.

Code cause (`tools/m5_voice_service.py`): the `health` subcommand returns blocked immediately when `mode == "qa"` (it never probes HTTP). The `status` subcommand behaves differently: in QA mode it still reads state and probes health when a port exists.
Classification: **CLI/policy mismatch in health subcommand for QA mode**. Not a worker health failure. Not an HF/network/download issue.

Conclusion: worker health was PASS. The `health` subcommand result is not evidence of runtime failure; it is evidence of QA guard behavior.

## B) Process ownership `command_line_contains_expected=false` — EXPLAINED (assertion bug)

Evidence:
- CIM command line (`HEALTH_READINESS.json`): `D:\AI-Motion-Studio-V2\modules\voice\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 18131 --app-dir D:\AI-Motion-Studio-V2\modules\voice\backend` (PID 4560).
- `service_status.owned=true`, PID matches 4560.
- TEST_RESULTS marks `command_line_contains_expected:false` but `pass:true`.

Cause: `b_results.py` assertion used Python literal `'modules\\\\voice\\\\backend'` (non-raw), where `\v` becomes vertical tab and `\b` becomes backspace, so the substring check was wrong. Actual command line clearly contains `--port 18131`, `main:app`, and `modules\voice\backend`.
Classification: **evidence-generator assertion bug**. Not a process/ownership failure.

## C) Duplicated run-id path — EXPLAINED (contained inside QA root, no production leak)

Evidence:
- QA root input: `D:\AMS_QA_STAGE1B3\20261211-081500-gate-b`, run id: `20261211-081500-gate-b`.
- Service metadata reported: `stateFile/logFile/runRoot` under `...\20261211-081500-gate-b\20261211-081500-gate-b\run\...` (nested duplicate).
- Actual files observed (relative to QA root): `20261211-081500-gate-b\run\voice-service.json`, `20261211-081500-gate-b\run\voice.log` while running; after stop only `20261211-081500-gate-b/run/voice.log` remained.
- Filesystem confirms nested files/dirs exist only under QA root `D:\AMS_QA_STAGE1B3\20261211-081500-gate-b\...` including empty `modules/voice/data/*` dirs.
- `PRODUCTION_SNAPSHOT.json` changed_keys=[].

Classification: **path duplication inside QA root** (observability/normalization issue). **No production path leak. No production writes.**

## Final decision
**GATE_B_PASS_WITH_OBSERVATIONS** (reconciled).

Blocking issues: none.
Observations (non-blocking): QA health subcommand guard behavior; duplicated run-id nesting; TEST_RESULTS command-line assertion bug.

Gate C may proceed only under controlled QA discipline and with this observation recorded.

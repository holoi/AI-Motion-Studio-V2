# C2-A Voice Service Path Integration Report

- Stage: C2-A (voice service state/log path integration only)
- Timestamp: 20261206-130000
- Scope: `tools/m5_voice_service.py`, `tools/m5_voice_proxy.py` (+ C2-A tests/evidence under `tools/tests/` and this evidence folder)
- Out of scope (not changed): voice backend data/model/cache/audio roots, modules/voice/backend/*, project/dialogue/studio/render/compiler paths, serve isolation, config/schema/.env/.gitignore.

## What changed

### `tools/m5_voice_service.py`
- Added fail-closed path resolver (`resolve_service_paths`) backed by `tools/path_manager.py`.
- Development default remains unchanged when QA opt-in is absent: `<PROJECT_ROOT>/run/voice-service.json`, `<PROJECT_ROOT>/run/voice.log`, default port `8130`.
- QA opt-in is explicit: `AMS_PATH_MODE=qa` + `AMS_QA_ROOT` + `AMS_QA_RUN_ID`.
- Invalid/partial/unsafe config raises `VoiceServicePathError` and commands return `INVALID_PATH_CONFIG` (fail closed, no process action).
- QA `start()` returns `blocked` with code `QA_WORKER_START_BLOCKED_UNTIL_BACKEND_ISOLATION` before preflight/spawn/health.
- QA `stop()` returns `blocked` with code `QA_WORKER_STOP_BLOCKED_UNTIL_BACKEND_ISOLATION` and does not taskkill/remove production state.
- QA `status()/health()` report blocked QA state (no production worker health probe as QA worker).
- State/log read/write helpers now resolve target paths from env/config (or explicit path arg) and only create the resolved run dir (never QA root auto-create).

### `tools/m5_voice_proxy.py`
- Resolves service paths via `m5_voice_service.resolve_service_paths()` (shared contract).
- QA mode returns HTTP 503 with code `QA_VOICE_PROXY_BLOCKED_UNTIL_BACKEND_ISOLATION` and does not read production state, does not fallback to `8130`, and does not proxy.
- Invalid path config returns HTTP 503 `INVALID_PATH_CONFIG` (fail closed).
- Development proxy behavior preserved (same allowlist/suffix/query validation; forwards to resolved dev port, fallback `8130`).

## Tests run

Command (targeted only):
```bat
py -3 -m unittest -v tools.tests.test_c2a_voice_service_paths
```

Result: PASS (12 tests, 0 failures, 0 errors). See VOICE_SERVICE_PATH_TESTS.json / VOICE_SERVICE_PATH_TEST_STDOUT.txt.

Coverage includes T01-T12: dev compat, QA resolve/no auto-create, QA state/log isolation, invalid config fail-closed, QA start blocked (no Popen/health), QA stop blocked (no taskkill), QA proxy blocked (no urlopen), dev proxy compat mocked, import safety, production run snapshot unchanged, QA run separation.

No real server, no real voice worker, no TTS/Compile/Render/FFmpeg/model download was started.

## Production compatibility result

- Dev default paths unchanged: PASS (`DEV_PATH_COMPATIBILITY.json`).
- Production `run/` snapshot before/after identical: PASS (PRODUCTION_RUN_BEFORE.json, PRODUCTION_RUN_AFTER.json, T11).

## QA isolation result

- QA state/log resolve under QA run root and are written/read only there: PASS (T02/T03/T04/T12).
- QA run roots not auto-created by resolve; only explicit state/log write creates run dir under existing validated QA root: PASS (T02/T03/T04).
- QA process actions blocked (no worker start/stop/health probe): PASS (T06/T07).
- QA proxy isolated/blocked from production forwarding: PASS (T08).
- Invalid/partial config fails closed before side effects: PASS (T05).

## Evidence

- VOICE_SERVICE_PATH_TESTS.json
- VOICE_SERVICE_PATH_TEST_STDOUT.txt
- DEV_PATH_COMPATIBILITY.json
- QA_PATH_CONTAINMENT.json
- QA_PROCESS_BLOCK_TEST.json
- QA_PROXY_ISOLATION_TEST.json
- PRODUCTION_RUN_BEFORE.json
- PRODUCTION_RUN_AFTER.json
- GIT_BEFORE.txt, GIT_AFTER.txt, GIT_DIFF_STAT.txt, GIT_BRANCH.txt, GIT_HEAD.txt
- EVIDENCE_MANIFEST.json

## Remaining blockers

- Voice backend data isolation not implemented (backend still uses fixed module data roots/import-time side effects per C2-Preflight). Therefore QA real worker start remains intentionally blocked.
- `tools/serve.py`, `m5_projects.py`, `m5_dialogue.py`, `v2/scenes` mutable flow, and other runtime roots remain unmapped/not integrated.
- C2-A does not prove voice audio/render/dialogue/project runtime QA isolation.

## Honest status

**C2-A PARTIAL PASS (scope-limited integration + tests PASS).**

- PASS: development default voice service state/log compatibility preserved.
- PASS: QA-mode path containment for the C2-A-owned state/log surfaces.
- PASS: QA fail-closed/blocked behavior prevents worker start/stop/proxy from touching production worker via this C2-A path.
- NOT READY / NOT PROVEN: QA real voice runtime isolation end-to-end, audio/output/dialogue isolation, Stage 1B real render readiness.


## Evidence correction note (20261206-evidence-correction)

- This corrected report fixes markdown escape artifacts in the original report (path backslashes/control chars) without changing technical meaning.
- Original per-test JSON evidence contained parser artifacts (`T04`/`T10` empty, `T07` marked `MISSING`) caused by PowerShell wrapped-line/Tee-Object UTF-16 output parsing in the evidence-generation step.
- `VOICE_SERVICE_PATH_TEST_STDOUT.txt` (normalized UTF-8) shows T01-T12 all `... ok`, `Ran 12 tests ... OK`, `EXIT_CODE=0`. Corrected JSONs were generated from stdout + test-source mapping; tests were not rerun.
- Status remains **C2-A PARTIAL PASS (scope-limited)**: state/log path integration + QA fail-closed/blocking for worker/proxy are IMPLEMENTED and TESTED by targeted mocked/unittest cases. NOT IMPLEMENTED / NOT PROVEN: voice backend data isolation, QA real worker runtime isolation, audio/output/dialogue/project/render/serve isolation, Stage 1B real render readiness.

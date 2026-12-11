# C2-A Evidence Correction Report

- Correction folder: `docs/qa/stage-c2-a-voice-service-paths/20261206-evidence-correction/`
- Source evidence (unchanged): `docs/qa/stage-c2-a-voice-service-paths/20261206-130000/`
- Scope: evidence audit + documentation correction only. No runtime code changed. No tests rerun.

## 1) Discrepancies found

| File | Discrepancy |
|---|---|
| `VOICE_SERVICE_PATH_TESTS.json` | `T04` and `T10` had empty status (`""`); `T07` had `MISSING`; overall `passed` was `true` but per-case data was internally inconsistent. |
| `QA_PATH_CONTAINMENT.json` | `T04` status empty; aggregate `status` became `FAIL` due parser artifact despite stdout showing T04 OK. |
| `QA_PROCESS_BLOCK_TEST.json` | `T07` status `MISSING`; aggregate `status` became `FAIL` despite stdout showing T07 OK. |
| `C2_A_IMPLEMENTATION_REPORT.md` | Markdown escape artifacts from Python raw-string generation: `\t` became tab/control chars in paths (`tools/...`), `\b` became backspace (`blocked`), `\r` became carriage return (`run`), `\v` affected `v2/scenes`; fenced block marker corrupted. |
| `VOICE_SERVICE_PATH_TEST_STDOUT.txt` | Previously normalized from UTF-16LE/PowerShell Tee-Object output to UTF-8 during C2-A evidence capture (content preserved; see note). Original command exit code was 0 and all tests shown as `ok`. |

## 2) Root cause (evidence-based)

- JSON per-case statuses were extracted by a quick line parser over `VOICE_SERVICE_PATH_TEST_STDOUT.txt` that did not tolerate PowerShell-wrapped lines. T04/T07/T10 were wrapped in stdout (name/status split across lines), so parser emitted empty/MISSING.
- The aggregate `passed` field in `VOICE_SERVICE_PATH_TESTS.json` was computed from overall `Ran 12 tests ... OK`/`EXIT_CODE=0` and remained true, creating an inconsistency with per-case fields.
- Markdown artifacts came from unescaped backslashes in a Python raw string used to generate the report (`\t`, `\b`, `\r`, `\v`).

## 3) Files corrected (new files only)

- `VOICE_SERVICE_PATH_TESTS_CORRECTED.json`
- `DEV_PATH_COMPATIBILITY_CORRECTED.json`
- `QA_PATH_CONTAINMENT_CORRECTED.json`
- `QA_PROCESS_BLOCK_TEST_CORRECTED.json`
- `QA_PROXY_ISOLATION_TEST_CORRECTED.json`
- `C2_A_IMPLEMENTATION_REPORT_CORRECTED.md`
- `C2_A_EVIDENCE_CORRECTION_REPORT.md` (this file)
- `EVIDENCE_CORRECTION_MANIFEST.json`

Original files in `20261206-130000/` were not overwritten.

## 4) T01–T12 mapping (before/after)

| TEST_ID | TEST_METHOD | STDOUT_RESULT | ORIGINAL_JSON_RESULT | FINAL_RESULT | Evidence |
|---|---|---|---|---|---|
| T01 | `test_T01_development_compatibility` | OK | OK | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |
| T02 | `test_T02_qa_path_resolution_no_create` | OK | OK | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |
| T03 | `test_T03_qa_state_write_read` | OK | OK | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |
| T04 | `test_T04_qa_log_append` | OK | (empty) | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |
| T05 | `test_T05_invalid_qa_config_fail_closed` | OK | OK | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |
| T06 | `test_T06_qa_start_blocked` | OK | OK | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |
| T07 | `test_T07_qa_stop_blocked` | OK | MISSING | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |
| T08 | `test_T08_qa_proxy_isolation` | OK | OK | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |
| T09 | `test_T09_development_proxy_compatibility` | OK | OK | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |
| T10 | `test_T10_import_safety` | OK | (empty) | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |
| T11 | `test_T11_production_snapshot_unchanged` | OK | OK | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |
| T12 | `test_T12_qa_run_separation` | OK | OK | PASS | stdout + `tools/tests/test_c2a_voice_service_paths.py` |

## 5) Final counts

- PASS: 12
- FAIL: 0
- NOT_VERIFIED: 0
- Production `run/` before/after unchanged: True

## 6) What remains not verified / out of scope

- No tests rerun (existing stdout was sufficient and consistent for T01-T12 mapping).
- Runtime behavior is only evidenced by targeted mocked/unittest cases and code inspection; no real worker/server/TTS/compile/render executed.
- C2-A does NOT prove voice backend data isolation, QA real worker runtime isolation, audio/output/dialogue/project/render/serve isolation, or Stage 1B real render readiness.

## 7) C2-A status after correction

**C2-A PARTIAL PASS (scope-limited).**

- IMPLEMENTED: PathManager-backed resolution for voice service state/log paths; fail-closed invalid/partial config; QA start/stop/proxy blocked for C2-A-owned surfaces.
- TESTED (targeted mocked/unittest): T01-T12 PASS per stdout/source mapping.
- VERIFIED: stdout/test mapping and corrected JSON consistency; production `run/` snapshot unchanged.
- NOT IMPLEMENTED / NOT PROVEN: backend data isolation, QA real worker start, full runtime QA isolation, Stage 1B readiness.

# Evidence Inconsistency Addendum (from 20261208-023500)

## Inconsistent record
File: `docs/qa/stage-c2-b2c-consolidated/20261208-023500/TEST_LOGS/targeted_tests.json`
- Record `config_import_no_side_effect_qa` shows:
  - `returncode: 0` (Python process exit code)
  - `stdout` contains `NameError: name 'json' is not defined` and `RC=1` (inner probe exit code)

## Root cause
The test harness snippet used `json.dumps(...)` inside an inner `-c` code string but did not import `json` in that inner scope. The outer runner process exited 0, but the inner probe failed (RC=1). This made the record internally inconsistent.

## What was NOT done
- Did not delete or rewrite the original `targeted_tests.json` history.

## Correction / rerun
- Re-ran equivalent checks as proper tests in `tools/tests/test_c2b2c_consolidated_path_isolation.py`.
- Commands:
  - `py -3 -m unittest -v tools.tests.test_c2b1_voice_backend_config` (exit 0, 9/9 PASS after contract update)
  - `py -3 -m unittest -v tools.tests.test_c2b2c_consolidated_path_isolation` (exit 0, 5/5 PASS)
- Final result: PASS (consistent). The original inconsistent record is retained as historical failure evidence.

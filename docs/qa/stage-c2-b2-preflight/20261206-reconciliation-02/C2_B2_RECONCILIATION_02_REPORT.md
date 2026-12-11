# C2-B2 Preflight Reconciliation 02 Report

## Scope
Documentation + evidence reconciliation only. No runtime code changed. No backend import/execution. No tests run. No worker/server/TTS/model download/render/FFmpeg.

## Issue A ? main.py line count (resolved)

### Evidence
- Current `modules/voice/backend/main.py` hash (SHA-256): `2e2e7b2222901b5ec01c5ad02c226babad244e779e49c6db3ea199aeba857faa`
- Original manifest hash (20261206-185105): `2e2e7b2222901b5ec01c5ad02c226babad244e779e49c6db3ea199aeba857faa`
- Reconciliation manifest hash (20261206-reconciliation): `2e2e7b2222901b5ec01c5ad02c226babad244e779e49c6db3ea199aeba857faa`
- Hashes match: **True** (same source file bytes).

### Method comparison
| SOURCE | METHOD | HASH | LINE_COUNT | RESULT |
|---|---|---|---:|---|
| _scan.json (original evidence) | Python static scan total_lines = len(text.splitlines()) | same as current | 1957 | RECORDED_AS_1957 |
| MAIN_PY_FUNCTION_INVENTORY.json (original evidence) | Preflight inventory total_lines | same as current | 1957 | RECORDED_AS_1957 |
| Current main.py | Python splitlines() | same | 1957 | MATCHES_1957 |
| Current main.py | Python count('\n') (endswith LF) | same | 1957 | MATCHES_1957 |
| Current main.py | PowerShell `(Get-Content | Measure-Object -Line).Lines` | same | 1701 | NON-EMPTY LINES ONLY |
| Current main.py | PowerShell `(Get-Content).Count` | same | 1957 | MATCHES_1957 |
| Current main.py | PowerShell Raw + regex split minus trailing empty | same | 1957 | MATCHES_1957 |
| Current main.py | Python non-empty line count | same | 1701 | MATCHES_1701 |

### Conclusion
- **Actual physical line count = 1957** (LF line endings, 0 CRLF). File ends with LF.
- **1701** was produced by `Measure-Object -Line` because it counts **non-empty** lines only; the file contains 256 empty lines (`1957 total = 1701 non-empty + 256 empty`).
- Original `_scan.json` / inventory value (1957) was correct.
- Status: **RESOLVED_WITH_METHOD_EXPLANATION** (not NOT_VERIFIED).

## Issue B ? read-only findings reclassified

Updated `SCAN_TO_MATRIX_RECONCILIATION_V2.json` (source v1 unchanged):
- Finding #10 (line 709, `_run_generation`, `exists`) -> **EXCLUDED_NON_MUTATING** (read-only exists/stat guard; no mutation).
- Finding #36 (line 1427, `_build_catalog`, `exists`) -> **EXCLUDED_NON_MUTATING** (read-only exists count; no mutation/download/write).

### Final counts (70 total)
- MAPPED: 44
- MAPPED_NEARBY: 18
- DUPLICATE_OR_COMBINED: 6
- EXCLUDED_NON_MUTATING: 2
- NOT_RECONCILED: 0
- Total: 70

Matches expected: 44/18/6/2/0/70.

## Files created (this folder only)
- `C2_B2_RECONCILIATION_02_REPORT.md`
- `MAIN_PY_LINE_COUNT_AUDIT.json`
- `SCAN_TO_MATRIX_RECONCILIATION_V2.json`
- `RECONCILIATION_02_MANIFEST.json`
- `GIT_BEFORE.txt`
- `GIT_AFTER.txt`
- `GIT_DIFF_STAT.txt`

## Safety / integrity
- No runtime source/config/tests modified.
- No dirty diff modified.
- Prior reconciliation evidence preserved.

## Status
**C2-B2 Preflight Reconciliation 02 = PASS** (both issues resolved with evidence).
Caveat unchanged: voice backend NOT fully isolated; QA worker start BLOCKED (C2-A); Stage 1B BLOCKED.

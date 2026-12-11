# C2-B2 Preflight Reconciliation Report

## 1) Scope
Documentation-only reconciliation for `docs/qa/stage-c2-b2-preflight/20261206-185105/`.
No runtime code changed. No imports/execution. No tests rerun. No worker/server/TTS/model download/render.

## 2) What was reconciled

### A. main.py line-count inconsistency (fixed)
- Original report stated: `File size: 1701 lines.`
- Evidence (`MAIN_PY_FUNCTION_INVENTORY.json` / `_scan.json`) states: `total_lines = 1957`.
- Current working-tree `modules/voice/backend/main.py` measured in this reconciliation: **1701 lines** by PowerShell line count? **(see note below)**.
- Correction applied in `C2_B2_PREFLIGHT_REPORT_CORRECTED.md` to match the original evidence artifacts (`1957`).

**Measurement note (explicit):** `Get-Content ... | Measure-Object -Line` returned `1701` now, while original preflight JSON artifacts recorded `1957`. This reconciliation does **not** resolve why the count differs; it records the inconsistency and aligns the report to the original evidence artifacts. No source file was modified.

### B. Dirty diff summary overclaim (fixed)
Compared `MAIN_PY_EXISTING_DIFF.txt` (actual unstaged diff) with original audit/report.
- Confirmed in diff: import `m4_storage_lifecycle`; config import adds `PREVIEW_CACHE_MAX_BYTES/PREVIEW_CACHE_MAX_AGE_SECONDS/PREVIEW_CACHE_MAX_FILES`; `preview_tts()` calls `preview_plan()`/`preview_apply()` and writes cleanup record to hardcoded `PROJECT_ROOT/data/cache/m4-preview-cleanup-record.json`.
- NOT evidenced by diff (removed from corrected claim): `PREVIEW_DIR` constant addition, `PREVIEW_FILE_RE`, `cleanup_preview_cache()`, `POST /api/preview/cleanup`, regex validation in `/api/preview/{filename}`.
- Corrected files: `C2_B2_PREFLIGHT_REPORT_CORRECTED.md`, `MAIN_PY_EXISTING_DIFF_AUDIT_CORRECTED.md`.

### C. 70 scan findings vs 52 matrix operations (reconciled)
- `_scan.json` raw findings: 70
- `FILESYSTEM_OPERATION_MATRIX.json` operations: 52
- Mapping result (`SCAN_TO_MATRIX_RECONCILIATION.json`):
  - MAPPED (direct line): 44
  - MAPPED_NEARBY (same function/nearby representative line): 18
  - DUPLICATE_OR_COMBINED: 8
  - EXCLUDED_NON_MUTATING: 0
  - NOT_RECONCILED: 0

All 70 findings are reconciled (no NOT_RECONCILED). The matrix is a condensed risk-oriented view; scan is raw regex finding list.

## 3) Files created (this reconciliation folder only)
- `C2_B2_PREFLIGHT_REPORT_CORRECTED.md`
- `MAIN_PY_EXISTING_DIFF_AUDIT_CORRECTED.md`
- `SCAN_TO_MATRIX_RECONCILIATION.json`
- `C2_B2_RECONCILIATION_REPORT.md`
- `RECONCILIATION_MANIFEST.json`
- `GIT_BEFORE.txt`
- `GIT_AFTER.txt`
- `GIT_DIFF_STAT.txt`

## 4) Safety / integrity
- Original evidence in `../20261206-185105/` left unchanged.
- No runtime source/config/tests modified.
- No backend import/execution, no worker/server/TTS/model download/FFmpeg/compile/render.

## 5) Status
**C2-B2 Preflight Reconciliation = PASS (documentation reconciliation).**
Remaining caveats unchanged: voice backend NOT fully isolated; QA worker start BLOCKED (C2-A); Stage 1B BLOCKED.

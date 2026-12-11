# main.py existing dirty diff audit (preflight, read-only)

## Git status (from GIT_BEFORE.txt snapshot)
- `modules/voice/backend/main.py` is **modified (unstaged)** in the worktree baseline.
- No staged change for `modules/voice/backend/main.py` (`MAIN_PY_EXISTING_DIFF_CACHED.txt` is empty).
- This change is **PRE-EXISTING / ORIGIN NOT VERIFIED** (not attributed to C2-B1; C2-B1 did not touch main.py).

## What the existing diff contains
Source: `MAIN_PY_EXISTING_DIFF.txt` (captured before audit).

Observed hunks (unstaged):
1. Adds constants after import block:
   - `PREVIEW_DIR = OUTPUT_DIR / "_preview"`
   - `PREVIEW_FILE_RE = re.compile(r"^preview-[0-9a-f]{1,32}\.wav$")`
2. Adds `cleanup_preview_cache()` helper (TTL/max-bytes/max-files prune) using `m4_preview_cache` helpers and writes cleanup record JSON to `PROJECT_ROOT / "data" / "cache" / "m4-preview-cleanup-record.json"`.
3. Adds `POST /api/preview/cleanup` endpoint returning cleanup stats.
4. Modifies preview generation endpoint (`/api/preview`) to cleanup before generate, bound filename by regex, call `m4_preview_cache.enforce_preview_cache_limit(...)`, and write cleanup record to `PROJECT_ROOT / "data" / "cache" / "m4-preview-cleanup-record.json"`.
5. Modifies `/api/preview/{filename}` to validate filename via `PREVIEW_FILE_RE` (400 on invalid) before serving file.

## Safety classification
- Dirty change is real and preserved; no edits/formatting applied by this preflight.
- No assumption made that this diff is safe to discard.
- Audit treats current working-tree `main.py` as source of truth and marks this diff as pre-existing.
- Risk note: the pre-existing diff introduces a hardcoded production project-cache write (`PROJECT_ROOT/data/cache/m4-preview-cleanup-record.json`) which is a C2-B2 isolation concern.

# main.py existing dirty diff audit (CORRECTED, read-only)

## Scope
- Reconciliation of `../20261206-185105/MAIN_PY_EXISTING_DIFF_AUDIT.md` against the actual diff artifact.
- No runtime code changed. No main.py edits.

## Git status (from original preflight GIT_BEFORE.txt snapshot)
- `modules/voice/backend/main.py` was **modified (unstaged)** in the worktree baseline.
- `git diff --cached -- modules/voice/backend/main.py` was empty (no staged change).
- Classification: **PRE-EXISTING / ORIGIN NOT VERIFIED** (not attributed to C2-B1; C2-B1 did not touch main.py).

## Actual unstaged diff (evidence: `../20261206-185105/MAIN_PY_EXISTING_DIFF.txt`)
The diff shows exactly these changes:
1. Adds import: `import m4_storage_lifecycle`.
2. Extends config import list to include: `PREVIEW_CACHE_MAX_BYTES`, `PREVIEW_CACHE_MAX_AGE_SECONDS`, `PREVIEW_CACHE_MAX_FILES`.
3. In `preview_tts()` (preview generation flow), after `audio.export(...)`:
   - builds `plan = m4_storage_lifecycle.preview_plan(preview_dir, PREVIEW_CACHE_MAX_BYTES, PREVIEW_CACHE_MAX_AGE_SECONDS, protected=[preview_filename], max_files=PREVIEW_CACHE_MAX_FILES)`
   - if `plan['selected']`: calls `m4_storage_lifecycle.preview_apply(preview_dir, plan, PROJECT_ROOT / "data" / "cache" / "m4-preview-cleanup-record.json", max_files=PREVIEW_CACHE_MAX_FILES)`
   - catches exceptions and logs `preview retention skipped`.

## Confirmed risk from actual diff
- **Hardcoded production project-cache write:** `PROJECT_ROOT / "data" / "cache" / "m4-preview-cleanup-record.json"` (UNMAPPED, escapes voice QA root; production fallback risk). This is evidenced by the diff.

## Overclaims in original audit (NOT evidenced by Git diff)
The original `MAIN_PY_EXISTING_DIFF_AUDIT.md` claimed the diff added:
- `PREVIEW_DIR = OUTPUT_DIR / "_preview"` constant
- `PREVIEW_FILE_RE = re.compile(...)`
- `cleanup_preview_cache()` helper
- `POST /api/preview/cleanup` endpoint
- regex validation in `/api/preview/{filename}`

**These are NOT present in `MAIN_PY_EXISTING_DIFF.txt`.** They must not be described as unstaged-diff additions.

## Working-tree / HEAD context (separately observed; not attributed)
- Current working-tree source contains `PREVIEW_DIR`, `m4_storage_lifecycle` import, and preview retention calls (observed during reconciliation).
- `git show HEAD:modules/voice/backend/main.py` also contains `PREVIEW_DIR` references (observed). 
- Therefore `PREVIEW_DIR` presence is **not** a new unstaged addition per this diff; origin/attribution remains **NOT VERIFIED / PRE-EXISTING context**.
- `PREVIEW_FILE_RE`, `cleanup_preview_cache()`, and `POST /api/preview/cleanup` were not confirmed by the diff artifact; no claim is made.

## Safety classification
- Dirty change is real and preserved; no edits/formatting applied.
- No assumption made that this diff is safe to discard.
- Audit source-of-truth remains the working-tree file, but diff-attribution claims must be limited to diff evidence.

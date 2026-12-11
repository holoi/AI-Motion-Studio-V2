# C2-B2B Reparse Point / Junction Hotfix Report

- Run: `20261208-010500`
- Repo: `D:\AI-Motion-Studio-V2` (master @ `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`)
- Mode: narrow implementation + real Windows temp-fs regression. No production Trash/Cache touched. No API/worker/8130/TTS/FFmpeg/render.

## Problem (confirmed by prior audit)

Prior audit `docs/qa/stage-c2-b2b-symlink-audit/20261208-001500/` reproduced on real Windows temp FS:
- Junction A -> sibling real task B inside same trash root passed `safe_task_path()` because `resolve()` + `parent==root` returned B.
- Permanent delete path could delete B when asked to delete A.
- Restore/move could move B as A.
- Cleanup could resolve A and B to same B path.

This was a real reproduced safety issue (not hypothetical).

## Fix (narrow)

### `modules/voice/taogiongdoc/storage.py`
- Added `_is_reparse_point(path, st=None)` (fail-closed): detects `is_symlink()`, `is_junction()` when available, `FILE_ATTRIBUTE_REPARSE_POINT` attribute, and POSIX lstat symlink mode.
- `safe_task_path()` redesigned:
  1. validate task ID (unchanged `TASK_ID_RE`).
  2. resolve root.
  3. lexical candidate `root/task_id` (no traversal by id).
  4. `lstat()` the actual entry first when it exists (does not follow link).
  5. reject if reparse/symlink/junction/reparse-point attribute detected.
  6. only then resolve+containment check; require resolved parent==root and resolved name==task_id.
  7. for non-existent destination, still allow only safe in-root resolved path with same task id (needed for move target); fail-closed on OSError.
- `list_tasks()` hardened: uses `os.lstat()`/`_is_reparse_point()`; skips reparse-point entries; never reads manifest/size through link; keeps normal real dirs.

### `modules/voice/backend/main.py`
- `trash_library_task()`: added preflight `safe_task_path(OUTPUT_DIR, task_id)` before `task_manager.get()` (prevents reading sibling manifest via junction before move_task rejects) while preserving existing validate-before-get and busy checks.
- `cleanup_storage()` trash branch: explicit id validation; when task_ids provided => strict fail-closed; when cleaning all => skip unsafe/non-canonical/reparse entries (never resolve/delete link target); extra lstat/reparse attribute guard before append.

### No changes
`backend_paths.py`, `tools/path_manager.py`, `config.py`, `tts_engine.py`, voice registry/custom dict/model download/render pipeline unchanged. No new resolver.

## Flow protection (same guard)
All task-id flows use `safe_task_path()` / guarded listing:
- move_task source + target (safe_task_path both sides)
- trash_library_task (preflight + move_task)
- restore_library_task (move_task)
- permanently_delete_library_task (safe_task_path)
- cleanup_storage trash (safe_task_path + explicit reparse/dir guard)
- open_library_task_folder (safe_task_path)
- rename_library_task (safe_task_path)
- list_tasks (lstat/reparse guard)

Cleanup invalid junction entry: skipped in all-clean mode (no resolve to target, no delete target). Explicit invalid selected id remains fail-closed (400).

## Real Windows temp-FS regression tests

New: `tools/tests/test_c2b2b_reparse_guard.py` (temp roots only).

| Case | Result |
|---|---|
| A normal real dir accepted/listed/sentinel intact | PASS |
| B junction sibling A->B rejected; B accepted; list excludes A; no rmtree/move on B; B sentinel intact | PASS |
| C junction outside root rejected; outside sentinel intact | PASS |
| D directory symlink sibling/outside | NOT_VERIFIED (skipped: WinError 1314 privilege not held) |
| E destination nonexistent allowed; existing junction destination rejected; source/outside intact | PASS |
| F cleanup-all with junction A + real B: A skipped invalid, B selected once, only B rmtree once | PASS |
| G restore normal PASS; junction sibling source rejected; B sentinel intact; no dst/A | PASS |

## Targeted regressions

- `tools.tests.test_c2b2b_reparse_guard` ? PASS (7 run, 0 fail, 0 err, 1 skip symlink privilege)
- `tools.tests.test_c2b2a2_trash_validation_order` ? PASS (2/2)
- `tools.tests.test_c2b2b_qa_root_routing` ? PASS (4/4)
- `tools.tests.test_c2b2b_qa_root_routing_ops` ? PASS (1/1)

## Safety/limits

- No production data mutation.
- No destructive API calls.
- Symlink cases NOT_VERIFIED in this environment due to WinError 1314 (test skips explicitly; not claimed PASS). Guard code still checks `is_symlink()`/lstat symlink mode and should reject symlinks when present.
- TOCTOU window remains possible between lstat/check and later filesystem mutation (small, same as before); this fix removes the confirmed junction-resolve misidentification bug. No handle-based redesign attempted.
- Existing dirty worktree preserved.

## Status

- Task/Audio: SCOPED PASS.
- WAV Restore: SCOPED PASS.
- Trash/Cache QA routing: SCOPED PASS.
- Junction safety: **SCOPED PASS (real Windows junction sibling/outside/destination/cleanup/restore guarded by targeted temp-FS tests).**
- Symlink safety: **NOT_VERIFIED** (environment cannot create symlinks: WinError 1314; guard includes symlink checks).
- Voice Backend isolation: PARTIAL / NOT PROVEN.
- QA Worker: **BLOCKED** (voice backend isolation still partial; do not start runtime).
- Stage 1B: BLOCKED.

No M5.15.

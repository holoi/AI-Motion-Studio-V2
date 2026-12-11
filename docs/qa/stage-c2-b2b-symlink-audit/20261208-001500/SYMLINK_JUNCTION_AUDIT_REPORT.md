# C2-B2B Symlink/Junction Safety Audit (Read-only source audit + real temp FS tests)

- Run: `20261208-001500`
- Repo: `D:\AI-Motion-Studio-V2` (master @ `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`)
- Mode: READ-ONLY source audit + real temporary filesystem tests. **No source/config/test changes.**
- No production Trash/Cache touched. No API calls. No worker/8130/TTS/FFmpeg/render.

## Scope (only)

- `modules/voice/taogiongdoc/storage.py`: `safe_task_path()`, `move_task()`
- `modules/voice/backend/main.py`: `permanently_delete_library_task()`, `cleanup_storage()` trash branch, `restore_library_task()`
- Direct helpers used by those flows.

Not re-audited: Task/Audio, WAV restore, Path Manager, Trash/Cache routing, full repo.

## Source audit (key logic)

`storage.safe_task_path(root, task_id)` (`storage.py:27-33`):
- validates `TASK_ID_RE` (`^[0-9a-f]{12}$`)
- `root = root.resolve()`
- `candidate = (root / task_id).resolve()`  (**follows symlink/junction/reparse target**)
- accepts only if `candidate.parent == root`
- returns `candidate` (the **resolved** path, not the original link path)

`move_task()` (`storage.py:82-91`): uses `safe_task_path` for both source and target; rejects if target exists; then `shutil.move(str(source), str(target))` on resolved paths.

`permanently_delete_library_task()` (`main.py:1917-1930`): `safe_task_path(TRASH_DIR, task_id)` -> 404 if missing/not dir -> `shutil.rmtree(target)`.

`cleanup_storage()` trash (`main.py:1943-1964`): for selected/iterated task ids, `safe_task_path(TRASH_DIR, task_id)` then `shutil.rmtree(item)`.

`restore_library_task()` (`main.py:1903-1914`): `move_task(TRASH_DIR, OUTPUT_DIR, task_id)`.

## Real Windows temp-fs tests (executed)

Temp base: `%TEMP%\opencode_c2b2b_symlink_audit` (created and cleaned by test; external sentinel checked before/after). Two independent roots: `temporary_trash_root` / `temporary_external_root`. Task IDs are 12-hex. Cleanup removed junctions/symlinks before deleting roots; external sentinel remained intact.

Raw logs: `TEST_LOGS/real_link_tests.jsonl`, `TEST_LOGS/console.txt`.

### Results

| Case | Result |
|---|---|
| A. Normal real directory | **PASS** |
| B. Directory symlink -> sibling inside trash | **NOT_VERIFIED** (WinError 1314 privilege not held; no mutation) |
| C. Windows Junction -> sibling inside trash | **FAIL ? SIBLING_JUNCTION_DELETE_RISK** |
| D1. Directory symlink -> outside trash root | **NOT_VERIFIED** (WinError 1314) |
| D2. Windows Junction -> outside trash root | **PASS** (rejected by safe_task_path; no mutation; sentinel intact) |
| E1. Restore normal dir | **PASS** |
| E2. Restore symlink sibling source | **NOT_VERIFIED** (WinError 1314) |
| E3. Restore junction sibling source | **FAIL ? SIBLING_JUNCTION_MOVE_RISK** |
| E4. Restore symlink outside source | **NOT_VERIFIED** (WinError 1314) |
| F1. Cleanup trash junction sibling | **FAIL ? SIBLING_JUNCTION_DELETE_RISK** |
| F2. Cleanup trash symlink sibling | **NOT_VERIFIED** (WinError 1314) |

External sentinel final: **present, unchanged** (`EXTERNAL_SAFE`).

## Critical finding (FAIL)

### SIBLING_JUNCTION_DELETE_RISK / MOVE_RISK (Windows Junction)

Because `safe_task_path()` does `candidate.resolve()` then checks only `candidate.parent == root`, a junction named as a valid task id that points to a *sibling real task directory inside the same trash root* resolves to that sibling. The resolved sibling's parent is still the same root, so the helper **accepts** it and returns the **sibling's real path**.

Observed (real test):
- **C (permanent delete path):** requested delete of junction task `cccc3333dddd` (A) which pointed to real sibling `dddd3333eeee` (B, had sentinel). `safe_task_path` accepted and returned B's resolved path. `shutil.rmtree(target)` deleted **B**. B sentinel lost. Wrong task deleted.
- **E3 (restore/move path):** junction source A resolved to sibling B; `shutil.move` moved **B** to destination as `A` (`dst/ddee3344ff00` became real dir with B's content; B removed from source). Wrong object moved/renamed; source task identity corrupted.
- **F1 (cleanup trash loop):** both junction A and real B were iterated; both resolved to B's real path (targets contained B twice). First `rmtree` deleted B; second errored ENOENT. B sentinel lost.

This confirms the risk is real on Windows with Junctions (no admin privilege required; junction creation succeeded).

### Why outside-root junction was safe
D2: junction to external root resolved outside trash root; `parent==root` was false; helper rejected (`ValueError: Duong dan task khong an toan`). External sentinel intact.

### Symlink cases
Directory symlink creation failed with `WinError 1314 A required privilege is not held by the client` in this environment. No symlink mutation was performed. **Symlink sibling/outside cases are NOT_VERIFIED** (not PASS).

## Root cause

`safe_task_path()` validates containment of the *resolved target* but does not reject when the input path component is itself a reparse point/symlink/junction whose resolved target is a different object. For sibling-inside-root links, resolved target passes parent==root, so the helper authorizes mutation of the wrong object.

## Risk classification

- Normal directory: PASS
- Windows junction sibling (delete/restore/cleanup): **FAIL** (real)
- Windows junction outside root: PASS (rejected)
- Directory symlink cases: NOT_VERIFIED (privilege)
- Restore outside-root junction: NOT_VERIFIED by direct move test (but same helper rejection observed in D2; source-consistent)

## Recommended hotfix direction (report only, NOT applied)

Narrow fix in `storage.safe_task_path()` / callers: reject task path when the task entry itself is a symlink or reparse point/junction (before/alongside resolve), or require the resolved path name to match the requested task id and also reject reparse-point task entries. Must preserve existing valid-id and containment checks. Needs dedicated tests for junction/symlink (including WinError 1314 skip for symlink where unavailable).

Do not widen scope.

## Status

- Task/Audio: SCOPED PASS.
- WAV Restore: SCOPED PASS.
- Trash/Cache QA routing: SCOPED PASS.
- **Symlink/Junction: FAIL (Windows junction sibling delete/move risk confirmed). Symlink cases NOT_VERIFIED (privilege).**
- Voice Backend isolation: PARTIAL / NOT PROVEN.
- QA Worker: BLOCKED.
- Stage 1B: BLOCKED.

No M5.15.

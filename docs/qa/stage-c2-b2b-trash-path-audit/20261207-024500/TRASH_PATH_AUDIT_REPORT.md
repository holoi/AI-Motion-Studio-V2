# C2-B2B Trash/Restore/Delete Path Audit (Read-Only)

- Stage: `C2-B2B-TRASH-PATH-AUDIT` (read-only, no implementation)
- Run: `20261207-024500`
- Repo: `D:\AI-Motion-Studio-V2`
- Branch: `master`
- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`

## Scope

Audited only trash/restore/quarantine/permanent-delete/related `rmtree` flows:
- `modules/voice/backend/main.py` (library/trash/restore/open-folder/permanent-delete/cleanup/storage snapshot/reset)
- `modules/voice/taogiongdoc/storage.py` (task id/path validation, move, rename)
- `modules/voice/backend/config.py` / `backend_paths.py` only where used by these flows
- targeted existing tests: `tools/tests/test_c2b2a2_trash_validation_order.py` (order seam only)

Not audited/reopened: Task/Audio path isolation, PathManager internals broadly, TaskManager manifest containment (already C2-B2A2), full repo scan.

No API calls. No delete/move/unlink/rmtree executed. No worker/port 8130/TTS/FFmpeg/render. No source/config/test edits.

## Key findings

### F1 ? TRASH_DIR is hardcoded to production path (CRITICAL QA leak)
`main.py:127`: `TRASH_DIR = PROJECT_ROOT / "data" / "trash" / "tasks"`
Not routed through PathManager/backend_paths QA resolution. `OUTPUT_DIR` is QA-routed by config, but trash is not.

Impact:
- `audio_library` lists production trash in QA mode (`main.py:1843`).
- `_storage_snapshot` reads production trash size (`1824-1827`).
- `trash_library_task` moves QA task into production trash (`1878`).
- `restore_library_task` moves from production trash into QA OUTPUT_DIR (`1907`) ? cross-root contamination.
- `permanently_delete_library_task` deletes from production trash (`1923-1929`).
- `cleanup_storage` trash branch enumerates/deletes production trash (`1944-1964`).

### F2 ? `cleanup_storage` audio_cache is hardcoded to production path (QA leak)
`main.py:1940-1942`: `cache_audio = PROJECT_ROOT / "data" / "cache" / "audio"` then unlinks files recursively. QA cleanup can delete production cache audio.

### F3 ? rmtree scope is ID-contained but on production trash root
Both `rmtree` callsites (`main.py:1929`, `main.py:1964`) delete only paths returned by `safe_task_path(TRASH_DIR, task_id)` (or selected contained targets). `safe_task_path` enforces `^[0-9a-f]{12}$`, `resolve()`, and `candidate.parent == root` (`storage.py:27-33`). This blocks traversal/absolute/UNC/sibling/parent escape by construction for the resolved path.

But because `TRASH_DIR` is production-hardcoded, **scope is wrong for QA** (production trash root), even though parent/escape containment is present.

### F4 ? symlink/junction/reparse handling is NOT explicitly proven
`safe_task_path` uses `resolve()` + `parent == root`; this should reject a symlink/junction task-id entry that resolves outside the root (source reasoning). However there is no explicit reparse-point policy and no dedicated test. `shutil.rmtree` would follow/delete the resolved target path; containment depends on resolve+parent check. Classification: containment likely blocks resolved-outside escape, but symlink/junction/reparse is **NOT_VERIFIED** by test/runtime.

### F5 ? restore overwrite is blocked
`move_task` raises `FileExistsError` if target exists (`storage.py:87-88`); endpoint maps to 409 (`main.py:1912-1913`). No overwrite.

### F6 ? open-folder/rename/reset use QA-routed task roots with caller containment
- `open_library_task_folder` uses `safe_task_path(OUTPUT_DIR, task_id)` (QA-routed OUTPUT_DIR). Opens with `os.startfile` (Windows only). No delete/move.
- `rename_library_task` validates path via `safe_task_path(OUTPUT_DIR, task_id)` before manifest write and before TaskManager get/update.
- `reset_task` uses `_task_id_or_400` + `resolve_task_dir(TASK_AUDIO_ROOT, task_id)` and only unlinks `chunk_*` children. No rmtree.

These are safer by caller containment, but still not full runtime QA proof.

## Operation matrix (summary)

| Operation | Source root | Dest root | QA isolated? | ID/containment | Confirm/lock | Class |
|---|---|---|---:|---|---|---|
| Library list + snapshot | OUTPUT_DIR + **TRASH_DIR(prod)** + prod cache | N/A | NO | list filter only | N/A | QA_PRODUCTION_PATH_LEAK |
| Trash task | OUTPUT_DIR (QA) | **TRASH_DIR(prod)** | NO | `_task_id_or_400` + `safe_task_path` | TASK_MUTATION_LOCK | QA_PRODUCTION_PATH_LEAK |
| Restore task | **TRASH_DIR(prod)** | OUTPUT_DIR (QA) | NO | `safe_task_path` (in move_task) | TASK_MUTATION_LOCK; 409 on exists | QA_PRODUCTION_PATH_LEAK |
| Permanent delete task | **TRASH_DIR(prod)** | delete | NO | `safe_task_path` + confirm | TASK_MUTATION_LOCK + confirm | QA_PRODUCTION_PATH_LEAK |
| Cleanup previews | PREVIEW_DIR=OUTPUT_DIR/_preview | unlink files | YES by config | no user id | execute+confirm | SAFE_ONLY_AT_CALLER |
| Cleanup audio_cache | **PROJECT_ROOT/data/cache/audio (prod)** | unlink files | NO | n/a | execute+confirm | QA_PRODUCTION_PATH_LEAK |
| Cleanup trash | **TRASH_DIR(prod)** | rmtree selected task dirs | NO | `safe_task_path` per id | execute+confirm + lock | QA_PRODUCTION_PATH_LEAK |
| Open folder | OUTPUT_DIR (QA) | open | YES by config | `safe_task_path` | n/a | SAFE_ONLY_AT_CALLER |
| Rename | OUTPUT_DIR (QA) | write manifest | YES by config | `safe_task_path` + TM guard | n/a | SAFE_ONLY_AT_CALLER |
| Reset chunks | TASK_AUDIO_ROOT (QA) | unlink chunk_* | YES by config | _task_id_or_400 + resolve_task_dir | n/a | SAFE_ONLY_AT_CALLER |

## rmtree callsites

1. `main.py:1929 permanently_delete_library_task` -> `shutil.rmtree(target)` where `target=safe_task_path(TRASH_DIR, task_id)`. Contained to task dir; confirm required; **prod TRASH_DIR leak**.
2. `main.py:1964 cleanup_storage` trash branch -> `shutil.rmtree(item)` for prevalidated targets from `safe_task_path(TRASH_DIR, task_id)`. Confirm required; **prod TRASH_DIR leak**.

No other `rmtree` in backend/taogiongdoc source.

## Answers to required questions (per operation class)

- **Source/dest resolution:** see matrix/JSON.
- **QA writes inside QA root?** NO for trash/restore/permanent-delete/cleanup-trash/cleanup-audio-cache/snapshot trash. YES by config for OUTPUT_DIR-derived operations (preview cleanup, open, rename, reset).
- **Prod fallback?** YES (hardcoded) for all TRASH_DIR and audio_cache cleanup paths.
- **ID/canonical containment before FS op?** YES for task-id operations (`safe_task_path` / `_task_id_or_400` / `resolve_task_dir`).
- **Symlink/junction/reparse?** NOT_VERIFIED by test; code uses resolve+parent==root which likely blocks resolved-outside escapes.
- **Traversal/absolute/UNC/sibling escape?** Blocked by `TASK_ID_RE` + `safe_task_path` for task-id operations (source-verified).
- **rmtree can delete parent/prod/outside staging?** Parent/outside-staging blocked by containment; **production trash task dirs can be deleted in QA mode** due to wrong root.
- **Permanent delete confirmation/scope?** confirm required; scope limited to one task dir name-validated under TRASH_DIR; but root is production.
- **Restore overwrite existing data?** NO, target exists -> 409.

## Evidence gaps / not verified

- No runtime QA execution.
- No symlink/junction/reparse test for `safe_task_path` / trash ops.
- No test for TRASH_DIR QA routing (currently hardcoded).
- No test for cleanup_storage audio_cache/trash production leakage.
- `tools/tests/test_c2b2a2_trash_validation_order.py` exists but only covers get-before-validation ordering seam; does not cover trash root routing.

## Status (unchanged)

- Task/Audio path isolation: **SCOPED PASS**.
- WAV restore: **SCOPED PASS**.
- Voice Backend isolation: **PARTIAL / NOT PROVEN**.
- QA Worker start: **BLOCKED**.
- Stage 1B: **BLOCKED**.

No fixes applied.

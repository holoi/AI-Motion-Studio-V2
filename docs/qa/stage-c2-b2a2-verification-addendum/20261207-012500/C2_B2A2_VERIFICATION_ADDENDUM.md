# C2-B2A2 Verification Addendum ? Evidence Reconciliation + WAV Restore Edge-Case Audit

- Stage: `C2-B2A2-VERIFICATION-ADDENDUM` (read-only)
- Run: `20261207-012500`
- Repo: `D:\AI-Motion-Studio-V2`
- Branch: `master`
- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`

## 1) Scope

Read-only audit only. No source/test changes. No Voice Backend/worker/port 8130. No TTS/dialogue. No production task/audio read/write/delete/move. No FFmpeg/render. No git mutation.

## 2) Caller matrix reconciliation

Sources compared:
- `docs/qa/stage-c2-b2a2-implementation/20261207-003500/C2_B2A2_IMPLEMENTATION_REPORT.md`
- `docs/qa/stage-c2-b2a2-implementation/20261207-003500/REPOSITORY_CALLSITE_MATRIX.json`
- live static grep count (current worktree): `45` TaskManager callsites (`main.py` + `tts_engine.py`)

### Mismatch (confirmed)
- Report claim: `SAFE_BY_CONSTRUCTION=3`, `SAFE_ONLY_AT_ENDPOINT_BOUNDARY=42`, `QA_PRODUCTION_PATH_LEAK=0`, `NOT_VERIFIED=0`, total 45.
- Matrix JSON actual: `SAFE_BY_CONSTRUCTION=2`, `SAFE_ONLY_AT_ENDPOINT_BOUNDARY=43`, `QA_PRODUCTION_PATH_LEAK=0`, `NOT_VERIFIED=0`, total 45.
- Line-count total matches (45/45). Only classification count differs by 1.

### Row-level cause
`SAFE_BY_CONSTRUCTION` rows in matrix are only:
- `main.py:555 task_manager.create(...)` (generated UUID)
- `main.py:623 task_manager.create(...)` (generated UUID)

`main.py:1885 task_manager.reset(task_id)` (trash, after validation+move) is classified as `SAFE_ONLY_AT_ENDPOINT_BOUNDARY` in matrix, not `SAFE_BY_CONSTRUCTION`. Report narrative likely over-counted by 1.

### Semantics limitation (important)
Current schema cannot represent defense-in-depth after B2A2:
- many rows are endpoint-validated *and* now guarded by TaskManager internal validation/containment.
- some rows are internal/background flows using generated/propagated IDs (not endpoint-validated per request path) but now guarded by TaskManager.
- matrix uses `SAFE_ONLY_AT_ENDPOINT_BOUNDARY` for 43 rows, which is misleading where TaskManager now enforces own guard.

I did **not** rewrite the original matrix. Reconciled detail is in `CALLSITE_MATRIX_RECONCILIATION.json` with recommended schema:
`caller_kind`, `endpoint_validation`, `internal_generated_id`, `taskmanager_internal_guard`, `final_classification` where final enum includes `SAFE_BY_ENDPOINT_VALIDATION_PLUS_TASKMANAGER_GUARD` and `SAFE_BY_INTERNAL_FLOW_PLUS_TASKMANAGER_GUARD`.

## 3) WAV restore edge-case audit (`TaskManager._restore_unlocked`)

Static code fact (`tts_engine.py`): restore extracts only basename (`split('?path=')[-1]`, normalize backslashes, split `/`, take last segment), then resolves basename through `resolve_task_file(OUTPUT_DIR, task_id, filename)`. If resolver rejects, it sets `wav=None` and marks chunk missing/pending. It does **not** validate the original path contract/location.

Isolated QA-temp runtime probe (no `main.py` import, no worker/TTS) confirmed:

| Case | Outside file accessed? | Original path valid? | Restored result | Alias risk |
|---|---:|---:|---|---|
| valid `/tts/download_file?path=<tid>/chunk_0.wav` | NO | YES | done | NO |
| relative `chunk_0.wav` | NO | AMBIGUOUS/compat | done | LOW |
| `../outside/chunk_0.wav` | NO | NO | **done (alias)** | YES |
| `..\outside\chunk_0.wav` | NO | NO | **done (alias)** | YES |
| absolute Windows path | NO | NO | **done (alias)** | YES |
| UNC path | NO | NO | **done (alias)** | YES |
| sibling-task prefix collision (`../bbbb.../chunk_0.wav`) | NO | NO | **done (alias)** | YES |
| traversal basename same as internal file | NO | NO | **done (alias, critical)** | YES |

**Conclusion:** No direct outside-file read/write/stat was observed (containment blocks escape). But original path is not validated; malformed/escape paths can be silently accepted as `done` when a same-basename file exists inside the task. This is manifest-integrity aliasing risk (not direct path escape). See `WAV_RESTORE_EDGE_CASE_AUDIT.json`.

## 4) Implementation patch reconciliation

`docs/qa/stage-c2-b2a2-implementation/20261207-003500/IMPLEMENTATION_PATCH.diff` is **cumulative vs HEAD** (includes pre-existing dirty `main.py` changes and B2A2 changes). Confirmed by patch content (`git diff --unified=5 -- modules/voice/backend/tts_engine.py modules/voice/backend/main.py` was captured after implementation while `main.py` already had pre-existing uncommitted changes).

- `tts_engine.py` portion is B2A2-only (file was clean before slice).
- `main.py` stage-only git diff is **NOT safely reconstructable** from current dirty worktree without guessing/reverting unrelated dirty hunks.
- Provided `IMPLEMENTATION_DELTA.diff` with exact `tts_engine.py` git delta + explicit manual extract note for the B2A2-only `main.py` trash-order block. **Not a full git-stage-only patch.**

## 5) Test source review

Read actual tests (no rerun): `tools/tests/test_c2b2a2_task_manager_containment.py`, `tools/tests/test_c2b2a2_trash_validation_order.py`.
- Containment test covers valid QA/dev-compatible resolution, invalid IDs rejection/no-state-mutation/no-FS-side-effects, QA-root persistence, backslash traversal restore case, symlink/junction probe.
- Trash test covers AST ordering and runtime seam (real TaskManager + move_task, invalid ID rejected before tracked get/reset).
- Limitation: runtime seam mirrors fixed order using `resolve_task_dir` + `move_task`; endpoint uses `_task_id_or_400()` then `task_manager.get()` then `move_task()`. Same validation-before-get property for invalid IDs, but not an actual FastAPI route invocation.
- Also, current tests do **not** cover the basename-alias acceptance case found in WAV restore audit.

See `TEST_SOURCE_REVIEW.md`.

## 6) Status

- C2-B2A2 implementation: **SCOPED PASS, evidence clarifications required** (matrix count mismatch in report; patch is cumulative; WAV restore has basename-alias integrity gap but no outside-file escape proven).
- Voice Backend isolation: **PARTIAL / NOT PROVEN**.
- QA Worker start: **BLOCKED**.
- Stage 1B: **BLOCKED**.

No fixes applied.

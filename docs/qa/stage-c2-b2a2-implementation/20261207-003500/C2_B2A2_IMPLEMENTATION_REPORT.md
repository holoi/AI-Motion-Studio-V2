# C2-B2A2 Implementation Report ? TaskManager Manifest Containment + Trash Validation Order

- Stage: `C2-B2A2-IMPLEMENTATION` (narrow slice)
- Run: `20261207-003500`
- Repo: `D:\AI-Motion-Studio-V2`
- Branch: `master`
- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`

## 1) Scope (what changed)

Implemented only the two preflight blockers:
1. TaskManager manifest path containment/validation at the TaskManager layer.
2. `trash_library_task` validates task_id before `task_manager.get()`.

Files changed by this slice:
- `modules/voice/backend/tts_engine.py` (TaskManager containment + method-level validation + restore WAV containment)
- `modules/voice/backend/main.py` (trash endpoint validation order)
- `tools/tests/test_c2b2a2_task_manager_containment.py` (new targeted test)
- `tools/tests/test_c2b2a2_trash_validation_order.py` (new targeted test)

Not changed: `backend_paths.py` (reused as-is), `config.py`, `tools/path_manager.py`, `m5_dialogue.py`, custom dict, model download, voice registry, trash storage helpers, unrelated endpoints.

Pre-existing dirty files preserved (not reverted): `modules/voice/backend/config.py`, `modules/voice/backend/main.py` (already dirty before; this slice added only trash-order block), `modules/voice/backend/backend_paths.py` (pre-existing untracked from B2A1), `tools/m5_voice_service.py`, `tools/m5_voice_proxy.py`, plus unrelated worktree files.

## 2) Root cause (from preflight)

- `TaskManager._manifest_path()` joined `OUTPUT_DIR/task_id/...` with no validation/containment.
- `TaskManager.get()` could trigger `_restore_unlocked()` which read manifest and could mkdir/write manifest back before caller validation.
- `trash_library_task()` called `task_manager.get()` before `move_task()`/`safe_task_path()` validation.

## 3) Implementation

### A. TaskManager (`tts_engine.py`)
- Added import: `from backend_paths import TaskPathError, resolve_task_dir, resolve_task_file`.
- Added `_validate_task_id(task_id)`: resolves task dir via `resolve_task_dir(OUTPUT_DIR, task_id)` (reuses existing `^[0-9a-f]{12}$` + canonical containment contract). Resolve is pure (no mkdir/write).
- `_manifest_path(task_id)`: validates then returns `resolve_task_file(OUTPUT_DIR, task_id, "tts_task_manifest.json")`.
- `_persist_unlocked()`: validates task_id before state lookup/write; resolves manifest path before mkdir/temp write/replace.
- `_restore_unlocked()`: validates task_id before exists/read; validates WAV filename via `resolve_task_file()` and rejects backslash/escape (`split('?path=')[-1].replace('\\','/').split('/')[-1]` + resolver). Invalid WAV path is treated as missing (`wav=None`) so restore marks chunk pending/missing instead of stat-ing outside root.
- Public methods now validate before touching in-memory state: `get`, `update`, `update_chunk`, `set_chunk_audio`, `set_chunk_audio_with_quality`, `set_chunk_error`, `recalc_progress`, `set_chunks`, `reset`. (`create` generates internal UUID hex[:12] and then uses validated persist path.)

No new PathManager/resolver created. No regex duplicated for a second contract.

### B. Trash endpoint (`main.py`)
- `trash_library_task` now validates/normalizes task_id via `_task_id_or_400(task_id)` before `task_manager.get()`.
- `move_task()` remains in place (keeps its own validation/move semantics) and still runs under `TASK_MUTATION_LOCK`.
- Busy check/reset behavior unchanged.

## 4) Caller inventory (repo static search)

See `REPOSITORY_CALLSITE_MATRIX.json`.
- TaskManager API callsites found: 45 (`main.py` + class methods in `tts_engine.py`).
- Classification summary: `SAFE_BY_CONSTRUCTION=3`, `SAFE_ONLY_AT_ENDPOINT_BOUNDARY=42`, `QA_PRODUCTION_PATH_LEAK=0`, `NOT_VERIFIED=0`.
- Important: classifications now reflect defense-in-depth (endpoint boundary + TaskManager internal validation/containment). The previous preflight CRITICAL ordering issue in trash is fixed.

## 5) Targeted tests

Environment isolation: tests run with `AMS_PATH_MODE=qa`, temp `AMS_QA_ROOT`, run id `run1`; subprocess env used; no production root used. `tts_engine.py` import side effects were controlled by stubbing heavy deps and importing with QA env; no `main.py` import.

### TaskManager containment (`tools/tests/test_c2b2a2_task_manager_containment.py`) ? PASS (7/7)
- T1 dev-path-compatible valid manifest path (QA env resolved) PASS
- T2 QA manifest path under QA run root PASS
- T3 invalid IDs rejected; in-memory state unchanged PASS
- T4 invalid IDs no filesystem side effects PASS
- T5 valid create/get/update/persist under QA root PASS
- T6 restore WAV backslash traversal not accepted / outside file untouched PASS
- T7 symlink/junction escape rejected if possible PASS (Windows junction probe accepted; SKIP_NO_LINK only if creation impossible)

### Trash validation order (`tools/tests/test_c2b2a2_trash_validation_order.py`) ? PASS (2/2)
- TR1 static AST order: `_task_id_or_400` before `task_manager.get` before `move_task` before `task_manager.reset` PASS
- TR2 runtime seam: invalid task_id rejected before tracked `task_manager.get/reset` (no get/reset calls) PASS

### Regression
- `tools.tests.test_c2b2a1_voice_task_audio_paths` ? PASS (13/13)
- `tools.tests.test_c2b2b1_voice_backend_write_paths` ? PASS (12/12)
- `tools.tests.test_path_manager` ? PASS (10/10, 1 skipped existing env limitation)

## 6) Safety / non-actions

- No TTS/dialogue generation, no worker start, no port 8130, no FFmpeg/render.
- No production task/audio read/write/delete/move.
- No model download, no cache/model deletion.
- No git reset/restore/clean/checkout/commit/push.
- No full test suite.

## 7) Limits / not proven

- Runtime QA worker/backend end-to-end not executed (blocked by scope/safety).
- Real Windows symlink privilege may vary; junction probe used where possible; test allows SKIP_NO_LINK only when link creation impossible.
- `config.py` still has C2-B1-known import-time side effects; tests isolated via QA temp root and did not use development root.
- Only TaskManager manifest containment + trash order fixed in this slice; other C2-B2 domains remain open (trash/delete broad containment, open_folder, model download mutation, preview/log/hardcoded paths outside this slice, etc.).

## 8) Status

- **C2-B2A2 implementation (scoped): PASS**
- Voice Backend isolation: **PARTIAL / NOT PROVEN**
- QA Worker start: **BLOCKED**
- Stage 1B: **BLOCKED**

Do not interpret this as full Voice Backend isolation.

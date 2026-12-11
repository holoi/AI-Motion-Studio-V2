# C2-B2A2 Preflight Report ? TaskManager Manifest Path & Internal Caller Audit

- Stage: `C2-B2A2-PREFLIGHT` (READ-ONLY, no implementation)
- Run: `20261207-000500`
- Repo: `D:\AI-Motion-Studio-V2`
- Branch: `master`
- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Audit basis: static source inspection only (grep/read/AST-style line audit). No voice backend import, no worker start, no endpoint calls, no TTS, no task/manifest/audio mutation.

## 1) Scope audited

- `modules/voice/backend/tts_engine.py` ? `TaskManager` (`_manifest_path`, `_persist_unlocked`, `_restore_unlocked`, `get/create/update/*/reset`)
- `modules/voice/backend/main.py` ? all `task_manager.*` callsites + `trash_library_task` sequence
- `modules/voice/backend/config.py` ? `OUTPUT_DIR` resolution / QA fail-closed
- `modules/voice/backend/backend_paths.py` ? existing containment helpers (B2A1)
- `modules/voice/taogiongdoc/storage.py` ? `safe_task_path` / `move_task` validation
- `tools/path_manager.py` ? `voice_audio_root` mapping
- C2-B2A1 evidence/report and reconciliation V2 as context

## 2) Critical findings

### F1 ? TaskManager manifest path is NOT containment-safe by construction (CRITICAL)
`tts_engine.py:651-652`:
```py
def _manifest_path(self, task_id: str) -> Path:
    return OUTPUT_DIR / task_id / "tts_task_manifest.json"
```
No task_id validation, no canonicalization, no `commonpath`/realpath containment, no `backend_paths`/PathManager resolver. `task_id` is joined raw into `OUTPUT_DIR`.

### F2 ? TaskManager.get() can read and write before caller validation (CRITICAL)
- `get()` (`720-723`) returns in-memory task or calls `_restore_unlocked()`.
- `_restore_unlocked()` (`664-693`) reads manifest (`exists/read_text`), stats wav files, normalizes task, then calls `_persist_unlocked()` (WRITE).
- `_persist_unlocked()` (`654-662`) does `mkdir(parents=True, exist_ok=True)` and writes manifest temp+replace.
- None of these validate task_id.

Impact: an unvalidated caller can trigger manifest read and possible manifest directory creation/write under a path derived from attacker-controlled task_id.

### F3 ? trash_library_task ordering bug (CRITICAL)
`main.py:1867-1881`:
1. `task = await task_manager.get(task_id)` (line 1868) ? **no validation, possible read/write side effect**
2. busy check (1869-1870)
3. `move_task(OUTPUT_DIR, TRASH_DIR, task_id)` (1873) ? first real validation via `safe_task_path()` (`^[0-9a-f]{12}$` + canonical containment)
4. `task_manager.reset(task_id)` (1880) ? memory only

Validation happens AFTER TaskManager.get(). This violates containment-first ordering.

### F4 ? TaskManager is not wired to backend_paths/PathManager
`backend_paths.py` (B2A1) provides `resolve_task_dir/file/audio_path` and `task_audio_root` resolution, but `TaskManager` imports `OUTPUT_DIR` from config and joins paths directly. main.py uses `TASK_AUDIO_ROOT`/`task_path()` for FS ops in many endpoints, but manifest operations still go through TaskManager's unguarded path.

## 3) TaskManager API audit (static)

| Symbol | Lines | FS ops | Validation/containment |
|---|---:|---|---|
| `__init__` | 647-649 | none | n/a |
| `_manifest_path` | 651-652 | path join only | NONE |
| `_persist_unlocked` | 654-662 | mkdir, write_text temp, os.replace | NONE |
| `_restore_unlocked` | 664-693 | exists/read_text/stat + persist | NONE |
| `create` | 695-712 | persist | task_id generated internally (uuid hex[:12]) |
| `get` | 720-723 | restore (read+possible write) | NONE |
| `update/update_chunk/set_chunk_* /recalc/set_chunks` | 714-794 | persist when task exists | NONE |
| `reset` | 783-785 | memory pop only | NONE |

## 4) Caller matrix (classification)

Full per-caller detail: `TASK_MANAGER_CALLSITE_MATRIX.json`.

| Classification | Count (TaskManager callers) | Notes |
|---|---:|---|
| `SAFE_BY_CONSTRUCTION` | 2 | module init (no FS); reset() after validated move (memory only) |
| `SAFE_ONLY_AT_ENDPOINT_BOUNDARY` | 16 | endpoint validates task_id format via `_task_id_or_400`/safe_task_path before call, or internal generated ID; TaskManager itself still unguarded |
| `QA_PRODUCTION_PATH_LEAK` | 1 | `trash_library_task` get() before move_task() validation |
| `NOT_VERIFIED` | 0 | no unclassified callsites in scanned set; see limits |

Notable: `rename_library_task` is `SAFE_ONLY_AT_ENDPOINT_BOUNDARY` for ordering (safe_task_path before get) but still relies on endpoint boundary, not TaskManager containment.

## 5) OUTPUT_DIR resolution audit

Full detail: `OUTPUT_DIR_RESOLUTION_AUDIT.json`.

- Dev default (`config.py:79`): `output_dir = voice_root/data/audio` => `<project_root>/modules/voice/data/audio` (static). **Keeps current path by source.**
- Explicit dev (`config.py:104`): same.
- QA (`config.py:140`): `pm.get('voice_audio_root')` from `PathManager.for_qa(...)`; PathManager maps `voice_audio_root` to `<qa_root>/<run_id>/modules/voice/data/audio` (`path_manager.py:179/208`). **QA-routed by static source.**
- Invalid QA config: fail-closed (`config.py:65-68,114-121,124-127,151-157`) before side effects; **no production fallback**.
- Runtime values: **RUNTIME_VALUE_NOT_VERIFIED** (config import has side effects; no import executed).

Risk: OUTPUT_DIR is captured as global in config/main/tts_engine at import time. TaskManager has no independent root/containment parameter.

## 6) Manifest containment cases (static)

Full detail: `QA_MANIFEST_CONTAINMENT_AUDIT.json`.

| Case | Static verdict |
|---|---|
| valid 12-hex task_id | conditionally ok only if caller validated and OUTPUT_DIR trusted |
| `../` / `..\` traversal | FAIL_OPEN_IN_TASKMANAGER |
| absolute path | FAIL_OPEN_IN_TASKMANAGER (Path join semantics can discard base) |
| Windows drive path | FAIL_OPEN_IN_TASKMANAGER |
| UNC path | FAIL_OPEN_IN_TASKMANAGER |
| canonical escape | FAIL_OPEN_IN_TASKMANAGER (no realpath/commonpath) |
| symlink/junction escape | FAIL_OPEN_IN_TASKMANAGER (no reparse/symlink guard) |
| invalid QA root/run_id | PASS_BY_CONFIG_IMPORT_FAIL_CLOSED (config layer) |

TaskManager has no canonicalization/containment/validation. It cannot be considered safe for direct/internal calls.

## 7) Trash call sequence audit

Full detail: `TRASH_CALL_SEQUENCE_AUDIT.json`.

- `trash_library_task` reads manifest via `task_manager.get()` before `move_task()` validates task_id.
- `move_task()`/`safe_task_path()` is the first validator (good validator, wrong order for manifest read).
- `reset()` is memory-only.
- Trash and TaskManager share OUTPUT_DIR concept but not the same guard mechanism.
- Recommendation: separate small implementation slice (or combined with TaskManager containment) with tests proving invalid task_id causes no manifest read/write side effect.

## 8) Answers to required questions

1. **Does OUTPUT_DIR keep current dev path?** YES by static source (`modules/voice/data/audio`).
2. **Is QA OUTPUT_DIR routed under QA run root?** YES by static source when QA config valid; RUNTIME_VALUE_NOT_VERIFIED.
3. **Does invalid QA config fail closed?** YES by static source (`VoiceBackendPathError`, no fallback).
4. **Does `_manifest_path` have independent containment guard?** NO.
5. **Any internal caller bypassing endpoint validation?** YES: `trash_library_task` calls `get()` before validation (critical). Background/internal helpers also rely on prior validation/generated IDs, not TaskManager guard.
6. **Risk of reading/writing production manifest from QA?** STATIC_RISK_HIGH due to missing TaskManager containment/validation and ordering bug. Normal valid-QA config routes OUTPUT_DIR to QA (static), and invalid QA config fails closed; so not a QA fallback issue, but an unguarded-path/ordering issue. Runtime not verified.
7. **Does trash read task before validation?** YES.
8. **Does trash need a separate implementation slice?** YES_RECOMMENDED (small, focused, with ordering/side-effect tests).
9. **Smallest next code slice?** B2A2 implementation candidate: add task_id validation + canonical containment for TaskManager manifest paths (using backend_paths contract, no new PathManager) and reorder/fix `trash_library_task` to validate before any manifest access; keep behavior unchanged for valid IDs.
10. **Required targeted tests before implement?** invalid/traversal/absolute/UNC/drive task_id rejected by TaskManager path resolution; no mkdir/write/read outside root; trash rejects invalid ID before `task_manager.get` side effects; valid create/get/update/resume/trash flows unchanged; QA valid config routes manifest under QA output root; invalid QA config still fail-closed.

## 9) Not verified / limits

- Runtime OUTPUT_DIR values not verified (no config import/run).
- No runtime test executed.
- `download_file` had complex path handling around line ~1170-1260; file path containment was audited by B2A1 and code uses resolve helpers, but full endpoint behavior not runtime-proven here.
- Existing dirty worktree changes were not modified.

## 10) Git safety

- Before/after status and diff-stat captured (`GIT_BEFORE.txt`, `GIT_AFTER.txt`, `GIT_DIFF_STAT.txt`).
- No tracked source files modified by this audit.
- No commit/push/reset/restore/clean.

## Status

- C2-B2A2 Preflight: **PASS (audit delivered)**
- Voice Backend isolation: **PARTIAL / NOT PROVEN**
- QA Worker start: **BLOCKED**
- Stage 1B: **BLOCKED**

This is preflight only. No code was implemented.

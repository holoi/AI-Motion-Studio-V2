# C2-B2A1 — Voice Task / Audio Path Isolation and Path Containment

- Run ID: `20261206-201030`
- Stage: `C2-B2A1`
- Repo: `D:\AI-Motion-Studio-V2`
- Branch: `master`
- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Scoped result: **PASS (static + unit only; runtime not proven)**
- Overall Voice Backend isolation: **PARTIAL / NOT PROVEN**
- QA Worker start: **BLOCKED**
- Stage 1B: **BLOCKED**

## 1. Scope

This slice covers task and audio path isolation in `modules/voice/backend/main.py`:

- task directory and file resolution
- audio file download resolution
- task IDs supplied by user-facing endpoints
- chunk paths read from task manifests during merge
- QA path containment and fail-closed behavior

Out of scope and not changed:

- trash / permanent delete
- custom dictionary
- model download / resource catalog
- voice registry and voice sample endpoints
- dialogue cross-project import / merge
- `m5_dialogue.py`
- `CUSTOM_DICT_DIR.mkdir` and C2-B1 import side effects
- `TaskManager` internal manifest path implementation

## 2. Source implementation

### 2.1 `modules/voice/backend/backend_paths.py`

Extended the existing B2B1 resolver rather than creating a second Path Manager.

Added:

- `TaskPathError`
- exact task ID contract: `^[0-9a-f]{12}$`
- relative path validation rejecting NUL, empty, `.`, `..`, absolute, drive-qualified, and UNC forms
- canonical containment using `Path.resolve()` plus `os.path.realpath` / `os.path.commonpath`
- `resolve_task_dir(audio_root, task_id)`
- `resolve_task_file(audio_root, task_id, filename)`
- `resolve_audio_path(audio_root, relative_path)`
- `task_audio_root` in `resolve_backend_write_paths()`
- QA containment check for log dir, preview record, and task audio root

The helpers are pure: they do not create directories, open files, or write anything.

### 2.2 `modules/voice/backend/main.py`

Changes:

- imports the new helpers
- adds `TASK_AUDIO_ROOT = Path(_BACKEND_WRITE_PATHS["task_audio_root"])`
- adds `_task_id_or_400()` and `task_path()`
- `task_dir()` now validates through `task_path()` and remains the explicit mkdir-on-write helper
- validates task IDs at user-facing boundaries:
  - `resume_task`
  - `get_status`
  - `regenerate_chunk`
  - `update_segment_settings`
  - `merge_chunks`
  - `reset_task`
- `download_file()` now uses `resolve_audio_path()` and `resolve_task_file()`
- merge chunk paths read from manifests are validated against `TASK_AUDIO_ROOT` and must resolve inside the current task directory
- `_load_segments_meta()` and `reset_task()` use read-only `task_path()`, not mkdir-on-read `task_dir()`
- `reset_task()` initializes `preserved` before the existence check so a missing task directory cannot raise `UnboundLocalError`
- existing `safe_task_path(OUTPUT_DIR, ...)` library validation is preserved

Write-only call sites still use `task_dir()` and remain under the same task audio root.

## 3. Verified development behavior

| Item | Result |
|---|---|
| Task audio root | `modules/voice/data/audio` |
| Log directory | `modules/voice/logs` |
| Preview cleanup record | `modules/voice/data/cache/m4-preview-cleanup-record.json` |
| Task directory | `modules/voice/data/audio/<task_id>` |
| Audio file | `modules/voice/data/audio/<task_id>/<filename>` |
| Path Manager SHA-256 | unchanged `d887e8a87a78b2363f72c02849ded77f8dd5648c63a50f9ff3c920a39c005abe` |

## 4. Verified QA behavior

QA task audio root:

```text
<qa_root>/<run_id>/modules/voice/data/audio
```

QA task and audio paths resolve inside the QA run root and outside production audio. Invalid QA configuration raises `BackendWritePathError`; there is no production fallback.

## 5. Static verification

Verified by source inspection and AST assertions:

- `TASK_AUDIO_ROOT` is sourced from the backend path resolver.
- `task_path()` calls `resolve_task_dir`.
- `task_dir()` calls `task_path`.
- `_load_segments_meta()` uses read-only `task_path`.
- `download_file()` uses `resolve_audio_path` and `resolve_task_file`.
- At least six task-ID endpoint validations are present in `main.py`.
- No `OUTPUT_DIR / path` or `relative_to(OUTPUT_DIR` remains in in-scope path handling.
- `python -m py_compile` passed for `backend_paths.py`, `main.py`, and the B2A1 test file.
- `main.py` was not imported; only compiled statically.

Current callsite line references:

- `main.py:67` — `TASK_AUDIO_ROOT`
- `main.py:293` — `_task_id_or_400`
- `main.py:300` — `task_path`
- `main.py:304` — `task_dir`
- `main.py:791` — `resume_task` validation
- `main.py:803` — `get_status` validation
- `main.py:854` — `regenerate_chunk` validation
- `main.py:936` — `update_segment_settings` validation
- `main.py:989` — `merge_chunks` validation
- `main.py:1025` — merge chunk containment
- `main.py:1183` — `_load_segments_meta` read-only path
- `main.py:1195` — download path containment
- `main.py:1205` — download SRT containment
- `main.py:1260` — `_srt_result` task ID validation
- `main.py:1313` — `reset_task` validation
- `main.py:1854` — rename library validation
- `main.py:1887` — open library folder validation

## 6. Unit tests

Command:

```text
python -m unittest tools.tests.test_c2b2a1_voice_task_audio_paths -v
```

Result:

```text
Ran 13 tests in 2.119s
OK
```

All 13 tests passed, including:

- development task path compatibility
- QA task path containment
- development audio path compatibility
- QA audio path containment
- task ID traversal rejection
- filename traversal rejection
- absolute and UNC path rejection
- invalid QA configuration fail-closed
- no production fallback
- no directory creation during resolution
- canonical symlink/junction containment
- regression with B2B1 and Path Manager
- static routing audit

The regression test invokes both:

```text
tools.tests.test_c2b2b1_voice_backend_write_paths
tools.tests.test_path_manager
```

Both returned exit code 0.

Symlink/junction probe:

- Windows symlink creation was denied by privilege (`WinError 1314`).
- A Windows junction was created with `cmd /c mklink /J`.
- `Path.resolve()` resolved the junction to the outside directory.
- `resolve_task_dir()` rejected it with `TaskPathError`.
- The outside directory was not modified.

## 7. Negative cases

Rejected task IDs include traversal, separators, absolute paths, drive-qualified paths, UNC paths, uppercase hex, wrong length, empty string, and trailing space.

Rejected filenames include traversal, separators, absolute paths, drive-qualified paths, UNC paths, `.`, `..`, empty string, NUL, and mixed traversal.

Rejected audio paths include absolute paths, drive-qualified paths, UNC paths, leading traversal, internal traversal, duplicate separators, and dot segments.

## 8. Git and scope preservation

Baseline before B2A1 edits:

- `tracked_modified=18`
- `staged=0`
- `deleted=0`
- `main_sha256=934290139684ee2fef9e633a96374a690237a469e0de8b9a533577b038607fe1`
- `backend_paths_sha256=4283ca76fe73c49e2ff6b81519182f788e3c448be8132b1d010d25fa69163cce`

After B2A1 edits:

- `tracked_modified=18` (unchanged set)
- `staged=0`
- `deleted=0`
- `main_sha256=8870745a0f93dbd972b008c6b1e6c95cd8d0929f9826287b61465eecbfecc764`
- `backend_paths_sha256=a83b5a210ba8e3a139462b53f507a0cbf9c01104f5e762dbf015b93495395366`
- `path_manager_sha256=d887e8a87a78b2363f72c02849ded77f8dd5648c63a50f9ff3c920a39c005abe` (unchanged)

`main.py` diff grew from 27 to 79 changed lines, matching the B2A1 additions. The 18 tracked modified files are the same set before and after. No staged or deleted files were introduced.

No commit, push, reset, restore, clean, or checkout was performed.

## 9. Runtime behavior not yet verified

The following are **NOT PROVEN**:

- actual endpoint behavior in a running FastAPI process
- `main.py` import under the real service lifecycle
- `TaskManager._manifest_path` enforcement independent of endpoint validation
- actual download / SRT / merge / reset behavior with real task data
- Voice Worker startup and port 8130
- TTS generation, audio creation, FFmpeg, MP4 render

No real endpoint, worker, TTS, FFmpeg, audio, or production data write was performed.

## 10. Known limitations / blockers

- `modules/voice/backend/tts_engine.py:651` still builds manifest paths with `OUTPUT_DIR / task_id` internally. Endpoint validation is the current boundary; internal hardening is not part of B2A1.
- `TRASH_DIR`, `HISTORY_FILE`, voice sample endpoints, storage snapshot paths, custom dictionary, and permanent delete are outside this slice.
- `trash_library_task` calls `task_manager.get` before `move_task` validation; trash is outside B2A1 scope and remains a known blocker.
- `CUSTOM_DICT_DIR.mkdir` and C2-B1 import side effects remain unresolved.
- Static line numbers are captured from the current source and may drift.
- Symlink creation itself was not possible without privilege; junction canonicalization was proven instead.

## 11. Status discipline

This slice is marked **PASS** only for the scoped static and unit evidence above.

Overall status remains:

- Voice Backend isolation: **PARTIAL / NOT PROVEN**
- QA Worker start: **BLOCKED**
- Stage 1B: **BLOCKED**

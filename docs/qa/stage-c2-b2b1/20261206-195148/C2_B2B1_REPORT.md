# C2-B2B1 — Voice Backend Lazy Log Directory + Preview Cleanup Record Path Isolation

- Run ID: `20261206-195148`
- Date: `2026-12-06`
- Scope: `modules/voice/backend/main.py` LOG_DIR import side effect and preview cleanup record path
- Branch: `master`
- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`

## 0. Status discipline

| Item | Status | Basis |
|---|---|---|
| C2-B2B1 (scoped) | **PASS** | T01–T12 pass; scoped import-time path code is side-effect free; dev paths unchanged; QA paths are contained; no production fallback |
| Voice Backend isolation | **PARTIAL / NOT PROVEN** | Only the two B2B1 paths were audited/fixed. `config.py` still performs C2-B1 import side effects and `main.py` still has an out-of-scope module-level `CUSTOM_DICT_DIR.mkdir` |
| QA Worker start | **BLOCKED** | Unchanged from prior stage |
| Stage 1B | **BLOCKED** | Unchanged from prior stage |

This report does not claim the whole Voice Backend is import-safe, does not claim QA Worker readiness, and does not claim end-to-end TTS/preview behavior was exercised.

## 1. Root cause before the fix

### 1.1 LOG_DIR import-time directory creation

Before B2B1, `main.py` created the log directory during module import:

```python
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
```

Because `main.py` defines `PROJECT_ROOT = modules/voice`, this resolved to the production path `modules/voice/logs` in every mode, including QA. Importing the backend therefore mutated the filesystem before any endpoint or log record existed.

### 1.2 Preview cleanup record hardcoded to production cache

The pre-existing uncommitted preview-retention change called:

```python
m4_storage_lifecycle.preview_apply(
    preview_dir, plan,
    PROJECT_ROOT / "data" / "cache" / "m4-preview-cleanup-record.json",
    max_files=PREVIEW_CACHE_MAX_FILES)
```

This resolved to `modules/voice/data/cache/m4-preview-cleanup-record.json` in every mode. In QA there was no redirection and no containment check, so the record could still be written to the production voice cache.

The pre-existing dirty diff is documented in `docs/qa/stage-c2-b2-preflight/20261206-reconciliation/MAIN_PY_EXISTING_DIFF_AUDIT_CORRECTED.md`; it was preserved, not discarded or rewritten.

## 2. Callsites checked

### 2.1 LOG_DIR

| Location | Use | Finding |
|---|---|---|
| `main.py:64` | `LOG_DIR` assignment | Replaced with resolver output; exactly one assignment |
| `main.py` (removed) | `LOG_DIR.mkdir(parents=True, exist_ok=True)` | Removed; no equivalent remains |
| `main.py:69` | `LazyRotatingFileHandler(LOG_DIR / "backend.log", ...)` | Handler opens file lazily (`delay=True`) and creates its parent only on first emit |
| `main.py:85` | Error message mentions `logs/backend.log` | String only; no filesystem access |
| Repository search | External `main.LOG_DIR` consumers | None found outside `main.py` (excluding `.venv`/`__pycache__` binaries) |

The logger itself uses the module-level `logger` object for diagnostics; no log read, cleanup, or directory-management callsite exists in `main.py`.

### 2.2 Preview cleanup record

| Location | Use | Finding |
|---|---|---|
| `main.py:65` | `PREVIEW_CLEANUP_RECORD` assignment | Exactly one assignment, sourced from the same resolver |
| `main.py:514-516` | `m4_storage_lifecycle.preview_apply(..., PREVIEW_CLEANUP_RECORD, ...)` | The only write callsite |
| Repository search | Read callsite | None exists; there is no read path to update |
| `tools/m4_storage_lifecycle.py:24` | `PREVIEW_RECORD` filename constant | Reused; filename remains `m4-preview-cleanup-record.json` |
| Repository search | Hardcoded record filename/path in `main.py` | None remains |

Preview cleanup and lifecycle business logic were not changed. Only the supplied record path changed.

## 3. Files modified or added

| File | Change | Before SHA-256 / bytes | After SHA-256 / bytes |
|---|---|---|---|
| `modules/voice/backend/main.py` | Lazy log handler, resolver-based `LOG_DIR`, resolver-based `PREVIEW_CLEANUP_RECORD`, record path passed to `preview_apply` | `2e2e7b2222901b5ec01c5ad02c226babad244e779e49c6db3ea199aeba857faa` / 82,598 | `934290139684ee2fef9e633a96374a690237a469e0de8b9a533577b038607fe1` / 82,721 |
| `modules/voice/backend/backend_paths.py` | New pure resolver + lazy handler | — | `4283ca76fe73c49e2ff6b81519182f788e3c448be8132b1d010d25fa69163cce` / 4,207 |
| `tools/tests/test_c2b2b1_voice_backend_write_paths.py` | New targeted T01–T12 suite | — | `a42bd1e1947ef27e2e4eeb803a972ce31c51865376d7a33577de436633a4236d` / 10,147 |
| `docs/qa/stage-c2-b2b1/20261206-195148/` | Evidence package for this run | — | See `MANIFEST.json` |

Not modified:

- `tools/path_manager.py` — SHA-256 unchanged before/after: `d887e8a87a78b2363f72c02849ded77f8dd5648c63a50f9ff3c920a39c005abe`
- `modules/voice/backend/config.py`
- `tools/m4_storage_lifecycle.py`
- `tools/m5_voice_service.py`, `tools/m5_voice_proxy.py`, dialogue, models, registry, audio/cache data
- Other endpoint or voice modules

No new Path Manager key was required. `voice_logs_root` and `voice_cache_root` already map exactly to the legacy development locations when evaluated from the repository root; `backend_paths.py` reuses them and therefore does not duplicate path policy.

## 4. Existing diffs preserved

The baseline `main.py` was already dirty before B2B1. Its hash (`2e2e7b...`) matched the latest C2-B2 reconciliation evidence. The existing changes were preserved:

- `import m4_storage_lifecycle`
- `PREVIEW_CACHE_MAX_BYTES`, `PREVIEW_CACHE_MAX_AGE_SECONDS`, `PREVIEW_CACHE_MAX_FILES` config imports
- The `preview_plan(...)` / `preview_apply(...)` retention block inside `preview_tts`

Only the following B2B1-specific edits were made inside that region:

- Replaced the hardcoded record argument with `PREVIEW_CLEANUP_RECORD`
- Replaced the eager logger setup with the lazy handler/resolver setup

The other 17 tracked modified files were not touched by B2B1. The tracked modified file set is identical before and after (18 files).

## 5. Development paths before/after

| Path | Before | After | Behavior change |
|---|---|---|---|
| `LOG_DIR` | `D:\AI-Motion-Studio-V2\modules\voice\logs` | `D:\AI-Motion-Studio-V2\modules\voice\logs` | Same location; import-time `mkdir` removed; directory/file created only on first emit |
| `PREVIEW_CLEANUP_RECORD` | `D:\AI-Motion-Studio-V2\modules\voice\data\cache\m4-preview-cleanup-record.json` | `D:\AI-Motion-Studio-V2\modules\voice\data\cache\m4-preview-cleanup-record.json` | Same location; now produced by one resolver |

Development output is confirmed in `PATH_RESOLUTION_TESTS.json.development_paths`.

Production state after the work: `modules/voice/logs/backend.log` remains 0 bytes with mtime `2026-11-27 12:20:45`; `modules/voice/data/cache` is absent and no preview cleanup record exists. See `PRODUCTION_PATH_STATE.json`.

## 6. QA paths before/after

| Path | Before | After |
|---|---|---|
| `LOG_DIR` | Production `modules/voice/logs` (created at import) | `<qa_root>/<run_id>/modules/voice/logs` |
| `PREVIEW_CLEANUP_RECORD` | Production `modules/voice/data/cache/m4-preview-cleanup-record.json` | `<qa_root>/<run_id>/modules/voice/data/cache/m4-preview-cleanup-record.json` |

Example from `PATH_RESOLUTION_TESTS.json`:

- `qa_root`: `C:\Users\hophu\AppData\Local\Temp\tmpp6_p2l1v\qa`
- `run_id`: `run_b2b1_path_check`
- log: `...\qa\run_b2b1_path_check\modules\voice\logs`
- record: `...\qa\run_b2b1_path_check\modules\voice\data\cache\m4-preview-cleanup-record.json`

Containment checks in `backend_paths.py` use the QA run root (`qa_root / run_id`), not `PathManager.get("run_root")` (which is the `run/` subdirectory). Invalid mode, partial QA config, a non-absolute/nonexistent QA root, or an escaping resolved path raises `BackendWritePathError`; there is no fallback to production.

Integration observation: `INTEGRATION_QA_PATHS.json` records `log_exists_after_resolve: true`. That directory was created by the existing C2-B1 `config.py` import side effect in QA mode, not by this resolver. The record does not exist after resolution (`record_exists_after_resolve: false`). This is reported rather than attributed to B2B1.

## 7. T01–T12 results

Command: `python -m unittest tools.tests.test_c2b2b1_voice_backend_write_paths -v`
Result: 12 tests, 0 failures, 0 errors, `OK` in `1.047s` (`TEST_OUTPUT.txt`).

| ID | Check | Result | Evidence |
|---|---|---|---|
| T01 | Development LOG_DIR unchanged | PASS | Resolves to `D:/AI-Motion-Studio-V2/modules/voice/logs` |
| T02 | QA LOG_DIR inside QA run root | PASS | Resolves under `<qa_root>/<run_id>`, not under project root |
| T03 | Import-time LOG_DIR creates no directory/file | PASS | Static AST: no `LOG_DIR.mkdir`, no base `RotatingFileHandler` import; `backend_paths` import probe leaves production logs/cache unchanged. `main.py` itself was not imported because of known out-of-scope import effects |
| T04 | Lazy log directory created only on actual write | PASS | Handler `stream is None` after construction; directory/file appear only on first `emit` |
| T05 | Invalid QA path fail-closed | PASS | Missing root/run, relative root, nonexistent root, project-root root, bad mode, dev+QA mix all raise `BackendWritePathError` |
| T06 | QA path traversal rejected | PASS | `..`, `../escape`, `..\escape`, `a/b`, `a\b`, `.`, empty, drive/UNC forms rejected |
| T07 | Preview cleanup development path unchanged | PASS | Resolves to `modules/voice/data/cache/m4-preview-cleanup-record.json` |
| T08 | Preview cleanup QA path inside QA run root | PASS | Resolves under `<qa_root>/<run_id>`, not production cache |
| T09 | Read/write use the same resolver | PASS | One `PREVIEW_CLEANUP_RECORD =` assignment; one `preview_apply` call uses it; no literal filename in `main.py`; no read callsite exists |
| T10 | No QA-to-production fallback | PASS | QA log/record are outside production log/cache; one `LOG_DIR` assignment and no `LOG_DIR.mkdir`; invalid config raises instead of falling back |
| T11 | Existing preview lifecycle not broken | PASS | AST confirms `preview_plan` and `preview_apply` remain in `preview_tts` |
| T12 | Existing Path Manager tests no regression | PASS | 10 tests: 9 pass, 1 environment-limited symlink skip, exit 0 |

Regression evidence (not required by B2B1 but run to detect collateral damage):

- `tools.tests.test_path_manager`: `Ran 10 tests`, `OK (skipped=1)` in `0.385s` (`PATH_MANAGER_TEST_OUTPUT.txt`)
- C2-B1 config suite: `Ran 9 tests`, `OK` in `5.719s` (`REGRESSION_C2B1_OUTPUT.txt`)
- C2-A service paths suite: `Ran 12 tests`, `OK` in `0.562s` (`REGRESSION_C2A_OUTPUT.txt`)

No Voice Worker, port 8130, real TTS, model download, registry write, audio creation/deletion, dialogue generation, FFmpeg, MP4 render, or real endpoint was invoked.

## 8. Import side effects: scoped result and out-of-scope blockers

### 8.1 Scoped result

`IMPORT_SIDE_EFFECT_AUDIT.json` records:

- Resolver call at `main.py:63`; `LOG_DIR` assignment at line 64; `PREVIEW_CLEANUP_RECORD` assignment at line 65.
- `LazyRotatingFileHandler` construction at line 69 with `delay=True`.
- The only `mkdir` in `backend_paths.py` is inside `LazyRotatingFileHandler.emit` (line 109), not at import or construction.
- The resolver and handler constructor contain no `mkdir`.
- Static inspection finds no `LOG_DIR.mkdir` and no import of the base `RotatingFileHandler` in `main.py`.
- Importing `backend_paths` directly leaves production logs/cache unchanged.

Therefore, **the two scoped paths no longer cause import-time filesystem mutation from `main.py`'s own code**.

### 8.2 Out-of-scope effects that still exist

These were documented, not fixed:

1. `modules/voice/backend/config.py:177-203` — `_ensure_config_side_effects(...)` creates config-owned directories after validation. In QA mode these are inside the QA run root; in development it creates `custom_dict` and `output`. Because `main.py` imports `config`, this still runs on a real `main.py` import.
2. `modules/voice/backend/config.py:323-325` — `_ensure_config_side_effects(...)` and `setup_hf_env()` run at config import and set Hugging Face environment variables.
3. `modules/voice/backend/main.py:1605` — `CUSTOM_DICT_DIR.mkdir(parents=True, exist_ok=True)` remains a module-level import-time side effect, outside the LOG_DIR/preview-record scope.

Consequently, this report does **not** mark the full backend import as side-effect free.

## 9. Git branch/HEAD/status before and after

| Field | Before | After |
|---|---|---|
| Branch | `master` | `master` |
| HEAD | `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` | `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` |
| Tracked modified | 18 | 18 (same file set) |
| Staged | 0 | 0 |
| Deleted tracked | 0 | 0 |
| Diff stat | `18 files changed, 1242 insertions(+), 142 deletions(-)` | `18 files changed, 1248 insertions(+), 147 deletions(-)` |
| Path Manager hash | `d887e8a8...c005abe` | `d887e8a8...c005abe` (unchanged) |

New untracked content attributable to B2B1:

- `modules/voice/backend/backend_paths.py`
- `tools/tests/test_c2b2b1_voice_backend_write_paths.py` (inside the pre-existing untracked `tools/tests/` directory)
- `docs/qa/stage-c2-b2b1/20261206-195148/` (new run under the pre-existing untracked `docs/qa/stage-c2-b2b1/` directory)

No pre-existing tracked file was added to or removed from the modified set. No historical evidence was overwritten. No commit, push, reset, restore, clean, checkout, or stash was performed.

## 10. Remaining blockers and limits of proof

1. **Full import audit still blocked** by `config.py` C2-B1 side effects and the `CUSTOM_DICT_DIR.mkdir` at `main.py:1605`. B2B1 only removed the scoped LOG_DIR/record import side effects.
2. **`main.py` was not imported** during this slice, because of those out-of-scope effects. T03 is therefore static plus a direct `backend_paths` import probe, not a real backend import.
3. **Runtime logging not exercised end-to-end.** The lazy handler was unit-tested through first emit, but no real backend log record was generated.
4. **Preview write not executed.** Path resolution and AST preservation were verified, but no preview audio was created and no cleanup record was written by an endpoint.
5. **No preview record read callsite exists.** T09 covers the single write path only; if a read path is added later, it must use the same resolver.
6. **QA integration was resolver-level only.** No QA worker, port, endpoint, or TTS request was run.
7. **Symlink containment test was skipped** due to environment limitations; the existing Path Manager skip remains.
8. **Voice Backend isolation remains PARTIAL / NOT PROVEN; QA Worker start remains BLOCKED; Stage 1B remains BLOCKED.** B2B1 must be reviewed before starting another slice.

## Evidence files

- `GIT_BEFORE.txt`
- `GIT_AFTER.txt`
- `GIT_DIFF_STAT_BEFORE.txt`
- `GIT_DIFF_STAT.txt`
- `GIT_DIFF_STAT_CACHED_BEFORE.txt`
- `GIT_DIFF_STAT_CACHED_AFTER.txt`
- `MAIN_PY_DIFF_AFTER.txt`
- `TEST_OUTPUT.txt`
- `PATH_MANAGER_TEST_OUTPUT.txt`
- `REGRESSION_C2B1_OUTPUT.txt`
- `REGRESSION_C2A_OUTPUT.txt`
- `PATH_RESOLUTION_TESTS.json`
- `IMPORT_SIDE_EFFECT_AUDIT.json`
- `INTEGRATION_QA_PATHS.json`
- `PRODUCTION_PATH_STATE.json`
- `MANIFEST.json`

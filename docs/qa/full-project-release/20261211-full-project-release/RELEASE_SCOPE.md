# Full Project Release Scope — 2026-12-11

- Release branch: `release/v2-full-2026-12-11`
- Base: `master` at `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Working tree: preserved in place; no reset, clean, restore, checkout-overwrite, stash, or deletion
- Exact include list: `RELEASE_INCLUDE_FILES.txt`
- Exact exclude list with reasons: `RELEASE_EXCLUDE_FILES.txt`
- Machine summary: `RELEASE_SCOPE_SUMMARY.json`

## Included

| Category | Count | Notes |
|---|---:|---|
| Required source | 43 | backend, V2 frontend/runtime, voice tooling, path manager, storage lifecycle |
| Required config/data | 4 | QA character sample configs/data referenced by the tracked library |
| Tests and fixtures | 37 | `tools/tests/` and `evidence/qa-fixtures/` |
| Documentation / QA evidence | 1,080 | README, project docs, maintenance reports, QA reports/manifests/captures, Stage 1B.3 evidence |
| Release metadata | 8 | Git snapshots, inventory, hashes, scope and audit files |

Total included at scope generation: **1,172 files / ~26.7 MB**. The final count grows slightly when all release evidence and the final report are added.

## Excluded (retained locally)

| Reason | Count | Examples |
|---|---:|---|
| Local runtime or user data | 1,355 | `v2/scenes/`, `v2/projects/`, `v2/render/jobs/`, `v2/data/director/`, `v2/data/scenes/` |
| QA ZIP bundles | 48 | large/duplicated evidence archives under `docs/qa/`; reports and manifests remain included |
| Scratch scripts | 1 | `_x.ps1`; `tools/_tmp_*` files are also excluded by the explicit scope filter |
| Ignored local state | — | `.venv/`, `tmp/`, `run/`, logs, media renders, browser profiles |

These files are not deleted. They remain in the working tree for the developer. Runtime/media files already ignored by `.gitignore` are not staged automatically.

## Required untracked dependencies resolved

| File | Imported by | Included |
|---|---|---|
| `modules/voice/backend/backend_paths.py` | `main.py`, `tts_engine.py`, tests | yes |
| `tools/path_manager.py` | `config.py`, `m5_voice_service.py`, `m5_voice_registry.py`, tests | yes |
| `tools/m4_storage_lifecycle.py` | `main.py`, `serve.py`, M4 QA tools, `backend_paths.py` | yes |

The full test suite imports these modules and passes, so the release no longer depends on untracked runtime files.

## Integrity

- Project/source state is committed from the current working tree, not from `HEAD`.
- `master` and `origin/backup/m5.2-wip` are not modified or pushed by this release.
- No force push, merge into master, or history rewrite.

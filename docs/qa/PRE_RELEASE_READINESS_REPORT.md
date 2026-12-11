# Pre-Release Readiness Report — Full Project Release

- Run: `20261211-full-project-release`
- Date: 2026-12-11
- Branch: `release/v2-full-2026-12-11`
- Base: `master` at `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Release content commit: `b23506477c5dfaf12216eeca9204ee1fea9c7674`
- Push target: `origin/release/v2-full-2026-12-11`
- GitHub branch: <https://github.com/holoi/AI-Motion-Studio-V2/tree/release/v2-full-2026-12-11>
- Final status: **RELEASE_PUBLISHED**

This report is committed in a follow-up documentation-only commit on the same branch. The release content commit above contains the complete project release; that commit was pushed without force and verified against the remote.

## Published scope

| Category | Count | Notes |
|---|---:|---|
| Required source | 43 | Backend, V2 frontend/runtime, voice tooling, path manager, storage lifecycle |
| Required config/data | 4 | QA character sample configs/data referenced by the tracked library |
| Tests and fixtures | 37 | `tools/tests/` and `evidence/qa-fixtures/` |
| Documentation / QA evidence | 1,080 | README, project docs, maintenance reports, QA reports/manifests/captures, Stage 1B.3 evidence |
| Release metadata | 17 | Git snapshots, inventory, hashes, scope/audit files, and final test/dependency/integrity evidence |
| **Total staged** | **1,181** | **26,897,857 bytes; 424,358 insertions, 254 deletions** |

The release includes the full current project: application/backend, V2 frontend, Character Library/Builder, Scene Studio, Director/timeline, animation runtime, dialogue/lip-sync, voice backend/registry, render manager, Storage Manager, tests/fixtures, required assets, documentation, and existing QA evidence.

## Excluded and retained locally

| Reason | Count | Examples |
|---|---:|---|
| Local runtime or user data | 1,355 | `v2/scenes/`, `v2/projects/`, `v2/render/`, `v2/data/director/`, `v2/data/scenes/` |
| QA ZIP bundles | 48 | Large/duplicated evidence archives under `docs/qa/`; text/JSON reports and manifests remain included |
| Scratch scripts | 1 | `_x.ps1`; `tools/_tmp_*` are also excluded |
| Ignored local state | — | `.venv/`, `tmp/`, `run/`, logs, media renders, browser profiles |

Excluded files were not deleted or overwritten. No broad `.gitignore` rule was added to hide required source; excluded content was filtered by explicit scope.

## Required untracked dependencies

| File | Imported by | Status |
|---|---|---|
| `modules/voice/backend/backend_paths.py` | Voice backend entry points, engine, containment tests | Included |
| `tools/path_manager.py` | Voice backend config/paths, voice service/registry, tests | Included |
| `tools/m4_storage_lifecycle.py` | Voice backend, launcher/server, M4 QA tools | Included |

Static import search plus full test execution confirmed these are required, not optional. All are present in the release commit. Details: `docs/qa/full-project-release/20261211-full-project-release/UNTRACKED_DEPENDENCY_VERIFICATION.json`.

## Verification

### Test suite

```text
python -m pytest -q tools/tests
115 passed, 3 skipped, 1 warning, 94 subtests passed in 18.51s
```

- Exit code: 0
- Failures: 0
- Skips: Windows symlink-privilege limitations (`WinError 1314`), not product failures.
- Log: `docs/qa/full-project-release/20261211-full-project-release/logs/FULL_SUITE_AFTER_FIX.log` (ignored by `*.log`, retained locally).

Three pre-existing failures were resolved in test infrastructure only:

1. Stale QA-stop test now asserts the current safe `nothing-to-stop` behavior; production was not changed.
2. Two `pydub` stubs now provide the `pydub.silence.detect_silence` import expected by production.

No production behavior was altered to hide a failure. Evidence: `TEST_RESULTS.json`.

### Stage 1B.3 containment and caption

- Manifest chunk path containment and route-level task-ID validation: PASS (existing Stage 1B.3 evidence reused; Gate A–F not rerun without cause).
- Landscape render: 1280×720, 30 fps, H.264/AAC mono, 669 frames, 22.300 s.
- Compact landscape caption inside safe margins and clear of character feet; portrait/1080p geometry unchanged by tests.
- Evidence: `docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/`.

### Production integrity

All nine production roots match the Stage 1B.3 baseline:

| Root | Baseline | After | Status |
|---|---:|---:|---|
| `run` | 17 | 17 | unchanged |
| `v2/data` | 219 | 219 | unchanged |
| `v2/scenes` | 1978 | 1978 | unchanged |
| `v2/render` | 569 | 569 | unchanged |
| `v2/output` | 31 | 31 | unchanged |
| `v2/projects` | 773 | 773 | unchanged |
| `modules/voice/data` | 343 | 343 | unchanged |
| `modules/voice/logs` | 1 | 1 | unchanged |
| `modules/voice/registry` | 1 | 1 | unchanged |

No worker was started during release verification. Ports checked: 8130 and 18141; neither was listening. Evidence: `PRODUCTION_INTEGRITY_AFTER_RELEASE.json`.

## Security and `.gitignore` audit

- No repository `.env` / `.env.*` outside ignored `.venv` and browser profile.
- No release-candidate private key, certificate, or real credential found.
- No hardcoded absolute project paths in release-candidate production source; matches are confined to tests/QA evidence.
- `.venv`, caches, browser profiles, `tmp/`, `run/`, logs, media renders, and QA runtime are ignored or not staged.
- QA ZIP bundles are excluded; text/JSON reports and manifests are included.
- Two Piper ONNX models are already tracked runtime assets and remain included; no download is required.
- One credential-regex hit was a random base64 `AIza...` substring in a QA console capture, not an API key.

Details: `docs/qa/full-project-release/20261211-full-project-release/SECURITY_AUDIT.md`.

## Git publication verification

| Check | Result |
|---|---|
| Target branch existed before creation | No, locally or remotely |
| Branch creation | `git switch -c release/v2-full-2026-12-11` from `master` HEAD, dirty tree preserved |
| Staging method | Explicit pathspec from `RELEASE_INCLUDE_FILES.txt`; `git add .` not used |
| Push | New branch, non-force |
| Local release commit | `b23506477c5dfaf12216eeca9204ee1fea9c7674` |
| Remote release commit after push | `b23506477c5dfaf12216eeca9204ee1fea9c7674` |
| Tree files local / remote | 2,379 / 2,379 |
| `origin/backup/m5.2-wip` | `f3e28238332ebd93082280677fe89e250429b50e`, unchanged |
| Local `master` | `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`, unchanged |
| Remote `master` | No `refs/heads/master` on origin; not created by this release |
| Force push | None |
| Merge into master | Not performed |

No reset, clean, restore, checkout-overwrite, stash, history rewrite, or deletion was used.

## Documentation

Updated or created:

- `README.md` — full release summary, dependencies, verification, exclusions.
- `docs/PROJECT_STATUS.md` — release status, evidence, pending reviews.
- `docs/RELEASE_NOTES.md` — release notes, installation, tests, limitations.
- `docs/qa/full-project-release/20261211-full-project-release/` — scope, inventory, security, dependency, integrity and test evidence.

## Pending human review and known limitations

- `VISUAL_REVIEW_STATUS=PENDING_USER`
- `AUDIO_LISTENING_STATUS=PENDING_USER`
- `USER_ACCEPTANCE_STATUS=PENDING_USER`

This report does not claim human visual or audio acceptance.

Other limitations:

- `tools/check_scene.py` remains PARTIAL on Windows due to upstream shell assumptions.
- Some motion/contact validators remain tolerance-sensitive and are reported PARTIAL in M5.12–M5.14 evidence.
- Host-level network isolation is PARTIAL; offline checks are process-scoped.
- Director JSON from ChatGPT Web and real long-form video acceptance remain user-owned steps.

## Final status

**RELEASE_PUBLISHED** — the full project is published to `origin/release/v2-full-2026-12-11` at release commit `b23506477c5dfaf12216eeca9204ee1fea9c7674`, with the backup branch and local master unchanged and no force push. Human visual, audio-listening, and user acceptance remain pending.

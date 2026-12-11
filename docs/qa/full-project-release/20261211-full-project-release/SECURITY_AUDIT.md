# Security and `.gitignore` Audit

- Run: `20261211-full-project-release`
- Branch: `release/v2-full-2026-12-11`
- Base: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`

## Results

| Check | Result |
|---|---|
| Repository `.env` / `.env.*` | None present outside ignored `.venv` and browser profile; `.env*` is ignored except `.env.example` |
| Private key / certificate files | No release-candidate `*.pem`/`*.key`/private-key file found; `.venv` vendor CA bundle is ignored |
| Credential-like token patterns | No real credential found in modified tracked files or candidate untracked files |
| Hardcoded absolute project paths in production source | None found in release-candidate production source; matches are confined to tests/QA evidence |
| `.venv`, caches, browser profiles, `tmp/`, `run/` | Ignored/not staged |
| QA runtime outside repository | Not staged |
| Large generated media | Ignored by `.gitignore`; not staged |
| QA ZIP evidence | Excluded from Git; text/JSON reports and manifests are included |
| Model files | Two Piper ONNX models are already tracked; they are required runtime assets and remain included |

## False positive

The scan matched an `AIza...`-looking substring inside a base64 console capture at
`docs/qa/visual-review-01-preflight-correction/capture/expressions.stdout.txt`.
It is random base64 data in a QA log, not a Google API key and not used by the application.

## `.gitignore` review

The existing `.gitignore` already excludes local virtual environments, `tmp/`, `run/`, logs, audio/video media, `.env`, PID/temp files, render caches, and browser/build residue. It also deliberately keeps selected QA screenshots and evidence.

No broad ignore rule was added to hide required source. The release uses an explicit file list rather than `git add .`. Local/generated scene, project, render, director and scene-project data are excluded by scope, not by deleting or overwriting them.

## Staging rule

- Stage only paths in `RELEASE_INCLUDE_FILES.txt`.
- Never stage QA ZIPs, runtime scene/project/render directories, local environments, media renders, or scratch scripts.
- Verify the staged list and staged diff before commit.

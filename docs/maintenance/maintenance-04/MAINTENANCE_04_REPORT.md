# Maintenance 04 — Production storage lifecycle & reliability

- Start `2026-11-30 10:25:11`; deadline `2026-11-30 11:00:11`; generated `2026-11-30 03:34:05`.
- Baseline HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (matches expected). Branch `master`, unchanged.
- `TECHNICAL_STATUS=COMPLETED_PARTIAL`; `VISUAL_REVIEW_STATUS=PENDING`; `USER_ACCEPTANCE_STATUS=PENDING`.

## A. Phase results

| Phase | Status | Result |
|---|---|---|
| 0 Preflight | PASS | Correct HEAD; 3 pre-existing modified protected files + 353 untracked paths preserved; no auto-fix. |
| 1 Render intermediate lifecycle | PASS | Ownership manifest, bounded cleanup of `joined.mp4`/`concat.txt` only; `parts/` retained for resume; 10 fixture checks PASS. |
| 2 Preview cache retention | PASS | Config-driven byte/age/file caps, LRU, lock + reparse checks, protected current file, record outside cache. |
| 3 TTS cache/orphan | PASS_WITH_LIMITATIONS | Manifest/job/reference audit; all unproven files `READ_ONLY_CANDIDATE`; no audio deleted. |
| 4 Stuck job | PASS | `m4a053c819fcfa` = `STALE_CONFIRMED` (status `running`, PID `45312` not alive, state 36h old); zero changes. |
| 5 Browser QA | PASS | Real headless Chrome on Windows, QA-owned profile, screenshot and DOM checks; no user browser touched. |
| 6 Restore verification | PASS | Archive manifest checksum, copy to external staging, no workspace write or overwrite. |
| 7 Storage Manager | PASS | Read-only `/v2/api/storage/lifecycle` + production lifecycle panel, manual refresh, no delete API/button. |

## B. Storage

- Before: `1683933151` bytes / `12556` files / `2132` directories.
- After: `1684206471` bytes / `12573` files / `2133` directories; delta `273320` bytes (new reports/source only).
- Production bytes deleted: `0`. Candidate bytes: `547064`.
- Files retained because referenced/locked: `214`. Unknown ownership: `0`.
- Render intermediate total: `239382747` bytes; preview cache `138744` bytes; TTS audited files `190`.

## C. Data protection

- `characters/v2-records.js`: `d97e76cdea29123f4f3ea64e786f27ee8be9cf29a3c3a22d09558e0be5c3075c` — unchanged.
- `dist/character.iife.js`: `421e8e396a8bdbaa76e31eeb26a913a10e6c836373ce6d623f9742b69f5046d7` — unchanged.
- `dist/character.slim.js`: `e504fa09543f06cdd2ecef242518e8123f5da1f3dfbc09651528ee1c86fee05e` — unchanged.
- M5.8.2 MP4: `bba041e80fd394da5c485dd128a77d97976a095f5cd120400180824c2d78906e` — unchanged.
- User projects, voice model/registry, `.venv`, Git history, 21 Maintenance 02 archives: untouched. No user audio overwritten.
- All destructive QA ran on `TEST_FIXTURE` outside the workspace.

## D. Git

- HEAD before/after: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`.
- `git status --short` before: 3 modified (protected files) + 353 untracked; after: `365` lines (added M04 docs/scripts).
- Modified source: `tools/serve.py`, `tools/m4_storage_lifecycle.py` (new), `tools/m4_targeted_qa.py` (new), `tools/m4_browser_qa.py` (new), `tools/m4_write_reports.py` (new), `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `v2/storage.html`, plus M04 docs.
- No commit, no push, no branch change, no reset/clean/GC.

## E. Remaining limitations

1. TTS orphan cleanup is read-only: manifests do not prove every audio reference; no file was deleted.
2. Render `parts/` remain for resume; only recomputable `joined.mp4`/`concat.txt` are cleaned after a verified success.
3. Browser QA is technical (DOM/console/screenshot), not visual quality acceptance.
4. `m4a053c819fcfa` remains `running` on disk; user decision is required before any recovery action.
5. Pre-existing workspace changes from before M04 were intentionally preserved.
6. User-owned servers (Studio 8312, Voice Worker 8130) were not restarted; lifecycle hooks take effect on their next restart. Browser QA used a temporary owned Studio server on 8314.

Evidence: `targeted-qa.json`, `browser-qa.json`, `restore-verification.json`, `stuck-job-audit.json`, `cleanup-history.json`, `storage-before-after.json`, `maintenance-04-verification.json`, `browser-qa-storage.png`.

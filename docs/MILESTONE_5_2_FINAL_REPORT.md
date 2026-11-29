# M5.2 — Production Scene & Character Performance (Recovery Handoff)

Baseline: `31f69b4` (`fix(m5.1): director revision cache, review evidence and plan V2 render`).
Recovery session: 2026-11-29, ~10 minutes of active execution. No M5.2 restart, no V3, no M6, no push.

## 1. Work already present from the previous session (verified, not redone)

| Area | Evidence | Verdict |
|---|---|---|
| Absolute action scheduling | `evidence/m5-2/timing-probe-action-timings.json` — 10/10 planned actions matched compiled `actionSteps`; `deltaFrames=0`; 1 concurrency group PASS; 0 conflicts | DONE_VERIFIED |
| Fixture A integrated QA | `evidence/qa-fixtures/A/report.json` — VALIDATION/COMPILE/PREVIEW/RENDER/ACTION_TIMING/INTERACTION/CAMERA/SUBTITLE/AUDIO_SYNC/CACHE/TECHNICAL all PASS; 9/9 actions within one frame; 3 concurrent groups PASS | DONE_VERIFIED |
| Fixture A video | `evidence/qa-fixtures/A/fixture-A.mp4` — 21.5327 s, 1080x1920, 646 frames, H.264/AAC, SHA-256 `885c1d49…4055`, matches report | DONE_VERIFIED |
| Fixture B artifacts | `evidence/qa-fixtures/B/fixture-B.mp4` (21.133 s, 1920x1080, 634 frames), compile `m4-compile/5`, 9/9 timing rows PASS, previews/contact sheet present | PARTIAL — report was overwritten by a later voice HTTP 503; video not re-rendered |
| Action catalog | `evidence/m5-action-catalog.json` — 157 people entries; 24 runtime-measured primary actions; 0 visual approvals; measured durations separate from `defaultDuration` | DONE_VERIFIED (catalog), visual pending |
| AI Context / Instructions | `evidence/qa-fixtures/A/context.json` + `instructions.md` — 157 items, 55 with measuredDuration, 0 `productionReady`, 0 visual-approved; actionReview overlay present | DONE_VERIFIED |
| Source work | `tools/v2_director.py` (absolute action timing, retime on action start, compile Evidence v5, honest context), `tools/m5_projects.py` (no stale context copy), `tools/v2_scene_build.py` (subtitle safe margin 5%), `tools/m5_action_catalog.py` | IMPLEMENTED, exercised by fixture A |

## 2. Completed in this recovery session

- Audited processes: no leftover QA/Playwright/HyperFrames/FFmpeg/render worker. Studio Server and Voice Worker were alive at audit time; no process was killed. Voice Worker later exited on its own and was not restarted.
- Restored one M5.1 baseline timestamp edited by the prior session (`v2/data/director/projects/m5_p877be90ae19/validation.json`) so no M5.1 evidence is overwritten.
- Hardened `tools/m5_2_regression.py`: bounded HTTP/git/browser timeouts, per-page TIMEOUT rows, batch deadline, structured timeout records, and CRLF-normalized baseline comparison for Windows `core.autocrlf=true`.
- Hardened `tools/m5_2_context_handoff.py`: API timeouts bound to policy constants, structured timeout record on expiry, TIMEOUT status instead of mislabelled FAIL.
- Verified timeout enforcement with a deliberate 0.2 s HTTP timeout plus a monkeypatched browser-page timeout; both produced structured records and returned quickly (`TIMEOUT_POLICY_STATUS=PASS`).
- Python syntax check PASS for all six M5.2 tools plus the four modified production tools.
- Targeted read-only regression against live Studio API on port 8300: M5.1 baseline preservation PASS; endpoint failures limited to voice service (HTTP 503); browser batch skipped (no full browser run). Report: `evidence/m5-2/regression/report.json`.
- Verified both MP4s by ffprobe and SHA-256; no video re-rendered.

## 3. Source files changed in this recovery session

- `tools/m5_2_regression.py`
- `tools/m5_2_context_handoff.py`
- `v2/data/director/projects/m5_p877be90ae19/validation.json` (restored to HEAD value)

Source files carried over uncommitted from the previous session: `tools/v2_director.py`, `tools/m5_projects.py`, `tools/v2_scene_build.py`, `tools/m5_action_catalog.py`, `evidence/m5-action-catalog.json`, six `tools/m5_2_*.py` scripts and M5.2 evidence/projects/MP4s.

## 4. Tests reused vs run

| Test / artifact | Status | Dependency changed? | Action |
|---|---|---|---|
| Timing probe 10-action absolute scheduling | PASS | No | Reused, not rerun |
| Fixture A full pipeline + video | PASS | No (only QA tool timeouts changed after) | Reused, ffprobe + hash rechecked |
| Fixture B video/timings | PARTIAL | Voice service unavailable | Reused, not rerendered |
| Context export from fixture A | PASS | Export logic unchanged this session | Reused, verified content |
| Python syntax | PASS | Source hardened | Run once this session |
| Intentional timeout probe | PASS | New hardening | Run once this session |
| Read-only regression (no browser) | FAIL (voice 503 + stale aggregate) | Regression tool changed | Run twice: first before baseline fix, once after; no further retries |
| Browser QA batch | NOT_RUN | Budget / no need | Skipped deliberately |
| M0–M5.1 full regression | NOT_RUN | Not affected | Reused existing evidence |

## 5. FAIL / TIMEOUT / BLOCKED

- `docs/qa/m5-2-qa-fixtures.json` aggregate remains `FAIL`: the last fixture B rerun in the prior session hit voice HTTP 503 and overwrote B's PASS report. Earlier B artifacts are intact; aggregate was not fabricated.
- `evidence/m5-2/regression/report.json` = `FAIL`: `qaFixtureEvidencePresent` (stale aggregate), `readOnlyEndpointsHealthy` and `voiceStudioReady` (voice HTTP 503). Voice port 8130 currently refuses connections; this is environmental/BLOCKED, not a source regression.
- No QA task timed out in this session; no render was attempted.

## 6. Valid artifacts

- `evidence/qa-fixtures/A/fixture-A.mp4` — 21.53 s vertical integrated QA video, hash verified.
- `evidence/qa-fixtures/B/fixture-B.mp4` — 21.13 s landscape video, ffprobe verified, not hash-recorded after report overwrite.
- `evidence/m5-2/timing-probe-action-timings.json` and `timing-probe-compile.json` — action start/end, delta frames, scene, character and action IDs.
- `evidence/qa-fixtures/{A,B}/action-timings.json`, `steps-s*.json`, `preview-s*.png`, `contact-sheet.png`.
- `evidence/qa-fixtures/A/context.json`, `instructions.md` — export handoff with no visual approvals.

## 7. Remaining gaps (honest)

- Fixture B's human-readable report/aggregate needs a fresh voice service before it can be regenerated; video itself is valid.
- Prop/pose aesthetics (phone-to-ear, sitting posture) are visually pending; `INTERACTION_STATUS=PASS` in fixture A is technical/runtime evidence only.
- No user-provided new story/narration, so no new production project was created.
- `VISUAL_REVIEW_STATUS` and `USER_ACCEPTANCE_STATUS` remain `PENDING_USER`.
- GitHub backup requested in an intervening message was not executed because the latest instruction explicitly says "Không push Git". Local checkpoint only.

## 8. Acceptance status

| Key | Status |
|---|---|
| WORKSPACE_RECOVERY_STATUS | PASS |
| PROCESS_CLEANUP_STATUS | PASS (nothing to kill; voice worker later exited independently) |
| TIMEOUT_POLICY_STATUS | PASS |
| ACTION_ABSOLUTE_SCHEDULING_STATUS | PASS |
| MULTI_ACTION_SEQUENCE_STATUS | PASS |
| MULTI_CHARACTER_CONCURRENCY_STATUS | PASS |
| ACTION_DURATION_CATALOG_STATUS | PARTIAL |
| CHARACTER_PERFORMANCE_STATUS | PARTIAL |
| PROP_INTERACTION_STATUS | PARTIAL |
| CAMERA_CONTROL_STATUS | PASS |
| CONTEXT_EXPORT_STATUS | PASS |
| AUDIO_SYNC_STATUS | PASS (reused fixture A evidence; live recheck BLOCKED) |
| REGRESSION_STATUS | FAIL |
| TECHNICAL_STATUS | PARTIAL |
| VISUAL_REVIEW_STATUS | PENDING_USER |
| USER_ACCEPTANCE_STATUS | PENDING_USER |

Technical milestone status: **PARTIAL** — P0 scheduling is verified; QA aggregation/voice availability and visual/user sign-off remain.

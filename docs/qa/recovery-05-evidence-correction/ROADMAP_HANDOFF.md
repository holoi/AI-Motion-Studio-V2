# ROADMAP HANDOFF — after RECOVERY-05

- Date: 2026-12-04
- Branch / HEAD: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Purpose: hand the project back to development after the RECOVERY-04 evidence was corrected.

## 1. Stage 0 inputs — what exists and what does not

| Required input | Status | Where |
|---|---|---|
| `HANDOFF_FOR_NEXT_AI.md` | **NOT_FOUND** — no file, no Git history | — |
| `PROJECT_ROADMAP_TO_COMPLETION.md` | **NOT_FOUND** — no file, no Git history | — |
| M5.9 current state | FOUND | `docs/M5_9_CURRENT_STATE.md` |
| M5.9 motion quality report | FOUND | `docs/M5_9_MOTION_QUALITY_REPORT.md` |
| M5.9 evidence | FOUND, parseable | `docs/qa/m5-9/runtime-motion-probe.json`, `runtime-motion-metrics.json`, `runtime-motion-transitions.json`, `runtime-motion-probe.png` |
| M5.10 / M5.11 follow-ups | FOUND | `docs/M5_10_CURRENT_STATE.md`, `docs/M5_11_CURRENT_STATE.md` |
| Closest handoff document | FOUND | `docs/qa/recovery-03-audit/CHATGPT_HANDOFF.md` |
| Project status | FOUND | `docs/PROJECT_STATUS.md` |

The absence of the two named files is independently recorded in `docs/M5_10_CURRENT_STATE.md` and `docs/M5_CHATGPT_WEB_HANDOFF.md`; it is not a RECOVERY-05 inference. No roadmap Stage list is available in this checkout, so **no Stage is marked DONE**.

## 2. Stage 0 checks

| Check | Result |
|---|---|
| Read handoff | Named file missing; read RECOVERY-03 handoff + M5.9/M5.10/M5.11 |
| Read roadmap | Named file missing; no Stage definitions available |
| Read M5.9 current state / quality report | Done |
| Read M5.9 evidence | Done; probe `ok=true`, no errors, M5.10/M5.11 follow-up docs read |
| Check Git and working tree | Done; branch `master`, HEAD `a0592ed…`; worktree has pre-existing milestone/QA changes |
| Distinguish change categories | Historical milestone edits, RECOVERY doc edits, user-owned files, and QA evidence are all present; RECOVERY-05 added only docs/evidence |
| Identify the largest blocker with a clear root cause | **User visual acceptance is absent for every motion item.** M5.14 also has a measurement blocker: contact signal is tolerance-unstable. M5.11 root-velocity work is already implemented but PARTIAL and target not met. |

Change categories in the working tree (before RECOVERY-05 writes):

- Tracked modified: `characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, `docs/M5_CHATGPT_WEB_HANDOFF.md`, `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `runtime/rig-svg.js`, `tools/serve.py`, `v2/scene.html`, `v2/shared.js`, `v2/storage.html`.
- Untracked: M5.9–M5.14 docs, maintenance docs, QA/recovery evidence, generated configs, QA fixtures, `tools/_tmp_*` scripts, forensic scratch files.
- RECOVERY-05 adds only `docs/qa/recovery-05-evidence-correction/*` and appends one section to `docs/PROJECT_STATUS.md`.

## 3. Truthful project status

| Item | Status | Evidence / note |
|---|---|---|
| M5.12 Exact 60 FPS Motion Probe | **PARTIAL** | `docs/M5_12_CURRENT_STATE.md`: technical/sampling PASS, contact metrics partial/unstable, motion quality UNVERIFIED, visual/user PENDING |
| M5.13 Contact Signal Validation | **PARTIAL** | `docs/M5_13_CURRENT_STATE.md`: technical PASS, contact signal PARTIAL — tolerance-dependent, motion quality UNVERIFIED |
| M5.14 Contact Validator Correctness | **PARTIAL / UNSTABLE** | `docs/M5_14_CURRENT_STATE.md`: implemented and runs, all 6 runs `sensitivity.stable=False` across 0.5/1.0/1.5 px; anchors are geometric proxies |
| M5.11 Root Velocity / Double-Support | **PARTIAL** | `docs/M5_11_CURRENT_STATE.md`: peak improved to 324.0 u/s vs 319.0 target; target not met; motion metrics PARTIAL; visual/user PENDING |
| M5.10 Walk Settle / Foot-Lock | **PASS (technical)** | `docs/M5_10_CURRENT_STATE.md`: near-sole settle drift 0.01 px; visual/user PENDING |
| Scene Expressions | **PARTIAL** | happy/sad/angry/surprised preview play fixed; visual/user PENDING |
| Speak / Point | **PARTIAL** | Timeline, seek, SVG state, and intermediate pixel change verified; visual quality PENDING_USER |
| Library / Builder Character Preview | **PARTIAL** | RECOVERY-02: wave/nod motion verified in both; full create/edit/save regression and user acceptance absent |
| Neutral | **MISSING_IN_UI / NOT_IMPLEMENTED** | `v2/data/scene-library.json` has 12 expressions, none neutral; human `EXPRESSIONS` in `runtime/rig-svg.js` has no neutral |
| Visual Review | **PENDING_USER** | No human review recorded |
| User Acceptance | **PENDING_USER** | No acceptance recorded |

Do not upgrade any of these to PASS on the strength of a technical report.

## 4. What RECOVERY-05 changed about the evidence picture

- R04's "seek screenshots differ" claim is false; its seek PNGs are duplicates.
- A corrected seek capture now shows intermediate pixel change for speak and point.
- Point duration is 2.05 s, not 2.2625 s.
- R04's `buildSteps()` step chains are not present in the code path that produced the evidence.
- R04's network "no failures" claim is unverified because Network capture was not enabled.

The technical claim "the timeline exists and seeks to distinct SVG states" survives. The visual/acceptance claim never existed and still does not.

## 5. Single next action

**Run one user visual review session using the corrected evidence, and record accept/reject per item.**

- Inputs: `screenshots/speak/*-corrected.png`, `screenshots/point/*-corrected.png`, plus live Scene preview for happy/sad/angry/surprised and Library/Builder wave/nod.
- Record: accepted / rejected / specific defect, per item. Do not convert silence or automated evidence into acceptance.
- No runtime change is required for this step. It is the only step that can move the many `PENDING_USER` rows.

After that session, the first technical candidate is M5.11 root-velocity/double-support (largest measured motion-quality residual with a known root cause) or an explicit M5.14 tolerance policy decision. Choose only after the user responds; do not start a new recovery loop and do not tune gait to improve the M5.14 metric.

## 6. Guardrails for the next AI

- Do not modify the RECOVERY-01..05 evidence, JSON, or ZIPs.
- Do not edit runtime/animation source without explicit user approval.
- Do not add `neutral` until its semantics (reset state vs expression) are decided.
- Do not change the M5.14 validator or gait just to make metrics look better.
- Do not mark Visual Review or User Acceptance as PASS on the user's behalf.
- Keep `paused:true` (seek) and `paused:false` (playback) interpretations separate.
- When citing screenshots, verify hashes first; identical hashes are not distinct frames.

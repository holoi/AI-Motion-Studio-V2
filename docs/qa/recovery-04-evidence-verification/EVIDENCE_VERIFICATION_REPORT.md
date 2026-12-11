# EVIDENCE VERIFICATION REPORT — RECOVERY-04

- Date: 2026-12-04
- Workspace: `D:\AI-Motion-Studio-V2`
- Branch/HEAD: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Scope: QA/forensic/documentation-only. No runtime/source feature code changed.

## A. Executive Summary
- **Verified**: speak/point browser behavior on current workspace (timeline exists/runs, SVG attrs change across seek, screenshot hashes differ, console/network clean). M5.14 validator source logic cross-checked against correction JSON. M5.12 sampling grid/endpoints rechecked from existing JSON. PROJECT_STATUS control chars fixed; M5.14 docs reconciled.
- **New findings**: RECOVERY-03 speak/point 400/1200ms screenshot pairs were identical hashes; RECOVERY-04 shows current code produces changing SVG/screenshots. Cause of old identical pair NOT VERIFIED. PROJECT_STATUS had 3 control chars corrupting paths (`v2/shared.js`, `v2/scene.html`, `audit-7.steps.json`) - fixed. M5.14 docs had stale NOT STARTED/IN PROGRESS status rows conflicting with implemented validator - reconciled.
- **Remaining**: Visual/user acceptance for all motion items; M5.14 tolerance instability; neutral missing in human expression UI/catalog; full regression.
- **Source code modified?** **NO**. Only docs/evidence files created/edited as allowed.

## B. Action Review
| Action ID | Source handler | Timeline duration | Elements affected | Timeline runs? | SVG state changes? | Image changes? | Conclusion |
|---|---|---:|---:|---:|---:|---:|---|
| speak | `v2/scene.html:previewAction` -> `sequence()` -> `runtime/rig-svg.js:speak()` | 2.75s | 26 elements (mouth/face/arm/head related attrs) | YES | YES | YES (hash differs) | **TECHNICAL PARTIAL** - motion signals present; semantic/visual user acceptance NOT VERIFIED |
| point | `v2/scene.html:previewAction` -> `sequence()` -> `runtime/rig-svg.js:point()` | 2.2625s | 24 elements (arm/hand/head/aim related attrs) | YES | YES | YES (hash differs) | **TECHNICAL PARTIAL** - motion signals present; semantic/visual user acceptance NOT VERIFIED |

## C. M5.14
- Functions checked: `raw_states`, `classify_raw`, `apply_hysteresis`, `per_foot_analysis`, `anchor_x`, `slip_for_intervals`, `support_metrics`, `intervals_from_runs`, `collapse_runs`, `analyze_run`.
- Per-foot classification: implemented independently for L/R. 
- Hysteresis: implemented with `persist_enter/persist_exit` per foot.
- Anchors: geometric rect proxies (heel=l, mid=center, toe=r) - not anatomical/material verified.
- Contact intervals: consecutive same-state runs; no gap-merge.
- Net vs cumulative drift: both computed.
- Sensitivity: all 6 runs `sensitivity.stable=False` at tolerances 0.5/1.0/1.5px.
- Limits: proxy anchors, tolerance instability, no user visual confirmation.

## D. M5.12/M5.13
- M5.12: grid 60 FPS uniform, 0 dup/off-step; endpoint supplemental sample (0.00333s interval) - caveat documented.
- M5.13: validator ran; tolerance-sensitive; exit 0 != correctness.
- Motion quality: UNVERIFIED. Visual/user: PENDING.

## E. Documentation Corrections
| File | Before | After | Original preserved |
|---|---|---|---|
| `docs/PROJECT_STATUS.md` | 3 control chars corrupted `v2/shared.js`, `v2/scene.html`, `audit-7.steps.json`; no RECOVERY-04 section | Control chars removed; RECOVERY-04 section appended | `docs/qa/recovery-04-evidence-verification/pre-reconcile/PROJECT_STATUS.md` |
| `docs/M5_14_CURRENT_STATE.md` | Stale status rows (NOT STARTED/IN PROGRESS) conflicted with implemented validator | Reconciled to reflect implementation present but UNSTABLE/UNVERIFIED | `pre-reconcile/M5_14_CURRENT_STATE.md` |
| `docs/M5_14_CONTACT_SIGNAL_VALIDATION.md` | Overstated expected improvements as fixes | Reconciled with "implemented/observed/limits" wording | `pre-reconcile/M5_14_CONTACT_SIGNAL_VALIDATION.md` |

## F. Git Integrity
- Branch before/after: `master`
- HEAD before/after: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (unchanged)
- Tracked modified (pre-existing, untouched by this task except allowed docs): `characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, `docs/M5_CHATGPT_WEB_HANDOFF.md`, `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `runtime/rig-svg.js`, `tools/serve.py`, `v2/scene.html`, `v2/shared.js`, `v2/storage.html` plus allowed doc edits: `docs/PROJECT_STATUS.md`, `docs/M5_14_CURRENT_STATE.md`, `docs/M5_14_CONTACT_SIGNAL_VALIDATION.md`.
- Untracked: pre-existing plus new `docs/qa/recovery-04-evidence-verification/*` and temp `tools/_tmp_recovery04*`.
- Source/runtime feature files changed: **NO**.
- Commit/push: **NO**.

## G. Remaining Work
- **P1**: Human visual review of speak/point/happy/sad/angry/surprised in Scene; confirm motion semantics and quality. 
- **P1**: Neutral decision - reset state vs expression; add catalog/runtime/UI mapping for human rig only after decision. 
- **P1**: M5.14 instability - define acceptance/tolerance policy or improve signal; no gait tuning for QA pass.
- **P2**: Builder save/edit/full regression, render small scene, voice flow, full browser QA.
- **P2**: Build/dist alignment check if touching build chain (not done).

## H. Evidence Index
See `MANIFEST.json` in this folder for paths, sizes, SHA256.

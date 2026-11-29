# M5.8.1 — Anthropomorphic Runtime Stabilization Report

Date: 2026-11-29 · Window: 20:43:31 → 21:08:31 · Work stopped: 21:05:31 · Baseline: `8be19c1` · No push.

## User directive

`FIX REAL PRODUCTION BLOCKERS — NO FALSE PASS — NO ENGINE REWRITE — STRICT 25-MINUTE DEADLINE.`

## Root cause (confirmed, not geometry)

The M5.8 Director emitted sequential turns and used waits to repair drift. Native actions whose real duration exceeded the 1.20s plan advanced the shared cursor; `retime_scene()` could only add nonnegative waits and could not move events earlier. Original evidence: 22.9s composition for a 12.55s scene, 5/5 action drift, dialogue drift up to +7.749s, `sync.status=PARTIAL`.

`docs/qa/m5-8-1-20261129/m5-8-1-original-plan-revalidation.json` shows the original plan is rejected by the new validator (4 errors). The fix is absolute scene-relative `at` on every speech/action/expression/camera event, one deterministic build, measured native durations, and compile/render guards. No animation engine or voice model was rewritten.

## What changed

- `runtime/index.js`: absolute `at` in `conversation()`, idempotent `createAnthropomorphic()`, generic `V2_ANTHRO_RECORDS` registration.
- `tools/scene.py`: absolute turns, inert `minDuration`, raw timeline duration exposed without falsifying audio timings.
- `tools/v2_director.py`: absolute event compiler, impossible-duration validation, action-timing and composition guards, render refusal when sync/action timing is invalid.
- `tools/v2_scene_build.py` + `tools/v2_generate_characters.py`: dynamic anthropomorphic records resolve through the existing factory and generate a separate module; `characters/v2-records.js` was not touched by this work.
- `v2/builder.html`, `v2/library.html`, `v2/shared.js`: anthropomorphic type/filter/badges/previews/action lists and Vietnamese labels.
- `v2/qa-anthro.html`: deterministic native start/middle/end sampling, mouth open/close samples, stance transitions, expression channels, no NaN/Infinity tolerance.

## Evidence and results

| Area | Result |
|---|---|
| Original plan revalidation | Rejected: 4 errors; root-cause evidence retained |
| Corrected QA-AUTHORED plan | Valid: 0 errors, 5 warnings |
| Final compile | `ok=true`, `sync.status=PASS`, 6/6 dialogue lines at 0 frame drift, 3/3 action timings PASS |
| Native action sampling | 6/6 PASS (`idle`, `march`, `wave`, `speak`, `sitDown`, `standUp`); `speak` mouth range 0.5018 |
| Expression sampling | 5/5 PASS (`neutral`, `happy`, `sad`, `angry`, `surprised`) via native `express()` channels |
| Custom IDs | `u_anthro_m581_a`, `u_anthro_m581_b` load in QA and appear in Library; built-in `qa_anthro_capybara` still present |
| Library classification | 3 anthropomorphic cards with correct badge, profile and native-action compatibility text |
| Console errors | None in QA, Builder, Library, custom A/B or Director logs |
| Composition duration | Raw GSAP timeline 13.200s vs declared narration span 12.550s; explicit warning. No final trim was used to hide drift. |
| Render | NOT RUN. Time budget exhausted after P0 verification; guards remain active. |
| Director UI | Timed out at 60s in the final batch; no false PASS claimed. |
| Builder UI | Type, profiles, labels and preview SVG present; synthetic change left `anthroPanels.hidden=true`, so UI status is PARTIAL. |
| Geometry improvement | NOT_RUN due P0/time priority. |

Evidence is under `docs/qa/m5-8-1-20261129/` and consolidated in `docs/qa/milestone-5-8-1-verification.json`.

## Honest limits

- `AUDIO_SYNC_STATUS=PASS` is a compiled-timeline result, not a claim of user-heard audio approval.
- `EXPRESSION_VERIFICATION_STATUS=PASS` is native channel measurement only; visual approval remains `PENDING_USER`.
- `DIALOGUE_INTEGRATION_STATUS`, `TARGETED_REGRESSION_STATUS`, `BUILDER_UI_STATUS` and `TECHNICAL_STATUS` are PARTIAL because the Director UI probe timed out and the Builder panel toggle did not complete in the bounded check.
- `VISUAL_REVIEW_STATUS=PENDING_USER`; `USER_ACCEPTANCE_STATUS=PENDING`.

## Commit scope

Only M5.8.1 source, generated anthro records, QA fixtures and evidence are staged. `characters/v2-records.js` remains modified, unstaged and user-owned. No push.

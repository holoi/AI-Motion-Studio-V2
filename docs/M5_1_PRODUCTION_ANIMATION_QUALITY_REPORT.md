# M5.1 Production Animation Quality Report

Date: 2026-11-28 · Pilot: Voice Studio `p877be90ae19` / Director `m5_p877be90ae19` · Local commit only; no push.

## 1. Status

| Required status | Value |
| --- | --- |
| `VOICE_OVER_INDEPENDENCE_STATUS` | `PASS` |
| `ACTION_SCHEDULING_STATUS` | `PASS` |
| `ACTION_QUALIFICATION_STATUS` | `RUNTIME_VERIFIED_VISUAL_PENDING` |
| `DIRECTOR_COMPATIBILITY_STATUS` | `PASS` |
| `CAMERA_STATUS` | `PASS` |
| `SUBTITLE_VISUAL_STATUS` | `PASS_TECHNICAL` |
| `REGRESSION_STATUS` | `PASS` |
| `VISUAL_REVIEW_STATUS` | `PENDING_USER` |
| `USER_ACCEPTANCE_STATUS` | `PENDING_USER` |

Machine-readable aggregate: `docs/qa/m5-1-animation-quality.json`.

Nothing in this work grants visual review or user acceptance. Those two statuses intentionally remain `PENDING_USER`.

## 2. Scope and preserved baseline

The existing M5.1 Compile Hotfix remains complete and separate: validation, compile, master preview and render PASS; visual/user acceptance stayed `PENDING_USER` (`docs/qa/m5-1-compile-hotfix.json`).

Preserved unchanged:

- Director project, plan, AI Context, instructions, narration, timestamps, SRT and baseline MP4.
- Script, Voice Studio task `206883da9a6a`, voice `minhquang`, style `cham_rai`, 10 segments, 45.980 s.
- Plan schema `m4-director/1`, context revision `1:b562bc7ec87e16bf`.
- Character Runtime, Rig Engine, SVG geometry, GSAP, HyperFrames, Voice Engine and TaoGiongDoc.
- No V3, Milestone 6, bespoke pilot animation, new management module, validator loosening or push.

Key baseline hashes:

| Artifact | SHA-256 |
| --- | --- |
| `v2/data/director/projects/m5_p877be90ae19.json` | `ce493fe12ff7cd9a6c97951af86300ad9d326c16cccf53fa0990472a9d299dd7` |
| `v2/data/director/projects/m5_p877be90ae19/plan.json` | `e30e8e92f0118eac82b87e5f2d7bc66b229b7b5927fbde52175af65d624ce137` |
| `evidence/m5-1/m5-1-pilot-context.json` | `4c5e8df2e6f8537b3ff6332ebd7630627788b3b67cdf195b5cce39672c5d9734` |
| `evidence/m5-1/m5-1-pilot-instructions.md` | `9873b8004866d34e93538ed42dd80e5f42c6563ea7eb6f2016c272d9cb64a52b` |
| `v2/output/m5_p877be90ae19-director.mp4` | `00bc27e8654f0270826b8074c9f268b4710f38d62c5188b9d45045eccb5fdd74` |

## 3. Root cause and practical fix

Root cause confirmed: `talking:false` was ignored. The validator treated every assigned narration segment as speaking, and the compiler always emitted `speakCues`. In `conversation()`, one sequential step list exists per rig; `together` gives real concurrency only when events share a timestamp. A same-rig action placed at an off-event time is appended after narration and misses the segment.

Fix is additive:

- Scene-level `voiceover` carries narration audio and independent captions on the master timeline.
- Rigs receive only non-speech action/expression steps.
- Validation understands `talking:false` as narration-only and emits read-only M5.1 qualification warnings.
- No runtime rewrite or new schema version was introduced.

## 4. P0 proof: voice-over independence

Evidence: `docs/qa/m5-1-voiceover-prototype.json`; throwaway plan: `evidence/m5-1-animation-quality/voiceover-prototype-plan.json`.

- Validation PASS, compile PASS, audio sync PASS.
- 10 independent voice-over cues; 0 lip-synced speech steps.
- 12 same-character runtime actions inside their own `talking:false` narration.
- 0 problems; source hashes unchanged.
- Prototype id `m5_p877be90ae19_vo` is only a P0 proof, not Director Plan V2.

Practical scheduling limit recorded for the Director: a same-character action can overlap its own narration only when it shares an existing Director event timestamp/`together` group. Off-event same-rig actions remain sequential.

## 5. Action qualification and Action Review MP4

Evidence: `docs/qa/m5-1-action-review-render.json`, `docs/qa/m5-1-action-timing-report.json`, `docs/qa/m5-1-action-review.json`.

Action Review MP4: `evidence/m5-1-animation-quality/action-review/action-review-young_man.mp4`.

| Property | Value |
| --- | --- |
| SHA-256 | `36406f14f8d0d915b3eecd9ba64947e008cd7bd4bcc1a099d5a174ce69198f5e` |
| Bytes | 2,089,495 |
| Video | H.264, 1280×720, 30 FPS, 1,155 frames, 38.500 s |
| Overlay | Generic `--timestamp-overlay`, seek-safe; action name, character and measured times |
| Slots | 10 |

Qualification measured 24 actions × 4 characters × 2 variants = 192 real browser runs: 0 failures, 0 visual approvals. Actions are `runtime-verified / visual-pending`; phone/composite actions are runtime-measured but not Director-verified. No action was promoted to visual approval.

## 6. Camera and subtitle verification

Camera evidence: `docs/qa/m5-1-camera-verification.json` — `CAMERA_STATUS=PASS`, source files unchanged. Real compiled GSAP `character-shot` children were flattened and sampled in headless Chrome through `serve.py /__project` + `chrome_run.py --offline`.

| Scene | Measured mandatory shots |
| --- | --- |
| s1 | full @ 0.000 s → wide @ 4.165 s |
| s5 | chest @ 21.601 s → wide @ 23.771 s → full @ 29.101 s → wide @ 31.271 s |
| s6 | chest @ 29.483 s → full @ 37.083 s → wide @ 40.873 s |

Computed scales match shot targets; captions sit outside the camera `scene`, carry `data-layout-ignore`, and keep a constant transform across shots.

Subtitle evidence: `docs/qa/m5-1-subtitle-verification.json` — `SUBTITLE_VISUAL_STATUS=PASS_TECHNICAL`, source files unchanged. All 10 SRT cues match narration text and timestamps; all 10 compiled caption groups reconstruct their segments; 10 real MP4 cue frames show the caption plate and a narration-gap frame does not. CSS placement: `top:1402px`, `width:950.391px`, `font-size:54px`, `z-index:5`. This is technical evidence only, not human readability sign-off.

## 7. Regression

Evidence: `docs/qa/m5-1-regression.json` — `REGRESSION_STATUS=PASS`, 25 checks, 0 problems.

The check is read-only. It uses `vd.validate_plan(...)` in-process; it does **not** call persistent `validate_project_plan` or `compile_project`, does not compile/render the original plan, and does not overwrite scenes or baseline evidence. It confirms:

- original hashes, scene boundaries and compile/sync/render evidence intact;
- validator accepts the original plan and still rejects bad `talking`, unknown action IDs and negative `at`;
- Voice Studio artifacts, security/offline evidence, action timing, camera, subtitle and handoff evidence consistent;
- all changed/new Python tools compile;
- no monitored file changed during the check.

## 8. Handoff to user / ChatGPT Web

New suffixed files were exported from the pilot without touching originals:

| File | SHA-256 |
| --- | --- |
| `v2/data/director/projects/m5_p877be90ae19/context.m5-1-production-animation-quality.json` | `8647cecc860d3508b5b0ebea375d2646e14dfe5a467b540c81e9d761204301bc` |
| `v2/data/director/projects/m5_p877be90ae19/instructions.m5-1-production-animation-quality.md` | `34f3890343c14c9f62f1bcd08a2812f2345012ac08a0b9bf87586b18045d9c66` |

Evidence: `docs/qa/m5-1-handoff-export.json`. `directorPlanV2CreatedByAssistant=false`; the assistant did not generate or assign Director Plan V2. User/ChatGPT Web must create Director Plan V2 from these files, using schema `m4-director/1` and context revision `1:b562bc7ec87e16bf`.

## 9. Evidence index

| Evidence | SHA-256 |
| --- | --- |
| `docs/qa/m5-1-voiceover-prototype.json` | `5b75be33aefab84935f5fd21c6ffd41d71e7dbaadcc7d1698461cc356b5cfa4e` |
| `docs/qa/m5-1-action-review-render.json` | `3580ec5d4ac4b7afd140cba3633c884e3d58c5252d81a12922d6801f385e75a7` |
| `docs/qa/m5-1-action-timing-report.json` | `2f4858ca9bb3a2d00e6e2cd2331432236c5f64edea5876c1ece9a423dbe87b11` |
| `docs/qa/m5-1-camera-verification.json` | `7dc0302ef6b9c66650412aa900c0353a077c969f6781b7322ed0ad2f9a24d878` |
| `docs/qa/m5-1-subtitle-verification.json` | `470df5dfbac586b0df14e559fd016e936e088f6169bff0a58a8b68e69dfbd710` |
| `docs/qa/m5-1-handoff-export.json` | `df1312e58eed28627df9873980c39d5bce57020e348dd67e0da18bdea0a31db5` |
| `docs/qa/m5-1-regression.json` | `8612bd1c9d7a573e927fb1560b943820ab0b40609f3a7b849b2c20ac9701541b` |

## 10. Reproduce

```powershell
.venv\Scripts\python.exe tools\m5_1_voiceover_prototype.py
.venv\Scripts\python.exe tools\m5_1_action_review_render.py
.venv\Scripts\python.exe tools\m5_1_camera_verify.py
.venv\Scripts\python.exe tools\m5_1_subtitle_verify.py
.venv\Scripts\python.exe tools\m5_1_export_handoff.py
.venv\Scripts\python.exe tools\m5_1_regression_check.py
```

Generated prototype scenes, audio trims and reel work folders are local byproducts and are not treated as approved production assets. The Action Review MP4 and QA JSONs above are the deliverable evidence.

## 11. Remaining user-owned gates

1. User visual review of the camera, captions and Action Review MP4.
2. User/ChatGPT Web creation of Director Plan V2.
3. User acceptance of any resulting production render.

Until those happen, `VISUAL_REVIEW_STATUS=PENDING_USER` and `USER_ACCEPTANCE_STATUS=PENDING_USER`.

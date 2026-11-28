# M5.1 Director Hotfix — revision, stale render, approval and Plan V2 evidence

## Status

- Technical checks: **TECHNICAL_PASS**
- Visual review: **PENDING_USER**
- User acceptance: **PENDING_USER**
- No push. Any commit is local only.

## Source of truth

- Saved plan: `v2/data/director/projects/m5_p877be90ae19/plan.json`
- Name: **Cuộc gọi về cho mẹ — Director Plan V2**
- contextRevision: `1:b562bc7ec87e16bf`
- Fingerprint: `eb55b86afd100f62e367e7570a4abd534a4dca58ce7868686ae01ef2be686dc9`
- 8 scenes / 10 actions / 45.98s

This report does not create, replace or rewrite a Director JSON. Narration and voice assets are unchanged.

## Root causes fixed

1. Render cache trusted only fingerprint/version/file existence and always wrote the fixed legacy MP4. It now requires a revision-scoped filename, matching compile fingerprint, version, actual SHA-256 and byte count.
2. Compile cache trusted only the existence of `timings.json`. It now checks every compiled scene JSON, composition artifacts, per-scene report version/fingerprint and all eight scene boundaries; forced compile rebuilds all scenes.
3. A fresh compile no longer leaves an old render marked valid: `render.json` is invalidated immediately and download listing only presents a byte-validated current MP4; the fixed legacy file is labelled as stale baseline.
4. `243 visual-approved` came from free-text scanning that treated policy/report wording as approval. Approval now requires an explicit record in `v2/data/director/visual-approvals.json` with approver, time and per-entry target.
5. Director Studio metadata chips/preview cards were allowed to stretch. They are now content-sized, wrap safely, and display plan name, revision, fingerprint, compile state and render status.

## Forced compile and render evidence

- Forced compile: **True** in 48.021s · `m4-compile/4` · 8 scenes · 10 compiled action slots · audio sync **PASS**
- Forced render: **True** in 286.137s · `m4-render/3`
- Current MP4: `v2/output/m5_p877be90ae19-director-v2-eb55b86afd10.mp4`
- SHA-256: `f0101e1a16597b73a0e4c0b4cec615a302c789c085e8ec97a150eed29ee1d092`
- Bytes: `6612390` · frames: `1380` · duration: `45.998047`s / expected `45.98`s
- Distinct from baseline: **True**
- Baseline retained for comparison only: `v2/output/m5_p877be90ae19-director.mp4` `00bc27e8654f0270826b8074c9f268b4710f38d62c5188b9d45045eccb5fdd74`
- Byte-level status: `current`

## Runtime timing of all 10 V2 actions

Measured with the real runtime `VG.sequence()` through the existing browser harness; `durationHint` was recorded for comparison but never used as the measurement.

| Action | Scene | At (s) | Runtime duration (s) | Runtime end (s) |
|---|---|---:|---:|---:|
| `s1_v2_a1` · nod | s1 | 0.000 | 1.400 | 1.400 |
| `s1_v2_a2` · wave | s1 | 4.415 | 2.250 | 6.665 |
| `s2_v2_a1` · walk | s2 | 7.634 | 2.430 | 10.064 |
| `s2_v2_a2` · wave | s2 | 7.634 | 2.250 | 9.884 |
| `s3_v2_a1` · walk | s3 | 11.422 | 2.430 | 13.852 |
| `s4_v2_a1` · shake | s4 | 17.047 | 1.500 | 18.547 |
| `s5_v2_a1` · nod | s5 | 21.601 | 1.400 | 23.001 |
| `s6_v2_a1` · headInHands | s6 | 29.483 | 2.350 | 31.833 |
| `s7_v2_a1` · nod | s7 | 37.364 | 1.400 | 38.764 |
| `s8_v2_a1` · wave | s8 | 42.057 | 2.250 | 44.307 |

- Runtime `0.81.0` · GSAP `3.15.1` · 10 measured / 0 failed
- Evidence: `evidence/m5-1-director-hotfix/v2-action-timings.json`

## Visual comparison

- Contact sheet: `evidence/m5-1-director-hotfix/director-v2-contact-sheet.png`
- Baseline: `v2/output/m5_p877be90ae19-director.mp4` `00bc27e8654f0270`
- Plan V2: `v2/output/m5_p877be90ae19-director-v2-eb55b86afd10.mp4` `f0101e1a16597b73`
- 10 aligned timestamps; 1896×790 PNG
- This is a frame comparison only. It does not grant visual approval or user acceptance.

## Approval classification

- `runtime-verified`: 86
- `visual-pending`: 157
- `visual-approved`: 0
- Explicit approval records: 0

## UI verification

- Headless Chrome API/UI QA: **PASS**
- Director Studio: `evidence/m5-1-director-hotfix/director-hotfix.png`
- Render Manager: `evidence/m5-1-director-hotfix/render-hotfix.png`
- Current output listed, legacy MP4 labelled stale: `True` / `True`

## Check matrix

| Check | Result |
|---|---|
| `planIsSavedSourceOfTruth` | PASS |
| `planHasEightScenes` | PASS |
| `planHasTenActions` | PASS |
| `fingerprintStable` | PASS |
| `forcedCompileOk` | PASS |
| `compileVersionBumped` | PASS |
| `compiledActionSlotsTen` | PASS |
| `audioSyncPass` | PASS |
| `forcedRenderOk` | PASS |
| `renderVersionBumped` | PASS |
| `verifyOk` | PASS |
| `currentStatus` | PASS |
| `outputDistinctFromBaseline` | PASS |
| `bytesAndHashMatch` | PASS |
| `framesMatch` | PASS |
| `durationMatchesNarration` | PASS |
| `tenRuntimeTimingsMeasured` | PASS |
| `contactSheetBuilt` | PASS |
| `noFalseVisualApproval` | PASS |
| `uiHotfixPass` | PASS |

## Evidence excluded from this hotfix

- `docs/M5_1_PRODUCTION_ANIMATION_QUALITY_REPORT.md (stale handoff result)`
- `docs/qa/m5-1-animation-quality.json (stale handoff result)`
- `v2/data/director/projects/m5_p877be90ae19/context.m5-1-production-animation-quality.json (stale handoff context)`
- `v2/output/m5_p877be90ae19-director.mp4 (baseline only, not current render proof)`

## Reproduce

```powershell
.venv\Scripts\python.exe tools/m5_action_catalog.py report --out evidence/m5-action-catalog.json
.venv\Scripts\python.exe evidence/m5-1-director-hotfix/run_director_v2.py
.venv\Scripts\python.exe evidence/m5-1-director-hotfix/run_v2_timing.py
.venv\Scripts\python.exe evidence/m5-1-director-hotfix/make_contact_sheet.py
.venv\Scripts\python.exe evidence/m5-1-director-hotfix/run_ui_qa.py
.venv\Scripts\python.exe evidence/m5-1-director-hotfix/make_report.py
```

Machine-readable result: `docs/qa/m5-1-director-hotfix.json`

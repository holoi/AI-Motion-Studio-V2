# M5.10 — Human Walk Settle / Foot-Lock Report

## 1. State before the change

- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`; branch `master`; staged empty.
- Pre-existing worktree changes and all previous QA/production artifacts were preserved.
- Protected files kept their SHA-256 values:
  - `characters/v2-records.js` `D97E76CDEA29123F4F3EA64E786F27EE8BE9CF29A3C3A22D09558E0BE5C3075C`
  - `dist/character.iife.js` `421E8E396A8BDBAA76E31EEB26A913A10E6C836373CE6D623F9742B69F5046D7`
  - `dist/character.slim.js` `E504FA09543F06CDD2ECEF242518E8123F5DA1F3DFBC09651528EE1C86FEE05E`
- The repository `tmp/` tree stayed at `292,941,742` bytes. Job `m4a053c819fcfa` was not started, stopped or modified; its PID is dead (`STALE_CONFIRMED`).
- The named `HANDOFF_FOR_NEXT_AI.md` / `PROJECT_ROADMAP_TO_COMPLETION.md` files are absent; `docs/M5_CHATGPT_WEB_HANDOFF.md` plus the M5.9 status/report were used as the handoff/progress record.

## 2. What was actually wrong

M5.9 measured the final human settle as `4.93 px`. Raw M5.9 frames show that this was only the second half:

| Interval | Left sole x | Movement | Cause |
|---|---|---|---|
| `t=1.30 → 1.53` | `272.26 → 260.63` | `11.63 px` | `#khep` returned both legs to neutral while root `x` was fixed at `140` |
| `t=1.53 → 1.97` | `260.63 → 255.70` | `4.93 px` | `huong` yaw returned from side-on `1` to front `0` under the fixed root |

Total planted-sole travel in the old settle: `16.56 px`. The other foot travelled `13.80 px`. The M5.9 claim was incomplete, not wrong about the yaw half.

The stride-phase stance contact table itself is sound and was not rewritten. The defect was only the transition out of the final stride.

## 3. Fix

`runtime/rig-svg.js` only:

- `#khepTarget` extracted from `#khep`; `#khep` now calls it and keeps identical behaviour for every other action.
- `#chanX` reproduces the walking hip/leg screen-x maths.
- `#khepDi` is a walk-only settle proxy. In one setter it writes the leg channels, `huong`, far-foot lift and root `x`; the near ankle stays at one screen-x while the far foot lifts and steps into rest. `x` ends exactly at `dest`.
- `walk(quang)` compresses the stride travel by `g = offStart − offRest`, ends `#di` at `dest − g`, then lets the settle add the remaining `g` under the lock. The step count/speed calibration is iterated up to four times.
- Fallback to the old `#khep` when the final facing would change sides, when the compressed travel is not safely above `RigSVG.SIDESTEP`, when `g` has the wrong sign, or when the calibrated travel differs from the requested distance by more than half.
- Far-foot lift tuned to `ong += 5·sin`, `dui -= 2.5·sin`, `nhac += 0.07·sin` so it rises almost vertically instead of pitching the toe into the contact band or swinging too far forward.
- No new public action, API, schema, renderer or Director change. `walk` was not added to the anthropomorphic verified action set.

## 4. Evidence and tests

Real-Chrome probe, owned server `8318`, disposable profile, 60 fps. Screenshot failed/timed out; the JSON is written before the optional screenshot, so `screenshotBytes=0` and no stale PNG is claimed.

Files:

- `docs/qa/m5-10/runtime-motion-probe.html`
- `docs/qa/m5-10/runtime-motion-probe.json`
- `docs/qa/m5-10/runtime-motion-metrics.json`
- `tools/m510_analyze_probe.py`
- `tools/m59_motion_probe.py` (parameterized; M5.9 defaults preserved)

| Check | Result |
|---|---|
| `node --check runtime/rig-svg.js` | pass |
| Probe `ok` / errors / fatal console | `true` / `[]` / `[]` |
| `walk(4,140)` endpoint | `0 → 140` exactly; 122 frames / `2.02 s` |
| `walk(4,-140)` endpoint | `0 → -140` exactly; 122 frames / `2.02 s` |
| `walk(4,140)` near sole (L) settle drift | `0.01 px`, locked from `t=1.52` |
| `walk(4,-140)` near sole (R) settle drift | `0.01 px`, locked from `t=1.52` |
| `walk(4,140)` far sole (R) clearance | `3.16 px` |
| `walk(4,-140)` far sole (L) clearance | `3.08 px` |
| Stride stance mean abs dx, right / left | `0.699 px` / `0.537 px` (M5.9 `0.903 px`) |
| Stance max abs dx, right / left | `8.19 px` / `3.67 px` (M5.9 `12.71 px`) |
| Seam root / sole per-frame delta | `0.0 px` root; `≤ 0.47 px` sole |
| `idle → walk → idle` | ends `x=120`, legs `0`, `huong=0`; in-walk settle drift `0.01 px`, far clearance `3.23 px` |
| `idle → walk → turn → idle` | ends `x=120`, legs `0`, `huong=0`; same in-walk settle metrics |

Metric definition: the near foot is `L` walking right and `R` walking left; the settle window is the last `0.5 s` of the walk (`duration − 0.5`). `near_sole_drift_px` is peak-to-peak sole-patch x over that window, cross-checked by the first frame where the near sole stops moving. `far_clearance_px` is how far the far sole rises above the ground plane. Both walks are deterministic across repeated runs.

Root peak speed during the stride is `344.5 units/s` at `t=0.45 s`; M5.9 was `319.0 units/s` at `t=0.43 s` (roughly `+8%`). This comes from compressing the stride travel while keeping the same step timing. It is the known root-velocity issue reserved for M5.11 and does not affect the settle lock.

The `8.19 px` / `3.67 px` stance maxima are single/few-frame samples where the **swing** foot passes through the `1 px` contact band during a stride (e.g. walk right `L 1.10..1.13`, walk left `R 0.27..0.37`). They are not settle drift: the final settle intervals are `L 1.52..2.02` (rightward walk) and `R 1.55..1.98` (leftward walk), both `0.01 px`.

## 5. Files changed

Added:

- `docs/M5_10_CURRENT_STATE.md`
- `docs/M5_10_MOTION_QUALITY_REPORT.md`
- `docs/qa/m5-10/runtime-motion-probe.html`
- `docs/qa/m5-10/runtime-motion-probe.json`
- `docs/qa/m5-10/runtime-motion-metrics.json`
- `tools/m510_analyze_probe.py`

Modified:

- `runtime/rig-svg.js` (`#khepTarget`, `#khep`, `#chanX`, `#khepDi`, `walk`; `+105 / −5` lines)

Tooling changed for reuse:

- `tools/m59_motion_probe.py` (optional `--page`, `--out`, `--port`; defaults reproduce M5.9; JSON written before the optional screenshot; stale-PNG guard)

Not touched: `characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, Director JSON, `runtime/index.js`, renderer, TTS/audio, Storage Manager/Maintenance 04.1.1, job `m4a053c819fcfa`, `tmp/`, archives, voice models, existing videos, anthropomorphic action contract.

## 6. Preview video and contact sheet

- **No preview video or contact sheet was produced.** The headless screenshot step already times out while the page samples 60 fps; a controlled MP4 render would need a separate render harness and budget, and would risk touching existing outputs.
- Alternative evidence: `docs/qa/m5-10/runtime-motion-probe.json` contains every 60 fps frame for both directions and both required transitions, and `runtime-motion-metrics.json` contains the derived settle, stride, seam and endpoint checks.

## 7. Remaining limitations

- Root velocity still varies sharply at step/contact transitions (P2, M5.11). M5.10 did not change it.
- No visual or user review of the settle; the fix is measured, not visually approved.
- The probe fixture is `300×300` with a `400×470` viewBox (≈`0.638 px` per rig unit); the drift numbers are screen px in that fixture and are compared against M5.9 measured the same way.
- Walks whose compressed travel (`|quang| − g`) is not safely above `RigSVG.SIDESTEP` (70) take the fallback `#khep` path and keep the old settle behaviour. This is intentional to avoid compressing the stride below the allowed side-step distance.
- Mouth sync, listener reaction and fine facial deformation were not revisited.
- No full regression, no render, no commit, no push.

## 8. Recommended next milestone

1. **M5.11** — root-velocity / double-support blend. Smooth the root speed through step and contact transitions without reintroducing stance-foot drift. Re-run the M5.10 probe and require the settle `0.01 px` result to stay.
2. Extend the analyzer to assert the settle metrics automatically (near drift `< 1 px`, far clearance `> 1 px`, endpoint exact, seam deltas bounded) so future walk changes fail fast.
3. Add a controlled short preview + contact sheet once a render harness that does not overwrite existing outputs is available.
4. Perform a real visual review before any `VISUAL_REVIEW_STATUS=PASS` claim.
5. Do not add `walk` to the anthropomorphic verified set without a separate contract decision.

## 9. Status

- `TECHNICAL_STATUS=PASS` — runtime syntax valid; real-browser probe `ok=true`; no errors; exact endpoints; architecture and protected files preserved.
- `MOTION_QUALITY_STATUS=PARTIAL` — M5.10 settle target passes; root-velocity remains for M5.11.
- `VISUAL_REVIEW_STATUS=PENDING`.
- `USER_ACCEPTANCE_STATUS=PENDING`.

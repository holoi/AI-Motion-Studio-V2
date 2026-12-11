# M5.10 — Current State (human walk settle / foot-lock)

## 1. Baseline and scope

- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`; branch: `master`; staged changes empty.
- Worktree already contained unrelated modifications and untracked evidence before M5.10. All of it was preserved, including `characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, the voice backend, `tools/serve.py`, `v2/storage.html`, M5.9 QA evidence, and the maintenance evidence.
- The requested `HANDOFF_FOR_NEXT_AI.md` and `PROJECT_ROADMAP_TO_COMPLETION.md` do not exist in this checkout and have no Git history. `docs/M5_CHATGPT_WEB_HANDOFF.md` is the only handoff document; the M5.9 status/report pair is the closest current progress record. Those were treated as the handoff/roadmap inputs.
- The requested `workspace/tmp` path does not exist here. The actual temporary tree is the repository `tmp/` directory: 667 files, `292,941,742` bytes, left untouched. Job `m4a053c819fcfa` was inspected read-only; its recorded PID `45312` is not running (`STALE_CONFIRMED`).
- Scope: the end of human `walk()` only. Destination, stride contact, `#khep` behaviour for other actions, the renderer, Director JSON, the animation engine, Storage Manager/Maintenance 04.1.1, TTS/audio and the anthropomorphic action contract were not changed.

## 2. Problem, corrected from M5.9

M5.9 reported a final planted-sole slide of `4.93 px`. That number measured only the last contact interval. The old settle actually has **two** sources:

| Phase | Old measurement (`walk(4,140)`) | Source |
|---|---|---|
| Stride end → legs neutral | `soleL` `272.26` at `t=1.30` → `260.63` at `t=1.53` (`11.63 px`) | `#khep` returned both legs to the neutral pose while root `x` was already fixed at `140` |
| Legs neutral → facing front | `260.63` at `t=1.53` → `255.70` at `t=1.97` (`4.93 px`) | `huong` yaw returned from side-on `1` to front `0` under the fixed root |

Total old planted-sole travel: `16.56 px`. The far foot slid `13.80 px` in the same settle. The M5.9 report's `4.93 px` was therefore incomplete, not a different fault.

## 3. Fix design

All changes are inside `runtime/rig-svg.js`, in the human walk path:

1. **`#khepTarget(giu)`** — extracted from `#khep` so the walk can build the exact same rest target. `#khep` now calls it and keeps identical behaviour for every other action.
2. **`#chanX(ben, huong, dui, ong)`** — reproduces the hip/leg screen-x kinematics used by `apDung` for the walking pose (`seat`, `kneel`, `ride`, `nhac` are zero while walking).
3. **`#khepDi(...)`** — walk-only settle proxy. It writes both leg channels, `huong`, far-foot lift and root `x` in one setter with `immediateRender:false`. Root `x` compensates the near ankle so the near sole stays at one screen-x; the far foot lifts and steps into rest; `x` ends exactly at `dest`.
4. **`walk(quang)`** — stride travel is compressed by `g = offStart − offRest` (calibrated with up to four `#doBuoc` iterations) so `#di` ends at `dest − g`. The settle adds the remaining `g` while the near foot is locked.
5. **Safe fallback** — the old `#khep` path is used when the final facing would cross sides, when the compressed travel is not safely above `RigSVG.SIDESTEP`, when the sign of `g` is inconsistent, or when the calibrated travel differs from the requested distance by more than half. No new API, schema or action name was introduced.
6. **Far-foot lift** was tuned to `ong += 5·sin`, `dui -= 2.5·sin`, `nhac += 0.07·sin`. Larger knee bends pitched the toe down into the contact band; larger thigh swings moved the foot too far forward and back.
7. `#khepDi` captures `const self = this` because the plain-object `q` setter does not receive the `RigSVG` receiver.

The anthropomorphic verified action set is unchanged (`idle`, `march`, `wave`, `speak`, `sitDown`, `standUp`); `walk` was **not** added.

## 4. Verification method

A real-Chrome probe on an owned server port `8318` (disposable profile) loaded the runtime and sampled DOM geometry plus rig state at 60 fps:

- `walk_right`: `walk(4, 140)`
- `walk_left`: `walk(4, -140)`
- `walk_idle`: `idle(1) → walk(4,120) → idle(1)`
- `walk_turn_idle`: `idle(1) → walk(4,120) → turn('right',0.5,0.6) → idle(1)`

The contact point uses the same lowest-0.5-px sole-patch method as M5.9, transformed through `banChanG.getScreenCTM()`, so the numbers are comparable.

Evidence:

- `docs/qa/m5-10/runtime-motion-probe.html`
- `docs/qa/m5-10/runtime-motion-probe.json` — raw 60 fps frames
- `docs/qa/m5-10/runtime-motion-metrics.json` — derived metrics
- `tools/m510_analyze_probe.py` — metric derivation
- `tools/m59_motion_probe.py` — parameterized run (`--page`, `--out`, `--port`); defaults still reproduce M5.9

Probe result: `ok=true`, `errors=[]`, `consoleFatal=[]`. Screenshot capture timed out in headless Chrome, so the JSON (written before the optional screenshot) is the evidence; the run reports `screenshotBytes=0` instead of claiming a stale PNG.

## 5. Results

| Metric | M5.9 (before) | M5.10 (after) | Target |
|---|---|---|---|
| Near planted-sole drift, final settle | `16.56 px` total (`11.63` + `4.93`) | `0.01 px` right, `0.01 px` left | `< 1 px` |
| Near-foot lock start | — | `t=1.52 s` of `2.02 s` | stationary before run end |
| Far-foot clearance above ground | far foot slid on the ground | `3.16 px` right, `3.08 px` left | `> 1 px` |
| Final root `x` | `140` | `140` right, `-140` left | exact `dest` |
| Stride stance mean abs dx | `0.903 px` | `0.699 px` right, `0.537 px` left | not significantly worse |
| Stance max abs dx | `12.71 px` | `8.19 px` right, `3.67 px` left | not worse |
| Seam root delta at stride→settle | — | `0.0 px` both directions | no teleport |
| Seam sole delta | — | `≤ 0.47 px` | no teleport |
| `idle → walk → idle` | — | ends `x=120`, legs `0`, `huong=0`, in-walk near drift `0.01 px`, far clearance `3.23 px` | exact transition |
| `idle → walk → turn → idle` | — | ends `x=120`, legs `0`, `huong=0`, same in-walk settle metrics | exact transition |

Root peak speed in the stride is `344.5 units/s` at `t=0.45 s`, versus `319.0 units/s` at `t=0.43 s` in M5.9 (about `+8%`). This is the known M5.11 root-velocity issue, not a settle regression; it was deliberately not addressed here.

The `8.19 px` / `3.67 px` stance maxima are swing-foot frames briefly entering the `1 px` contact band during a stride, not the settle; the settle intervals themselves are `0.01 px`.

## 6. Status

- `TECHNICAL_STATUS=PASS` — `node --check runtime/rig-svg.js`; real-browser probe `ok=true`; no errors; endpoints exact; no protected-file or architecture change.
- `MOTION_QUALITY_STATUS=PARTIAL` — the M5.10 settle target passes (`0.01 px`, far foot clears the ground), but root-velocity/double-support remains for M5.11.
- `VISUAL_REVIEW_STATUS=PENDING` — the settle was measured, not visually reviewed.
- `USER_ACCEPTANCE_STATUS=PENDING` — no user acceptance.

## 7. Not done in M5.10

- No root-velocity/double-support blend (explicitly reserved for M5.11).
- No preview video or contact sheet. Headless screenshot capture already times out on this sampling page; a video render was out of budget and would need a separate controlled render. The per-frame 60 fps JSON is the alternative evidence.
- No full regression, no commit, no push, no reset/restore/clean.

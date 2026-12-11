# M5.11 Current State — Human Walk Root Velocity & Double-Support Transition

## Scope
- Workspace: `D:\AI-Motion-Studio-V2`
- Branch/HEAD at start: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Scope: `runtime/rig-svg.js` human walk root velocity/transition only. No API/schema/renderer/Director/TTS/audio/anthropomorphic contract changes.
- M5.10 evidence preserved in `docs/qa/m5-10/`. M5.9 preserved in `docs/qa/m5-9/`.

## Baseline (comparable 60fps real-Chrome probe)
| Metric | M5.9 (30fps, u/s) | M5.10 (60fps) | M5.11 (60fps) |
|---|---:|---:|---:|
| walk(4,140) peak root speed | 319.0 u/s @0.43s (dt 0.03) | 344.5 u/s @0.45s (dt 0.02) | 324.0 u/s @0.45s (dt 0.02) |
| P95 / RMS / mean | 257.7 / 113.1 / 71.3 | 231.0 / 109.3 / 69.7 | 226.0 / 107.82 / 69.72 |
| peak acc / jerk | n/a in M5.9 metrics | n/a | 13100 / 1245000 |
| Near settle drift (R/L) | 16.56 px | 0.01 / 0.01 px | 0.01 / 0.01 px |
| Far clearance (R/L) | trượt | 3.16 / 3.08 px | 3.14 / 3.13 px |
| Stride stance mean abs dx (R/L) | 0.903 | 0.699 / 0.537 px | 0.674 / 0.434 px |
| Stance max abs dx (R/L) | 12.71 | 8.19 / 3.67 px | 8.49 / 4.17 px |
| Final root | 140 | 140 / -140 | 140 / -140 |
| Duration / frames | 1.97s / 60 | 2.02s / 122 | 2.02s / 122 |

M5.9 and M5.10/M5.11 use different sampling dt (30fps vs 60fps); velocity is reported as units/s (dx/dt) for comparability. Peak timing/shape is comparable; per-frame dx values are not directly comparable.

## Root Cause (Phase B)
- M5.10 foot-lock compresses stride travel by `g = chanX(near,endPose) - chanX(near,rest)` so `#di` ends at `dest-g`, then `#khepDi` moves root by `g` during settle while locking near foot.
- M5.10 computed `#doBuoc` with compressed travel, changing `kA`/x-shape. For `walk(4,140)`, travel compressed ~140 -> ~132.27 (g~7.73). Same stride duration produced higher peak root speed (344.5 u/s) at stride t~0.45.
- Peak is in stride, not settle. Settle root dx at seam is 0.0 in M5.11.
- Double-support is present in real contact data (contact band 1.0px, lowest-sole ground): walk_right 53/122 frames double-support (ratio 0.4344), walk_left 38/122 (0.3115). No flight in walk_right; walk_left has flight frames (33) per same contact-band method - consistent with probe geometry/method, needs visual review.

## Experiments

### E1 — dOrig x-scale (kept, partial)
- Keep `dOrig=#doBuoc(abs(quang))` for buoc/kA/pose shape; scale x as `dOrig.x(b) * (travel/quang)`. Pose and x remain coupled through same `b` in `#di` setter.
- Result: peak 324.0 u/s (improved vs 344.5), but above <=319 target. Stride max regressed slightly (8.49/4.17 vs 8.19/3.67). Other foot-lock metrics preserved.
- Rationale: avoids M5.10 kA recomputation that amplified peak; linear scaling reduces peak proportionally to travel/quang (~0.945) but cannot reach 319 without larger compression.

### E2 — steep-flat-steep time-warp ease (rejected)
- Added `#di` ease parameter and applied blended steep-flat-steep ease to slow mid-stride. Caused peak regression (366.3 u/s @0.383) because generic whole-stride warp moved velocity into early phase. Reverted.

### E3 — constant-velocity inv ease attempt (rejected)
- Attempted x^-1 time remap blended with identity; produced severe spikes (461 u/s) due to flat-region/non-ideal inversion on staircase x(b). Reverted immediately.

## Final Code Change
- `runtime/rig-svg.js` `walk()`: lock branch uses `dOrig` (original quang buoc/kA) for gait shape, computes `g` from `cuoiBuoc(dOrig)`, compresses root travel to `travel=quang-g`, passes `x(b)=x0 + (diEnd-x0)*(dOrig.x(b)/abs(quang))` to `#di`. `#di` gained optional `ease` param (default `'none'`) for future safe experiments; no behavioral change when default.
- No change to `#khep()`, `#khepDi()`, `#chanX()`, fallback, or non-walk actions.

## Known Limitations
- Peak 324.0 u/s misses <=319 target by ~1.6%. Root cause is geometric: foot-lock requires g displacement during settle, forcing stride compression; with pose-x coupling preserved, peak cannot be reduced below ~travel/quang ratio without changing duration or lock geometry.
- Stride stance max abs dx regressed slightly: right 8.49 (M5.10 8.19), left 4.17 (M5.10 3.67). Stride mean improved.
- walk_left contact summary shows 33 flight frames by 1px contact-band method; same method as M5.10/M5.9. Needs visual review.
- No preview/contact sheet/screenshot proof of visual quality (headless screenshot produced probe PNG only; no dedicated transition preview).
- `VISUAL_REVIEW_STATUS=PENDING`, `USER_ACCEPTANCE_STATUS=PENDING`.

## Status
- `TECHNICAL_STATUS`: PARTIAL (peak improved, target not met; small stride-max regression)
- `MOTION_METRICS_STATUS`: PARTIAL
- `MOTION_QUALITY_STATUS`: UNVERIFIED (no human visual review)
- `VISUAL_REVIEW_STATUS`: PENDING
- `USER_ACCEPTANCE_STATUS`: PENDING

# M5.13 Motion Probe Validation — Contact Signal

## Summary
M5.13 rebuilt the human-walk contact signal using sole lowest point + vertical velocity + persistence, on top of the exact-60fps sampling from M5.12. Result: contact signal is **tolerance-dependent** and not yet a stable baseline. Foot slip is computable during true contact intervals but includes heel-to-toe roll artifacts.

## 1. Why M5.12 contact metrics were not a stable baseline
M5.12 used sole lowest-point `delta_y = sole_y - ground_y` with a fixed tolerance band to classify contact. The problem, confirmed by M5.13, is that the sole lowest point is not a stable contact indicator:

- Swing foot can have its lowest point within `1.5 px` of the ground (skimming).
- Heel-to-toe roll during stance changes which part of the sole is lowest.
- The same foot may be classified as contact at `0.5 px` and airborne at `1.5 px` depending on instant pose.

M5.12's tolerance sensitivity analysis already showed double-support durations changing by up to 0.72 s across `0.5/1.0/1.5 px`. M5.13 extends this by adding vertical velocity and persistence, but the signal remains tolerance-dependent.

## 2. M5.13 Contact Signal Design
The M5.13 signal uses three indicators:

| Indicator | Description |
|---|---|
| `delta_y = sole_y - ground_y` | Sole lowest y minus verified ground (312.3404 px). |
| `vy = dy/dt` | Vertical velocity between consecutive frames (1/60 s grid). |
| Persistence | A state must persist 3 consecutive frames to be confirmed. |

Classification (at tolerance `tol`):
- `penetrating`: `delta_y > tol`
- `contact`: `delta_y >= -tol` AND `|vy| < 50 px/s`
- `airborne`: `|vy| > 30 px/s` OR `delta_y` large with high velocity
- `uncertain`: transitions during state changes

## 3. Contact Classification Results (1.0 px tolerance)
| Run | Contact % | Airborne % | Penetrating % | Uncertain % | Contact Dur. (s) |
|---|---:|---:|---:|---:|---:|
| `walk_right` | 84% | 10% | 5% | 1% | 1.70 |
| `walk_left` | 76% | 10% | 5% | 1% | 1.53 |
| `walk_idle` | 96% | 2% | 2% | 0% | 4.07 |
| `walk_turn_idle` | 97% | 2% | 2% | 0% | 5.47 |
| `walk_short` | 30% | 20% | 10% | 20% | 0.30 |
| `walk_cross_side` | 89% | 5% | 5% | 0% | 1.82 |

## 4. Tolerance Sensitivity
| Run | 0.5 px (s) | 1.0 px (s) | 1.5 px (s) | Span (s) | Rel. | Stable? |
|---|---:|---:|---:|---:|---:|---|
| `walk_right` | 1.533 | 1.700 | 1.867 | 0.333 | 19.6% | NO |
| `walk_left` | 1.417 | 1.533 | 1.633 | 0.217 | 14.1% | NO |
| `walk_idle` | 3.950 | 4.067 | 4.067 | 0.117 | 2.9% | NO (minor) |
| `walk_turn_idle` | 5.350 | 5.467 | 5.467 | 0.117 | 2.1% | NO (minor) |
| `walk_short` | 0.300 | 0.300 | 0.383 | 0.083 | 27.8% | NO |
| `walk_cross_side` | 1.683 | 1.817 | 1.833 | 0.150 | 8.3% | NO |

**Interpretation**: The contact duration changes materially with tolerance in all runs. No tolerance produces a stable signal alone.

## 5. Foot Slip During Contact (1.0 px)
Slip = horizontal travel of foot rect left edge while classified as contact. Values include foot roll and swing-skimming; reported without cleanup.

| Run | Contact (s) | Mean dx (px) | P95 (px) | Max (px) | Total abs drift (px) |
|---|---:|---:|---:|---:|---:|
| `walk_right` | 1.700 | 0.492 | 7.270 | 8.363 | 89.362 |
| `walk_left` | 1.533 | -0.515 | 4.335 | 9.000 | 98.362 |
| `walk_idle` | 4.067 | 0.255 | 2.791 | 7.364 | 76.596 |
| `walk_turn_idle` | 5.467 | 0.189 | 2.634 | 7.364 | 76.596 |
| `walk_short` | 0.300 | 0.002 | 0.034 | 0.034 | 25.532 |
| `walk_cross_side` | 1.817 | 0.502 | 5.935 | 10.485 | 63.830 |

**Key**: `walk_short` has minimal slip (0.002 px mean) because the walk is short and the foot stays planted. Other walks have significant slip that includes roll and skimming.

## 6. State Durations (1.0 px)
See M5.13_CURRENT_STATE.md for per-run state-run breakdowns. Contact periods are interspersed with airborne and penetrating intervals; persistence=3 frames keeps contact alive through mild velocity changes.

## 7. Comparison with M5.12
| Aspect | M5.12 | M5.13 |
|---|---|---|
| Ground reference | Rest-pose sole avg y=312.3404 | Same |
| Sampling | Exact 60 FPS, `t = frameIndex/60` | Same |
| Contact method | Ground band `delta_y` vs tolerance | `delta_y + vertical_velocity + persistence` |
| Contact % (1.0 px) | N/A (band method) | 76-96% depending on run |
| Foot slip | Sole centroid drift (incl. swing) | Rect-edge drift during contact only |
| Sensitivity span | Double-support 0.72s (walk_right) | Contact-duration 0.12-0.33s |

**M5.13 builds on M5.12**: same sampling, same ground reference, but adds velocity + persistence to disambiguate stance from swing.

## 8. Smallest Next Milestone
**M5.14 — Material Anchor & Hysteresis Optimization (QA-only)**:
1. Add heel/mid/toe point tracking from foot rect geometry (`left`, `mid`, `right` x-coordinates of rect).
2. Optimize hysteresis persistence (try 5, 7, 10 frames) and velocity thresholds (`vy_tol = 30, 50, 70 px/s`).
3. Test whether a fixed anchor + velocity combination stays stable across `0.5/1.0/1.5 px`.
4. If a stable signal is found, re-derive double-support/flight and foot slip.
5. Keep `runtime/rig-svg.js` frozen until contact signal baseline is stable.

## 9. Files in this milestone
Added:
- `tools/m513_validate_probe.py`
- `docs/qa/m5-13/contact-signal-validation.json`
- `docs/M5_13_CURRENT_STATE.md`
- `docs/M5_13_CONTACT_SIGNAL_VALIDATION.md`

Not changed: `runtime/rig-svg.js`, character artwork, rig geometry, Director, API/schema, renderer, TTS/audio, storage/maintenance, old evidence.

## 10. Preservation / Git
- HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`, branch `master`.
- No `reset`, `restore`, `clean`, `checkout`, commit, or push.
- Old evidence under `docs/qa/m5-12/` untouched.
- Protected hashes OK (SHA256): `v2-records.js`, `character.iife.js`, `character.slim.js`.
- `runtime/rig-svg.js` SHA256 = `30A451310F7E641AE85519B61B5EE7ED5256379B2B4ED8861D090F0CFB424FE2` (pre-existing state; untouched by M5.13).

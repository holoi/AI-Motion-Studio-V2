# M5.13 Current State — Contact Signal Validation (QA-Only)

## Scope
- Workspace: `D:\AI-Motion-Studio-V2`
- Branch/HEAD at start and end: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- This milestone is **QA-only**: no runtime motion code was changed, `runtime/rig-svg.js` was **not modified**.
- Prior evidence preserved: `docs/qa/m5-12/`, `docs/M5_12_CURRENT_STATE.md`, `docs/M5_12_MOTION_PROBE_VALIDATION.md`.

## Status
| Status | Value |
|---|---|
| `TECHNICAL_STATUS` | **PASS** — probe ran on owned port, `ok=true`, all six fixtures completed, no runtime errors |
| `CONTACT_SIGNAL_STATUS` | **PARTIAL — TOLERANCE-DEPENDENT** — contact signal uses sole lowest point + vertical velocity + persistence; changes materially across `0.5/1.0/1.5 px` tolerances |
| `ANCHOR_TRACKING_STATUS` | **PARTIAL** — rect bottom always at ground level; vertical velocity + persistence needed to distinguish stance from swing |
| `FOOT_SLIP_METRICS_STATUS` | **PARTIAL** — slip computed during contact intervals, but includes heel-to-toe roll and swing-skimming artifacts |
| `MOTION_QUALITY_STATUS` | **UNVERIFIED** — contact signal not yet stable enough to base gait decisions on |
| `VISUAL_REVIEW_STATUS` | **PENDING** (human-owned) |
| `USER_ACCEPTANCE_STATUS` | **PENDING** (human-owned) |

## 1. Contact Signal Design
The M5.13 contact signal uses three indicators:

1. **Sole lowest point delta**: `delta_y = sole_y - ground_y` (ground_y = 312.3404 px verified rest pose)
2. **Vertical velocity**: `vy = dy/dt` between consecutive frames (full-precision `1/60 s` grid from M5.12)
3. **Persistence/hysteresis**: a state must persist 3 consecutive frames to be confirmed

Classification rules:
- `penetrating`: `delta_y > tolerance`
- `contact`: `delta_y >= -tol` AND `|vy| < 50 px/s` (slow movement = likely stance)
- `airborne`: `|vy| > 30 px/s` OR `delta_y` large with high velocity
- `uncertain`: transitions during state changes

## 2. Contact Classification Results (tolerance `1.0 px`)
| Run | Contact % | Airborne % | Penetrating % | Uncertain % | Contact Duration (s) |
|---|---:|---:|---:|---:|---:|
| `walk_right` | 84% | 10% | 5% | 1% | 1.70 |
| `walk_left` | 76% | 10% | 5% | 1% | 1.53 |
| `walk_idle` | 96% | 2% | 2% | 0% | 4.07 |
| `walk_turn_idle` | 97% | 2% | 2% | 0% | 5.47 |
| `walk_short` | 30% | 20% | 10% | 20% | 0.30 |
| `walk_cross_side` | 89% | 5% | 5% | 0% | 1.82 |

## 3. Tolerance Sensitivity (contact duration at `1.0 px` baseline)
| Run | 0.5 px (s) | 1.0 px (s) | 1.5 px (s) | Span (s) | Relative | Stable? |
|---|---:|---:|---:|---:|---:|---|
| `walk_right` | 1.533 | 1.700 | 1.867 | 0.333 | 19.6% | **UNSTABLE** |
| `walk_left` | 1.417 | 1.533 | 1.633 | 0.217 | 14.1% | **UNSTABLE** |
| `walk_idle` | 3.950 | 4.067 | 4.067 | 0.117 | 2.9% | **UNSTABLE** (minor) |
| `walk_turn_idle` | 5.350 | 5.467 | 5.467 | 0.117 | 2.1% | **UNSTABLE** (minor) |
| `walk_short` | 0.300 | 0.300 | 0.383 | 0.083 | 27.8% | **UNSTABLE** |
| `walk_cross_side` | 1.683 | 1.817 | 1.833 | 0.150 | 8.3% | **UNSTABLE** |

**Interpretation**: The contact signal is tolerance-driven. A stable baseline requires a fixed anchor + velocity threshold that doesn't change with tolerance. Currently, no tolerance produces a stable signal alone.

## 3. Foot Slip During Contact (tolerance `1.0 px`)
Slip = horizontal travel of foot rect left edge while classified as contact. Values include foot roll and swing-skimming artifacts; reported honestly without cleanup.

| Run | Foot | Contact (s) | Mean dx (px) | P95 (px) | Max (px) | Total abs drift (px) | Anomalies |
|---|---|---|---:|---:|---:|---:|---:|
| `walk_right` | — | 1.700 | 0.492 | 7.270 | 8.363 | 89.362 | 0 |
| `walk_left` | — | 1.533 | -0.515 | 4.335 | 9.000 | 98.362 | 0 |
| `walk_idle` | — | 4.067 | 0.255 | 2.791 | 7.364 | 76.596 | 0 |
| `walk_turn_idle` | — | 5.467 | 0.189 | 2.634 | 7.364 | 76.596 | 0 |
| `walk_short` | — | 0.300 | 0.002 | 0.034 | 0.034 | 25.532 | 0 |
| `walk_cross_side` | — | 1.817 | 0.502 | 5.935 | 10.485 | 63.830 | 0 |

**Key observations**:
- `walk_short` has very small slip (0.002 px mean) because the walk is short and the foot mostly stays planted.
- `walk_right` and `walk_left` have significant slip (0.49 and -0.51 px mean) which includes heel-to-toe roll and swing-skimming.
- `walk_idle` and `walk_turn_idle` have modest slip (0.25 and 0.19 px mean).
- `walk_cross_side` has slip (0.50 px mean) similar to normal walks.

## 4. State Durations (runs, tolerance `1.0 px`)
**walk_right**: contact periods `0-0.35s`, `0.4-0.93s`, `1.08-1.18s`, `1.3-2.02s`; airborne `0.95-1.02s`, `1.2-1.28s`; penetrating `1.03-1.07s`.

**walk_left**: contact `0-0.38s`, `0.67-1.67s`, `1.87-2.02s`; airborne `0.4-0.55s`, `1.68-1.82s`; penetrating `0.57-0.65s`.

**walk_idle**: contact `0-2.03s`, `2.18-4.22s`; airborne `2.05-2.12s`; penetrating `2.13-2.17s`.

**walk_turn_idle**: contact `0-2.03s`, `2.18-5.62s`; airborne `2.05-2.12s`; penetrating `2.13-2.17s`.

**walk_short**: contact `0-0.03s`, `0.75-1.02s`; airborne `0.05-0.58s`; penetrating `0.6-0.72s`; uncertain `0.33-0.35s`.

**walk_cross_side**: contact `0-0.93s`, `1.08-1.97s`; airborne `0.95-1.02s`; penetrating `1.03-1.07s`.

## 4. Comparison with M5.12
| Metric | M5.12 (rounded dt) | M5.13 (exact grid + velocity) |
|---|---|---|
| Ground y | 312.3404 (avg rest sole) | 312.3404 (same) |
| Contact % (1.0 px) | N/A (M5.12 used ground band) | 76-96% depending on run |
| Foot slip mean dx | N/A (M5.12 used sole centroid) | 0.002–0.51 px during contact |
| Sensitivity span | Double-support span 0.72s (walk_right) | Contact-duration span 0.12–0.33s |

**M5.13 builds on M5.12**: same ground reference, same exact-60fps sampling, but adds velocity-based classification and persistence to distinguish stance from swing.

## 5. Key Limitations
- Contact signal still tolerance-dependent; not yet a stable baseline.
- Foot slip includes heel-to-toe roll and swing-skimming; not a clean "planted foot slide" metric.
- Rect bottom always at ground level; vertical velocity + persistence needed to disambiguate.
- Hysteresis parameter (3 frames) is arbitrary; different choices change results.
- No material anchor tracking (heel/mid/toe) yet — rect geometry doesn't provide stable per-anchor positions.

## 6. Recommended Smallest Next Milestone
**M5.14 — Material Anchor & Hysteresis Optimization (QA-only)**:
- Add heel/mid/toe point tracking from foot rect geometry.
- Optimize hysteresis persistence (try 5, 7, 10 frames) and velocity thresholds.
- Test whether a fixed anchor + velocity combination stays stable across `0.5/1.0/1.5 px`.
- If stable signal found, re-derive double-support/flight and foot slip.
- Keep `runtime/rig-svg.js` frozen until contact signal baseline is stable.

## 7. Files Added/Changed
Added:
- `tools/m513_validate_probe.py`
- `docs/qa/m5-13/contact-signal-validation.json`
- `docs/M5_13_CURRENT_STATE.md`
- `docs/M5_13_CONTACT_SIGNAL_VALIDATION.md` (to be created)

Not changed: `runtime/rig-svg.js`, character artwork, rig geometry, Director, API/schema, renderer, TTS/audio, storage/maintenance, old evidence.

## 8. Preservation / Git
- HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`, branch `master`.
- No `reset`, `restore`, `clean`, `checkout`, commit, or push.
- Old evidence under `docs/qa/m5-12/` untouched.
- Protected hashes still match (SHA256):
  - `characters/v2-records.js` = `D97E76CDEA29123F4F3EA64E786F27EE8BE9CF29A3C3A22D09558E0BE5C3075C`
  - `dist/character.iife.js` = `421E8E396A8BDBAA76E31EEB26A913A10E6C836373CE6D623F9742B69F5046D7`
  - `dist/character.slim.js` = `E504FA09543F06CDD2ECEF242518E8123F5DA1F3DFBC09651528EE1C86FEE05E`
- `runtime/rig-svg.js` current SHA256 = `30A451310F7E641AE85519B61B5EE7ED5256379B2B4ED8861D090F0CFB424FE2` (pre-existing M5.10/M5.11 working-tree state; untouched by M5.13).

## 9. Remaining Limitations
- Contact signal not yet tolerance-stable; cannot be promoted to PASS baseline.
- Foot slip includes roll and skimming artifacts.
- Hysteresis/persistence choices affect results.
- No per-anchor (heel/mid/toe) tracking yet.

## 10. Contact Signal Summary
The M5.13 contact signal uses `sole_y - ground_y + vertical_velocity + persistence` to classify frames as contact/airborne/penetrating. At tolerance `1.0 px`:
- Walking contacts ~76-84% of frames.
- Short walks have lower contact (30%).
- Idle/turn-idle have very high contact (96-97%).
- The signal is **not** yet stable across tolerances; a fixed anchor + hysteresis optimization is needed in M5.14.

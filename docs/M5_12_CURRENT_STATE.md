# M5.12 Current State — Motion Probe Sampling & Contact Metric Validation

## Scope
- Workspace: `D:\AI-Motion-Studio-V2`
- Branch/HEAD at start and end: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- This milestone changes **QA tooling and evidence only**. `runtime/rig-svg.js` was **not edited** in M5.12.
  The working tree already carried the M5.10/M5.11 runtime edits (`git diff --stat` vs HEAD: `109 insertions(+), 7 deletions(-)`); that diff is unchanged by this milestone.
- Prior evidence preserved: `docs/qa/m5-9/`, `docs/qa/m5-10/`, `docs/qa/m5-11/`, and their reports.

## Status
| Status | Value |
|---|---|
| `TECHNICAL_STATUS` | **PASS** — probe ran on an owned port, `ok=true`, `errors=[]`, `consoleFatal=[]`, all six fixtures completed, all endpoints exact, preview loads with no runtime error |
| `SAMPLING_VALIDATION_STATUS` | **PASS** — exact 60 FPS grid, `dt = 1/60` for every grid interval, 0 duplicate timestamps, 0 off-step intervals, endpoint sampled separately |
| `CONTACT_METRICS_STATUS` | **PARTIAL — NOT STABLE** — ground reference is verified and per-foot states/slip are computed on real timestamps, but double-support, flight and per-foot slip change materially across the required `0.5 / 1.0 / 1.5 px` tolerances |
| `MOTION_QUALITY_STATUS` | **UNVERIFIED** — metrics alone do not establish gait quality; fallback paths show near-foot drift / far-foot clearance failures |
| `VISUAL_REVIEW_STATUS` | **PENDING** (human-owned) |
| `USER_ACCEPTANCE_STATUS` | **PENDING** (human-owned) |

## What M5.12 Delivered
- `docs/qa/m5-12/runtime-motion-probe.html` — exact-60fps probe, six fixtures, rest-pose ground capture before/after every run.
- `docs/qa/m5-12/runtime-motion-probe.json` — raw samples (`frameIndex`, full-precision `time_s`, endpoint flag) plus rest-ground metadata.
- `docs/qa/m5-12/sampling-validation.json` — FPS, sample counts, `dt_min/median/max`, duplicate timestamps, off-step intervals, uniformity verdict.
- `docs/qa/m5-12/runtime-motion-metrics.json` — per-run velocity/accel/jerk, endpoints, settle/seam, ground reference, velocity profiles.
- `docs/qa/m5-12/contact-metrics.json` — per-foot contact/airborne/penetrating states, intervals, double/single/flight durations, slip, tolerance sensitivity, swing-clearance diagnostics.
- `docs/qa/m5-12/preview.html` — live runtime preview (Play/Pause/Restart, both directions, loop, scrubber, key poses).
- `docs/qa/m5-12/key-poses.html` — static contact sheet of captured key poses (still images, not a video).
- `docs/qa/m5-12/preview-*.png`, `docs/qa/m5-12/runtime-motion-probe.png`, `docs/qa/m5-12/preview-capture.json`.
- `tools/m512_probe_runner.py`, `tools/m512_validate_probe.py`, `tools/m512_preview_capture.py`.

## Sampling Result
Probe: `docs/qa/m5-12/runtime-motion-probe.json`.

| Run | Duration (s) | Grid frames | Samples (incl. endpoint) | dt min / median / max (s) | Duplicates | Off-step |
|---|---:|---:|---:|---|---:|---:|
| `walk_right` | 2.02 | 122 | 123 | 0.016666666667 / same / same | 0 | 0 |
| `walk_left` | 2.02 | 122 | 123 | 0.016666666667 / same / same | 0 | 0 |
| `walk_idle` | 4.22 | 254 | 255 | 0.016666666667 / same / same | 0 | 0 |
| `walk_turn_idle` | 5.62 | 338 | 339 | 0.016666666667 / same / same | 0 | 0 |
| `walk_short` | 1.02 | 62 | 63 | 0.016666666667 / same / same | 0 | 0 |
| `walk_cross_side` | 1.97 | 119 | 120 | 0.016666666667 / same / same | 0 | 0 |

The final interval to the true endpoint is `0.003333333333 s` in every run because the durations are not multiples of `1/60`. That endpoint interval is reported separately and excluded from peak velocity statistics.

## Velocity Baseline (exact grid, endpoint excluded)
| Run | Peak abs v (u/s) | Peak t (s) | Frame | Peak dx (u) | P95 (u/s) | RMS (u/s) | Mean (u/s) | Peak abs acc (u/s²) | Peak abs jerk (u/s³) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `walk_right` | 325.130 | 0.45 | 27 | +5.418832 | 229.708 | 108.961 | 69.500 | 11770.632 | 729707.4 |
| `walk_left` | 325.130 | 0.45 | 27 | −5.418832 | 229.708 | 108.961 | 69.500 | 11770.632 | 729707.4 |
| `walk_idle` | 326.071 | 1.55 | 93 | +5.434511 | 152.212 | 66.689 | 28.496 | 12579.401 | 804487.2 |
| `walk_turn_idle` | 326.071 | 1.55 | 93 | +5.434511 | 140.963 | 57.783 | 21.393 | 12579.401 | 804487.2 |
| `walk_short` | 87.245 | 0.367 | 22 | +1.454085 | 86.416 | 51.918 | 39.344 | 379.595 | 22775.7 |
| `walk_cross_side` | 353.915 | 0.45 | 27 | +5.898580 | 243.599 | 91.723 | 50.847 | 15010.855 | 976464.1 |

`walk_right` and `walk_left` are exact mirror images. Peak direction-walk speed is **325.13 u/s**, slightly above the historical M5.11 value (324.0 u/s) because M5.11 divided by rounded/uneven `dt` (see validation report). The M5.9 `319.0 u/s` figure was measured at 30 FPS and is **not** treated as a mandatory PASS target.

## Contact / Ground Source
- Ground reference is the average of the left and right sole lowest-y at neutral rest pose, sampled **before and after each run**.
- Ground `y = 312.3404` for every run; left and right rest soles are identical; stability span `0.0 px`; all runs report `stable=true`, `rest_pose_flat=true`.
- Classification: `delta = sole_y − ground`; `penetrating` if `delta > tolerance`, `contact` if `delta ≥ −tolerance`, else `airborne`.

### Double / single / flight at tolerance `1.0 px` (full clip)
| Run | Double (s) | L single (s) | R single (s) | Flight (s) | Double ratio |
|---|---:|---:|---:|---:|---:|
| `walk_right` | 1.303 | 0.450 | 0.267 | 0.000 | 64.5% |
| `walk_left` | 1.270 | 0.300 | 0.450 | 0.000 | 62.9% |
| `walk_idle` | 3.737 | 0.350 | 0.133 | 0.000 | 88.5%* |
| `walk_turn_idle` | 5.137 | 0.350 | 0.133 | 0.000 | 91.4%* |
| `walk_short` | 0.303 | 0.067 | 0.083 | 0.567 | 29.7% |
| `walk_cross_side` | 1.703 | 0.133 | 0.133 | 0.000 | 86.5% |

`*` Transition clips include long idle stretches where both feet are planted; their full-clip "double-support ratio" is not a gait-cycle ratio.

### Tolerance sensitivity (double-support duration, s)
| Run | 0.5 px | 1.0 px | 1.5 px | Span | Sta/ble? |
|---|---:|---:|---:|---:|---|
| `walk_right` | 0.920 | 1.303 | 1.637 | 0.717 | **unstable** |
| `walk_left` | 0.703 | 1.270 | 1.437 | 0.733 | **unstable** |
| `walk_idle` | 3.237 | 3.737 | 3.853 | 0.617 | **unstable** |
| `walk_turn_idle` | 4.637 | 5.137 | 5.253 | 0.617 | **unstable** |
| `walk_short` | 0.303 | 0.303 | 0.320 | 0.017 | stable |
| `walk_cross_side` | 1.370 | 1.703 | 1.770 | 0.400 | **unstable** |

Flight only appears at the loosest/narrowest tolerances in a few runs (`walk_left` 0.300 s at 0.5 px; `walk_short` 0.650/0.567/0.433 s at 0.5/1.0/1.5 px), which is itself a sign that flight is tolerance-driven.

## Per-foot Slip at tolerance `1.0 px`
Slip is the frame-to-frame horizontal travel of the foot's sole lowest point while that foot is classified as support (contact or penetrating). **It is not a clean stance-only slip:** the sole lowest point rolls heel-to-toe and the swing foot skims the floor, so values include swing-phase skimming.

| Run | Foot | Contact (s) | Mean abs dx (px) | P95 (px) | Max (px) | Total abs drift (px) | Anomalies >2 px |
|---|---|---:|---:|---:|---:|---:|---:|
| `walk_right` | L | 1.753 | 1.001 | 3.974 | 7.602 | 80.448 | 20 |
| `walk_right` | R | 1.570 | 0.841 | 5.026 | 8.318 | 58.563 | 11 |
| `walk_left` | L | 1.570 | 0.666 | 2.353 | 6.719 | 45.543 | 6 |
| `walk_left` | R | 1.720 | 0.875 | 3.359 | 5.111 | 48.694 | 16 |
| `walk_short` | L | 0.370 | 0.067 | 0.313 | 0.925 | 1.541 | 0 |
| `walk_short` | R | 0.387 | 0.146 | 0.926 | 1.502 | 3.511 | 0 |
| `walk_cross_side` | L | 1.837 | 0.983 | 3.859 | 6.484 | 47.646 | 20 |
| `walk_cross_side` | R | 1.837 | 0.845 | 3.391 | 6.720 | 52.147 | 12 |

Between `0.5` and `1.5 px`, `walk_right` L mean slip moves `0.712 → 1.126 px` and max `7.195 → 9.238 px`; the metric is tolerance-driven. See `docs/qa/m5-12/contact-metrics.json` → `slip_sensitivity`.

## Settle / Far-clearance / Seam
| Run | Near drift (px) | <1 px | Far clearance (px) | >1 px | Seam root dx (px/frame) | Seam max sole dx (px) |
|---|---:|---|---:|---|---:|---:|
| `walk_right` | 0.0000 | PASS | 2.5724 | PASS | −0.000096 | 0.0127 |
| `walk_left` | 0.0000 | PASS | 2.4535 | PASS | +0.000096 | 0.2804 |
| `walk_idle` | 0.0000 | PASS | 2.5724 | PASS | −0.000096 | 0.0126 |
| `walk_turn_idle` | 0.0000 | PASS | 2.5724 | PASS | −0.000096 | 0.0126 |
| `walk_short` | 7.2739 | **FAIL** | 1.9148 | PASS | +1.093262 | 0.6978 |
| `walk_cross_side` | 5.2102 | **FAIL** | 0.0000 | **FAIL** | 0.000000 | 1.2041 |

The two fallback paths are the known old `#khep` branches. Their settle/far-clearance failures are recorded, not excused; they are not a new M5.12 regression because M5.12 changed no runtime code.

## Endpoints / Final Pose / Heading
| Run | Expected x | Actual x | Error | Final legs | Final heading |
|---|---:|---:|---:|---|---:|
| `walk_right` | 140 | 140 | 0 | 0,0,0,0 | 0 |
| `walk_left` | −140 | −140 | 0 | 0,0,0,0 | 0 |
| `walk_idle` | 120 | 120 | 0 | 0,0,0,0 | 0 |
| `walk_turn_idle` | 120 | 120 | 0 | 0,0,0,0 | 0 |
| `walk_short` | 40 | 40 | 0 | 0,0,0,0 | 0 |
| `walk_cross_side` | 100 | 100 | 0 | 0,0,0,0 | **−1** |

`walk_cross_side` starts with `huong=-1`, calls `walk(4,100)`, and ends at `x=100` with `huong=-1`. That is the existing cross-side fallback behavior (recorded, not changed).

## Why Contact Metrics Are Not a Stable Baseline Yet
The probe's sole contact point is the lowest patch of the shoe outline. During the swing phase the whole foot can move tens of pixels while that lowest point stays within about `1 px` of the floor (e.g. `walk_right`, left foot: rect centre moves ~42 px forward from t≈0.00–0.40 s while sole lift stays ≤~1.03 px). In addition, the lowest point rolls heel-to-toe during stance. Consequently:

- A ground band of `0.5–1.5 px` cannot reliably separate stance from swing.
- Double-support/flight durations and per-foot sole "slip" inherit that ambiguity.
- The verified `0.0 px` near-foot settle drift and the `>2 px` far-foot clearance remain robust because they are measured directly from the same sole geometry in a known window.

This is a **tooling/measurement limitation**, not a runtime change, and it is the main reason `CONTACT_METRICS_STATUS` is PARTIAL.

## Known Limitations
- Per-foot "slip" is sole-lowest-point travel, not a rigid-plant measure; it includes foot roll and swing skimming.
- Double-support ratios for transition clips include idle double-support.
- Static preview PNGs were captured, but this agent cannot view images; **visual judgement remains human-owned**.
- `VISUAL_REVIEW_STATUS` and `USER_ACCEPTANCE_STATUS` are deliberately PENDING.

## Recommended Smallest Next Milestone
`M5.13 — Contact Signal Validation` (QA-only, no gait edit): pick a contact signal that is stable under `0.5/1.0/1.5 px` — e.g. combine sole lowest point with a fixed foot reference (ankle/heel point) and/or require non-penetration plus low ground-relative foot velocity — then re-derive double-support/flight/slip. Only after that baseline is stable should a runtime gait change target the exact-60 FPS peak (`325.13 u/s`) or the fallback settle/clearance failures.

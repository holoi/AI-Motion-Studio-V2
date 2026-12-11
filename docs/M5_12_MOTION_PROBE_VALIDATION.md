# M5.12 Motion Probe Validation

## Summary
M5.12 rebuilt the human-walk probe sampling on an exact 60 FPS grid, re-derived root velocity/acceleration/jerk from full-precision timestamps, verified a rest-pose ground reference, measured per-foot contact state and slip, ran the required tolerance sensitivity, and produced a live preview. No runtime motion code was changed.

Result: sampling and velocity are now trustworthy. Contact/double-support/flight/slip are **measured honestly but are not yet a stable baseline** because swing-foot clearance is comparable to the contact tolerance and the sole lowest point rolls during stance.

## 1. Why the previous sampling was wrong
The M5.10/M5.11 probes rounded the sample time to 2 decimals **before** calling `timeline.totalTime(t)`. For example, M5.11 `walk_right` begins:

```
0, 0.02, 0.03, 0.05, 0.07, 0.08, 0.10, 0.12, ...
dt:   0.02, 0.01, 0.02, 0.02, 0.01, 0.02, 0.02, ...
```

`docs/qa/m5-11/runtime-motion-probe.json` contains 122 frames with 81 intervals of `0.02 s` and 40 of `0.01 s`. That is not a 60 FPS grid. The velocity formula then divided by the rounded/uneven `dt`, so both the sample state and the divisor were approximate. M5.11 reported `peak 324.0 u/s at t=0.45 (dt=0.02)`; the adjacent `t=0.43 (dt=0.01)` sample was off-grid.

## 2. Which M5.11 numbers are historical only
Treat as **historical / not exact-baseline**:
- Peak/P95/RMS/mean velocity derived from rounded `dt`.
- Peak acceleration and jerk (also derived from that `dt`).
- Any contact/double-support duration derived from the same rounded frame times.
- The `319.0 u/s` M5.9 figure (30 FPS, different sampling) is **not** a mandatory PASS target.

Still usable as **directional/historical** because they are direct geometry comparisons on the same fixture:
- Near-foot settle drift (sub-pixel in M5.10/M5.11).
- Far-foot clearance.
- Endpoint checks.
- The qualitative conclusion that M5.11 reduced peak speed relative to M5.10.

M5.12 is the new sampling baseline.

## 3. Sampling fix and verification
Probe: `docs/qa/m5-12/runtime-motion-probe.html`.

Rules implemented:
- `t = frameIndex / 60`, passed **unrounded** to `timeline.totalTime(t, false)`.
- Each sample stores `frameIndex` and full-precision `time_s`.
- Duration is sampled on the 60 FPS grid; the true endpoint is added as a **separate** sample with `isEndpoint: true`.
- Endpoint interval is excluded from peak velocity statistics and reported on its own.
- Grid time is generated directly from the frame index, not by `t += step`.

Verification (`docs/qa/m5-12/sampling-validation.json`):

| Run | Duration (s) | Grid frames | Samples | `dt_min` / `dt_median` / `dt_max` (s) | Duplicate timestamps | Off-step intervals | Uniform |
|---|---:|---:|---:|---|---:|---:|---|
| `walk_right` | 2.02 | 122 | 123 | 0.016666666667 / same / same | 0 | 0 | yes |
| `walk_left` | 2.02 | 122 | 123 | 0.016666666667 / same / same | 0 | 0 | yes |
| `walk_idle` | 4.22 | 254 | 255 | 0.016666666667 / same / same | 0 | 0 | yes |
| `walk_turn_idle` | 5.62 | 338 | 339 | 0.016666666667 / same / same | 0 | 0 | yes |
| `walk_short` | 1.02 | 62 | 63 | 0.016666666667 / same / same | 0 | 0 | yes |
| `walk_cross_side` | 1.97 | 119 | 120 | 0.016666666667 / same / same | 0 | 0 | yes |

`all_uniform_60fps = true`; duplicate timestamps total `0`; off-step intervals total `0`.

## 4. Velocity method
For grid samples `i-1 → i`:

```
dt = t[i] - t[i-1]
dx = x[i] - x[i-1]
v  = dx / dt
```

Acceleration and jerk are finite differences of `v` and `a` on the same grid. No smoothing was applied; the raw profile is stored in `runtime-motion-metrics.json`. The endpoint-only interval is excluded and labelled.

### Both directions (and other fixtures)
| Run | Peak abs v (u/s) | Peak t (s) | Frame | Peak dx (u) | P95 (u/s) | RMS (u/s) | Mean (u/s) | Peak abs acc (u/s²) | Peak abs jerk (u/s³) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `walk_right` | 325.130 | 0.45 | 27 | +5.418832 | 229.708 | 108.961 | 69.500 | 11770.632 | 729707.4 |
| `walk_left` | 325.130 | 0.45 | 27 | −5.418832 | 229.708 | 108.961 | 69.500 | 11770.632 | 729707.4 |
| `walk_idle` | 326.071 | 1.55 | 93 | +5.434511 | 152.212 | 66.689 | 28.496 | 12579.401 | 804487.2 |
| `walk_turn_idle` | 326.071 | 1.55 | 93 | +5.434511 | 140.963 | 57.783 | 21.393 | 12579.401 | 804487.2 |
| `walk_short` | 87.245 | 0.367 | 22 | +1.454085 | 86.416 | 51.918 | 39.344 | 379.595 | 22775.7 |
| `walk_cross_side` | 353.915 | 0.45 | 27 | +5.898580 | 243.599 | 91.723 | 50.847 | 15010.855 | 976464.1 |

Endpoint interval (excluded): `dt=0.003333333333 s`, `dx≈0`, `v≈0.0045 u/s` for both pure walks.

Comparison, stated carefully:
- M5.11 peak (rounded dt): 324.0 u/s; M5.12 exact grid: **325.13 u/s**. The two are close, but only M5.12 uses a true `1/60 s` divisor.
- M5.9 `319.0 u/s` is 30 FPS and is not a mandatory target.
- `walk_cross_side` (fallback) is the fastest at **353.91 u/s**, faster than the normal direction walks.

## 5. Ground reference and contact classification
Ground source: average of left/right sole lowest-y at neutral rest pose, captured before and after each run. It is **not** `max(all soleY)`.

| Property | Value |
|---|---|
| Ground `y` (all runs) | 312.3404 |
| Rest left / right sole `y` | 312.3404 / 312.3404 |
| Before-vs-after stability span | 0.0 px |
| Stable / flat | true / true |

Classification per foot, per frame:
```
delta = sole_y - ground
penetrating if delta >  tolerance
contact     if delta >= -tolerance
airborne    otherwise
```
Support = contact or penetrating. This distinguishes contact from penetration and uses real timestamps for all durations.

## 6. Double-support / single-support / flight
Full-clip durations at tolerance `1.0 px`:

| Run | Total (s) | Double (s) | L single (s) | R single (s) | Flight (s) | Double ratio | Sum matches total |
|---|---:|---:|---:|---:|---:|---:|---|
| `walk_right` | 2.02 | 1.303 | 0.450 | 0.267 | 0.000 | 64.5% | yes |
| `walk_left` | 2.02 | 1.270 | 0.300 | 0.450 | 0.000 | 62.9% | yes |
| `walk_idle` | 4.22 | 3.737 | 0.350 | 0.133 | 0.000 | 88.5%* | yes |
| `walk_turn_idle` | 5.62 | 5.137 | 0.350 | 0.133 | 0.000 | 91.4%* | yes |
| `walk_short` | 1.02 | 0.303 | 0.067 | 0.083 | 0.567 | 29.7% | yes |
| `walk_cross_side` | 1.97 | 1.703 | 0.133 | 0.133 | 0.000 | 86.5% | yes |

`*` Transition clips include idle phases where both feet are planted, so the full-clip ratio is not a gait-cycle ratio.

## 7. Tolerance sensitivity — the key negative finding
Required tolerances: `0.5`, `1.0`, `1.5 px`.

| Run | Double @0.5 | Double @1.0 | Double @1.5 | Span | Stable? |
|---|---:|---:|---:|---:|---|
| `walk_right` | 0.920 | 1.303 | 1.637 | 0.717 s (55.0% of 1.0 value) | **NO** |
| `walk_left` | 0.703 | 1.270 | 1.437 | 0.733 s (57.7%) | **NO** |
| `walk_idle` | 3.237 | 3.737 | 3.853 | 0.617 s | **NO** |
| `walk_turn_idle` | 4.637 | 5.137 | 5.253 | 0.617 s | **NO** |
| `walk_short` | 0.303 | 0.303 | 0.320 | 0.017 s | yes |
| `walk_cross_side` | 1.370 | 1.703 | 1.770 | 0.400 s | **NO** |

Flight is also tolerance-driven: at `0.5 px`, `walk_left` shows `0.300 s` of flight and `walk_short` `0.650 s`; at `1.0 px`, `walk_short` shows `0.567 s`; at `1.5 px`, `walk_short` shows `0.433 s`.

### Root cause (measured, not assumed)
`contact-metrics.json` now records swing clearance and how many frames sit inside each band:

- `walk_right` L: max lift 4.171 px, but **93/123** frames within `0.5 px`, **107/123** within `1.0 px`, **116/123** within `1.5 px` of ground.
- `walk_right` R: **87/123** / **96/123** / **107/123** within the same bands.
- `walk_left` L: **61/123** / **96/123** / **102/123**; R: **88/123** / **105/123** / **109/123**.

The foot is near the floor for most frames, and the lowest sole point rolls heel-to-toe while the foot group translates. Therefore a ground band of a few pixels cannot reliably label stance vs swing. This is why `CONTACT_METRICS_STATUS` is PARTIAL and the double-support/flight/slip numbers are **not** promoted to a stable baseline.

## 8. Foot slip per foot
Slip is measured for each foot independently over every interval where that foot is support (contact or penetrating), using real timestamp spans. Both feet are measured during double support.

At tolerance `1.0 px`:

| Run | Foot | Contact (s) | Mean abs dx (px) | P95 (px) | Max (px) | Total abs drift (px) | Steps >2 px |
|---|---|---:|---:|---:|---:|---:|---:|
| `walk_right` | L | 1.753 | 1.001 | 3.974 | 7.602 | 80.448 | 20 |
| `walk_right` | R | 1.570 | 0.841 | 5.026 | 8.318 | 58.563 | 11 |
| `walk_left` | L | 1.570 | 0.666 | 2.353 | 6.719 | 45.543 | 6 |
| `walk_left` | R | 1.720 | 0.875 | 3.359 | 5.111 | 48.694 | 16 |
| `walk_short` | L | 0.370 | 0.067 | 0.313 | 0.925 | 1.541 | 0 |
| `walk_short` | R | 0.387 | 0.146 | 0.926 | 1.502 | 3.511 | 0 |
| `walk_cross_side` | L | 1.837 | 0.983 | 3.859 | 6.484 | 47.646 | 20 |
| `walk_cross_side` | R | 1.837 | 0.845 | 3.391 | 6.720 | 52.147 | 12 |

Tolerance effect, `walk_right`:
- L mean `0.712 → 1.001 → 1.126 px` and max `7.195 → 7.602 → 9.238 px` at `0.5 / 1.0 / 1.5`.
- R mean `0.712 → 0.841 → 0.913 px`; max `7.593 → 8.318 → 8.318 px`.

These large values are **not** a clean "planted foot slid 80 px" claim. They include the swing foot skimming the floor (misclassified as support) and heel-to-toe roll. The robust, unambiguous measurements are the settle-window near drift and far clearance below.

## 9. Settle, far clearance, seam
| Run | Near drift (px) | <1 px | Far clearance (px) | >1 px | Seam at (s) | Root dx | Max sole dx | Max sole dy |
|---|---:|---|---:|---|---:|---:|---:|---:|
| `walk_right` | 0.0000 | PASS | 2.5724 | PASS | 1.533 | −0.000096 | 0.0127 | 0.0018 |
| `walk_left` | 0.0000 | PASS | 2.4535 | PASS | 1.533 | +0.000096 | 0.2804 | 0.0007 |
| `walk_idle` | 0.0000 | PASS | 2.5724 | PASS | 2.633 | −0.000096 | 0.0126 | 0.0018 |
| `walk_turn_idle` | 0.0000 | PASS | 2.5724 | PASS | 2.633 | −0.000096 | 0.0126 | 0.0018 |
| `walk_short` | 7.2739 | **FAIL** | 1.9148 | PASS | 0.533 | +1.093262 | 0.6978 | 0.0539 |
| `walk_cross_side` | 5.2102 | **FAIL** | 0.0000 | **FAIL** | 1.483 | 0.000000 | 1.2041 | 0.1276 |

Interpretation:
- Core direction walks and both transitions keep near-foot drift under 1 px and far clearance over 1 px, with a continuous seam (sub-pixel).
- The short-walk fallback does not lock the near foot at settle (7.27 px) but does lift the far foot (1.91 px).
- The cross-side fallback fails both (5.21 px near drift, 0.0 px far clearance) and ends with `huong=-1`. Both are pre-existing fallback behavior, recorded as motion-quality issues, not fixed here.

## 10. Endpoints, final pose, heading, console
| Run | Expected x | Actual x | Final legs | Final heading |
|---|---:|---:|---|---:|
| `walk_right` | 140 | 140 | 0,0,0,0 | 0 |
| `walk_left` | −140 | −140 | 0,0,0,0 | 0 |
| `walk_idle` | 120 | 120 | 0,0,0,0 | 0 |
| `walk_turn_idle` | 120 | 120 | 0,0,0,0 | 0 |
| `walk_short` | 40 | 40 | 0,0,0,0 | 0 |
| `walk_cross_side` | 100 | 100 | 0,0,0,0 | −1 |

Probe: `ok=true`, `errors=[]`, `consoleFatal=[]`. Preview: SVG present, no runtime error, no fatal console lines.

## 11. Preview (human review only)
- `docs/qa/m5-12/preview.html` — live runtime player: Play / Pause / Restart, `walk_right` / `walk_left`, loop, scrubber, frame step, key poses `0.00 / 0.14 / 0.45 / 0.90 / 1.52 / 2.02 s`. JSON/metrics are kept in separate files and only linked behind an "Evidence" toggle.
- `docs/qa/m5-12/key-poses.html` — static contact sheet of the same poses.
- Captures: `preview-right-{start,peak,mid,settle,end}.png`, `preview-left-peak.png`, manifest `preview-capture.json`.
- These are **still images plus a live HTML player**, not an MP4/video. No video preview is claimed.
- This agent cannot view images, so visual quality is not judged here.

## 12. Commands, timeouts, exit
| Command | Timeout | Exit / result |
|---|---:|---|
| `git rev-parse HEAD; git status --short; git diff --stat` | 30 s | 0 |
| `python tools/m512_probe_runner.py --page docs/qa/m5-12/runtime-motion-probe.html --out docs/qa/m5-12 --port 8320` | 180 s | 0; `ok=true`, screenshot 20,973 B |
| `python tools/m512_validate_probe.py` | 120 s | 0 (run twice: initial + after adding clearance/slip-sensitivity) |
| `python tools/m512_preview_capture.py` | 300 s | 0 (run twice: manifest fix) |
| read-only `python -c ...` JSON inspections | 30 s each | 0 |
| `Get-FileHash ...` protection check | 60 s | 0 |

Internal probe runner budgets: JSON `--timeout 90 s`, screenshot `--screenshot-timeout 25 s`, Chrome `--virtual-time-budget=24000`. Preview capture used `--virtual-time-budget=6000` per shot.

Owned server ports: probe `8320`, preview `8321`; both started and terminated by the milestone scripts. Servers `8312` and `8130` were not touched. Job `m4a053c819fcfa` was not touched.

## 13. Files added / changed
Added:
- `docs/qa/m5-12/runtime-motion-probe.html`
- `docs/qa/m5-12/runtime-motion-probe.json`
- `docs/qa/m5-12/runtime-motion-probe.png`
- `docs/qa/m5-12/sampling-validation.json`
- `docs/qa/m5-12/runtime-motion-metrics.json`
- `docs/qa/m5-12/contact-metrics.json`
- `docs/qa/m5-12/preview.html`
- `docs/qa/m5-12/key-poses.html`
- `docs/qa/m5-12/preview-capture.json`
- `docs/qa/m5-12/preview-*.png` (6 files)
- `docs/M5_12_CURRENT_STATE.md`
- `docs/M5_12_MOTION_PROBE_VALIDATION.md`
- `tools/m512_probe_runner.py`
- `tools/m512_validate_probe.py`
- `tools/m512_preview_capture.py`

Changed:
- `docs/M5_CHATGPT_WEB_HANDOFF.md` (M5.12 section appended).

Not changed: `runtime/rig-svg.js`, character artwork, rig geometry, Director, API/schema, renderer, TTS/audio, storage/maintenance, old evidence.

## 14. Preservation / git
- HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`, branch `master`.
- No `reset`, `restore`, `clean`, `checkout`, commit, or push.
- Old evidence under `docs/qa/m5-9/`, `docs/qa/m5-10/`, `docs/qa/m5-11/` untouched.
- Protected hashes still match:
  - `characters/v2-records.js` = `D97E76CDEA29123F4F3EA64E786F27EE8BE9CF29A3C3A22D09558E0BE5C3075C`
  - `dist/character.iife.js` = `421E8E396A8BDBAA76E31EEB26A913A10E6C836373CE6D623F9742B69F5046D7`
  - `dist/character.slim.js` = `E504FA09543F06CDD2ECEF242518E8123F5DA1F3DFBC09651528EE1C86FEE05E`
- `runtime/rig-svg.js` current SHA256 = `30A451310F7E641AE85519B61B5EE7ED5256379B2B4ED8861D090F0CFB424FE2` (pre-existing M5.10/M5.11 working-tree state; untouched by M5.12).

## 15. Remaining limitations
- Contact state and per-foot slip are tolerance-driven; not yet a stable baseline.
- Transition double-support ratios include idle stance.
- Static preview images were not visually judged by this agent.
- Fallback paths (`walk_short`, `walk_cross_side`) still fail the near-settle / far-clearance goals.
- No MP4/video was produced.

## 16. Smallest next milestone
**M5.13 — Contact Signal Validation (QA-only).** Define and test a contact signal that stays stable across `0.5/1.0/1.5 px` (e.g. fixed foot reference point + non-penetration + low ground-relative foot velocity), then re-derive double-support/flight/slip. Keep `runtime/rig-svg.js` frozen until that baseline is stable. Afterwards, a separate runtime milestone can target the exact-grid peak (`325.13 u/s`) and the two fallback settle/clearance failures.

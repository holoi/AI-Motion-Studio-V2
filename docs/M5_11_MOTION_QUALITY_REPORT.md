# M5.11 Motion Quality Report — Human Walk Root Velocity & Double-Support Transition

## Summary
M5.11 reduced human walk root peak speed from M5.10's 344.5 u/s to 324.0 u/s (60fps, same probe/formula) while preserving M5.10 foot-lock settle behavior. The <=319.0 u/s M5.9 target was **not met**. Foot-contact metrics are mostly preserved; stride stance max abs dx regressed slightly above M5.10 baseline. Status is **PARTIAL**.

## Baseline and Comparability
- M5.9: `docs/qa/m5-9/runtime-motion-probe.json`, 30fps (dt median 0.03s), walk(4,140) peak 319.0 u/s at t=0.43, dx 9.57, dt 0.03.
- M5.10: `docs/qa/m5-10/runtime-motion-probe.json`, 60fps (dt median 0.02s), walk_right peak 344.5 u/s at t=0.45, dx 6.89, dt 0.02.
- M5.11: `docs/qa/m5-11/runtime-motion-probe.json`, 60fps, same fixture as M5.10 (`docs/qa/m5-11/runtime-motion-probe.html` copied from M5.10), same analyzer methodology extended with velocity/accel/jerk and contact-state.
- Velocity compared as units/s (dx/dt). Sampling rate differs (30 vs 60fps); per-frame dx is not directly comparable.

## Commands Run
| Command | Timeout | Exit |
|---|---:|---:|
| `git status/diff/log` inspection | 120s | 0 |
| `node --check runtime/rig-svg.js` | 30s | 0 |
| `python tools/m59_motion_probe.py --page docs/qa/m5-11/_probe_quick.html --out docs/qa/m5-11 --port 8319` (quick E1) | 180s | 0 |
| `python tools/m59_motion_probe.py --page docs/qa/m5-11/runtime-motion-probe.html --out docs/qa/m5-11 --port 8319` (E2/E3 quick checks, multiple) | 180s | 0 |
| `python tools/m59_motion_probe.py --page docs/qa/m5-11/runtime-motion-probe.html --out docs/qa/m5-11 --port 8319` (final full) | 240s | 0 |
| `python tools/m511_analyze_probe.py` | 120s | 0 |

## Before/After Metrics

| Metric | M5.10 walk_right | M5.11 walk_right | M5.10 walk_left | M5.11 walk_left | Target / Note |
|---|---:|---:|---:|---:|---|
| Peak root speed (u/s) | 344.5 | 324.0 | 344.5 | 324.0 | <=319 if comparable: **MISS** |
| Peak time | 0.45 | 0.45 | 0.45 | 0.45 | same phase |
| P95 / RMS / mean | 231.0 / 109.3 / 69.7 | 226.0 / 107.82 / 69.72 | 231.0 / 109.3 / 69.7 | 226.0 / 107.82 / 69.72 | improved |
| Peak acc / jerk | n/a | 13100 / 1245000 | n/a | 13100 / 1245000 | reported; no M5.10 baseline |
| Near settle drift px | 0.01 | 0.01 | 0.01 | 0.01 | <1, near 0.01: **PASS** |
| Far clearance px | 3.16 | 3.14 | 3.08 | 3.13 | >1: **PASS** |
| Stride stance mean abs dx px | 0.699 | 0.674 | 0.537 | 0.434 | not worse: **PASS** |
| Stance max abs dx px | 8.19 | 8.49 | 3.67 | 4.17 | not worse: **REGRESS (+0.30/+0.50)** |
| Root final x | 140 | 140 | -140 | -140 | exact: **PASS** |
| Duration / frames | 2.02 / 122 | 2.02 / 122 | 2.02 / 122 | 2.02 / 122 | preserved |
| Seam root dx | 0.0 | 0.0 | 0.0 | 0.0 | no jump |
| Double-support frames/ratio | n/a | 53 / 0.4344 | n/a | 38 / 0.3115 | real contact-band |

## Transitions
| Case | Final x | huong | legs (L/R dui,ong) | near drift | far clear | root settle dx | peak/p95/rms |
|---|---:|---:|---|---:|---:|---:|---|
| idle->walk->idle | 120 | 0 | 0,0,0,0 | 0.01 | 3.21 | 7.73 | 324.0 / 146.0 / 65.93 |
| idle->walk->turn->idle | 120 | 0 | 0,0,0,0 | 0.01 | 3.21 | 7.73 | 324.0 / 137.0 / 57.13 |

Fallback short/cross-side walk not re-probed in this run; code path unchanged (`khoa && travel > RigSVG.SIDESTEP && sign(g)==chieu && ...` else falls back to old #khep). Risk: low.

## Double-Support / Contact
- Contact band 1.0px, ground = max soleY over run (M5.9/M5.10 method).
- walk_right: double 53, single 69, flight 0, ratio 0.4344.
- walk_left: double 38, single 51, flight 33, ratio 0.3115. Flight frames are a contact-band artifact risk; not visually confirmed.
- No synthetic double-support injected; all states from sole geometry.

## Root Cause & Fix
- **Cause**: M5.10 lock compresses stride travel by g~7.73px; recomputed #doBuoc on compressed travel changed kA, increasing peak to 344.5 u/s.
- **Fix tried (kept)**: use original-quang #doBuoc for buoc/kA/pose, scale x linearly by travel/quang. Keeps pose-x coupling through same b (safe for foot contact). Peak becomes ~344.5*(travel/quang)=~324.5, measured 324.0.
- **Fixes rejected**: generic steep-flat-steep time warp (regressed to 366.3); constant-velocity inv remap (broken on flat x segments, spiked to 461). Both reverted.
- **Why target missed**: with pose-x coupling preserved and fixed duration, peak scales with compressed travel. Reaching 319 needs ~7.4% reduction from 344.5 but only ~5.5% compression available without changing g/lock geometry or duration.

## Evidence
- `docs/qa/m5-11/runtime-motion-probe.html` — M5.10-equivalent fixture.
- `docs/qa/m5-11/runtime-motion-probe.json` — raw 60fps probe data.
- `docs/qa/m5-11/runtime-motion-metrics.json` — derived metrics, velocity profile, contact states.
- `docs/qa/m5-11/runtime-motion-probe.png` — headless probe screenshot (92205 bytes, not a motion-quality preview).
- `tools/m511_analyze_probe.py` — M5.11 analyzer.

## Protected Files / Data
- Unchanged hashes: `characters/v2-records.js` `D97E76CDEA29123F4F3EA64E786F27EE8BE9CF29A3C3A22D09558E0BE5C3075C`, `dist/character.iife.js` `421E8E396A8BDBAA76E31EEB26A913A10E6C836373CE6D623F9742B69F5046D7`, `dist/character.slim.js` `E504FA09543F06CDD2ECEF242518E8123F5DA1F3DFBC09651528EE1C86FEE05E`.
- M5.9/M5.10 evidence untouched. `tmp/` preserved. Job `m4a053c819fcfa` not touched. No servers 8312/8130 restarted.

## Status
- `TECHNICAL_STATUS`: **PARTIAL** — peak improved 344.5->324.0, target <=319 missed; stride max regressed slightly.
- `MOTION_METRICS_STATUS`: **PARTIAL** — foot-lock preserved, endpoint/seam/transitions pass, peak/stride-max miss targets.
- `MOTION_QUALITY_STATUS`: **UNVERIFIED** — no human visual review.
- `VISUAL_REVIEW_STATUS`: **PENDING**
- `USER_ACCEPTANCE_STATUS`: **PENDING**

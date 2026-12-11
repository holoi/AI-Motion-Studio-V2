# M5.14 Current State — Contact Validator Correctness & Material Anchors (QA-Only)

**RECOVERY-01 update (2026-12-04)**: 	ools/m514_validate_contact.py compiles and runs (exit 0). Output: docs/qa/m5-14/contact-validator-correction.json. Validator includes per-foot L/R classification, hysteresis, heel/mid/toe anchors, net+cumulative drift, interval-based duration/ratio. **All analyzed runs sensitivity.stable=False** across 0.5/1.0/1.5px tolerances; M5.14 remains **PARTIAL/UNSTABLE**, not a stable baseline. No runtime gait change.

## Scope
- Workspace: `D:\AI-Motion-Studio-V2`
- Branch/HEAD at start and end: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- This milestone is **QA-only**: no runtime motion code was changed, `runtime/rig-svg.js` was **not modified**.
- Prior evidence preserved: `docs/qa/m5-12/`, `docs/qa/m5-13/`, `docs/M5_12_CURRENT_STATE.md`, `docs/M5_12_MOTION_PROBE_VALIDATION.md`, `docs/M5_13_CURRENT_STATE.md`, `docs/M5_13_CONTACT_SIGNAL_VALIDATION.md`.

## Status (reconciled RECOVERY-04, 2026-12-04)
| Status | Value |
|---|---|
| `TECHNICAL_STATUS` | **PARTIAL** - validator implemented and runs (exit 0), but results unstable and anchors are geometric proxies |
| `CONTACT_SIGNAL_STATUS` | **PARTIAL/UNSTABLE** - all 6 analyzed runs `sensitivity.stable=False` across 0.5/1.0/1.5px |
| `PER_FOOT_CLASSIFICATION_STATUS` | **IMPLEMENTED / UNSTABLE** - per-foot L/R classification present in code; stability not proven |
| `ANCHOR_TRACKING_STATUS` | **IMPLEMENTED AS GEOMETRIC PROXY** - heel/mid/toe from foot rect edges/center; not anatomical/material landmark verified |
| `HYSTERESIS_STATUS` | **IMPLEMENTED** - `persist_enter/persist_exit` state machine present; sensitivity remains |
| `FOOT_SLIP_METRICS_STATUS` | **IMPLEMENTED** - net and cumulative absolute drift computed; interpretation still limited by anchor proxy/stability |
| `MOTION_QUALITY_STATUS` | **UNVERIFIED** |
| `VISUAL_REVIEW_STATUS` | **PENDING_USER** |
| `USER_ACCEPTANCE_STATUS` | **PENDING_USER** |

> RECOVERY-04 note: Original pre-reconcile file saved at `docs/qa/recovery-04-evidence-verification/pre-reconcile/M5_14_CURRENT_STATE.md`. Implementation presence does not equal PASS/stable.

## 1. Issues Identified from M5.13
The M5.13 contact signal was a good first attempt but has several limitations:

1. **Single-foot classification**: `state_durations()` used only left foot data (`sole_y(f, 'L')`).
2. **Hardcoded thresholds**: `vy_enter=50`, `vy_exit=30`, `persist_enter=3`, `persist_exit=3`, `tolerance=1.0` were hardcoded.
3. **No material anchors**: Foot slip used rect bottom edge, not heel/mid/toe anchors.
4. **Net drift only**: `total_abs_drift_px` computed net displacement, not cumulative absolute drift.
5. **No per-foot double-support**: Combined states not separated by foot.
6. **No hysteresis state machine**: Simple persistence, proper enter/exit thresholds not distinguished.

## 2. M5.14 Planned Fixes

### 2.1 Per-Foot Classification
- Contact state computed independently for left and right foot.
- Each frame classified as: `contact`, `airborne`, `penetrating`, `uncertain`.
- Ground clearance `delta_y = sole_y - ground_y` per foot.
- Vertical velocity `vy = dy/dt` per foot.
- Hysteresis: `persist_enter` frames to confirm enter, `persist_exit` frames to confirm exit.

### 2.2 Material Anchor Tracking
- Anchor points identified from foot rect geometry:
  - `heel`: left edge of rect for L foot, right edge for R foot
  - `mid`: center of rect (`(l+r)/2`)
  - `toe`: right edge of rect for L foot, left edge for R foot
- Anchor screen coordinates: `anchor_x(anchor_name, rect, foot)`, `anchor_y(anchor_name, rect, foot)`.
- Horizontal travel of anchor: `dx = anchor_x(cur) - anchor_x(prev)`.
- Handoff detection: `abs(dx) > 1.5 px` in one interval.

### 2.3 Fixed Foot Slip Metrics
- `net_displacement_px`: signed difference between first and last anchor position in contact interval.
- `cumulative_absolute_drift_px`: sum of `abs(dx)` across all intervals in contact.
- `max_dx_px`: maximum single-interval `abs(dx)`.
- `handoffs`: list of frames where `abs(dx) > 1.5 px`.

### 2.3 Fixed Duration & Ratio Calculations
- `frame_count`: number of frames in a state.
- `state_run_count`: number of consecutive-run segments in that state.
- `duration_s`: total time span of state runs (`end_s - start_s`).
- `ratio`: `duration_s / locomotion_window_duration`.
- Distinguish: `contact_ratio`, `airborne_ratio`, `penetrating_ratio`, `uncertain_ratio`.

### 2.4 Proper Double-Support / Flight
- Per-foot states: each foot independently classified.
- Combined states:
  - `double_support`: both feet `contact`.
  - `left_single_support`: only left foot `contact`.
  - `right_single_support`: only right foot `contact`.
  - `flight`: both feet `airborne`.
  - `penetrating`: either foot `penetrating`.
  - `uncertain`: either foot `uncertain`.
- Durations and ratios computed on `locomotion_window` only (not full clip including idle).
- T separation: full clip, pre-roll, locomotion, settle.

## 3. Expected M5.14 Output Improvements
| Metric | M5.13 | M5.14 (planned) |
|---|---|---|
| Per-foot contact % | N/A | 76-96% per foot |
| Foot slip | mean dx 0.002-0.51 px | net + cumulative absolute drift, anchor-based |
| Double-support | tolerance-dependent | per-foot combined, locomotion-window-only |
| Hysteresis | persist=3 frames | configurable enter/exit thresholds |
| Anchor tracking | none | heel/mid/toe screen coordinates |

## 4. Smallest Next Milestone
**M5.15 — Full Per-Foot Anchor & Hysteresis Validation (QA-only)**:
1. Verify heel/mid/toe anchor positions from SVG foot rect geometry.
2. Implement per-foot state machine with configurable `vy_enter`, `vy_exit`, `persist_enter`, `persist_exit`.
3. Compute foot slip using material anchors (net + cumulative absolute drift).
4. Derive double-support/flight from per-foot combined states on locomotion window.
5. Run tolerance/velocity/persistence sensitivity analysis.
6. If stable signal found, promote to baseline for M5.15+ runtime decisions.

## 5. Files in this milestone
- `tools/m514_validate_contact.py` (rewriting in progress)
- `docs/qa/m5-14/` (to be created)
- `docs/M5_14_CURRENT_STATE.md` (this file)
- `docs/M5_14_CONTACT_SIGNAL_VALIDATION.md` (to be created)

## 6. Preservation / Git
- HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`, branch `master`.
- No `reset`, `restore`, `clean`, `checkout`, commit, or push.
- Old evidence under `docs/qa/m5-12/`, `docs/qa/m5-13/` untouched.
- Protected hashes still match (SHA256 verified).

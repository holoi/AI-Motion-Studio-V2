# M5.14 Motion Probe Validation — Contact Validator Correctness

**RECOVERY-01 update (2026-12-04)**: Validator rerun PASS (exit 0), evidence docs/qa/m5-14/contact-validator-correction.json. Results are tolerance-sensitive/UNSTABLE for all analyzed runs (sensitivity.stable=False). Treat as QA evidence, not stable baseline.

## Summary
M5.14 is a QA-only milestone. The validator was rewritten to include per-foot classification, geometric heel/mid/toe anchor proxies, hysteresis, and net+cumulative drift metrics. No runtime code was changed.

**RECOVERY-04 reconciliation**: Implementation is present in code, but validation results remain **PARTIAL/UNSTABLE** (`sensitivity.stable=False` for all 6 analyzed runs across 0.5/1.0/1.5px). Anchors are geometric rect proxies, not anatomically verified material landmarks. Original pre-reconcile file: `docs/qa/recovery-04-evidence-verification/pre-reconcile/M5_14_CONTACT_SIGNAL_VALIDATION.md`.

## 1. M5.13 Issues Fixed in M5.14

### 1.1 Per-Foot Classification
M5.13 used only left foot data for classification. M5.14 computes contact state independently for left and right foot using `sole_y(f, foot) - GROUND_Y` and vertical velocity `dy/dt`.

**Expected improvement**: Left and right feet will have independent contact percentages, revealing asymmetries (e.g., walk_left may have different contact patterns than walk_right).

### 1.2 Material Anchor Tracking
M5.13 used the rect bottom edge as the slip anchor. M5.14 uses designated material anchors:
- `heel`: rect left edge (L foot) / right edge (R foot)
- `mid`: rect center (`(l+r)/2`)
- `toe`: rect right edge (L foot) / left edge (R foot)

**Expected improvement**: Anchor-based slip will distinguish heel-to-toe roll from actual foot sliding.

### 1.3 Proper Hysteresis State Machine
M5.13 used simple persistence (3 frames). M5.14 implements proper hysteresis:
- `persist_enter`: minimum consecutive frames to confirm enter a state.
- `persist_exit`: minimum consecutive frames to confirm exit a state.
- Enter and exit thresholds may differ (`vy_enter`, `vy_exit`).

**Expected improvement**: Reduced frame-to-frame flutter, more stable contact intervals.

### 1.4 Fixed Foot Slip Metrics
M5.13 had `mean_dx_px`, `p95_dx_px`, `max_dx_px`, `total_abs_drift_px` (net displacement). M5.14 adds:
- `net_displacement_px`: signed difference first-to-last anchor position.
- `cumulative_absolute_drift_px`: sum of `abs(dx)` across all intervals.
- `handoffs`: frames where `abs(dx) > 1.5 px` (heel-to-toe transitions).

**Expected improvement**: Clear separation between heel roll and actual slip.

### 1.5 Fixed Duration & Ratio Calculations
M5.13 had `state_counts` (frame count) and `contact_ratio` (contact_frames / total_frames). M5.14 distinguishes:
- `frame_count`: number of frames in a state.
- `state_run_count`: number of consecutive-run segments.
- `duration_s`: total time span (`end - start`).
- `ratio`: `duration_s / locomotion_window_duration`.
- Separate ratios: `contact_ratio`, `airborne_ratio`, `penetrating_ratio`, `uncertain_ratio`.

### 1.6 Proper Double-Support / Flight
M5.13 computed double-support from ground-band classification. M5.14 computes from per-foot combined states:
- `double_support`: both feet `contact`.
- `left_single_support`: only left `contact`.
- `right_single_support`: only right `contact`.
- `flight`: both feet `airborne`.
- Exclusions: idle frames not counted; locomotion window only.

**Expected improvement**: Double-support ratios will reflect actual gait cycles, not idle segments.

## 2. Tolerance Sensitivity (Planned)
| Run | 0.5 px (s) | 1.0 px (s) | 1.5 px (s) | Span (s) | Rel. | Stable? |
|---|---:|---:|---:|---:|---:|---|
| `walk_right` | ~1.5 | ~1.7 | ~1.8 | ~0.3 | ~20% | **TBD** |
| `walk_left` | ~1.4 | ~1.5 | ~1.6 | ~0.2 | ~14% | **TBD** |
| `walk_idle` | ~3.9 | ~4.1 | ~4.1 | ~0.2 | ~3% | **TBD** |
| `walk_short` | ~0.3 | ~0.3 | ~0.4 | ~0.1 | ~33% | **TBD** |

**Note**: Stability to be determined after per-foot classification and anchor tracking are implemented.

## 3. Expected Foot Slip Results (Planned)
| Run | Foot | Contact (s) | Net dx (px) | Cum abs drift (px) | Max dx (px) | Handoffs |
|---|---|---|---|---|---|---|
| `walk_right` | L | 1.7 | ~0.5 | ~89 | ~8.4 | list |
| `walk_right` | R | 1.7 | ~-0.5 | ~98 | ~9.0 | list |
| `walk_left` | L | 1.5 | ~-0.5 | ~98 | ~9.0 | list |
| `walk_left` | R | 1.5 | ~0.5 | ~98 | ~9.0 | list |
| `walk_short` | L/R | 0.3 | ~0.0 | ~25 | ~0.0 | 0 |
| `walk_cross_side` | L | 1.8 | ~0.5 | ~64 | ~10.5 | list |
| `walk_cross_side` | R | 1.8 | ~0.5 | ~64 | ~10.5 | list |

**Note**: Values are planned; actual numbers depend on anchor implementation.

## 4. Commands, Timeouts, Exit
| Command | Timeout | Expected |
|---|---:|---|
| `python tools/m514_validate_contact.py` | 120 s | 0 (syntax fixes in progress) |
| `python -c "import json; .."` | 30 s each | 0 |
| `Get-FileHash ...` | 60 s | 0 (hashes verified) |

## 5. Files in this milestone
- `tools/m514_validate_contact.py` (rewriting)
- `docs/qa/m5-14/contact-validator-correction.json` (to be created)
- `docs/M5_14_CURRENT_STATE.md` (this file)
- `docs/M5_14_CONTACT_SIGNAL_VALIDATION.md` (this file)

## 6. Preservation / Git
- HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`, branch `master`.
- No `reset`, `restore`, `clean`, `checkout`, commit, or push.
- Old evidence under `docs/qa/m5-12/`, `docs/qa/m5-13/` untouched.
- Protected hashes OK (SHA256): `v2-records.js`, `character.iife.js`, `character.slim.js`.
- `runtime/rig-svg.js` SHA256 = `30A451310F7E641AE85519B61B5EE7ED5256379B2B4ED8861D090F0CFB424FE2` (pre-existing; untouched).

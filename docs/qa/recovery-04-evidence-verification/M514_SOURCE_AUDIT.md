# M5.14 SOURCE AUDIT — RECOVERY-04

- Date: 2026-12-04
- Scope: Read-only audit of `tools/m514_validate_contact.py` and `docs/qa/m5-14/contact-validator-correction.json`. No validator/source changes.

## Implementation checks (code evidence)
| Check | Finding | Code reference | Validation status |
|---|---|---|---|
| Per-foot classification | YES, independent. `per_foot_analysis` called per foot; `raw_states` computes `sole_y(f, foot)-GROUND_Y` and `vertical_velocity` per foot. | `per_foot_analysis`, `raw_states`, `foot_keys`, `sole_y` | Implemented; stability NOT proven |
| Hysteresis | YES, per-foot via separate `apply_hysteresis(raw,cfg)` calls on each foot's raw states. Uses `persist_enter`/`persist_exit`; initial state first run >=enter_n else uncertain. | `apply_hysteresis`, defaults `persist_enter=3,persist_exit=3` | Implemented; parameter sensitivity exists |
| Anchors heel/mid/toe | YES as geometric proxies from foot rect. `anchor_x`: heel=`l`, toe=`r`, mid=(l+r)/2. Comment: "geometric material anchor on foot rectangle; documented as proxy." | `anchor_x`, `rect`, `foot_keys` | Proxy, not anatomical/material landmark verification |
| Contact intervals joined through gaps? | No merge across different-state runs; `collapse_runs` collapses consecutive same-state frames only. Hysteresis may delay transitions but does not merge non-adjacent contact runs. | `collapse_runs`, `apply_hysteresis` | Implemented |
| Net drift vs cumulative drift | YES. `net_displacement_px = xs[-1]-xs[0]`; `cumulative_abs_drift_px = sum(abs(dxs))`. Also mean/p95/max abs dx. | `slip_for_intervals` | Implemented |
| Double/single/flight classification | YES. `support_metrics` accumulates dt between consecutive window frames: both contact=double, one contact=single, both airborne=flight, else other. | `support_metrics` | Implemented |
| Tolerance sensitivity | YES. JSON has `tol_0.5/tol_1.0/tol_1.5` per run; `sensitivity.stable` false. | JSON `runs.*.sensitivity`, `tolerances_px=[0.5,1.0,1.5]` | Implemented; all runs unstable |

## Raw JSON cross-check (6 runs)
| Run | sensitivity.stable | L contact span_s | R contact span_s | double_support_ratio_span |
|---|---:|---:|---:|---:|
| walk_right | False | 0.4833333333333334 | 0.41666666666666674 | 0.36363636363636354 |
| walk_left | False | 0.8166666666666667 | 0.4500000000000002 | 0.37190082644628103 |
| walk_idle | False | 0.41666666666666696 | 0.5166666666666666 | 0.15810276679841895 |
| walk_turn_idle | False | 0.41666666666666785 | 0.5166666666666666 | 0.11869436201780426 |
| walk_short | False | 0.15000000000000002 | 0.11666666666666664 | 0.0 |
| walk_cross_side | False | 0.41666666666666696 | 0.3666666666666665 | 0.24576271186440668 |

## Conclusion
- `TECHNICAL_STATUS`: **PARTIAL** (validator runs, implementation present; anchors are geometric proxies; stability not achieved).
- `CONTACT_SIGNAL_STATUS`: **PARTIAL/UNSTABLE** (all 6 runs `sensitivity.stable=False`).
- `MOTION_QUALITY_STATUS`: **UNVERIFIED**.
- `VISUAL_REVIEW_STATUS`: **PENDING_USER**.
- `USER_ACCEPTANCE_STATUS`: **PENDING_USER**.

Validator exit 0 / runtime success does **not** equal contact signal correctness or motion quality.

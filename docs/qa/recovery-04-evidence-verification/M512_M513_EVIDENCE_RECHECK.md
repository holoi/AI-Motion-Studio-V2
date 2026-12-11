# M5.12 / M5.13 EVIDENCE RECHECK — RECOVERY-04

- Date: 2026-12-04
- Method: Read existing JSON/docs only. No full probe rerun.

## M5.12 Sampling
Source: `docs/qa/m5-12/sampling-validation.json`, `runtime-motion-probe.json` (not re-run).

| Run | grid_frames | dt min/med/max | duplicates | off_step | endpoint_added | last_endpoint_only_interval_s | uniform_60fps(grid) |
|---|---:|---:|---:|---:|---:|---:|---:|
| walk_right | 122 | 0.016666666667/0.016666666667/0.016666666667 | 0 | 0 | True | 0.003333333333 | True |
| walk_left | 122 | 0.016666666667/0.016666666667/0.016666666667 | 0 | 0 | True | 0.003333333333 | True |
| walk_idle | 254 | 0.016666666667/0.016666666667/0.016666666667 | 0 | 0 | True | 0.003333333333 | True |
| walk_turn_idle | 338 | 0.016666666667/0.016666666667/0.016666666667 | 0 | 0 | True | 0.003333333333 | True |
| walk_short | 62 | 0.016666666667/0.016666666667/0.016666666667 | 0 | 0 | True | 0.003333333333 | True |
| walk_cross_side | 119 | 0.016666666667/0.016666666667/0.016666666667 | 0 | 0 | True | 0.003333333333 | True |

**Interpretation**: Grid samples are uniform at 60 FPS with 0 duplicates/off-step. Each run has an endpoint-added sample; `last_endpoint_only_interval_s` is 0.003333333333s (not 1/60). Therefore: "60 FPS grid sampling PASS; final endpoint is a supplemental sample with non-grid interval" - do not claim every interval is 1/60s.

- `SAMPLING_STATUS`: **PASS (grid)** with endpoint caveat.
- `CONTACT_STATUS`: **PARTIAL** (per prior M5.12/M5.13 evidence).
- `MOTION_QUALITY_STATUS`: **UNVERIFIED**.
- `VISUAL_REVIEW_STATUS`: **PENDING_USER**.

## M5.13
Source: `docs/qa/m5-13/contact-signal-validation.json`, `docs/M5_13_CURRENT_STATE.md`.

- Validator compiled/ran exit 0 in RECOVERY-01 (evidence in recovery-01 report). Not rerun here.
- M5.13 identified tolerance sensitivity and validator limitations; M5.14 attempted QA-only correction.
- Exit code 0 proves script executed; it does **not** prove contact signal correctness, motion quality, or user acceptance.
- `CONTACT_SIGNAL_STATUS`: **PARTIAL** (tolerance-sensitive).
- `MOTION_QUALITY_STATUS`: **UNVERIFIED**.
- `VISUAL_REVIEW_STATUS`: **PENDING_USER**.

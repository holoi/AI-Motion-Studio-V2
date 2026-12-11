# M5.9 — Character Motion & Animation Quality Report

## 1. Current state before changes

- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`; branch `master`; staged changes empty at start.
- Existing worktree changes and all previous QA/production artifacts were preserved.
- Runtime architecture: `runtime/index.js` action/sequence scheduler; `runtime/rig-svg.js` humanoid rig, walk, expressions; `runtime/rig-thu.js` native animal rig; `runtime/rig-anthro.js` geometry-only anthropomorphic profile over `RigSVG`.
- Existing anthropomorphic fixture `v2/scenes/m4_m5_pm58anthroqa_s1/` was reused; no new character, voice, audio, or scene was created.
- Protected files were not edited: `characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js` retain their pre-M5.9 SHA-256 values.

## 2. Identified issues and evidence

### Foot contact / old FK-only claim

The old claim that walk has only FK leg angles while root moves is **not true of the current source**. `runtime/rig-svg.js`:

- `#tuTheDi` (around line 2689) computes phase-based leg pose and sole height;
- `#bangDi` (around line 2744) builds a stance-foot displacement table;
- `#di` (around line 2771) writes root `x` from that table while stepping.

Real-browser probe of human `walk(4, 140)`:

- root moved `0 → 140`;
- 60 frames over `1.97 s`;
- stance contact-point mean absolute movement `0.903 px`;
- most stance samples below ~2 px; isolated `12.71 px` samples are consistent with heel→toe contact transfer, not a sustained body/foot slide;
- no empty foot or head DOM elements; no fatal console errors.

**Conclusion:** the old stride foot-drift defect is not reproducible in the current runtime. It should not be “fixed” again without a new failing measurement.

### Remaining motion issues

| Severity | Evidence | Cause |
|---|---|---|
| P2 | Human walk root step peak `9.57` view units/frame at 30 fps (mean ≈1.4); transition probe `16.28` units/frame at 20 fps; head step peak `6.365 px` / `10.755 px` | Root displacement follows the stance-foot table, producing strong acceleration/deceleration around step and contact transitions |
| P2 | Planted sole moves `4.93 px` during the final human idle/settle interval while root is fixed at `140` | `#khep` returns both legs to neutral after the final stride while the destination root is held |
| P3 | Anthropomorphic verified actions: `idle`, `march`, `wave`, `speak`, `sitDown`, `standUp`; no `walk` | Capability contract gap; probe correctly used `march`, root remained at `0` with `0.0 px` contact drift |
| P3 | Happy/sad expression states distinct; 59 sampled states; largest face-channel step `1.51` | Expression is present and transitions; visual quality/proportion still needs human review |

## 3. Root causes

1. **Root velocity:** the contact-preserving displacement table is correct for foot plant but has no double-support velocity blend. Altering root `x` with a generic ease would increase foot drift, so no unsafe patch was applied.
2. **Settle slide:** `walk` holds its final destination `x` while `#khep` changes both leg angles to the neutral pose. The sole therefore moves under a fixed root during the settle.
3. **Anthropomorphic locomotion:** `walk` is intentionally not in the verified anthro action set; `march` is the current verified locomotion action.
4. **Expression:** no defect was proven. The maximum sampled face step occurs during the intended expression entry, not as an isolated teleport.

## 4. Files changed

Added (no protected or existing production runtime file was modified):

- `docs/M5_9_CURRENT_STATE.md`
- `docs/M5_9_MOTION_QUALITY_REPORT.md`
- `docs/qa/m5-9/runtime-motion-probe.html`
- `docs/qa/m5-9/runtime-motion-probe.json`
- `docs/qa/m5-9/runtime-motion-probe.png`
- `docs/qa/m5-9/runtime-motion-metrics.json`
- `docs/qa/m5-9/runtime-motion-transitions.json`
- `tools/m59_motion_probe.py`
- `tools/m59_analyze_probe.py`

No changes to `runtime/`, Director JSON, renderer, TTS/audio, Storage Manager, Maintenance 04.1.1, job `m4a053c819fcfa`, `workspace/tmp`, archives, or existing videos.

## 5. Implementation approach and why no runtime patch was applied

Phase A showed the highest-severity historical issue — missing world-space foot contact — is already addressed by the current stance-foot table. A runtime change based only on the remaining P2 observations would risk either:

- reintroducing stride foot drift by easing root `x` independently of contact; or
- changing the walk pose contract without enough time to validate every action that uses `#khep`.

The safe, minimal deliverable was therefore a repeatable real-runtime probe plus measured evidence. The recommended next change is a walk-specific foot-lock/settle step, not a renderer or animation-engine rewrite.

## 6. Tests run, duration and results

| Check | Command / scope | Result |
|---|---|---|
| Source and Git inspection | targeted reads/grep of `runtime/*`, docs, existing fixtures | completed within 30 s; HEAD/staged state preserved |
| Real-Chrome probe | `python tools/m59_motion_probe.py` (owned server `8317`, disposable profile) | `ok=true`; no errors; no fatal console errors; screenshot `107,750` bytes |
| Human walk | `walk(4, 140)` | 60 frames / `1.97 s`; root `0 → 140`; contact mean `0.903 px` |
| Animal walk | native `dog`, `walk(4, 120)` | 39 frames / `1.90 s`; root `0 → 120`; head follows root; no empty head frames |
| Anthropomorphic | `qa_anthro_capybara`, `march(6)` | 81 frames / `2.67 s`; root `0`; contact drift `0.0 px` |
| Expression | idle → happy → sad → idle | 176 frames / `5.83 s`; 59 distinct states; no fatal errors |
| Transition | human idle → walk → turn → idle | 112 frames / `5.55 s`; no empty head frames; turn state reached `huong≈0.6`; no action-boundary teleport detected |
| Derived metrics | `python tools/m59_analyze_probe.py` | JSON written successfully |

Final probe run timestamp: `2026-12-02 19:07:06`. No full regression, no full render, no uncontrolled background process.

## 7. Preview video and contact sheet

- **No preview video was rendered.** The remaining time was used to verify the real runtime and avoid an uncontrolled render or overwriting an existing video.
- **No new contact sheet was produced.** The raw browser screenshot `docs/qa/m5-9/runtime-motion-probe.png` is available as visual evidence.
- Existing videos, including `v2/output/m5-8-2-anthropomorphic-dialogue.mp4`, were not modified.

## 8. Remaining limitations

- Human walk has P2 root-speed variation at step/contact transitions.
- Human walk has a P2 `4.93 px` planted-foot slide during the final settle.
- Anthropomorphic locomotion is still `march`; `walk` is not verified.
- Mouth sync, listener reaction, and fine facial deformation were not revalidated in this milestone.
- No user visual review or acceptance has occurred.
- `MOTION_QUALITY_STATUS` is `PARTIAL`, not PASS.

## 9. Recommended next milestone work

1. Add a walk-specific final settle/foot-lock; require planted-sole drift `<1 px` through the stop.
2. Blend root x velocity through double-support instead of changing the contact table naively.
3. Decide and review whether anthropomorphic locomotion should expose `walk` as a verified action.
4. Add the probe metrics to a small targeted regression check.
5. Perform a real visual review of human walk, anthro march, facial expressions, and action transitions before any `VISUAL_REVIEW_STATUS=PASS` claim.

## Status

- `TECHNICAL_STATUS=PASS` — probe and runtime loading succeeded; source/architecture preserved.
- `MOTION_QUALITY_STATUS=PARTIAL` — stride contact is measured and stable; residual speed/settle issues remain.
- `VISUAL_REVIEW_STATUS=PENDING` — no user-visible confirmation.
- `USER_ACCEPTANCE_STATUS=PENDING` — no user acceptance.

---

## M5.10 follow-up (added later)

The M5.9 `4.93 px` figure measured only the yaw half of the settle. The full old planted-sole travel was `16.56 px` (`11.63 px` from returning the legs to neutral + `4.93 px` from returning `huong` to front). M5.10 added a walk-specific near-foot lock and far-foot step; the near planted sole now drifts `0.01 px` and the stride stance mean is `0.699 / 0.537 px` (M5.9 `0.903 px`). Root velocity/double-support remains M5.11 work. See `docs/M5_10_MOTION_QUALITY_REPORT.md`.

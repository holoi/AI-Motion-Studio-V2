# M5.9 — Current State (Phase A)

## Baseline and scope

- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`; branch: `master`.
- M5.9 started `2026-12-02 18:53:53`; deadline `19:13:53`.
- Existing worktree changes, M04.1.1 evidence, `workspace/tmp`, archives, voice models and all output videos were left untouched.
- Runtime architecture inspected: `runtime/index.js`, `runtime/rig-svg.js`, `runtime/rig-thu.js`, `runtime/rig-anthro.js`; existing fixture `v2/scenes/m4_m5_pm58anthroqa_s1/`.
- QA used the existing built-in `vet` human, native `dog` pet, and `qa_anthro_capybara`. No character records or assets were created or overwritten.

## Method

A real-Chrome probe loaded the runtime through an owned server on port `8317` with a disposable Chrome profile. It sampled DOM geometry and state at 20–30 fps from:

- human: `walk(4, 140)`;
- animal: `walk(4, 120)` using the existing native dog rig;
- anthropomorphic: `march(6)`;
- expression: idle → happy → sad → idle;
- transition: human idle → walk → turn → idle.

Evidence:

- `docs/qa/m5-9/runtime-motion-probe.json` — raw sampled frames.
- `docs/qa/m5-9/runtime-motion-metrics.json` — derived walk/contact/expression metrics.
- `docs/qa/m5-9/runtime-motion-transitions.json` — transition and animal metrics.
- `docs/qa/m5-9/runtime-motion-probe.png` — probe screenshot.
- `tools/m59_motion_probe.py` and `tools/m59_analyze_probe.py` — repeatable runners.

Probe result: `ok=true`, no empty foot/head elements, no fatal console errors.

## Findings, severity and evidence

### P1 — Old “FK-only walk / no world-space foot contact” claim is not reproducible

Source inspection shows the current walk is not FK-only:

- `runtime/rig-svg.js` `#tuTheDi` computes phase-based leg angles and the lowest sole height.
- `#bangDi` builds a stance-foot displacement table; `#di` writes root `x` from that table.
- The walk comment explicitly says the root is offset so the stance foot does not slide.

Measured human walk: root moved `0 → 140`; during stance intervals most contact-point changes were below ~2 px. Stance samples: mean absolute change `0.903 px`, with isolated `12.71 px` samples caused by heel→toe contact-point transfer, not a uniform body/foot slide. This is materially different from the old “root moves while feet are pure FK” failure.

**Severity: resolved in stride phase / residual P2.** Do not re-apply the old fix blindly.

### P2 — Root speed varies sharply during the first/last walking phase

Human walk sampled at 30 fps: root peak step `9.57` view units per frame, versus a mean near `1.4`; at the walk/turn transition sampled at 20 fps the peak was `16.28` units per frame. Head step peak was `6.365 px` in the walk and `10.755 px` in the transition.

Cause: root displacement follows the stance-foot table rather than a constant-speed curve. This preserves contact, but the body accelerates and decelerates strongly at step/contact transitions. There is no teleport or empty geometry, but this can read as a lurch in a short clip.

**Severity: P2.** A safe fix needs a smooth double-support/velocity blend; blindly easing root `x` would reintroduce foot drift and was not applied in the remaining budget.

### P2 — Small foot settlement slide after walking stops

At the end of human walk, root `x` is fixed at `140` while the planted sole moved about `4.93 px` over the final idle/settle interval. This is a real residual slide, smaller than the old failure but potentially visible.

Cause: `#khep` returns both legs to the neutral pose after the final stride while root `x` is intentionally held at the destination. The leg-angle change moves the sole under a fixed root.

**Severity: P2.** Fixing it requires a walk-specific final step/foot-lock or a settle step, which is larger than the permitted low-risk change. Not patched.

### P3 — Anthropomorphic locomotion is `march`, not `walk`

`runtime/rig-anthro.js` verifies `idle`, `march`, `wave`, `speak`, `sitDown`, `standUp`. The anthropomorphic probe therefore uses `march`; its root stays at `0` and contact-point drift is `0.0 px`. The requested anthropomorphic “walk” is not yet part of the verified action contract.

**Severity: P3 / capability gap**, not a regression.

### P3 — Expression transitions are distinct but not visually accepted

Expression sample reached visibly distinct happy (`cuoi=1`, `mieng≈0.5`) and sad (`cuoi=-0.85`, `dau≈5`) states and returned to idle. 59 distinct sampled states; largest per-frame face-channel delta `1.51` (normal for the intended 0.32 s expression entry). No geometry error was detected. Automated evidence cannot establish visual quality or facial proportion.

**Severity: P3 pending visual review.**

## Smallest proposed change (not applied)

If one follow-up change is authorized, the smallest evidence-based target is the walk **settle phase**, not the old stride table:

1. Keep the stance foot fixed for the last ~0.2 s of `walk` by adding an optional foot-lock/settle step.
2. Or choose a final phase that lands in a neutral two-foot pose before `#khep`.
3. Re-run the same probe and require stance sole drift `< 1 px` during the settle interval.

Do not replace the renderer, animation engine, Director JSON, or the verified anthropomorphic action set.

## Phase A conclusion

- Old FK-only foot-drift claim: **not confirmed** on the current source/runtime.
- Current walk stride: **contact table working**; residual speed variation and settle slide remain.
- No runtime source was changed in M5.9; only QA harness/tooling and this report were added.
- `TECHNICAL_STATUS=PASS`, `MOTION_QUALITY_STATUS=PARTIAL`, `VISUAL_REVIEW_STATUS=PENDING`, `USER_ACCEPTANCE_STATUS=PENDING`.

---

## M5.10 follow-up (added later)

M5.10 implemented the walk-specific settle/foot-lock recommended above. Raw M5.9 frames show the old total planted-sole travel was `16.56 px` (`11.63 px` leg-neutral + `4.93 px` yaw), not `4.93 px` alone. The M5.10 fix brings the near planted sole to `0.01 px` drift and keeps the stride stance mean below the M5.9 baseline. Root velocity/double-support remains M5.11 work. See `docs/M5_10_CURRENT_STATE.md` and `docs/M5_10_MOTION_QUALITY_REPORT.md`.

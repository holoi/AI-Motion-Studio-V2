# M5.8.2 — Final Production Hotfix & Anthropomorphic Render

## Scope and time

- Baseline: `ff96495` (M5.8.1). No reset, clean, push, engine rewrite, or feature expansion.
- Start `2026-11-30 08:48:12`; hard deadline `09:08:12`; render completed `09:05:29`; evidence written `09:06:28`.
- One render only, no background QA wait, no full regression.

## Root causes and fixes

1. **13.200s composition vs 12.550s scene span** — `tools/scene.py` added `+0.6s` padding and `runtime/index.js` extended the last readable caption to at least 3s. GSAP probe showed raw timeline `14.531s`, caption child `14.531s`, conversation child `12.901s`, master clock `12.55s`. Fixed by clamping captions with `limit`, declaring the narration span as the composition duration, and recording a boundary verdict. Only proven speech-settle tails are allowed.
2. **False action PASS** — `tools/v2_director.py` checked start only; `m581_speak` had end drift `0.2s` / 6 frames but still PASS. Verifier now checks end and duration deltas within one frame and marks missing/failed rows `FAIL`. Explicit speech actions are rejected; speech animation must come from `dialogueSegments[].talking=true`.
3. **Builder panel bug** — `v2/builder.html` compared `next === 'anthro'` while the select value is `anthropomorphic`. `setMode()` now normalizes to internal `anthro` state. Browser probe: `panelsHidden=false`, Capybara profile present, SVG preview present.
4. **QA plan** — new QA-AUTHORED revision `m582_anthro_dialogue` removed the invalid explicit `speak` action while retaining the real 12.55s narration, two custom anthropomorphic IDs, wave/march listener actions, expression, wide camera and subtitles.

## Compile evidence

- `sync.status`: **PASS**, 6/6 dialogue segments at zero-frame drift.
- Scene span / measured duration: **12.55s / 12.55s** (was 12.55s / 13.20s).
- Boundary: `{'declaredSpan': 12.55, 'rawTimelineDuration': 13, 'speechSettleTailSeconds': 0.351, 'status': 'SAFE_TAIL'}`.
- Action timing (all PASS):

| ID | Action | Planned start | Actual start | Planned end | Actual end | Duration delta (frames) | Status |
|---|---|---:|---:|---:|---:|---:|---|
| m581_wave | wave | 0.0 | 0.0 | 2.25 | 2.25 | 0.0 | PASS |
| m581_march | march | 6.7 | 6.7 | 9.38 | 9.38 | 0.0 | PASS |

## Render evidence

- Rendered exactly one production video: `v2/output/m5-8-2-anthropomorphic-dialogue.mp4`.
- SHA-256: `bba041e80fd394da5c485dd128a77d97976a095f5cd120400180824c2d78906e`.
- Bytes: `1126198`.
- Video: `{'width': 1920, 'height': 1080, 'fps': '30/1', 'frames': '376', 'codec': 'h264', 'duration': '12.533333'}`.
- Audio: `{'codec': 'aac', 'duration': '12.550000', 'sampleRate': '44100', 'channels': 1}`.
- Full decode: **PASS**.
- Contact sheet from the real MP4: `docs/qa/m5-8-2-run/m5-8-2-contact-sheet.png`.
- Source render: `v2/output/m582_anthro_dialogue-director-v2-9b3b8d71af71.mp4`.

## Character independence

- Two stable custom IDs: `u_anthro_m581_a`, `u_anthro_m581_b`.
- Config SHA-256 A: `17f9eb07119c0638bfdfd9703e1321511647a9727356e5c06d73357603f4f48f`.
- Config SHA-256 B: `ece31d24da99cd53ae5a50d69b6c91f48b717bec04f5e56e7786c63e311cd0a5`.
- Independent configurations: **PASS**.
- Builder UI probe evidence: `docs/qa/m5-8-2-run/builder-anthro-probe.json` (screenshot không được tạo kịp trước deadline).

## Honest gaps

The deadline prevented completing compiled-composition mouth-channel sampling, the save/reload/Library persistence flow, a fresh Director Studio browser flow, and all negative regression fixtures. These are recorded as unverified/partial in `docs/qa/milestone-5-8-2-verification.json`. No TECHNICAL_PASS is claimed. Visual review and user acceptance remain `PENDING_USER` / `PENDING`.

## Evidence index

- `docs/qa/m5-8-2-run/gsap-boundary-probe.json`
- `docs/qa/m5-8-2-run/gsap-children-probe.json`
- `docs/qa/m5-8-2-run/m5-8-2-corrected-plan.json`
- `docs/qa/m5-8-2-run/m5-8-2-validation.json`
- `docs/qa/m5-8-2-run/m5-8-2-compile.json`
- `docs/qa/m5-8-2-run/m5-8-2-render.json`
- `docs/qa/m5-8-2-run/builder-anthro-probe.json`
- `docs/qa/m5-8-2-run/custom-config-hashes.json`
- `docs/qa/milestone-5-8-2-verification.json`

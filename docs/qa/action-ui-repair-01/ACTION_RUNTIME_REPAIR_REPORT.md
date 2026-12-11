# ACTION RUNTIME REPAIR REPORT — ACTION & UI REPAIR 01

**Date:** 2026-12-04  
**Scope:** Character Library, Character Builder, Scene & Action Studio  
**Branch / HEAD:** `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (unchanged)  
**Verdict:** Runtime repairs applied and browser-verified. Action Catalog as a whole remains **PARTIAL**; Visual Review and User Acceptance remain **PENDING**.

## 1. What was actually broken

The action buttons were present, but several preview paths were not playing the action that the user selected. The failures were independent:

| # | Symptom | Root cause | Repair |
|---|---|---|---|
| 1 | `speak` showed a warning (`text.trim is not a function`) and appeared to animate | `shared.play()` called every action as `action(1.6)`. `speak` expects text; the exception left the previous GSAP timeline alive. The old motion was mistaken for the new action. | Explicit preview mappings: `speak` uses sample text, `point` uses no argument, `face` uses `'left'`, `express` uses `'happy'`, `hide`/`leanOnLeg`/`tugOfWar` use their no-argument signatures. `play()` now kills the old timeline before creating the new one. See [v2/shared.js:423](file:///D:/AI-Motion-Studio-V2/v2/shared.js#L423). |
| 2 | `point` failed or looked like the previous action | `point(1.6)` treated the number as a target. | `point` preview is `[['point']]`. |
| 3 | Pet `face` looked like a no-op | `face(1.6)` is interpreted as facing right, which is the pet's rest direction. | Pet preview uses `face('left')`. |
| 4 | Pet `express`, `hide`, `leanOnLeg`, `tugOfWar` threw | The duration number was passed as mood / person / target. | Each uses its correct argument signature. |
| 5 | `pawAtCone` threw | The pet was not wearing a cone. | The button is disabled with the reason “Cần đeo cone trước; bản xem trước chưa có wear cone.” No fake animation was added. |
| 6 | Builder anthropomorphic preview appeared to have no timeline | The direct `createAnthropomorphic()` branch did not set `#preview._rig`; audit code and character switches read a stale host. | `$('preview')._rig = rig;` in the direct branch. See [v2/builder.html:530](file:///D:/AI-Motion-Studio-V2/v2/builder.html#L530). |
| 7 | Old motion survived a character/profile change | Mount functions cleared `innerHTML` without killing the previous rig's `_previewTl`. | Added `stopRigTimeline(rig)` and call it before mount, before every new action, and on character switches. See [v2/shared.js:360](file:///D:/AI-Motion-Studio-V2/v2/shared.js#L360). |
| 8 | Scene combos were rejected as unsupported | Scene tested `rig[comboName]` before expanding the combo, and `isCombo` was not exported from the runtime index. | `isCombo` is re-exported; Scene expands nested combos before validating runtime functions. See [runtime/index.js:1129](file:///D:/AI-Motion-Studio-V2/runtime/index.js#L1129) and [v2/scene.html:410](file:///D:/AI-Motion-Studio-V2/v2/scene.html#L410). |
| 9 | Scene context actions were reported as broken | `@person`, `@pet`, and `@scale` cannot exist in a one-character preview. Earlier runs left a stale timeline, producing false “motion” results. | Preview support is precomputed per row. Rows requiring context show “Cần bối cảnh”, a disabled preview button with the exact reason, and an enabled **+ Shot** button. See [v2/scene.html:438](file:///D:/AI-Motion-Studio-V2/v2/scene.html#L438). |
| 10 | Prop-only Scene actions could not preview | Target placeholders `@qr` / `@reader` were passed literally, and no prop was mounted. | Target placeholders are stripped to runtime fallbacks, real prop items are mounted (`phone`, `card`, `cash`, `stampcard`, `cup`, `clipboard`, `bag`, `syringe`), and hidden-item cases use `itemsHidden`. See [v2/scene.html:399](file:///D:/AI-Motion-Studio-V2/v2/scene.html#L399). |
| 11 | Species stance actions looked like dead buttons | Cats/rabbits rest seated (`sitDown` is a visual no-op); dogs rest standing (`standUp` is a visual no-op). | The no-op case is disabled with a species-specific reason instead of faking motion. See [v2/builder.html:449](file:///D:/AI-Motion-Studio-V2/v2/builder.html#L449). |
| 12 | Favicon 404 appeared in network/console evidence | No favicon was declared. | Added `<link rel="icon" href="data:,">` to Scene, Library, and Builder. This removes noise only; it does not affect actions. |

## 2. Source changes

| File | Change |
|---|---|
| [v2/shared.js](file:///D:/AI-Motion-Studio-V2/v2/shared.js) | `stopRigTimeline()`; mount cleanup; prop `items` / `itemsHidden`; correct `PREVIEW_STEPS` argument mapping and old-timeline kill in `play()`. |
| [v2/builder.html](file:///D:/AI-Motion-Studio-V2/v2/builder.html) | Stop old timeline before re-render; set `_rig` on direct anthropomorphic mount; species/stance/cone action locks with visible reasons; header cleanup; favicon. |
| [v2/scene.html](file:///D:/AI-Motion-Studio-V2/v2/scene.html) | Combo expansion and `isCombo` import; per-row preview support; context gating with reasons; prop-only previews; stop old action timeline before gating; face-view preview framing; dynamic loaded-count notice; header cleanup; favicon. |
| [v2/library.html](file:///D:/AI-Motion-Studio-V2/v2/library.html) | Header cleanup; favicon. Action behavior uses the repaired `shared.play()`. |
| [v2/shell.css](file:///D:/AI-Motion-Studio-V2/v2/shell.css) | Scene grid and timeline-sizing changes; action rows wrap so disabled reasons remain readable. |
| [runtime/index.js](file:///D:/AI-Motion-Studio-V2/runtime/index.js) | Re-export `isCombo` for Scene. |

No rig/gait/action preset, expression catalog, voice code, validator, or character data was modified to make screenshots look better. Pre-existing working-tree changes in these files were preserved.

## 3. Verification results

### Character Library

Source: `capture/library_audit_after.stdout.json`, `capture/library_audit_extra_after.stdout.json`, `capture/library_regression.stdout.json`.

| Profile | Displayed | Timeline + measured motion | Errors |
|---|---:|---:|---:|
| `default` (human) | 6 | 6 | 0 |
| `dog` | 10 | 10 | 0 |
| `rabbit` | 7 | 7 | 0 |
| `qa_anthro_capybara` | 5 | 5 | 0 |
| `cat` (extra) | 7 | 7 | 0 |
| `shiba` (extra) | 10 | 10 | 0 |
| `orange_cat` (extra) | 7 | 7 | 0 |

The six human actions were `idle`, `wave`, `nod`, `speak`, `point`, `cheer`; each had a timeline and changed state/DOM at 0/25/50/75/100%. Durations: 1.6 / 2.25 / 1.4 / 2.55 / 2.05 / 1.9 s. The rapid-change run clicked idle → wave → speak → point in one sequence: the last timeline won, the old timeline stayed at 0, and point advanced from 0.700 to 0.934 s. Dog and rabbit switches replaced the rig, froze the old timeline, and produced new motion (`wagTail` 1.9 s; `binky` 3.12 s).

### Character Builder

Source: `capture/builder_audit_after.stdout.json`, `capture/builder_regression.stdout.json`.

| Mode | Displayed | Active + motion | Disabled |
|---|---:|---:|---|
| human | 6 | 6 | 0 |
| animal-dog | 51 | 49 | `pawAtCone` (needs cone), `standUp` (dog rests standing) |
| animal-cat | 51 | 49 | `pawAtCone`, `sitDown` (cat rests seated) |
| animal-rabbit | 40 | 38 | `pawAtCone`, `sitDown` (rabbit rests seated) |
| anthropomorphic-capybara | 6 | 6 | 0 |

The six human actions had the same measured motion as Library. Rapid changes idle → wave → speak → point left only the last timeline active; old timeline stayed at 0; point advanced 0.733 → 0.966 s. Profile switches human → dog → cat → anthro replaced the rig each time, froze the previous timeline (`0 → 0` samples), and produced new motion. The anthropomorphic rig was exercised only with its own six actions; no humanoid action was forced onto it.

### Scene & Action Studio

Source: `capture/scene_audit_after.stdout.json`, `capture/scene_regression.stdout.json`, `capture/scene_ops.stdout.json`.

- 157 catalog rows.
- 114 active rows: **all** had a GSAP timeline and measured state/DOM motion.
- 43 context-gated rows: disabled before mount, with exact reasons (`@person`, `@pet`, `@scale`). They remain addable to a scene with **+ Shot**.
- 0 active rows without a timeline; 0 active rows with a timeline but no motion.
- Five self-contained combos now preview: `greetCustomer`, `goodNews`, `badNews`, `waitingImpatient`, `prepForExam`.
- Prop-only previews now use real props: `payByQR`, `payByCard`, `stampCard`, `pourDrink`, `handOver`, `take`, phone variants, `takeSelfie`, `notify`, `readChart`, etc.
- Six known actions `idle`/`wave`/`nod`/`speak`/`point`/`cheer` all produced measured motion at 0/25/50/75/100%.
- Transport: play advanced, pause froze, resume advanced, restart returned near zero and advanced again. Times observed: `[0, 0.433, 0.433, 0.433, 0.666, 0, 0.184]`.
- Rapid replacement: old timeline frozen at 0; new timeline advanced to 0.4 s; `replaced: true`.
- Character switch in the real Scene preview: `rigChanged: true`, `oldFrozen: true`, `newPlaying: true`, new time 0.434 s.

### Console and network

- Library, Builder, Scene audit/regression error logs: 0 bytes (no page errors).
- Scene regression: 41 resources; no failed requests after the favicon declaration. Earlier captures had one `favicon.ico` 404; that is fixed.
- This evidence records browser page errors, not every internal application log. A successful screenshot hash alone was never used as proof; each result includes timeline duration and state/DOM signatures at five progress points.

## 4. Scene save/open/validate/build/export regression

Source: `capture/scene_ops.stdout.json`, `capture/scene_build_attempt.stdout.json`.

| Operation | Result | Evidence |
|---|---|---|
| Open another scene and return | PASS | `m3-1-family-story` (6 turns) opened; returned to `m3-family-story` (7 turns); both `dirty: false`. |
| Validate | PASS with existing warning | `ok: true`; warning `script[6].me: standUp requires a seated character (no prior sitDown/sit)`. This warning pre-exists the UI repair and is not hidden. |
| Undo/redo | PASS | Added a shot: 7 → 8 turns, dirty, undo enabled. Undo returned to 7; redo returned to 8. Page closed without saving, so the fixture was not written. |
| Export JSON | PASS (download fired) | `exportFiles()` invoked; no error. Headless download location is not used as evidence of content. |
| Render modal | OPENED | Summary reported 27.6 s, 1920×1080 @ 30fps, output `v2/output/m3-family-story.mp4`. MP4 render was not started. |
| Build composition | **BLOCKED / PARTIAL** | The app request initially returned HTTP 400 because the QA server process had no `CHROME` environment: `scene: no Chrome found (tools/chrome.sh)`. After restarting the server with `CHROME` set, the API returned HTTP 200 but reported `duration: 1.0`, `0 voice lines`, `rawTimelineDuration: null`. That is not a trustworthy regression result. The generated `build.json`, `timings.json`, `index.html`, and `character.slim.js` were restored from HEAD (they were clean before this task), and the working tree was verified clean for that directory. |
| Save to disk | NOT PERFORMED | Deliberately not exercised because it would mutate the project fixture. Open + dirty-state + undo/redo were tested; save already has separate coverage in prior milestones. |

Build is the only operation not passing. It is an environment/voice-timing blocker, not an action-preview failure, and it is recorded as **BLOCKED** rather than PASS.

## 5. Residual limitations

1. 43 Scene rows require `@person`, `@pet`, or `@scale`; their runtime implementations were not independently previewed in this single-character pass. The matrix classifies them `UNSUPPORTED_FOR_PROFILE` for this preview, not as missing code.
2. `pawAtCone` cannot preview without a worn cone. The cone is a native wear accessory, but the preview control does not expose wearing it.
3. Cats/rabbits cannot visually `sitDown` from their seated rest; dogs cannot visually `standUp` from their standing rest. Buttons are disabled with reasons.
4. Scene build timing is blocked as described above. The restored fixture still reports its prior 27.6 s build metadata.
5. No Visual Review PASS or User Acceptance PASS is claimed.

## 6. Evidence index

- Matrix: `ACTION_CAPABILITY_MATRIX.md`
- UI: `UI_UX_REPAIR_REPORT.md`
- Raw audits: `capture/library_audit_after.stdout.json`, `capture/library_audit_extra_after.stdout.json`, `capture/builder_audit_after.stdout.json`, `capture/scene_audit_after.stdout.json`
- Regression: `capture/library_regression.stdout.json`, `capture/builder_regression.stdout.json`, `capture/scene_regression.stdout.json`, `capture/scene_ops.stdout.json`
- Error logs: `capture/library_after.errors.txt`, `capture/builder_after.errors.txt`, `capture/scene_audit_after.errors.txt`, `capture/scene_regression.errors.txt`, `capture/scene_ops.errors.txt`
- Screenshots: `screenshots/before/`, `screenshots/after/`

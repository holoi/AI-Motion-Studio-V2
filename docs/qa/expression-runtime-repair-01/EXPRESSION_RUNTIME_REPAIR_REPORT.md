# EXPRESSION RUNTIME REPAIR 01 — REPAIR REPORT

**Date:** 2026-12-04  
**Workspace:** `D:\AI-Motion-Studio-V2`  
**Task:** repair persistent facial expressions in Character Library and Character Builder for `neutral`, `happy`, `sad`, `angry`, `surprised`.

## 1. Outcome summary

| Area | Result | Evidence |
|---|---|---|
| Expression runtime, humanoid | **IMPLEMENTED / TECHNICAL PASS** | 5 expressions on human and anthropomorphic capybara, Library + Builder |
| Expression runtime, pet | **IMPLEMENTED / TECHNICAL PASS** | 5 expressions on dog, cat, rabbit, Library + Builder; native pet mood mapping |
| Neutral exact reset | **TECHNICAL PASS for 5 sampled rigs** | face-channel equality; 0 changed pixels in face crops |
| Library UI | **IMPLEMENTED / TECHNICAL PASS** | separate **Biểu cảm** group, active state, 5/5 per rig |
| Builder UI | **IMPLEMENTED / TECHNICAL PASS** | separate **Biểu cảm** group, active state, preview-only note |
| Expression transitions | **TECHNICAL PASS** | neutral→X→neutral, chains, repeats, rapid changes, stale timeline, character switch |
| Six-action regression | **TECHNICAL PASS** | `idle`, `wave`, `nod`, `speak`, `point`, `cheer` preserve the held expression |
| Scene Studio existing preview | **TECHNICAL PASS (existing behavior)** | happy/sad/angry/surprised transient preview and return-to-rest |
| All profiles/species | **PARTIAL / NOT TESTED** | only five representative rigs sampled |
| Visual Review | **VISUAL REVIEW PENDING** | no human verdict |
| User Acceptance | **USER ACCEPTANCE PENDING** | no human verdict |

This is not a Visual Review PASS and not a User Acceptance PASS.

## 2. Root causes found

1. **Character Library had no expression control at all.** It mounted the rig and offered actions only. Scene Studio’s mood preview existed, but it is transient and cannot satisfy a persistent Library/Builder expression.
2. **Character Builder’s human mood buttons were populated by the anthropomorphic sync path.** The human builder unconditionally called `syncAnthroInputs()`, so the buttons came from the anthropomorphic template instead of a shared five-expression control.
3. **Pet/animal mood buttons called a paused timeline without playing it.** `rig.express(mood, 1.6)` returned a paused GSAP timeline. A 400 ms baseline screenshot showed the rest face and no active mood. “Button exists” or “timeline exists” was not proof of a face change.
4. **Pet runtime had no native `surprised` mood.** The pet mood table lacked a surprised preset, so a shared five-expression UI could not map that expression natively.
5. **The idle blink restored `matY` to 0, erasing held eye expressions.** After `happy`, `sad`, etc., the blink helper always ended at zero unless a transient `blinkTo` was set. This was only visible after running an action such as `idle`, and was caught by action regression.
6. **The previous expression selection needed a persistent target that actions return to.** A one-shot tween is not enough: later action timelines overwrite the face unless the expression is also written into the rig’s rest face.

## 3. Implementation

### 3.1 Humanoid persistent expression API

[`runtime/rig-svg.js`](../../../runtime/rig-svg.js)

- Added `RigSVG.UI_EXPRESSIONS` and `EXPRESSION_FACE_CHANNELS` at [runtime/rig-svg.js:3303](../../../runtime/rig-svg.js#L3303).
- Added `supportsExpression(name)` at [runtime/rig-svg.js:3308](../../../runtime/rig-svg.js#L3308).
- Added `setExpression(name, { duration })` at [runtime/rig-svg.js:3316](../../../runtime/rig-svg.js#L3316):
  - captures the original face channels once into `_faceRest`;
  - for `neutral`, restores only those face channels exactly;
  - for a mood, merges only the expression’s defined face channels over `_faceRest`, so one expression cannot inherit another expression’s state;
  - merges the resulting face into `NGHI`, so later body actions close back to the held expression;
  - tweens only face channels; body/arms/legs stay under Action Runtime;
  - returns a paused timeline; the shared caller plays it.
- Fixed the blink fallback at [runtime/rig-svg.js:2737](../../../runtime/rig-svg.js#L2737): eyes now reopen to `blinkTo` or the held `NGHI.matY`, not unconditionally to zero.

**Separation from Action Runtime:** expressions touch only `matY`, `nhinX`, `nhinY`, `mayL`, `mayR`, `mieng`, `chum`, `cuoi`, `khoc`, `khocY`, `doMa`, `moHoi`. Body, arm, leg, and root pose remain action-owned.

### 3.2 Pet native expression API

[`runtime/rig-thu.js`](../../../runtime/rig-thu.js)

- Added native pet `surprised` at [runtime/rig-thu.js:2819](../../../runtime/rig-thu.js#L2819): ears up, eyes open, mouth open, alert head — deliberately different from `happy` (squinting eyes, tongue) and `scared` (ears down).
- Added `RigThu.UI_EXPRESSIONS`, `supportsExpression()` and `setExpression()` at [runtime/rig-thu.js:2826](../../../runtime/rig-thu.js#L2826).
- Pet `setExpression('neutral')` calls `mood(null)`; other expressions call the native species mood. The shared caller plays the returned timeline.
- No humanoid brow semantics were forced onto pets. Pet brow channels stay zero; ears/mouth/ham/tongue/head carry the expression.

### 3.3 Shared safe API for both pages

[`v2/shared.js`](../../../v2/shared.js)

- Added `UI_EXPRESSIONS` and `EXPRESSION_LABELS` at [v2/shared.js:368](../../../v2/shared.js#L368).
- Added `stopExpressionTimeline()` and `applyExpression()` at [v2/shared.js:377](../../../v2/shared.js#L377) and [v2/shared.js:389](../../../v2/shared.js#L389).
- `applyExpression()`:
  1. rejects a missing rig;
  2. rejects a rig without `setExpression`;
  3. rejects an unsupported expression through `supportsExpression`;
  4. kills the previous expression timeline;
  5. if an action preview is still live, stops and resets the body before applying the face;
  6. calls `setExpression`, stores `_expressionId`, plays the returned timeline, and returns it.
- Expression selection therefore has explicit priority over a running action preview: stop the action, reset body, then apply the new face. A later action returns to the held expression face because `NGHI` has been updated.

### 3.4 Library UI

[`v2/library.html`](../../../v2/library.html)

- Added a compact group separate from actions at [v2/library.html:50](../../../v2/library.html#L50).
- `renderExpressions()` at [v2/library.html:197](../../../v2/library.html#L197) renders five buttons, active state, disabled support state, and a reason tooltip.
- Selecting a different record resets `expression = 'neutral'`, hides the old group, remounts, then renders the new rig’s buttons at [v2/library.html:209](../../../v2/library.html#L209).
- Click handling uses shared `applyExpression` at [v2/library.html:251](../../../v2/library.html#L251), updates active state, and reports `đã dừng action đang chạy` when an action was stopped.
- Existing action controls were preserved.

### 3.5 Builder UI

[`v2/builder.html`](../../../v2/builder.html)

- Added a compact **Biểu cảm** group at [v2/builder.html:48](../../../v2/builder.html#L48) with an explicit preview-only note: expression is not saved into the character.
- `renderExpressions()` at [v2/builder.html:340](../../../v2/builder.html#L340) uses the current rig’s support query.
- `renderPreview()` re-applies a non-neutral expression after config/outfit/hair/mode re-mount at [v2/builder.html:551](../../../v2/builder.html#L551).
- Species change resets to neutral at [v2/builder.html:600](../../../v2/builder.html#L600); anthropomorphic profile change resets at [v2/builder.html:621](../../../v2/builder.html#L621); mode/new reset at [v2/builder.html:352](../../../v2/builder.html#L352) and [v2/builder.html:680](../../../v2/builder.html#L680).
- Click handling uses the same shared `applyExpression` at [v2/builder.html:668](../../../v2/builder.html#L668).
- No schema, character data, or save format change was made.

### 3.6 Active-state style

[`v2/shell.css`](../../../v2/shell.css#L129) adds a dedicated active style for `.expression-row .btn.active`, so the selected expression is visible without changing action button styling.

## 4. What actually changed on the face

All numbers below are live rig state after the transition settled. The full per-state values are in `capture/*.stdout.json`; DOM samples are in `dom/`.

### Human (`Default (plain adult)`)

| Expression | `matY` | `mayL/R` | `mieng` | `cuoi` | Interpretation |
|---|---:|---:|---:|---:|---|
| neutral | 0 | 0 | 0 | 0.35 | exact original face |
| happy | 0.18 | 0.55 | 0.50 | 1.00 | eyes soften, brows lift, smile |
| sad | 0.30 | 0.75 | 0.00 | -0.85 | eyes narrow, brows raise, mouth turns down |
| angry | 0.22 | -0.90 | 0.12 | -0.60 | brows angle down, mouth tight |
| surprised | -0.16 | 1.00 | 0.72 | 0.00 | eyes wide, brows high, mouth open |

### Cat (`Cat (grey tabby)` — native pet mapping)

| Expression | `taiL/R` | `matY` | `mieng` | `cuoi` | `dongTu` |
|---|---:|---:|---:|---:|---:|
| neutral | 0 | 0 | 0 | 0.25 | 1.00 |
| happy | 0.80 | 0.45 | 0.45 | 1.00 | 1.10 |
| sad | -1.10 | 0.12 | 0.00 | -1.00 | 1.45 |
| angry | -0.50 | 0.35 | 0.32 | -0.90 | 0.50 |
| surprised | 1.15 | -0.14 | 0.34 | -0.15 | 1.90 |

Pet states also alter `luoi`, `nhinY`, head angle, and tail mood through the native mood path. They do not populate `mayL/R`; that is correct for this rig.

## 5. Neutral exactness

- All five sampled rigs restored their **original face-channel values exactly** after `neutral` (`capture/library-expressions.stdout.json`, `capture/builder-expressions.stdout.json`; `neutral` equals `neutral-after` for `matY`, `nhinX`, `nhinY`, `mayL`, `mayR`, `mieng`, `chum`, `cuoi`, `khoc`, `khocY`, `doMa`, `moHoi`, and pet ears/head channels).
- Face-region screenshots changed by **0 pixels** for all five rigs on both pages (`metrics/face-pixel-metrics.json`).
- Builder full-page screenshots were byte-identical between neutral and neutral-after for all five sampled modes.
- Library full-page screenshots contain small UI differences outside the face (status/right-edge UI), so the face crop is the relevant comparison. The report does not claim byte-identical full Library pages.
- A hidden human `#luoi` path can acquire a path string while remaining `opacity: 0`; it is not visible and does not affect the restored state. This is recorded rather than presented as a visual change.

## 6. Transitions and stale timelines

Tested in Library and Builder with live face snapshots:

- `neutral → happy → neutral`, and the same for sad, angry, surprised: each expression distinct; reset exact.
- Chain `neutral → happy → sad → angry → surprised → neutral` and reverse chain: final equals original baseline.
- Repeated `happy` selection: no accumulation, face stays at happy.
- Three rapid changes: final state and neutral reset remain exact.
- Old transient happy timeline followed by sad: final face is sad; the old timeline does not overwrite it.
- Expression selected while an action is running: action stops, body returns to rest, selected expression applies; status says the action was stopped.
- Character switch `human happy → dog` shows dog neutral, not the human expression; returning to human shows human neutral.
- Expression change during an action followed by another action: the later action preserves the selected expression.

Captures: `capture/library-transitions-postfix.stdout.json`, `capture/builder-transitions.stdout.json`, `capture/builder-pet-anthro-actions.stdout.json`.

## 7. UI behavior

- Library: separate **Biểu cảm** row; five buttons; active state; no expression group while no rig is mounted.
- Builder: separate **Biểu cảm** row; five buttons; preview-only note; active state; no persistence into saved record.
- Both pages show a status message with the expression label; if a running action is stopped, the status appends `· đã dừng action đang chạy`.
- Both pages clear the prior expression before mounting a different character/mode and render the new support state.
- Errors from the shared API are caught and shown through the page’s existing warning/note mechanism; unsupported buttons are disabled with a reason tooltip.

## 8. Scene Studio verification (separate from Library/Builder)

- Existing Scene catalog was not changed: 12 moods including happy/sad/surprised/angry, no neutral.
- Scene preview is still transient and returns to the scene rest face after the 1.2 s hold.
- Happy, sad, angry, surprised each produced distinct face channels at ~450 ms and returned to rest at ~1.95 s.
- Scene action preview Play/Pause/Restart still works; pause held the body, play resumed, restart replayed.
- Evidence: `capture/scene-expressions-v2.stdout.json`, `dom/scene-preview-face.json`, `screenshots/after/scene/*-v2.png`, `capture/scene-action-controls.stdout.json`.
- The earlier `scene-*-mid.png` / `scene-*-after.png` files came from a probe with a null host lookup. They are retained but **not used as proof**; the `-v2` set is the valid evidence.

## 9. Evidence inventory (primary)

| Evidence | Purpose |
|---|---|
| `GIT_SNAPSHOT_BEFORE.txt`, `GIT_SNAPSHOT_AFTER.txt` | repository state, unchanged HEAD |
| `screenshots/before/` | pre-repair Library/Builder/transient animal state |
| `screenshots/after/library/` | five rigs × neutral/happy/sad/angry/surprised/neutral-after |
| `screenshots/after/builder/` | five rigs × neutral/happy/sad/angry/surprised/neutral-after |
| `*-happy-playback-*` | measured 10/302/605/997 ms face progression |
| `dom/library-human-and-cat-face.json` | live human and pet SVG node attributes/computed transforms |
| `dom/scene-preview-face.json` | Scene transient face states |
| `metrics/face-pixel-metrics.json` | neutral face crop = 0 diff; all expression pairs distinct |
| `logs/*.errors.txt` | all zero bytes in the final runs |
| `logs/*.network.json` | `[]` in offline runs; network not independently verified |

## 10. Limitations and status

- Only five representative rigs were sampled: one human, one anthropomorphic capybara, dog, cat, rabbit. No claim is made for all Library profiles.
- Not every action in Library/Builder was re-run with every expression. The six required actions were tested on human; representative pet and anthropomorphic actions were tested separately.
- Library full-page neutral screenshots differ outside the face due to UI state; the face crop and face channels are exact.
- Network inspection is not verified because the QA runs were offline and the network log is empty. Console error logs are empty, not a full console transcript.
- Scene has no neutral mood and that was not added.
- No schema/data/catalog change, no M5.15, no commit, no push.
- **Visual Review: VISUAL REVIEW PENDING. User Acceptance: USER ACCEPTANCE PENDING.**

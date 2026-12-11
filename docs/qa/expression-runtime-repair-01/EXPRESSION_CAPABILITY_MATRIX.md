# EXPRESSION CAPABILITY MATRIX — EXPRESSION RUNTIME REPAIR 01

**Date:** 2026-12-04  
**Scope:** the five Character Library / Character Builder expressions `neutral`, `happy`, `sad`, `angry`, `surprised`.  
**Evidence root:** `docs/qa/expression-runtime-repair-01/`

## Definitions used in this matrix

| Term | Meaning in this repair |
|---|---|
| Persistent expression | `rig.setExpression(id)` holds the face until another expression or `neutral` is selected. `neutral` restores the captured original face channels exactly. |
| Transient expression | The old action-style `rig.express(id, hold)` (and Scene Studio preview) applies a face briefly, then returns to rest. It is **not** the Library/Builder persistent mechanism. |
| `neutral` | A UI/runtime reset state, not a catalog mood. It is absent from the Scene expression catalog. |
| Humanoid rig | `RigSVG` human or anthropomorphic profile. Uses eye scale, brow shape, mouth shape, and face channels. |
| Pet rig | `RigThu` native pet runtime. Uses species-native eyes, ears, mouth/ham, tongue, head/tail mood channels. It has no humanoid brow nodes. |

## Actual capability by runtime and page

Legend: **TECH PASS** = independently tested in that page with face-state and screenshot evidence; **NOT EXPOSED** = not present in that page’s UI/catalog; **NOT TESTED** = not sampled in this repair.

| Runtime | Sample record(s) | neutral | happy | sad | angry | surprised | Library | Builder | Scene Studio |
|---|---|---|---|---|---|---|---|---|---|
| `RigSVG` human | Default (plain adult) | persistent reset | persistent | persistent | persistent | persistent | **TECH PASS** (5/5) | **TECH PASS** (5/5) | **TECH PASS** for 4 moods; **NOT EXPOSED** neutral |
| `RigSVG` anthropomorphic | QA Anthropomorphic Capybara | persistent reset | persistent | persistent | persistent | persistent | **TECH PASS** (5/5) | **TECH PASS** (5/5) | **NOT TESTED** |
| `RigThu` dog | Dog (golden puppy) | native mood reset | native mood | native mood | native mood | native mood (added) | **TECH PASS** (5/5) | **TECH PASS** (5/5) | **NOT TESTED** |
| `RigThu` cat | Cat (grey tabby) | native mood reset | native mood | native mood | native mood | native mood (added) | **TECH PASS** (5/5) | **TECH PASS** (5/5) | **NOT TESTED** |
| `RigThu` rabbit | Rabbit | native mood reset | native mood | native mood | native mood | native mood (added) | **TECH PASS** (5/5) | **TECH PASS** (5/5) | **NOT TESTED** |

### What this matrix does **not** claim

- It does **not** claim that all 38 Library records or all pet species/profiles support all five expressions. Only the five sampled rigs above were tested.
- It does **not** claim Scene Studio supports `neutral`; the Scene catalog contains 12 moods and no `neutral`.
- It does **not** transfer Scene results to Library or Builder, or the reverse. Each page was run separately.
- It does **not** mark Visual Review or User Acceptance PASS.

## Humanoid face mapping (persistent, `RigSVG`)

The five UI states are visually and numerically distinct. Representative settled values:

| Expression | `matY` | `mayL/mayR` | `mieng` | `cuoi` | Other face channels |
|---|---:|---:|---:|---:|---|
| neutral | 0 | 0 | 0 (or profile rest, e.g. 0.10/0.12) | 0.35 (or profile rest, e.g. 0.20/0.60) | restored from captured rest |
| happy | 0.18 | 0.55 | 0.50 | 1.00 | — |
| sad | 0.30 | 0.75 | 0.00 | -0.85 | `nhinY: 1.60` |
| angry | 0.22 | -0.90 | 0.12 | -0.60 | — |
| surprised | -0.16 | 1.00 | 0.72 | 0.00 | `chum: 0.60` |

Neutral uses the **profile’s own captured rest values**, not a universal zero. This is why the anthropomorphic capybara returns `mieng: 0.12`, `cuoi: 0.20`, while the human returns `mieng: 0`, `cuoi: 0.35`.

## Pet face mapping (persistent, `RigThu`)

Pet expressions are native mood presets. They do **not** reuse humanoid brow semantics.

| Expression | Ears `taiL/taiR` | `matY` | `mieng` | `cuoi` | `dongTu` | Head/tail behavior |
|---|---:|---:|---:|---:|---:|---|
| neutral | 0 | 0 | 0 | species rest | species rest | native rest |
| happy | 0.80 | 0.45 | 0.45 | 1.00 | 1.10 | ears up, tongue `luoi: 0.70`, head tilt |
| sad | -1.10 | 0.12 | 0.00 | -1.00 | 1.45 | ears down, `nhinY: -1.30`, head low |
| angry | -0.50 | 0.35 | 0.32 | -0.90 | 0.50 | ears back, fang channel `nanh: 1` |
| surprised | 1.15 | -0.14 | 0.34 | -0.15 | 1.90 | ears alert, mouth open, head raised |

For pet rigs, `mayL`/`mayR` remain `0` and there are no brow SVG nodes. The absence of humanoid brows is **by design**, not a missing implementation.

## Page capability details

### Character Library (`/v2/library.html`)

- Compact group titled **Biểu cảm**, separate from **Thử động tác**.
- Five buttons rendered for sampled human, anthropomorphic, dog, cat, and rabbit records; all five were enabled and each active state matched the selected expression.
- `neutral` is active on mount and after reset.
- Selecting a different character hides/recreates the group and resets the expression to neutral; no old expression appears on the new rig.
- Screenshots: `screenshots/after/library/`.
- Capture: `capture/library-expressions.stdout.json`, `capture/library-transitions-postfix.stdout.json`.

### Character Builder (`/v2/builder.html`)

- Compact **Biểu cảm** group separate from actions.
- Explicit note: expression is **preview-only and is not saved** with the character.
- Five buttons for all five sampled modes; active state matched selection.
- Expression is re-applied after config/hair/outfit preview re-mount.
- Character/mode/species/profile changes reset to neutral.
- Screenshots: `screenshots/after/builder/`.
- Capture: `capture/builder-expressions.stdout.json`, `capture/builder-transitions.stdout.json`, `capture/builder-pet-anthro-actions.stdout.json`.

### Scene Studio (`/v2/scene.html`)

- Existing catalog: `happy`, `sad`, `surprised`, `angry`, plus 8 other moods; **no `neutral`**.
- Existing preview is transient (`express`, 1.2 s), not persistent. That behavior is intentionally unchanged.
- Happy/sad/angry/surprised each changed the face and returned to the scene rest face.
- Play/Pause/Restart controls for Scene action preview still work after the expression changes.
- Capture: `capture/scene-expressions-v2.stdout.json`, `capture/scene-action-controls.stdout.json`.

## Support checks and unsupported reasons

- Humanoid: `RigSVG.supportsExpression(name)` returns true for `neutral` and for any key in `RigSVG.EXPRESSIONS`.
- Pet: `RigThu.supportsExpression(name)` returns true for `neutral` and for any native pet mood, including the new `surprised`.
- Both pages compute button enabled state from `supportsExpression()` and show a tooltip reason when unsupported.
- All five sampled rigs support all five expressions; therefore no disabled button was observed in the sampled set. Unsupported rig behavior was not exercised by a dedicated sample.

## Status conclusion

- Five sampled rig types: **IMPLEMENTED / TECHNICAL PASS** for Library and Builder separately.
- Scene four-mood preview: **TECHNICAL PASS** as existing transient behavior.
- Full profile coverage: **PARTIAL / NOT TESTED**.
- Visual Review: **VISUAL REVIEW PENDING**.
- User Acceptance: **USER ACCEPTANCE PENDING**.
- No M5.15 milestone was created.

# M5.8 — Anthropomorphic Runtime Guide

## Scope

M5.8 adds one **geometry-only** anthropomorphic profile over the existing humanoid runtime:

- Contract: `m5-8-anthro/1`
- Profile: `capybara`
- Stable QA ID: `qa_anthro_capybara`
- Rig family: `humanoid_compatible`
- Character type: `anthropomorphic`

It reuses `RigSVG` for skeleton, animation channels, expressions, mouth, props, camera, and timeline. It does **not** rotate/scale a quadruped and does **not** recreate V1 procedural limbs.

## Runtime API

```js
import { createAnthropomorphic, assertAnthropomorphicAction } from './runtime/index.js';

const built = createAnthropomorphic(host, {
  id: 'qa_anthro_capybara',
  profile: 'capybara',
  config: null,          // or a config snapshot
  outfit: 'tee',
  items: { R: 'cup' },   // inherited native item path, not separately M5.8-probed
});

assertAnthropomorphicAction('capybara', 'wave'); // rejects non-verified actions
built.rig.render();
```

`list()` exposes `anthropomorphicProfiles`, `anthropomorphicActions`, and `characterCapabilities().types.anthropomorphic`.

## Verified action set

Only these actions are enabled for `capybara`:

| Action | Category | Verified expression pairing |
|---|---|---|
| `idle` | idle/posture | neutral |
| `march` | locomotion | neutral |
| `wave` | gesture | neutral |
| `speak` | speech | `happy` |
| `sitDown` | posture | neutral |
| `standUp` | posture | `sad` |

Supported expressions: `neutral`, `happy`, `sad`, `angry`, `surprised`.

Other human actions remain available to human characters, but **anthropomorphic plans must not use them**. `bark` and all pet actions are rejected for this profile.

`speak` takes native text: `rig.speak('Xin chào các bạn', 1.6)`. Passing a number as the first argument is a caller error; the runtime uses native mouth channels, not phoneme-level lip-sync.

## Builder

1. Open `v2/builder.html`.
2. Select **Động vật nhân hóa · Biped geometry**.
3. Choose the profile from the verified-only selector (`capybara`).
4. Adjust fur/eye/top colours and head/torso/leg/eye controls.
5. Preview actions from the compatible list only.
6. Save to the library. For the QA ID, load with `?id=qa_anthro_capybara`.

The Builder writes a record with `type`, `characterType`, `rigFamily`, `geometryProfile`, `version`, `configVersion`, `runtimeRequirements`, and a native config snapshot. It does not draw new geometry from user JSON.

## Director and Scene Compiler

Director context exposes `characters.customAnthropomorphic[]` with:

- `stableId` / `id`
- `geometryProfile`
- `compatibleActions`
- `compatibleExpressions`
- `propCompatibility`
- `visualQualification: PENDING_USER — runtime probe only, no visual approval`

Use the stable ID as both `casting[].characterId` and `scenes[].characters[].assetId`. The compiler resolves it to the registered humanoid-compatible ID; do not send a pet `baseSpecies`.

Example casting entry:

```json
{
  "instance": "anthro",
  "characterId": "qa_anthro_capybara",
  "snapshotRef": "live",
  "characterType": "anthropomorphic",
  "rigFamily": "humanoid_compatible",
  "geometryProfile": "capybara"
}
```

The validator rejects unknown character types, unsupported rig families, unverified actions, and unsupported expressions. It never grants visual approval.

## Limits

- One profile, six actions, five expressions. No blanket compatibility claim.
- Props/wear are inherited but not separately M5.8-probed.
- Runtime probes and headless screenshots are technical evidence; visual acceptance is `PENDING_USER`.
- Compiled action timing is `PARTIAL`; no MP4 was rendered in M5.8.
- Human/animal regression is catalog-level smoke only.
- Arbitrary new anthropomorphic IDs are not auto-registered by generated `characters/v2-records.js`; use the registered QA ID for this milestone.
- M5.7 voice registry is untouched; no new Southern voice models.

## Evidence

See `docs/MILESTONE_5_8_FINAL_REPORT.md` and `docs/qa/milestone-5-8-verification.json`.

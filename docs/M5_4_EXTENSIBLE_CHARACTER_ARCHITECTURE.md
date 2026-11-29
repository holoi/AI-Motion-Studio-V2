# M5.4 · Extensible character architecture

**Runtime:** v0.81.0 · **Status:** foundation implemented for Human/Animal; Anthropomorphic is declared, not implemented.

## Contract layers (do not conflate)

| Layer | Shipping source | Role |
| --- | --- | --- |
| Character definition | `characters/*`, `characters/v2-adapter.js`, v2 record `definition` | Human base outfit/hair/face/markup and custom overrides. Animal records deliberately have no `definition`. |
| Character config | `runtime/schema.js` `CONFIG_GROUPS`, animal `colors`/`shape` | Numeric/color dials applied to a chosen base. Not a rig or species. |
| Species definition | `RigThu.LOAI` in `runtime/rig-thu.js` | 12 native templates with palette, shape defaults and group. It is the existing registry; no new registry framework was added. |
| Rig family | `RigSVG` → `humanoid`; `RigThu` → `quadruped` | Runtime topology/frame contract: `400×470` vs `400×330`. Metadata cannot create a family. |
| Geometry | `rig-svg.js` / `rig-thu.js` drawing slots | Head, face, torso, limbs, ears, tail, muzzle, hair, outfit, props. Geometry slots decide what can actually be drawn. |
| Animation | `DONG_TAC`, `DI_NGANG`, `STANCE`, `EXCHANGE`, `WITH_ITEM` | Action implementations bound to a rig family. 124 human IDs; 72 pet IDs. |
| Expression | `EXPRESSIONS` + face anchors | 12 human moods, 9 pet moods. A mood is not portable unless the target geometry has matching anchors. |
| Wearables | `RigSVG.WEARABLES` = mask/gloves/cap; `RigThu.WEARABLES` = cone/bandage | Rendered accessories, not generic metadata. |
| Action compatibility | `v2/data/catalog.json.actionCompatibility` | Declares character type, rig family, species and qualification status. Empty requirement arrays mean “not declared”, not “proven absent”. |

## Implemented foundation

1. **Character identity.** v2 records may carry `characterType`, `rigFamily` and `runtimeRequirements` alongside the existing `id`, `name`, `type`, `base`/`baseSpecies`, `config`, `configVersion`/`version`, `wear` and thumbnail. Old records remain valid: defaults are applied on create/save. `characterType` is distinct from `rigFamily`.
2. **Validation.** `tools/serve.py` accepts only `human → humanoid` and `animal → quadruped` for production. `anthropomorphic` is rejected with `REQUIRES_RUNTIME_EXTENSION`; a mismatched family is also rejected. Unknown species, config groups, keys, ranges and wear still use the M5.3 validators.
3. **Runtime capability source of truth.** `VGCharacter.characterCapabilities()` reports supported factories, action/expression/wear lists, config groups, rig frames and extension classes. `VGCharacter.petTemplate()` now labels native species variants as `A_config_based` with `geometryExtension:false`, `rigExtension:false`, `configVersion` and `config` snapshot.
4. **Catalog / Director export.** `v2/data/catalog.json` exposes `characterCapabilities`, per-species `configSchema` + `extension`, and `actionCompatibility`. `tools/v2_director.py` injects both into context, warns that anthropomorphic is not production-ready, and rejects unsupported `characterType`/`rigFamily` strings in plans.
5. **Builder.** Animal color/shape/action/mood/wear controls are derived from `petCapabilities[species]` rather than a hard-coded species list. Human controls and the V2 shell are unchanged. No Anthropomorphic tab or slider exists because no implementation exists.
6. **Snapshots.** Each project character is still a versioned config snapshot with a stable ID. Scene compile embeds the actual species/config, not the record ID; QA confirmed `species: "dog"`, `#7a4b2a` and `headSize: 1.2` survived compile.

## Species extension classes

| Class | Meaning | Today |
| --- | --- | --- |
| **A — Config based** | Recolour/re-shape an existing native template; versioned `config` snapshot | **Supported.** Native `RigThu.LOAI` entries are the registry. This is a variant, not a new species. |
| **B — Geometry extension** | New drawing slot/artwork on an existing rig, reusing action contract | `REQUIRES_RUNTIME_EXTENSION`. No safe public slot registry exists yet. |
| **C — Rig extension** | New topology or animation contract (e.g. bipedal animal) | `REQUIRES_RUNTIME_EXTENSION`. Would touch core rig/timeline code. |
| **D — Unsupported** | No safe path with current runtime | Not attempted. |

Adding a species therefore currently requires a runtime change to `RigThu.LOAI` plus validation of palette/shape/action group; Builder/Library/Scene/Director already read the catalog and need no per-species hardcoding. Renaming a dog or cat is not evidence of a new species.

## Action compatibility

- Human: 124 IDs, `humanoid`, no species restriction in the shipped catalog.
- Animal: 72 IDs, `quadruped`, species derived from `RigThu.DONG_TAC`; same ID may map to several species.
- Anthropomorphic: empty map; no actions are advertised because no rig exists.
- Props/partners are not remeasured: `[]` means “not declared”. `visualQualification` remains `PENDING_USER` everywhere. Human actions are never offered to quadrupeds and pet actions are never offered to humanoids by the Director validator.

## Future multi-voice metadata (design only)

A future character→voice binding needs `characterId`, `voiceProfileId`, `language`, `voiceProvider`, `voiceAvailability`, `speechStyle`, `speed` and `dialogueCompatibility`, plus a narrator profile and per-dialogue override. This M5.4 only records the dependency shape; no model was downloaded, no paid API was added, no voice clone was made and the narration pipeline is unchanged. Southern Vietnamese voice preference depends on a suitable licensed model and remains a user decision.

## Files changed

`tools/serve.py`, `runtime/index.js`, `tools/v2_catalog.js`, `tools/v2_director.py`, `v2/builder.html`, regenerated `dist/character.iife.js`, `dist/character.slim.js` and `v2/data/catalog.json`. QA scripts/artifacts live under `evidence/qa-runs/20261129T1046Z-m54/`.

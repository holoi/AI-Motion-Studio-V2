# M5.3 · Animal runtime capabilities (read from the shipping runtime)

No new species, no new rig, no procedural SVG overlay. Everything below is read from
`runtime/index.js` and `runtime/rig-thu.js` (v0.81.0) and re-exported by
`runtime/index.js#petTemplate()` and `tools/v2_catalog.js`.

## Entry points

| Capability | Real runtime API | Used by |
| --- | --- | --- |
| Build an animal | `createPet(host, { species, config, wear })` | Builder preview, Library preview, compiled Scene |
| Read a template | `petTemplate(species)` | Builder dials, catalog, Director capabilities |
| Apply numbers | `applyConfig()` / `rig.setShape()` / `rig.doiMau()` | Builder live preview |
| Actions | `sequence(rig, [[actionId, 1.6]])` via `v2/shared.js#play()` | Builder / Library preview |
| Moods | `rig.express(mood, seconds)` | Builder / Library preview |
| Wearables | `rig.wear('cone' \| 'bandage')` | Builder record, Scene `wears` |

## Native species (12, 3 action groups)

- **dog**: `dog`, `shiba`, `corgi`, `poodle`, `husky`, `black_dog`
- **cat**: `cat`, `orange_cat`, `white_cat`, `calico`, `black_cat`
- **rabbit**: `rabbit`

`RigThu.LOAI` is the single source of truth. An unknown species is rejected with an
explicit error — never silently replaced by a default.

## Shape dials (PET_SHAPE_KEYS, with real ranges)

| key | range |
| --- | --- |
| `headSize` | 0.7 – 1.4 |
| `bodyLength` | 0.7 – 1.5 |
| `bodyThickness` | 0.7 – 1.4 |
| `legLength` | 0.6 – 1.5 |
| `tailLength` | 0.3 – 1.8 |
| `tailCurl` | -1 – 1 |
| `earSize` | 0.6 – 1.6 |

`tools/serve.py` enforces the same ranges on every create/update; out-of-range values
return HTTP 400 instead of silently clipping.

## Colors

`config.colors` uses the shared runtime public key map: `fur`, `furLight`, `furDark`,
`stripes`, `nose`, `iris`, `collar`, `tag`, `earInner`, `patches`. Only dials present in
the species template are rendered; every value must be `#rrggbb`.

## Actions and moods

- `petActionsByGroup` exposes the native `RigThu.DONG_TAC` groups plus `RigThu.STANCE`.
- `petActionIds` contains **72 unique action IDs**; `petActionGroups` contains the
  3 **species-group keys** (`dog`, `cat`, `rabbit`). The legacy `petActions` field still
  holds those group keys for backwards compatibility — it is *not* an action list.
- Moods come from `RigThu.EXPRESSIONS` (`happy`, `excited`, `sad`, `scared`, `angry`,
  `curious`, `guilty`, `pain`, `sleepy`, …).
- Human actions are refused on animals and pet-only actions are refused on humans in
  Director plan validation.

## Wearables

Only `cone` and `bandage`, exactly as implemented by `RigThu.wear()`. No cosmetic
proxies, no CSS full-body scaling, no redrawn geometry.

## Contract for persisted animal records

```json
{
  "type": "animal",
  "baseSpecies": "dog",
  "configVersion": 1,
  "wear": [],
  "config": { "colors": { "fur": "#7a4b2a" }, "shape": { "headSize": 1.2 } }
}
```

`id`, `name`, `group`, timestamps and `version` come from the existing V2 CRUD.
The stable custom ID is **never** passed to `createPet()`; the Scene compiler resolves
`animal: <id>` to `species: <baseSpecies>` plus the saved config snapshot before calling
the upstream compiler.

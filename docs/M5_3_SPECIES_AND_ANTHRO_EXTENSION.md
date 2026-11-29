# M5.3 · Species and anthropomorphic extension boundary

## What was implemented

The Universal Builder and Library work across **all 12 native pet templates already
present in v0.81.0**, not a single hard-coded dog. Species selection is data-driven from
`VGCharacter.list().pets`; dials, colors, action lists and moods come from
`petTemplate(species)`. Adding a new species later only requires adding it to
`RigThu.LOAI` with its palette/shape — no Builder, Library, Scene or Director changes.

Custom animal records are *snapshots of a native species*, with `baseSpecies` pointing
at one of those 12 IDs. There is no `registerPet()` API in this runtime, so a custom ID
is deliberately not registered as a species.

## What was deliberately NOT implemented

| Item | Status | Reason |
| --- | --- | --- |
| New species (e.g. capybara, horse, bird) | **DEFERRED** | Explicit M5.3 scope forbids new species / rig engine rewrite. Unknown species are rejected with HTTP 400. |
| Anthropomorphic / bipedal animals | **DEFERRED — design only** | The current pet rig is quadrupedal (`KHUNG 400×330`, IK legs, tail, stance set). Making a bipedal anthro would require new geometry and a new stance/action table — a new rig, out of scope. |
| CSS full-body scale as anatomy | **REJECTED** | Existing M5.2 rule kept: no CSS transform masquerading as proportion. |
| Procedural SVG workaround | **REJECTED** | All previews go through `createPet()` / `createCharacter()`. |

## Safe extension path (for a future milestone, not this one)

1. Add species data to `RigThu.LOAI` (palette, base shape, stance overrides) and its
   action list to `RigThu.DONG_TAC`.
2. Rebuild (`python tools/build.py && node tools/v2_catalog.js`). The Builder species
   selector, Library filters, `petCapabilities`, Director context and Scene validation
   pick it up automatically — no per-species UI code.
3. Only then consider an anthro group with its own `KHUNG`, stances and action IDs, kept
   separate from `dog`/`cat`/`rabbit` so cross-kind actions stay invalid.

## Interaction boundary today

- Human characters continue to use `createCharacter()` / the M5.2 adapter.
- Animals continue to use `createPet()` with native species.
- In the Director, both may share a scene timeline (captions, camera, dialogue gaps),
  but their action and expression sets are validated separately. `givePill` requires a
  seated human and a compatible pet, as in the upstream catalog.
- Any human–animal interaction is recorded as **definition/compatibility evidence**;
  visual quality and user acceptance remain `PENDING_USER`.

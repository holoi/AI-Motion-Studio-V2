# M5.4 · Anthropomorphic capability report

**Conclusion:** the shipping runtime can be a *base* for a future anthropomorphic character, but it cannot safely render or direct one today. Status is `ANTHROPOMORPHIC_FEASIBILITY_STATUS=DESIGN_ONLY` and `ANTHROPOMORPHIC_FOUNDATION_STATUS=REQUIRES_RUNTIME_EXTENSION`. No factory, geometry, action set, production character or Builder tab was added.

## Current anatomy audit

| Part / capability | Humanoid (`RigSVG`) | Pet (`RigThu`) | Anthropomorphic gap |
| --- | --- | --- | --- |
| Head / face | Procedural head and face slots with expression anchors | Quadruped species head | No animal head silhouette that also satisfies humanoid face anchors |
| Eyes / mouth | Eye/mouth anchors and lip-sync hooks | Species eyes/mouth | Muzzle changes mouth geometry; no verified anchor mapping |
| Ears / nose | Hair/hat/side pieces; human nose | Species ears/nose in quadruped frame | No animal ear/nose slots on the humanoid frame |
| Hair | Multiple hair shapes | Not applicable | Can reuse human hair only after head geometry is settled |
| Torso / arms / legs / hands | Bipedal topology with hand shapes | Four-legged topology | Needs bipedal animal-body validation; cannot be obtained by CSS transform |
| Outfit / accessories | `mask`, `gloves`, `cap`; prop anchors | `cone`, `bandage` | Reusable in principle, but fit/sorting against tail/ears is unverified |
| Expressions | 12 human moods | 9 pet moods | Pet moods target different anchors; do not assume portability |
| Actions | 124 human IDs | 72 pet IDs | Human actions are candidates for reuse only after geometry/anchors are verified |

`characterCapabilities()` therefore reports `anthropomorphic` as `supported:false`, `rigFamily:'humanoid_compatible'`, `factory:null`, with the three concrete blockers: animal head/ear/muzzle/tail geometry slots, matching expression anchors, and bipedal topology validation. The Director context repeats this warning and plan validation rejects the unsupported strings.

## What can be reused

- Humanoid action system and timeline: walk, run-like locomotion, sit/stand, gestures, prop holding and conversation are implemented for the human rig; reuse is a **candidate**, not a visual approval.
- Existing body rig, config groups, snapshot/version model, prop system, expression system and Director pipeline.
- Existing UI patterns and catalog export for filtering actions once a real factory exists.

## What cannot be claimed now

- Converting the four-legged pet rig into a biped with CSS transforms or scale tricks.
- Gluing an animal head onto a human body without verified geometry, anchors, draw order and expression targets.
- New procedural SVG limbs, exposed joints or a rewritten skeleton engine.
- Human action approval for animal characters, or pet action approval for humanoids.
- Any Capybara, `Từ Từ Lang` mascot or production character.

## Future safe path (example: a humanized capybara)

1. **Geometry first (class B/C):** add validated humanoid-frame slots for head silhouette, ears, muzzle, fur palette and tail; define draw order and expression anchors. If topology/animation must change, this is class C and requires a core-rig extension.
2. **Factory:** expose a real `createAnthropomorphic()` (or an explicitly validated humanoid variant) with a stable ID, species, config schema, version and asset snapshot. Metadata alone is not support.
3. **Compatibility:** publish which of the 124 human actions and existing props/expressions actually animate without joint/anchor failures. Keep quadruped actions separate.
4. **QA:** validate walk, run, chair sitting/standing, prop holding, speech, expression changes and human/anthropomorphic interaction; then obtain user visual review.
5. **Only then** enable a Builder tab and Director production casting; until then the UI stays Human/Animal only.

## Decision

No core runtime change was made in M5.4. The foundation delivered here is an honest capability contract and boundary, not an anthropomorphic implementation. A future milestone must decide whether to fund the geometry/rig extension above; if not, anthropomorphic remains unsupported.

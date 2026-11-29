# Milestone 5.4 — Extensible character system & anthropomorphic foundation

**Run:** `20261129T1046Z-m54` · **Runtime:** v0.81.0 · **Local commit only, no push.**

M5.4 adds a backward-compatible identity/capability contract for characters, exposes the real runtime capabilities through the catalog and Director context, makes the Animal Builder schema-driven, and declares an honest boundary for anthropomorphic work. No new species, no Capybara/mascot, no V3/M5.5/M6, no engine rewrite and no production character were created. M5.3 evidence and the M5.2 aggregate were not modified.

## Required statuses

| Status | Value | Evidence |
| --- | --- | --- |
| `CHARACTER_TYPE_SCHEMA_STATUS` | **PASS** | `characterType` distinct from `rigFamily`; unsupported type rejected on create/save; QA `characterCapabilitySchema`, `unsupportedAnthropomorphicRejected`. |
| `RIG_FAMILY_COMPATIBILITY_STATUS` | **PASS** | `humanoid` and `quadruped` frames from shipping rig; `humanoid_compatible` advertised unsupported; Director validator rejects unknown families. |
| `SPECIES_EXTENSION_STATUS` | **PASS** | Existing `RigThu.LOAI` is the registry; native variants labelled `A_config_based` with version/snapshot; no new species claimed. |
| `ANTHROPOMORPHIC_FEASIBILITY_STATUS` | **DESIGN_ONLY** | Anatomy/anchor audit in `M5_4_ANTHROPOMORPHIC_CAPABILITY_REPORT.md`; no animation verification. |
| `ANTHROPOMORPHIC_FOUNDATION_STATUS` | **REQUIRES_RUNTIME_EXTENSION** | `characterCapabilities.types.anthropomorphic.supported=false`, no factory/geometry/actions; no Builder tab. |
| `HUMAN_BUILDER_REGRESSION_STATUS` | **PASS** | Browser `human-builder` DONE after fixing a pre-existing missing `registerCharacter` import; Human persistence QA PASS. |
| `ANIMAL_BUILDER_REGRESSION_STATUS` | **PASS** | Browser `animal-builder` DONE with cat schema: 14 colors, 7 shape dials, 51 actions, 9 moods, 2 wear items; persistence QA PASS. |
| `ACTION_COMPATIBILITY_STATUS` | **PASS** | Catalog exposes 124 human / 72 animal / 0 anthropomorphic entries with type, family, species and `PENDING_USER` visual qualification. |
| `DIRECTOR_COMPATIBILITY_STATUS` | **PASS** | Context exports both capability maps; legacy plan still valid; unsupported type/family rejected. |
| `CHARACTER_SNAPSHOT_STATUS` | **PASS** | Compile reused M5.3 QA scene; dog species, `#7a4b2a` and `headSize:1.2` survived; no ID fallback in compiled HTML. |
| `ANIMAL_RENDER_STATUS` | **PASS** | One 3.5 s native animal MP4 rendered from the reused M5.3 record/scene; `h264 1920×1080`, probe/decoding PASS. Technical only. |
| `MULTI_VOICE_DESIGN_STATUS` | **DESIGN_ONLY** | Metadata dependency shape documented; no model/API/clone/narration change. |
| `SECURITY_STATUS` | **PASS** | Unsupported records and path traversal rejected; offline browser batch had no external requests; no arbitrary code in plans. |
| `TECHNICAL_STATUS` | **PASS** | Syntax, build, catalog, targeted QA 11/11, browser QA 3/3 and render QA 6/6. |
| `VISUAL_REVIEW_STATUS` | **PENDING_USER** | Browser and MP4 checks are technical. No subjective approval was granted. |
| `USER_ACCEPTANCE_STATUS` | **PENDING_USER** | Requires user decision on future runtime extension, model/license and repository visibility. |

## QA summary

- Targeted QA: `evidence/qa-runs/20261129T1046Z-m54/verification.json` — **11/11 PASS**.
- Browser batch: `evidence/qa-runs/20261129T1046Z-m54/browser-qa.json` — **3/3 PASS** after one root-cause fix. First failing evidence is preserved as `browser-qa-attempt1.json`.
- Render smoke: `evidence/qa-runs/20261129T1046Z-m54/render-qa.json` — **6/6 PASS**; `v2/output/m54_animal_qa.mp4` (not committed). The report field-name correction did not rerun or alter the successful render.
- Static: `python -m py_compile tools/serve.py tools/v2_director.py`; `node --check` on catalog/runtime/builder module; `python tools/build.py` → `v0.81.0 · 25 modules · 8 baked configs`; `node tools/v2_catalog.js` → `20 people · 12 pets · 124 actions · 16 combos`.
- No full regression, no M0–M5.2 rerender, no repeated PASS tests after unchanged dependencies.

## Questions answered

1. **Can a species be added by config?** Only as an A-class variant of an existing native species (`RigThu.LOAI` entry + versioned config snapshot). It is not a new species.
2. **When is geometry needed?** When a species needs new drawing slots/artwork (class B), e.g. animal ears/muzzle/tail on a humanoid frame. That requires a runtime extension.
3. **When is a separate rig needed?** When topology or the animation contract differs (class C), e.g. verified bipedal animal locomotion. No generic CSS transform or skeleton rewrite was attempted.
4. **Can the humanoid runtime be reused for anthropomorphic characters?** It is a plausible base and its actions/timeline/props/expressions are reuse candidates, but without geometry slots, anchors and bipedal validation it is not supported.
5. **Which actions are reusable?** For real supported characters: 124 human IDs and 72 pet IDs remain separate. For future anthropomorphic characters, human actions are candidates only; none are approved until runtime and visual QA.
6. **What limits remain?** No animal head/ear/muzzle/tail slots on humanoid frame, no matching expression anchors, no bipedal topology validation, no anthropomorphic factory, no visual qualification, no new species.
7. **Future humanized Capybara path?** Add validated geometry/anchors (B/C), expose a real factory with version/snapshot, verify action/prop/expression compatibility and human interaction, then enable UI/Director and request user review. Nothing Capybara-specific was created.
8. **Is a core runtime change needed?** Not for A-class variants. Yes for anthropomorphic geometry (B) or topology/animation (C); M5.4 deliberately made no core rig change.
9. **What was actually implemented?** Type/family metadata and validation, capability/catalog/Director exports, schema-driven Animal Builder controls, unsupported-type rejection, versioned snapshots and one native animal render smoke.
10. **What is design only?** Anthropomorphic support, multi-voice binding and the future geometry/rig extension path. Metadata or documentation is never presented as implementation.

## Handoff

Required documents: `docs/MILESTONE_5_4_FINAL_REPORT.md`, `docs/qa/milestone-5-4-verification.json`, `docs/M5_4_EXTENSIBLE_CHARACTER_ARCHITECTURE.md`, `docs/M5_4_ANTHROPOMORPHIC_CAPABILITY_REPORT.md`. Changes are staged/committed locally only. Do not push until repository visibility and ONNX model redistribution license are confirmed by the user.

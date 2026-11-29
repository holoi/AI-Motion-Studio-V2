# Milestone 5.3 — Universal Character & Animal Builder · Final report

**Run:** `20261129T1019Z-m53` · **Runtime:** v0.81.0 · **Local commit only, no push.**

## Scope delivered

Universal Builder/UI, animal persistence and library, native pet preview, animal action
catalog, Scene compile integration and Director integration for the 12 native pet
templates already in the runtime. Human Builder behavior and V2 visual shell (Dark Mode,
sidebar, page style) are preserved. No new species, no new rig, no V3/M6 work.

## Required statuses

| Status | Value | Evidence |
| --- | --- | --- |
| `HUMAN_BUILDER_REGRESSION_STATUS` | **PASS** | Human Builder browser page reached `DONE`; M5.2 adapter/config path unchanged for human records; syntax + build passed. |
| `ANIMAL_RUNTIME_CONTRACT_STATUS` | **PASS** | `createPet()` / `RigThu.LOAI` / `SHAPE_RANGE` / `DONG_TAC` / `STANCE` / `WEARABLES` read from shipping runtime; see `M5_3_ANIMAL_RUNTIME_CAPABILITIES.md`. |
| `ANIMAL_BUILDER_STATUS` | **PASS** | Human/Animal selector, 12 native species, runtime colors/shapes, cone/bandage, zoom/reset, save/edit/duplicate. Browser `animal-builder` page reached `DONE`. |
| `ANIMAL_PREVIEW_STATUS` | **PASS (technical)** | `mountPet()` → `createPet()` with real config; browser animal page and `wagTail` deep-link action preview reached `DONE`. No visual approval implied. |
| `ANIMAL_PERSISTENCE_STATUS` | **PASS** | Create/reload/invalid-species/invalid-shape/traversal checks all PASS; atomic CRUD + thumbnail/trash/restore reused. |
| `CHARACTER_LIBRARY_STATUS` | **PASS** | Human/Animal, source, species-group filters; animal thumbnails, metadata and dynamic action preview; 33 cards rendered in browser. |
| `ANIMAL_ACTION_CATALOG_STATUS` | **PASS** | 72 unique pet action IDs, 3 groups, 12 capability blocks; `petActions` legacy field kept as group keys. |
| `ANIMAL_SCENE_INTEGRATION_STATUS` | **PASS** | `animal: <stable id>` normalized to native `species + config` snapshot; compiled fixture contains `species: "dog"` and no custom ID. |
| `ANIMAL_DIRECTOR_INTEGRATION_STATUS` | **PASS** | Context exports `customAnimals`, `animalTemplates`, `petActions`, instructions list stable IDs; legacy and animal plans validate; human action on animal rejected. |
| `HUMAN_ANIMAL_INTERACTION_STATUS` | **PARTIAL** | Shared timeline and compatibility validation verified at definition level; visual interaction not reviewed. |
| `NEW_SPECIES_EXTENSION_STATUS` | **DEFERRED (out of scope)** | No new species added; unknown species rejected. |
| `ANTHROPOMORPHIC_EXTENSION_STATUS` | **DEFERRED (design only)** | Requires a new rig/geometry; see `M5_3_SPECIES_AND_ANTHRO_EXTENSION.md`. |
| `RENDER_STATUS` | **NOT_RUN** | Scene compile with real Chrome timing passed; full video render was not run inside this time budget. No render artifact claimed. |
| `SECURITY_STATUS` | **PASS** | Path traversal rejected; reserved IDs, strict ID regex, species/shape/hex validation, no JS eval from JSON, local-only server. |
| `TIMEOUT_POLICY_STATUS` | **PASS** | Strict per-task timeouts, one fix-and-retry per cause, no background heavy QA, no infinite polling. |
| `TECHNICAL_STATUS` | **PASS** | Python/Node syntax checks, `python tools/build.py`, `node tools/v2_catalog.js`, 10/10 targeted QA checks, 4/4 browser pages. |
| `VISUAL_REVIEW_STATUS` | **PENDING_USER** | Screenshots saved under the evidence run; no self-approval of visual quality. |
| `USER_ACCEPTANCE_STATUS` | **PENDING_USER** | Not self-granted. |

## Verification evidence

- `docs/qa/milestone-5-3-verification.json` (mirror of the run file)
- `evidence/qa-runs/20261129T1019Z-m53/verification.json`
- `evidence/qa-runs/20261129T1019Z-m53/animal-scene.json`, `compiled/`
- `evidence/qa-runs/20261129T1019Z-m53/{human-builder,animal-builder,animal-action,library}.png`

Targeted QA results: `animalCreate`, `animalReload`, `invalidSpeciesRejected`,
`invalidShapeRejected`, `pathTraversalRejected`, `sceneCompile`, `contextExport`,
`directorLegacyPlan`, `directorAnimalPlan`, `directorInvalidActionRejected` — **10/10 PASS**.

## Fixes made during QA (root causes, not test weakening)

1. `serve.py`: added runtime-equivalent pet shape range validation and animal record
   fields; out-of-range `shape.headSize` is now rejected.
2. `v2_scene_build.py`: included `petActionIds` in the upstream action set.
3. `v2_director.py`: custom animal IDs are listed in instructions; pet/human actions and
   expressions are validated per kind; catalog fixture hash aligned with the exported catalog.
4. `scene.py`: headless Chrome resolution fallback on Windows (`sh` is unavailable there).
5. `v2/builder.html`: fixed profile response handling and skipped colour dials that the
   species template does not expose.

M5.2's stale aggregate report (`REGRESSION_STATUS=FAIL`) was **not** edited — it is out of
scope and must not be forced to PASS. Fixture B remains `PARTIAL`.

## Repository state

Changes committed locally only. `origin/backup/m5.2-wip` remains at `f3e2823`; no push,
no force push, no history rewrite. The two ONNX model files with unverified redistribution
license were not pushed.

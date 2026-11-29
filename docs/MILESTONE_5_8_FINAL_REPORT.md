# M5.8 — Final Report: Anthropomorphic Character Runtime

- Run: `m5-8-20261129_1923` · started `19:17:53` · evidence closed before `19:47:53`.
- Baseline: `079793d — M5.7: extensible voice registry and library foundation`.
- Implementation: `B_geometry_extension` on the native `RigSVG` humanoid. No new engine, no V3/M5.9/M6, no push.
- QA character: `qa_anthro_capybara`, profile `capybara`, contract `m5-8-anthro/1`.
- The capybara is a **QA-only biped geometry prototype**, not a mascot or official Từ Từ Lang design.

## What shipped

1. `runtime/rig-anthro.js` — geometry-only adapter. It replaces head/face drawing slots and proportions; the skeleton, action scheduler, mouth channels, expression channels, props, camera, and timeline remain native `RigSVG`.
2. `runtime/index.js` — `createAnthropomorphic()`, `assertAnthropomorphicAction()`, capability exports, stable QA ID registration, and rebuilt catalog fields.
3. `v2/builder.html` — third character mode “Động vật nhân hóa · Biped geometry” with verified profile(s), fur/eye/top colours, head/torso/leg/eye controls, outfit, compatible actions/moods, and record load/save path.
4. `tools/serve.py` — library/API accepts `anthropomorphic` only with `geometryProfile=capybara`; rejects `baseSpecies` and `definition` on such records.
5. `tools/v2_director.py` and `tools/scene.py` — Director context, plan validation, and Scene Compiler resolve the stable anthropomorphic ID. Incompatible actions such as `bark` are rejected.
6. Rebuilt `dist/character.iife.js`, `dist/character.slim.js`, and regenerated `v2/data/catalog.json` from the real runtime.

## Runtime evidence

Real Chrome headless probes in `docs/qa/m5-8-20261129_1923/`:

| Action | Category | Expression | Status |
|---|---|---|---|
| `idle` | idle/posture | — | `PASS_RUNTIME` |
| `march` | locomotion | — | `PASS_RUNTIME` |
| `wave` | gesture | — | `PASS_RUNTIME` |
| `speak` | speech | `happy` | `PASS_RUNTIME` |
| `sitDown` | posture | — | `PASS_RUNTIME` |
| `standUp` | posture | `sad` | `PASS_RUNTIME` |

Every probe returned `characterType=anthropomorphic`, `rigFamily=humanoid_compatible`, `geometryProfile=capybara`, native frame `0 0 400 470`, 124 native person actions exposed, and all checked face/body slots present. Mouth channel measured `mieng≈0.12`. Screenshots are in `docs/qa/m5-8-20261129_1923/samples/`.

One retry occurred: the first `speak` probe passed a duration where native `speak(text, dur)` expects text. The QA page was fixed, and the single retry passed (`config=0`, same native definition). No engine code was changed for it.

## Builder, persistence, and library

- Builder URL `v2/builder.html?id=qa_anthro_capybara` → `<title>DONE</title>`, hidden notice, screenshot `builder-anthro.png`.
- Record: `v2/data/characters/qa_anthro_capybara.json`; config snapshot: `configs/qa_anthro_capybara.json`.
- `GET /api/v2/characters/qa_anthro_capybara` returned the stable ID, type `anthropomorphic`, `rigFamily=humanoid_compatible`, `geometryProfile=capybara`, `configVersion=1`, and live config.
- Library screenshot: `docs/qa/m5-8-20261129_1923/library-anthro.png`.
- Limitation: reload proof is for the registered QA stable ID. Arbitrary new anthro IDs are not auto-registered by the protected generated `characters/v2-records.js` in this milestone.

## Director and Scene integration

- QA project fixture `m5_pm58anthroqa` was copied from `m5_p26def00b958`; the original fixture was not overwritten.
- Exported context: `v2/data/director/projects/m5_pm58anthroqa/context.json`, revision `1:29ac7891aab35ae0`.
- Plan: `docs/qa/m5-8-20261129_1923/m5-8-director-plan.json`; validation: `ok=true`, zero errors.
- Negative validation: replacing `wave` with `bark` was rejected with `bark is not runtime-verified for anthropomorphic 'capybara'`.
- Real compile: `v2/scenes/m4_m5_pm58anthroqa_s1.json` and composition `v2/scenes/m4_m5_pm58anthroqa_s1`; `ok=true`, 3 characters, 17 script entries, no build problems.
- Compile timing is `PARTIAL`: the compiler measured drift for the five planned actions. This is timing evidence only; no MP4 was rendered.

## Capability and status index

Full machine-readable evidence: `docs/qa/milestone-5-8-verification.json`.

| Status | Value |
|---|---|
| `ANTHROPOMORPHIC_RUNTIME_STATUS` | `PASS_RUNTIME` |
| `ANTHROPOMORPHIC_GEOMETRY_STATUS` | `PASS_RUNTIME_PENDING_USER_VISUAL` |
| `ANTHROPOMORPHIC_BUILDER_STATUS` | `PASS_QA` |
| `CHARACTER_PERSISTENCE_STATUS` | `PASS_QA_FOR_QA_ID` |
| `CHARACTER_LIBRARY_STATUS` | `PASS_QA` |
| `NATIVE_ACTION_COMPATIBILITY_STATUS` | `PASS_LIMITED_6_ACTIONS` |
| `EXPRESSION_STATUS` | `PASS_LIMITED_5_EXPRESSIONS` |
| `SPEECH_ANIMATION_STATUS` | `PASS_NATIVE_MOUTH_CHANNEL_NO_PHONEME` |
| `PROP_COMPATIBILITY_STATUS` | `INHERITED_NOT_SEPARATELY_PROBED` |
| `SCENE_INTEGRATION_STATUS` | `PASS_COMPILED_TIMING_PARTIAL` |
| `DIRECTOR_INTEGRATION_STATUS` | `PASS_WITH_NEGATIVE_REJECTION` |
| `SPECIES_EXTENSION_STATUS` | `PASS_ONE_PROFILE_OTHERS_BLOCKED` |
| `HUMAN_REGRESSION_STATUS` | `CATALOG_SMOKE_ONLY` |
| `ANIMAL_REGRESSION_STATUS` | `CATALOG_SMOKE_ONLY` |
| `RENDER_STATUS` | `NOT_RUN` |
| `SECURITY_STATUS` | `PASS_STATIC_AND_PLAN_VALIDATION` |
| `TIMEOUT_POLICY_STATUS` | `PASS_ALL_COMMANDS_BOUNDED` |
| `TECHNICAL_STATUS` | `PASS_WITH_DECLARED_LIMITATIONS` |
| `VISUAL_REVIEW_STATUS` | `PENDING_USER` |
| `USER_ACCEPTANCE_STATUS` | `PENDING` |

## Boundaries and non-claims

- Only `capybara` and six runtime-probed actions are enabled. There is **no** blanket 124-action anthropomorphic compatibility claim.
- No CSS rotation/scale quadruped conversion and no V1 procedural limb recreation.
- No phoneme-level lip-sync. Speech uses native `speak` mouth channels.
- Props/wear are inherited from `createCharacter()` but were not separately runtime-probed.
- Visual approval is not granted by runtime probes or screenshots: `PENDING_USER`.
- M5.7 voice foundation is unchanged: fingerprints `minhquang=2481d5fb…`, `ngochuyen=f494be65…`, sample rate `22050`; no Southern voice added, `VOICE_EXPANSION_STATUS=BLOCKED`.
- `characters/v2-records.js` remains user-owned and unstaged.

## Evidence index

- `docs/qa/milestone-5-8-verification.json` — consolidated status/capability matrix.
- `docs/qa/m5-8-20261129_1923/` — DOM probes, screenshots, Builder/Library screenshots, Director plan/validation/negative validation/compile report, and QA scripts.
- `docs/M5_8_ANTHROPOMORPHIC_RUNTIME_GUIDE.md` — usage and constraints guide.

Commit: local only. No push.

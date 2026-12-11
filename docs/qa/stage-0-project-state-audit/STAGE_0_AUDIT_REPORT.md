# STAGE 0 — PROJECT STATE AUDIT & SAFE HANDOFF

**Date:** 2026-12-04  
**Workspace:** `D:\AI-Motion-Studio-V2`  
**Mode:** read-only audit; no implementation, no test rerun, no render, no cleanup, no commit, no push.  
**Only artifact written by this stage:** this report.

## 0. Method and document availability

The audit used read-only Git inspection, file reads, manifest/hash verification, and ZIP member inspection. No source, runtime, character record, scene, project, render artifact, audio asset, or prior evidence file was modified.

Required documents checked in order:

| Required document | Result |
|---|---|
| `HANDOFF_FOR_NEXT_AI.md` | **NOT_FOUND** at repository root |
| `PROJECT_ROADMAP_TO_COMPLETION.md` | **NOT_FOUND** at repository root |
| `docs/M5_9_CURRENT_STATE.md` | Found |
| `docs/M5_9_MOTION_QUALITY_REPORT.md` | Found |
| M5.9-referenced evidence | Found and checked |
| RECOVERY-04 / RECOVERY-05 corrections | Found and checked |
| Visual Review 01 / Preflight Correction | Found and checked |
| ACTION & UI REPAIR 01 | Found and checked |
| EXPRESSION RUNTIME REPAIR 01 | Found and checked |
| `docs/PROJECT_STATUS.md` | Found and checked |

No replacement was invented for the two missing root documents. Surrogate inputs were `docs/M5_CHATGPT_WEB_HANDOFF.md`, `docs/qa/recovery-05-evidence-correction/ROADMAP_HANDOFF.md`, and the M5.9 state documents. Those surrogates are not treated as a substitute for a maintained roadmap.

## A. Repository snapshot

### A.1 Git state

| Item | Actual value |
|---|---|
| Branch | `master` |
| HEAD | `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` |
| HEAD subject | `Maintenance 03: run-owned QA scratch and read-only Storage Manager` |
| HEAD changed during audit | No |
| Tracked modified | 16 |
| Staged | 0 |
| Deleted tracked files | 0 |
| Untracked files | 1,915 at snapshot; 1,916 including this report |
| Untracked porcelain entries | 453 at snapshot; 454 including this report |
| Total `git status --short` entries | 469 at snapshot (16 modified + 453 untracked entries); 470 including this report |
| Unstaged diff | 836 insertions, 80 deletions |
| Staged diff | none |
| Commit / push / reset / clean / restore performed | none |

Line-ending warnings were emitted for several files. These are Git working-copy warnings, not content mutation.

### A.2 Modified tracked files

| File | Change area inferred from diff |
|---|---|
| `characters/v2-records.js` | Adds two QA character records (`u_animal_m54_qa1` cat, `u_human_m54_qa1` human) |
| `dist/character.iife.js` | `captions.limit` option; `conversation` returns `rigs` |
| `dist/character.slim.js` | Same `captions.limit` and `rigs` changes |
| `docs/M5_CHATGPT_WEB_HANDOFF.md` | Handoff/status text |
| `modules/voice/backend/config.py` | Maintenance 04 preview-cache limits |
| `modules/voice/backend/main.py` | Imports `m4_storage_lifecycle`; preview retention |
| `runtime/index.js` | Exports `isCombo` |
| `runtime/rig-svg.js` | Blink/eye fix, walk/leg changes, `UI_EXPRESSIONS`, `supportsExpression`, `setExpression` |
| `runtime/rig-thu.js` | Native pet `surprised`, `UI_EXPRESSIONS`, `supportsExpression`, `setExpression` |
| `tools/serve.py` | Imports `m4_storage_lifecycle`; lifecycle endpoint; render cleanup |
| `v2/builder.html` | Expression group, action locks, timeline stop/reset, preview re-apply |
| `v2/library.html` | Expression group, shared `applyExpression`, reset on selection |
| `v2/scene.html` | Combo expansion, context gating, prop previews, transport |
| `v2/shared.js` | `stopRigTimeline`, expression API, preview mappings |
| `v2/shell.css` | Expression active state, Scene grid/timeline/action wrapping |
| `v2/storage.html` | Maintenance 04 lifecycle/storage UI |

### A.3 Pre-existing vs recent changes

Exact authorship cannot be proven from the working tree alone. Classification below is based on diff content, not on timestamps alone.

| Workstream | Files | Classification |
|---|---|---|
| Expression runtime repair | `runtime/rig-svg.js`, `runtime/rig-thu.js`, `v2/shared.js`, `v2/library.html`, `v2/builder.html`, `v2/shell.css` | Recent, documented in EXPRESSION RUNTIME REPAIR 01 |
| Action/UI repair | `v2/scene.html`, `v2/shared.js`, `v2/shell.css`, `runtime/rig-svg.js`, `runtime/rig-thu.js` | Recent, documented in ACTION & UI REPAIR 01 |
| Maintenance 04 storage/voice | `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `tools/serve.py`, `v2/storage.html` | Recent maintenance work |
| Character/dist changes | `characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js` | Pre-existing relative to the latest expression task; captured with hashes, not edited in Stage 0 |
| Handoff text | `docs/M5_CHATGPT_WEB_HANDOFF.md` | Pre-existing working-tree change |

Recorded hashes for protected character/dist files:

| File | SHA-256 |
|---|---|
| `characters/v2-records.js` | `d97e76cdea29123f4f3ea64e786f27ee8be9cf29a3c3a22d09558e0be5c3075c` |
| `dist/character.iife.js` | `421e8e396a8bdbaa76e31eeb26a913a10e6c836373ce6d623f9742b69f5046d7` |
| `dist/character.slim.js` | `e504fa09543f06cdd2ecef242518e8123f5da1f3dfbc09651528ee1c86fee05e` |

### A.4 Untracked files and evidence

- 1,915 untracked files were present at snapshot time (1,916 including this report) across QA evidence, protected operational data, caches, and temporary outputs. They were not deleted, moved, or regenerated.
- The prior snapshot recorded 1,914 untracked files. The single increase is `docs/qa/expression-runtime-repair-01 (2).zip` (17,636,209 bytes, SHA-256 `ba67c22f1ee6063395497bc77e76039e66ef006a4f9b89f1d9ea8f6e13460b82`).
- The duplicate archive contains the same 183 members and identical member content as `docs/qa/expression-runtime-repair-01.zip`; the only structural difference is a top-level `expression-runtime-repair-01/` directory wrapper. It is untracked and was not used as canonical evidence.
- Canonical expression archive: 183 members, CRC PASS, SHA-256 `b13aea8b3f690dfec512c5252ba5131cc5011411d882dccf796d162457a268a3`.

## B. M5.9 status

M5.9 is **not an overall pass**. The original probe is technically valid, but its motion quality is partial and it was superseded by later M5.10–M5.14 work. Visual review and user acceptance do not exist.

### B.1 M5.9 categories

| Category | Actual measured evidence | Status |
|---|---|---|
| Root motion | Human walk: 60 frames / 1.97 s, root `0→140`, root dx max `9.57`, head dx max `6.365`. Animal walk: 39 frames / 1.9 s, root total `120`, root step max `4.8`, head step max `3.6`. Anthro march: 81 frames / 2.67 s, root `0`, head dx max `3.365`. Later M5.11 peak `324.0 u/s` versus target `≤319`; M5.12 exact-60fps peak `325.13 u/s`. | **PARTIAL** |
| Foot contact | M5.9 stance absolute dx mean `0.903 px`, max `12.71 px`, sum `46.03 px`; final interval `dx_sum = -4.93 px`; ground sole y `312.92`, contact band `1.0 px`. M5.10 near drift `0.01 px` right/left, far clearance `3.16/3.08 px`. M5.12 fallback failures: `walk_short` near drift `7.2739 px`, `walk_cross_side` near drift `5.2102 px`, far clearance `0.0`. | **PARTIAL** |
| Foot sliding | M5.9 stance values above; M5.10 stance mean `0.699/0.537 px`, max `8.19/3.67 px`; M5.11 mean `0.674/0.434 px`, max `8.49/4.17 px`. M5.13 foot slip is PARTIAL and contact detection varies with tolerance. M5.14 reports `sensitivity.stable=False` for all six runs across `0.5/1.0/1.5 px` bands. | **PARTIAL / UNSTABLE** |
| Action transition | Transition probe: 112 frames / 5.55 s, root total `120`, root step max `16.28`, head step max `10.755`, pose step max `13.63`, no empty heads. M5.10 reports exact transition endpoints. | **PASS (technical probe)** |
| Rig / hierarchy | Humanoid, anthropomorphic, and pet rigs were exercised; no empty heads were reported. Human head dx max `6.365`; anthropomorphic `3.365`; animal `3.6`. | **PASS (technical probe)** |
| Visual quality | No preview video and no contact sheet exist; only `runtime-motion-probe.png`. No human visual verdict exists. | **PENDING_USER** |

### B.2 M5.9 status separation

| Status field | Value | Basis |
|---|---|---|
| `TECHNICAL_STATUS` | **PASS** | Probe ran and produced the recorded state/geometry values |
| `MOTION_QUALITY_STATUS` | **PARTIAL** | Root velocity target misses; contact and slide metrics unstable in later probes |
| `VISUAL_REVIEW_STATUS` | **PENDING_USER** | No visual review of motion |
| `USER_ACCEPTANCE_STATUS` | **PENDING_USER** | No user verdict |

### B.3 Required corrections to historical claims

- The old M5.9 settle figure of `4.93 px` is **not the total settle**. M5.10 corrected the total to `16.56 px` (`11.63 px` leg-neutral plus `4.93 px` yaw). Both values must be stated with their scope.
- M5.9, M5.10/M5.11, and M5.12 velocity numbers are **not directly comparable**: M5.9 was sampled at 30 fps, M5.10/M5.11 at 60 fps, and M5.12 on an exact 60 fps grid. M5.11’s rounded/uneven dt produced `324.0 u/s`; M5.12 measured `325.13 u/s`.
- M5.14’s technical run exit `0` means the validator ran. It does **not** mean motion quality passed, because every sampled sensitivity check reported `stable=False` and the anchors are geometric proxies.
- `docs/M5_14_CURRENT_STATE.md` contains a recommendation for an M5.15. **No M5.15 was created**, and this audit does not authorize one.

## C. Recent work status

| Workstream | Actual result | Evidence | Status |
|---|---|---|---|
| RECOVERY-04 evidence verification | Speak/point technical checks partial; visual and user review pending; no source changes | `docs/qa/recovery-04-evidence-verification/EVIDENCE_VERIFICATION_REPORT.md` | **PARTIAL** |
| RECOVERY-05 correction | Corrected RECOVERY-04: all five speak seek images identical (`c6c4748d…`), all five point seek images identical (`a8e7fd4d…`), point duration `2.05 s` not `2.2625 s`; no `buildSteps()` chain; network `NOT_VERIFIED` | `docs/qa/recovery-05-evidence-correction/RECOVERY_05_REPORT.md` | **CORRECTED / PARTIAL** |
| Visual Review 01 | 10 review items; all `PENDING_USER`; neutral deliberately excluded; no submitted result | `docs/qa/visual-review-01/VISUAL_REVIEW.md`, `VISUAL_REVIEW_RESULTS.template.json` | **PENDING_USER** |
| Visual Review 01 preflight correction | 34/34 form checks; corrected Nod/Wave/expressions; package 47 members, 2,873,687 bytes, SHA-256 `19ac078fc068c4157b70aadbaf8ae072385a95492992198a77ed0099e340324a`; 10 items still `PENDING_USER` | `docs/qa/visual-review-01-preflight-correction/PREFLIGHT_CORRECTION_REPORT.md` | **PENDING_USER** |
| ACTION & UI REPAIR 01 | Library `52/52` sampled actions; Builder 154 displayed / 148 active / 6 gated; Scene 157 rows / 114 active with motion / 43 context-gated; catalog as a whole partial. Scene build blocked with `0` voice lines; save-to-disk not exercised | `docs/qa/action-ui-repair-01/*` | **PARTIAL** |
| EXPRESSION RUNTIME REPAIR 01 | Persistent five-expression runtime implemented for five sampled rigs; Library and Builder tested separately; exact neutral reset; six actions preserve a held expression; all profiles not tested; Scene remains transient and has no neutral | `docs/qa/expression-runtime-repair-01/*` | **PARTIAL (technical pass on sampled set)** |

### C.1 Status contradictions found

| Contradiction | Resolution used in this audit |
|---|---|
| `docs/PROJECT_STATUS.md` Section D lists 10 modified tracked files, while Git reports 16 | Git is authoritative: **16 modified**. Section D is stale. |
| Section A says Action Catalog `PASS (data/load)`, while Section L says catalog as a whole `PARTIAL` | Both are retained with scope: **data/load PASS**; **runtime catalog PARTIAL** because 43 Scene rows were context-gated and not independently previewed. |
| Older documents say Neutral `MISSING_IN_UI`; later expression work implements Neutral in Library/Builder | Current scope: **Neutral implemented in Library and Builder for the five sampled rigs**; **Scene still has no Neutral**. Old statements are historical. |
| `docs/M5_CHATGPT_WEB_HANDOFF.md` older text says `VISUAL_REVIEW_STATUS=PARTIAL` and `USER_ACCEPTANCE_STATUS=PARTIAL` | Current templates and reports say **PENDING_USER**. Current evidence prevails. |
| M5.14 document recommends M5.15; user instructions forbid M5.15 | **No M5.15 exists and none will be created** in this stage. |

### C.2 Evidence integrity

| Package | Manifest result | Archive result |
|---|---|---|
| ACTION & UI REPAIR 01 | 96 declared, 0 missing, 0 hash mismatch | 103 members, CRC PASS, SHA-256 `13929d03ce6965917a1a0218e9c2d4cd8b8c9935ba3b0f35b27566b56faf7d6b` |
| EXPRESSION RUNTIME REPAIR 01 | 182 declared, 0 missing, 0 mismatch | 183 members, CRC PASS, SHA-256 `b13aea8b…` |
| Visual Review 01 | 60 declared, 0 missing, 0 mismatch | Package not re-zipped in this stage |
| Visual Review 01 corrected | — | 47 members, CRC PASS, SHA-256 `19ac078fc068c4157b70aadbaf8ae072385a95492992198a77ed0099e340324a` |
| RECOVERY-05 | 23 declared, 0 missing, 0 mismatch | 24 members, CRC PASS, SHA-256 `2c22ae5ee3020cecfee897bf05a1381f53b8247cd2163d2fdbaae4addaf44bd0` |
| RECOVERY-04 | — | 36 members, CRC PASS, SHA-256 `d13e3b045ad5cb50092d1f5987c6c75869c01e0a163a82eece361abf6d6da6bc` |

No submitted Visual Review result exists. Both available result files are templates with `status=PENDING_USER`, 10 items, and no verdicts.

## D. Protected data

Measured read-only; no protected file was written, moved, deleted, or regenerated.

| Protected path | Files | Bytes |
|---|---:|---:|
| `v2/scenes` | 1,627 | 145,268,082 |
| `v2/render` | 482 | 252,900,435 |
| `v2/projects` | 394 | 65,253,371 |
| `v2/data` | 188 | 16,458,618 |
| `evidence/qa-fixtures` | 68 | 10,572,414 |
| `tmp` | 668 | 292,947,769 |
| `docs/qa` | 1,173 | 130,038,132 |

Protected categories not modified by this audit also include `characters/v2-records.js`, `dist/character.*.js`, runtime rig/action code, action/expression presets, Director schema/context/plan, compile/render artifacts, audio/SRT/audio-timeline, MP4 files, voice models/registry/config/license/NOTICE/`.venv`, QA archives, Git history, caches, and all prior evidence.

## E. Next blocker

### E.1 Selected blocker

**`USER_VISUAL_REVIEW_AND_ACCEPTANCE_PENDING`**

The current build has measurable technical work but no human visual verdict and no user acceptance. That is the single blocker that cannot be resolved by more code, more probes, or more internal status documents.

Specific gaps:

1. The existing Visual Review 01 package covers 10 older items and explicitly excludes neutral. It was created **before** persistent Library/Builder expressions existed.
2. No submitted review result exists for the current five-expression Library/Builder work. The only result files are `PENDING_USER` templates.
3. ACTION & UI REPAIR 01 and EXPRESSION RUNTIME REPAIR 01 both end in `VISUAL REVIEW PENDING` and `USER ACCEPTANCE PENDING`.
4. M5.9/M5.10/M5.11/M5.12/M5.13/M5.14 motion metrics are partial or unstable, but **metrics cannot substitute for user visual acceptance**. Running more metric probes would not clear the human-owned gate.

### E.2 Smallest necessary next step

A read-only **Stage 1 user visual review session** on the current build, covering at minimum:

- Library: human, anthropomorphic capybara, dog, cat, rabbit; five expressions including neutral reset; one action with a held expression.
- Builder: the same five modes; expression reset on character/mode/species change; expression preservation after outfit/hair re-mount.
- Existing 10 Visual Review 01 items, so the older package is not silently bypassed.
- A submitted result file with an actual user verdict, not a template.

No implementation is required to perform this review. No code decision should be taken before the verdict, because the highest-value uncertainty is visual acceptance, not another metric.

### E.3 Why not M5.11/M5.14 first

- M5.11 root velocity is a real technical miss (`324.0 u/s` versus `≤319`) but is a secondary stabilization target.
- M5.14 contact sensitivity is unstable, but it is a validator/measurement problem, not a user-facing acceptance result.
- Starting either before the visual verdict risks changing motion behavior that the user has not yet judged, which would invalidate the review baseline.

If the user explicitly defers visual review, the next technical candidate is M5.11 root-velocity and contact stabilization, followed by M5.12/M5.14 tolerance work. That is a fallback, not this audit’s selected blocker.

### E.4 What this audit did not do

- No feature implementation.
- No edit to `runtime/rig-svg.js`, `runtime/rig-thu.js`, `v2/shared.js`, character records, action/expression presets, Director schema, renderer, or audio pipeline.
- No full test suite, full render, cleanup, server restart, or distribution regeneration.
- No retry of M5.12–M5.14.
- No deletion or overwrite of protected data or prior evidence.
- No commit, no push, no M5.15.

## F. Final status block

```text
STAGE_0_STATUS=COMPLETE
M5_9_STATUS=PARTIAL
MOTION_QUALITY_STATUS=PARTIAL
ACTION_CATALOG_STATUS=PARTIAL
EXPRESSION_RUNTIME_STATUS=PARTIAL
VISUAL_REVIEW_STATUS=PENDING_USER
AUDIO_REVIEW_STATUS=NOT_RUN
USER_ACCEPTANCE_STATUS=PENDING_USER
NEXT_RECOMMENDED_STAGE=STAGE_1_USER_VISUAL_REVIEW_AND_ACCEPTANCE
NEXT_SINGLE_BLOCKER=USER_VISUAL_REVIEW_AND_ACCEPTANCE_PENDING
REASON=Technical motion/action/expression work is measured but no human visual verdict or user acceptance exists; the current Visual Review package predates persistent Library/Builder expressions and covers only 10 older items, so neither more metrics nor internal reports can clear the gate.
FILES_ALLOWED_FOR_NEXT_MILESTONE=docs/qa/stage-1-user-visual-review/** (documentation and review-result files only); no runtime, source, character, scene, render, audio, dist, or prior-evidence files.
PROTECTED_FILES=characters/v2-records.js; dist/character.iife.js; dist/character.slim.js; runtime/rig-svg.js; runtime/rig-thu.js; runtime/index.js; v2/shared.js; v2/builder.html; v2/library.html; v2/scene.html; v2/shell.css; v2/storage.html; modules/voice/**; tools/serve.py; v2/projects/**; v2/scenes/**; v2/render/**; v2/data/**; evidence/**; tmp/**; docs/qa/action-ui-repair-01/**; docs/qa/expression-runtime-repair-01/**; docs/qa/visual-review-01/**; docs/qa/visual-review-01-preflight-correction/**; docs/qa/recovery-04-evidence-verification/**; docs/qa/recovery-05-evidence-correction/**; all audio, SRT, timeline, MP4, voice-model, license, NOTICE, .venv, cache, and Git-history data.
```

### Final statement

- M5.9 is **not** marked PASS overall.
- Motion quality is **PARTIAL**, not visually accepted.
- Action catalog is **PARTIAL**: data/load passes, but 43 Scene rows remain context-gated and not independently previewed.
- Expression runtime is **PARTIAL**: technical pass on five sampled rigs in Library and Builder separately; all profiles and all species are not tested; Scene remains transient and has no neutral.
- Visual Review and User Acceptance remain **PENDING_USER**.
- No M5.15 was created. No commit or push was made.

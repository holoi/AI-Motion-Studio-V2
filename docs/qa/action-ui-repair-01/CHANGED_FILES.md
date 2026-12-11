# Changed files — ACTION & UI REPAIR 01

Baseline HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (branch `master`).
No commit, push, reset, clean, restore, or checkout was performed.

## Source changes made by this task

| File | Change |
| --- | --- |
| `runtime/index.js` | Re-export `isCombo` so Scene can expand combos before runtime dispatch. |
| `v2/shared.js` | Added `stopRigTimeline()` and call it from `mount`, `mountPet`, `mountAnthropomorphicRecord`, and `play()`; `mount()` now forwards `items`/`itemsHidden`; preview argument map for `face`, `speak`, `point`, `express`, `hide`, `leanOnLeg`, `tugOfWar`. |
| `v2/builder.html` | Stop the previous preview timeline on every mount, including the direct anthropomorphic branch; species/stance/cone action locks with explicit reasons; removed duplicated eyebrow and long technical paragraph (help retained as H1 tooltip); favicon. |
| `v2/scene.html` | Import `isCombo`/`expandCombo`; prop-aware preview step expansion and `@context` resolution; per-action preview support gating with reasons (`Cần bối cảnh`); stop stale preview before gating/starting; clear stale notices; expression face framing; header cleanup; truthful loaded-count notice; favicon. |
| `v2/library.html` | Removed duplicated eyebrow and long paragraph (help retained as H1 tooltip); uses the repaired shared `play()`; favicon. |
| `v2/shell.css` | Scene columns changed to `minmax(260px, 22%) minmax(0, 1fr) minmax(240px, 22%)`; timeline `clamp(220px, 26vh, 280px)`; action rows wrap; short-height rule no longer collapses the timeline. |
| `docs/PROJECT_STATUS.md` | Appended truthful section L statuses; header date updated. |

## Pre-existing working-tree changes preserved

`v2/scene.html` and `v2/shared.js` already contained uncommitted GSAP/preview-control
and RECOVERY-02 changes before this task. Those hunks were kept; the task changes were
layered on top. Other pre-existing modified/untracked files (including `dist/*`,
`characters/v2-records.js`, `runtime/rig-svg.js`, `v2/storage.html`, `tools/serve.py`,
voice backend, prior QA evidence) were not authored by this task and were left untouched.

`v2/scenes/m3-family-story/` generated artifacts were verified clean at task start.
A build attempt later rewrote them; the four tracked files were restored byte-for-byte
from `HEAD` via `git show HEAD:<path>` (not `git restore`/`checkout`), and the directory
is clean again.

## Evidence files created by this task

Reports and snapshots:

- `ACTION_CAPABILITY_MATRIX.md`
- `ACTION_RUNTIME_REPAIR_REPORT.md`
- `UI_UX_REPAIR_REPORT.md`
- `CHANGED_FILES.md`
- `GIT_SNAPSHOT_BEFORE.txt`
- `GIT_SNAPSHOT_AFTER.txt`
- `MANIFEST.json`

Capture tooling and raw output (`capture/`):

- Audit scripts/modules: `audit_library.js`, `audit_builder.js`, `audit_scene.js`,
  `library.module.mjs`, `builder.module.mjs`, `scene.module.mjs`,
  `regression_library.js`, `regression_builder.js`, `regression_scene_ops.js`,
  `build_matrix.py`.
- Action playback / transport / console / network evidence:
  `library_regression.*`, `builder_regression.*`, `scene_regression.*`,
  `scene_ops.*`, `scene_build_attempt.stdout.json`, `smoke_actions.*`,
  `smoke_scene.*`, `*.errors.txt`, `*.stderr.txt`.
- Screenshot step definitions and server log: `*_shot*.steps.json`,
  `scene_expressions.steps.json`, `server.log`.

Before/after screenshots:

- `screenshots/before/scene-actions.png`, `library-actions.png`,
  `builder-actions.png`.
- `screenshots/after/scene-actions-1440x1000.png`,
  `scene-actions-1366x768.png`, `scene-actions-1920x1080.png`,
  `scene-expressions-1440x1000.png`, `library-actions-1440x1000.png`,
  `library-actions-1366x768.png`, `builder-top-1440x1000.png`,
  `builder-actions-1440x1000.png`, `builder-dog-actions-1440x1000.png`.

Timeline progress samples are recorded inside the regression JSON (action ID,
duration, `time`, `progress`, paused state, and per-sample SVG/transform deltas).
Screenshot hashes alone are not used as proof of animation.

## Explicitly not changed

- No action animation code was added to fake unsupported actions.
- No humanoid action was forced onto anthropomorphic/quadruped profiles.
- No M5.15 milestone was created.
- No existing RECOVERY/Visual Review evidence was modified.
- No commit, push, reset, clean, restore, checkout-overwrite, or whole-workspace backup.

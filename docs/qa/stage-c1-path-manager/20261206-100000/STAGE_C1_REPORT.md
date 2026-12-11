# Stage C1 Path Manager Foundation Report

## Scope / constraints honored
- C1 foundation only: new module + unit tests + design doc + evidence.
- No runtime integration/wiring. No changes to 	ools/serve.py, 	ools/m5_projects.py, 	ools/m5_dialogue.py, 	ools/m5_voice_*.py, modules/voice/backend/*, renderer/schema/preset/character/action.
- No data moves/renames, no config/.env/.gitignore changes, no server/worker startup, no compile/TTS/render.
- Path Manager has no import-time/runtime side effects and performs no filesystem mutation.

## Files created (C1)
- 	ools/path_manager.py (pure resolver/validator)
- 	ools/tests/__init__.py
- 	ools/tests/test_path_manager.py (unittest; no third-party deps)
- docs/architecture/PATH_MANAGER_DESIGN.md
- Evidence: docs/qa/stage-c1-path-manager/20261206-100000/

## API / behavior
- PathManager.for_development(project_root): resolves default repo-relative layout (current production-compatible locations).
- PathManager.for_qa(project_root, qa_root, run_id): resolves QA layout; mutable roots under <qa_root>/<run_id>/...; immutable/source roots remain under project_root.
- pm.validate_layout() / pm.assert_isolated() fail closed on invalid/overlap/escape.
- un_id validation: single segment [A-Za-z0-9][A-Za-z0-9._-]{0,127}; rejects ., .., separators, absolute/drive/UNC, traversal.
- Containment uses canonical realpaths (bspath+normpath+realpath + commonpath), not string prefix.
- QA run root inside project root is rejected (fail closed).

## Tests
- Command: py -3 -m unittest -v tools.tests.test_path_manager
- Result: **PASS** (10 tests, 0 failures, 0 errors, 1 skipped)
- Skipped: 	est_symlink_canonical_path_safety -> SKIPPED_ENVIRONMENT_LIMITATION: cannot create symlink (WinError 1314 privilege not held)
- Coverage includes: import safety/no side effects, default resolution, different-drive synthetic roots, cwd independence, QA containment, run-id rejection, production separation, symlink safety (skip when unsupported), fail-closed invalid inputs, no filesystem mutation during resolution/validation.

## Default compatibility
- DEFAULT_PATH_COMPATIBILITY.json status: PASS.
- Confirms current fixed locations resolve from project root (e.g. 2/projects, 2/projects/.trash, 2/scenes, 2/scenes/audio, 2/render*, 2/output, modules/voice/data*, modules/voice/registry/voices.json, un/*).
- No hardcoded D:\AI-Motion-Studio-V2 in module logic.

## QA containment proof (pure resolution)
- QA_LAYOUT_CONTAINMENT.json status: PASS.
- All mutable QA roots contained under QA run root; all isolated from production mutable roots.
- qaRootCreatedDuringResolution=false in evidence (no directory creation).

## Risks / limitations
- Not runtime-integrated; existing modules still use fixed roots. Runtime QA isolation is **not** proven.
- 2/scenes is colocated source+mutable today; modeled separately but requires careful integration later.
- No config/env selection mechanism added (by design).
- Symlink-creation test skipped due OS privilege; logic still uses realpath containment and rejects traversal inputs.

## Verdict
- **STAGE_C1 = PASS (foundation only)**
- **Runtime QA isolation = NOT IMPLEMENTED / NOT PROVEN**
- **Stage 1B real render = STILL BLOCKED** (fixed production output paths, no safe isolated write path wired)

## Next safe step
Stage C2 (integration planning/wiring, opt-in only): wire Path Manager into one narrow surface at a time (start with read-only/config plumbing or a single mutable domain) behind explicit QA opt-in, then run sandbox smoke proving no writes escape QA root before any delete/generation/render tests.

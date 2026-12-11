# Path Manager Design (Stage C1)

## Status
- Stage: C1 (foundation only)
- Runtime integration: **NOT DONE** (intentionally out of scope)
- Filesystem mutation by module: **NONE** (no mkdir/write/delete/move)
- Side effects on import: **NONE** (no process launch, no network, no env wiring)

This module is a pure resolver/validator. It does **not** change production behavior until a later integration stage wires it into runtime modules.

## Goals
- Provide one canonical path-resolution contract for the repo.
- Preserve default development behavior (same repo-relative locations as today).
- Model a QA-isolated layout where mutable roots are contained under `<QA_ROOT>/<run_id>`.
- Fail closed on invalid/unsafe paths (traversal, absolute/drive run_id, overlap, escape, symlink escape, QA root inside project root).
- Make immutable source/read roots explicit and separate from mutable QA/runtime roots.

## Non-goals (C1)
- No changes to `tools/serve.py`, `tools/m5_projects.py`, `tools/m5_dialogue.py`, `tools/m5_voice_*.py`, `modules/voice/backend/*`, renderer, schema, presets, characters, actions.
- No data migration/copy/move.
- No config/.env/.gitignore changes.
- No server/worker startup.
- No runtime QA isolation proof (that requires integration + sandbox validation in a later stage).
- No Stage 1B real render unlock.

## Module
- `tools/path_manager.py`
- API:
  - `PathManager.for_development(project_root) -> PathManager`
  - `PathManager.for_qa(project_root, qa_root, run_id) -> PathManager`
  - `pm.get(key) -> str` (absolute canonical path)
  - `pm.describe() -> dict` (JSON-safe layout)
  - `pm.validate_layout()` (consistency/containment checks)
  - `pm.assert_isolated()` (QA vs production mutable-root separation; QA mode only)

## Layout model
### Immutable (source/read) roots
Resolved under `project_root` in both modes (never redirected to QA):
- `source_project_root`, `source_characters_dir`, `source_runtime_dir`, `source_actions_dir`, `source_presets_dir`
- `source_scenes_dir` (`v2/scenes`, source/templates location as used today)
- `source_configs_dir` (`configs`), `source_static_configs_dir` (`v2/data`)
- `source_voice_models_dir` (`modules/voice/models`), `source_voice_module_dir` (`modules/voice`), `source_vendor_dir`, `source_tools_dir`

### Mutable roots (default development = current production locations)
Resolved under `project_root` in development mode (compatibility contract):
- Projects: `projects_root`=`v2/projects`, `projects_trash_root`=`v2/projects/.trash`, `director_projects_root`=`v2/data/director/projects`, `projects_lock_file`=`v2/projects/.m5-projects.lock`
- Scene/composition data: `scene_compositions_root`=`v2/scenes`, `scene_audio_root`=`v2/scenes/audio` (colocated with source today; modeled separately for future integration)
- Render/output: `render_root`=`v2/render`, `render_director_root`=`v2/render/director`, `render_jobs_root`=`v2/render/jobs`, `output_root`=`v2/output`
- Voice mutable/runtime: `voice_data_root`=`modules/voice/data`, `voice_audio_root`=`.../audio`, `voice_trash_root`=`.../trash`, `voice_preview_cache_root`=`.../audio/_preview`, `voice_cache_root`=`.../cache`, `voice_hf_cache_root`=`.../huggingface`, `voice_custom_dict_root`=`.../custom_dict`, `voice_settings_file`=`.../settings.json`, `voice_registry_file`=`modules/voice/registry/voices.json`, `voice_logs_root`=`modules/voice/logs`
- Runtime/temp: `run_root`=`run`, `voice_worker_state_file`=`run/voice-service.json`, `voice_worker_log_file`=`run/voice.log`

## QA layout contract
- Inputs: absolute `project_root`, absolute `qa_root`, validated `run_id`.
- `run_id` rules: single segment, `[A-Za-z0-9][A-Za-z0-9._-]{0,127}`, no `. / ..`, no separators, no drive/UNC/absolute, no normalizing to a different value.
- Mutable roots resolve under: `<realpath(qa_root)>/<run_id>/...` using the same semantic relative layout.
- Immutable roots remain under `project_root`.
- Containment: every mutable root must be within the canonical QA run root (`os.path.commonpath` on realpaths, never string prefix).
- Separation: QA mutable roots must not equal or be contained by production mutable roots, and production must not be contained by QA roots.
- Fail closed: QA run root inside `project_root` is rejected (unsafe for this repo). Symlink escape is rejected because containment uses realpaths.
- No silent fallback to production paths.

## Default compatibility
`for_development(project_root)` resolves to the same repo-relative locations currently hardcoded by runtime modules (project/scene/render/voice/run roots). It accepts any absolute project root (including different drives) and does not hardcode `D:\AI-Motion-Studio-V2`.

## Validation / safety behavior
- Absolute-root requirement prevents cwd dependence.
- Canonicalization: `abspath + normpath + realpath`.
- Rejects unknown modes, missing roots, non-absolute/canonical values.
- `assert_isolated()` is QA-only and fails closed on overlap/escape.

## Known limitations (C1)
- Not wired into runtime; existing modules still use fixed roots until integration stage.
- `v2/scenes` is both a source-read location and a mutable composition location today; C1 models this explicitly (`source_scenes_dir` immutable + `scene_compositions_root` mutable) but does not change runtime behavior.
- No config/env selection mechanism (by design; integration stage will decide opt-in wiring).
- No filesystem creation/cleanup helpers (by design for C1).
- Symlink test may be skipped where OS permissions prevent symlink creation; reported as `SKIPPED_ENVIRONMENT_LIMITATION`.

## Next safe integration target (after C1)
- Add an opt-in runtime wiring layer that reads Path Manager layout (or equivalent config) in `m5_projects.py`/voice service/config/serve static mapping **without** changing default behavior unless explicitly configured.
- Add sandbox smoke tests proving no writes escape QA root before enabling any write/delete/generation QA runs.

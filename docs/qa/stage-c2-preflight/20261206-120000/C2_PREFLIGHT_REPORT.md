# C2 Preflight Report - Runtime Path Audit & Path Manager Integration Plan

## 1. Executive summary
- **C2-Preflight status: PARTIAL (audit+plan delivered; no runtime wiring).**
- C1 Path Manager implementation exists and is pure/tested, but is **not wired** into runtime.
- Real filesystem side effects remain hardcoded in `m5_projects.py`, `m5_dialogue.py`, `m5_voice_service.py`, `m5_voice_proxy.py`, `modules/voice/backend/config.py/main.py`, `tools/serve.py`, `tools/v2_director.py`.
- Key blockers for runtime QA isolation: `v2/scenes` source/mutable colocation, serve unmapped `v2/data/scenes`/backgrounds/uploads/character-store roots, voice backend import-time mkdir/write behavior, subprocess/cwd/output boundaries, and no opt-in config/fail-closed runtime guard.
- No runtime source/config/data was changed. No server/worker/compile/TTS/render started.

## 2. Git baseline and post-audit state
- Baseline captured: `GIT_BEFORE.txt` / `GIT_STATUS_SHORT.txt` / `GIT_DIFF_STAT.txt` / `GIT_DIFF_CACHED_STAT.txt` / `GIT_BRANCH.txt` / `GIT_HEAD.txt`.
- Branch: `master`. HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (not assumed; confirmed).
- Working tree was already dirty: 478 porcelain entries (16 tracked modified, 462 untracked). Dirty files were not modified/cleaned/staged.
- Post-audit: only new C2-preflight evidence files added under `docs/qa/stage-c2-preflight/20261206-120000/` (see `GIT_AFTER.txt` and manifest).

## 3. C1 implementation review (read from workspace)
Files read: `tools/path_manager.py`, `tools/tests/test_path_manager.py`, `tools/tests/__init__.py`, `docs/architecture/PATH_MANAGER_DESIGN.md`, `docs/qa/stage-c1-path-manager/20261206-100000/*`.

### What is good
- Pure module, no fs mutation/process/network/env wiring on import.
- APIs present: `for_development`, `for_qa`, `get`, `describe`, `validate_layout`, `assert_isolated`.
- `run_id` validation is strict (single segment, regex, no separators/drive/abs/traversal).
- Canonicalization uses `abspath+normpath+realpath`; containment uses `os.path.commonpath` (not string prefix).
- QA rejects run root inside project root and overlap with production mutable roots.

### Gaps / risks
- **Not wired**: no runtime imports/usages.
- **No runtime enforcement**: validates only resolved config objects; no safe `join_under_root()` for file targets, no guard at actual write/move/delete/open/mkdir.
- **TOCTOU/symlink window**: path validated as string; later filesystem operations can still follow symlinks/junctions if created after validation. Realpath on non-existent target gives lexical normalization behavior; not an opened-handle guarantee.
- **Import-time side effects elsewhere** block easy integration (voice backend config creates dirs/writes settings on import).
- **Key coverage gaps**: no keys for `v2/data/scenes` project metadata root, backgrounds/uploads, character store data/thumbs/trash, smoke report path, temp/staging dirs, subprocess working/output dirs.
- **Semantic colocation**: `source_scenes_dir` and `scene_compositions_root` both map to `v2/scenes` (same physical path). Explicitly modeled but dangerous for QA redirect.
- **Different-drive Windows**: handled by commonpath ValueError -> False/raise patterns; OK in reviewed code.

## 4. Runtime filesystem architecture (audited)
### Project management (`tools/m5_projects.py`)
- Fixed roots: `PROJECTS=v2/projects`, `TRASH=v2/projects/.trash`, `DIRECTOR_PROJECTS=v2/data/director/projects`, lock `.m5-projects.lock`, smoke report `docs/qa/m5-projects-smoke.json`.
- Real FS mutations present: atomic write/replace, makedirs, lock create/remove, copy2, rmtree, move/replace, import staging temp dirs, quarantine moves, permanent delete, smoke fixture create/delete.
- Non-FS/in-memory: export ZIP built in `BytesIO` (`export_package`) is not a filesystem write by itself.

### Dialogue/audio (`tools/m5_dialogue.py`)
- Fixed `AUDIO_ROOT=modules/voice/data/audio`; dialogue JSON stored under project dir via m5_projects.
- Mutations: saves dialogue.json, copies worker task dirs (`shutil.copytree` in `isolate_task`), merge/import flows update project/dialogue state and interact with worker outputs.

### Voice worker/proxy/backend
- `m5_voice_service.py`: manages local uvicorn process, writes/removes `run/voice-service.json`, appends log `run/voice.log`.
- `m5_voice_proxy.py`: reads state file and proxies localhost HTTP only.
- `modules/voice/backend/config.py`: fixed data dirs; creates dirs at import/config and writes settings; sets HF cache env vars.
- `modules/voice/backend/main.py`: extensive read/write/delete/move for audio tasks, previews, trash, cache, history, dict, logs, downloads.

### Director/renderer/server
- `tools/serve.py`: fixed roots for scenes/backgrounds/uploads/compositions/output/render jobs; atomic writes for project/scene/job JSON; launches subprocesses for render/compile; writes logs.
- `tools/v2_director.py`: fixed roots for director projects, compositions, scene audio, output; compile/render produce files and may call subprocesses (ffmpeg etc., partially audited).

## 5. Path Call-site Matrix summary
- Matrix created: `PATH_CALLSITE_MATRIX.json` / `.csv` (34 rows). Scoped preflight matrix covering major surfaces, not a claim of total repo completeness.
- Classified statuses used: `MAPPED`, `PARTIALLY_MAPPED`, `UNMAPPED`, `NOT_A_FILESYSTEM_WRITE`, `NOT_VERIFIED`.
- Confirmed real write/delete/move surfaces: m5_projects (create/save/attach/import/delete_output/import_package/duplicate/trash/restore/delete_permanent/smoke), m5_dialogue (save/isolate/generate/merge flows), voice service state/log, voice backend config/main data ops, serve job/project/scene writes + subprocess outputs, director compile/render outputs.

## 6. Path Manager coverage
- PathManager keys total: 35. Wired in runtime: 0. Not wired: 35.
- Runtime->PM mapping shows only partial conceptual matches; no active enforcement.
- Missing/unmapped runtime roots: `v2/data/scenes` (project metadata), `v2/data/backgrounds/uploads`, `v2/data/characters(+thumbs/trash)`, `v2/data/presets` (read/static but still root), smoke report path, temp/staging locations, subprocess output targets/cwd constraints.

## 7. Runtime path gaps
See `RUNTIME_PATH_GAPS.json`. Critical gaps: v2/scenes colocation, serve unmapped data roots, voice backend import-time side effects, subprocess/cwd/output not governed, no runtime wiring/guard, dialogue cross-domain copy.

## 8. v2/scenes risk assessment
- **Current reality:** `v2/scenes` holds composition JSON and also scene audio subpath; PathManager names it both `source_scenes_dir` (immutable) and `scene_compositions_root` (mutable).
- **Risk:** redirecting mutable compositions to QA while leaving source_scenes_dir at prod can break reads/writes if code assumes same root; redirecting both to QA may hide source templates or require copying source assets.
- **Runtime today:** serve/v2_director treat `V2_COMPOSITIONS`/`COMPOSITIONS` as writable composition root (`v2/scenes`) and also `SCENE_AUDIO` under it. No clear source-vs-mutable split in code.
- **Required before integration:** define explicit source templates location vs mutable compositions location; add separate keys and migration/compat plan; prove read path for immutable scene assets and write path for compositions/audio are disjoint.

## 9. Integration candidates and ranking
See `INTEGRATION_ORDER_PLAN.md`. Ranked smallest/safest first: C2-A voice service state/log only; then job metadata; then larger project/director/voice-data slices.

## 10. Recommended vertical slice
**C2-A (plan only):** opt-in PathManager wiring for `m5_voice_service.py` + `m5_voice_proxy.py` state/log path resolution (`run_root`, `voice_worker_state_file`, `voice_worker_log_file`).
- Why first: smallest mutable surface, no user data delete/move, no model/audio cache, easy sandbox proof.
- Must preserve default behavior when opt-in absent.
- Must fail closed on invalid QA config.
- Does NOT prove full runtime QA isolation.

## 11. Implementation test plan
See `C2_IMPLEMENTATION_TEST_PLAN.md`. Includes dev-default compatibility, QA root containment, invalid root/run_id rejection, no escape, prod/QA separation, lock/cache/log/state isolation, sandbox CRUD, subprocess output isolation, symlink/junction case, cleanup/process checks.

## 12. Files added / modified / protected
### Added (this preflight only)
- `docs/qa/stage-c2-preflight/20261206-120000/` evidence files listed in manifest.

### Modified by C2
- None (runtime/source/config/docs outside this evidence folder not modified).

### Protected / pre-existing dirty (not touched)
- 16 tracked modified files (including `tools/serve.py`, `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `v2/shared.js`, etc.) left untouched.
- 462 untracked pre-existing paths left untouched.

## 13. Evidence and hashes
- See `EVIDENCE_MANIFEST.json` for SHA-256 + sizes.

## 14. Not verified
- Full v2_director compile/render subprocess/file output graph.
- Full serve.py route-by-route filesystem effects.
- Full voice backend endpoint/helper/storage/model_manager graph.
- All helper scripts under `tools/` beyond audited set.
- Windows junction/reparse behavior under real runtime moves/deletes.
- Real sandbox execution (no writes/tests against mutable data performed).

## 15. Status
- `C1_IMPLEMENTATION_REVIEW`: **PASS with risks** (implementation matches C1 contract; gaps remain for runtime safety/integration).
- `PATH_CALLSITE_COVERAGE`: **PARTIAL** (major surfaces audited; not full repo line-complete).
- `PATH_MANAGER_KEY_COVERAGE`: **FAIL (not wired)** (0/35 keys wired in runtime).
- `RUNTIME_PATH_GAP_STATUS`: **OPEN / CRITICAL**.
- `C2_INTEGRATION_READINESS`: **PARTIAL** (safe first slice identified; full isolation not ready).
- `RUNTIME_QA_ISOLATION`: **NOT IMPLEMENTED / NOT PROVEN**.
- `STAGE_1B_REAL_RENDER`: **BLOCKED**.

## 16. Smallest next step
Implement **C2-A only** (plan/wiring for `m5_voice_service.py` + `m5_voice_proxy.py` state/log path resolution behind explicit QA opt-in), with sandbox unit tests proving default compatibility + QA containment + fail-closed invalid config + no production `run/` writes. Do not touch project/voice-data/render paths in same change.

## Status update proposal (for later milestone, not applied)
- Keep Stage C1 as foundation PASS.
- Record Stage C2-Preflight as PARTIAL (audit/plan complete, integration not started).
- Keep Runtime QA isolation as NOT PROVEN and Stage 1B real render BLOCKED until a sandbox-proven isolated write path exists.

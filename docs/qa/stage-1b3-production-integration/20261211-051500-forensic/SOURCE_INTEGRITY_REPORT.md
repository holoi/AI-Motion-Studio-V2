# Source Integrity Report (Forensic, Read-only)

## Scope
Forensic review of `modules/voice/backend/main.py` after Stage 1B.3 integration attempt. No source edits, no restore, no worker/TTS/render, no commit/push.

## Baseline / current
- Branch/HEAD: `master` @ `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Worktree: dirty (pre-existing + Stage 1B.3 + other unrelated files)
- Baseline evidence: `docs/qa/stage-1b3-production-integration/20261211-041000/BASELINE_STATUS.txt`, `BASELINE_DIFF_STAT.txt`
- Current evidence: `CURRENT_GIT_STATUS.txt`, `CURRENT_DIFF_STAT.txt`

## What was checked (read-only)
- `git status`, `git diff --stat`, full `HEAD:modules/voice/backend/main.py` vs worktree diff (`MAIN_PY_HEAD_VS_WORKTREE.diff`).
- Middle-section forensic focus (`_segment_audio_key` .. before `_load_segments_meta`) because prior Stage 1B.3 patch accidentally replaced this section then reconstructed it from HEAD + intended changes.
- Function-def inventory (HEAD vs current): `WHOLE_FILE_DEFS.json`, `MIDDLE_DEFS.json`.
- Marker presence checks for QA isolation/runtime path behavior and Stage 1B.3 trim behavior: `MARKER_PRESENCE.json`, `PATH_HOME_*.json`.
- Config/scene build diff/markers: `modules__voice__backend__config.py.diff`, `tools__v2_scene_build.py.diff`, marker JSONs.
- Existing local artifacts: `git stash list` empty; no `main.py` backup files found in `modules/voice/backend`.

## Key findings

### 1) No provable missing function definitions vs HEAD
- HEAD vs current whole-file defs: **missing = []**, added = `['_resolve_voice_runtime_dir', '_task_id_or_400', 'task_path', '_trim_trailing_silence', '_export_chunk_audio', '_resource_defs']`.
- Middle section defs: **missing = []**, added = `['_trim_trailing_silence', '_export_chunk_audio']`.
- Critical functions still present: `_run_generation`, `merge_chunks`, `regenerate_chunk`, task path helpers, task endpoints.

### 2) Reconstructed middle section matches HEAD structure except Stage 1B.3 changes
`MAIN_PY_MIDDLE_SECTION.diff` / `MAIN_PY_MIDDLE_FILTERED.diff` show the middle section differs from HEAD by intended Stage 1B.3 changes:
- `_segment_audio_key` schema bumped to v3 and includes trim policy hash inputs.
- Added `_trim_trailing_silence` and `_export_chunk_audio`.
- `_run_generation` and `regenerate_chunk` now export raw+processed WAV and use processed duration + trim metadata.

No other unrelated logic removal was identified in that middle section by filtered diff/def inventory.

### 3) Pre-Stage-1B.3 dirty changes in main.py appear still present (not provably lost)
Markers present in current but not in HEAD (consistent with pre-existing dirty baseline and/or current dirty worktree): `VOICE_PATHS`, `ensure_runtime_paths`, `_BACKEND_WRITE_PATHS`, `LazyRotatingFileHandler`, `resolve_task_dir`, `_task_id_or_400`, `task_path`, `_resolve_voice_runtime_dir`, `QA mode: VieNeu load blocked`, `AUDIO_CACHE_DIR`, QA trash/cache runtime resolution.
These indicate the QA/runtime-path isolation work is still in the file.

### 4) C2-B2D.1 "QA import Path.home isolation" is NOT fully provable as preserved
- The exact markers requested by checklist (`_safe_home`, `C2-B2D.1`) were **not found** in HEAD or current.
- `Path.home()` exists in HEAD (2x) and current (5x).
- Current adds mode-aware `_resource_defs()` that avoids `Path.home()` in QA mode for VieNeu/F5 resource defs, but still uses `Path.home()` in non-QA/default branches and has legacy `Path.home()` fallbacks in model download/check paths (`PATH_HOME_CUR.json`).
Conclusion: cannot confirm a prior "C2-B2D.1 QA import Path.home isolation" feature was present before Stage 1B.3, and cannot confirm a full Path.home isolation invariant now. This is **UNKNOWN / not proven**, not a proven Stage 1B.3 regression.

### 5) Stage 1B.3 changes are present
- `config.py`: trim constants present.
- `main.py`: detect_silence import, trim/export helpers, schema v3 key, raw+processed export, trim metadata, processed `speech_duration` in generation/regenerate.
- `scene_build.py`: portrait vertical defaults moved (83/46/8/86) with landscape unchanged.

### 6) Diff size increase vs baseline is explained by Stage 1B.3
- Baseline diff stat: `config.py +250/-?`, `main.py +414/-?` (21 files changed).
- Current diff stat: `config.py +259`, `main.py +530` (22 files changed) and `scene_build.py +9/-?`.
Increase is consistent with Stage 1B.3 additions plus evidence/test files.

## Risk assessment
- **Low risk of missing function/block loss** in `main.py` middle section (no missing defs; diff aligns with intended Stage 1B.3 patch).
- **Residual risk (important):** no pre-Stage-1B.3 source snapshot exists for this dirty worktree. Therefore equivalence to "before Stage 1B.3 dirty state" cannot be mathematically proven for every line.
- **Separate unresolved risk:** C2-B2D.1 Path.home isolation claim is unverified/possibly incomplete; but this is not evidence of Stage 1B.3-caused loss.

## Conclusion
**SOURCE_INTEGRITY_PARTIAL**

Reason: no missing defs / no detected unintended removal in reconstructed middle section; Stage 1B.3 changes are scoped and present. But full pre-Stage-1B.3 dirty-state integrity cannot be proven because no pre-task snapshot exists and requested C2-B2D.1 Path.home-isolation markers are UNKNOWN.

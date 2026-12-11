# Pre-Release Readiness Report — Stage 1B.3 Stabilization

- Run ID: `20261211-202112-pre-release-landscape`
- Repo: `D:\AI-Motion-Studio-V2`
- Branch: `master`
- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Remote: `origin` → `https://github.com/holoi/AI-Motion-Studio-V2.git`
- Upstream of `master`: `origin/backup/m5.2-wip` (remote has only this branch; 12 commits ahead, 0 behind)
- QA runtime root: `D:\AMS_QA\AI-Motion-Studio-V2\stage-1b3-pre-release\20261211-202112-pre-release-landscape`
- Evidence root: `docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/`
- No commit, push, stage, reset, clean, restore, checkout or stash was performed.

## Final status

| Gate / item | Status |
|---|---|
| Merge chunk path containment | **PASS (technical)** |
| Routing task-ID validation (`test_static_routing_audit`) | **PASS (technical)** |
| Landscape 1280×720 caption layout | **PASS (technical + agent visual inspection)** |
| Portrait 1080×1920 caption regression | **PASS (tests; no rerender needed)** |
| 1080p landscape caption regression | **PASS (tests)** |
| Audio pipeline regression (trim tests) | **PASS (existing Stage 1B.3 evidence + tests); TTS not rerun** |
| New isolated landscape render | **PASS (technical)** |
| Stage-scoped regression suite | **PASS — 70 passed, 2 skipped, 0 failed** |
| Full `tools/tests` suite | **NOT GREEN — 111 passed, 3 failed, 4 skipped** |
| Production integrity | **PASS — 9 production roots unchanged** |
| Worker/port cleanup | **PASS — no 8130/18141 listener, no worker process** |
| Source integrity for release scope | **VERIFIED ONLY AS A CANDIDATE — not a clean release tree** |
| Visual Review | **PENDING_USER** |
| Audio Listening Review | **PENDING_USER** |
| User Acceptance | **PENDING_USER** |
| GitHub readiness | **RELEASE_BLOCKED** |

## Fixed bugs

### 1. Manifest chunk path containment

`modules/voice/backend/main.py` now resolves every merge input through `_chunk_audio_path(task_id, audio_path)` before use:

- Parses the existing `/tts/download_file?path=<task_id>/chunk_N.wav` form and rejects missing or duplicate `path` values.
- Reuses `resolve_audio_path` / `resolve_task_dir` from `backend_paths.py` for canonical containment and task-ID validation.
- Requires the resolved chunk to be inside that task's directory and its first relative segment to equal the route task ID.
- Requires an existing regular file; directories and missing files are rejected.
- On failure, `merge_chunks` restores the task to `chunks_done` / `merge_failed` and clears `BUSY_TASKS` before raising HTTP 400.

Valid backend-generated manifests (`<task_id>/chunk_N.wav`) remain accepted. The manifest format was not changed.

The real Gate C manifest (`d49943a8d71b`, six chunks) was resolved read-only through the new helper: all six chunk URLs resolved inside the task directory and all six files exist (`VALID_MANIFEST_CHECK.json`). No audio was written, moved, or deleted.

Targeted tests: `tools/tests/test_pre_release_merge_path_containment.py` (11 tests; 10 pass, 1 environment skip for file symlink). Junction/symlink task-directory escape is covered and passes.

### 2. Routing-level task-ID validation

`_task_id_or_400` is now applied at all task-scoped routes that previously passed a path/body task ID directly into `TaskManager.get` or filesystem resolution:

- `/tts/resume/{task_id}`
- `/tts/status/{task_id}`
- `/tts/regenerate_chunk` (body)
- `/tts/tasks/{task_id}/segments/settings`
- `/tts/merge` (body)

Existing calls in `/tts/reset/{task_id}` and `/tts/library/{task_id}/trash` remain. This makes `test_static_routing_audit` pass without weakening the test.

### 3. 1280×720 landscape caption overlap

`tools/v2_scene_build.py` now applies a compact landscape caption only when the scene is landscape and height ≤ 720:

- Width 24%, font 30px, padding 8px, max 3 lines.
- Bottom inset is the larger of 5% frame height and the declared 48px safe margin (48px at 720p).
- The caption is centered between the two standard landscape character marks (x=330 and x=950).
- The CSS width clamp minimum was lowered from 30% to 20% so the 24% compact layout is effective; existing 72% and 86% layouts are unaffected.
- 1080p landscape and portrait defaults are unchanged.

New render evidence: `renders/PRE_RELEASE_landscape_1280x720.mp4` (ignored by Git), `RENDER_RESULT.json`, `VIDEO_PROBE_LANDSCAPE.json`, and frames under `frames/`. The runtime media is 1280×720, 30 fps, H.264/AAC mono, 669 frames, 22.300 s, decode clean. Caption geometry is within top/left/right/bottom safe margins; sampled frames show the caption in the central gap and clear of feet/actions. No portrait rerender was performed because its layout is unaffected.

## Changed and new files

### Tracked files with current working-tree changes

The repository had 23 modified tracked files before this pass and still has 23; this pass added hunks to already-dirty or Stage 1B.3 files:

- `modules/voice/backend/main.py` — containment helper and merge loop; routing validation. This file also contains pre-existing C2 path-isolation changes.
- `tools/v2_scene_build.py` — new compact landscape layout; also contains the earlier Stage 1B.3 portrait changes.
- `tools/v2_director.py` — Stage 1B.3 1280×720 allowlist (pre-existing in this working tree, confirmed Stage 1B.3).

No other tracked file was intentionally edited by this pass.

### New/untracked files created or updated by this pass

- `tools/tests/test_pre_release_merge_path_containment.py` (new)
- `tools/tests/test_stage1b3_caption_layout.py` (updated; the whole `tools/tests/` tree was already untracked)
- `docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/` (new evidence, harness, reports, frames, probe JSON, logs)
- `docs/PROJECT_STATUS.md` (updated; already untracked)

## Test results

Stage-scoped command:

```text
python -m pytest -q tools/tests/test_stage1b3_director_resolution.py tools/tests/test_path_manager.py \
  tools/tests/test_c2b2a1_voice_task_audio_paths.py tools/tests/test_c2b2b1_voice_backend_write_paths.py \
  tools/tests/test_c2b2c_consolidated_path_isolation.py tools/tests/test_stage1b3_audio_trim.py \
  tools/tests/test_stage1b3_caption_layout.py tools/tests/test_pre_release_merge_path_containment.py
```

Result: **70 passed, 2 skipped, 0 failed**. Skips are environment-only: symlink creation is not permitted (`WinError 1314`); the new containment suite still exercises a directory junction escape.

Full suite command:

```text
python -m pytest -q tools/tests
```

Result: **111 passed, 3 failed, 4 skipped**. The three failures are outside this pass:

1. `test_c2a_voice_service_paths.py::test_T07_qa_stop_blocked` — stale C2-A expectation: it expects QA stop to be `blocked`, while the current service returns `nothing-to-stop` when no state exists. The owned QA worker start/stop lifecycle was verified in Stage 1B.3 Gate B.
2. `test_c2b2b_qa_root_routing.py::test_qa_routing_and_no_prod_fallback` — its in-process stub creates `sys.modules['pydub']` as a plain module, but production now legitimately imports `pydub.silence` (Stage 1B.3 trim). Real pydub import works.
3. `test_c2b2b_qa_root_routing_ops.py::test_trash_cache_ops_use_qa_roots_and_keep_prod_sentinels` — same incomplete pydub stub.

These are recorded, not hidden. No test was weakened to make a production failure disappear.

## Production integrity

Recursive entry counts for `run`, `v2/data`, `v2/scenes`, `v2/render`, `v2/output`, `v2/projects`, `modules/voice/data`, `modules/voice/logs`, and `modules/voice/registry` match the Stage 1B.3 baseline exactly. The old Gate C task `d49943a8d71b` was read-only; the new render wrote only to the new QA root and evidence folder. See `PRODUCTION_INTEGRITY_AFTER.json`.

No worker was started for this pass. `netstat` shows no listener on 8130 or 18141 and no uvicorn/python worker process remained.

## Git status before and after

Before this pass (Stage 1B.3 closeout snapshot): 23 modified tracked files, 0 staged, 0 deleted, 485 untracked status lines.

After this pass:

- 23 modified tracked files (same set; no new tracked file outside Stage 1B.3 scope)
- 0 staged, 0 deleted
- 509 untracked status lines
- 2,529 untracked files at the first post-pass snapshot; 2,539 at the final snapshot after this report and all evidence files were written
- Branch and HEAD unchanged
- No reset/clean/restore/checkout/stash
- No commit/push

Raw snapshots: `SOURCE_GIT_STATUS_AFTER.txt`, `GIT_UNTRACKED_FILES_AFTER.txt`, `GIT_DIFF_STAT_AFTER.txt`, `GIT_DIFF_CACHED_STAT_AFTER.txt`, `GIT_BRANCH.txt`, `GIT_HEAD.txt`.

## GitHub classification

| Class | Contents |
|---|---|
| A. Confirmed Stage 1B.3 | `tools/v2_director.py`; Stage 1B.3 portrait/caption changes in `tools/v2_scene_build.py`; Stage 1B.3 tests and `docs/qa/stage-1b3-production-integration/` evidence; Stage 1B.3 audio-trim/pydub changes inside `modules/voice/backend/main.py` |
| B. Containment fix | `main.py` `_chunk_audio_path`/merge validation and routing validation; `tools/tests/test_pre_release_merge_path_containment.py` |
| C. Landscape subtitle | `tools/v2_scene_build.py` compact landscape layout and clamp; `tools/tests/test_stage1b3_caption_layout.py`; new `docs/qa/stage-1b3-pre-release/` render evidence |
| D. Docs/evidence to retain | `docs/PROJECT_STATUS.md`; this report; Stage 1B.3 evidence; new pre-release run evidence; old QA run outside repo |
| E. Old/unknown-origin changes | 20 other modified tracked files (runtime, `v2/` UI, `dist/`, `characters/`, `tools/serve.py`, M5 handoff, etc.); untracked `backend_paths.py`, `path_manager.py`, `m4_storage_lifecycle.py`, `tools/tests/`; M5 recovery/QA documentation |
| F. Runtime/non-push data | `v2/data/director/projects/`, `v2/scenes/`, `v2/projects/`, `evidence/qa-fixtures/`, QA ZIPs, `_tmp_*` scripts, forensic dumps, `configs/` QA data, local `*.mp4/*.wav/*.mp3`, `.venv/`, `run/`, `tmp/`, logs |

- No `.env` file exists in the workspace; `.env*` is ignored.
- No untracked `.pem`, `.key`, credential, or token file was found.
- No hardcoded credential pattern was found in the release-candidate Python files.
- MP4/WAV/MP3 and `modules/voice/data/audio/` are ignored; the new render MP4 is therefore not staged automatically.
- `*.png` is ignored except selected `docs/` paths; new QA frames remain local unless explicitly force-added.

## Proposed release file list (candidate only — not staged)

A coherent Stage 1B.3 + path-isolation commit cannot include `main.py` without its untracked dependencies. The minimum coherent candidate is:

```text
modules/voice/backend/main.py
modules/voice/backend/config.py
modules/voice/backend/tts_engine.py
modules/voice/backend/backend_paths.py
modules/voice/taogiongdoc/storage.py
tools/path_manager.py
tools/m4_storage_lifecycle.py
tools/m5_voice_service.py
tools/m5_voice_proxy.py
tools/m5_voice_registry.py
tools/v2_director.py
tools/v2_scene_build.py
tools/tests/test_pre_release_merge_path_containment.py
tools/tests/test_stage1b3_audio_trim.py
tools/tests/test_stage1b3_caption_layout.py
tools/tests/test_stage1b3_director_resolution.py
tools/tests/test_c2b2a1_voice_task_audio_paths.py
tools/tests/test_c2b2b1_voice_backend_write_paths.py
tools/tests/test_c2b2c_consolidated_path_isolation.py
tools/tests/test_path_manager.py
docs/PROJECT_STATUS.md
docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/PRE_RELEASE_READINESS_REPORT.md
docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/REGRESSION_TESTS.json
docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/PRODUCTION_INTEGRITY_AFTER.json
docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/RENDER_RESULT.json
docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/VIDEO_PROBE_LANDSCAPE.json
docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/VALID_MANIFEST_CHECK.json
docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/LANDSCAPE_PLAN.json
docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/logs/
docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/_harness/render_landscape.py
```

Explicitly **not** proposed: runtime `v2/data`, `v2/scenes`, `v2/projects`, QA ZIPs, `_tmp_*`/forensic scripts, `configs/`, `evidence/qa-fixtures/`, the 20 unrelated tracked modifications, local media, or any ignored cache/model/audio tree.

Even this candidate includes pre-existing hunks from earlier C2/M5 work in `main.py`, `config.py`, `tts_engine.py`, `storage.py`, and the voice tools. The release boundary must be confirmed by the user before staging. A narrower alternative is to stop after the containment render and defer the broader C2 path-isolation commit.

## Blockers

1. **Repository is not a clean release tree.** 23 tracked files are modified and 2,529+ files are untracked; multiple milestones share the same working tree. No coherent commit boundary exists without an explicit scope decision.
2. **`master` tracks a backup branch.** The only remote branch is `origin/backup/m5.2-wip`; pushing `master` would create a new remote branch, while pushing to the tracked backup branch would modify a backup. Remote and target branch require user confirmation.
3. **Full suite is not green.** Three pre-existing failures remain (one stale QA-stop expectation, two incomplete pydub stubs). The stage-scoped suite is green, but GitHub readiness cannot claim a green full suite.
4. **Untracked backend dependencies.** `backend_paths.py`, `path_manager.py`, and `m4_storage_lifecycle.py` are required by modified backend files and are not tracked.
5. **Human reviews are pending.** Visual Review, Audio Listening Review, and User Acceptance are `PENDING_USER`.

## Conclusion

**RELEASE_BLOCKED.**

The containment fix and the 1280×720 landscape caption fix are technically implemented, stage-scoped tests pass (70/2 skipped), the new isolated render passes and was visually inspected by the agent, and production data is unchanged. Release is blocked by repository scope/cleanup, the full-suite failures, untracked dependencies, the ambiguous remote target, and pending human reviews. No commit or push was performed.

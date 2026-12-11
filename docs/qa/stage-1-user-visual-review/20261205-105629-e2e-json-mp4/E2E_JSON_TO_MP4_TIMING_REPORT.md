# STAGE 1B — REAL SCENE JSON -> TTS -> ACTION TIMING -> MP4 VERIFICATION

- Run: `docs/qa/stage-1-user-visual-review/20261205-105629-e2e-json-mp4/`
- Date: 2026-12-05
- Workspace: `D:\AI-Motion-Studio-V2`
- Git snapshot (before): branch `master`, HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Git status (before): dirty pre-existing worktree (`git status --short` showed 16 modified tracked + many untracked; `git diff --stat` 16 files, 836 insertions/80 deletions; `git diff --cached --stat` empty). No git commands that mutate history/data were run.

## A. Repository safety

- No source/runtime/renderer/schema/preset/character-record edits.
- No commit/push/reset/clean/restore/checkout.
- No deletion/overwrite of existing files.
- No restart/kill of non-owned processes (did not touch job `m4a053c819fcfa`, did not restart 8130/8312).
- No writes to `v2/render`, `v2/projects`, `v2/scenes`, `v2/data`, or `tmp`.
- Files created by this run (only this folder): this report and `test-scene-plan.candidate.json` (candidate only, not executed).

## B. Pipeline inspection (real source)

Inspected: `tools/serve.py`, `tools/v2_director.py`, real project example `v2/data/director/projects/m5_p092d737a4c0/plan.json`.

Observed fixed-path pipeline (non-isolatable by configuration):

- Director compile: `serve.py` `director_compile_worker()` -> `director_tool().compile_project()` (`tools/serve.py:381-418`).
- `compile_project()` writes/reads project artifacts under fixed `project_dir(ident)=v2/data/director/projects/<ident>` (`tools/v2_director.py:1872,2095-2149`) including `plan.json`, `validation.json`, `compile.json`, `sync.json`, `render.json`; also writes context/instructions there.
- Compile writes scene compositions under fixed `COMPOSITIONS=v2/scenes` and scene audio under `SCENE_AUDIO=v2/scenes/audio` (`tools/v2_director.py:34-35,1522-1523,1578,1625-1670`).
- TTS/narration import copies audio into fixed project audio dir `v2/data/director/projects/<id>/audio` (`tools/v2_director.py:2009-2060`).
- Render: `render_project()` requires compiled scenes in fixed `COMPOSITIONS` and writes MP4 parts/output under fixed `RENDER_DIR=v2/render/director/<ident>/<mark>/` (`tools/v2_director.py:1864,2224-2296`); writes render report to fixed project dir. Also uses hyperframes (`--fps 30 --strict`) via `tools/serve.py` render worker pattern and ffmpeg checks.
- Scene-render API path (`/render`/`start_render`) also fixed to `v2/output/<name>.mp4` and requires composition under `v2/scenes` (`tools/serve.py:711-735,649-652`).
- No output-path/cache isolation parameter found for director compile/render; fixed constants are hardcoded.

Schema/fields confirmed from real plan (`v2/data/director/projects/m5_p092d737a4c0/plan.json`): `schemaVersion` (`m4-director/1`), `projectId`, `catalogHash`, `contextRevision`, `narrationRef{audioSha256,duration}`, `totalDuration`, `orientation`, `resolution{width,height}`, `fps`, `captions`, `casting[]`, `scenes[]` with `start/end/background/seed/characters[]/dialogueSegments[]/actions[]/expressions[]/props[]/cameraTracks[]/transitions[]`; action uses `id,at,character,action,duration?,args?`; dialogue segment uses `segmentId,character,talking`. Validation enforces narration/context revision/audio hash/duration/fps/orientation/resolution match (`tools/v2_director.py:834-940+`).

FPS/clock evidence: renderer command uses `--fps 30` (`tools/serve.py:649-652`, `tools/v2_director.py` render command uses 30fps frame math `frames = int(round(span * 30))`), frame boundary constant `FRAME` used for validation tolerance (`tools/v2_director.py:861-868`).

## C. Isolation decision

**BLOCKED (safety).** The required real pipeline (Import/Validate/Compile/Master Preview/Render/TTS) cannot be executed with output/cache isolated to this run folder without modifying source. Executing it would write project/plan/compile/render/audio/composition artifacts into production-fixed paths (`v2/data/director/projects`, `v2/scenes`, `v2/scenes/audio`, `v2/render/director`) and may affect caches/state. Per instructions, no production-path writes and no source changes; therefore end-to-end execution was not started.

No validation/compile/TTS/render command was run against the production pipeline.

## D. Candidate test design (not executed)

Created `test-scene-plan.candidate.json` in this run folder as an unexecuted design artifact only (not validated/compiled/rendered). Intended profile/actions (all previously verified as supported for human): `wave`, `nod`, `point`, `cheer` with 3 dialogue segments and pauses; includes dialogue/action overlap conceptually. This is NOT proof of schema-validity or runtime result.

## E. Required measurements

Not measurable because pipeline execution was blocked before validation/compile/TTS/render.

| Action | JSON Start | JSON End | Compiled Start | Compiled End | MP4 Observed Start | MP4 Observed End | Delta | Result |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| (not run) | - | - | - | - | - | - | - | BLOCKED |

| Dialogue | JSON Start | JSON End | Audio Start | Audio End | Mouth Motion | Offset | Result |
|---|---:|---:|---:|---:|---|---:|---|
| (not run) | - | - | - | - | NOT_RUN | NOT_MEASURABLE | BLOCKED |

## F. Final status

```text
JSON_VALIDATION: BLOCKED
COMPILE_STATUS: BLOCKED
TTS_STATUS: BLOCKED
VIDEO_RENDER_STATUS: BLOCKED
ACTION_TIMING_STATUS: BLOCKED
DIALOGUE_AUDIO_STATUS: BLOCKED
LIP_SYNC_STATUS: NOT_RUN
VISUAL_REVIEW_STATUS: PENDING_USER
USER_ACCEPTANCE_STATUS: PENDING_USER
```

## G. Single next blocker

**Pipeline output isolation is not supported by current Director/compile/render code paths (fixed `v2/data/director/projects`, `v2/scenes`, `v2/render/director` write locations; no safe output override).** A user-approved, minimal code/config change (or an explicitly approved disposable isolated workspace/copy strategy) is required before a real Scene JSON -> TTS -> MP4 timing run can be executed without risking production data.

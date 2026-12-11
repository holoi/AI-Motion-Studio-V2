# Stage 1B.3 Implementation Plan

## Baseline
- BASELINE_BRANCH: master
- BASELINE_HEAD: a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d
- WORKTREE_STATUS: DIRTY (many unrelated modified/untracked files; preserved, no staging/reset/clean)
- Baseline evidence read: docs/qa/stage-1b2-audio-layout/20261210-031500/* (report/root cause/timing/layout/ffprobe/compare)

## Root Cause (verified in source)
- modules/voice/backend/main.py::_synth_one exports synthesized chunk as chunk_{i}.wav and stores speech_duration = len(spoken)/1000 from full WAV (includes Piper trailing silence).
- merge_chunks() sets ctual_end = actual_start + speech_duration (full chunk file duration) and then appends pause_after as separate silence after the full chunk. => double pause: trailing silence inside chunk + explicit pause_after.
- pause_after is not baked in chunk (pause_baked_in=False) but timing still double-counts because trailing silence remains inside speech_duration.
- Director (	ools/v2_director.py normalise_manifest/compile_plan) uses ctual_start/actual_end spans and copies full chunk when span==file duration, so trailing silence enters scene/MP4 audio.
- Portrait subtitle default in 	ools/v2_scene_build.py is 	opPercent 73, fontSize 54, padding 12, widthPercent 88 (safe bottom margin 180). Stage 1B.2 frame measurement showed caption band y~1402-1493 overlapping calf/foot zone (~1560-1600 visible).

## Files To Modify (scoped)
- modules/voice/backend/config.py — add conservative trailing-trim config constants (versioned).
- modules/voice/backend/main.py — use trim/export helper for generate+regenerate; persist raw/processed/trim metadata; keep timeline semantics consistent.
- 	ools/v2_scene_build.py — adjust portrait caption defaults (9:16 only) to safer lower position.
- 	ools/tests/test_c2b2b1_voice_backend_write_paths.py? (no, unrelated) — NOT modified.

## Files To Add
- modules/voice/backend/audio_trim.py — pure trailing-silence trim/export helper (testable, no FastAPI side effects).
- 	ools/tests/test_stage1b3_audio_trim.py — targeted unit tests for trim behavior.
- 	ools/tests/test_stage1b3_caption_layout.py — targeted tests for portrait/landscape caption layout.
- docs/qa/stage-1b3-production-integration/20261211-041000/* — plan/report/evidence.

## Protected / Not Touched
- All existing projects/audio/video/model/cache/archive/evidence.
- Stage 1B/1B.1/1B.2 evidence files.
- Unrelated dirty source/docs files.
- No schema/framework/renderer/architecture changes.

## Implementation Steps
1. Baseline audit + plan (this file).
2. Add pure audio trim helper + config constants; integrate in generate/regenerate paths.
3. Keep original WAV (chunk_{i}.raw.wav), export processed merge WAV (chunk_{i}.wav) after conservative trim.
4. Set speech_duration/manifest timing from processed WAV used for merge; keep pause_after separate.
5. Add trim metadata (aw_audio_path, 	rim_info) and include trim policy in audio cache key.
6. Update portrait vertical caption defaults only; keep landscape defaults unchanged.
7. Add/Run targeted tests.
8. Run isolated QA render (new QA root outside production) + collect ffprobe/frame/audio evidence.
9. Write Stage 1B.3 report + Stage 1B.2 evidence correction + checksums.

## Targeted Tests
- python -m pytest tools/tests/test_stage1b3_audio_trim.py tools/tests/test_stage1b3_caption_layout.py -q
- Existing related tests if safe/relevant: 	ools/tests/test_c2b2b1_voice_backend_write_paths.py (only if directly relevant; avoid broad regressions).

## Stop Conditions
- Cannot prove safe trim endpoint / risk of clipping Vietnamese finals.
- Any need to alter original audio assets or schema/architecture.
- Cache invalidation cannot be guaranteed.
- Portrait fix leaks into landscape.
- Test/regression failure without clear narrow fix.
- QA worker/process cannot be controlled.

## Notes
- -35 dB / 120 ms are baseline values from Stage 1B.2; implementation will use config defaults but guard with min-speech/pad/end-of-file checks and fallback to original.
- No visual/audio/user acceptance PASS will be claimed.

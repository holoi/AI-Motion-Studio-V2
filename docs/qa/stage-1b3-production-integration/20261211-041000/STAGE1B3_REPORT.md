# Stage 1B.3 Production Integration Report

## Status
**PARTIAL (code + targeted tests complete; isolated real QA render NOT executed in this session).**

Visual acceptance: **PENDING_USER**. Audio acceptance: **PENDING_USER**. User acceptance: **PENDING_USER**.

## Baseline
- Branch: `master` @ `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Worktree dirty (preserved). Baseline captured in `BASELINE_*.txt`.
- Stage 1B/1B.1/1B.2 evidence untouched. 1B.2 numeric correction written in `STAGE1B2_EVIDENCE_CORRECTION.md`.

## Gate A — TTS trailing silence (integrated in production source)
**Root cause (confirmed):** `main.py` exported full Piper chunk WAV and set `speech_duration = full WAV duration`; `merge_chunks()` used that as `actual_end` then appended `pause_after` when `pause_baked_in=false` => trailing silence inside chunk + explicit pause = double pause. Director copied by `actual_start/end`.

**Changes:**
- `modules/voice/backend/config.py`: added trim policy constants (`ENABLED=True`, `DB=-35.0`, `MIN_MS=120`, `PAD_MS=120`, `MIN_SPEECH_MS=250`, `VERSION=v1`).
- `modules/voice/backend/main.py`:
  - `detect_silence` import.
  - `_trim_trailing_silence(audio)`: trims only trailing silence reaching EOF (30ms tolerance), min-silence check, 120ms safety pad, min-speech guard, all-silence/empty/invalid/exception fallback to original. No leading trim, no time-stretch.
  - `_export_chunk_audio(...)`: keeps original `chunk_{i}.raw.wav`, writes processed merge `chunk_{i}.wav`.
  - `_segment_audio_key(...)` now includes trim policy (`schema:3`) for cache invalidation.
  - `_run_generation` + `regenerate_chunk`: use processed duration for `speech_duration/actual_end` basis; store `raw_audio_path` + `trim_info`; keep `pause_baked_in=false`.
  - `merge_chunks()` semantics unchanged: uses processed `speech_duration` and appends `pause_after` only when not baked in.

**Safety:** fallback original on ambiguity/error; no overwrite of original WAV; pause_after remains Director pause.

## Gate B — Portrait subtitle layout (integrated)
- `tools/v2_scene_build.py` vertical defaults only: `topPercent 73->83`, `fontSize 54->46`, `padding 12->8`, `widthPercent 88->86`, `safe bottom 180` unchanged.
- Landscape defaults unchanged.
- 1080x1920 calc: top ~1594px; 2-line max block ~131px; bottom ~1725px <= 1740 safe limit.

## Gate C — Targeted tests
Added: `tools/tests/test_stage1b3_audio_trim.py`, `tools/tests/test_stage1b3_caption_layout.py`.
Result: **11 passed, 1 warning** (pydub audioop deprecation). Evidence: `TARGETED_TESTS.txt`.

## Gate D — Isolated real QA render
**NOT RUN (blocked by controlled-runtime constraint / session recovery).** No production worker/server started.
Needed next: isolated `D:\AMS_QA_STAGE1B3\<timestamp>\` run, pipeline project->validate->compile->TTS->merge->render, portrait 1080x1920 30fps 2 chars 2 scenes >=4 Vietnamese segments, ffprobe/frames/contact sheet/audio timing/checksums.

## Risk / transparency
An intermediate patch script accidentally removed a large middle section of `modules/voice/backend/main.py`. It was reconstructed from `HEAD:modules/voice/backend/main.py` plus the intended Stage 1B.3 changes; syntax/tests pass and HEAD functions (`merge_chunks`, `regenerate_chunk`, etc.) are present. **If any pre-existing dirty edits existed only inside that replaced middle section, they may have been lost.** Diffs outside that section remain. Review before commit.

## Acceptance
- Code integration: PARTIAL (ready for isolated QA render)
- Targeted tests: PASS
- Real QA render: NOT RUN
- Visual/Audio/User: **PENDING_USER**

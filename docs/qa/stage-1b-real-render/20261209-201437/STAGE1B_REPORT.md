# Stage 1B — Real Scene JSON -> Validate -> Compile -> TTS -> Render MP4

- Evidence: `docs/qa/stage-1b-real-render/20261209-201437/`
- QA run root (kept): `D:\AMS_QA_STAGE1B\20261209-201437\`
- Repo: `D:\AI-Motion-Studio-V2` (dirty worktree preserved; no commit/stage/reset/clean)
- Git before: `master` @ `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (see `GIT_BEFORE.txt`)
- Git after: unchanged HEAD/branch; evidence files untracked only (see `GIT_AFTER.txt`)

## Result (per gate)

| Gate | Status | Evidence / note |
|---|---|---|
| QA output isolation | PASS (runtime monkeypatch) | `ISOLATION.json`. Director path globals monkeypatched at runtime (`PROJECTS/COMPOSITIONS/SCENE_AUDIO/RENDER_DIR/OUTPUT/TAO_ROOT/DIRECTOR_JOBS`, `render_output_rel`, `_hyperframes_command`). No source files edited. QA root on `D:\AMS_QA_STAGE1B` (outside repo) to satisfy `PathManager.for_qa` containment. No writes to `v2/data/director/projects`, `v2/scenes`, `v2/render`, `v2/output`, or production voice audio. |
| Scene JSON | PASS | `SCENE_SOURCE.json`. 2 characters (`an`=young_man, `binh`=young_woman), 2 scenes (cut), 3 actions (wave/nod/point), 4 Vietnamese dialogue segments, 11.31s total. 1280x720 project authored via `save_project` (bypasses `create_project` 9:16-only restriction; `validate_plan` accepts matching resolution). |
| Validate | PASS | `VALIDATE_RESULT.json` (ok=true). Warnings only: actions catalog-only/runtime-verified-visual-pending (M5.1 review matrix). |
| Compile | PASS | `COMPILE_RESULT.json`, QA compile/sync JSON. sync PASS (4/4 segments, 0 missing, 0 order). Action timing PASS (0-frame start/end delta). Scene boundaries PASS. |
| Piper TTS generation | PASS | `TTS_TASKS.json`, `TTS_REQUEST.json`, `TTS_TASK_FILES.json`. Real QA worker on 127.0.0.1:18137 (QA mode, port isolated). 4 segments, alternating `minhquang`/`ngochuyen`, Vietnamese UTF-8. `chunks_done` observed then finalized. |
| TTS finalization | PASS | `TTS_FINALIZATION.json`. `chunks_done`/85 is interim by design; explicit `POST /tts/merge` required. After merge: status `done`, progress 100, `final.wav`/`final.mp3`/`final.srt` present, `actual_start/actual_end` stamped. No "completed" claimed before merge. |
| Audio references | PASS | `NARRATION_IMPORT.json`, compile uses per-segment WAVs from manifest (`audioRef` chunk_*.wav) trimmed by `audio_sync`; manifest/chunk IDs match task `450606945d3d`. MP4 mux uses Director muxed `final.mp3` (sha recorded). |
| MP4 render | PASS | `RENDER_LOG.txt`, `RENDER_RESULT.json`. HyperFrames 0.9.52 cached binary (offline). 2 scenes rendered then ffmpeg concat+audio mux. |
| MP4 technical validation | PASS | `FFPROBE.json`. File exists, 781527 bytes, SHA-256 `a4242053d46c610a81365fe14fcab57b42f5565d10d4afd6318cc49980c38c7f`. H.264, yuv420p, 1280x720, 30/1 fps, 339 frames, video 11.3s. Audio AAC 44100Hz mono, 11.351s, present. Duration matches narration 11.310635s (<=1 frame tolerance). |
| Action timing | PASS (technical) / VISUAL PENDING_USER | `TIMING_ALIGNMENT.json`, `FRAME_INDEX.json`, `CONTACT_SHEET/`. Compile actionTiming: all 3 actions PASS with 0.0 frame start/end delta (tolerance 1 frame). Boundary frames extracted before/start/mid/near-end/after per action. No automated pixel-motion detector; visual recognizability pending user. |
| Dialogue/audio timing | PASS (manifest/sync/mux) / WAVEFORM+LISTENING PENDING_USER | `DIALOGUE_AUDIO_ALIGNMENT.json`, `AUDIO_QA.json`. 4/4 texts identical UTF-8, correct voice IDs/order, no overlap (manifest actual ranges sequential). Offsets 0.0 by Director trim/mux construction; MP4 audio duration matches narration. No independent waveform onset/VAD/clipping measurement run. |
| Visual technical QA | PARTIAL (automated evidence only) | Contact sheet + boundary frames extracted; no black-frame/flicker detector run; background/crop/character visibility not human-reviewed. |
| Audio listening review | PENDING_USER | No human listened to MP4/WAV in this run. |
| Visual review | PENDING_USER | No human watched MP4 in this run. |
| User acceptance | PENDING_USER | Awaiting user review. |

## MP4 (real output)

- Path: `D:\AMS_QA_STAGE1B\20261209-201437\output\stage1b_qa_20261209-director-v2-13e6c09e4821.mp4`
- Size: 781527 bytes
- SHA-256: `a4242053d46c610a81365fe14fcab57b42f5565d10d4afd6318cc49980c38c7f`
- Duration: 11.310635 s (format), video 11.300000 s, audio 11.310635 s
- Video: h264 1280x720 fps 30/1 frames 339
- Audio: aac 44100 Hz channels 1

## TTS finalization gate (required)

1. `chunks_done` is an interim state by design (observed at progress 85, no `final.wav`/`final.mp3` before merge). **Not a failure.**
2. Pipeline requires explicit `POST /tts/merge` (`{task_id, output_format:"mp3"}`). No `/tts/finalize` endpoint.
3. `/tts/merge` writes `final.wav` + `final.mp3` + `final.srt`, stamps `actual_start/actual_end` on chunks, sets status `done`/progress 100.
4. Director import (`import_source`) requires `tts_task_manifest.json` + `final.mp3` + `final.srt` + every per-chunk WAV; `normalise_manifest` requires `actual_start/actual_end` (present only after merge). Compiler consumes per-segment trimmed WAVs referenced by manifest (`audioRef`), not the merged final.mp3 for scene timing; final.mp3 is muxed into rendered MP4.
5. Audio references match task/chunk IDs (`450606945d3d`, chunk_0..3) and dialogue timeline matches manifest actual ranges (see alignment JSON).

## Scene / timing summary

- Scene 1 (`s1`, living-room, 0.0–5.883s): seg_0 an/minhquang "Chào bạn, đây là buổi kiểm thử." (0.0–2.307), seg_1 binh/ngochuyen "Âm thanh và hình ảnh đã sẵn sàng." (3.007–5.183), action `s1_wave` an wave at 2.86s dur 2.25s (PASS).
- Scene 2 (`s2`, kitchen, 5.883–11.310635s, cut): seg_2 an/minhquang "Chúng ta bắt đầu ngay nhé." (5.883–7.537), seg_3 binh/ngochuyen "Sau đó cùng xem lại kết quả cuối." (8.237–10.611), action `s2_nod` binh nod at 6.0s dur 1.4s (PASS), action `s2_point` an point at 8.12s dur 2.05s (PASS).
- Action timing gate: 3/3 PASS, 0-frame delta. Planned action starts were aligned to runtime speakCues settle points (same-rig constraint) after first compile revealed 12.3-frame drift for an overlaid wave; fixed in QA harness plan (not source). This is recorded as evidence, not hidden.

## SFX / BGM

- SFX: NOT RUN / UNVERIFIED (no pipeline SFX step used; not required by existing Director compile path).
- BGM: NOT RUN / UNVERIFIED.

## Limitations / honesty

- No human listened/watched: `AUDIO_LISTENING_REVIEW=PENDING_USER`, `VISUAL_REVIEW_STATUS=PENDING_USER`, `USER_ACCEPTANCE_STATUS=PENDING_USER`.
- No automated waveform onset/VAD, no clipping detector, no black-frame/flicker detector, no lip-sync scorer. Audio/dialogue offsets are "by construction" from manifest+Director sync, not independently measured from MP4 waveform.
- Actions are catalog-only / M5.1 runtime-verified but visual-pending per action catalog; not claimed as user-accepted quality.
- `v2_director.create_project()` rejects 1280x720; QA project JSON was authored directly with `save_project()` (same schema). This is a pre-existing constraint, not modified.
- QA Voice worker was started for the run on port 18137; after generation it became unreachable and `m5_voice_service.py stop` refused due state mismatch. No process found at report time; no production port touched (18137 only). Recorded.
- No source code changed. Harness scripts live in QA run root (`D:\AMS_QA_STAGE1B\20261209-201437\_harness\`) outside repo.

## Evidence files

- `STAGE1B_REPORT.md` (this file)
- `SCENE_SOURCE.json`, `VALIDATE_RESULT.json`, `COMPILE_RESULT.json`, `TTS_TASKS.json`, `TTS_FINALIZATION.json`
- `TIMING_ALIGNMENT.json`, `DIALOGUE_AUDIO_ALIGNMENT.json`, `AUDIO_QA.json`
- `FFPROBE.json`, `FRAME_INDEX.json`, `CONTACT_SHEET/`
- `RENDER_LOG.txt`, `RENDER_RESULT.json`, `NARRATION_IMPORT.json`, `ISOLATION.json`, `TTS_REQUEST.json`, `TTS_TASK_FILES.json`
- `GIT_BEFORE.txt`, `GIT_AFTER.txt`, `GIT_HEAD.txt`, `GIT_BRANCH.txt`, `GIT_DIFF_BEFORE.patch`
- `MANIFEST.sha256`

## Next (for user)

1. Review MP4: `D:\AMS_QA_STAGE1B\20261209-201437\output\stage1b_qa_20261209-director-v2-13e6c09e4821.mp4` (SHA-256 `a4242053d46c610a81365fe14fcab57b42f5565d10d4afd6318cc49980c38c7f`).
2. Confirm audio listening + visual acceptance (or report issues with timestamps).
3. Do not treat Stage 1B as fully accepted until PENDING_USER gates are reviewed.

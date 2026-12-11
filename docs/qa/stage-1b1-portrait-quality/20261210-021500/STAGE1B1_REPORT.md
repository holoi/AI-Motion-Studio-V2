# Stage 1B.1 — Portrait 9:16 Quality Pass

- Evidence: `docs/qa/stage-1b1-portrait-quality/20261210-021500/`
- QA run root (kept): `D:\AMS_QA_STAGE1B1\20261210-021500\`
- Git before: `master` @ `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (dirty preserved; see `GIT_BEFORE.txt`)
- Git after: unchanged HEAD/branch; only new evidence/untracked QA artifacts (`GIT_AFTER.txt`)

## Result

| Gate | Status | Evidence / note |
|---|---|---|
| Gate A — create_project() 9:16 normal flow | PASS (TECHNICAL) | `CREATE_PROJECT_RESULT.json`. Used `v2_director.create_project()` (no `save_project` bypass). Payload vertical 1080x1920, fps 30. Project created successfully. |
| QA output isolation | PASS (runtime monkeypatch) | `ISOLATION.json`. Same runtime-only monkeypatch approach as Stage 1B; QA root outside repo (`D:\AMS_QA_STAGE1B1`). No production paths written. |
| Scene JSON / Validate | PASS (TECHNICAL) | `SCENE_SOURCE.json`, `VALIDATE_RESULT.json`. 2 chars, 2 scenes, 3 actions, 4 Vietnamese segments, 11.70s, 1080x1920. Warnings: actions catalog-only/runtime-verified visual-pending. |
| Compile | PASS (TECHNICAL) | `COMPILE_RESULT.json`. Sync PASS (4/4, 0 missing/order). Action timing PASS (max delta 0.09 frames). Boundaries SAFE_TAIL. |
| Piper TTS generation | PASS (TECHNICAL) | `TTS_TASKS.json`. Real QA worker 127.0.0.1:18139, Piper `minhquang/ngochuyen`, 4 segments, UTF-8. |
| TTS merge/finalization | PASS (TECHNICAL) | `TTS_FINALIZATION.json`. `chunks_done` interim observed -> explicit `/tts/merge` -> done/100, final wav/mp3/srt + actual_start/end stamped. |
| MP4 render | PASS (TECHNICAL) | `RENDER_LOG.txt`, `RENDER_RESULT.json`. HyperFrames 0.9.52 cached binary, ffmpeg mux. |
| MP4 technical validation | PASS (TECHNICAL) | `FFPROBE.json`. H.264 yuv420p, 1080x1920, 30/1 fps, 351 frames, 11.70s. AAC 44100Hz mono 11.746s. Size 915482 bytes. SHA-256 `38ecaf1afd55714be16f9e8804061a3e08d3f2d8f7c598859a31b1371f11976f`. |
| Gate B — Character framing / subtitle safe area | TECHNICAL EVIDENCE ONLY / VISUAL_REVIEW_STATUS=PENDING_USER | Boundary frames extracted (`FRAME_INDEX/`, `CONTACT_SHEET/`). Portrait layout uses scene-build vertical defaults (cameraFill 0.58, cameraCenterY 0.38, caption topPercent 73%, width 88%). Character X positions set for 1080-wide canvas (330/760, height 760). No automated crop/overlap detector; no human visual signoff. **Do not mark Visual PASS without user review.** |
| Gate C — Audio quality / dialogue timing | PARTIAL (MEASURED) / AUDIO_LISTENING_REVIEW=PENDING_USER | `AUDIO_QA.json`, `TTS_SILENCE_ANALYSIS.json`, `DIALOGUE_AUDIO_ALIGNMENT.json`. Independent ffmpeg `silencedetect noise=-35dB:d=0.12` run on each chunk (energy threshold, not phoneme VAD). |
| Visual review | PENDING_USER |  |
| User acceptance | PENDING_USER |  |

## MP4

- Path: `D:\AMS_QA_STAGE1B1\20261210-021500\output\s1b1_portrait_20261210-director-v2-93e7474c361c.mp4`
- Size: 915482 bytes
- SHA-256: `38ecaf1afd55714be16f9e8804061a3e08d3f2d8f7c598859a31b1371f11976f`
- Duration: 11.701701 s (format) / video 11.700000 s / audio 11.701701 s
- Video: h264 1080x1920 fps 30/1 frames 351
- Audio: aac 44100 Hz channels 1

## Gate B evidence (framing/subtitle) — not a visual PASS claim

- Resolution is true portrait 1080x1920 (ffprobe).
- Characters placed at x=330 and x=760 with height=760 on 1080-wide canvas (symmetric margins ~ -30? No: positions are canvas x coordinates in scene space; actual pixel crop not measured automatically).
- Vertical caption layout defaults applied by `v2_scene_build`: top 73%, width 88%, font 54, cameraFill 0.58, cameraCenterY 0.38, safe margins top/bottom 96/180.
- Frames extracted at start/mid/end of each action and around cut (`FRAME_INDEX.json`). Contact sheet created.
- **Not verified automatically:** no head/hair crop detector, no foot crop detector, no subtitle-overlap detector, no lip-sync detector. User must review frames/MP4.

## Gate C — silence / timing (measured)

Baseline (Stage 1B chunk 0): silence_ratio 0.5436 (ffmpeg spans: 0.307s start, 0.511s internal, 0.617s trailing; 2.307s file) — flagged EXCESSIVE_SILENCE.

Stage 1B.1 chunk measurements (ffmpeg silencedetect noise=-35dB:d=0.12, independent):

| Chunk | Voice | Dur(s) | Speech est(s) | Lead(s) | Trail(s) | Silence ratio | Assessment |
|---:|---|---:|---:|---:|---:|---:|---|
| 0 | minhquang | 1.880 | 0.719 | 0.000 | 0.655 | 0.6177 | EXCESSIVE_SILENCE |
| 1 | ngochuyen | 4.090 | 2.083 | 0.126 | 0.721 | 0.4906 | EXCESSIVE_SILENCE |
| 2 | minhquang | 1.620 | 0.965 | 0.000 | 0.655 | 0.4044 | EXCESSIVE_SILENCE |
| 3 | ngochuyen | 2.320 | 1.255 | 0.000 | 0.615 | 0.4589 | EXCESSIVE_SILENCE |

- Manifest also flagged EXCESSIVE_SILENCE for chunks 0-3 (see `TTS_FINALIZATION.json`).
- Compared to Stage 1B chunk 0 (0.5436): chunk 0 is worse (0.6177) in this run; chunk 2 improved (0.4044); others remain high. **No clean PASS for natural-pause quality.**
- `pause_after` is 0.45s in plan; trailing silence measured inside chunk WAV is also large (0.61-0.72s). Risk of perceptual "double pause" (trailing silence inside clip + pause_after/scene spacing) — not auto-fixed (would require voice-engine/pause policy change; root cause not fully isolated).
- Dialogue order/voice IDs match. Manifest actual ranges are sequential (no overlap). Offsets by construction 0.0 (Director trim/mux) — **not independent MP4 waveform proof**.
- No clipping detector, no ASR forced alignment, no in-MP4 per-segment onset extraction.

## Answers to requested checks

1. **Luồng tạo project 9:16 có hoạt động không?** YES (TECHNICAL PASS). `create_project()` normal flow accepted vertical 1080x1920.
2. **Nhân vật còn bị crop không?** UNKNOWN / PENDING_USER. Frames extracted; no automated crop detector. Positions/heights set for portrait, but visual confirmation required.
3. **Phụ đề còn che nhân vật không?** UNKNOWN / PENDING_USER. Vertical safe layout applied (73% top, 88% width, margins). No overlap detector; requires user review.
4. **Nhịp thoại và khoảng im lặng đã cải thiện chưa?** NO / NOT PROVEN. Chunk 0 still EXCESSIVE_SILENCE (0.6177 > Stage 1B 0.5436). Chunks 1-3 also high (0.4044-0.4906). Manifest warned on all 4. Needs human listening + likely voice trim/pause tuning in a scoped follow-up.
5. **MP4 có đạt kiểm tra kỹ thuật không?** YES. ffprobe confirms 1080x1920 H.264 30fps AAC audio, duration/streams OK, SHA-256 recorded.
6. **Vấn đề còn tồn tại:** audio silence/pause quality not acceptable by automated threshold; no human listen/visual review; no lip-sync measurement; no crop/overlap automation; action catalog visual-pending.
7. **MP4 / SHA-256 / evidence:** MP4 `D:\AMS_QA_STAGE1B1\20261210-021500\output\s1b1_portrait_20261210-director-v2-93e7474c361c.mp4`; SHA-256 `38ecaf1afd55714be16f9e8804061a3e08d3f2d8f7c598859a31b1371f11976f`; evidence `docs/qa/stage-1b1-portrait-quality/20261210-021500/`.

## Safety / scope

- No source code changed. No commit/push/stage/reset/clean.
- Stage 1B evidence untouched.
- QA voice worker 18139 stopped after run (`m5_voice_service.py stop` PASS).
- No new M5 milestone.

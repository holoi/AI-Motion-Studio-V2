# Stage 1B.2 — TTS Tail & Subtitle Layout Fix (QA)

- Evidence: `docs/qa/stage-1b2-audio-layout/20261210-031500/`
- QA run root (kept): `D:\AMS_QA_STAGE1B2\20261210-031500\`
- Git before: `master` @ `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (dirty preserved; `GIT_BEFORE.txt`)
- Git after: unchanged HEAD/branch; only new evidence/untracked QA artifacts (`GIT_AFTER.txt`)

## Result

| Gate | Status | Evidence / note |
|---|---|---|
| Gate A — TTS trailing silence root cause (READ-ONLY audit) | PASS (TECHNICAL, scoped) | `TTS_ROOT_CAUSE.md`, code refs in `modules/voice/backend/main.py` + `tools/v2_director.py`. |
| Gate B — Silence measurement / A-B evaluation | PASS (MEASURED) / AUDIO_LISTENING_REVIEW=PENDING_USER | `TTS_BEFORE_AFTER.json`, `AUDIO_TIMING.json`. Option B selected by measured gap reduction; no human listening signoff. |
| Gate C — Subtitle safe area | TECHNICAL EVIDENCE ONLY / VISUAL_REVIEW_STATUS=PENDING_USER | `SUBTITLE_LAYOUT.json`, `FRAME_INDEX.json`, `CONTACT_SHEET/`. Caption moved down by QA harness monkeypatch (no source change). |
| Gate D — Real pipeline render QA (9:16) | PASS (TECHNICAL) | `CREATE_PROJECT_RESULT.json`, `VALIDATE_RESULT.json`, `COMPILE_RESULT.json`, `RENDER_RESULT.json`, `RENDER_LOG.txt`. |
| MP4 technical validation | PASS (TECHNICAL) | `FFPROBE.json`. |
| Visual review | PENDING_USER | |
| Audio listening review | PENDING_USER | |
| User acceptance | PENDING_USER | |

## Requested answers

1. **Đã tìm ra nguồn trailing silence chưa?** **YES (TECHNICAL).** Piper raw chunk WAV có trailing silence cuối (ffmpeg silencedetect -35dB, cũng còn ở -40/-45dB). `_synthesize_one()` chỉ normalize âm lượng, không trim. `merge_chunks()` đặt `actual_end = actual_start + speech_duration` với `speech_duration = full chunk WAV duration` (bao gồm trailing silence), rồi **nối thêm `pause_after` sau toàn bộ chunk**. Director compile copy/trim theo `actual_start/actual_end` nên trailing silence đi vào scene audio. => Cơ chế pause kép: *trailing silence bên trong chunk* + *pause_after được append sau chunk* (+ leading silence chunk sau nếu có).
2. **Có giải quyết được pause kép không?** **PARTIALLY (MEASURED, QA harness).** Option B (chọn): trim trailing silence ở ngưỡng -35dB, giữ pad 120ms, đặt `speech_duration/actual_end = trimmed duration`, `pause_after=0.35s` giữa câu, tail cuối 1.0s cho boundary. Gap ước lượng sau câu giảm: chunk0 1.231s→0.648s, chunk1 0.931s→0.513s, chunk2 0.855s→0.501s. Đây là fix trong QA artifact/harness (không sửa source). Chưa xác nhận bằng tai người dùng.
3. **Tiếng Việt có bị cắt âm đầu/cuối không?** **NOT PROVEN SAFE / PENDING_USER.** Không cắt leading; chỉ trim trailing silence được phát hiện ở -35dB và vẫn giữ 120ms pad. Không có ASR/phoneme forced-alignment để chứng minh không cắt phụ âm cuối. Cần user nghe.
4. **Subtitle còn che chân nhân vật không?** **IMPROVED BY MEASUREMENT, PENDING_USER VISUAL CONFIRM.** Stage 1B.1: top 73%, band đo được ~y1402-1493 (đè lên vùng cẳng chân; chân/giày thấy ~y1560-1600). Stage 1B.2: top 83%, font 46, pad 8, width 86% (QA monkeypatch). Band đo được trong frame Stage 1B.2: y1594-1667 (height 74px), nằm dưới vùng chân trước đó và trên safe-bottom limit 1740. Không có detector overlap tự động; cần user xem.
5. **Các hành động có còn hiển thị đúng không?** **TECHNICAL PASS / VISUAL PENDING.** Compile actionTiming PASS (delta 0 frames): wave start 1.943, nod 5.65, point 7.30. Boundary frames extracted; không có pixel-motion/lip-sync detector.
6. **MP4 có đạt technical validation không?** **YES.** ffprobe PASS.
7. **So sánh với Stage 1B.1:**

| Metric | Stage 1B.1 | Stage 1B.2 |
|---|---:|---:|
| MP4 | 781527B, 11.7s | 748982B, 9.966667s |
| Video | 1280x720 (Stage 1B) / 1080x1920 (Stage 1B.1 portrait) | 1080x1920 H.264 30/1 |
| Audio | AAC 44100Hz mono 11.746s | AAC 44100Hz mono 9.944853s |
| Caption topPercent | 73 | 83 (QA harness patch) |
| Caption measured band | y~1402-1493 (over calves) | y1594-1667 (below prior feet zone, above 1740 safe limit) |
| Chunk 0 silence ratio (raw chunk, -35dB) | 0.6177 | source same raw before trim; Option B trims trailing silence with 120ms pad |
| Inter-sentence gap est (chunk0->1) | 1.231s | 0.648s |
| Inter-sentence gap est (chunk1->2) | 0.931s | 0.513s |
| Inter-sentence gap est (chunk2->3) | 0.855s | 0.501s |
| TTS manifest warns EXCESSIVE_SILENCE | 4/4 | source manifest 4/4; QA A/B manifest rebuilt for Option B (not re-run through Piper warning path) |

## MP4 (Stage 1B.2)

- Path: `D:\AMS_QA_STAGE1B2\20261210-031500\output\s1b2_portrait_20261210-director-v2-6939d5cd086e.mp4`
- Size: 748982 bytes
- SHA-256: `eb8eea45fabe205903240b4a8fc3d2877a2e384cbb6e4a99efd17ec0d6dc294f`
- Duration: 9.966667s (format) / video 9.966667s / audio 9.944853s
- Video: h264 1080x1920 fps 30/1 frames 299
- Audio: aac 22050Hz channels 1

## Scope / safety

- No source code changed. No commit/push/stage/reset/clean.
- Stage 1B / 1B.1 evidence untouched.
- QA voice worker 18141 started for environment parity then stopped (`VOICE_START.json`, stopped in log context).
- Fixes applied only in QA artifacts/harness: Option B trimmed audio manifest+WAV and runtime monkeypatch for caption layout. Production code remains unchanged.
- No new M5 milestone.

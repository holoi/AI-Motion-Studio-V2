# Milestone 5.1 — Compile Hotfix & Real Production E2E

**Ngày:** 2026-11-27  
**Trạng thái kỹ thuật:** PASS  
**Trạng thái tổng:** **PARTIAL** — bằng chứng kỹ thuật thật đã hoàn tất; thẩm mỹ và nghiệm thu cuối vẫn chờ người dùng.  
**Baseline:** `a0fce9f0b7d0775d12039e742a8bfdcfe3c13f33` · **source hotfix tại local commit** `872a59590982477b1ae2b95010d259500fcefecb` · **không push** · không Milestone 6 · không V3. Báo cáo và aggregate JSON được commit local riêng sau khi sinh.

Pilot **`p877be90ae19` — Cuộc gọi về cho mẹ** được chạy lại từ đầu bằng Director JSON thật do người dùng cung cấp, đi qua Validate → Compile → Master Preview → Render → MP4. Không tạo lại voice, không đổi kịch bản, mốc narration, AI Context, Director JSON, runtime, rig, TTS, HyperFrames hay TaoGiongDoc; không nới tiêu chí validator.

## 1. Nguyên nhân lỗi Compile im lặng

`ROOT_CAUSE_STATUS = CONFIRMED`. Bằng chứng: `docs/qa/m5-1-compile-repro.json` và screenshot `docs/qa/screenshots/m5-1/compile-silent-repro.png`.

- `compilePlan()` trước đây gọi `await directorAction('compile', state.plan)` mà không đặt trạng thái loading trước `await`. Vì `POST /api/v2/director/project/m5_p877be90ae19/compile` là long-running/synchronous, trang không hiển thị loading, elapsed, phase, log hay thông báo trong suốt request.
- Sau khi thêm job bất đồng bộ, một lỗi thứ hai xuất hiện: manifest narration để mọi `audioRef` trỏ tới `final.mp3` đầy đủ 45.98s, nên bản compile đầu tiên sao chép cả file cho từng segment.
- Lỗi thứ ba: `audio_sync_report()` đọc `pauseAfter` không tồn tại trong narration; worker thread kết thúc nhưng job vẫn ở `running`, làm Render gate không mở.

## 2. Cách sửa (additive, không đổi dữ liệu gốc)

- Thêm API job compile bất đồng bộ với progress/log/cancel/timeout được lưu ra đĩa; giữ synchronous `POST .../compile` để tương thích. Mọi exception của worker giờ thành terminal `error`, không để job `running` giả.
- UI Director phản hồi ngay: loading, elapsed, phase/scene, scene hoàn thành, log, Cancel an toàn, Retry, lỗi tiếng Việt kèm chi tiết/copy, rồi COMPILE OK kèm scene count, duration, fingerprint và liên kết Master Preview/Render. Một lần bấm chỉ tạo một job (`compileSubmissionCount = 1`).
- Compiler tạo bản audio tạm cho từng segment bằng authoritative `start`/`end`; `narration.json`, plan, context và timestamp gốc không bị ghi đè.
- `audio_sync_report()` tính gap khai báo từ `next.start - current.end` và gap biên dịch từ placement thực; so khớp caption bằng `_text_key()` để bỏ whitespace.
- Phát hiện trường hợp hai câu liên tiếp do cùng một rig nói: runtime có 0.55s settle cộng 0.1s `stepGap` ở hai đầu idle, nên gap 0.58s không thể đạt với mặc định. Compile scene dùng option có sẵn của runtime `stepGap = 0`; retime vẫn đo và đặt từng câu đúng thời gian narration. **Không sửa runtime, rig hay tolerance.**
- Job lookup không còn dùng cache in-memory làm nguồn sự thật khi file job đã bị xoá; `renderCompileJob()` đồng bộ ngay tín hiệu `__m5Ready` để một job `done` cũ không bao giờ bị đọc nhầm thành job vừa bấm. E2E chỉ thoát vòng đợi Compile sau khi thấy job ở trạng thái hoạt động và artifact 8 scene có trên đĩa.
- Master Preview phát từ scene iframe thật theo master audio clock: play/pause/stop/seek, tự đổi scene, subtitle, 9:16 fit kể cả fullscreen (stage 506.25×900, tỉ lệ 0.5625, nằm trọn trong shell), không audio trùng. Render UI có progress tổng/per-scene, elapsed, log, Cancel, Retry rồi player MP4/path/size/duration/resolution/FPS.

**Files thay đổi**

- `tools/v2_director.py`
- `tools/serve.py`
- `tools/scene.py`
- `tools/v2_scene_build.py`
- `v2/director.html`
- `v2/timeline.html`
- `v2/render.html`
- `tools/m5_1_compile_repro.py`
- `tools/m5_1_compile_hotfix_e2e.py`
- `tools/m5_1_mp4_verify.py`

## 3. Bằng chứng E2E production

- UI evidence: `docs/qa/m5-1-compile-hotfix/m5-1-compile-hotfix-ui.json`
- Console: `docs/qa/m5-1-compile-hotfix/console.log`
- Network: `docs/qa/m5-1-compile-hotfix/network.log`
- Backend: `docs/qa/m5-1-compile-hotfix/backend-studio.log`, `run/studio-hotfix.log`
- Job logs copied từ `v2/render/jobs/`
- Files bằng chứng (trong `docs/qa/m5-1-compile-hotfix/`):

- `docs/qa/m5-1-compile-hotfix/backend-studio.log` (154 bytes)
- `docs/qa/m5-1-compile-hotfix/compile-before-hotfix.json` (29777 bytes)
- `docs/qa/m5-1-compile-hotfix/compile-job-mc167261f8de10.log` (1534 bytes)
- `docs/qa/m5-1-compile-hotfix/compile-job-mc9083bd071dc2.log` (1457 bytes)
- `docs/qa/m5-1-compile-hotfix/compile-job-mcaf600f50ef5d.log` (1457 bytes)
- `docs/qa/m5-1-compile-hotfix/console.log` (3 bytes)
- `docs/qa/m5-1-compile-hotfix/contact-sheet.png` (216711 bytes)
- `docs/qa/m5-1-compile-hotfix/m5-1-compile-hotfix-ui.json` (367803 bytes)
- `docs/qa/m5-1-compile-hotfix/m5-1-mp4-verification.json` (19168 bytes)
- `docs/qa/m5-1-compile-hotfix/network.log` (163131 bytes)
- `docs/qa/m5-1-compile-hotfix/render-job.log` (158484 bytes)
- `docs/qa/m5-1-compile-hotfix/thumb_01.png` (28493 bytes)
- `docs/qa/m5-1-compile-hotfix/thumb_02.png` (32099 bytes)
- `docs/qa/m5-1-compile-hotfix/thumb_03.png` (24018 bytes)
- `docs/qa/m5-1-compile-hotfix/thumb_04.png` (27276 bytes)
- `docs/qa/m5-1-compile-hotfix/thumb_05.png` (22282 bytes)
- `docs/qa/m5-1-compile-hotfix/thumb_06.png` (27765 bytes)
- `docs/qa/m5-1-compile-hotfix/thumb_07.png` (27764 bytes)
- `docs/qa/m5-1-compile-hotfix/thumb_08.png` (30069 bytes)
- `docs/qa/m5-1-compile-hotfix/screenshots/01-director-validate-ok.png` (94665 bytes)
- `docs/qa/m5-1-compile-hotfix/screenshots/02-director-compile-running.png` (97641 bytes)
- `docs/qa/m5-1-compile-hotfix/screenshots/03-director-compile-done.png` (104304 bytes)
- `docs/qa/m5-1-compile-hotfix/screenshots/04-master-preview-s1.png` (104044 bytes)
- `docs/qa/m5-1-compile-hotfix/screenshots/05-master-preview-s3-subtitle.png` (104044 bytes)
- `docs/qa/m5-1-compile-hotfix/screenshots/06-render-running.png` (98578 bytes)
- `docs/qa/m5-1-compile-hotfix/screenshots/07-render-mp4-result.png` (123276 bytes)

Kết quả chính:

| Status | Giá trị |
|---|---|
| `ROOT_CAUSE_STATUS` | `CONFIRMED` |
| `VALIDATION_STATUS` | `PASS` |
| `COMPILE_STATUS` | `PASS` |
| `COMPILE_UI_FEEDBACK_STATUS` | `PASS` |
| `MASTER_PREVIEW_STATUS` | `PASS` |
| `RENDER_UI_FEEDBACK_STATUS` | `PASS` |
| `AUDIO_SYNC_STATUS` | `PASS` |
| `SUBTITLE_SYNC_STATUS` | `PASS` |
| `RENDER_STATUS` | `PASS` |
| `CHATGPT_WEB_PILOT_STATUS` | `PASS` |
| `VISUAL_REVIEW_STATUS` | `PENDING_USER` |
| `USER_ACCEPTANCE_STATUS` | `PENDING_USER` |
| `REAL_SHORT_VIDEO_STATUS` | `USER_INPUT_REQUIRED` |
| `REAL_LONG_VIDEO_STATUS` | `BLOCKED_ON_SHORT_ACCEPTANCE` |

- Validate OK: 0 error, 0 warning, 8 scenes, 10 segments.
- Compile OK: 8 scenes, 45.980s, fingerprint `d489fd0a617561f543605c51d48d548ff3ecb5f6e662b2580fa6ead71deb0d3b`, `compileVersion=m4-compile/3`.
- Audio sync: `PASS`; problems: `không có`.
- Master Preview: 8 scene thật, audio clock tách biệt, subtitle theo segment, fullscreen stage 9:16 fit `0.5625` (nằm trọn trong shell: `True`).
- Render: `renderVersion=m4-render/2`, timeline `PASS`, `1380` frames / `46.0s`.

## 4. MP4 thật & verification

- MP4: `v2/output/m5_p877be90ae19-director.mp4` · 6456446 bytes · SHA-256 `00bc27e8654f0270826b8074c9f268b4710f38d62c5188b9d45045eccb5fdd74`
- Contact sheet: `docs/qa/m5-1-compile-hotfix/contact-sheet.png`
- Verification JSON: `docs/qa/m5-1-compile-hotfix/m5-1-mp4-verification.json`
- Verification checks thất bại: `không có`
- Probe: H.264 / AAC / 1080×1920 / FPS 30.00127383125982 / duration 45.998047s.
- Blackdetect: `0` interval; silencedetect >2s: `0` gap; subtitle cues: `10`.
- Render verify: `{"ok": true, "duration": 45.998047, "expected": 45.98, "videoDuration": "45.998047", "videoFrames": 1380, "fps": "30/1", "width": 1080, "height": 1920, "videoCodec": "h264", "audioCodec": "aac", "sampleRate": "44100", "channels": 1, "bytes": 6456446, "path": "v2/output/m5_p877be90ae19-director.mp4", "audioSha256": "8bfeadce40d6e526b092f58640b6b8f627d3b98b1110ddac1cc7d2cae5bb8aa5"}`

Contact sheet chỉ là bằng chứng để người dùng xem; agent **không** tự đánh giá thẩm mỹ hay tự nghiệm thu.

## 5. Hash & preservation

| Artifact | SHA-256 |
|---|---|
| Director JSON đã tải | `C72C2B4246917F8B376A8584EA55497CFFA73DE0FD97263189CEFEB86DC56B5C` |
| plan.json đã lưu | `e30e8e92f0118eac82b87e5f2d7bc66b229b7b5927fbde52175af65d624ce137` |
| script baseline | `20174eef865fa0f5938df32d8a7a93b4e64578ef95a605eb3f4634666823bde7` |
| WAV baseline | `3e12bdc7c8d6747aae2a18ae0c88f6d51d5f6f87578f90b5801915fa8586407b` |
| MP3 narration baseline | `8bfeadce40d6e526b092f58640b6b8f627d3b98b1110ddac1cc7d2cae5bb8aa5` |
| SRT baseline | `cb2ef20401d417f460d5aa6dca3aecd9b2032831d9b49d91861a36b36ddce04f` |
| contextHash | `4c5e8df2e6f8537b3ff6332ebd7630627788b3b67cdf195b5cce39672c5d9734` |
| instructionsHash | `9873b8004866d34e93538ed42dd80e5f42c6563ea7eb6f2016c272d9cb64a52b` |
| MP4 render | `00bc27e8654f0270826b8074c9f268b4710f38d62c5188b9d45045eccb5fdd74` |

Machine-readable aggregate: `docs/qa/m5-1-compile-hotfix.json`.

## 6. Điểm dừng & bàn giao

- `VISUAL_REVIEW_STATUS = PENDING_USER`, `USER_ACCEPTANCE_STATUS = PENDING_USER`. Chỉ người dùng được phép duyệt contact sheet/MP4 và nâng các trạng thái này.
- `REAL_SHORT_VIDEO_STATUS = USER_INPUT_REQUIRED`; `REAL_LONG_VIDEO_STATUS = BLOCKED_ON_SHORT_ACCEPTANCE`.
- Không push, không Milestone 6, không V3. Source hotfix nằm ở local commit `872a59590982477b1ae2b95010d259500fcefecb`; báo cáo/aggregate JSON và một số runtime artifacts được commit local riêng hoặc để lại working tree.

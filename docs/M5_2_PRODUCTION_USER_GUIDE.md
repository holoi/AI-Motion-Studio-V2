# Hướng dẫn sản xuất video thật với M5.2 (V2)

Tài liệu này dùng cho người dùng cuối. Fixture A/B trong `evidence/qa-fixtures/` là dữ liệu QA, **không phải video production** và không nên dùng làm đầu ra cuối cùng. M5.2 đang ở trạng thái kỹ thuật `PARTIAL`: phần scheduling đã được kiểm chứng, nhưng thẩm định hình ảnh và nghiệm thu người dùng vẫn `PENDING_USER`.

## 0. Khởi động V2

```bat
cd /d D:\AI-Motion-Studio-V2
start-studio.bat
```

Launcher sẽ: chạy preflight → khởi động Voice Worker nội bộ (`127.0.0.1:8130`) → khởi động Studio (`http://127.0.0.1:8300/studio/`). Dùng `stop-studio.bat` để dừng cả hai. Không khởi động `D:\TaoGiongDoc`; V2 dùng bản voice sao chép trong `modules/voice/`.

Kiểm tra nhanh:

- Studio health: `http://127.0.0.1:8300/api/v2/health` → 200.
- Voice health qua Studio: `http://127.0.0.1:8300/v2/api/voice/tts/health` → `ready:true`, có `minhquang` và `ngochuyen`.

Nếu voice proxy trả **HTTP 503**, Worker 8130 đang chết. Chạy lại `python tools/m5_voice_service.py start` hoặc `start-studio.bat` sau khi đã dừng Studio. Không sửa audio hay narration để né lỗi 503.

## 1. Tạo dự án và nhập kịch bản

1. Mở `http://127.0.0.1:8300/studio/`.
2. Tạo project mới từ giao diện Projects; đặt tên, chọn khung hình `vertical` (1080×1920) hoặc `landscape` (1920×1080) và FPS 30 trước khi import narration.
3. Vào trang Script `/v2/script.html`, nhập kịch bản thật của bạn và lưu vào đúng project. Mỗi project nên có một narration duy nhất, đã attach audio.

## 2. Tạo giọng đọc và đính kèm narration

1. Vào Voice Studio `/v2/voice.html`.
2. Dán/kéo script, chọn giọng `minhquang` hoặc `ngochuyen`, bật chế độ nhịp phù hợp (`cham_rai` được dùng trong QA), rồi Generate.
3. Trong rhythm plan, chỉnh tốc độ/pause giữa các chunks nếu cần. Các trường `actual_start`/`actual_end` trong `tts_task_manifest.json` là mốc thời gian đáng tin cậy; `estimated_*` chỉ để lên kế hoạch.
4. Preview 1–2 câu trước khi generate dài. Nếu nghe chưa đúng, regenerate chunk đó thay vì kéo audio thủ công.
5. Quay lại project và attach narration (WAV/MP3 + SRT + taskId). Sau khi attach, mở lại AI Context — nếu narration thay đổi (kể cả chỉ sửa nhịp), context cũ sẽ stale.

Khi nào phải tạo lại AI Context: sau khi đổi script, đổi giọng, regenerate audio, chỉnh `actual_start`/`actual_end`, đổi pause, đổi fps/orientation, hoặc đổi catalog. Không dùng context của Fixture A/B cho project của bạn.

## 3. Xuất AI Context và Instructions

1. Trong project, mở phần AI Director / Context Export (`/v2/director.html` hoặc nút Export trong project).
2. Lưu hai file: `ai-director-context.json` và `instructions.md` vào thư mục bạn dùng để trao đổi với ChatGPT Web.
3. Context hiện tại ghi rõ: `narration.gaps` là số khoảng nghỉ đo được giữa các segment (kèm `gapDetails`, `leadIn`, `tailPadding`), audio duration + SHA-256, subtitle cues, catalog hash, `measuredDuration` (bằng chứng timing) và `productionReady` (chỉ khi có phê duyệt hình ảnh thật). Không action nào được tự động cấp visual-approved.

## 4. Gửi sang ChatGPT Web và nhập Director JSON

1. Dán nội dung `instructions.md` + `ai-director-context.json` vào ChatGPT Web theo đúng hướng dẫn trong file instructions.
2. Yêu cầu ChatGPT trả về **một JSON object duy nhất**, đúng `schemaVersion`, `projectId`, `catalogHash`, `contextRevision`, `narrationRef` (audioSha256 + duration) và `totalDuration` khớp narration.
3. Dán JSON đó vào project qua luồng Validate. Không tự viết thay Director JSON, không tự phát minh action/character/background ID. V2 không chạy ChatGPT Web cho bạn; nó chỉ validate/compile plan bạn nhập.

Quy tắc quan trọng trong plan:

- Mọi `start`, `end`, `at` là **giây tuyệt đối** tính từ đầu audio; không cộng dồn duration để dời segment sau.
- Dùng đúng 100% narration segment, mỗi segment một lần; không cắt/kéo/tăng tốc/chèn silence.
- Voice-over độc lập với action: đặt `talking:false` cho nhân vật đang diễn trong lúc có narration. Nhiều nhân vật có thể diễn đồng thời nếu không xung đột; mỗi instance chỉ một action tại một timestamp.
- Scene phải phủ liên tục 0 → `totalDuration`. Phần idle dư của composition thô được cắt đúng allocated duration lúc render; khoảng nghỉ giữa scene được đệm frame để không lệch audio/subtitle.
- Prop/target/partner phải tồn tại trong `casting`/`props`. `measuredDuration` chỉ áp dụng cho chính action đó; alias/variant/combo không kế thừa tự động. Nhiều action có prop vẫn `interactionVerified:false`, nên cần kiểm tra hình ảnh sau render.
- Chỉ `cut` được hỗ trợ, không dùng fade/dissolve hay HTML/CSS/JS trong plan.

## 5. Validate → Compile → Preview → Render

1. **Validate**: nếu có lỗi stale plan / stale narration, xuất lại AI Context rồi nhập Director JSON mới. Lỗi thường gặp: `contextRevision` không khớp, `narrationRef.audioSha256` khác audio đã import, `totalDuration` khác narration duration.
2. **Compile**: chỉ compile sau khi validate PASS. Kiểm tra `sync.status = PASS` trong compile report.
3. **Preview**: xem từng scene; kiểm tra camera đúng shot trong plan, subtitle nằm trong safe area, không crop nhân vật.
4. **Render MP4**: render từ project đã compile. Pipeline sẽ cắt từng scene theo span đã phân bổ, đệm gap bằng frame, concat rồi mux narration thật. Không mở render nếu sync chưa PASS.
5. **Xem video**: mở file MP4 trong tab Outputs / thư mục output của project. Kiểm tra audio/subtitle khớp, sau đó mới đánh giá hình ảnh.

## 6. Xử lý lỗi thường gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Voice proxy HTTP 503 | Worker 8130 không chạy | `python tools/m5_voice_service.py start`, kiểm tra lại health; không đổi narration |
| Stale plan | Plan được nhập trước khi narration/catalog thay đổi | Export AI Context mới → gửi ChatGPT Web → nhập Director JSON mới → validate |
| Stale narration / audioSha256 mismatch | Audio đã regenerate nhưng narrationRef còn cũ | Attach narration mới, export context mới, nhập plan mới |
| Compile từ chối render | `sync.status` không PASS hoặc compile stale | Recompile sau khi validate PASS |
| QA aggregate FAIL nhưng video cũ vẫn PASS | Một lần chạy QA trước đó gặp lỗi voice | Xem `docs/qa/m5-2-latest-attempt.json` cho lần gần nhất và `docs/qa/m5-2-qa-fixtures.json` cho lần thành công cuối; không dùng evidence cũ để che lỗi hiện tại |
| Action không đúng chỗ | `at` bị tính tương đối hoặc scene chồng nhau | Dùng timestamp tuyệt đối, sửa plan rồi validate lại; không kéo narration |

Giới hạn hiện tại: catalog có 157 entry people, nhưng chỉ một phần có `measuredDuration` và không entry nào được tự cấp visual-approved. Tương tác điện thoại/đạo cụ và tư thế ngồi vẫn cần người dùng xem hình ảnh và phê duyệt. V2 không tự nâng `VISUAL_REVIEW_STATUS` hay `USER_ACCEPTANCE_STATUS`.

# Hướng dẫn sử dụng Studio Milestone 5.1

Tài liệu này mô tả luồng sản xuất thật sau khi hoàn thiện M5.1. Studio chạy hoàn toàn cục bộ; voice engine là Piper nội bộ, browser chỉ gọi `/v2/api/voice/*` trên cùng origin. Không dùng ChatGPT API, không clone giọng, không tải tài nguyên từ mạng, không viết code cho từng video.

## 1. Khởi động

```
start-studio.bat
```

Mở `http://127.0.0.1:8300/v2/`. Launcher tự chạy preflight, khởi động voice worker `127.0.0.1:8130` rồi mở Studio trên cổng 8300. Dừng bằng `stop-studio.bat`.

Thanh đầu trang có **Dự án hiện tại**. Mọi trang dùng chung một lựa chọn này; đổi ở đây cũng đổi ở trang đang mở. Sidebar gồm Tổng quan / Sản xuất / Thư viện / Hệ thống.

## 2. Tạo dự án và lưu kịch bản

1. Vào **Dự án** → tạo dự án, đặt tên hiển thị, chọn hướng và độ phân giải (ví dụ dọc `1080×1920`, `30 FPS`).
2. Vào **Kịch bản** → dán nguyên văn kịch bản của bạn → **Lưu phiên bản**. Mỗi lần lưu tạo `v000N` mới, không ghi đè phiên bản cũ.
3. Vào **Giọng đọc**: kịch bản được nạp tự động. Ô kịch bản full-width; bạn có thể sửa rồi lưu phiên bản mới. Studio không tự sửa chữ của bạn để ép thời lượng.

## 3. Tạo giọng đọc thật

1. Chọn giọng `Minh Quang` hoặc `Ngọc Huyền`, phong cách kể, nhịp và nghỉ.
2. **Phân tích nhịp đọc** → timeline các đoạn hiện ra. Mốc `dự kiến` chỉ để lên kế hoạch; nó không phải thời lượng nghiệm thu.
3. Có thể chỉnh từng đoạn (giọng, tốc độ, nghỉ sau, nhãn cảm xúc). Nút **Áp dụng** dùng endpoint cho phép; nếu engine đang chạy thì đợi xong rồi đổi. Văn bản các đoạn phải ghép lại **đúng 100%** kịch bản nguồn thì nút tạo mới bật.
4. **Tạo giọng đọc**: hiện trạng thái, phần trăm, số đoạn hoàn thành và thời gian đã chờ (tối đa 10 phút). Khi các đoạn xong, Studio tự gọi ghép audio. Nếu tác vụ lỗi/tạm dừng, dùng **Tiếp tục** hoặc **Tạo lại từ timeline**.
5. Sau khi xong, Studio tải manifest, lấy thời lượng **chỉ từ** `chunks[*].actual_start` / `actual_end`, đối chiếu SRT, tải WAV/MP3 thật và cho nghe thử. `estimated_*` không bao giờ được dùng làm mốc cuối.
6. Nhấn **Sử dụng giọng đọc cho video** (nút chính duy nhất): lưu giọng vào dự án và bàn giao cho Director, sau đó liên kết **Mở Director Studio** hiện ra.

Nếu reload trang giữa chừng, mở **Khôi phục & chi tiết kỹ thuật** để chọn lại tác vụ đã lưu của dự án và tiếp tục; Studio không bịa trạng thái.

## 4. Xuất AI Context và bàn giao cho ChatGPT Web

1. Trong **Đạo diễn AI**, kiểm tra cổng narration: `narrationReady`, WAV, MP3, SRT phải có và không stale. Nếu thiếu, quay lại Giọng đọc.
2. **Xuất AI Context** → tệp context/instructions được ghi vào kho dự án, kèm `contextRevision` gắn với phiên bản narration.
3. Tải hai tệp đó và **tự gửi lên ChatGPT Web**, rồi nhận Director JSON về. Assistant không gọi ChatGPT API, không tự tạo Director JSON và không gán JSON do assistant tạo cho ChatGPT Web.
4. Quay lại Đạo diễn AI → **Chọn tệp Director JSON** → kiểm tra `projectId` khớp đúng dự án → **Kiểm tra** → **Compile**. Lỗi/cảnh báo hiển thị rõ; không thực thi code hay đường dẫn tuỳ ý từ JSON.

## 5. Timeline, Render và Outputs

- **Timeline & Preview**: đúng 8 track (Narration, Dialogue, Character, Action, Expression, Prop, Camera, Subtitle), một thước đo và con trò chung; Play/Pause/Seek. Mốc narration lấy giờ thật; mốc plan lấy `at` hoặc `start/end` của scene. `defaultDuration` chỉ là gợi ý số bước, không phải thời lượng đo được.
- **Xuất video**: hai tab Render / Outputs. Render dùng job thật, có tiến độ/log/cancel/retry và link tải khi xong. Outputs liệt kê tệp thật; xoá yêu cầu xác nhận rõ ràng và đưa vào khu vực cách ly có nhật ký.
- **Scene Studio** luôn có liên kết từ các trang sản xuất.

## 6. Ranh giới nghiệm thu

- Studio chỉ tạo dữ liệu và kiểm tra cơ học. `VISUAL_REVIEW_STATUS` và `USER_ACCEPTANCE_STATUS` luôn do người dùng quyết; assistant không tự nâng.
- Với pilot thật, `CHATGPT_WEB_PILOT_STATUS = USER_INPUT_REQUIRED`, `REAL_SHORT_VIDEO_STATUS = USER_INPUT_REQUIRED`, `REAL_LONG_VIDEO_STATUS = BLOCKED_ON_SHORT_ACCEPTANCE`.
- Không có Milestone 6 trong phạm vi này.

## 7. Ví dụ pilot đã chuẩn bị

Dự án **Cuộc gọi về cho mẹ** dùng nguyên văn kịch bản (611 ký tự), giọng `minhquang`, phong cách `cham_rai`, dọc `1080×1920 @ 30 FPS`. Thời lượng thật đo được **45,98 s** (10 đoạn, lấy từ manifest), không chỉnh kịch bản để ép dưới 60 s. Tệp bàn giao nằm trong `evidence/m5-1/`:

- `m5-1-pilot-context.json`
- `m5-1-pilot-instructions.md`
- `m5-1-pilot-narration-manifest.json`, `m5-1-pilot-tts-task-manifest.json`
- `m5-1-pilot-voice.wav`, `m5-1-pilot-voice.mp3`, `m5-1-pilot-voice.srt`

Dừng tại đây để người dùng gửi Context lên ChatGPT Web và trả Director JSON.

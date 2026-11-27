# Milestone 5 — Bàn giao cho ChatGPT Web và nghiệm thu người dùng

Tài liệu này là ranh giới bàn giao: studio tạo dữ liệu và validate cơ học; **ChatGPT Web do người dùng thao tác** mới tạo Director JSON thật. Assistant không gọi ChatGPT API, không tự tạo Director JSON rồi gán cho ChatGPT Web, và không tự nâng `VISUAL_REVIEW_STATUS`/`USER_ACCEPTANCE_STATUS`.

## 1. Chuẩn bị trong studio

1. `call start-studio.bat` (mặc định `http://127.0.0.1:8300/v2/`).
2. Vào **Dự án** → tạo dự án, đặt tên, orientation/resolution/fps.
3. Vào **Kịch bản** → dán kịch bản thật của bạn → **Lưu phiên bản**. Mỗi lần lưu tạo `v000N` bất biến.
4. Vào **Giọng đọc** → chọn giọng `minhquang` hoặc `ngochuyen`, style, nhịp → **Analyze** → **Generate** → chờ task thật → **Attach vào dự án**.
   - SRT và timeline lấy `actual_start`/`actual_end` từ `tts_task_manifest.json`.
   - `estimated_*` chỉ để lên kế hoạch, không phải thời gian nghiệm thu.
5. Bấm **Handoff** để tạo Director project `m5_<project-id>` tương thích M4.

## 2. Xuất AI Context

Trong **Director Studio** (`director.html?pid=<project-id>`) hoặc **Render Manager**, bấm **Xuất AI Context**. Studio ghi:

- `v2/data/director/projects/m5_<project-id>/context.json`
- `v2/data/director/projects/m5_<project-id>/instructions.md`

`contextVersion` vẫn là `m4-context/1`; schema vẫn `m4-director/1`. AI Context đã được bổ sung field định chất lượng action từ `tools/m5_action_catalog.py`: runtime-verified / visual-pending / visual-approved, `explicitVisualApproval`, `durationHintIsMeasured=false`. Không có action nào tự động được cấp `visual-approved`.

## 3. Dán vào ChatGPT Web

Mở ChatGPT Web trong trình duyệt của bạn (không phải API/key), dán nội dung `context.json` và `instructions.md`. Yêu cầu ChatGPT Web trả về **một Director JSON duy nhất**, dữ liệu thuần, không code, không script tag, không `__proto__`/`prototype`/`constructor`, không path tuyệt đối, không `..`, giữ nguyên ID nhân vật/background và timestamp từ context.

Dán JSON đó vào Director Studio → **Validate**. Validator là cùng validator M4, overlay qualification M5; nó không ghi đ plan trước khi bạnExplicitly lưu. Khi `ok=true`, `errors=[]`, bấm **Compile** để tạo scene, xem preview, rồi **Render + mux audio thật**.

## 4. Nghiệm thu

- **Bạn** xem screenshot/contact sheet và MP4 trong `outputs.html`; đánh giá màu sắc, chuyển động, cảm xúc, nhịp kể.
- Chỉ khi bạn nói rõ rằng đã duyệt, `VISUAL_REVIEW_STATUS` và `USER_ACCEPTANCE_STATUS` mới được nâng lên PASS.
- Video ngắn thật: chờ kịch bản + Director JSON thật từ bước 3.
- Video dài 2–3 phút: chỉ bắt đầu sau khi bạn nghiệm thu video ngắn.
- Milestone 6 / V3: không bắt đầu trong phạm vi này.

Trạng thái hiện tại: `CHATGPT_WEB_PILOT_STATUS=USER_INPUT_REQUIRED`, `VISUAL_REVIEW_STATUS=PARTIAL`, `USER_ACCEPTANCE_STATUS=PARTIAL`.

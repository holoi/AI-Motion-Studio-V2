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

## 5. M5.10 — khoá chân lúc dứt bước (bổ sung)

- `HANDOFF_FOR_NEXT_AI.md` và `PROJECT_ROADMAP_TO_COMPLETION.md` không có trong checkout này và không có lịch sử Git; tài liệu này cùng `docs/M5_9_CURRENT_STATE.md` / `docs/M5_9_MOTION_QUALITY_REPORT.md` được dùng làm bàn giao hiện hành.
- M5.10 chỉ sửa đoạn kết thúc `walk()` của người trong `runtime/rig-svg.js`: chân gần được khoá hoành độ bằng bù `s.x`, chân xa nhấc lên bước vào tư thế nghỉ, `x` vẫn kết thúc đúng đích. Stride, đích đến, hành động khác và bộ action anthropomorphic không đổi.
- Đo thật bằng Chrome 60 fps: drift bàn chân trụ lúc settle `0.01 px` (M5.9: `16.56 px` tổng, dù báo cáo cũ chỉ ghi `4.93 px`); chân xa nhấc `3.16 / 3.08 px`; stance stride mean `0.699 / 0.537 px` (M5.9 `0.903 px`); đích `±140` và `120` chính xác; `idle → walk → idle` và `idle → walk → turn → idle` kết thúc đúng tư thế nghỉ.
- Không tạo video preview/contact sheet trong M5.10; screenshot headless timeout nên bằng chứng là JSON từng khung 60 fps. Không commit, không push.
- Trạng thái M5.10: `TECHNICAL_STATUS=PASS`, `MOTION_QUALITY_STATUS=PARTIAL` (còn tốc độ gốc/double-support cho M5.11), `VISUAL_REVIEW_STATUS=PENDING`, `USER_ACCEPTANCE_STATUS=PENDING`.
- Chi tiết: `docs/M5_10_CURRENT_STATE.md`, `docs/M5_10_MOTION_QUALITY_REPORT.md`, `docs/qa/m5-10/`.

## 6. M5.11 — giảm root velocity spike / double-support transition (bổ sung)

- M5.11 đo lại M5.9/M5.10/M5.11 bằng cùng fixture 60fps (M5.10 probe copy) và công thức dx/dt (u/s); M5.9 là 30fps nên chỉ so velocity u/s, không so dx/frame.
- Root cause: M5.10 lock nén stride travel bởi `g~7.73px` và tái tính `#doBuoc` trên travel nén, làm đổi kA/x-shape và tăng peak lên 344.5 u/s (stride, t~0.45). Double-support có trong contact-band thực tế (walk_right 53/122 frame, ratio 0.4344).
- Fix giữ lại (PARTIAL): `walk()` dùng `dOrig=#doBuoc(abs(quang))` cho buoc/kA/pose, scale x tuyến tính theo `travel/quang`, giữ coupling pose-x qua cùng `b`. `#di` thêm tham số `ease` mặc định `'none'` (không đổi hành vi mặc định).
- Kết quả walk_right/left: peak 324.0 u/s (M5.10 344.5, mục tiêu <=319 MISS), P95 226.0, RMS 107.82, near drift 0.01/0.01, far clear 3.14/3.13, stride mean 0.674/0.434, stride max 8.49/4.17 (regress nhẹ vs M5.10 8.19/3.67), endpoint 140/-140, 122 frame / 2.02s. Transitions `idle->walk->idle`, `idle->walk->turn->idle` pass endpoint/huong/legs.
- Experiments bị revert: steep-flat-steep time warp (366.3 u/s), inv constant-velocity remap lỗi flat segment (461 u/s).
- Trạng thái M5.11: `TECHNICAL_STATUS=PARTIAL`, `MOTION_METRICS_STATUS=PARTIAL`, `MOTION_QUALITY_STATUS=UNVERIFIED`, `VISUAL_REVIEW_STATUS=PENDING`, `USER_ACCEPTANCE_STATUS=PENDING`.
- Chi tiết: `docs/M5_11_CURRENT_STATE.md`, `docs/M5_11_MOTION_QUALITY_REPORT.md`, `docs/qa/m5-11/`.

## 7. M5.13 — Contact Signal Validation (QA-Only)

- M5.12 đã hoàn thành việc chuẩn hóa sampling 60 FPS và xác minh ground reference. Tuy nhiên, contact metrics vẫn chưa ổn định khi thay đổi tolerance.

- M5.13 phải xây dựng và kiểm chứng một phương pháp nhận diện foot contact đáng tin cậy hơn, làm cơ sở cho việc đánh giá gait trong các milestone sau.

### 1. Mục tiêu
1. Phân biệt chân thực sự đang tiếp xúc mặt đất với chân chỉ đang lướt gần mặt đất.
2. Theo dõi điểm tiếp xúc thực tế trên đế giày thay vì chỉ theo dõi centroid của vùng thấp nhất.
3. Tách foot slip thực tế khỏi heel-to-toe roll.
4. Tính double-support, single-support và flight trong đúng khoảng thời gian đi bộ.
5. Kiểm tra độ ổn định của contact signal qua nhiều ngưỡng.
6. Tạo baseline đáng tin cậy trước khi sửa tiếp motion runtime.

### 2. Baseline đã xác minh từ M5.12
- Sampling: 60 FPS, `t = frameIndex / 60`, không làm tròn timestamp.
- Ground reference: y = 312.3404 px, lấy từ trung bình sole position ở rest pose.
- Contact sensitivity M5.12: delta_y thay đổi mạnh khi chuyển ngưỡng 0.5/1.0/1.5 px.

### 3. M5.13 contact signal design
- Dựa vào `sole_y - ground_y + vận tốc đứng dọc + persistence`.
- Phân loại: contact/airborne/penetrating/uncertain.
- Kết quả: signal vẫn phụ thuộc vào tolerance, không phải baseline ổn định.

### 3. Kết quả M5.13
- Contact classification: 76-96% contact phụ thuộc ngưỡng.
- Foot slip: tính दौरान khoảng contact, chứa việc roll bàn chân và swing skimming.
- Sensitivity: span 0.12-0.33s, tất cả UNSTABLE.
- Double-support/flight chưa được tính dựa trên signal chưa ổn định.

### 4. M5.14 kế tiếp
- Thêm theo dõi điểm heel/mid/toe từ geometry dict giày.
  - Tối ưuize persistence và ngưỡng velocity.
  - Kiểm tra signal ổn định qua nhiều ngưỡng.
  - Nếu tìm được signal ổn định, tái tính double-support/flight và foot slip.
  - Giữ `runtime/rig-svg.js` đóng băng cho đến khi baseline contact signal ổn định.

### 5. Trạng thái
- `TECHNICAL_STATUS=PASS`
- `CONTACT_SIGNAL_STATUS=PARTIAL`
- `FOOT_SLIP_METRICS_STATUS=PARTIAL`
- `MOTION_QUALITY_STATUS=UNVERIFIED`
- `VISUAL_REVIEW_STATUS=PENDING`
- `USER_ACCEPTANCE_STATUS=PENDING`

- Chi tiết: `docs/M5_13_CURRENT_STATE.md`, `docs/M5_13_CONTACT_SIGNAL_VALIDATION.md`, `docs/qa/m5-13/`.

- Không sửa `runtime/rig-svg.js`.

- Không commit, không push.


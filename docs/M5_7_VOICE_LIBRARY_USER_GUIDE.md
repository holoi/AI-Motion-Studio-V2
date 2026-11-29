# M5.7 — Hướng dẫn dùng Voice Library

## Mở trang

Vào `http://127.0.0.1:8300/v2/` → **Thư viện → Giọng đọc**, hoặc sidebar **Thư viện → Giọng đọc**. Trang lấy danh sách từ Voice Registry thật trong `modules/voice/registry/voices.json`.

## Những gì bạn thấy

- Tên giọng, ID, engine (`piper`), ngôn ngữ, giới tính/đặc điểm, vùng giọng, sample rate, kích thước model, fingerprint rút gọn.
- Trạng thái: `READY`, `DISABLED`, `MISSING`, `INVALID_CONFIG`, `INVALID_PATH`, `UNAVAILABLE`.
- Giấy phép, nguồn, quyền thương mại/phân phối lại, trạng thái đánh giá người nghe. License chưa rõ hiển thị `UNVERIFIED`; không tự coi là ok thương mại.
- Nút **Làm mới registry** tính lại SHA-256/fingerprint và health. **Nghe thử thật** tạo WAV từ worker nội bộ với text và tốc độ bạn nhập. **Tắt khỏi production/Bật lại** chỉ đổi cờ `enabled` trong registry; không xoá file.

Bộ lọc: tìm theo tên/ID/đặc điểm, giới tính, vùng đã xác minh hay `DIALECT_UNVERIFIED`, trạng thái model.

## Dùng trong sản xuất

- Narration Mode: danh sách giọng đến từ `/tts/voices` + `/narration/profiles` (registry), không còn option cứng.
- Dialogue/Script Studio: speaker có `voiceProfileId` mặc định lấy từ registry narrator/character; mỗi line có thể override. Người dẫn chuyện độc lập với nhân vật. Không suy luận giới tính nhân vật từ voice ID.
- Generate/regenerate vẫn dùng đúng voice ID đã lưu. Model missing/không hợp lệ báo lỗi; không tự chuyển sang giọng khác.
- Mỗi voice model fingerprint được ghi vào audio revision. Đổi một câu không làm regenerate các câu khác; pause/order vẫn cập nhật merge/SRT theo M5.6.1.

## Giới hạn M5.7

- Chỉ có hai model local: `minhquang`, `ngochuyen`. Cả hai giữ fingerprint M5.6.1.
- `MODEL_IMPORT_STATUS=NOT_IMPLEMENTED`: không có nút import giả. Không model miền Nam mới được tích hợp vì provenance/dialect/rights chưa đủ bằng chứng.
- `VOICE_QUALITY_REVIEW_STATUS=PENDING_HUMAN_REVIEW`, `USER_ACCEPTANCE_STATUS=PENDING`: audio mẫu là để bạn nghe và quyết định, hệ thống không tự đánh giá “tự nhiên” hay “miền Nam”.

## Khôi phục model

Giữ bản sao local của 4 file trong `modules/voice/models/piper/` với SHA-256 ghi trong `docs/M5_7_VIETNAMESE_VOICE_RESEARCH.md`. Sau khi khôi phục, bấm **Làm mới registry**. Nếu health vẫn `MISSING`/`INVALID_CONFIG`, dừng generate và kiểm tra lại checksum; không trỏ sang project khác.

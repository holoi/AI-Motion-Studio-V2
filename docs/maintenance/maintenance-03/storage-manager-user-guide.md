# Hướng dẫn kullan Storage Manager — Maintenance 03

## Mở trang

Vào studio V2 → **Hệ thống → Quản lý lưu trữ**, hoặc mở `/v2/storage.html`.

## Những gì trang hiển thị

- **Tổng quan dung lượng**: workspace, scratch QA, project data, render/output, Voice Engine, models, dependencies, Git, evidence, archive và `tmp` tồn đọng. Mọi số đều từ API đọc đĩa thực tế, có `scanStatus`, thời điểm quét và thời gian quét.
- **Dữ liệu tạm thuộc run QA**: run ID, tool, kích thước, trạng thái process/cleanup và lý do giữ. Đây là danh sách candidate để duyệt tay, không tự xóa.
- **Kho lưu trữ QA**: 21 project từ manifest Maintenance 02, kèm integrity status và hướng dẫn restore. Chỉ đọc; V2 không mở các project này như production.
- **Lịch sử dọn dẹp**: các báo cáo Maintenance 01/02/03 hiện diện trên đĩa.

## Thao tác

- **Quét lại dung lượng**: gọi `GET /v2/api/storage/summary?refresh=1`. Cache mặc định 30 giây; refresh chỉ quét lại khi bấm nút.
- Các nút/link còn lại mở báo cáo hoặc manifest thật. Không có nút xóa vĩnh viễn hoặc restore tự động.

## Giới hạn an toàn

- API không nhận đường dẫn tuyệt đối từ request.
- Không quét filesystem ngoài workspace và các root scratch/archive đã cấu hình.
- Không follow reparse point; timeout quét 60 giây trả kết quả một phần kèm cảnh báo.
- Không xóa project, audio, MP4, model, evidence, Git history hay dữ liệu Maintenance 02 archive.

## Cấu hình tùy chọn

- `V2_QA_SCRATCH_ROOT`: thay scratch root mặc định; giá trị nằm trong workspace bị từ chối.
- `V2_STORAGE_ARCHIVE_ROOT`: thay archive root mặc định (mặc định là thư mục sibling `AI-Motion-Studio-V2-QA-Archive/maintenance-02`).

## QA runner

`tools/chrome_run.py` và phần capture của `tools/acting_check.py` dùng scratch riêng theo run, nằm ngoài workspace. Nếu cleanup thất bại, runner báo `CLEANUP_FAILED` và không coi lượt QA là PASS hoàn toàn. Dùng `python tools/qa_scratch.py orphans` để liệt kê run chưa dọn; lệnh này chỉ đọc.

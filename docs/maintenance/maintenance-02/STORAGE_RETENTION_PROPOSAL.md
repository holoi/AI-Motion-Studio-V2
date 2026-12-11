# Đề xuất ngăn dữ liệu tạm tích lũy — Maintenance 03

Chỉ khảo sát read-only; không sửa source trong Maintenance 02.

## 1. Nguồn tạo scratch đã xác định

- `tools/chrome_run.py:110` dùng `tempfile.mkdtemp(prefix='chrome-run-')` rồi truyền `--user-data-dir` cho Chrome (`:112-113`). Có `finally` và `shutil.rmtree(profile, ignore_errors=True)` tại `:216-217`, nhưng cleanup **bỏ qua lỗi**; trên Windows Chrome/child process có thể giữ file vài giây sau `Browser.close()`, khiến profile tồn lại mà QA vẫn báo PASS.
- `tools/acting_check.py:188` tạo `pet-seen-*` bằng `tempfile.mkdtemp`. Cleanup tại `:290-294` chỉ chạy khi `keep=False`; nếu caller dùng chế độ giữ ảnh hoặc tiến bị kill/timeout, thư mục tồn lại.
- `scoped_dir*` và Puppeteer profile là do Chrome/Playwright/Puppeteer tự tạo; không tìm thấy generator chính xác trong repo. Chúng nằm dưới `tmp` vì biến môi trường TEMP/TMP của các lượt QA trỏ vào workspace.
- `tmp/m3-frames` là frame trung gian của render trước đó; `tmp/node-compile-cache` là cache Node có thể tạo lại.

## 2. Vì sao scratch sống sót sau PASS/FAIL/TIMEOUT

- `ignore_errors=True` làm cleanup thất bại im lặng.
- Không terminate toàn bộ process tree con của Chrome trước khi xóa profile.
- Không có bước failqa khi cleanup thất bại; QA báo PASS theo page state, không theo fs state.
- Không có retention policy/retention manifest cho `--keep`.
- Temp root nằm trong workspace nên scratch computing vào tổng dung lượng dự án.

## 3. Đề xuất thiết kế cho Maintenance 03

1. Dedicated QA scratch root nằm ngoài workspace V2 (OS temp hoặc thư mục QA riêng), mounted per-run; repo không chịu trách nhiệm lưu profile.
2. Mỗi browser runner tạo profile riêng với ID run; terminate process tree; đợi bounded grace period; retry xóa tối đa 1 lần; nếu vẫn fail thì ghi `CLEANUP_FAILED` và fail QA thay vì im lặng.
3. Với `pet-seen-*`: chỉ giữ khi có manifest giữ lại rõ ràng; nếu không, finally cleanup mọi file; nếu `--keep`, ghi path vào run report để Storage Manager xử lý sau.
4. Render Manager: xóa frame trung gian trong `finally` cho trạng thái done/error/cancelled, giữ lại current revision được project/API trỏ tới.
5. TTS/audio preview: orphan detection theo task ID + manifest; cache preview có giới hạn số/size, không đổi cơ chế cache M5.6.1.
6. Storage Manager (manual): dry-run preview, trash/restore, dashboard; không auto-delete project/user data, không deadline xóa tự động.
7. Thêm regression check nhẹ: sau QA, temp root phải sạch hoặc có manifest giải thích; không chạy full regression để kiểm tra việc này.

Không implement trong Maintenance 02; không source change; không chạy QA tái tạo lỗi.

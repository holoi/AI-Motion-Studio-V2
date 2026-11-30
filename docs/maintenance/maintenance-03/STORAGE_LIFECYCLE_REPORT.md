# Maintenance 03 — Vòng đời lưu trữ, dọn có giới hạn & Storage Manager

- Bắt đầu `2026-11-30 09:52:19`; deadline `2026-11-30 10:12:19`; hoàn tất `2026-11-30 10:06:20`.
- Phạm vi: sửa nguồn gây tăng scratch, thêm Storage Manager read-only; **không** dọn thêm dữ liệu lịch sử, không render, không generate audio, không full regression.
- Kết quả kỹ thuật: `COMPLETED_PARTIAL` — scratch lifecycle và API hoàn thành; browser smoke bị chặn do thiếu launcher `sh`/Chrome trong phiên Windows này.

## 1. Đã thay đổi

- `tools/qa_scratch.py`: scratch root mặc định nằm ngoài workspace (`SystemRoot/Temp/ai-motion-studio-v2-qa`, override `V2_QA_SCRATCH_ROOT`), run ID ổn định, owner manifest + persistent record, status, retention policy, `TEMP`/`TMP` chỉ truyền cho child process, retry tối đa 1 lần, không `ignore_errors`.
- `tools/chrome_run.py`: profile thuộc run, ghi process ownership, graceful close, terminate đúng process tree đã owned, cleanup trong `finally` cho PASS/FAIL/exception/timeout; `CLEANUP_FAILED` -> exit 5; tách functional status và cleanup status.
- `tools/acting_check.py`: `pet-seen-*` mặc định dùng shared scratch và dọn trong `finally`; `--keep` ghi `qa-retention.json` với size/lý do, không giữ browser profile.
- `tools/m5_storage_manager.py` + `tools/serve.py`: các endpoint `GET /v2/api/storage/{summary,candidates,archives,history}`, cache 30s, refresh thủ công, timeout quét 60s trả `PARTIAL`, không nhận đường dẫn từ request, không endpoint xóa.
- `v2/storage.html`, `v2/shared.js`, `v2/index.html`: trang **Hệ thống → Quản lý lưu trữ**, hiển thị số liệu thật, loading/error/partial, candidate, 21 project archive, lịch sử Maintenance; không nút giả.

## 2. Scratch ownership & an toàn đường dẫn

Scratch root mặc định: `chưa tạo`. Các test synthetic dùng fixture nhỏ tại `C:\Users\hophu\AppData\Local\Temp\opencode\m03-scratch-test`, không nằm trong workspace. 9/9 kiểm tra scratch PASS: success, exception, timeout, keep, cleanup failure, ownership, outside-root, orphan read-only, không xóa file ngoài run. Chi tiết: `scratch-lifecycle-verification.json`.

Không symlink/junction, không set TEMP/TMP toàn hệ thống, không wildcard delete, không quét xóa OS temp/workspace tmp, không đụng 279 MiB tmp tồn đọng, không sửa archive Maintenance 02.

## 3. Render / audio

Chỉ bổ sung phát hiện read-only cho `v2/render/tmp`, `v2/render/cache` và preview cache. Không có bằng chứng dependency đủ mạnh để tự xóa frame trung gian hoặc giới hạn preview, nên trạng thái là `PARTIAL_READ_ONLY_DETECTION`. Không render MP4, không generate audio, không xóa narration/dialogue/audio lịch sử. TTS orphan detection chỉ đọc.

## 4. Storage Manager

API trả dữ liệu thật từ workspace, dedicated scratch, archive manifest và báo cáo Maintenance; cache theo thời gian, refresh thủ công bằng `?refresh=1`. UI hiển thị trạng thái `OK`/`PARTIAL`, loading/error và giải thích rằng candidate cần duyệt tay. Không endpoint xóa vĩnh viễn, không restore tự động, không mở project archive như production. `browser_smoke=BLOCKED/NOT_RUN`; HTTP 200 cho UI không được tính là browser visual acceptance. Chi tiết: `storage-manager-verification.json`.

## 5. Job cũ & bảo vệ dữ liệu

Job `m4a053c819fcfa` được audit read-only: status `running`, scene `m5_p092d737a4c0`, file mtime `2026-11-28 22:17:24`. Không hủy job, không đổi status, không archive `m4-story` hay `m5_p092d737a4c0`.

- Workspace hiện tại: `1,683,776,793 bytes`, 12,535 file, 2,132 thư mục; chênh so với M02 `440,747 bytes` (chủ yếu evidence/source mới).
- Scratch test còn lại: `5,507 bytes` (fixture nhỏ, không browser profile).
- Evidence mới: `0 bytes`.
- QA project còn lại: 11 (không tạo project sản xuất mới).
- 3 protected files giữ nguyên hash; hai MP4 M5.8.2 giữ nguyên hash `bba041...`; voice models/`.venv`/registry hiện diện; 21 project archive vẫn có manifest ở workspace và archive root.

## 6. Đo dung lượng & ngân sách

Không có chỉ tiêu giảm thêm dung lượng. Không chuyển 279 MiB tmp cũ sang scratch root mới. Timeout: Git/source 30s, process 15s, HTTP 15s, filesystem 60s, graceful 5s, process tree 15s, cleanup 20s, retry 1, browser 60s, targeted batch 120s. Không vượt deadline 20 phút.

## 7. Trạng thái acceptance

| Trạng thái | Giá trị |
|---|---|
| `SCRATCH_ROOT_ISOLATION_STATUS` | PASS |
| `SCRATCH_OWNERSHIP_STATUS` | PASS |
| `BROWSER_PROCESS_CLEANUP_STATUS` | IMPLEMENTED_BROWSER_SMOKE_BLOCKED |
| `SUCCESS_CLEANUP_STATUS` | PASS |
| `EXCEPTION_CLEANUP_STATUS` | PASS |
| `TIMEOUT_CLEANUP_STATUS` | PASS |
| `ORPHAN_DETECTION_STATUS` | PASS |
| `CLEANUP_FAILURE_REPORTING_STATUS` | PASS |
| `RETENTION_MANIFEST_STATUS` | PASS |
| `ACTING_CHECK_LIFECYCLE_STATUS` | IMPLEMENTED_NOT_BROWSER_VERIFIED |
| `RENDER_INTERMEDIATE_LIFECYCLE_STATUS` | PARTIAL_READ_ONLY_DETECTION |
| `PREVIEW_CACHE_POLICY_STATUS` | PARTIAL_READ_ONLY_DETECTION |
| `TTS_ORPHAN_DETECTION_STATUS` | PARTIAL_READ_ONLY_DETECTION |
| `STORAGE_SUMMARY_API_STATUS` | PASS |
| `STORAGE_MANAGER_UI_STATUS` | PARTIAL_HTTP_ONLY |
| `ARCHIVE_VISIBILITY_STATUS` | PASS |
| `DRY_RUN_STATUS` | PASS |
| `EXISTING_JOB_AUDIT_STATUS` | PASS_READ_ONLY |
| `USER_DATA_PROTECTION_STATUS` | PASS |
| `AUDIO_CACHE_REGRESSION_STATUS` | PASS_NO_GENERATION |
| `OFFLINE_DEPENDENCY_PROTECTION_STATUS` | PASS |
| `TARGETED_QA_STATUS` | PARTIAL_BROWSER_BLOCKED |
| `TIMEOUT_POLICY_STATUS` | PASS |
| `TECHNICAL_STATUS` | COMPLETED_PARTIAL |

**Kết luận:** storage growth được sửa tại nguồn cho hai entrypoint trực tiếp tạo scratch lớn; Storage Manager read-only hoạt động qua API/HTTP; browser visual smoke chưa chứng minh được trong môi trường này.

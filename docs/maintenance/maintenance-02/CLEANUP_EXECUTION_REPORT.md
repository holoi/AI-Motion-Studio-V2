# Maintenance 02 — Thực thi dọn dẹp an toàn & phục hồi dung lượng

- Bắt đầu: `2026-11-30 09:37:16`; deadline: `2026-11-30 09:50:46`; hoàn tất: `2026-11-30 09:41:48`
- Phạm vi: chỉ các exact path trong Maintenance 01 / `execution-plan.json`; không mở rộng.
- Git HEAD trước/sau: `7523271361e507bde09243391819be8178292f66` / `7523271361e507bde09243391819be8178292f66` — không thay đổi.
- Không commit, stage, push, reset, clean, GC, prune, rewrite history, render, generate audio hay chạy browser automation.

## 1. Dung lượng trước / sau

| Chỉ số | Trước | Sau |
|---|---:|---:|
| Workspace bytes | `2,790,161,520` | `1,683,336,046` |
| MiB | 2660.91 | 1605.35 |
| File | 20,551 | 12,524 |
| Thư mục | 4,611 | 2,131 |
| Dung lượng ổ D trống | `8,907,538,432` | `8,866,439,168` |

- Đã xóa scratch: `1,081,048,368 bytes` (1030.97 MiB), 7,800 file, 2,438 thư mục.
- Đã archive QA: `26,524,449 bytes` (25.3 MiB), 244 file, 42 thư mục, 21 project.
- Bỏ qua vì safety gate: `4,868,887 bytes`.
- Dung lượng phát sinh mới trong smoke: `747,343 bytes`.
- Giảm workspace thực tế: `1,106,825,474 bytes` (1055.55 MiB).
- Dung lượng dự kiến Maintenance 01: `1,677,719,816 bytes`; thực tế `1,683,336,046 bytes` → không đạt do 2 project bị skip an toàn, không xóa thêm để ép chỉ tiêu.
- `tmp` còn lại: `292,941,742 bytes` / 667 file. Phần còn lại gồm các item nhỏ hơn ngưỡng candidate của Maintenance 01, không nằm trong exact-path plan; giữ nguyên, không mở rộng phạm vi dọn. QA project còn lại: 11 (9 protected + 2 skipped).
- Archive nằm cùng ổ D nên chỉ giảm workspace, không giảm ổ tương ứng. Free space đo được trên ổ D giảm `41,099,264 bytes` trong cửa sổ chạy (ghi nhận, không quy kết cho cleanup; có ghi đồng thời từ tiến trình khác). Số liệu giải phóng đáng tin cậy là workspace reduction logical ở trên.

## 2. Scratch đã xóa

36/36 exact path thuộc `cleanup-plan.json` đã vượt safety gate và bị xóa vĩnh viễn: không tracked, kích thước không đổi từ Maintenance 01, không có process/job reference, không có reparse point. Chi tiết từng path nằm trong `cleanup-execution.json` và `deleted-scratch-manifest.json`.

## 3. QA project đã archive

21 project QA historical đã chuyển tới `D:\AI-Motion-Studio-V2-QA-Archive\maintenance-02\`, giữ nguyên relative path (`v2/data/director/projects/<id>.json` + thư mục cùng ID). Mỗi project có file count, byte count và SHA-256 từng file; integrity verification PASS cho cả 21. Manifest được lưu cả trong `docs/maintenance/maintenance-02/archive-manifest.json` và tại archive root.

Skipped:

- `v2/data/director/projects/m4-story.json` — Revalidation failed: TRACKED_FILES,ACTIVE_TOOL_REFERENCE
- `v2/data/director/projects/m5_p092d737a4c0.json` — Revalidation failed: ACTIVE_JOB_SCENE

Lý do: `m4-story` bị tracked và được test scripts trong `tools/` tham chiếu; `m5_p092d737a4c0` là scene của job `m4a053c819fcfa` vẫn `running` → `ACTIVE_LOCKED`.

## 4. Giữ nguyên

- 9 protected project: `m582_anthro_dialogue`, `m5_pm581_stabilize`, `m5_pm58anthroqa`, `m5_p6fd18ed3191`, `m5_p877be90ae19`, `m5_p26def00b958`, `m5_2_timing_probe`, `m5_pd28702ad7b4`, `m5_pbfd1423419c`.
- 3 character record đặc biệt vẫn hiện diện; `characters/v2-records.js` giữ nguyên SHA-256.
- Voice models Minh Quang/Ngọc Huyền, `.venv`, `dist`, `tools`, `runtime`, Git history, evidence và M5.8.2 artifacts không bị đụng.
- Hai MP4 M5.8.2 giữ nguyên size/hash `bba041...`.

## 5. Smoke test sau cleanup

Không browser automation, không tạo project/audio/render. Các GET endpoint đã gọi thực tế: Studio health, launcher preflight, Voice Worker health/voices, Voice Registry, Project Library, Character Library, Director sources, project thật `p877be90ae19`, fixture giữ lại `m5_p26def00b958`, Director project/render-status M5.8.2. Kết quả chi tiết trong `post-cleanup-smoke.json`.

- Studio smoke: `PASS`
- Voice Worker smoke: `PASS`
- Voice Worker: lần đầu trả HTTP 503 (`voice service unavailable`); root cause là worker nội bộ chưa chạy. Đã khởi động qua `python tools/m5_voice_service.py start` lúc `09:41:23` (PID 25036, port 8130) rồi retry có giới hạn; không tạo audio.
- Check fails:

- Không có

Đây không phải visual/user acceptance của M5.8.2; không nâng trạng thái nghiệm thu.

## 6. Restore contract

Dùng `archive-manifest.json`: khôi phục đúng 2 relative path/project, verifies SHA-256 từng file, không ghi đè project mới cùng ID, không reset Git, không tải lại model/runtime. Không tự restore hàng loạt để test.

## 7. Trạng thái acceptance

| Trạng thái | Giá trị |
|---|---|
| `CLEANUP_PLAN_REVALIDATION_STATUS` | PASS |
| `ACTIVE_PROCESS_SAFETY_STATUS` | PASS |
| `ACTIVE_JOB_PROTECTION_STATUS` | PASS |
| `PATH_SAFETY_STATUS` | PASS |
| `SCRATCH_CLEANUP_STATUS` | PASS |
| `HISTORICAL_QA_ARCHIVE_STATUS` | PARTIAL |
| `ARCHIVE_INTEGRITY_STATUS` | PASS |
| `RESTORE_MAPPING_STATUS` | PASS |
| `USER_DATA_PROTECTION_STATUS` | PASS |
| `CHARACTER_RECORD_PROTECTION_STATUS` | PASS |
| `VOICE_MODEL_PROTECTION_STATUS` | PASS |
| `OFFLINE_DEPENDENCY_PROTECTION_STATUS` | PASS |
| `BASELINE_EVIDENCE_STATUS` | PASS |
| `GIT_HISTORY_PROTECTION_STATUS` | PASS |
| `STUDIO_SMOKE_STATUS` | PASS |
| `VOICE_WORKER_SMOKE_STATUS` | PASS |
| `STORAGE_REDUCTION_STATUS` | PARTIAL |
| `TIMEOUT_POLICY_STATUS` | PASS |
| `CLEANUP_EXECUTION_STATUS` | COMPLETED_PARTIAL — scratch cleanup complete; QA archive partial by safety gate |

## 8. Khuyến nghị Maintenance 03

Xem `STORAGE_RETENTION_PROPOSAL.md`. Đề xuất tập trung vào isolated QA temp outside workspace, process-tree termination, bounded cleanup retry, render intermediate cleanup và TTS orphan detection. Không sửa source trong Maintenance 02.

**Kết luận:** SCRATCH_CLEANUP_COMPLETE; ARCHIVE_PARTIAL_BY_SAFETY; NO_DATA_LOSS; NO_SOURCE_CHANGE; CLEANUP_EXECUTION_STATUS=COMPLETED_PARTIAL.

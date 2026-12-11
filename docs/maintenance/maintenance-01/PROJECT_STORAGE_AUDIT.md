# Maintenance 01 — Kiểm kê dung lượng dự án & Kế hoạch dọn dẹp an toàn

- Phạm vi: `D:\AI-Motion-Studio-V2`
- Bắt đầu: `2026-11-30 09:21:57`
- Deadline: `2026-11-30 09:36:57`
- Hoàn tất kiểm kê/phân tích: `2026-11-30 09:25:14`; cập nhật phương án: `2026-11-30 09:26:21`
- Chế độ: **READ-ONLY**. Không xóa, di chuyển, sửa dữ liệu hiện hữu, commit, push, GC, prune, reset, render hay cài đặt lại dependency.
- Các thư mục ngoài V2 (`D:\AI-Motion-Studio`, `D:\AI-Motion-Studio-Archive`, `D:\TaoGiongDoc`, `D:\CharacterAnimationLab`) không bị đụng tới.
- Git HEAD: `7523271361e507bde09243391819be8178292f66` (`7523271 — M5.8.2`), branch `master`, remote `origin https://github.com/holoi/AI-Motion-Studio-V2.git`.
- Có 11 commit local chưa thấy trên `origin/backup/m5.2-wip`; không push.

---

## 1. Tóm tắt điều hành

| Chỉ số | Giá trị |
|---|---:|
| Tổng dung lượng workspace | **2,790,161,520 bytes** = **2,660.91 MiB** = **2.599 GiB** |
| Tổng số file | 20,551 |
| Tổng số thư mục | 4,611 |
| Dung lượng bắt buộc giữ (sau khi trừ các nhóm đề xuất) | **1,675,331,482 bytes** = 1,598.28 MiB |
| Dung lượng đề xuất archive | **31,393,336 bytes** = 29.94 MiB |
| Dung lượng duplicate có thể loại bỏ sau phân loại tham chiếu | **0 bytes** |
| Dung lượng duplicate thô trước phân loại | 195,872,560 bytes (184 nhóm SHA-256) |
| Dung lượng đề xuất xóa | **1,081,048,368 bytes** = 1,030.89 MiB |
| Dung lượng chưa xác định / REVIEW_REQUIRED | **2,388,334 bytes** = 2.28 MiB |
| Dung lượng workspace dự kiến sau phương án khuyến nghị | **1,677,719,816 bytes** = 1,600.20 MiB |
| Giảm thực dung lượng ổ D nếu archive vẫn nằm trên ổ D | **1,081,048,368 bytes** (phần archive chỉ giảm workspace, không giảm ổ) |
| Trạng thái thực thi | **NOT_EXECUTED** |

Dung lượng kiểm kê là logical bytes trên Windows. Không follow symlink/junction/reparse point ra ngoài project root; không có lỗi quét được ghi nhận. Hardlink/allocated size không đo được trong phạm vi read-only này.

---

## 2. Nguyên nhân chính làm dự án phình to

1. **Scratch/browser QA nằm ngay trong workspace**: `tmp` chiếm `1,373,990,110 bytes` (~49.25% tổng workspace), gồm `chrome-run-*`, `scoped_dir*`, `tmp*`, `pet-seen-*`, Puppeteer profile, frame tạm và cache Chrome. Đây là nguồn tăng lớn nhất và có 36 thư mục cấp 1 đề xuất xóa sau phê duyệt.
2. **Render/composition artifacts lũy kế**: `v2/render` `252,900,435 bytes`, `v2/output` `81,684,498 bytes`, `v2/scenes` `145,268,082 bytes`. Nhiều revision/MP4/PNG/WAV được giữ lại qua các lần retry.
3. **Dependency và model offline**: `modules/voice` `425,120,360 bytes`, trong đó `modules/voice/.venv` `218,601,030 bytes` và `modules/voice/models` `127,041,810 bytes`. Đây là chi phí cần thiết để chạy offline, không tự xóa.
4. **Git history**: `.git` `255,497,798 bytes`, gồm pack `68,185,945 bytes` và các loose object lớn ~58.6 MB. Xóa file ở working tree không giải phóng blob đã có trong lịch sử; không rewrite/GC trong phiên này.
5. **QA fixtures/project lặp qua milestone**: 32 project được kiểm kê; nhiều fixture M5.2 A/B retry, M4 story, QA authored. 23 project là archive candidate; 9 project giữ lại cho regression hiện tại/M5.8.1/M5.8.2.
6. **Duplicate nội dung nhưng đa số vẫn được tham chiếu**: 184 nhóm SHA-256 trùng với tiềm năng thô `195,872,560 bytes`, nhưng sau rà soát tham chiếu, dung lượng có thể xóa an toàn là `0`. Đặc biệt cặp MP4 M5.8.2 giống hệt vẫn thuộc contract hiện tại.

---

## 3. Dung lượng theo thư mục cấp 1

| Thư mục | Bytes | MiB |
|---|---:|---:|
| `tmp` | 1,373,990,110 | 1,310.34 |
| `v2` | 588,518,241 | 561.25 |
| `modules` | 425,120,360 | 405.43 |
| `.git` | 255,497,798 | 243.66 |
| `evidence` | 93,884,758 | 89.54 |
| `.venv` | 28,285,980 | 26.98 |
| `docs` | 13,895,385 | 13.25 |
| `tools` | 4,275,565 | 4.08 |
| `dist` | 2,373,267 | 2.26 |
| `examples` | 1,652,778 | 1.58 |
| `runtime` | 1,385,657 | 1.32 |
| `run` | 495,512 | 0.47 |
| `references` | 289,746 | 0.28 |
| `studio` | 82,476 | 0.08 |
| `vendor` | 73,368 | 0.07 |
| `characters` | 38,425 | 0.04 |
| `configs` | 7,400 | 0.01 |
| `.github` | 1,305 | 0.00 |
| `bin` | 609 | 0.00 |

## 4. Top 10 thư mục lớn nhất theo subtree

| Thư mục | Bytes | MiB |
|---|---:|---:|
| `tmp` | 1,373,990,110 | 1,310.34 |
| `v2` | 588,518,241 | 561.25 |
| `modules` | 425,120,360 | 405.43 |
| `modules/voice` | 425,120,360 | 405.43 |
| `.git` | 255,497,798 | 243.66 |
| `.git/objects` | 255,320,402 | 243.49 |
| `v2/render` | 252,900,435 | 241.18 |
| `v2/render/director` | 250,727,042 | 239.11 |
| `modules/voice/.venv` | 218,601,030 | 208.47 |
| `modules/voice/.venv/Lib` | 216,477,693 | 206.45 |

> Bảng subtree có chứa cả thư mục cha và con; không được cộng các dòng này để tính tổng workspace.

## 5. Top 10 file lớn nhất

| File | Bytes | MiB | Nhóm |
|---|---:|---:|---|
| `.git/objects/pack/pack-97f0ce357bc561fcb47e31a8a3a428ffc1836ddb.pack` | 68,185,945 | 65.03 | `git_history` |
| `modules/voice/models/piper/minhquang.onnx` | 63,516,050 | 60.57 | `voice_model` |
| `modules/voice/models/piper/ngochuyen.onnx` | 63,516,050 | 60.57 | `voice_model` |
| `.git/objects/2c/8d0ce93a93977af52fe6e12ab4d62d99f28d98` | 58,629,160 | 55.91 | `git_history` |
| `.git/objects/f6/7c5ffe8d3e9fedf69e8853b2fd66d51706a550` | 58,617,607 | 55.90 | `git_history` |
| `tmp/chrome-run-8xfeyeih/.../model.tflite` | 36,778,224 | 35.07 | `other` / tmp |
| `tmp/chrome-run-fkvtodv8/.../model.tflite` | 36,778,224 | 35.07 | `other` / tmp |
| `tmp/chrome-run-kxtfqzt8/.../model.tflite` | 36,778,224 | 35.07 | `other` / tmp |
| `tmp/chrome-run-szdshqyx/.../model.tflite` | 36,778,224 | 35.07 | `other` / tmp |
| `tmp/chrome-run-szdshqyx/component_crx_cache/...` | 24,315,963 | 23.19 | `other` / tmp |

## 6. Dung lượng theo loại và định dạng

| Nhóm | Bytes | MiB |
|---|---:|---:|
| `other` (chủ yếu tmp/browser scratch) | 1,279,144,480 | 1,219.89 |
| `generated_artifact` | 482,721,794 | 460.36 |
| `git_history` | 255,497,798 | 243.66 |
| `dependency` | 246,887,010 | 235.45 |
| `source_code` | 182,844,647 | 174.37 |
| `voice_model` | 127,041,810 | 121.16 |
| `project_data` | 108,243,838 | 103.23 |
| `qa_evidence` | 107,333,312 | 102.36 |
| `docs` | 446,831 | 0.43 |

Top định dạng: `.tmp` 434,371,186 bytes; `.mp4` 399,566,752; không có extension 368,736,141; `.js` 304,256,987; `.png` 188,049,704; `.tflite` 188,025,000; `.onnx` 153,133,969; `.wav` 104,868,650; `.mp3` 92,600,983; `.json` 72,108,097.

## 7. Khu vực đã xác nhận tồn tại

| Khu vực | Bytes |
|---|---:|
| `v2/output` | 81,684,498 |
| `v2/render` | 252,900,435 |
| `v2/scenes` | 145,268,082 |
| `v2/projects` | 65,253,371 |
| `v2/data` | 42,983,067 |
| `v2/data/director/projects` | 42,645,516 |
| `v2/data/characters` | 28,694 |
| `modules/voice` | 425,120,360 |
| `modules/voice/models` | 127,041,810 |
| `modules/voice/.venv` | 218,601,030 |
| `evidence` | 93,884,758 |
| `evidence/qa-runs` | 3,851,627 |
| `docs/qa` | 13,448,554 |
| `dist` | 2,373,267 |
| `run` | 495,512 |
| `.git` | 255,497,798 |

`node_modules` và `.tmp` riêng ở root không được ghi nhận là thư mục tồn tại trong lần quét này; browser/cache thực tế nằm dưới `tmp/`.

---

## 8. Workspace, tiến trình và bảo vệ dữ liệu đang dùng

- Git status có 3 file modified/uncommitted được bảo vệ đặc biệt: `characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`. Tất cả xếp `REVIEW_REQUIRED / KEEP`, không tự dọn.
- Có file untracked trong `configs/`, `evidence/qa-fixtures/`, log/network QA; không tự xóa vì có thể thuộc QA/user-owned và evidence.
- Studio server đang chạy: `python.exe` PID `2396` và wrapper PID `13724`, lệnh `tools\serve.py 8312` → `ACTIVE_LOCKED`.
- Job đang chạy: `m4a053c819fcfa`, scene `m5_p092d737a4c0` → giữ nguyên, không dừng. Scene này thuộc nhóm fixture giữ lại.
- Không thấy FFmpeg hoặc HyperFrames render đang chạy. Có tiến trình Chrome/Playwright từ các lần QA trước nhưng các path `tmp/chrome-run-*`, `tmp/scoped_dir*`, `tmp/tmp*`, `tmp/pet-seen-*` không có tham chiếu-active từ Studio server hoặc job hiện tại.
- `characters/v2-records.js` không bị sửa. 7 record character được kiểm kê; `qa_anthro_capybara`, `u_anthro_m581_a`, `u_anthro_m581_b` đều tồn tại và giữ lại. Tách QA character khỏi production library chỉ là thiết kế tương lai, chưa triển khai.
- Model/license NOTICE chưa được xác minh trong phiên read-only; voice model vẫn `KEEP_REQUIRED`, không upload thêm lên GitHub.

## 9. Duplicate detection

- Đã group theo size rồi SHA-256; 184 nhóm trùng, tiềm năng thô `195,872,560 bytes`.
- Sau reference classification: **0 bytes duplicate removable**. Các bản trùng còn lại là `DUPLICATE_REFERENCED` hoặc nằm trong tmp đã xếp delete candidate theo scratch-path, không cộng trùng vào nhóm duplicate.
- Cặp MP4 M5.8.2 đã kiểm chứng trên ổ D:

| File | Size | SHA-256 | Kết luận |
|---|---:|---|---|
| `v2/output/m5-8-2-anthropomorphic-dialogue.mp4` | 1,126,198 | `bba041e80fd394da5c485dd128a77d97976a095f5cd120400180824c2d78906e` | `DUPLICATE_REFERENCED`, KEEP |
| `v2/output/m582_anthro_dialogue-director-v2-9b3b8d71af71.mp4` | 1,126,198 | `bba041e80fd394da5c485dd128a77d97976a095f5cd120400180824c2d78906e` | `DUPLICATE_REFERENCED`, KEEP |

Cả hai đều khớp size/hash do người dùng cung cấp. File tên cố định là deliverable; file fingerprint là render revision do Director/API/evidence dùng. Không xóa bản nào.

Ví dụ nhóm khác: evidence MP3 pilot M5.1 trùng với `final.mp3` trong project; MP4 `m3-1-family-story` trùng giữa `evidence/` và `v2/output/`; `typosquat.txt` lặp trong nhiều Chrome profile. Đều có historical/current reference hoặc nằm trong scratch cần phê duyệt riêng.

## 10. Reference audit

- Quét tĩnh 2,652 file text (Python/JS/HTML/JSON/MD/TXT/SRT/log/csv…) trong source, manifests, character records, Director context/plan, compile/render report, evidence, test script và docs.
- Trạng thái: **PARTIAL** — đã xét path đầy đủ, basename, project ID, task ID, render fingerprint, context revision, asset ID và tương đối, nhưng dynamic path generation không được chứng minh cạn kiệt.
- Nguyên tắc áp dụng: không kết luận an toàn xóa chỉ vì không tìm thấy exact filename. Trường hợp không chứng minh được đưa vào `REVIEW_REQUIRED`.

## 11. Phân loại dữ liệu

### A. KEEP_REQUIRED — 1,675,331,482 bytes
Source code, runtime, native engine, character factory/record, config, background/prop/font, voice engine/registry, ONNX model, license/NOTICE, launcher, test script regression, project/audio/export người dùng, Director Context/Plan đang hoạt động, compile/render artifact hiện tại, Git history, báo cáo/checksum quan trọng. Bao gồm 9 project giữ regression: `m582_anthro_dialogue`, `m5_pm581_stabilize`, `m5_pm58anthroqa`, `m5_p6fd18ed3191`, `m5_p877be90ae19`, `m5_p26def00b958`, `m5_2_timing_probe`, `m5_pd28702ad7b4`, `m5_pbfd1423419c`.

### B. ARCHIVE_CANDIDATE — 31,393,336 bytes
23 QA/project historical gồm `m4-story` và các fixture lặp M5.2 A/B, theo file JSON + thư mục cùng project ID. Phải archive nguyên cặp, giữ đường dẫn tương đối; không sửa evidence historical để giả vờ file vẫn ở vị trí cũ. Nếu chuyển sang thư mục khác cùng ổ D: workspace giảm `31,393,336 bytes`, dung lượng ổ D không giảm tương ứng.

### C. DUPLICATE_CANDIDATE / DUPLICATE_REFERENCED — 0 bytes removable
184 nhóm SHA-256. 294 dòng duplicate trong CSV được xếp `DUPLICATE_REFERENCED / KEEP`. Không có bản sao nào đủ điều kiện xóa ngoài nhóm tmp scratch đã tính ở mục D; không cộng trùng.

### D. DELETE_CANDIDATE — 1,081,048,368 bytes
36 thư mục cấp 1 dưới `tmp/`: `chrome-run-*`, `scoped_dir*`, `tmp*`, `pet-seen-*`, `puppeteer_dev_chrome_profile-*`, `m3-frames`, `node-compile-cache`. Căn cứ: scratch/profile/cache QA, không project/API/evidence/job active nào tham chiếu; Studio server đang chạy `tools\serve.py 8312` không phụ thuộc vào các path này. Đây là danh sách chính xác trong `cleanup-plan.json`, không wildcard, không xóa thư mục hỗn hợp chứa KEEP/REVIEW.

### E. REVIEW_REQUIRED — 2,388,334 bytes
3 file modified/user-owned/protected nêu ở mục 8. Không đưa vào tự động xóa.

---

## 12. Ba phương án cleanup

| Phương án | Xóa | Archive | Duplicate removable | Workspace sau | Giảm ổ D nếu archive cùng ổ D | Rủi ro | Phục hồi | Offline | Regression |
|---|---:|---:|---:|---:|---:|---|---|---|---|
| 1 — Conservative | 1,081,048,368 | 0 | 0 | 1,709,113,152 | 1,081,048,368 | LOW | Chạy lại QA/browser flow để tạo lại scratch; canonical duplicate giữ nguyên | Không ảnh hưởng | Không ảnh hưởng |
| 2 — Balanced (khuyến nghị) | 1,081,048,368 | 31,393,336 | 0 | **1,677,719,816** | 1,081,048,368 (+31,393,336 nếu archive ra khỏi ổ D) | MEDIUM | Restore project JSON + thư mục cùng ID về đúng path | Không ảnh hưởng | Không ảnh hưởng cho bộ fixture giữ lại |
| 3 — Deep cleanup | 1,081,048,368 | 31,393,336 | 0 | 1,677,719,816 | 1,081,048,368 (+31,393,336 nếu archive ra khỏi ổ D) | HIGH | Nếu giảm dependency/cache offline sau này cần cài/build lại | HIGH nếu xóa dependency cache | HIGH |

Phương án 3 chỉ thiết kế. `modules/voice/.venv` được ghi chú là REVIEW_REQUIRED, **không được xếp lịch xóa/archive trong phiên này**. Không có Git history rewrite trong bất kỳ phương án nào.

### Khuyến nghị

Chọn **Balanced**: sau phê duyệt riêng, xóa 36 thư mục tmp scratch đã xác nhận; archive 23 QA/project historical ra vị trí ngoài workspace; giữ M5.8.1/M5.8.2 evidence, fixture regression, voice model, `.venv`, `dist`, `characters/v2-records.js` và cả hai MP4 M5.8.2 trùng nội dung nhưng được tham chiếu. Không chạy cleanup trong phiên audit này.

---

## 13. Rủi ro, khôi phục và giới hạn

- Trước khi thực thi cần re-check nhanh active job/server và mở lại `cleanup-plan.json`; nếu có browser/render mới ghi vào tmp, loại path đó khỏi danh sách.
- Archive QA project phải di chuyển nguyên cặp `project.json` + thư mục cùng project ID; không sửa nội dung historical evidence.
- Xóa file tracked khỏi working tree không xóa blob Git history. `.git` `255,497,798 bytes` vẫn tồn tại cho đến khi có quyết định riêng; phiên này không prune/GC/rewrite.
- Voice model và `.venv` bảo đảm offline runtime; không xóa để tiết kiệm dung lượng khi chưa có restore offline.
- Reference audit là partial nên mọi path không chứng minh được an toàn đều giữ hoặc review, không tự xóa.
- Không tự động xóa user data/project chỉ dựa vào tên hoặc ID.
- Các file modified chưa commit là user-owned/protected; cleanup plan có `dryRun: true`, `executionAllowed: false`, `approved: false`.

## 14. Đề xuất ngăn tăng lại — chỉ thiết kế, chưa triển khai

Dedicated QA workspace; per-run isolated output; QA retention policy thủ công; render intermediate cleanup; failed/cancelled job cleanup; preview cache limit; duplicate artifact prevention; TTS orphan detection; current revision protection; Manual Storage Manager; dry-run preview; trash/restore; disk usage dashboard. Không đặt auto-deadline cho project/dữ liệu người dùng; không đổi cơ chế cache audio M5.6.1; không xóa artifact đang dùng.

## 15. Trạng thái bàn giao

| Trạng thái | Giá trị |
|---|---|
| `STORAGE_INVENTORY_STATUS` | PASS |
| `GIT_STORAGE_AUDIT_STATUS` | PASS |
| `DUPLICATE_DETECTION_STATUS` | PASS |
| `REFERENCE_AUDIT_STATUS` | PARTIAL |
| `QA_PROJECT_AUDIT_STATUS` | PASS |
| `CHARACTER_LIBRARY_AUDIT_STATUS` | PASS |
| `USER_DATA_PROTECTION_STATUS` | PASS |
| `OFFLINE_DEPENDENCY_PROTECTION_STATUS` | PASS |
| `CLEANUP_PLAN_STATUS` | PASS_DRY_RUN_ONLY |
| `TIMEOUT_POLICY_STATUS` | PASS |
| `CLEANUP_EXECUTION_STATUS` | **NOT_EXECUTED** |

Báo cáo máy đọc được đặt cùng thư mục: `storage-inventory.json`, `duplicate-groups.json`, `qa-project-inventory.json`, `character-library-audit.json`, `git-storage-audit.json`, `cleanup-candidates.csv`, `cleanup-plan.json`, `cleanup-verification.json`.

**Dừng tại đây để người dùng xem xét và phê duyệt cleanup plan trong một yêu cầu riêng.**

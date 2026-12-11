# RECOVERY-01 Report

- **Date**: 2026-12-04
- **Workspace**: `D:\AI-Motion-Studio-V2`
- **Branch/HEAD**: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`

## 1. Kết luận tổng thể

| Hạng mục | Trạng thái | Ghi chú |
|---|---|---|
| Project startup | **PARTIAL** | Không tái hiện được lỗi startup server do user báo cáo trên port test sở hữu dự án; `tools/serve.py` serve `/v2/` HTTP 200, assets/API chính trả 200. `start-studio.bat` có sẵn. Cần user xác nhận lệnh/port/log lỗi gốc. |
| Studio browser verification | **PARTIAL** | `/v2/scene.html` load được, action tab render 157 action, preview animation chạy thật. Chưa verify toàn bộ Studio flows. |
| M5.12 | **PARTIAL** | Evidence bảo toàn, validator `m512_validate_probe.py` exit 0, probe JSON parse OK. Visual review/user acceptance PENDING. |
| M5.13 | **PARTIAL** | `m513_validate_probe.py` compile/run exit 0. Contact signal/tolerance sensitivity vẫn là hạn chế; không đổi runtime gait. |
| M5.14 | **PARTIAL** | `m514_validate_contact.py` compile/run exit 0, tạo `contact-validator-correction.json`. Tất cả runs `stable=False` theo tolerance sensitivity; không phải stable baseline. |
| HOTFIX-AR-01 Character Action Review | **PARTIAL** | Đã sửa root cause GSAP missing + preview controls/playback. Browser evidence cho play/pause/restart/3 actions/action switch có; character-switch automation có hạn chế script nhưng có bằng chứng preview sau switch character. Cần user visual review. |

## 2. Root cause

### Startup/user report
- **Không tái hiện được** lỗi "không thể khởi động bình thường" bằng lệnh server trực tiếp: `python tools/serve.py <port>` trên port 8392 (project-owned, PID được xác nhận trước khi stop) trả HTTP 200 cho `/v2/`, `/v2/scene.html`, `/v2/data/scene-library.json`, `/v2/data/catalog.json`, `/api/v2/characters`, `/api/v2/scenes`, `/runtime/index.js`, `/v2/shared.js`. `run/preflight.json` PASS.
- **Root cause thực tế được xác nhận cho Action Review/animation trong Scene Studio**: `v2/scene.html` thiếu `<script src="../vendor/gsap-3.15.1.min.js"></script>`. `runtime/index.js` `sequence()` gọi `gsap.timeline(...)` global. Khi thiếu GSAP, preview action ném `ReferenceError: gsap is not defined` (evidence: `docs/qa/recovery-01/action-review.errors.txt` trước fix; debug: `docs/qa/recovery-01/debug-wave.errors.txt`).
- Vị trí sửa: `v2/scene.html` head, thêm GSAP script sau `shell.css`.

## 3. Những gì đã sửa

| File | Nguyên nhân | Thay đổi | Lý do |
|---|---|---|---|
| `v2/scene.html` | Thiếu GSAP global khiến `sequence()` crash; previewAction không play/pause/restart, có fallback idle che lỗi | Thêm GSAP vendor script; thêm state `actionPreviewTl/actionPreviewId`; thêm controls Phát/Tạm dừng/Restart; rewrite `previewAction` để stop timeline cũ, validate steps/action method, `sequence(...).play()`, báo lỗi rõ ràng, **không fallback idle**; thêm `playActionPreview/pauseActionPreview/restartActionPreview`; expose `window.__scene=window.__m3`; `renderLeft` stop preview timeline khi rerender | Khôi phục Character Action Review/Preview animation thật, có điều khiển và lỗi rõ ràng |
| `docs/qa/m5-1-browser-qa.json` | Bị ghi đè bởi m5_browser_qa run trên port 8396 | Khôi phục từ HEAD | Bảo toàn evidence lịch sử theo quy tắc |
| `docs/qa/screenshots/m5-1/*` | Bị ghi đè bởi m5_browser_qa run | Khôi phục từ HEAD; bản ghi đè 8396 copy vào `docs/qa/recovery-01/overwritten-m5-1/screenshots/` | Bảo toàn evidence lịch sử |

Không sửa `dist/*` bằng rebuild. Diff dist hiện có nhỏ (+limit trong captions) và khớp `runtime/index.js`; `tools/build.py` tồn tại nhưng full rebuild chưa chạy để tránh churn không cần thiết.

## 4. Kết quả từng milestone

### M5.12
- **Đã hoàn thành/giữ nguyên**: evidence `docs/qa/m5-12/*` tồn tại, parse OK. `python tools/m512_validate_probe.py` exit 0. Không rerun full probe.
- **Chưa hoàn thành**: Visual review PENDING, User acceptance PENDING, motion quality UNVERIFIED.

### M5.13
- **Đã kiểm thử**: `python -m py_compile tools/m513_validate_probe.py` exit 0; `python tools/m513_validate_probe.py` exit 0.
- **Hạn chế**: contact signal/tolerance sensitivity vẫn PARTIAL; không đổi runtime gait.

### M5.14
- **Đã sửa/kiểm thử**: `python -m py_compile tools/m514_validate_contact.py` exit 0; `python tools/m514_validate_contact.py` exit 0, tạo `docs/qa/m5-14/contact-validator-correction.json`.
- **Kết quả trung thực**: tất cả runs `stable=False` (walk_right/left/idle/turn_idle/short/cross_side) do tolerance sensitivity; ds_span và per-foot contact span biến thiên theo tolerance 0.5/1.0/1.5px. **M5.14 không COMPLETE**.

### HOTFIX-AR-01
- **Đã sửa**: GSAP missing + preview playback/control/error handling.
- **Browser verified**: scene load, actions tab 157 items, preview wave/nod/thumbsUp chạy thật, time tiến, Pause giữ time, Play tiếp tục, Restart về 0 rồi chạy. Evidence `docs/qa/recovery-01/action-review.*`.
- **Chưa hoàn tất**: Character switch automation có hạn chế script (`renderLeft` không exposed trong test); có evidence thêm character/switch và preview `thumbsUp` sau switch (`char-switch.steps.json`, `action-after-char-switch-back.png`). Cần user visual confirmation.

## 5. Character Action Review

- **Đường dẫn**: `http://127.0.0.1:<port>/v2/scene.html` → tab **Hành động** → nút **Xem trước** trên action và controls **Phát/Tạm dừng/Restart**.
- **Actions đã kiểm tra**: `wave`, `nod`, `thumbsUp`. Catalog có 157 actions.
- **Play/Pause/Restart**: PASS trên `wave` (time 0.16->0.172; pause 0.283 ổn định; play tiếp tục time 0.283; restart time 0 rồi chạy).
- **Character switch**: scene có 2 characters ban đầu; test thêm default character và select instance; preview `thumbsUp` chạy sau switch. Test script có lỗi gọi `renderLeft` không exposed - hạn chế test, không phải lỗi product xác nhận.
- **Browser console/network**: `action-review.errors.txt` rỗng sau fix; `action-review.network.json` 0 bad requests. Trước fix có `ReferenceError: gsap is not defined`.

## 6. Test results

| Test | Kết quả | Exit code | Evidence |
|---|---|---:|---|
| `python -m py_compile tools/m514_validate_contact.py tools/m513_validate_probe.py tools/m512_validate_probe.py tools/m512_probe_runner.py tools/m512_preview_capture.py` | PASS | 0 | console |
| `python tools/m512_validate_probe.py` | PASS | 0 | console, existing m5-12 evidence |
| `python tools/m513_validate_probe.py` | PASS | 0 | console, existing m5-13 evidence |
| `python tools/m514_validate_contact.py` | PASS (runs, unstable results) | 0 | `docs/qa/m5-14/contact-validator-correction.json` |
| HTTP startup check 8392 `/v2/`, `/scene.html`, assets/APIs | PASS | 0 | console |
| Browser Action Review wave/nod/thumbsUp play/pause/restart | PASS | 0 | `docs/qa/recovery-01/action-review.*` |
| Browser char switch + preview | PARTIAL | 0 | `docs/qa/recovery-01/char-switch.*` |
| `git diff --stat` / `git status` | INFO | 0 | console |

## 7. Git status

- Branch: `master`
- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Modified tracked: `characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, `docs/M5_CHATGPT_WEB_HANDOFF.md`, `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `runtime/rig-svg.js`, `tools/serve.py`, `v2/scene.html`, `v2/storage.html`.
- Untracked: nhiều evidence/docs M5.9-M5.14/HOTFIX/maintenance/qa/recovery, `docs/PROJECT_STATUS.md`, `docs/qa/recovery-01/*`, temp scripts `tools/_tmp_*`.
- Không thực hiện `git reset --hard`, `git clean`, `git restore`, `git checkout` ghi đè trạng thái, commit, push. Đã `git checkout -- docs/qa/screenshots/m5-1` và restore `docs/qa/m5-1-browser-qa.json` từ HEAD để **bảo toàn evidence lịch sử** sau khi bị ghi đè bởi QA run 8396; bản ghi đè được lưu ở `docs/qa/recovery-01/overwritten-m5-1/`.

## 8. Các blocker còn lại

- User-reported startup failure chưa tái hiện với log gốc; cần lệnh/port/log/browser lỗi cụ thể từ user.
- M5.12/M5.13/M5.14 chưa có visual review/user acceptance; M5.14 contact signal UNSTABLE theo tolerance sensitivity.
- Character Action Review cần user xác nhận trực quan. Automation char-switch test có hạn chế script.
- Dist rebuild chưa chạy qua build flow chính thức; chỉ kiểm tra diff khớp nguồn.
- Không tự đánh dấu Visual/User acceptance PASS.

## 9. Vị trí báo cáo

- `docs/PROJECT_STATUS.md`
- `docs/qa/recovery-01/RECOVERY_01_REPORT.md`
- `docs/qa/recovery-01/action-review.*`
- `docs/qa/recovery-01/char-switch.*`
- `docs/qa/recovery-01/debug-wave.*`
- `docs/qa/recovery-01/overwritten-m5-1/`

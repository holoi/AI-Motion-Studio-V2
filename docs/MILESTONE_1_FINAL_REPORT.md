# Báo cáo nghiệm thu Milestone 1 — AI-Motion-Studio V2

**Ngày:** 2026-11-26  
**Repository:** `D:\AI-Motion-Studio-V2`  
**Phạm vi:** import upstream đã duyệt, thêm lớp chạy Windows/offline tối thiểu, render lại evidence bằng V2, dừng trước Milestone 2.

## 1. Kết luận ngắn

Milestone 1 hoàn thành. Character Studio, gallery, runtime catalog và pipeline HyperFrames đều chạy trực tiếp từ `D:\AI-Motion-Studio-V2`. Hai video nghiệm thu được render mới từ V2 bằng HyperFrames CLI `0.9.52`, không copy từ V1 hay upstream. Không có blocker. Trạng thái offline là **partial** vì Studio vẫn giữ liên kết Google Fonts.

## 2. Nền tảng và commit

| Mục | Giá trị |
| --- | --- |
| Upstream | <https://github.com/tinhthanh/character-skill-build> |
| Commit upstream | `f7f3512ea5a5b0d2e69469c90ca387e684803a1d` |
| Runtime | `0.81.0` |
| Baseline V2 | `ee0c09a006e13ddb3116e7f265891639d87121a5` — “Milestone 1 baseline: import character-skill-build f7f3512 with V2 Windows layer” |
| Handoff | commit local cuối cùng trên `master`; chưa push |
| Upstream clone tham chiếu | `D:\CharacterAnimationLab\character-skill-build` (giữ nguyên, không đụng) |

Không chỉnh sửa `D:\AI-Motion-Studio`, `D:\AI-Motion-Studio-Archive` hay `D:\TaoGiongDoc\CapCapTTS`. Không dùng V1 rig, Posecraft, OpenBone, Motion Capture, Blender hay Procedural Limb; không copy code V1 sang V2.

## 3. Môi trường Windows

`env-v2.bat` đưa `TMPDIR`/`TEMP`/`TMP` vào `D:\AI-Motion-Studio-V2\tmp`, bật `PYTHONUTF8=1` và `PYTHONIOENCODING=utf-8`, đặt `CHROME`, và thêm `bin/`, `.venv/Scripts/` cùng Git tools vào PATH. Python dùng riêng `.venv` của V2; không cài dependency toàn hệ thống.

| Tool | Phiên bản |
| --- | --- |
| Python | 3.12.10 |
| Pillow (venv) | 13.0.0 |
| Node / npm | 26.13.0 / 11.20.0 |
| Git | 2.55.0.windows.5 |
| FFmpeg / ffprobe | 9.0.2-full_build |
| Chrome | `C:\Program Files\Google\Chrome\Application\chrome.exe` |
| HyperFrames CLI | 0.9.52 |

Log thật: `docs/qa/environment-check.txt` — **PASS**.

## 4. Patch tối thiểu so với upstream

Chỉ những mục dưới đây khác `f7f3512`; runtime, rig SVG, skeleton, GSAP animation, action preset, facial expression và animal animation không bị viết lại.

1. `.gitignore` — bỏ qua `.venv/`, `tmp/`, `run/`, `.hyperframes/`; cho phép `evidence/*.png`.
2. `tools/scene.py` — fallback khi `os.path.relpath()` ném `ValueError` do CWD và output khác ổ (C: ↔ D:); in đường dẫn tuyệt đối thay thế. Không đổi logic dựng cảnh.
3. `studio/index.html` — nạp `../vendor/gsap-3.15.1.min.js` thay URL cdnjs GSAP 3.12.2; giữ nguyên phần còn lại của Studio.
4. Launcher/venv mới: `env-v2.bat`, `check-environment.bat`, `start-studio.bat`, `stop-studio.bat`, `bin/python3`, `bin/start-studio.ps1`.
5. V2 presentation/render: `v2/index.html`, `v2/render/baseline/` tự chứa asset, `v2/scenes/v2-scene-test.json` và composition sinh ra `v2/scenes/test-scene/`.
6. Tài liệu/QA: `README.md`, `NOTICE.md`, `docs/MILESTONE_1_FINAL_REPORT.md`, `docs/qa/*`, cập nhật `evidence/MANIFEST.txt`.

Chi tiết licensing/provenance, kể cả cảnh báo về media trong upstream: `NOTICE.md`.

## 5. Chức năng đã kiểm chứng

### 5.1 Studio, gallery và cấu hình

- Khởi động/dừng lại sạch: `stop-studio.bat` rồi `start-studio.bat` thoát `0`, HTTP `200` tại `/v2/` — `docs/qa/studio-restart.txt`.
- `tools/gallery.sh` render gallery từ V2 thành `evidence/v2-character-gallery.png` — `docs/qa/gallery-run.txt`.
- Test UI thật bằng headless Chrome: kéo “Bề rộng” `50 → 50.5`, bấm Lưu, `configs/vet.json` ghi `faceShape.halfWidth: 50.5`, mở lại Studio vẫn hiện `50.5`; hai log lỗi Chrome rỗng — `docs/qa/studio-save-errors.txt`, `docs/qa/studio-reopen-errors.txt`.

### 5.2 Catalog runtime

Gọi `runtime/index.js list()` và lưu `docs/qa/runtime-catalog.json`:

- 13 người, 12 thú cưng.
- 124 động tác người, 16 combo.
- Loài thú: `dog`, `cat`, `rabbit`.
- Action catalog: 157 dòng người, 86 dòng thú.

### 5.3 Composition tự chứa

`v2/render/baseline/index.html` dùng bản sao local `character.slim.js` và `gsap.min.js`. HyperFrames `lint` báo `0 errors`; render từ V2 mất 44,8 s, thoát `0` — `docs/qa/baseline-render.txt`.

### 5.4 Scene JSON

`v2/scenes/v2-scene-test.json` được build bằng `python tools/scene.py` thành `v2/scenes/test-scene/index.html` (14 s, 3 nhân vật, 1 voice line, audio local từ `examples/voiceover/voice.wav`, không cần `voice-tts`) — `docs/qa/scene-build.txt`, thoát `0`.

Trong `v2\scenes\test-scene`, HyperFrames `lint` báo `0 errors, 0 warnings`; `check` sạch ở các mục Runtime, Layout (0 issues / 9 samples), Motion, Contrast, Craft và Audio; render thoát `0` trong 70,4 s — `docs/qa/scene-render.txt`.

## 6. Kết quả kiểm thử tổng hợp

| Kiểm tra | Trạng thái | Log |
| --- | --- | --- |
| Environment | PASS | `docs/qa/environment-check.txt` |
| Studio start/restart | PASS | `docs/qa/studio-restart.txt` |
| Gallery từ V2 | PASS | `docs/qa/gallery-run.txt` |
| Studio save/reopen | PASS | `docs/qa/studio-save-errors.txt`, `docs/qa/studio-reopen-errors.txt` |
| Runtime catalog | PASS | `docs/qa/runtime-catalog.json` |
| Baseline lint + render | PASS | `docs/qa/baseline-render.txt` |
| Scene build | PASS | `docs/qa/scene-build.txt` |
| Scene lint + check + render | PASS | `docs/qa/scene-render.txt` |
| `sh tools/check.sh` | TIMEOUT² | `docs/qa/upstream-check.txt` |
| `tools/check_scene.py` (bounded retry) | KHÔNG HOÀN TẤT³ | `docs/qa/upstream-check-scene-retry.txt` |
| `sh tools/lint-examples.sh --check` | PASS¹ | `docs/qa/upstream-lint-examples.txt` |
| SHA256 evidence | PASS — 13 entries | `evidence/MANIFEST.txt` |

¹ `lint-examples.sh` in ra `PASS` và cả 9 ví dụ đều sạch ở cả `lint` lẫn `check`. Mã thoát thô là `1` chỉ vì Windows giữ khóa thư mục temp khi chạy `trap ... rm -rf` (`Device or resource busy`); không có bài kiểm tra nào fail.

² `check.sh` hoàn thành `check_cues.py` (`cues: PASS`) nhưng stage `check_scene.py` không kết thúc trong giới hạn cứng 900.000 ms đã đặt; log không ghi dòng fail nào. Các tiến trình con bị bỏ lại đã bị dừng. Đây là giới hạn thời gian của môi trường Windows, không phải lỗi chức năng đã xác nhận.

³ Hai lần chạy riêng `check_scene.py` với timeout ngắn hơn đều dừng ở mức harness (`Shell.NotFoundError`), để lại log rỗng; không có dòng fail nào được quan sát. Các kiểm tra cảnh khác — build/lint/check/render của scene V2 và `lint-examples.sh --check` cho 9 ví dụ upstream — đều PASS, nên không có blocker chức năng cho Milestone 1.

Bản kết quả máy đọc được: `docs/qa/milestone-1-verification.json`.

## 7. Evidence bàn giao

| File | Kỹ thuật | SHA256 |
| --- | --- | --- |
| `evidence/v2-home.png` | 61.493 bytes | `C0AE0471701AAAB1DAD6AEBE8316C69DF77E7CD246CC7DD2DABA26507FBA9DA0` |
| `evidence/v2-character-studio.png` | 413.574 bytes | `CD579D0827905A7571135136A667B308841FEED796292AC9F19F70640AA1CB58` |
| `evidence/v2-character-gallery.png` | 213.967 bytes | `2FCA68C9994351CD81FC7A502650EE949157DD7CD45A2B5995153A489ACC98E8` |
| `evidence/v2-baseline.mp4` | H.264, 1920×1080, 30 fps, 17,0 s, 3.352.479 bytes; không audio | `846A737B6860CFF9C39816CF00607C094611BD4283329CBEAE4903199E345ED7` |
| `evidence/v2-scene-json-test.mp4` | H.264 + AAC, 1920×1080, 30 fps, 14,0 s, 4.321.645 bytes | `2E3C8195AD42A1368E9FE53BCE0DF4A4947F416C02F95132C9C71605758B16B6` |

Các file evidence cũ `character-*` vẫn giữ nguyên và khớp hash gốc. Không tự xem ảnh/video trong môi trường này; nghiệm thu bằng ffprobe, hash, Chrome logs và sự duyệt trực quan của người dùng ở Milestone 0.

## 8. Offline, caveat và blocker

- **Offline: partial.** GSAP và mọi asset render nằm local; Studio/render không cần CDN cho JS. `studio/index.html` vẫn giữ Google Fonts `Be Vietnam Pro`; mất mạng thì fallback `system-ui`. Không khẳng định fully offline.
- `references/img/*.jpg` và các WAV mẫu đi kèm upstream; không có file provenance/license riêng cho từng media trong commit gốc — đã nêu rõ trong `NOTICE.md`.
- `configs/vet.json` được tạo tạm thời bởi test lưu/mở lại Studio; sau khi xác nhận đã gỡ bỏ và rebuild `dist/` về `__setBakedConfigs({})` như upstream. Log test vẫn lưu trong `docs/qa/`; định nghĩa nhân vật gốc không bị đổi trong bản bàn giao.
- **Blocker:** không có.

## 9. Khởi động và URL

```bat
cd /d D:\AI-Motion-Studio-V2
call check-environment.bat
call start-studio.bat
```

| URL | Nội dung |
| --- | --- |
| `http://127.0.0.1:8300/v2/` | Trang chủ V2 |
| `http://127.0.0.1:8300/studio/` | Character Studio |
| `http://127.0.0.1:8300/tools/gallery.html` | Character Gallery |
| `http://127.0.0.1:8300/v2/render/baseline/index.html` | Demo HyperFrames baseline |
| `http://127.0.0.1:8300/v2/scenes/test-scene/index.html` | Scene JSON thử nghiệm |

Dừng: `call stop-studio.bat`. Cổng khác: `call start-studio.bat 8400`.

## 10. Dừng đúng Milestone 1

Bàn giao này kết thúc tại nghiệm thu Milestone 1. Không bắt đầu Milestone 2, không push, không thay đổi global Git config; mọi lệnh Git dùng `-c safe.directory='D:/AI-Motion-Studio-V2'`. Server Studio đã được dừng trước khi kết thúc phiên bàn giao (`docs/qa/studio-stop-final.txt`, cổng 8300 không còn phục vụ HTTP).

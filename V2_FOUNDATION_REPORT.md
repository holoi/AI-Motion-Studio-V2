# AI-MOTION-STUDIO V2 — Báo cáo nền tảng (Milestone 0)

Ngày: 2026-11-26  
Trạng thái: **Upstream Evaluation — chờ người dùng duyệt hình ảnh/video**.  
Môi trường: Windows 11, CPU/local, Python 3.12.10, Node 26.13.0, npm 11.20.0, Chrome (C:\Program Files\Google\Chrome\Application\chrome.exe), FFmpeg 9.0.2 (gyan.dev).

> **Giới hạn quan trọng:** môi trường này **không cho phép tôi nhìn trực tiếp ảnh/video**. Tôi đã tạo và kiểm tra kỹ thuật các file bằng chứng, nhưng **không tự đánh giá được** các tiêu chí thị giác (cơ thể liền mạch, lộ khớp, tỷ lệ, tay chân, độ tự nhiên). Theo yêu cầu, tôi dừng trước khi sửa runtime hoặc mở rộng sản phẩm và bàn giao ảnh/video để người dùng duyệt.

---

## 1. Repo được chọn (đề xuất, chờ duyệt)

| Mục | Giá trị |
|---|---|
| Repo | https://github.com/tinhthanh/character-skill-build |
| Clone tại | `D:\CharacterAnimationLab\character-skill-build` |
| Commit | `f7f3512ea5a5b0d2e69469c90ca387e684803a1d` (2026-11-25, tinhthanh) |
| Phiên bản runtime | `0.81.0` (`runtime/index.js`), CHANGELOG mục `0.81.0` |
| Remote | origin = URL ở trên (chưa push, chưa override) |
| Giấy phép mã nguồn | MIT — Copyright (c) 2026 tinhthanh |
| Render pipeline | HyperFrames CLI `0.9.52` (xác nhận bằng `--version`) |

Lý do đề xuất: Studio chạy ngay sau khi clone, thư viện nhân vật/action có sẵn và render MP4 thật thành công bằng runtime gốc. Không phải là engine tự xây. Posecraft / OpenBone **chưa cần dùng**; sẽ chỉ đánh giá nếu người dùng từ chối demo này.

Các đường dẫn đã xác minh tồn tại: `D:\CharacterAnimationLab`, `D:\AI-Motion-Studio`, `D:\AI-Motion-Studio-Archive`, `D:\TaoGiongDoc\CapCapTTS`. `D:\AI-Motion-Studio-V2` trước đó chưa tồn tại. **Không** đụng vào dự án cũ, archive hoặc TaoGiongDoc.

---

## 2. Những gì đã chạy thực tế

1. **Clone và đọc mã nguồn**: README.md, LICENSE, SKILL.md, 40 dòng đầu CHANGELOG.md, cây thư mục `runtime/ studio/ characters/ configs/ examples/ tools/ vendor/`. Không có `package.json`, `requirements.txt`, `pyproject.toml` hay script cài đặt/postinstall nào trong repo. Không có script yêu cầu quyền admin.
2. **Studio nguyên bản**: `python tools/serve.py 8300` → `http://127.0.0.1:8300/studio/`. Trang tải thành công trong Chrome headless (CDN GSAP + Google Fonts phản hồi 200). Qua DOM xác nhận: **25 nhân vật** trong dropdown, **11 nhóm tùy chỉnh** (`mat, may, net, mieng, than, tay, tayAo, chan, dang, petShape, mau`), **24 nút hành động** (`idle, wave, explain, speak, point, present, thumbsUp, nod, shake, shrug, cheer, worry, express, turn, sit, march, stroll, stepInPlace, walk, enter, exit, walkForward, walkAway`), 4 toggle thế đứng (ngồi/trái/phải/đồ vật), 2 chế độ view.
3. **Tùy chỉnh có tác dụng thật**: trên `?nv=girl`, chọn nhóm `than` và gắn giá trị `coDau=1.30`, `dauLech=12`, `coThan=1.18`, `coChan=1.20` thông qua sự kiện `input/change` của slider; giá trị đọc lại đúng. Không ghi vào `configs/` của repo upstream.
4. **Gallery**: `tools/gallery.html` render đủ 13 người + 5 thú cưng (theo `docs/characters.png` và `list()`), ảnh đã lưu.
5. **Render video hành động thật**: chạy nguyên `examples/hyperframes/index.html` (demo gốc: bác sĩ `enter → walk → wave → explain → point → thumbsUp`, chó `wagTail → sit → bark → givePaw → jump`) bằng:
   ```cmd
   npx --yes hyperframes@0.9.52 render --fps 30 -o D:\AI-Motion-Studio-V2\evidence\character-action-preview.mp4 .
   ```
   Kết quả: **17.0 s, 1920×1080, 30 fps, H.264, 3.2 MB**, render trong 44.4 s bằng 5 worker/Chrome. `ffprobe` xác nhận `codec_name=h264`, `width=1920`, `height=1080`, `r_frame_rate=30/1`, `duration=17.000000`.
6. **Kiểm tra tự động của repo**: `sh tools/check.sh` — `cues: PASS`. Các lượt chạy gặp 3 lỗi môi trường Windows (không phải lỗi runtime): Python đọc stderr cp1252; `tools/chrome.sh` đọc `CHROME` chứ không phải `CHROME_BIN`; và `scene.py` gọi `os.path.relpath()` giữa temp trên ổ C: với repo trên ổ D: (`ValueError: path is on mount 'C:', start on mount 'D:'`). Đã thiết lập `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`, `CHROME=...`, `TMPDIR=D:\CharacterAnimationLab\tmp` và chạy lại; kết quả sẽ cập nhật khi tiến trình nền kết thúc. **Không dùng kết quả test PASS làm thay thế đánh giá hình ảnh.**

---

## 3. Bằng chứng bàn giao

| File | Nội dung |
|---|---|
| `evidence/character-builder-ui.png` | Giao diện Character Builder nguyên bản (1600×1000) |
| `evidence/character-gallery.png` | Thư viện nhân vật: 13 người + 5 thú cưng (1400×1000) |
| `evidence/character-customization.png` | Studio ở `?nv=girl`, nhóm `Tỷ lệ`, 4 slider đã đổi |
| `evidence/character-action-preview.mp4` | Video hành động thật, 17 s, 1920×1080, 30 fps |
| `evidence/character-action-contact-sheet.png` | 8 khung trích từ video mỗi 2 giây (để duyệt nhanh) |
| `evidence/studio-errors.txt`, `gallery-errors.txt`, `customize-errors.txt` | Log lỗi trang Chrome (rỗng = không có exception) |

---

## 4. Chức năng chỉ có trong tài liệu / chưa chạy trong lần này

- `tools/scene.py` biên dịch `scene.json` → composition HyperFrames (đang được `check_scene.py` chạy lại nền; chưa tự render riêng một scene có audio).
- `tools/film.py` (nối nhiều cảnh, nhạc nền, SRT, poster), `tools/script.py` (kịch bản tiếng Việt), `tools/cues.py` lip-sync, `tools/reel.py`, `tools/actions.sh`, `tools/light_audit.py`, `tools/acting_check.py`, `tools/light_side.py`.
- `sh tools/lint-examples.sh --check` trên toàn bộ examples. Riêng `hyperframes lint` của `examples/hyperframes` **đã chạy** và báo 1 lỗi (xem mục 6).
- Voice TTS `maichi` / Rhubarb lip-sync (phụ thuộc ngoài, không cài trong lần này).
- 3D sets, lighting, split-screen, presenter layout, intro/outro — có trong README/SKILL và examples, chưa tự render MP4.
- Tích hợp TaoGiongDoc, Director Studio, Shot Editor, Asset Library, Project Management, render có Cancel/Timeout — **chưa có trong upstream, sẽ xây mới ở V2**.

---

## 5. Giấy phép và nguồn gốc

| Thành phần | Giấy phép | Ghi chú |
|---|---|---|
| character-skill-build | MIT, Copyright 2026 tinhthanh | Cho phép sửa, thương mại, kèm thông báo bản quyền |
| GSAP 3.15.1 (`vendor/`) | GSAP Standard "No Charge" License (Webflow, hiệu lực 2025-04-30) | Miễn phí cho dự án thương mại; **cấm** dùng trong công cụ tạo animation trực quan không-code cạnh tranh trực tiếp với Webflow. V2 là trình dựng video có studio nhân vật — cần rà soát pháp lý trước khi phát hành công khai. Giữ nguyên header bản quyền; README upstream nói GSAP chỉ load từ CDN nhưng repo thực tế có vendored file. Studio dùng CDN 3.12.2. |
| HyperFrames 0.9.52 | Apache-2.0, Copyright 2026 HeyGen, Inc. | Dùng qua `npx`; khi vendored vào V2 phải giữ LICENSE/NOTICE và ghi rõ file sửa đổi |
| Be Vietnam Pro | SIL Open Font License 1.1 | Load từ Google Fonts; nếu đóng gói font phải kèm OFL.txt, không bán riêng font |
| Artwork/nhân vật demo | SVG do code sinh ra, nằm trong repo MIT | `docs/characters.png` tái tạo được; không có file artwork ngoài/LICENSE riêng |
| Ảnh `references/img/*.jpg`, WAV trong `examples/` | **Không rõ nguồn gốc riêng** | Không đưa vào video thương mại cho đến khi xác minh |
| FFmpeg 9.0.2 gyan.dev | Bản dựng hệ thống, chỉ dùng để probe/trích frame | Không phân phối lại trong V2 |

Không mua phần mềm, không dùng tài sản không rõ giấy phép, không chạy installer lạ. Telemetry HyperFrames đã tắt bằng `HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1`.

---

## 6. Vấn đề còn tồn tại

1. **Chưa có phê duyệt thị giác** — chặn quyết định cuối và chặn khởi tạo V2 từ repo (điều 6 & 20).
2. `hyperframes lint examples/hyperframes` báo `invalid_parent_traversal_in_asset_path` (2 đường dẫn `../../vendor/`, `../../dist/` vượt khỏi thư mục composition). Render vẫn thành công vì CLI resolve được, nhưng khi sang V2 phải **copy bundle + GSAP vào cùng thư mục composition** (cách `tools/reel.py` làm) để lint sạch.
3. Windows: `python3` là shortcut Microsoft Store (phải dùng `python` hoặc shim); `sh` chỉ có trong Git Bash; cp1252 làm `build.py`/`check_scene.py` lỗi khi chạy qua bash — cần `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`; `tools/chrome.sh` đọc biến `CHROME`, không phải `CHROME_BIN`. Sẽ ghi hết vào hướng dẫn khởi động V2.
4. Node 26.13.0 (repo CI dùng 22) vẫn render được; chưa khẳng định tương thích mọi tool.
5. Studio phụ thuộc CDN (GSAP, Google Fonts) → chưa chứng minh chạy offline; V2 nên chuyển sang `vendor/gsap-3.15.1.min.js` local.
6. Action catalog có 157 entry (người + thú cưng) nhưng chưa có metadata đầy đủ (tên tiếng Việt, duration, loop, stance đầu/cuối, prop, compatibility) — phải xây catalog V2 riêng, không tự khẳng định action dùng được với mọi vóc dáng.
7. `git status` của clone có 2 file sinh ra trong lần chạy: `examples/hyperframes/.hyperframes/` và `examples/scene-3d/_check_care.json`. Không sửa source upstream; sẽ dọn khi chuyển sang V2.

---

## 7. Module tái sử dụng / cần phát triển mới

**Tái sử dụng nguyên dạng (không viết lại):**
- `runtime/` (SVG rig, 124 action người + action thú cưng, expression, props, set 3D, camera `shot()`, `sequence()`, `conversation()`, captions, seed determinism).
- `studio/` + `studio/params.js` (Character Builder, 11 nhóm thông số, palette, undo, lưu config, export JSON/snippet).
- `tools/scene.py`, `tools/script.py`, `tools/cues.py`, `tools/build.py`, `tools/serve.py`, `tools/chrome_run.py`, `tools/reel.py`, `tools/film.py`.
- `dist/character.slim.js`, `vendor/gsap-3.15.1.min.js`, `examples/` làm template.
- HyperFrames làm render pipeline chính; FFmpeg cho H.264/AAC/SRT.

**Phát triển mới ở V2 (xem `ARCHITECTURE_PLAN.md`):**
- Character/Asset catalog data-driven kèm license + review status + compatibility.
- Action/Expression metadata tiếng Việt, preview và lọc theo profile đã kiểm tra.
- Scene Studio / Shot Editor / Timeline theo timeline giọng đọc.
- TaoGiongDoc adapter (đọc định dạng thực tế trước khi thiết kế).
- Director Context export, Director JSON import + validator nghiêm ngặt (không eval JS, không bỏ qua asset invalid).
- Project management (SQLite/JSON), backup/restore, render job có progress/log/timeout/cancel/cache.
- UI sản xuất tiếng Việt desktop-first (tận dụng Studio gốc trước).

---

## 8. Hướng dẫn khởi động (Windows, từ clone thử nghiệm)

```powershell
# 1. Studio
cd D:\CharacterAnimationLab\character-skill-build
python tools/serve.py 8300
# mở http://127.0.0.1:8300/studio/  (hoặc ?nv=girl)

# 2. Các tool .sh cần Git Bash + biến môi trường
#    - shim python3 tại D:\CharacterAnimationLab\bin trỏ tới venv riêng (đã cài Pillow, không đụng Python toàn máy)
#    - tạo venv: python -m venv D:\CharacterAnimationLab\venv
#                D:\CharacterAnimationLab\venv\Scripts\python.exe -m pip install Pillow
$env:PATH='D:\CharacterAnimationLab\bin;C:\Program Files\Git\bin;C:\Program Files\Git\usr\bin;' + $env:PATH
$env:CHROME='C:\Program Files\Google\Chrome\Application\chrome.exe'
$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'
$env:TMPDIR='D:\CharacterAnimationLab\tmp'   # cùng ổ D: với repo, tránh lỗi os.path.relpath
& 'C:\Program Files\Git\bin\bash.exe' -lc 'cd /d/CharacterAnimationLab/character-skill-build && sh tools/check.sh'

# 3. Render (từ thư mục composition)
$env:HYPERFRAMES_NO_TELEMETRY='1'; $env:DO_NOT_TRACK='1'
npx --yes hyperframes@0.9.52 render --fps 30 -o out.mp4 .
```

---

## 9. Trạng thái sẵn sàng milestone tiếp theo

- **Milestone 0:** hoàn thành về mặt kỹ thuật; **chưa đóng** vì thiếu duyệt hình ảnh của người dùng.
- **Milestone 1 (V2 Foundation):** thư mục `D:\AI-Motion-Studio-V2` và `ARCHITECTURE_PLAN.md` đã tạo. **Chưa** copy repo, chưa init Git, chưa baseline commit — đợi phê duyệt trực quan theo điều 6.
- Hành động tiếp theo của người dùng: xem 3 ảnh + video + contact sheet trong `D:\AI-Motion-Studio-V2\evidence\`. Nếu đạt, tôi sẽ khởi tạo V2 từ commit `f7f3512...` với LICENSE/provenance, Git local và baseline commit. Nếu không đạt, tôi chuyển đánh giá sang Posecraft rồi OpenBone (không tự xây engine thứ tư).

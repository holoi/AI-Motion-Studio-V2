# AI-Motion-Studio V2 — Milestone 2

Lớp Character & Asset Studio thực dụng trên nền `character-skill-build@0.81.0`. Milestone 1 import upstream đã duyệt và dựng lại toàn bộ evidence bằng V2; Milestone 2 thêm thư viện nhân vật, Builder dùng config runtime thật, catalog lấy số liệu trực tiếp từ runtime, và đưa nhân vật do người dùng tạo vào Scene JSON rồi render MP4. Dừng trước Milestone 3. Không dùng lại mã V1, không đụng vào `D:\AI-Motion-Studio`, `D:\AI-Motion-Studio-Archive` hay `D:\TaoGiongDoc\CapCapTTS`.

## Trạng thái

- Upstream: <https://github.com/tinhthanh/character-skill-build> · commit `f7f3512ea5a5b0d2e69469c90ca387e684803a1d`
- Baseline V2: `ee0c09a006e13ddb3116e7f265891639d87121a5` · handoff M1: `ef4246f`
- Runtime: `0.81.0` · 20 người (19 preset/upstream + 1 do Builder tạo), 12 thú, 124 động tác người, 16 combo
- HyperFrames CLI `0.9.52` (pin qua `npx --offline`), GSAP local `3.15.1`, FFmpeg H.264
- Offline: **Full** — 7/7 trang PASS, 0 request ngoài, 0 lỗi trang (`docs/qa/m2-offline-results.json`)
- Chưa push; chỉ có Git local

## Yêu cầu

| Thành phần | Phiên bản đã kiểm tra |
| --- | --- |
| Windows / PowerShell | môi trường hiện tại |
| Python | 3.12.10 (dùng `.venv` riêng của V2) |
| Pillow | 13.0.0 (cài trong `.venv`) |
| Node / npm | 26.13.0 / 11.20.0 |
| Git | 2.55.0.windows.5 |
| FFmpeg / ffprobe | 9.0.2-full_build |
| Google Chrome | `C:\Program Files\Google\Chrome\Application\chrome.exe` |
| HyperFrames CLI | 0.9.52 (cache npm, gọi bằng `npx --offline hyperframes@0.9.52`) |

`env-v2.bat` thiết lập `TMPDIR`/`TEMP`/`TMP` trên ổ D:, `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`, `CHROME` và PATH tới `bin/`, `.venv/Scripts/` và Git tools. Không cài gì ở mức hệ thống.

## Khởi động

Từ `cmd.exe`:

```bat
cd /d D:\AI-Motion-Studio-V2
call check-environment.bat
call start-studio.bat
```

Mặc định cổng `8300`; có thể chọn cổng khác: `call start-studio.bat 8400`.

| URL | Nội dung |
| --- | --- |
| `http://127.0.0.1:8300/v2/` | Trang chủ V2 |
| `http://127.0.0.1:8300/v2/library.html` | Character Library: tìm kiếm, lọc nhóm, thumbnail, preview, action |
| `http://127.0.0.1:8300/v2/builder.html` | Builder: chỉnh definition/config runtime thật, lưu vào thư viện |
| `http://127.0.0.1:8300/v2/catalog.html` | Asset Catalog: người/thú/action/combo/gia đình/body/contact sheet |
| `http://127.0.0.1:8300/studio/` | Character Studio gốc (Milestone 1) |
| `http://127.0.0.1:8300/tools/gallery.html` | Gallery gốc |
| `http://127.0.0.1:8300/v2/render/baseline/index.html` | Composition baseline tự chứa |
| `http://127.0.0.1:8300/v2/render/action-test/index.html` | Composition kiểm tra action M2 |
| `http://127.0.0.1:8300/v2/scenes/m2-family-scene/index.html` | Scene dùng nhân vật Builder tạo |

Dừng server: `call stop-studio.bat`.

## Cấu trúc

```text
AI-Motion-Studio-V2\
├─ runtime\, studio\, tools\, dist\, vendor\   # upstream gần như nguyên dạng
├─ examples\, configs\, references\, docs\     # kèm LICENSE/provenance
├─ characters\
│  ├─ index.js                 # upstream + import adapter V2 (sửa tối thiểu)
│  ├─ v2-adapter.js            # MỘT adapter data-driven cho mọi nhân vật V2
│  └─ v2-records.js            # record sinh ra, không viết hàm render riêng
├─ v2\
│  ├─ index.html, shell.css, shared.js        # V2 Shell thống nhất
│  ├─ library.html, builder.html, catalog.html
│  ├─ data\                    # catalog.json, body-profiles.json, character records
│  ├─ render\baseline\, render\action-test\   # composition tự chứa asset
│  └─ scenes\                  # scene JSON (M1 + M2) và composition sinh ra
├─ v2\data\characters\         # JSON người dùng + thumbs/ + trash/ (JSON filesystem)
├─ evidence\                   # MANIFEST.txt + ảnh/video nghiệm thu M0/M1/M2
├─ docs\qa\                    # log kiểm thử thật
├─ bin\, env-v2.bat, start-studio.bat, stop-studio.bat, check-environment.bat
└─ .venv\                      # venv riêng, không commit
```

Upstream README gốc được giữ tại `docs/UPSTREAM_README.md`; `CHANGELOG.md`, `SKILL.md`, `LICENSE` giữ nguyên.

## Nhân vật V2 và API

- 6 preset mới: `father`, `mother`, `young_man`, `young_woman`, `elder_man`, `elder_woman`; `boy`/`girl` gốc dùng cho trẻ em.
- 8 body preset (`chibi`, `less_chibi`, `adult`, `child`, `elder`, `slim`, `balanced`, `stocky`) tác động nhóm config thật của runtime, không scale toàn bộ nhân vật. `torsoWidth` là definition key: preset `stocky` không đổi độ rộng vai (đã ghi trong UI và `v2/data/body-profiles.json`).
- ID người dùng do server tạo `u_character_<hex>`; ID upstream/preset bị reserve, config được validate trước khi ghi, mọi ghi đều atomic.
- API: `GET /api/v2/health`, `GET|POST /api/v2/characters`, `GET|PUT|DELETE /api/v2/characters/<id>`, `POST /api/v2/characters/<id>/thumbnail|trash|restore`, `POST /api/v2/rebuild`.

Luồng nghiệm thu quan trọng: tạo trong Builder → lưu → restart server → mở lại config không đổi → dùng ID trong Scene JSON → build/render MP4. Chi tiết: `docs/qa/m2-persistence.txt`.

## Render từ V2

Luôn gọi `call env-v2.bat` trong cùng một tiến trình `cmd`, và dùng `npx.cmd --offline hyperframes@0.9.52` (không dùng `npx hyperframes` — npm có thể chọn bản 0.9.98).

```bat
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && call npx.cmd --offline hyperframes@0.9.52 render v2\render\action-test -o evidence\m2-character-action-test.mp4 --strict"
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && call npx.cmd --offline hyperframes@0.9.52 check v2\scenes\m2-family-scene"
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && call npx.cmd --offline hyperframes@0.9.52 render v2\scenes\m2-family-scene -o evidence\m2-family-scene-test.mp4 --strict"
```

Dựng lại composition từ Scene JSON (cần `env-v2.bat` để có `sh` của Git):

```bat
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && .venv\Scripts\python.exe tools\scene.py v2\scenes\m2-family-scene.json --force"
```

## Kiểm thử và evidence

```bat
.venv\Scripts\python.exe tools\v2_offline_check.py
```

Suite offline chạy từng trang trong Chrome với DNS ngoại bị chặn, ghi `docs/qa/m2-offline-results.json`; có timeout 120 s/trang và báo `PARTIAL` nếu không hoàn tất.

- `docs/qa/m2-api-verification.txt` — API V2, 3 ca từ chối, sửa lỗi thumbnail nhị phân.
- `docs/qa/m2-persistence.txt` — tạo bằng UI, restart, hash config không đổi, scene dùng ID người dùng.
- `docs/qa/m2-body-profiles-validation.txt` — 8 preset qua `validateConfig()` thật.
- `docs/qa/m2-offline-results.json` — 7/7 trang PASS, 0 request ngoài.
- `docs/qa/m2-action-lint.txt`, `m2-action-render.txt`, `m2-family-check.txt`, `m2-family-render.txt` — lint/check/render thật.
- `docs/qa/m2-baseline-regression-render.txt` — render lại baseline M1, so sánh khung giải mã.
- `evidence/MANIFEST.txt` — SHA256 mọi ảnh/video (20 entry); `docs/qa/milestone-2-verification.json` — bảng kết quả máy đọc được.
- `docs/MILESTONE_1_FINAL_REPORT.md`, `docs/MILESTONE_2_FINAL_REPORT.md` — báo cáo nghiệm thu.

Evidence M2: `m2-character-library.png`, `m2-character-builder.png`, `m2-family-gallery.png`, `m2-body-proportions.png`, `m2-action-contact-sheet.png`, `m2-character-action-test.mp4`, `m2-family-scene-test.mp4`.

Hai video M2 không có audio; `hyperframes check` ghi cảnh báo `film_silent`. Đây là composition kiểm chứng nhân vật/scene, không phải sản phẩm lồng tiếng. Việc duyệt thẩm mỹ ảnh/video vẫn thuộc người dùng.

## Patch tối thiểu so với upstream

Chỉ các mục sau khác `f7f3512`; không viết lại runtime, rig, SVG, animation, preset hay UI gốc:

1. `.gitignore` — bỏ qua `.venv/`, `tmp/`, `run/`, output scene sinh ra; cho phép `evidence/*.png`.
2. `tools/scene.py` — fallback khi `os.path.relpath()` gặp CWD/output khác ổ (C: ↔ D:).
3. `studio/index.html` — nạp GSAP local thay CDN; bỏ Google Fonts ở Milestone 2.
4. `characters/index.js` — import adapter V2; mọi định nghĩa V2 đi qua `characters/v2-adapter.js`.
5. Launcher Windows, venv riêng và `bin/python3`, `bin/start-studio.ps1`.
6. `configs/vet.json` tạo tạm thời bởi test M1 rồi gỡ bỏ; `dist/` rebuilt về trạng thái upstream trước khi M2 bake preset/user config.

Chi tiết licensing và provenance: `NOTICE.md`.

## Trạng thái offline

**Full.** GSAP, font và mọi asset render đều nạp từ local; `tools/v2_offline_check.py` xác nhận 7/7 trang với DNS ngoại bị từ chối, 0 request ngoài, 0 lỗi trang. HyperFrames chạy từ cache npm bằng `npx --offline hyperframes@0.9.52`.

## Dừng đúng phạm vi

Milestone 2 kết thúc tại bàn giao/nghiệm thu này. Chưa bắt đầu Milestone 3, chưa push, chưa chỉnh sửa các thư mục bảo toàn.

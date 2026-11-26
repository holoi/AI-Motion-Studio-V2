# Milestone 2 — Character & Asset Studio

**Ngày:** 2026-11-26  
**Trạng thái:** PASS · local commit `a1789a7` (kèm commit docs ghi hash này), chưa push  
**Nền tảng:** `character-skill-build@f7f3512ea5a5b0d2e69469c90ca387e684803a1d` · runtime `0.81.0` · HyperFrames `0.9.52` (cache offline) · GSAP local `3.15.1`

Milestone 2 hoàn thành lớp studio thực dụng trên nền Milestone 1: nhân vật do người dùng tạo bằng Builder được lưu vào thư viện, sống qua lần restart server, được dùng bằng chính ID trong Scene JSON và render thành MP4 thật. Không xây Rig Engine mới, không vẽ lại nhân vật từ hình học cơ bản, không đụng vào V1/archive/CapCapTTS. Dừng trước Milestone 3.

## 1. Phạm vi đã giao

| Thành phần | Kết quả |
| --- | --- |
| Character Library | 20 thẻ (19 trước khi thêm user), 20/20 thumbnail PNG thật, tìm kiếm, lọc nhóm, preview toàn thân/khuôn mặt, thử action đã kiểm tra, tạo/sao chép/đổi tên/lưu/mở lại/trash/restore/import/export JSON. Preset gốc không bị xoá. |
| Character Builder | Mọi điều khiển ghi vào `definition` hoặc `config` mà runtime dùng. 8 body preset qua `validateConfig()` thật. Không nút giả, không hàm render riêng cho từng nhân vật. |
| Asset Catalog | Số lấy từ `VGCharacter.list()`: 20 người, 12 thú, 124 action, 16 combo, 12 expression, 17 prop. Giải thích 12 thú runtime vs 7 thú trong ảnh Gallery cũ; tách action/combo/alias/variant. |
| Lưu trữ | JSON filesystem trong `v2/data/characters/`, ghi atomic, validate JSON, reserve ID upstream/preset, chặn path traversal và JS từ JSON. ID do server tạo `u_character_<hex>`. |
| Scene → MP4 | `v2/scenes/m2-family-scene.json` dùng `u_character_15f55ff6`; build bằng `tools/scene.py`, `check` sạch lỗi, render H.264 1920×1080. |
| Offline | 7/7 trang chạy với DNS ngoài localhost bị chặn, 0 request ngoài, 0 lỗi trang. Google Fonts đã bỏ; font hệ thống. HyperFrames chạy bằng `npx --offline hyperframes@0.9.52`. |

## 2. Thay đổi chính

- `characters/v2-adapter.js` + `characters/v2-records.js`: **một** adapter data-driven cho mọi nhân vật V2. `registerV2()` cho Builder đăng ký bản preview tạm mà không import vòng tròn.
- `tools/v2_generate_characters.py`: sinh record + `configs/<id>.json` cho 6 preset (`father`, `mother`, `young_man`, `young_woman`, `elder_man`, `elder_woman`) và mọi nhân vật người dùng; `tools/build.py` bake vào bundle.
- `tools/v2_catalog.js`: sinh `v2/data/catalog.json` từ bundle đã dựng; tự chạy sau mỗi lần rebuild.
- `tools/serve.py`: API V2 (health/list/get/create/update/thumbnail/trash/restore/delete/rebuild), atomic replace, `atomic_write_bytes()` cho PNG, validate config/ID, catalog step có try/except.
- `v2/shell.css`, `v2/shared.js`, `v2/library.html`, `v2/builder.html`, `v2/catalog.html`, `v2/index.html`: V2 Shell thống nhất, tiếng Việt, desktop-first. `mount()` lấy đúng `.rig` từ `createCharacter()`; face view dùng `khungMat()` có sẵn.
- `tools/chrome_run.py`: `--offline`, `--network-log`, `--steps` có `awaitPromise` để chờ thao tác lưu qua API.
- `tools/v2_offline_check.py`: suite offline có timeout 120 s/trang, ghi `docs/qa/m2-offline-results.json`, trả `PARTIAL` nếu không hoàn tất.
- `studio/index.html`: bỏ 2 dòng Google Fonts, dùng `system-ui`.
- `v2/render/action-test/index.html`, `v2/scenes/m2-family-scene.json`: composition nghiệm thu cuối.

## 3. Luồng nghiệm thu quan trọng nhất

1. Mở `/v2/builder.html`, chọn profile `adult`, đổi tóc/trang phục, đặt tên **Gia đình V2 · Nam trưởng thành**, bấm **Lưu vào thư viện** → `u_character_15f55ff6` kèm thumbnail PNG.
2. Dừng hẳn tiến trình `serve.py`, khởi động lại.
3. `GET /api/v2/characters/u_character_15f55ff6` → cùng tên/nhóm/version, config hash `1852522d…f4980` **không đổi** trước và sau restart.
4. `configs/u_character_15f55ff6.json` tồn tại và ID/config đã nướng vào `dist/character.slim.js`.
5. `v2/scenes/m2-family-scene/index.html` chứa `createCharacter(..., { id: "u_character_15f55ff6" }).rig` — **không** thay bằng nhân vật mặc định.
6. `hyperframes check` → 0 error; `render` → `evidence/m2-family-scene-test.mp4`, ffprobe 17.2 s / 516 khung / H.264 1920×1080.

Chi tiết: `docs/qa/m2-persistence.txt`.

## 4. Kiểm thử

| Hạng mục | Kết quả | Log |
| --- | --- | --- |
| API V2 create/get/update/thumbnail/trash/restore/delete + 3 ca từ chối | PASS | `docs/qa/m2-api-verification.txt` |
| 8 body preset qua `validateConfig()` | PASS | `docs/qa/m2-body-profiles-validation.txt` |
| Library / Builder / Catalog trong Chrome | PASS | `docs/qa/m2-offline-results.json` |
| Offline thật (DNS chặn ngoại trừ localhost), 7 trang | PASS · 0 request ngoài | `docs/qa/m2-offline-results.json` |
| HyperFrames cache pinned | PASS · `0.9.52` | `docs/qa/environment-check.txt` |
| Action test lint / render | 0 error, 0 warning · exit 0 | `docs/qa/m2-action-lint.txt`, `m2-action-render.txt` |
| Family scene `check` / render | Check passed · exit 0 | `docs/qa/m2-family-check.txt`, `m2-family-render.txt` |
| Baseline visual regression | PASS · khung 1s khớp chính xác, các khung khác delta < 0.1/255 | `docs/qa/m2-baseline-regression-render.txt` |
| Evidence M0/M1 giữ nguyên | PASS · 5 tệp đã đối chiếu hash | `docs/qa/milestone-1-verification.json` |

Action test thử `idle`, `wave`, `explain`, `nod`, `point`, `cheer`, `thumbsUp` trên `father` (trưởng thành), `boy` (trẻ em), `elder_man` (cao tuổi). Không khẳng định mọi action tương thích mọi nhân vật khi chưa kiểm tra từng cặp.

## 5. Evidence

| Tệp | Nội dung |
| --- | --- |
| `evidence/m2-character-library.png` | Thư viện sau khi có nhân vật người dùng, 20 thumbnail. |
| `evidence/m2-character-builder.png` | Builder mở lại `u_character_15f55ff6` sau restart. |
| `evidence/m2-family-gallery.png` | 8 ô gia đình V2 dựng bằng runtime. |
| `evidence/m2-body-proportions.png` | 8 body preset trên cùng định nghĩa. |
| `evidence/m2-action-contact-sheet.png` | 18 khung action của father/boy/elder_man. |
| `evidence/m2-character-action-test.mp4` | 18 s · H.264 · 1920×1080 · 540 khung. |
| `evidence/m2-family-scene-test.mp4` | 17,2 s · H.264 · 1920×1080 · 516 khung, dùng ID người dùng. |

Hash và kích thước của **mọi** tệp evidence nằm trong `evidence/MANIFEST.txt` (20 entry). Báo cáo máy đọc được: `docs/qa/milestone-2-verification.json`.

## 6. Giới hạn đã biết

- Hai video M2 không có audio; `hyperframes check` ghi 1 cảnh báo `film_silent`. Đây là composition kiểm chứng nhân vật/scene, không phải sản phẩm lồng tiếng.
- `torsoWidth` là definition key, không phải config key của runtime 0.81.0: preset `stocky` đổi `torsoScale`/`armThickness`/`legThickness` nhưng **không** đổi độ rộng vai. Đã ghi rõ trong UI và `v2/data/body-profiles.json`.
- Việc duyệt thẩm mỹ ảnh/video vẫn thuộc người dùng; nghiệm thu kỹ thuật dùng Chrome logs, ffprobe, SHA256 và frame extraction.
- Chưa push Git; chỉ commit local như yêu cầu.

## 7. Chạy lại

```
start-studio.bat
# http://127.0.0.1:8300/v2/       → tổng quan
# http://127.0.0.1:8300/v2/library.html
# http://127.0.0.1:8300/v2/builder.html
# http://127.0.0.1:8300/v2/catalog.html

python tools/v2_offline_check.py
cmd /c "call env-v2.bat && npx --offline hyperframes@0.9.52 render v2\scenes\m2-family-scene -o evidence\m2-family-scene-test.mp4 --strict"
```

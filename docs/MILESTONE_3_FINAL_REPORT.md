# Milestone 3 — Scene & Action Studio

**Ngày:** 2026-11-26  
**Trạng thái chung:** **PARTIAL** — kỹ thuật, build, render và offline PASS; thẩm mỹ/nghiệm thu người dùng vẫn chờ duyệt trực tiếp  
**Commit implementation:** `602c39d6e136385769234a23412d7293ddcd191f` (docs-only commit ghi hash này ngay sau) · **chưa push**  
**Nền tảng:** `character-skill-build@f7f3512ea5a5b0d2e69469c90ca387e684803a1d` · runtime `0.81.0` · HyperFrames `0.9.52` (`npx --offline`) · GSAP local `3.15.1` · handoff M1 `ef4246f` · implementation M2 `a1789a7` · docs M2 `fde2834`

Milestone 3 giao Scene & Action Studio: dựng phân cảnh bằng Scene JSON thật thông qua `tools/scene.py`, dùng lại toàn bộ runtime/nhân vật/action của M2, render hai video nghiệm thu ở hai tỉ lệ, và dừng trước Milestone 4. Không xây Rig Engine mới, không vẽ lại nhân vật, không đổi Skeleton, không viết lại GSAP action, không đụng vào V1/archive/upstream clone/TaoGiongDoc.

## 1. Phạm vi đã giao

| Thành phần | Kết quả |
| --- | --- |
| Scene Editor | Trang `v2/scene.html`, desktop-first 3 cột + toolbar + timeline, create/save/open/import/export, nhiều instance với ID riêng, undo/redo, properties theo đối tượng. |
| Library tabs | Nhân vật (từ catalog M2), 5 background SVG gốc + biến thể dọc, 17 prop + 10 held prop, 157 action (68 action / 58 alias / 21 variant / 10 combo), 12 mood, 16 combo. |
| Action Studio | Tìm kiếm/lọc, preview bằng runtime, đổi tốc độ 0.5–2.0 (hệ số độ dài step/thoại), stance/prop info, thêm action vào shot; `walk` preview/add, `sitDown` và `standUp` có trong Scene A đã build. |
| Expression Studio | Chọn mood, preview SVG, start/end trong shot, đổi mood giữa các turn; kiểm tra tạo scene mới với `['surprised','happy']`. |
| Timeline | 7 track: Background / Character actions / Expressions / Props / Camera / Transitions / Text; Play/Pause/Stop/seek hoạt động. `seek(5.4)` trả `true`. |
| Scene JSON | Giữ schema upstream `tools/scene.py`; validate trước build/render; không eval JS từ JSON; asset ID không hợp lệ bị từ chối, không thay bằng mặc định. |
| Project tách biệt | Scene nguồn ở `v2/scenes/<id>.json`; metadata UI/snapshot ở `v2/data/scenes/<id>.project.json`. Snapshot chèn bằng `VGCharacter.__setBakedConfigs(...)` trong composition sinh ra. |
| Render UI | Validate → Compile → Preview → Render MP4; status/progress/log/timeout 900 s/cancel/output path. Worker chạy `npx --offline hyperframes@0.9.52 render ... --fps 30 --strict`. |

## 2. Bảng trạng thái nghiệm thu (14 field)

| Field | Status | Căn cứ |
| --- | --- | --- |
| `TECHNICAL_STATUS` | **PASS** | UI tải không lỗi trang/request ngoài; builder upstream compile sạch 3 scene; API server, atomic write, validation và manifest hash hoạt động. |
| `CHARACTER_REGRESSION_STATUS` | **PASS** | Không sửa runtime/config/preset/action; M2 offline 7/7 PASS sau khi đổi catalog; nhân vật `u_character_15f55ff6` và `mother` giữ nguyên ID trong cả hai scene M3. |
| `BACKGROUND_LIBRARY_STATUS` | **PARTIAL** | 5 background hợp lệ, metadata/license/review đầy đủ, import SVG/PNG bị kiểm soát; tất cả đang `pending-visual`, chưa duyệt thẩm mỹ. |
| `PROP_LIBRARY_STATUS` | **PARTIAL** | 17 prop, 27 thumbnail, 0 missing; anchors/compatible/license/review có trong UI nhưng `interactionVerifiedCount = 0`, không tuyên bố tương tác runtime đã test. |
| `ACTION_STUDIO_STATUS` | **PASS** | 157 action phân loại rõ; search/filter/preview/speed clamp 0.5–2.0; `walk` thêm vào turn; `sitDown`/`standUp` đi qua build scene; không đổi GSAP runtime. |
| `SCENE_EDITOR_STATUS` | **PASS** | Save/open/import/export/undo/redo kiểm tra bằng Chrome steps; import test không ghi file; invalid asset bị chặn; export 2 JSON. |
| `TIMELINE_STATUS` | **PASS** | 7 track render được; Play/Pause/Stop và seek(5.4) sạch lỗi JS; iframe báo 26.96 s so với 27.6 s biên dịch do tail padding, đã ghi nhận. |
| `CAMERA_STATUS` | **PARTIAL** | A/B dùng `shot` wide/full/chest biên dịch sạch; `m3-camera-test` pan/zoom 3D build `warnings=[]`, nhưng chỉ là QA compiler, không phải video nghiệm thu. |
| `SCENE_JSON_STATUS` | **PASS** | Dùng schema/compiler `tools/scene.py`; validate trước build; index SHA256 được ghi trong `build.json`; scene A/B và camera QA đều `ok=true`. |
| `PROJECT_PERSISTENCE_STATUS` | **PASS** | Scene/project tách file; snapshot inject riêng; lưu atomic; mở lại `dirty=false`; sửa library không ghi đè snapshot scene cũ. |
| `RENDER_STATUS` | **PASS** | Hai job thành công `9adf69518e9b` và `ca434c140b32`; ffprobe đúng codec/kích thước/fps/frame; log HyperFrames có artifact validated. Job lỗi `969d69012a41` đã được sửa bằng `shell=True` và chạy lại thành công. |
| `OFFLINE_STATUS` | **PASS** | M2 7/7 + M3 4/4 trang PASS với DNS ngoài bị chặn; 0 request ngoài, 0 lỗi trang. Đây là kiểm tra kỹ thuật, không phải duyệt ảnh. |
| `VISUAL_REVIEW_STATUS` | **PARTIAL** | Tác giả không tự xem ảnh/video; chỉ dùng ffprobe/SHA256/Chrome logs/frame extraction. Bố cục, màu, chuyển động, safe area dọc và cảm xúc chờ người dùng duyệt. |
| `USER_ACCEPTANCE_STATUS` | **PARTIAL** | Đầy đủ evidence để người dùng tự duyệt, nhưng chưa có phê duyệt của người dùng. Không tự nâng lên PASS. |

## 3. Scene và video nghiệm thu

| Scene | Kích thước | Thời lượng | Build index SHA256 | Video SHA256 |
| --- | --- | --- | --- | --- |
| `m3-family-story` | 1920×1080 | 27.6 s / 828 khung @30 fps | `208fd6f57e0068a7b581709626a0d89dba79697058cb33256d92a498a9c7eb2d` | `7402C072B6C5DF0FA946F67ADDD09ACEE8A29FD0E36337752ECF26099F191F38` |
| `m3-vertical-story` | 1080×1920 | 14.4 s / 432 khung @30 fps | `438f53ffaa4d1896185abad401b7b8412328138e2ccd6aa8f4cf4c111ceb54e7` | `824C8DBBE798ABFFCF95BA7E919C96BFA8531D71D32695CB46269BEF245D1520` |
| `m3-camera-test` | 1920×1080 | 16.2 s | `d8b3369441fd740c1aca8cccea38fb1b525a4896f5d0a94a9887b9c1d7cd0c0c` | không render; QA compiler pan/zoom |

Hai MP4 đều H.264, `30/1`, không audio. Scene B dùng `yard-vertical.svg` và khung 1080×1920 gốc — **không crop từ video ngang**. Năm frame trích từ mỗi video có hash riêng biệt, chứng tỏ không phải khung tĩnh lặp lại. Log job nằm tại `v2/render/jobs/<job>.log`.

## 4. Kiểm thử chức năng đã chạy

- Save: `POST /scenes` ok, `dirty=false`.
- Add `walk` vào turn: 7 → 8 turn; undo/redo/undo: 8 → 7 → 8 → 7.
- Mở lại `m3-family-story`: 7 turn, `dirty=false`.
- Speed clamp: `0.1 → 0.5`, `9 → 2.0`, reset `1.0`.
- Expression range: scene mới có mood `['surprised','happy']`.
- Import không persist: `m3-import-test` nạp 2 turn, không ghi file.
- Export: `m3-import-test.scene.json` + `m3-import-test.project.json`.
- Render modal: đúng output và tổng `27.6s · 1920×1080 @ 30fps`.
- Invalid asset: bị chặn với `characters[0].id: unknown character asset 'not_a_real_character'`.
- Expression preview và action preview tạo SVG trong container, không lỗi trang.
- Play/Pause/Stop: `playing=true`, pause xong `playing=false`, stop đưa playhead về 0.
- Background API: SVG hợp lệ trả 201 + `pending-visual`; SVG có script bị từ chối; PNG sai signature bị từ chối; dữ liệu test đã dọn.

Chi tiết máy đọc được: `docs/qa/milestone-3-verification.json`. Offline: `docs/qa/m3-offline-results.json`; M2 giữ nguyên tại `docs/qa/m2-offline-results.json`.

## 5. Evidence bàn giao

`evidence/m3-scene-studio.png`, `evidence/m3-background-library.png`, `evidence/m3-prop-library.png`, `evidence/m3-action-studio.png`, `evidence/m3-timeline.png`, `evidence/m3-story-contact-sheet.png`, `evidence/m3-family-story.mp4`, `evidence/m3-vertical-story.mp4`, `evidence/m3-family-story.scene.json`, `evidence/m3-vertical-story.scene.json`.

Hash và kích thước của toàn bộ 30 tệp evidence nằm trong `evidence/MANIFEST.txt`. Báo cáo QA máy đọc được: `docs/qa/milestone-3-verification.json`.

## 6. Giới hạn đã biết

- Prop có metadata tương thích nhưng chưa test tương tác runtime; `interactionVerifiedCount = 0`.
- Background và prop review status vẫn là `pending-visual`; không tự đánh giá thẩm mỹ.
- Camera QA chỉ biên dịch `set.view` pan/zoom; video A/B dùng shot framing, không phải phim camera chuyển động 3D.
- Endpoint cancel render đã nối dây nhưng không được exercised trong hai job nghiệm thu thành công.
- `tools/check_scene.py` được thử có giới hạn 240 s nhưng không hoàn tất trên Windows; các tiến trình con `sh`/`serve.py`/`chrome_run.py` đã dọn; ghi `PARTIAL`, không dùng làm bằng chứng M3.
- Timeline iframe báo 26.96 s trong khi build/ffprobe 27.6 s do tail padding; không ảnh hưởng output MP4.

## 7. Chạy lại và ranh giới

```
start-studio.bat
# http://127.0.0.1:8300/v2/scene.html
# http://127.0.0.1:8300/v2/scenes/m3-family-story/index.html
# http://127.0.0.1:8300/v2/scenes/m3-vertical-story/index.html

python tools/v2_offline_check.py
python tools/m3_offline_check.py
cmd /c "call env-v2.bat && python tools\v2_scene_build.py v2\scenes\m3-family-story.json --project v2\data\scenes\m3-family-story.project.json -o v2\scenes\m3-family-story"
```

Milestone 3 kết thúc tại đây. Chưa bắt đầu Milestone 4 (Director Studio/TTS cao cấp), chưa thêm API trả phí, chưa push Git. Việc chấm điểm thẩm mỹ và nghiệm thu cuối cùng vẫn thuộc người dùng.

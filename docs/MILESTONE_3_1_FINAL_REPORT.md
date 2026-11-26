# Milestone 3.1 — Scene Quality & Usability Hotfix

**Ngày:** 2026-11-26  
**Trạng thái chung:** **PARTIAL** — kỹ thuật/build/render/offline PASS; thẩm mỹ và nghiệm thu người dùng vẫn chờ duyệt trực tiếp  
**Commit implementation:** `5fd934584f25f319f1a78efb3d3128f4dffdd9b4` (docs-only commit ghi hash này ngay sau) · **chưa push**  
**Nền tảng M3:** implementation `602c39d6e136385769234a23412d7293ddcd191f` · docs `b729de5daa6f77c016642db370f9fb70e9df1d90` · upstream `character-skill-build@f7f3512ea5a5b0d2e69469c90ca387e684803a1d` · runtime `0.81.0` · HyperFrames `0.9.52` (`npx --offline`) · GSAP local `3.15.1`

Milestone 3.1 là hotfix trên Scene & Action Studio của Milestone 3: preview khớp MP4 ở hai tỉ lệ gốc, timeline dùng đúng thời lượng biên dịch, subtitle có safe area riêng theo canvas, luật story/tư thế/đạo cụ không thay thế âm thầm, UI desktop ổn định ở 1366×768 và 1920×1080, render/cancel/offline được xiết chặt. Milestone 3 gốc và evidence M0/M1/M2/M3 được giữ nguyên; chỉ thêm scene, composition, MP4, evidence và QA mới mang tiền tố `m3-1-`. Dừng trước Milestone 4.

## 1. Phạm vi hotfix đã giao

| Nhóm | Kết quả |
| --- | --- |
| P0 · Preview | Khung preview giữ nguyên 1920×1080 / 1080×1920 rồi `scale` theo chế độ `fit`; không crop. Tỷ lệ đo được `1.777778` (16:9) và `0.562500` (9:16), `cropFree=true` ở cả bốn cấu hình desktop. |
| P0 · Thời lượng | Nguồn đúng là `timings.json.duration` / `build.json.duration` / `data-duration` của composition: `29.8s` và `14.4s`. `tl.duration()` thô của GSAP (`29.23s` / `13.85s`) chỉ còn là giá trị debug; nhãn timeline hiển thị `5.4 / 29.8s` và `5.4 / 14.4s`. |
| P0 · Subtitle | Layout riêng theo canvas. Ngang: `bottomPercent=4`, `fontSize=44`, `widthPercent=70`, `cameraFill=0.66`, `cameraCenterY=0.45`, margin `60/80/48/80`. Dọc: `topPercent=72`, `fontSize=52`, `widthPercent=88`, `cameraFill=0.58`, `cameraCenterY=0.38`, margin `96/48/180/48`. `captions=false` được xử lý mà không chèn khung phụ. |
| P0 · Rule validation | `build` và `validate` đều `ok=true`, `problems=[]`, `warnings=[]`, `storyWarnings=[]` cho cả hai scene. Story cuối: con `showItem` + `drink`; mẹ không uống; không có `standUp` cuối. ID/asset/stance/prop sai bị từ chối, không đổi thành mặc định. |
| P1 · Tương tác runtime | Bằng chứng tạm thời `m3-1-prop-check`: `walk → sit → stand → showItem → drink` với `seat`, `itemR`, `x`, `itemOpacity` đo trực tiếp từ runtime. Scene giao không bị sửa bởi phép thử này. |
| P1 · Vị trí/lớp/scale | Người lớn/trẻ phân biệt bằng config runtime V2 hiện có (`mother`, `u_character_15f55ff6`); bàn/ghế và prop đặt theo Scene JSON; không đổi preset, geometry, skeleton hay SVG gốc. |
| P1 · Camera | Wide/full/chest biên dịch sạch ở cả khung ngang và dọc; `shot` được giữ trong Scene JSON; không render lại geometry/camera của M3. |
| P1 · UI desktop | 1366×768 và 1920×1080: timeline nằm sát đáy viewport (`y+h = 768/1080`), hai panel cuộn độc lập (`overflow-y:auto`). Action search `157 → 2`, 13 nhóm, 5 kind; trạng thái selected có 3–5 block timeline. Nhãn tiếng Việt giữ nguyên; bỏ nhãn Milestone khỏi UI chính; debug chuyển vào Advanced; sửa wording thành “hệ số nhân độ dài step/thoại”. |
| P2 · Bối cảnh | Dùng lại `living-room.svg`, `yard-vertical.svg` và các background có sẵn; chỉ chỉnh placement/layer/scale trong Scene JSON/project. Không import asset ngoài. |
| An toàn | Chặn shell injection, path escape, output trội ra `v2/output/`, static traversal và SVG có script; 15 ca thù địch bị từ chối, không file/phụ lưu nào được tạo. Cancel dùng đúng PID của job và dọn cả cây tiến trình. |
| Offline | 9/9 trang PASS, 0 request ngoài, 0 lỗi trang. Compile/render lại với proxy ngoại vô hiệu vẫn cho `29.8s`/`14.4s`, HyperFrames `0.9.52`, job `06aa36edd558` → `1080×1920`, `14.400000s`, `432` khung. |

## 2. Bảng trạng thái nghiệm thu

| Field | Status | Căn cứ |
| --- | --- | --- |
| `TECHNICAL_STATUS` | **PASS** | Build/validate sạch, preview/render khớp, API/UI/offline chạy không lỗi trang; Python compile và JS `node --check` PASS. |
| `PREVIEW_RENDER_MATCH_STATUS` | **PASS** | 10 cặp frame cùng timestamp, PSNR trung bình `37.7508–41.474445` dB; cả hai mốc `5.4s` đều ≥ `39.025302` dB. |
| `DURATION_STATUS` | **PASS** | `29.8s`/`14.4s` lấy từ nguồn biên dịch, dùng cho timeline và nhãn; raw GSAP chỉ debug. |
| `CAPTION_LAYOUT_STATUS` | **PASS** | Safe area và font tách riêng theo orientation; disabled caption không tạo phần tử thừa. |
| `STORY_RULE_STATUS` | **PASS** | `storyWarnings=[]`; mẹ không uống, con uống chén do con mang; không silent substitution. |
| `RUNTIME_INTERACTION_STATUS` | **PASS** | Năm trạng thái đo được trong composition tạm; xem mục 5. Đây là bằng chứng kỹ thuật, không phải duyệt cảm xúc. |
| `SCENE_EDITOR_STATUS` | **PASS** | Search/groups/selected state/labels/timeline fixed/panel scroll kiểm tra ở 4 cấu hình; Xem `docs/qa/m3-1-ui-metrics.json`. |
| `CAMERA_FRAMING_STATUS` | **PASS** | `wide`/`full`/`chest` biên dịch sạch cho 16:9 và 9:16; phần thẩm mỹ vẫn nằm ở `VISUAL_REVIEW_STATUS`. |
| `SCENE_JSON_STATUS` | **PASS** | Schema/compiler upstream giữ nguyên; index SHA256 được ghi trong `build.json`; hai Scene JSON mới được giao. |
| `PROJECT_PERSISTENCE_STATUS` | **PASS** | Scene tách khỏi project UI/snapshot; ID character giữ nguyên; M3 projects không bị ghi đè. |
| `RENDER_STATUS` | **PASS** | Job `f2e3c9dd7074` và `4cc67bcd5e9a` `done`; ffprobe đúng H.264/30 fps/số khung/thời lượng; MP4 có SHA256 riêng. |
| `CANCEL_STATUS` | **PASS** | Job `0308f217a9f8`: `cancelled`, `cancelKill.killed=true`, 0 PID còn lại, 0 file output. |
| `SECURITY_STATUS` | **PASS** | 15/15 ca thù địch bị từ chối (`400`/`404`), `sideEffects=[]`. |
| `OFFLINE_STATUS` | **PASS** | M3.1 9/9 trang, M2/M3 result files cũ giữ nguyên; proxy vô hiệu + Chrome DNS block; 0 request ngoài. |
| `CHECK_SCENE_STATUS` | **PARTIAL** | `tools/check_scene.py` dừng ở lỗi Windows `FileNotFoundError` khi gọi `sh tools/chrome.sh` từ upstream `tools/scene.py`. Không sửa upstream; log tại `docs/qa/m3-1-check-scene.txt`. |
| `HOST_NETWORK_ISOLATION_STATUS` | **PARTIAL** | Không có quyền admin để sửa firewall host; dùng process-scoped invalid proxy + Chrome DNS block. Không tuyên bố cô lập mạng cấp OS. |
| `VISUAL_REVIEW_STATUS` | **PARTIAL** | Ảnh UI/contact sheet được xem để kiểm bố cục kỹ thuật; màu sắc, chuyển động, cảm xúc, safe area thẩm mỹ và chất lượng cuối vẫn chờ người dùng duyệt. |
| `USER_ACCEPTANCE_STATUS` | **PARTIAL** | Evidence đầy đủ để người dùng tự duyệt; chưa có phê duyệt của người dùng. Không tự nâng lên PASS. |

**Tổng thể:** **PARTIAL**. Tổng kỹ thuật: **PASS**.

## 3. Scene và video nghiệm thu M3.1

| Scene | Kích thước | Thời lượng / khung | Build index SHA256 | MP4 SHA256 |
| --- | --- | --- | --- | --- |
| `m3-1-family-story` | 1920×1080 | `29.800000s` / 894 @30 fps | `51af206495225d4b0be21ccd548c1c9d006059a0ee003a8af648db2fa61e0947` | `D5AB0DB04F606A503DDEF5DEA80C559654216A5D34F3A9794977074DC9185B86` |
| `m3-1-vertical-story` | 1080×1920 | `14.400000s` / 432 @30 fps | `a8be865c8d68dc458960ee8f892ca04e7741d577a25cbb989666f10ebc963b1d` | `A7DD5F3942C9940028551B3B96144BD5BC170BD04F8C53211522941DDBD2D448` |

Cả hai là H.264, `30/1`, không audio. Job render giao `f2e3c9dd7074` (182.21 s) và `4cc67bcd5e9a` (71.52 s), đều `done`; log tại `v2/render/jobs/<job>.log`. MP4 được copy sang `evidence/` với hash trùng file nguồn. Scene JSON M3 (`m3-family-story`, `m3-vertical-story`) và MP4 M3 không bị thay thế.

## 4. Preview khớp MP4

So sánh frame preview kích thước thật với frame giải mã từ MP4 tại cùng timestamp. PSNR là thước đo kỹ thuật, không phải điểm thẩm mỹ.

| Scene | Timestamps (s) | PSNR trung bình (dB) | Tại 5.4s (dB) |
| --- | --- | --- | --- |
| `m3-1-family-story` | 5.4, 8.2, 13.5, 20.7, 27.2 | `37.7508 – 40.639894` | `39.025302` |
| `m3-1-vertical-story` | 5.4, 7.2, 9.7, 11.8, 13.8 | `39.715699 – 41.474445` | `40.263699` |

Chi tiết 10 cặp: `docs/qa/m3-1-preview-render-comparison.json`; sheet trực quan: `evidence/m3-1-preview-render-comparison.png`.

## 5. Bằng chứng tương tác runtime

Composition tạm `m3-1-prop-check` (không nằm trong evidence giao) được instrument để đọc trạng thái rig tại thời điểm hoàn tất từng hành động.

| Hành động | Thời điểm (s) | `seat` | `itemR` | `x` | `itemOpacity` |
| --- | --- | --- | --- | --- | --- |
| `walk` | 6.9 | `0` | `0` | `160` | `0` |
| `sit` | 7.85 | `0.997952` | `0` | `160` | `0` |
| `stand` | 8.55 | `0.002048` | `0` | `160` | `0` |
| `showItem` | 9.4 | `0` | `1` | `160` | `1` |
| `drink` | 11.2 | `0` | `1` | `160` | `1` |

`holds = {L:false, R:true}`. Chi tiết: `docs/qa/m3-1-runtime-interaction.json`; sheet: `evidence/m3-1-prop-interaction-sheet.png`.

## 6. UI desktop và timeline

| Cấu hình | Timeline dưới cùng | Aspect preview | Nhãn thời gian | Search action | Panel |
| --- | --- | --- | --- | --- | --- |
| family · 1366×768 | `768/768` | `1.777778` | `5.4 / 29.8s` | `157 → 2` | `auto`/`auto` |
| family · 1920×1080 | `1080/1080` | `1.777778` | `5.4 / 29.8s` | `157 → 2` | `auto`/`auto` |
| vertical · 1366×768 | `768/768` | `0.562500` | `5.4 / 14.4s` | `157 → 2` | `auto`/`auto` |
| vertical · 1920×1080 | `1080/1080` | `0.562500` | `5.4 / 14.4s` | `157 → 2` | `auto`/`auto` |

`seek(5.4)` trả đúng playhead/time `5.4`; selected giữ 5 block ở family và 3 block ở vertical; action list có 13 nhóm/5 kind. Số liệu đầy đủ: `docs/qa/m3-1-ui-metrics.json`. Ảnh: `evidence/m3-1-scene-studio.png`, `evidence/m3-1-scene-studio-1366.png`, `evidence/m3-1-vertical-preview.png`, `evidence/m3-1-vertical-preview-1366.png`.

## 7. An toàn, cancel, offline

- **Security:** `docs/qa/m3-1-render-security.json` — 15 ca gồm `../`, output tuyệt đối, shell meta, `$(...)`, scene-id escape, static traversal, SVG `<script>`; tất cả `400`/`404`, `sideEffects=[]`. Path render chỉ chấp nhận `v2/output/<name>.mp4`; static path được chuẩn hoá và giới hạn trong root.
- **Cancel:** `docs/qa/m3-1-render-cancel.json` — job `0308f217a9f8`, PID gốc `33196`, cây gồm `cmd` + `node`; sau cancel `status=cancelled`, `cancelKill.killed=true`, `remainingPids=[]`, `outputExists=false`. Không kill theo tên tiến trình.
- **Offline pages:** `docs/qa/m3-1-offline-results.json` — 9/9 PASS (`v2-home`, library, builder, catalog, studio, Scene Studio, hai composition M3.1, composition M3 regression), external requests `[]`, page errors rỗng. M2/M3 result files cũ không bị ghi đè.
- **Offline render:** `docs/qa/m3-1-offline-render.json` — server chạy với `HTTP_PROXY/HTTPS_PROXY/ALL_PROXY=http://127.0.0.1:9`, `NO_PROXY=127.0.0.1,localhost`; build vẫn `ok=true`, HyperFrames `0.9.52`, job `06aa36edd558` `done`, probe `14.400000s`, `1080×1920`, 432 khung. File render lại có hash khác MP4 giao nhưng cùng thông số kỹ thuật; không thay thế evidence giao. Đây là kiểm tra kỹ thuật dưới proxy/cô lập DNS của trình duyệt, **không** phải cô lập firewall toàn hệ thống.

## 8. Evidence bàn giao

`evidence/m3-1-scene-studio.png`, `evidence/m3-1-scene-studio-1366.png`, `evidence/m3-1-vertical-preview.png`, `evidence/m3-1-vertical-preview-1366.png`, `evidence/m3-1-preview-render-comparison.png`, `evidence/m3-1-prop-interaction-sheet.png`, `evidence/m3-1-story-contact-sheet.png`, `evidence/m3-1-family-story.mp4`, `evidence/m3-1-vertical-story.mp4`, `evidence/m3-1-family-story.scene.json`, `evidence/m3-1-vertical-story.scene.json`.

`evidence/MANIFEST.txt` hiện có **41 entry**: 30 entry M0/M1/M2/M3 giữ nguyên hash + 11 entry M3.1 mới. Báo cáo máy đọc được: `docs/qa/milestone-3-1-verification.json`. Các file chi tiết `docs/qa/m3-1-*.json`/`.txt` được commit cùng docs.

## 9. Giới hạn đã biết

- Thẩm mỹ và nghiệm thu người dùng: chờ duyệt trực tiếp; không tự nâng `VISUAL_REVIEW_STATUS` hay `USER_ACCEPTANCE_STATUS` lên PASS.
- `tools/check_scene.py` trên Windows: upstream `tools/scene.py` gọi `sh tools/chrome.sh` nên self-test dừng với `FileNotFoundError [WinError 2]`; ghi **PARTIAL**, bounded investigation, không sửa upstream, không dùng làm bằng chứng M3.1.
- Không có quyền admin để áp firewall host; offline là process-scoped proxy denial + Chrome DNS block.
- `tl.duration()` thô vẫn khác thời lượng giao (`29.23s`/`13.85s`) do tail padding; chỉ để debug, không ảnh hưởng MP4 hay timeline UI.
- MP4 render lại trong bài offline có hash khác bản delivered; hai bản cùng thông số kỹ thuật, bản delivered là evidence cuối.

## 10. Chạy lại và ranh giới

```bat
start-studio.bat
REM http://127.0.0.1:8300/v2/scene.html?scene=m3-1-family-story
REM http://127.0.0.1:8300/v2/scenes/m3-1-family-story/index.html
REM http://127.0.0.1:8300/v2/scenes/m3-1-vertical-story/index.html

.venv\Scripts\python.exe tools\v2_offline_check.py
.venv\Scripts\python.exe tools\m3_offline_check.py
.venv\Scripts\python.exe tools\m3_1_offline_check.py
cmd /c "call env-v2.bat && .venv\Scripts\python.exe tools\v2_scene_build.py v2\scenes\m3-1-family-story.json --project v2\data\scenes\m3-1-family-story.project.json -o v2\scenes\m3-1-family-story"
```

Milestone 3.1 kết thúc tại bàn giao này. Chưa bắt đầu Milestone 4, chưa thêm API trả phí, chưa push Git, chưa đụng vào V1/archive/upstream clone/TaoGiongDoc. Việc chấm điểm thẩm mỹ và nghiệm thu cuối cùng vẫn thuộc người dùng.

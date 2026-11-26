# AI-MOTION-Studio V2 — Kế hoạch kiến trúc (đề xuất)

Trạng thái: **kế hoạch, chưa khởi tạo code**. Chỉ triển khai sau khi người dùng duyệt ảnh/video ở `evidence/` và phê duyệt nền tảng.

## 1. Nguyên tắc cố định

- Quality First · Reuse Existing Technology · Visual Acceptance Before Expansion.
- Data-driven Characters · **No New Animation Engine** · No Paid AI API Required.
- Runtime gốc `character-skill-build@0.81.0` (commit `f7f3512...`) được giữ nguyên; V2 là lớp sản xuất video bao quanh nó.
- Một render pipeline chính: **HyperFrames 0.9.52** (Apache-2.0). Không trộn Remotion/Puppeteer/Playwright. Không trộn Posecraft/OpenBone khi chưa có bằng chứng tích hợp an toàn.
- Không đụng `D:\AI-Motion-Studio`, `D:\AI-Motion-Studio-Archive`, `D:\TaoGiongDoc\CapCapTTS`, dữ liệu người dùng.

## 2. Sơ đồ luồng

```
Kịch bản / Audio / SRT / Timeline(JSON từ TaoGiongDoc)
                  │
                  ▼
        [Project + Timeline Store]  ──► Director Context Export
                  │                          │ (gửi tay cho ChatGPT Web)
                  │                          ▼
                  │                   Director JSON (Import)
                  │                          │
                  │                          ▼
                  │              [Director Validator]  ← Catalog / Compatibility rules
                  │                          │
                  ▼                          ▼
        Asset Library (characters, outfits, hair, expressions,
        actions, backgrounds, props, camera, transitions, effects)
                  │
                  ▼
        Scene Studio / Shot Editor  ──► scene.json (schema của tools/scene.py)
                  │
                  ▼
        tools/scene.py → composition HyperFrames (self-contained)
                  │
                  ▼
        Render Engine (HyperFrames + FFmpeg) → MP4 H.264/AAC + SRT + poster
                  │
                  ▼
        Render job: progress · log · timeout · cancel · per-shot cache
```

Timeline lời đọc từ TaoGiongDoc là **nguồn thời gian chính**. Duration hội thoại được override bằng thời gian bên ngoài; animation/camera đi theo timeline, không kéo audio theo animation.

## 3. Cấu trúc thư mục V2 (sau phê duyệt)

```
D:\AI-Motion-Studio-V2\
  LICENSE                         # giữ nguyên MIT + copyright upstream
  NOTICE.md                       # provenance: repo, commit, GSAP, HyperFrames, font
  README.md                       # hướng dẫn Windows
  upstream\                       # repo đã chọn, Git history bảo toàn (không push)
  apps\
    studio\                       # Character Studio (từ studio/ gốc + phần mở rộng)
    scene\                        # Scene Studio / Shot Editor / Timeline
    director\                     # Director Context + Import/Validate
    media\                        # audio, SRT, timeline adapter
    render\                       # render job manager
  catalog\
    characters\  actions\  expressions\  outfits\
    backgrounds\ props\  cameras\  transitions\
    schema\      examples\
  core\
    project\                      # create/open/save/copy/import/export/backup
    compatibility\                # rules, không tự khẳng định mọi action cho mọi vóc dáng
    timeline\                     # đếm giây, mapping shot ↔ audio
  data\                           # SQLite/JSON project + asset state (draft/approved)
  compositions\                   # mỗi shot: index.html + local gsap + character.slim.js
  output\                         # MP4, SRT, poster, render log
  tools\                          # giữ tools gốc + adapter/wrapper V2
  docs\
  evidence\                       # 5 file bằng chứng Milestone 0
  V2_FOUNDATION_REPORT.md
  ARCHITECTURE_PLAN.md
```

## 4. Module: tái dùng hay mới

| Module | Nguồn | Hành động |
|---|---|---|
| Character Runtime | `runtime/*.js`, `dist/character.slim.js` | Giữ nguyên; chỉ đóng gói, không sửa rig |
| Character Studio | `studio/index.html`, `params.js` | Giữ giao diện + config; thêm create/copy/rename/preset/archive/import/export quanh nó |
| Action Library | `references/actions.md`, `tools/action-catalog.json` | Đọc metadata gốc, sinh catalog V2 có tên tiếng Việt, duration, loop, stance, prop, compatibility, preview |
| Expression Library | `express()`, `mood` | Chỉ catalog runtime hỗ trợ; combine với action khi tương thích |
| Asset Library | Mới | Schema chung: id, name, type, thumbnail, version, compatibility, source, license, review(draft/approved) |
| Scene Studio | `tools/scene.py` + `examples/scene*/scene.json` | Mở rộng UI dựng shot; vẫn biên dịch bằng scene.py gốc |
| Timeline / Shot Editor | Mới | Sửa từng shot, export/import 1 shot, render lại có cache; không đổi shot khác |
| Director Studio | Mới | Export Context + Import JSON + validate; **không eval JS**, lỗi rõ ràng |
| TaoGiongDoc adapter | Mới (sau khi đọc format thực tế) | Nhập script/WAV/MP3/SRT/Timeline JSON; không tạo TTS/whisper mới |
| Render Engine | `hyperframes@0.9.52` + FFmpeg | Job queue, progress, cancel, timeout, log; MP4 H.264/AAC, 30 fps, 4 định dạng khung hình; single-frame render để so preview ↔ MP4 |
| Project Management | Mới (tham khảo ý tưởng cũ) | SQLite/JSON; backup/restore; không copy DB cũ máy móc; bảo toàn dữ liệu người dùng |

## 5. Quyết định kỹ thuật đã chốt

- **Không viết lại UI ngay**: dùng Studio gốc làm Character Studio, bọc thêm quản lý preset/project.
- **Không tự build animation engine**: mọi chuyển động đi qua `VGCharacter.sequence()` / `conversation()` / `shot()`.
- **Composition tự chứa**: copy `character.slim.js` + `gsap.min.js` vào thư mục shot (tránh lint error `invalid_parent_traversal_in_asset_path` của example gốc).
- **Seed cố định** (`VGCharacter.seed(n)`) trong mọi composition để preview và MP4 giống nhau.
- **Offline**: thay CDN bằng file GSAP local và font đóng gói kèm OFL.txt.
- **Không dùng API trả phí**: ChatGPT Web thủ công; Director JSON là dữ liệu thuần.
- **Giấy phép**: NOTICE.md liệt kê MIT (upstream), GSAP Standard No-Charge, Apache-2.0 (HyperFrames), OFL-1.1 (Be Vietnam Pro); rà soát risk "visual builder cạnh tranh Webflow" trước khi phát hành công khai.

## 6. Milestone (không bắt buộc xong cùng lúc)

| M | Nội dung | Điều kiện thoát |
|---|---|---|
| 0 | Upstream evaluation | Người dùng duyệt 3 ảnh + video + contact sheet |
| 1 | V2 Foundation | Copy repo đã chọn, Git local + baseline commit, chạy Studio/Render trong V2 |
| 2 | Character & Asset Studio | CRUD nhân vật, preset, catalog có license/review status |
| 3 | Scene & Action Studio | Scene/prop/camera/expression/action preview theo profile |
| 4 | Director Workflow | TaoGiongDoc adapter, Director Context/JSON, Shot Editor |
| 5 | Production Acceptance | Video kể chuyện 30 s, sau đó 2–3 phút; so frame preview ↔ MP4 |

## 7. Chưa làm trong lần này

Không khởi tạo Git V2, không copy repo vào V2, không sửa artwork/runtime gốc, không làm hàng trăm asset, không triển khai Director Studio đầy đủ, không đánh giá Posecraft/OpenBone (chỉ khi primary bị từ chối).

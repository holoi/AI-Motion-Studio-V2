# RECOVERY-02 — Character Library / Character Builder Action Preview

- **Date**: 2026-12-04
- **Workspace**: `D:\AI-Motion-Studio-V2`
- **Branch/HEAD**: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`

## Git status (trước/sau RECOVERY-02)

- Trước: dirty working tree như RECOVERY-01 (10 tracked modified + nhiều untracked). Không có thay đổi RECOVERY-02.
- Sau: thêm thay đổi code RECOVERY-02 trong `v2/shared.js` (1 file, +7/-1). Evidence mới trong `docs/qa/recovery-02-character-preview/`.
- Không reset/clean/restore/checkout ghi đè/commit/push.

## Phạm vi đã kiểm tra

| Khu vực | File/Route | Preview container | Action handler | Runtime | Trạng thái ban đầu | Trạng thái sau |
|---|---|---|---|---|---|---|
| Thư viện nhân vật | `v2/library.html` (`/v2/library.html`) | `#preview` via `shared.mount/mountAnimalRecord/mountAnthropomorphicRecord` | `$('#actions').onclick` → `play(rig,a)` từ `v2/shared.js` | `runtime/index.js` `sequence()` + GSAP | **FAIL** (timeline không play) | **PARTIAL** (motion verified, cần user visual review) |
| Character Builder | `v2/builder.html` (`/v2/builder.html`) | `#preview` via `shared.mount/mountPet/createAnthropomorphic` | `$('#actions').onclick` → `play(rig,a)` | `runtime/index.js` `sequence()` + GSAP | **FAIL** (timeline không play) | **PARTIAL** (motion verified, cần user visual review) |
| Scene Studio regression | `v2/scene.html` (`/v2/scene.html`) | `#actionPreview` via `mount/sequence` local | `previewAction()` local | `runtime/index.js` `sequence()` + GSAP | PASS sau RECOVERY-01 | **PASS** (regression smoke) |

## Root cause đã xác nhận

- `v2/shared.js` `export function play(rig, actionId)` tạo timeline qua `sequence(rig, [[actionId, 1.6]], { gap: 0 })` rồi **return timeline nhưng không gọi `.play()`**. `sequence()` tạo GSAP timeline paused (`runtime/index.js`), nên timeline tồn tại nhưng không chạy.
- `v2/library.html` và `v2/builder.html` đều gọi `play(rig, a)` và bỏ qua return value; vì vậy bấm "Xem trước" action không tạo chuyển động.
- Bằng chứng trước fix: probe cho thấy `hasTl:false` trên `_previewTl` và SVG transform signatures không đổi theo mẫu lấy mẫu (library-pose/builder-pose probe, `docs/qa/recovery-02-character-preview/library-pose.steps.json` / `builder-pose.steps.json`).

## Thay đổi đã thực hiện

| File | Thay đổi | Lý do |
|---|---|---|
| `v2/shared.js` | `play()` kill preview timeline cũ trên `rig._previewTl`, tạo timeline mới, gọi `tl.play()`, lưu `rig._previewTl`, return tl | Khôi phục action preview thật trong Character Library/Builder; tránh chồng timeline |

Patch RECOVERY-02-only: `docs/qa/recovery-02-character-preview/recovery-02-source-diff.patch`.

## Kiểm thử và bằng chứng hình ảnh/chuyển động

### Phương pháp xác minh chuyển động
- Không chỉ dùng `timeline.time()`. Mỗi action capture screenshot 0/25/50/75/100% và lấy SVG transform signature (`outerHTML length + selected [transform] attrs`) tại các mốc. Hash/size screenshot khác nhau giữa mốc; transform signature thay đổi.
- Browser console/network logs thu thập: `browser-console.errors.txt`, `browser-network.json`.

### Character Library (`/v2/library.html`)
- **Characters tested**: default/selected card (previewId default), switch test tới `surgeon`.
- **Actions tested**: `wave`, `nod`; action switch `wave -> nod`; character switch then `wave`.
- **Wave**: hasTl true, paused false, time ~0.794, dur 2.25; SVG signatures thay đổi 0/25/50/75/100; screenshots `library-wave-0..100.png` có hash khác nhau.
- **Nod**: hasTl true, paused false, time ~0.678, dur 1.4; signatures thay đổi; screenshots `library-nod-0..100.png` khác nhau.
- **Action switch**: wave t=0.646 -> nod t=0.255, hasTl true. PASS.
- **Character switch**: debug xác nhận surgeon + wave hasTl true, time 1.449. Script đầu có timing race (click trước khi async mount xong) cho hasTl false; không kết luận là product bug, nhưng ghi nhận. **PARTIAL**.

### Character Builder (`/v2/builder.html`)
- **Character tested**: default builder character (human).
- **Actions tested**: `wave`, `nod`; action switch `wave -> nod`.
- **Wave**: hasTl true, paused false, time ~0.684, dur 2.25; SVG signatures thay đổi; screenshots `builder-wave-0..100.png` khác nhau.
- **Nod**: hasTl true, paused false, time ~0.617, dur 1.4; signatures thay đổi; screenshots `builder-nod-0..100.png` khác nhau.
- **Action switch**: wave t=0.163 -> nod t=0.102. PASS.
- **Type/profile switch automation**: script không tìm thấy `typeSelect/type` id; preview wave vẫn chạy sau bước đó. Chưa có bằng chứng chuyển type/profile đầy đủ. **PARTIAL**.
- **Không lưu đè nhân vật người dùng**: chỉ thao tác preview/runtime trên trang; không bấm Save.

### Scene Studio regression (`/v2/scene.html`)
- wave/nod/thumbsUp preview chạy, time tiến; Pause giữ time. PASS. Evidence `scene-studio-regression.steps.json`, `screenshots/scene-regression-*.png`.

## Bảng test

| Test | Library | Builder | Scene |
|---|---|---|---|
| Trang tải | PASS | PASS | PASS |
| Hiển thị nhân vật | PASS | PASS | PASS (existing) |
| Hiển thị action catalog/buttons | PASS | PASS | PASS |
| Preview wave | PASS (motion verified) | PASS (motion verified) | PASS |
| Preview nod | PASS (motion verified) | PASS (motion verified) | PASS |
| Preview thumbsUp | NOT RUN | NOT RUN | PASS |
| Play/Pause/Restart | N/A UI | N/A UI | PASS |
| Chuyển action | PASS | PASS | PASS |
| Chuyển nhân vật | PARTIAL (timing-sensitive automation; debug PASS) | PARTIAL (type-switch script inconclusive) | N/A in this smoke |
| Console/network errors mới | PASS (no errors captured) | PASS | PASS |
| Tạo/chỉnh sửa nhân vật vẫn hoạt động | NOT RUN | NOT RUN (no save) | N/A |

## Vấn đề còn tồn tại

- Character Library/Builder chưa có UI Play/Pause/Restart riêng (không phải yêu cầu bắt buộc nếu chưa có; prompt cho phép kiểm tra nếu có).
- Character switch ở Library có thể cần wait lâu hơn sau async mount trong automation; user nên xác nhận trực quan.
- Builder type/profile switch chưa được verify đầy đủ bằng automation đúng selector.
- `visual_motion_confirmed` là bằng chứng programmatic+screenshots; **USER_ACCEPTANCE_PENDING**.
- M5.12/M5.13/M5.14 trạng thái không thay đổi.

## Danh sách file nên gửi ChatGPT đánh giá

- `docs/qa/recovery-02-character-preview/RECOVERY_02_REPORT.md`
- `docs/qa/recovery-02-character-preview/preview-status.json`
- `docs/qa/recovery-02-character-preview/browser-console.errors.txt`
- `docs/qa/recovery-02-character-preview/browser-network.json`
- `docs/qa/recovery-02-character-preview/character-library.steps.json`
- `docs/qa/recovery-02-character-preview/character-builder.steps.json`
- `docs/qa/recovery-02-character-preview/scene-studio-regression.steps.json`
- `docs/qa/recovery-02-character-preview/screenshots/library-wave-0.png`..`100.png`
- `docs/qa/recovery-02-character-preview/screenshots/library-nod-0.png`..`100.png`
- `docs/qa/recovery-02-character-preview/screenshots/builder-wave-0.png`..`100.png`
- `docs/qa/recovery-02-character-preview/screenshots/builder-nod-0.png`..`100.png`
- `docs/qa/recovery-02-character-preview/recovery-02-source-diff.patch`
- `docs/PROJECT_STATUS.md`

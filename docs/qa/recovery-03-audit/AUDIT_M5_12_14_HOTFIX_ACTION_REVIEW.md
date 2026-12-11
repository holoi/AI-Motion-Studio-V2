# AUDIT — M5.12 / M5.13 / M5.14 / HOTFIX-RECOVERY / ACTION REVIEW 7 ITEMS

- **Date**: 2026-12-04
- **Workspace**: `D:\AI-Motion-Studio-V2`
- **Branch/HEAD**: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- **Git status**: dirty pre-existing (10 tracked modified + nhiều untracked); no reset/clean/restore/checkout overwrite/commit/push. Server 8392 do QA tạo đã stop.

## A. Tổng quan

| Hạng mục | Technical | Motion/Functional | Visual | Kết luận |
|---|---|---|---|---|
| M5.12 Exact 60 FPS Motion Probe | PASS (sampling/validator trên evidence hiện có) | PARTIAL | PENDING_USER | PARTIAL |
| M5.13 Contact Signal Validation | PASS (validator chạy) | PARTIAL (tolerance-sensitive) | PENDING_USER | PARTIAL |
| M5.14 Contact Validator Correctness | PARTIAL (validator chạy, all runs stable=False) | PARTIAL/UNSTABLE | PENDING_USER | PARTIAL |
| HOTFIX/RECOVERY | PARTIAL | PARTIAL | PENDING_USER | PARTIAL |
| Action Review (7 items) | PARTIAL (sau fix nhỏ) | PARTIAL | PENDING_USER | PARTIAL |

## B. Chi tiết hạng mục

### M5.12 — Exact 60 FPS Motion Probe
- **Evidence đọc**: `docs/M5_12_CURRENT_STATE.md`, `docs/M5_12_MOTION_PROBE_VALIDATION.md`, `docs/qa/m5-12/runtime-motion-probe.json`, `runtime-motion-metrics.json`, `contact-metrics.json`, `sampling-validation.json`, `preview.html`, `key-poses.html`, tools `m512_probe_runner.py`, `m512_validate_probe.py`, `m512_preview_capture.py`.
- **Kiểm tra đã chạy**: `python -m py_compile tools/m512_*.py` (exit 0, RECOVERY-01); `python tools/m512_validate_probe.py` (exit 0, RECOVERY-01); JSON parse OK. Không rerun full probe.
- **Kết luận**: `SAMPLING_STATUS=PASS` (theo validator/evidence hiện có), `TECHNICAL_STATUS=PARTIAL`, `CONTACT_STATUS=PARTIAL`, `MOTION_QUALITY_STATUS=UNVERIFIED`, `VISUAL_REVIEW_STATUS=PENDING_USER`, `USER_ACCEPTANCE_STATUS=PENDING_USER`. Fallback paths `walk_short/walk_cross_side` vẫn cần visual/motion review; không claim M5.12 complete.

### M5.13 — Contact Signal Validation
- **Evidence đọc**: `docs/M5_13_CURRENT_STATE.md`, `docs/M5_13_CONTACT_SIGNAL_VALIDATION.md`, `docs/qa/m5-13/*`, `tools/m513_validate_probe.py`.
- **Kiểm tra đã chạy**: `py_compile` exit 0, `python tools/m513_validate_probe.py` exit 0 (RECOVERY-01).
- **Kết luận**: `CONTACT_SIGNAL_STATUS=PARTIAL` (tolerance-sensitive, QA-only). Phân loại contact/airborne/penetrating/uncertain, persistence, per-foot metrics, double/single/flight cần được xem trong evidence hiện có; không đổi runtime gait. `VISUAL_REVIEW_STATUS=PENDING_USER`, `USER_ACCEPTANCE_STATUS=PENDING_USER`.

### M5.14 — Contact Validator Correctness
- **Evidence đọc**: `docs/M5_14_CURRENT_STATE.md`, `docs/M5_14_CONTACT_SIGNAL_VALIDATION.md`, `docs/qa/m5-14/contact-validator-correction.json`, `tools/m514_validate_contact.py`.
- **Kiểm tra đã chạy**: `py_compile` exit 0, `python tools/m514_validate_contact.py` exit 0 (RECOVERY-01).
- **Kết quả**: correction JSON có 6 runs `walk_right/left/idle/turn_idle/short/cross_side`, tất cả `sensitivity.stable=False` với tolerance 0.5/1.0/1.5px. Validator có per-foot classification, hysteresis, heel/mid/toe anchors, net+cumulative drift, interval-based duration/ratio (theo code/RECOVERY-01).
- **Kết luận**: `TECHNICAL_STATUS=PARTIAL`, `CONTACT_SIGNAL_STATUS=PARTIAL/UNSTABLE`, `MOTION_QUALITY_STATUS=UNVERIFIED`, `VISUAL_REVIEW_STATUS=PENDING_USER`, `USER_ACCEPTANCE_STATUS=PENDING_USER`. Không COMPLETE.

### HOTFIX / RECOVERY
| Item | Bug | Root cause | Source changed | Patch in source | Test/Evidence | Regression | Current |
|---|---|---|---|---|---|---|---|
| RECOVERY-01 Scene action preview | Action preview không chạy trong Scene Studio | `v2/scene.html` thiếu GSAP; `runtime/index.js sequence()` cần global `gsap` | `v2/scene.html` | Yes | Browser: wave/nod/thumbsUp play/pause/restart, errors trước fix `gsap is not defined` | Scene regression pass RECOVERY-02 | PARTIAL |
| RECOVERY-02 Library/Builder preview | Action preview không chạy trong Character Library/Builder | `v2/shared.js play()` trả timeline paused, không `.play()`; library/builder bỏ qua return | `v2/shared.js` | Yes | Browser: library/builder wave/nod SVG transform đổi + screenshots hash khác; scene regression pass | Scene pass | PARTIAL |
| AUDIT-7 expr preview | Biểu cảm preview không chạy trong Scene Expressions tab | `previewExpression()` trong `v2/scene.html` gọi `sequence()` nhưng không `.play()`/không track timeline | `v2/scene.html` | Yes | Browser after fix: happy/sad/angry/surprised hasTl true, time advancing | Cần user visual | PARTIAL |

## C. Action Review — 7 mục ưu tiên cao

### Ngữ cảnh UI thực tế
- Scene Studio `/v2/scene.html`: tab **Hành động** (`data-tab="actions"`) có action preview buttons; tab **Biểu cảm** (`data-tab="expressions"`) có expression preview buttons.
- Bằng chứng audit: `docs/qa/recovery-03-audit/audit-7.steps.json`, `audit-7.errors.txt`, `expr-fix.steps.json`, screenshots.

### Bảng kết quả

| Action | UI click | Catalog | Runtime API | Transform/channel changed | Visual evidence | Kết quả |
|---|---|---|---|---|---|---|
| neutral | NOT FOUND (no button in Expressions tab) | NOT IN `scene-library.json` expressions (12 items, no neutral). `rig-svg.js` EXPRESSIONS has no `neutral`; `rig-anthro.js` has `neutral` in expressions list. | N/A in human expressions catalog | N/A | `expr-neutral-afterfix-*.png` (no click) | **NOT_IMPLEMENTED/MISSING_IN_UI** (human scene expressions) |
| happy | PASS (clicked) | Present (`scene-library.json` expressions) | `previewExpression` -> `sequence(rig,[['express','happy',1.2]])` | Timeline plays after fix (hasTl true, paused false, time ~0.35) | `expr-happy-afterfix-400/1200.png` | **PARTIAL** (technical play verified; user visual confirm pending) |
| sad | PASS | Present | `express sad` | hasTl true, time ~0.366 | `expr-sad-afterfix-400/1200.png` | **PARTIAL** |
| angry | PASS | Present | `express angry` | hasTl true, time ~0.367 | `expr-angry-afterfix-400/1200.png` | **PARTIAL** |
| surprised | PASS | Present | `express surprised` | hasTl true, time ~0.349 | `expr-surprised-afterfix-400/1200.png` | **PARTIAL** |
| speak | PASS (Actions tab) | Present as action button | `previewAction` -> `sequence()` played | hasTl true, paused false, time ~0.401, status "Đang phát: speak" | `action-speak-400/1200.png` | **PARTIAL** (technical play verified; mouth/channel visual confirm pending) |
| point | PASS (Actions tab) | Present as action button | `previewAction` -> `sequence()` played | hasTl true, paused false, time ~0.336, status "Đang phát: point" | `action-point-400/1200.png` | **PARTIAL** (technical play verified; arm/gesture visual confirm pending) |

### Trả lời trực tiếp

**Tại sao người dùng chọn các mục này trong Review nhưng không thấy nhân vật hoạt động?**

1. **happy/sad/angry/surprised (Expressions tab, Scene Studio)**: có button trong tab Biểu cảm, nhưng `previewExpression()` trong `v2/scene.html` chỉ gọi `sequence(rig, [['express', id, 1.2]], {gap:0}); rig.render();` rồi kết thúc — **không gọi `.play()`**, không lưu timeline, không có điều khiển. Timeline GSAP mặc định paused nên nhân vật đứng yên. Đây là root cause đã xác nhận và đã sửa nhỏ trong audit này.
2. **neutral**: không có nút `neutral` trong danh sách expressions của `v2/data/scene-library.json` (12 biểu cảm, không có neutral). `runtime/rig-svg.js` `EXPRESSIONS` cũng không định nghĩa `neutral`; `rig-anthro.js` có `neutral` trong list nhưng không phải cùng path UI. Người dùng không thể chọn neutral trong tab Biểu cảm hiện tại — đây là gap catalog/UI/semantics, không phải bug timeline.
3. **speak/point (Actions tab)**: trước RECOVERY-01 bị ảnh hưởng bởi thiếu GSAP trong `scene.html`; sau RECOVERY-01 và fix previewAction play, audit xác nhận speak/point có timeline chạy thật (time tiến, paused false). Nếu user vẫn thấy không hoạt động trên build cũ/không reload, nguyên nhân là chưa có fix GSAP/play. Với code hiện tại, technical play PASS; vẫn cần user xác nhận trực quan cử động miệng/tay.
4. **Nhầm loại hành vi**: expressions là facial/channel preset qua `express(...)`; speak/point là action/gesture qua `sequence(...)`. Nếu UI dispatch sai kênh (ví dụ dùng expression handler cho action) sẽ không ra chuyển động đúng. Audit hiện tại thấy speak/point nằm ở Actions tab và dùng `previewAction` đúng kênh.

## D. Git và bảo toàn dữ liệu

- Branch: `master`. HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`.
- Modified tracked: `characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, `docs/M5_CHATGPT_WEB_HANDOFF.md`, `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `runtime/rig-svg.js`, `tools/serve.py`, `v2/scene.html`, `v2/shared.js`, `v2/storage.html`.
- Files added (untracked): docs/evidence RECOVERY/AUDIT, temp `tools/_tmp_*`, QA fixtures/data.
- Protected/not touched destructively: user data, models, caches, evidence cũ, dist không rebuild.
- Diff summary: RECOVERY-01/02/AUDIT-7 gồm scene/shared fixes + docs/evidence. `v2/shared.js` +7/-1; `v2/scene.html` có thêm GSAP + action/expr preview controls/play.
- Tests: `py_compile` m512-m514/m512 scripts exit 0; `m512/m513/m514_validate_probe.py` exit 0; browser audits exit 0.
- Evidence: `docs/qa/recovery-01/*`, `docs/qa/recovery-02-character-preview/*`, `docs/qa/recovery-03-audit/*`.
- QA server: 8392 started/stopped by QA; final stop confirmed.

## E. Việc tiếp theo (blocker nhỏ nhất có bằng chứng)

1. **User visual review** cho Scene Expressions preview (happy/sad/angry/surprised), speak/point, Character Library/Builder previews.
2. **Neutral semantics/UI**: xác nhận mong muốn user - thêm `neutral` vào expressions catalog + mapping `express/reset` rõ ràng, hoặc expose reset state; không tự bịa implementation.
3. **M5.14 UNSTABLE**: giữ trạng thái PARTIAL/UNSTABLE; cần quyết định tolerance/acceptance policy, không sửa gait.
4. **Full regression**: Character Builder save/edit, render, voice flow, full browser QA - chưa chạy.

# CHATGPT HANDOFF — AI-Motion-Studio V2 Audit Package

- **Date**: 2026-12-04
- **Workspace**: `D:\AI-Motion-Studio-V2`
- **Branch/HEAD**: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- **Purpose**: Gói bàn giao độc lập cho ChatGPT đánh giá M5.12, M5.13, M5.14, HOTFIX/RECOVERY và Action Review 7 mục. Đây là gói tổng hợp bằng chứng, không phải phát triển tính năng.

## A. Tổng quan trạng thái

| Hạng mục | Technical | Functional | Visual | User acceptance | Kết luận |
|---|---|---|---|---|---|
| M5.12 Exact 60 FPS Motion Probe | PASS trên evidence hiện có (sampling/validator) | PARTIAL | PENDING_USER | PENDING_USER | **PARTIAL** |
| M5.13 Contact Signal Validation | PASS (validator compile/run) | PARTIAL (tolerance-sensitive) | PENDING_USER | PENDING_USER | **PARTIAL** |
| M5.14 Contact Validator Correctness | PARTIAL (validator compile/run; all runs `sensitivity.stable=False`) | PARTIAL/UNSTABLE | PENDING_USER | PENDING_USER | **PARTIAL / UNSTABLE** |
| HOTFIX/RECOVERY | PARTIAL (root causes xác định, fixes nhỏ đã áp dụng) | PARTIAL (browser technical verified) | PENDING_USER | PENDING_USER | **PARTIAL** |
| Action Review 7 items | PARTIAL (sau fix nhỏ) | PARTIAL (timeline play verified; semantics/UI gaps remain) | PENDING_USER | PENDING_USER | **PARTIAL** |

**Không có hạng mục nào được đánh Visual PASS hoặc User Acceptance PASS.**

## B. Root cause và thay đổi

| # | Vấn đề | Root cause | File/Function | Đã xác định | Đã sửa source | Đã test | Đã xác nhận trực quan | User nghiệm thu |
|---|---|---|---|---|---|---|---|---|
| 1 | Scene action preview không chạy (RECOVERY-01) | `v2/scene.html` thiếu `<script src="../vendor/gsap-3.15.1.min.js">`; `runtime/index.js sequence()` gọi global `gsap` | `v2/scene.html` head; `runtime/index.js:473 sequence` | Có | Có | Có (browser, exit 0) | Technical: timeline/time tiến; user chưa | PENDING |
| 2 | Library/Builder action preview không chạy (RECOVERY-02) | `v2/shared.js play()` tạo paused timeline nhưng không `.play()`; library/builder bỏ qua return | `v2/shared.js:play`, callers `v2/library.html`, `v2/builder.html` | Có | Có | Có (browser, SVG transform thay đổi, screenshot hash khác) | Technical/programmatic; user chưa | PENDING |
| 3 | Expressions preview happy/sad/angry/surprised không chạy trong Scene tab Biểu cảm (AUDIT-7) | `previewExpression()` trong `v2/scene.html` gọi `sequence()` nhưng không `.play()`/không track timeline | `v2/scene.html:previewExpression`, `renderLeft` | Có | Có (fix nhỏ) | Có (after fix hasTl true, time tiến) | Technical; user chưa | PENDING |
| 4 | `neutral` không hoạt động trong Review | `neutral` không có trong `v2/data/scene-library.json` expressions (12 items, không có neutral). `runtime/rig-svg.js` EXPRESSIONS không định nghĩa `neutral`. `runtime/rig-anthro.js` có `neutral` trong list nhưng khác runtime path. | `v2/data/scene-library.json`, `runtime/rig-svg.js`, `runtime/rig-anthro.js` | Có | Không (gap semantics/UI; cần quyết định) | Có (UI check: not-found) | NOT VERIFIED | PENDING |
| 5 | M5.14 contact signal unstable | Validator chạy được nhưng kết quả nhạy tolerance; all runs `sensitivity.stable=False` (0.5/1.0/1.5px) | `tools/m514_validate_contact.py`, `docs/qa/m5-14/contact-validator-correction.json` | Có | Không sửa gait (đúng scope QA-only) | Có (validator exit 0) | PENDING | PENDING |

## C. Action Review — 7 mục

Ngữ cảnh kiểm tra: Scene Studio `/v2/scene.html`, tab **Biểu cảm** (`expressionsPanel`, `preview-expr`) và tab **Hành động** (`actionsPanel`, `preview-action`). Server QA-owned port 8392, Chrome headless.

| Action | Loại | UI hiển thị | Catalog/data | Runtime hỗ trợ | API/handler | Timeline/channel thay đổi | Bằng chứng | Trạng thái |
|---|---|---|---|---|---|---|---|---|
| neutral | Expression/reset candidate | **Không** có button trong tab Biểu cảm | Không có trong `scene-library.json` expressions; `rig-svg.js` EXPRESSIONS không có `neutral` | `rig-anthro.js` có `neutral` trong list; human `rig-svg` không có | N/A trong UI hiện tại | N/A | `expr-fix.steps.json`: `neutral` click `not-found` | **NOT_IMPLEMENTED/MISSING_IN_UI** |
| happy | Facial expression | Có | Có (`scene-library.json`) | Có (`express` trong rig) | `previewExpression -> sequence(rig,[['express','happy',1.2]])` sau fix `.play()` | `hasTl:true, paused:false, time~0.35` | `expr-happy-afterfix-400/1200.png`, `expr-fix.steps.json` | **PARTIAL** |
| sad | Facial expression | Có | Có | Có | `express sad` | `hasTl:true, time~0.366` | `expr-sad-afterfix-400/1200.png` | **PARTIAL** |
| angry | Facial expression | Có | Có | Có | `express angry` | `hasTl:true, time~0.367` | `expr-angry-afterfix-400/1200.png` | **PARTIAL** |
| surprised | Facial expression | Có | Có | Có | `express surprised` | `hasTl:true, time~0.349` | `expr-surprised-afterfix-400/1200.png` | **PARTIAL** |
| speak | Action/speech-gesture channel | Có (tab Hành động) | Có | Có (action in rig) | `previewAction -> sequence(...).play()` | `hasTl:true, paused:false, time~0.401, status Đang phát: speak` | `action-speak-400/1200.png`, `audit-7.steps.json` | **PARTIAL** |
| point | Gesture/skeletal action | Có (tab Hành động) | Có | Có | `previewAction -> sequence(...).play()` | `hasTl:true, paused:false, time~0.336, status Đang phát: point` | `action-point-400/1200.png`, `audit-7.steps.json` | **PARTIAL** |

**Phân biệt `neutral`**: trong Scene Review hiện tại, neutral không phải button expression có sẵn. Với human rig (`runtime/rig-svg.js`), không có `neutral` trong `EXPRESSIONS`; "neutral" nên được hiểu là trạng thái nghỉ/reset nếu được triển khai, nhưng hiện chưa có UI/catalog mapping rõ ràng trong Scene expressions. Không suy rộng từ `rig-anthro.js`.

**Trả lời trực tiếp**: người dùng không thấy 7 mục hoạt động vì: (1) `neutral` thiếu trong UI/catalog human expressions; (2) `happy/sad/angry/surprised` bị bug `previewExpression()` không `.play()` timeline (đã sửa nhỏ); (3) `speak/point` bị ảnh hưởng bởi GSAP missing/play bug trước RECOVERY-01, hiện technical play đã xác nhận nhưng cần user visual confirm.

## D. M5.12–M5.14

### M5.12 — Exact 60 FPS Motion Probe
- **Đạt**: evidence tồn tại và parse OK (`docs/qa/m5-12/runtime-motion-probe.json`, `runtime-motion-metrics.json`, `contact-metrics.json`, `sampling-validation.json`, `preview.html`, `key-poses.html`). `python tools/m512_validate_probe.py` exit 0 (RECOVERY-01). Không rerun full probe.
- **Chưa đạt/đang chờ**: motion quality, contact stability, visual review, user acceptance. Fallback paths `walk_short`, `walk_cross_side` cần review.
- **Kết luận**: `SAMPLING_STATUS=PASS` (theo evidence/validator), overall **PARTIAL**.

### M5.13 — Contact Signal Validation
- **Đạt**: `py_compile` exit 0; `python tools/m513_validate_probe.py` exit 0. Có evidence `docs/qa/m5-13/*`.
- **Chưa đạt**: contact signal tolerance-sensitive; không chứng minh motion quality tốt. QA-only, không sửa gait.
- **Kết luận**: **PARTIAL**.

### M5.14 — Contact Validator Correctness
- **Đạt**: `tools/m514_validate_contact.py` compile/run exit 0; tạo `docs/qa/m5-14/contact-validator-correction.json`. Validator có per-foot classification, hysteresis, heel/mid/toe anchors, net+cumulative drift, interval-based duration/ratio.
- **Chưa đạt**: tất cả 6 runs `sensitivity.stable=False` với tolerance 0.5/1.0/1.5px (`walk_right/left/idle/turn_idle/short/cross_side`). Không phải stable baseline.
- **Kết luận**: **PARTIAL/UNSTABLE**. Validator chạy thành công ≠ contact signal chính xác ≠ motion quality tốt.

## E. Git và thay đổi source

- **Branch**: `master`
- **HEAD**: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- **Tracked modified**: `characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, `docs/M5_CHATGPT_WEB_HANDOFF.md`, `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `runtime/rig-svg.js`, `tools/serve.py`, `v2/scene.html`, `v2/shared.js`, `v2/storage.html`.
- **Untracked liên quan**: `docs/M5_12_CURRENT_STATE.md`, `docs/M5_12_MOTION_PROBE_VALIDATION.md`, `docs/M5_13_CURRENT_STATE.md`, `docs/M5_13_CONTACT_SIGNAL_VALIDATION.md`, `docs/M5_14_CURRENT_STATE.md`, `docs/M5_14_CONTACT_SIGNAL_VALIDATION.md`, `docs/PROJECT_STATUS.md`, `docs/qa/m5-12-recovery/*`, `docs/qa/m5-12/*`, `docs/qa/m5-13/*`, `docs/qa/m5-14/*`, `docs/qa/recovery-01/*`, `docs/qa/recovery-02-character-preview/*`, `docs/qa/recovery-03-audit/*`, HOTFIX docs, temp `tools/_tmp_*`.
- **Source files thực sự sửa trong HOTFIX/RECOVERY/AUDIT-7**: `v2/scene.html` (GSAP include, action preview play/pause/restart, expression preview play), `v2/shared.js` (play() calls `.play()` and tracks `_previewTl`). Patch: `docs/qa/recovery-03-audit/hotfix-recovery-source.patch`.
- **Diff summary**: `v2/scene.html +140/-9` approx, `v2/shared.js +7/-1` (RECOVERY/AUDIT patch). Full working tree còn nhiều thay đổi milestone trước.
- **Test commands / exit codes**:
  - `python -m py_compile tools/m514_validate_contact.py tools/m513_validate_probe.py tools/m512_validate_probe.py tools/m512_probe_runner.py tools/m512_preview_capture.py` → 0
  - `python tools/m512_validate_probe.py` → 0
  - `python tools/m513_validate_probe.py` → 0
  - `python tools/m514_validate_contact.py` → 0
  - Browser audit scripts (chrome_run) → 0 (scene action review, library/builder preview, 7-item audit)

## F. Việc còn tồn đọng (ưu tiên)

1. **P1 - User visual acceptance**: xác nhận trực quan happy/sad/angry/surprised/speak/point trong Scene Review; xác nhận Library/Builder action preview; xác nhận M5.12 motion quality.
2. **P1 - Neutral semantics**: quyết định `neutral` là reset state hay expression; thêm catalog/UI/runtime mapping rõ ràng cho human rig nếu cần. Hiện NOT_IMPLEMENTED/MISSING_IN_UI.
3. **P1 - M5.14 stability**: contact signal UNSTABLE across tolerances; cần policy acceptance/tolerance hoặc cải tiến signal - không sửa gait để làm đẹp số.
4. **P2 - Regression**: builder save/edit full flow, render small scene, voice flow, full browser QA.
5. **P2 - Build alignment**: xác minh `tools/build.py`/dist khi chạm runtime/source build chain; hiện `shared.js`/`scene.html` là web source, không rebuild dist.

## G. Evidence index (trong ZIP / hoặc đường dẫn gốc)

Xem `MANIFEST.json` trong ZIP. Các evidence lớn còn ở đường dẫn gốc được liệt kê trong manifest với `included_in_zip=false`.

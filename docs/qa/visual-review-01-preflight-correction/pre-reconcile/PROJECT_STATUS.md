# PROJECT STATUS — Single Source of Truth

**Workspace**: `D:\AI-Motion-Studio-V2`  
**Branch/HEAD**: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`  
**Last updated**: 2026-12-04 (VISUAL REVIEW 01)

## A. Trạng thái chức năng

| Thành phần | Trạng thái | Evidence | Ghi chú |
|---|---|---|---|
| Project Startup | **PARTIAL** | `docs/qa/recovery-01/RECOVERY_01_REPORT.md` | Không tái hiện lỗi startup server do user báo cáo trên port test sở hữu dự án. `python tools/serve.py` serve `/v2/` HTTP 200; assets/API chính trả 200; `run/preflight.json` PASS. Cần log/lệnh/port lỗi gốc từ user. |
| Studio UI `/v2/` | **PARTIAL** | browser checks on 8392, `docs/qa/recovery-01/action-review.*` | `/v2/` và `/v2/scene.html` load. Chưa verify toàn bộ flows. |
| M5.12 | **PARTIAL** | `docs/M5_12_CURRENT_STATE.md`, `docs/M5_12_MOTION_PROBE_VALIDATION.md`, `docs/qa/m5-12/*` | Evidence bảo toàn; `m512_validate_probe.py` exit 0. Không rerun full probe. Visual review/user acceptance PENDING. |
| M5.13 | **PARTIAL** | `docs/M5_13_CURRENT_STATE.md`, `docs/M5_13_CONTACT_SIGNAL_VALIDATION.md`, `docs/qa/m5-13/*` | `m513_validate_probe.py` compile/run exit 0. Contact signal tolerance-sensitive; không đổi runtime gait. |
| M5.14 | **PARTIAL** | `docs/M5_14_CURRENT_STATE.md`, `docs/M5_14_CONTACT_SIGNAL_VALIDATION.md`, `docs/qa/m5-14/contact-validator-correction.json` | `m514_validate_contact.py` compile/run exit 0. Tất cả runs `stable=False` theo tolerance sensitivity 0.5/1.0/1.5px; không phải stable baseline; không COMPLETE. |
| Character Builder | **PARTIAL** | docs/qa/recovery-02-character-preview/* | RECOVERY-02: action preview motion verified (wave/nod, SVG transform + screenshots) sau fix shared.play(); tạo/chỉnh sửa/lưu chưa full regression; visual/user acceptance PENDING. |
| Action Catalog | **PASS (data/load)** | `tools/action-catalog.json`, scene action tab | Scene action tab hiển thị 157 actions. |
| Character Action Review/Preview | **PARTIAL** | `docs/qa/recovery-01/action-review.*`, `char-switch.*`, `debug-wave.*` | Root cause fix: thêm GSAP vào `v2/scene.html`. Preview animation thật chạy; Play/Pause/Restart PASS cho wave; nod/thumbsUp chạy. Không fallback idle. Character switch có evidence nhưng automation có hạn chế script; cần user visual review. |
| Animation Runtime | **PARTIAL** | RECOVERY-01/02 browser evidence | Sequence/play hoạt động trong scene action preview sau fix GSAP; shared.play() giờ play timeline thật cho library/builder. Chưa full regression. |
| Preview/Render | **UNVERIFIED** | — | Chưa chạy render regression trong RECOVERY-01. |
| Voice Backend | **UNVERIFIED** | `run/preflight.json` | Preflight PASS; không verify full voice flow trong RECOVERY-01. |

## B. RECOVERY-01 changes

| File | Thay đổi | Trạng thái |
|---|---|---|
| `v2/scene.html` | Thêm GSAP script; fix previewAction: play timeline thật, Play/Pause/Restart controls, no idle fallback, clear error/status, stop old timeline on rerender; expose preview controls on `window.__m3/__scene` | **APPLIED, BROWSER VERIFIED PARTIAL** |
| `docs/qa/m5-1-browser-qa.json` | Khôi phục từ HEAD sau bị ghi đè bởi m5_browser_qa 8396 | **RESTORED** |
| `docs/qa/screenshots/m5-1/*` | Khôi phục từ HEAD; bản 8396 copy vào `docs/qa/recovery-01/overwritten-m5-1/screenshots/` | **RESTORED/PRESERVED** |

## C. M5.12 / M5.13 / M5.14

| Milestone | Technical | Visual/User | Ghi chú |
|---|---|---|---|
| M5.12 | **PARTIAL** | **PENDING** | Sampling/validator evidence giữ nguyên; không rerun full probe. |
| M5.13 | **PARTIAL** | **PENDING** | Validator compile/run exit 0; tolerance-sensitive. |
| M5.14 | **PARTIAL/UNSTABLE** | **PENDING** | Validator compile/run exit 0; all runs `stable=False` in correction JSON; không đổi runtime gait. |

## D. Git status (2026-12-04)

- Branch: `master`
- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Modified tracked: `characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, `docs/M5_CHATGPT_WEB_HANDOFF.md`, `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `runtime/rig-svg.js`, `tools/serve.py`, `v2/scene.html`, `v2/storage.html`
- Untracked: M5.9-M5.14/HOTFIX/maintenance/QA/recovery docs & evidence, `docs/PROJECT_STATUS.md`, `docs/qa/recovery-01/*`, temp `tools/_tmp_*`, QA fixtures/data.
- No `git reset --hard`, no `git clean`, no destructive `git restore/checkout`, no commit, no push.

## E. Blockers

1. User-reported startup failure not reproduced with original log/command/port.
2. Character Action Review needs user visual confirmation; char-switch automation limited.
3. M5.14 contact signal unstable across tolerances.
4. M5.12/M5.13 visual review and user acceptance pending.
5. Full Studio regression/browser QA not completed.

## F. RECOVERY-02 (2026-12-04)

| Khu vực | Trạng thái | Evidence |
|---|---|---|
| Character Library action preview (/v2/library.html) | **PARTIAL** | docs/qa/recovery-02-character-preview/ |
| Character Builder action preview (/v2/builder.html) | **PARTIAL** | docs/qa/recovery-02-character-preview/ |
| Scene Studio regression (/v2/scene.html) | **PASS (smoke)** | docs/qa/recovery-02-character-preview/scene-studio-regression.steps.json |

- **Root cause**: 2/shared.js play() returned paused GSAP timeline without .play(); library/builder ignored return value. Fixed to kill old _previewTl, play new timeline, store it.
- **Visual motion evidence**: SVG transform signatures changed over 0/25/50/75/100% and screenshots differ by hash for library wave/nod and builder wave/nod. User visual acceptance still PENDING.
- **No change** to M5.12/M5.13/M5.14 conclusions.

## G. RECOVERY-03 / AUDIT M5.12-M5.14 / ACTION REVIEW 7 ITEMS (2026-12-04)

| Hạng mục | Technical | Motion/Functional | Visual | Kết luận |
|---|---|---|---|---|
| M5.12 | PASS (sampling/validator evidence) | PARTIAL | PENDING_USER | PARTIAL |
| M5.13 | PASS (validator chạy) | PARTIAL (tolerance-sensitive) | PENDING_USER | PARTIAL |
| M5.14 | PARTIAL (validator chạy, all runs stable=False) | PARTIAL/UNSTABLE | PENDING_USER | PARTIAL |
| HOTFIX/RECOVERY | PARTIAL | PARTIAL | PENDING_USER | PARTIAL |
| Action Review 7 items | PARTIAL (sau fix nhỏ) | PARTIAL | PENDING_USER | PARTIAL |

- **7-item root cause**: 
eutral không có trong scene-library.json expressions và 
ig-svg.js EXPRESSIONS (gap catalog/UI/semantics). happy/sad/angry/surprised có button nhưng previewExpression() trong 2/scene.html không .play() timeline - đã sửa nhỏ, sau fix timeline chạy (time tiến). speak/point ở Actions tab chạy sau RECOVERY-01; audit xác nhận hasTl true, paused false, time tiến.
- **Evidence**: docs/qa/recovery-03-audit/AUDIT_M5_12_14_HOTFIX_ACTION_REVIEW.md, udit-7.steps.json, expr-fix.steps.json, screenshots.


## H. RECOVERY-04 ? EVIDENCE VERIFICATION & DOC RECONCILIATION (2026-12-04)

| H?ng m?c | Technical | Motion/Functional | Visual | User acceptance | K?t lu?n |
|---|---|---|---|---|---|
| M5.12 | PASS (sampling grid; endpoint supplemental caveat) | PARTIAL | PENDING_USER | PENDING_USER | **PARTIAL** |
| M5.13 | PASS (validator ran; read-only recheck) | PARTIAL (tolerance-sensitive) | PENDING_USER | PENDING_USER | **PARTIAL** |
| M5.14 | PARTIAL (implemented, runs; all runs stable=False) | PARTIAL/UNSTABLE | PENDING_USER | PENDING_USER | **PARTIAL/UNSTABLE** |
| speak/point | PARTIAL (timeline runs, SVG/px change on seek+playback) | PARTIAL | PENDING_USER | PENDING_USER | **PARTIAL** |
| happy/sad/angry/surprised | PARTIAL (previewExpression play fix) | PARTIAL | PENDING_USER | PENDING_USER | **PARTIAL** |
| neutral | NOT_IMPLEMENTED/MISSING_IN_UI | N/A | N/A | PENDING_USER | **NOT_IMPLEMENTED/MISSING_IN_UI** |

- **speak/point**: RECOVERY-04 browser recheck confirms timeline exists/runs and SVG state/screenshots change (26 elements speak, 24 point). RECOVERY-03 had identical 400/1200 screenshot hashes - anomaly recorded, cause NOT VERIFIED. No Visual/User PASS.
- **M5.14**: Read-only source audit confirms per-foot classification, hysteresis, geometric heel/mid/toe proxies, net+cumulative drift, interval-based support metrics. Raw JSON confirms all 6 runs `sensitivity.stable=False` (0.5/1.0/1.5px). Not COMPLETE.
- **Docs**: Fixed 3 control chars in PROJECT_STATUS corrupting paths; reconciled M5.14 docs; originals in `docs/qa/recovery-04-evidence-verification/pre-reconcile/`.
- **Evidence**: `docs/qa/recovery-04-evidence-verification/` (EVIDENCE_VERIFICATION_REPORT.md, ACTION_REVIEW_VERIFICATION.md, M514_SOURCE_AUDIT.md, M512_M513_EVIDENCE_RECHECK.md, CHATGPT_HANDOFF_ADDENDUM.md, MANIFEST.json, samples/screenshots).
- **No source/runtime feature code changed**. Git HEAD unchanged.

## I. RECOVERY-05 — EVIDENCE CORRECTION (2026-12-04)

| Hạng mục | Correction | Kết luận |
|---|---|---|
| R04 seek screenshots | Không khác hash: cả 5 frame speak = `c6c4748d…`, cả 5 frame point = `a8e7fd4d…` | Ảnh R04 không phải bằng chứng 5 frame khác nhau; corrected capture có pixel khác ở 25/50/75% |
| Point duration | R04 ghi 2.2625s; source + JSON xác nhận **2.05s** | Đính chính |
| Speak duration | 2.75s | Giữ nguyên, đã xác nhận |
| R04 buildSteps | Chuỗi rest/express/speak/rest không tồn tại trong catalog/handler | Loại bỏ khỏi kết luận |
| Console/network | Console rỗng = không có `console.error`/exception trong capture window; network `[]` vì Network domain không được bật | Network `NOT_VERIFIED` |
| R04 ZIP | 36 entry, CRC PASS, manifest khớp 100% | PASS (structural) |
| Source code | Không sửa | Giữ nguyên |

- **Status không đổi**: M5.12 PARTIAL, M5.13 PARTIAL, M5.14 PARTIAL/UNSTABLE, Scene Expressions PARTIAL, Speak/Point PARTIAL (technical evidence; visual PENDING_USER), Library/Builder PARTIAL, Neutral MISSING_IN_UI/NOT_IMPLEMENTED, Visual Review PENDING_USER, User Acceptance PENDING_USER.
- **Evidence**: `docs/qa/recovery-05-evidence-correction/` (RECOVERY_05_REPORT.md, ACTION_REVIEW_CORRECTION.md, ROADMAP_HANDOFF.md, R04_*.json, MANIFEST.json, screenshots/, package-audit/).
- **Handoff/roadmap**: `HANDOFF_FOR_NEXT_AI.md` và `PROJECT_ROADMAP_TO_COMPLETION.md` NOT_FOUND; xem `ROADMAP_HANDOFF.md`.
- **No source/runtime feature code changed**. Git HEAD unchanged.

## J. VISUAL REVIEW 01 — SESSION PREPARED (2026-12-04)

| Item | Status | Evidence |
|---|---|---|
| Speak | **PENDING_USER** | RECOVERY-05 corrected seek 0/25/50/75/100% + live Scene preview |
| Point | **PENDING_USER** | RECOVERY-05 corrected seek 0/25/50/75/100% + live Scene preview |
| Happy / Sad / Angry / Surprised | **PENDING_USER** | `docs/qa/visual-review-01/screenshots/expressions/` + live Scene Biểu cảm preview |
| Library Wave / Nod | **PENDING_USER** | RECOVERY-02 frames 0/25/50/75/100% + live Character Library |
| Builder Wave / Nod | **PENDING_USER** | `docs/qa/visual-review-01/screenshots/builder/` at 0/400/800/1200/1700 ms + live Character Builder |
| Visual Review | **PENDING_USER** | `docs/qa/visual-review-01/VISUAL_REVIEW.html` |
| User Acceptance | **PENDING_USER** | No human verdict submitted |

- **Prepared**: one review console (`VISUAL_REVIEW.html`) with all static frames, live-preview instructions, per-item verdict form, and JSON export. Template: `VISUAL_REVIEW_RESULTS.template.json`; plan: `VISUAL_REVIEW.md`.
- **Supplemental captures**: expressions and Builder at 1440×1200 (Builder original RECOVERY-02 frames at 1366×768 cropped the body; expression preview still crops the lower face, recorded as a UI limitation). Console verification screenshot and logs are included.
- **Verification**: page loaded over HTTP on the existing QA server `127.0.0.1:8392`; 38 gallery frames, 10 review rows, 0 console errors; JSON form produced `DRAFT` / `READY_TO_SUBMIT` and reset to `PENDING_USER`.
- **Evidence integrity**: `EVIDENCE_INDEX.json` and `MANIFEST.json` list 60 files (40 in package, 20 external R05/R02 references), SHA-256 verified, 0 mismatches. Pre-edit `PROJECT_STATUS.md` backup at `docs/qa/visual-review-01/pre-reconcile/PROJECT_STATUS.md`.
- **No source/runtime code changed**. No RECOVERY-01..05 evidence edited. No commit/push/reset/clean. Git HEAD unchanged.
- **Neutral** remains `MISSING_IN_UI / NOT_IMPLEMENTED`; not part of this session.
- **Next step**: user submits verdicts; only then classify defects, identify root causes, propose fix order, and choose M5.11 root-velocity/double-support or an M5.14 tolerance policy. No visual PASS is claimed.

# PROJECT STATUS — Single Source of Truth

**Workspace**: `D:\AI-Motion-Studio-V2`  
**Branch/HEAD**: `release/v2-full-2026-12-11` / based on `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`  
**Last updated**: 2026-12-11 (FULL PROJECT RELEASE)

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

- **Root cause**: v2/shared.js play() returned paused GSAP timeline without .play(); library/builder ignored return value. Fixed to kill old _previewTl, play new timeline, store it.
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
Neutral không có trong scene-library.json expressions và 
rig-svg.js EXPRESSIONS (gap catalog/UI/semantics). happy/sad/angry/surprised có button nhưng previewExpression() trong v2/scene.html không .play() timeline - đã sửa nhỏ, sau fix timeline chạy (time tiến). speak/point ở Actions tab chạy sau RECOVERY-01; audit xác nhận hasTl true, paused false, time tiến.
- **Evidence**: docs/qa/recovery-03-audit/AUDIT_M5_12_14_HOTFIX_ACTION_REVIEW.md, audit-7.steps.json, expr-fix.steps.json, screenshots.


## H. RECOVERY-04 — EVIDENCE VERIFICATION & DOC RECONCILIATION (2026-12-04)

| Hạng mục | Technical | Motion/Functional | Visual | User acceptance | Kết luận |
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

## K. VISUAL REVIEW 01 — PRE-FLIGHT CORRECTION (2026-12-04)

- **Scope**: review-tool and evidence-capture correction only. No animation runtime, rig/gait/action preset, expression catalog, validator, voice, character data, or UI framing was changed to improve the images.
- **Builder Nod correction**: the older `builder-nod-0.png` was captured before clicking Nod and showed `Đang diễn: wave` with the Wave pose. That evidence is retired and is not used in the corrected review. The new `builder-nod-000..100.png` frames were captured after selecting Nod exactly once, then pausing and seeking by timeline progress. Metadata confirms `timeline_action: nod`, duration 1.40 s, paused true, and times 0 / 0.35 / 0.70 / 1.05 / 1.40 s. SVG signatures and pixel diffs distinguish 25/50/75%; frame 000 and 100 are rest poses.
- **Library correction**: Library Wave/Nod were also recaptured at exact timeline progress (2.25 s / 1.40 s). The earlier RECOVERY-02 frame numbers were wall-clock delay labels, not percentages; RECOVERY-02 originals remain untouched.
- **Expressions**: full-face evidence is a 512×512 rasterization of the runtime SVG at the face viewBox, 50% timeline (Happy/Sad/Angry 1.92 s; Surprised 1.76 s). Scene Studio still clips the lower face in its preview panel; the limitation is marked `STATIC_IMAGE_LIMITATION — LIVE PREVIEW REQUIRED`. The Scene Studio UI was not changed.
- **Review form**: `docs/qa/visual-review-01-preflight-correction/VISUAL_REVIEW_CORRECTED.html` has 10 items, all defaulting to `PENDING_USER`. 0 verdicts shows `PENDING_USER — DRAFT`; 9/10 shows `DRAFT`; 10/10 shows `READY_TO_SUBMIT — x ACCEPTED / y REJECTED / z NEEDS_REVIEW`. This label does not mean all items passed. REJECTED requires a defect; export is blocked and the JSON box is cleared while a defect is missing. Reset returns all items to `PENDING_USER`.
- **Form verification**: 34/34 checks passed in Chrome: 10 rows, 35 evidence images HTTP 200, 7 metadata links HTTP 200, 0/9/10-verdict states, mixed counts, missing-defect blocking, JSON export/parse, and reset. No page console errors were logged.
- **JSON schema**: 10 items with corrected evidence; added `review_tool_version`, `ui_state`, `repo_status_unchanged`, per-item `defect_required`/`defect_missing`, `summary`, `session_completion`, and exported `exported_at`. No auto-accept and no visual PASS.
- **Package**: `VISUAL_REVIEW_01_CORRECTED.zip`, 2,873,687 bytes, SHA-256 `19ac078fc068c4157b70aadbaf8ae072385a95492992198a77ed0099e340324a`. It contains 46 payload files plus `PACKAGE_MANIFEST.json` (47 ZIP members), with relative image paths and no external image references. ZIP CRC PASS; all 47 extracted hashes match the manifest; the extracted package opened over `file://` with 35/35 images loaded, 10 rows, working form, and 0 page errors. The old `visual-review-01.zip` was not modified.
- **PROJECT_STATUS repair**: the listed broken tokens were real missing characters in UTF-8, not display-only. Minimal fixes: `v2/shared.js`, `Neutral`, `rig-svg.js`, `v2/scene.html`, `audit-7.steps.json`, the RECOVERY-04 em dash, `Hạng mục`, `Kết luận`. UTF-8 without BOM and CRLF were preserved; the rest of the document was not rewritten. Backup: `docs/qa/visual-review-01-preflight-correction/pre-reconcile/PROJECT_STATUS.md`.
- **Git snapshot after (2026-12-04T14:09:31+07:00)**: branch `master`, HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` unchanged; staged files: none; 11 tracked files modified (`characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, `docs/M5_CHATGPT_WEB_HANDOFF.md`, `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `runtime/rig-svg.js`, `tools/serve.py`, `v2/scene.html`, `v2/shared.js`, `v2/storage.html`). This supersedes the earlier “10 modified tracked” note: the actual count is 11 and includes `v2/shared.js`. There are 1,740 untracked files, dominated by pre-existing `v2/scenes`, `v2/projects`, and `docs/qa` data; the new correction folder is `docs/qa/visual-review-01-preflight-correction/`. Full snapshot: `GIT_SNAPSHOT_AFTER.txt`. No commit, push, reset, clean, restore, or checkout was run.
- **Source changes**: NO. The tracked `runtime/`, `v2/`, `characters/`, `dist/`, and `modules/` modifications shown by Git pre-existed this task and were preserved untouched. RECOVERY-01..05 evidence was not edited.
- **Status preserved**: M5.12 PARTIAL; M5.13 PARTIAL; M5.14 PARTIAL/UNSTABLE; Scene Expressions PARTIAL; Speak/Point PARTIAL; Library/Builder PARTIAL; Neutral MISSING_IN_UI/NOT_IMPLEMENTED; Visual Review PENDING_USER; User Acceptance PENDING_USER.
- **Conclusion**: `PRE-FLIGHT READY` for the corrected review package only. All 10 review items remain `PENDING_USER`; no animation or visual PASS is claimed. The next action is the user’s verdict submission.

## L. ACTION & UI REPAIR 01 (2026-12-04)

**Scope:** real action-preview repairs and UI cleanup in Character Library, Character Builder, and Scene & Action Studio. Evidence: `docs/qa/action-ui-repair-01/`.

| Hạng mục | Trạng thái | Evidence | Ghi chú |
|---|---|---|---|
| Action runtime — Library | **IMPLEMENTED / TECHNICAL PASS** | `capture/library_audit_after.stdout.json`, `library_audit_extra_after.stdout.json`, `library_regression.stdout.json` | 52/52 displayed actions across 7 profile samples had timeline + measured motion; 0 console errors. |
| Action runtime — Builder | **IMPLEMENTED / TECHNICAL PASS** | `capture/builder_audit_after.stdout.json`, `builder_regression.stdout.json` | 148/148 active actions motion; 6 disabled with species/stance/cone reasons; 0 console errors. |
| Action runtime — Scene | **PARTIAL** | `capture/scene_audit_after.stdout.json`, `scene_regression.stdout.json` | 114/157 rows timed with motion; 43 context-gated rows disabled with reasons. Catalog as a whole is not PASS. |
| Previously broken `speak` / `point` / pet `face` / pet context actions | **FIXED / TECHNICAL PASS** | `ACTION_RUNTIME_REPAIR_REPORT.md` | Root cause: wrong `1.6` argument mapping plus stale timeline; fixed with explicit mappings and timeline kill. |
| Stale timeline on profile/action switch | **FIXED / TECHNICAL PASS** | `library_regression.stdout.json`, `builder_regression.stdout.json`, `scene_regression.stdout.json` | Old timeline frozen at 0; new timeline advances; rig replacement verified. |
| Scene combo/prop preview | **FIXED / TECHNICAL PASS** | `scene_audit_after.stdout.json` | 5 self-contained combos and prop-only actions preview; context placeholders gated. |
| Scene UI reorganization | **IMPLEMENTED / VISUAL REVIEW PENDING** | `UI_UX_REPAIR_REPORT.md`, `screenshots/after/` | One H1, tooltip help, dynamic state notice, 22/56/22 grid, timeline 220–280 px; 1366/1440/1920 checked. |
| Library / Builder header cleanup | **IMPLEMENTED / VISUAL REVIEW PENDING** | `screenshots/after/library-actions-1440x1000.png`, `builder-top-1440x1000.png` | Duplicate eyebrows and long paragraphs removed; help moved to tooltip. |
| Expressions preview | **IMPLEMENTED / VISUAL REVIEW PENDING** | `screenshots/after/scene-expressions-1440x1000.png` | Face framing improved; no expression semantics changed. |
| Scene open / validate / undo / redo / export | **TECHNICAL PASS (partial regression)** | `scene_ops.stdout.json` | Open another scene and return, validate with existing warning, undo/redo, JSON export, render modal open. Save-to-disk intentionally not exercised. |
| Scene build composition | **BLOCKED / PARTIAL** | `scene_build_attempt.stdout.json`, `ACTION_RUNTIME_REPAIR_REPORT.md` | First request HTTP 400: QA server had no `CHROME`. After setting `CHROME`, build returned 200 but 1.0 s / 0 voice lines; not trustworthy. Generated artifacts restored from HEAD; directory clean. |
| Action Catalog as a whole | **PARTIAL** | `ACTION_CAPABILITY_MATRIX.md` | Do not mark PASS: 43 context-gated rows were not independently previewed. |
| Visual Review | **VISUAL REVIEW PENDING** | `screenshots/after/` | No visual verdict submitted. |
| User Acceptance | **USER ACCEPTANCE PENDING** | — | No human verdict submitted. |
| M5.15 | **NOT CREATED** | — | No new milestone was added. |

- **Runtime fixes**: explicit `PREVIEW_STEPS` for `speak`, `point`, `face`, `express`, `hide`, `leanOnLeg`, `tugOfWar`; old `_previewTl` killed before replacement; direct anthropomorphic `_rig` set; `isCombo` exported; Scene expands combos, strips target placeholders, mounts real props, and gates context actions with visible reasons.
- **UI fixes**: removed duplicated Scene/Library/Builder eyebrows and long header copy; help in H1 tooltip; real loaded-count/preview notice replaces static guidance; Scene grid 22% / 1fr / 22%; timeline `clamp(220px, 26vh, 280px)`; action rows wrap; favicon 404 removed.
- **Source files changed by this task**: `runtime/index.js`, `v2/builder.html`, `v2/library.html`, `v2/scene.html`, `v2/shared.js`, `v2/shell.css`. Pre-existing modifications in `v2/scene.html` and `v2/shared.js` were preserved. No rig/gait preset, expression catalog, voice code, validator, or character data was changed.
- **Git**: branch `master`, HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`, unchanged; no commit/push/reset/clean/restore/checkout. The four generated files in `v2/scenes/m3-family-story/` were restored to HEAD after the failed build test; that directory is clean.
- **Preserved**: RECOVERY-01..05 and Visual Review evidence untouched; previous statuses unchanged. Scene build blocker and save-not-exercised limitation are recorded rather than hidden.
- **Conclusion**: Runtime and UI repairs are implemented with technical evidence. This is not a Visual Review PASS and not a User Acceptance PASS.

## M. EXPRESSION RUNTIME REPAIR 01 (2026-12-04)

**Scope:** persistent facial expressions `neutral`, `happy`, `sad`, `angry`, `surprised` in Character Library and Character Builder. Evidence: `docs/qa/expression-runtime-repair-01/`.

| Hạng mục | Trạng thái | Evidence | Ghi chú |
|---|---|---|---|
| Expression runtime — humanoid | **IMPLEMENTED / TECHNICAL PASS** | `capture/library-expressions.stdout.json`, `capture/builder-expressions.stdout.json` | 5/5 expressions on human and anthropomorphic capybara, each page tested separately. |
| Expression runtime — pet | **IMPLEMENTED / TECHNICAL PASS** | same captures | 5/5 expressions on dog, cat, rabbit; native ears/eyes/mouth/tail, no humanoid brow semantics. |
| Neutral exact reset | **TECHNICAL PASS (5 sampled rigs)** | `metrics/face-pixel-metrics.json`, face state snapshots | Original face channels restored exactly; face-crop pixel diff 0 for all five sampled rigs on both pages. |
| Library UI | **IMPLEMENTED / TECHNICAL PASS** | `screenshots/after/library/`, `capture/library-expressions.stdout.json` | Separate compact **Biểu cảm** group, active state, 5/5 per sampled rig, character reset. |
| Builder UI | **IMPLEMENTED / TECHNICAL PASS** | `screenshots/after/builder/`, `capture/builder-expressions.stdout.json` | Separate **Biểu cảm** group, preview-only note, re-apply after config/hair re-mount, mode/species reset. |
| Transitions / stale timelines | **TECHNICAL PASS** | `capture/library-transitions-postfix.stdout.json`, `capture/builder-transitions.stdout.json` | neutral→X→neutral, chains, repeats, rapid changes, old timeline, action interruption, character switch. |
| Six-action regression | **TECHNICAL PASS** | transitions/action captures | `idle`, `wave`, `nod`, `speak`, `point`, `cheer` preserve held happy; pet/anthro actions checked separately. |
| Scene Studio existing preview | **TECHNICAL PASS (existing transient behavior)** | `capture/scene-expressions-v2.stdout.json`, `capture/scene-action-controls.stdout.json` | happy/sad/angry/surprised change face and return; neutral not in Scene catalog; Play/Pause/Restart work. |
| All profiles/species | **PARTIAL / NOT TESTED** | — | Only human, anthropomorphic capybara, dog, cat, rabbit sampled. No claim for all 38 records or all pet species. |
| Visual Review | **VISUAL REVIEW PENDING** | `screenshots/after/` | No human verdict. |
| User Acceptance | **USER ACCEPTANCE PENDING** | — | No human verdict. |
| M5.15 | **NOT CREATED** | — | No new milestone. |

- **Root causes fixed:** Library had no expression control; Builder human moods came from the anthropomorphic template; pet/animal mood timelines were never played; pet lacked native `surprised`; `#chop()` reopened eyes to 0 and erased held eye expressions.
- **Mechanism:** shared `applyExpression()` + `RigSVG.setExpression()` / `RigThu.setExpression()`. Face channels are written into the rest face so subsequent actions return to the held expression; body pose remains Action Runtime.
- **Explicit priority rule:** selecting an expression during an action stops that action and resets the body before applying the face. A later action returns to the selected expression.
- **Source files changed by this task:** `runtime/rig-svg.js`, `runtime/rig-thu.js`, `v2/shared.js`, `v2/library.html`, `v2/builder.html`, `v2/shell.css`, `docs/PROJECT_STATUS.md`. Pre-existing gait/action/UI hunks in the same files were preserved. No schema, character data, Scene catalog, voice, validator, or M5.12–M5.14 source change.
- **Scene catalog:** unchanged; 12 moods, no neutral. Scene remains transient and is not evidence for Library/Builder persistence.
- **Test-selector caveat:** one Builder transition run stopped at `no action wagTail` because the test assumed a cat action ID that the Builder cat list does not expose. A focused rerun using the real cat `walk` button passed; this was a test error, not a page failure.
- **Evidence caveat:** Library full-page neutral screenshots differ outside the face because of UI state; the face crop and face channels are exact. Scene probe screenshots from the null-host attempt are retained but not used as proof.
- **Logs:** final error logs are zero-byte files (no page error captured); network logs are `[]` in offline runs, so network traffic is **NOT VERIFIED**.
- **Git:** branch `master`, HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` unchanged; 16 tracked modified and 1,914 untracked at snapshot; no commit/push/reset/clean/restore/checkout. Full snapshot: `docs/qa/expression-runtime-repair-01/GIT_SNAPSHOT_AFTER.txt`.
- **Docs:** `EXPRESSION_CAPABILITY_MATRIX.md`, `EXPRESSION_RUNTIME_REPAIR_REPORT.md`, `EXPRESSION_REGRESSION_REPORT.md`, `CHANGED_FILES.md`, `MANIFEST.json`. `PROJECT_ROADMAP_TO_COMPLETION.md` was not found and was not invented.
- **Conclusion:** persistent expressions are implemented and technically verified for the sampled rigs. This is **not** a Visual Review PASS and **not** a User Acceptance PASS. M5.12–M5.14 conclusions are unchanged.



## N. C2-B2D.1 — QA WORKER PATH ISOLATION CLOSEOUT (2026-12-09)

**Scope:** close four QA path/runtime gates only. Evidence: `docs/qa/stage-c2-b2d1-closeout/20261209-001500/`.

| Hạng mục | Trạng thái | Evidence | Ghi chú |
|---|---|---|---|
| C2-B2D.1 closeout | **CLOSED (scoped)** | `C2_B2D1_CLOSEOUT_REPORT.md` | All four user-stated gates PASS. |
| QA import `Path.home()` isolation | **PASS** | `TEST_LOGS/path_home_import_tests.json` | QA import `home_calls=0`; dev labels/paths unchanged. |
| QA canonical containment | **PASS** | `TEST_LOGS/canonical_containment_tests.json` | Sibling/external/cross-drive/traversal/invalid-root fail closed. |
| Service lifecycle | **PASS** | `TEST_LOGS/service_lifecycle_final.json` | start → owned → health 200 → stop → PID dead → port closed. |
| Vietnamese UTF-8 | **PASS** | `TEST_LOGS/utf8_real_piper.json` | Manifest/chunk/segment text exact; no `?`; one permitted real Piper request. |
| Old QA WAV analysis | **ANALYZED** | `AUDIO_SILENCE_ANALYSIS.json` | Read-only; threshold-sensitive; old text had `?` substitutions. |
| Audio listening review | **PENDING_USER** | — | No human listening verdict. |
| QA Worker readiness | `READY_FOR_CONTROLLED_QA_WORKER_TEST` | closeout evidence | Not full QA Worker certification. |
| Stage 1B | **UNBLOCKED / NOT RUN** | — | Handoff ready; no Stage 1B execution. |

- **Residuals:** task ended `chunks_done` with no `final.wav` (review in Stage 1B); model download/staging not fully QA-routed (blocked in QA); VieNeu metadata path still needs lazy/mode-aware handling; symlink runtime `NOT_VERIFIED`; TOCTOU reduced but not eliminated.
- **No** full suite/C2 re-audit, FFmpeg/render, VieNeu, or model download in this closeout. No commit/push/reset/clean/restore/checkout/stage.

## O. PRE-RELEASE STABILIZATION (2026-12-11)

> Historical snapshot from the Stage 1B.3 closeout; its full-suite and GitHub-readiness rows are superseded by section P after the release test-infrastructure fixes and scope decision.

**Scope:** fix the manifest chunk path-containment gap and the 1280x720 landscape caption overlap, verify the Stage 1B.3 pipeline without rerunning TTS, and audit Git readiness. Evidence: `docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/`.

| Hạng mục | Trạng thái | Evidence | Ghi chú |
|---|---|---|---|
| Merge chunk path containment | **PASS (technical)** | `REGRESSION_TESTS.json`, `VALID_MANIFEST_CHECK.json`, `tools/tests/test_pre_release_merge_path_containment.py` | `_chunk_audio_path` validates query/relative form, canonical containment, exact task ownership, file presence. Traversal, absolute/drive/UNC, sibling-prefix, duplicate query, missing file and junction escape rejected. Real Gate C manifest (6 chunks) resolves read-only and remains accepted. |
| Routing task-ID validation | **PASS (technical)** | `test_static_routing_audit` now PASS | Added `_task_id_or_400` at resume/status/regenerate/segment-settings/merge routes; existing reset/trash calls retained. |
| Landscape 1280x720 caption | **PASS (technical + agent visual inspection)** | `RENDER_RESULT.json`, `frames/` | Compact centered caption: 24% width, 30px, max 3 lines, bottom inset 48px. Caption sits in the gap between characters, inside safe margins; no observed foot overlap or clipping. Portrait/1080p layouts unchanged by tests. |
| New isolated landscape render | **PASS** | `renders/PRE_RELEASE_landscape_1280x720.mp4` (ignored by Git), `VIDEO_PROBE_LANDSCAPE.json` | 1280x720, 30fps, H.264/AAC mono, 669 frames, 22.300s, decode clean. Reused Gate C task `d49943a8d71b` read-only; no TTS rerun. |
| Stage-scoped regression | **PASS** | `logs/STAGE_SCOPED_SUITE.log` | 70 passed, 2 skipped (symlink privilege only), 0 failed. |
| Full `tools/tests` suite | **NOT GREEN** | `logs/FULL_TEST_SUITE.log` | 111 passed, 3 failed, 4 skipped. Fails: stale C2-A `test_T07_qa_stop_blocked` expectation; two C2-B2B routing tests whose `pydub` stub lacks the Stage 1B.3 `pydub.silence` submodule. Real pydub import works. |
| Production integrity | **PASS** | `PRODUCTION_INTEGRITY_AFTER.json` | All 9 production roots unchanged against the Stage 1B.3 baseline. No worker/port 8130 or 18141 listener. |
| Visual Review | **PENDING_USER** | `frames/` | Agent inspected frames; no human verdict. |
| Audio Listening Review | **PENDING_USER** | Gate C samples | Audio reused; no human listening verdict. |
| User Acceptance | **PENDING_USER** | — | No human verdict. |
| GitHub readiness | **BLOCKED** | `PRE_RELEASE_READINESS_REPORT.md` | 23 tracked files modified, 2,539 untracked files, 0 staged at final audit; multiple milestones share one dirty tree. `main.py`/`config.py` require untracked `backend_paths.py`, `path_manager.py`, `m4_storage_lifecycle.py`. No commit/push performed. |

- **Git:** branch `master`, HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`; no reset/clean/restore/checkout/stash; no stage/commit/push.
- **QA storage:** old `D:\AMS_QA_STAGE1B3\20261211-194039-full-qa` untouched; new run at `D:\AMS_QA\AI-Motion-Studio-V2\stage-1b3-pre-release\20261211-202112-pre-release-landscape`.
- **Conclusion:** containment and landscape caption fixes are technically complete; release remains blocked on repository scope/cleanup, full-suite reconciliation, and the pending human reviews.

## P. FULL PROJECT RELEASE (2026-12-11)

**Scope:** publish the complete current project on `release/v2-full-2026-12-11`, based on `master` `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`. Release evidence: `docs/qa/full-project-release/20261211-full-project-release/`; final report: `docs/qa/PRE_RELEASE_READINESS_REPORT.md`.

| Hạng mục | Trạng thái | Evidence | Ghi chú |
|---|---|---|---|
| Required untracked dependencies | **RESOLVED** | `UNTRACKED_DEPENDENCY_VERIFICATION.json` | `backend_paths.py`, `path_manager.py`, `m4_storage_lifecycle.py` are imported by production code and included in the release. |
| Full `tools/tests` suite | **PASS** | `logs/FULL_SUITE_AFTER_FIX.log` | 115 passed, 3 skipped, 0 failed (94 subtests passed). Stale QA-stop expectation and incomplete `pydub.silence` stubs were corrected in tests, not by changing production behavior. |
| Stage 1B.3 containment/caption | **PASS (technical)** | `docs/qa/stage-1b3-pre-release/20261211-202112-pre-release-landscape/` | Real Gate C manifest accepted; landscape render 1280×720 PASS; portrait/1080p unchanged by tests. |
| Production integrity | **PASS** | `PRODUCTION_INTEGRITY_AFTER_RELEASE.json` | Nine production roots unchanged; no worker listeners on 8130/18141. |
| Security / secrets | **PASS (reviewed)** | `SECURITY_AUDIT.md` | No `.env`, private key, token or credential pattern found; QA ZIPs and local runtime/media excluded. |
| Release documentation | **PASS** | `README.md`, `docs/RELEASE_NOTES.md`, `docs/qa/PRE_RELEASE_READINESS_REPORT.md` | Install, dependencies, entry points, tests, model requirements and exclusions documented. |
| Visual Review | **PENDING_USER** | — | Agent frame inspection is not human visual acceptance. |
| Audio Listening Review | **PENDING_USER** | — | Reused Gate C audio; no human listening verdict. |
| User Acceptance | **PENDING_USER** | — | No human verdict. |
| GitHub publication | **RELEASE_PUBLISHED** | `docs/qa/PRE_RELEASE_READINESS_REPORT.md` | `origin/release/v2-full-2026-12-11` at `b23506477c5dfaf12216eeca9204ee1fea9c7674`; local/remote SHA matched, backup and local master unchanged, no force push. |

- **Excluded from Git (retained locally):** generated `v2/scenes/`, `v2/projects/`, `v2/render/jobs/`, `v2/data/director/`, `v2/data/scenes/`, `tmp/`, `run/`, `.venv/`, media renders, QA ZIP bundles, and `tools/_tmp_*` scratch scripts.
- **Not claimed:** visual acceptance, audio acceptance, or user acceptance.


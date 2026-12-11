# VISUAL REVIEW 01 — PRE-FLIGHT CORRECTION REPORT

Prepared: 2026-12-04
Workspace: `D:/AI-Motion-Studio-V2`
Branch / HEAD: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (unchanged)
Scope: review tool and evidence capture only. No animation, rig, expression, validator, character, or UI change.
Final status: `PRE-FLIGHT READY` for the corrected review package only. No visual PASS is claimed.

## A. Builder Nod evidence correction

**Root cause.** The old `builder-nod-0.png` was captured before the Nod button was clicked; it showed `Đang diễn: wave` and the Wave pose. The old Builder set also used fixed 400/800/1200/1700 ms sampling while Nod lasts ~1.4 s, so the labels were not timeline progress and the last frame could not represent 100%.

**Capture method.** Open Builder with the same default character/profile as RECOVERY-02 (`preview_1` / `chưa lưu` / `balanced` / `default`), stop the previous preview, reset with `rig.datNghi(); rig.render()`, click Nod exactly once via `#actions [data-action="nod"]`, immediately `tl.pause(); tl.progress(p)`, wait two animation frames, and screenshot. Each frame is cropped to the Builder `#stage` rect `(263,404,951,1213)` with viewport 1440×1300.

**Runtime timeline.** `timeline_action: nod`, `timeline_steps: ["nod"]`, duration **1.400 s**, `timeline_paused: true` at every capture.

| Progress | Time (s) | Screenshot SHA-256 prefix | SVG signature SHA-256 prefix | Changed pixels vs 000 |
|---|---|---|---|---|
| 0% | 0.000 | `3218a648…` | `211ef226…` | 0 |
| 25% | 0.350 | `b095cfc6…` | `9bdafb43…` | 16,925 |
| 50% | 0.700 | `495d42b2…` | `4b12716a…` | 24,504 |
| 75% | 1.050 | `954438b8…` | `9e58a834…` | 653 |
| 100% | 1.400 | `a01c16c6…` | `35e4b899…` | 458 |

**Conclusion.** The corrected 000/025/050/075/100 frames belong to the Nod timeline, 25/50/75 show distinct poses, and 000/100 are rest poses. No Wave image is used as a Nod frame. The old invalid Nod evidence was not deleted or overwritten.

**Capture note.** A stray final screenshot in the generated Library step files overwrote `capture/full/builder-nod-100.full.png` with a Library page. The stray steps were removed, Builder Nod was recaptured, and the new full screenshot reproduced the recorded source hash. The crop used in the package is unchanged. This was a capture-tool bug, not an animation change.

## B. Expressions and Builder Wave

**Expressions.** The old preview image still clips the lower face because Scene Studio's `#exprPreview` host is 172×103.1875 px while the rendered SVG is 168×197.390625 px with `overflow:hidden`. The UI was not changed. Instead, the runtime SVG was cloned and rasterized at 512×512 with the face viewBox `92 24 216 216`, at 50% timeline. Happy/Sad/Angry are 1.92 s; Surprised is 1.76 s. The full face is visible, aspect ratio is preserved, and artwork is not stretched or edited. The limitation is recorded as `STATIC_IMAGE_LIMITATION — LIVE PREVIEW REQUIRED`, with the in-app crop screenshot included as evidence.

**Builder Wave.** Wave was recaptured with exact timeline progress (0/25/50/75/100%; duration 2.25 s). The old 1700 ms endpoint was only ~75.6% and still showed the arm up; the corrected 100% frame is rest. This is the same sampling error class as Nod, so recapture was justified.

**Library.** Library Wave/Nod were also recaptured at exact progress (2.25 s / 1.40 s). The old RECOVERY-02 filenames were delay labels, not percentages; originals remain untouched.

## C. Review form and JSON export

The corrected console is `VISUAL_REVIEW_CORRECTED.html`. It has 10 rows and defaults every item to `PENDING_USER`.

- 0 verdicts: `PENDING_USER — DRAFT`; export blocked.
- 9/10: `DRAFT — 9/10`; export blocked.
- 10/10: `READY_TO_SUBMIT — x ACCEPTED / y REJECTED / z NEEDS_REVIEW`. This only means all verdicts are present; it never means all items passed.
- REJECTED with no defect: the row shows an inline error, `aria-invalid` is set, JSON generation returns null, the JSON box is cleared, and export names the missing item(s).
- REJECTED with a defect: export is allowed and the defect is preserved.
- Reset: all rows return to `PENDING_USER`, fields are cleared, and the local draft is removed.
- ACCEPTED does not require a defect; NEEDS_REVIEW notes are optional.

Tests in Chrome over the QA server: **34/34 checks passed**, covering 10 rows, 35 evidence images HTTP 200, 7 metadata links HTTP 200, 0/9/10-verdict states, mixed 7/2/1 counts, missing-defect blocking, export/parse with 10 items, preserved defects, reset, and absence of an “all passed” label. No page console errors were logged.

The JSON keeps the 10-item review schema. Added fields are documented in `schema_additions`: `review_tool_version`, `ui_state`, `repo_status_unchanged`, per-item `defect_required`/`defect_missing`, `summary`, `session_completion`, and exported `exported_at`. The template remains `PENDING_USER` and no verdict is prefilled.

## D. Package independence and integrity

Selected Option A: a self-contained package with relative image paths.

- `VISUAL_REVIEW_01_CORRECTED.zip`
- Size: **2,873,687 bytes**
- SHA-256: `19ac078fc068c4157b70aadbaf8ae072385a95492992198a77ed0099e340324a`
- Payload: 46 files plus `PACKAGE_MANIFEST.json` = 47 ZIP members
- Manifest: 46 entries; SHA-256 `4ca50d1a71188103c463ae5f1ed2fbdf630966c15eeeedadfb921106488d1be2`
- External image references: **0**
- ZIP CRC: **PASS**
- Extraction outside the workspace: 47/47 file hashes matched, 0 mismatches
- Extracted `file://` test: 35/35 images loaded, 10 review rows, working form/export/reset, 0 page errors

Each manifest entry records path, size, SHA-256, source evidence, source SHA-256 where applicable, location (`package`), and purpose. Speak/Point images are byte-identical copies of RECOVERY-05 files; originals are unchanged. Builder/Library frames cite their full-source screenshot and hash; expression frames cite the runtime-SVG capture log.

The old package `docs/qa/visual-review-01.zip` was not written by this task (SHA-256 `d29866b9d549b6e5758c64cdb573b3ae540751a3e7c5abdebe1b37935e377f45`, mtime 13:36, before this correction work). The old `visual-review-01.zip` name was not replaced.

## E. Project status and Git reconciliation

`docs/PROJECT_STATUS.md` was UTF-8 without BOM and CRLF. The listed problems were real missing characters, not display-only. Minimal token fixes applied:

- `2/shared.js` → `v2/shared.js`
- `eutral không có` → `Neutral không có`
- `ig-svg.js` → `rig-svg.js`
- `trong 2/scene.html` → `trong v2/scene.html`
- `udit-7.steps.json` → `audit-7.steps.json`
- RECOVERY-04 heading `?` → `—`
- `H?ng m?c` → `Hạng mục`
- `K?t lu?n` → `Kết luận`

The document was not rewritten. UTF-8 without BOM and CRLF were preserved; it grew from 12,783 bytes to 17,658 bytes; the changes are the eight token fixes and the new section K. Backup: `docs/qa/visual-review-01-preflight-correction/pre-reconcile/PROJECT_STATUS.md`.

**Files read:** `PROJECT_STATUS.md`, old review HTML/template, Builder/Scene/Shared/Rig source (read-only), RECOVERY-02/05 evidence, QA server and Chrome runner.
**Files created:** this correction folder, corrected HTML/template/README, capture steps/logs/metadata, evidence copies, package and manifest, ZIP, verification JSON, Git snapshots, and this report.
**Files modified:** `docs/PROJECT_STATUS.md` only. `capture/library-wave.steps.json` and `capture/library-nod.steps.json` were corrected to remove the stray screenshot step; they are capture scripts, not runtime source. No runtime/source animation code was changed.

**Git before:** branch `master`, HEAD `a0592ed…`, 11 tracked files already modified, no staged files, large pre-existing untracked data.
**Git after:** branch `master`, HEAD `a0592ed…` unchanged, 11 tracked files modified (`characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, `docs/M5_CHATGPT_WEB_HANDOFF.md`, `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `runtime/rig-svg.js`, `tools/serve.py`, `v2/scene.html`, `v2/shared.js`, `v2/storage.html`), no staged files, 1,740 untracked files dominated by `v2/scenes`, `v2/projects`, and `docs/qa` data.

The earlier Section D note of “10 modified tracked” is superseded by section K: the actual count is 11 and includes `v2/shared.js`. No commit, push, reset, clean, restore, or checkout was run.

## F. Conclusion

`PRE-FLIGHT READY` for the review tool and evidence package. The 13 pre-flight conditions are met:

1. Builder Nod uses the actual Nod action and timeline.
2. No Wave image is used as a Nod frame.
3. Every frame has metadata and a SHA-256 hash.
4. Expression limitations are marked for live review.
5. READY_TO_SUBMIT is explained as “all verdicts present,” not “all passed.”
6. REJECTED without a defect cannot export.
7. Reset and export were tested.
8. The corrected page has 10 review items.
9. The new ZIP passes CRC and SHA-256 checks.
10. PROJECT_STATUS encoding was checked and minimally fixed.
11. Git HEAD is unchanged.
12. No runtime/source animation changes were made.
13. RECOVERY-01..05 evidence was not edited.

All 10 review items remain `PENDING_USER`; no animation or visual PASS is claimed. The next action is the user’s verdict submission, not automatic defect fixing.

## Artifacts

- `docs/qa/visual-review-01-preflight-correction/VISUAL_REVIEW_CORRECTED.html`
- `docs/qa/visual-review-01-preflight-correction/VISUAL_REVIEW_RESULTS_CORRECTED.template.json`
- `docs/qa/visual-review-01-preflight-correction/VISUAL_REVIEW_01_CORRECTED.zip`
- `docs/qa/visual-review-01-preflight-correction/PREFLIGHT_CORRECTION_REPORT.md`
- `docs/PROJECT_STATUS.md` (section K appended)

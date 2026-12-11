# Maintenance 04.1 — Storage UI & data consistency hotfix

- Generated `2026-11-30 10:45:33`. Scope: UI layout + candidate explanation only.
- `STATUS=PASS`; `VISUAL_REVIEW_STATUS=PENDING`; `USER_ACCEPTANCE_STATUS=PENDING`.
- HEAD before/after: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` — unchanged. No commit, push, branch change, reset, clean or checkout overwrite.

## Files changed

- `v2/storage.html` — scoped CSS + Storage Manager render functions only.
- New QA/report tooling: `tools/m41_browser_qa.py`, `tools/m41_layout_probe.py`, `tools/m41_write_reports.py`.
- Reports/screenshots in `docs/maintenance/maintenance-04-1/`.

## 1. UI defects fixed

- **Overview cards**: human-readable unit (`1.57 GB`) now sits on a single nowrap line; exact byte count (`1,683,776,793 bytes`) is on a separate nowrap line. Tabular numerals and responsive `clamp()` font prevent mid-number wrapping; no ellipsis/cut digits.
- **QA candidate panel**: replaced the fixed `110px / 74px` three-column row with labelled responsive cards. Loại phát hiện, Owner/generator, Dung lượng thô, Đánh giá, Phạm vi, Lý do and Đường dẫn are all visible; fields stack with labels on narrow screens.
- **Archive list**: 21 projects now use a labelled grid, with size/file/status separated and stacked on narrow viewports.
- **Scope notice**: reads the real Maintenance 04 report and explains why the two figures differ; no fabricated numbers.

## 2. Candidate reconciliation

| Figure | Actual source | Meaning |
|---|---|---|
| `547,064 bytes` | `docs/maintenance/maintenance-04/storage-before-after.json` → `candidateBytes` | Lifecycle proposal: `138744` preview LRU + `408320` TTS `READ_ONLY_CANDIDATE`; render safe candidate `0`. Not a directory total, not executed cleanup. |
| `292941742 bytes` | `/v2/api/storage/candidates` → `UNKNOWN_DEPENDENCY` / `UNKNOWN_GENERATOR`, path `D:\AI-Motion-Studio-V2\tmp` | Raw scan of the whole `tmp` folder (667 files), `cleanupStatus=NOT_EVALUATED`, `action=MANUAL_REVIEW`. Matches `summary.residualTmp` and is already inside the Workspace total. |

**Conclusion: `DIFFERENT_SCOPE_NOT_SAME_DATA`.** The figures must not be added together and must not be forced to match. `SAFE_TO_CLEAN` production cleanup in Maintenance 04 was `0 bytes`; `tmp` remains `UNKNOWN` and untouched.

The candidates API checks `modules/voice/data/audio/preview`, while the preview lifecycle uses `audio/_preview`; this path mismatch was left unchanged and is recorded as a limitation.

## 3. API + Browser QA

- APIs `summary`, `candidates`, `archives`, `history`, `lifecycle` and manual refresh `?refresh=1` all returned real data; `scanStatus=OK`.
- Real Chrome on Windows with a QA-owned profile and a temporary owned server on port 8315. User server/Chrome were untouched.
- Screenshots: `before-desktop.png`, `before-tablet.png`, `before-mobile.png`, `after-desktop.png`, `after-tablet.png`, `after-mobile.png`.
- Layout probe at exact CSS viewports 1440×900, 1024×768 and 390×844: 0 overlapping fields, 0 clipped numbers, 0 horizontal overflow, 21 archive rows readable, scope explanation visible.
- Browser QA before/after: `PASS` / `PASS`. Console had no fatal errors. HTTP 200 alone was not treated as acceptance.
- Chrome headless clamps real windows to ~500 CSS px; the 390px check used a same-origin iframe forced to 390×844 CSS px.

## 4. Protection / regression

- No file was deleted or overwritten; `tmp`, `render`, `output`, `cache`, archives, voice models, `.venv`, Git history and both M5.8.2 MP4s are unchanged.
- Job `m4a053c819fcfa` was not read-modified, cancelled or restarted. Retention policy and ownership manifests unchanged.
- No full regression suite: only UI/CSS-related targeted checks and Storage APIs were run.

Evidence: `browser-qa.json` (after), `browser-qa-before.json`, `layout-probe-results.json`, `candidate-reconciliation.json`, `git-before-after.txt`, `maintenance-04-1-verification.json`.

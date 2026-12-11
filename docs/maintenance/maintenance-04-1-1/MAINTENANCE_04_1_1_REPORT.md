# Maintenance 04.1.1 — Mobile responsive final verification

- Generated: 2026-12-01 19:15:xx. Scope: Storage Manager responsive overflow only.
- **STATUS=PASS** — no horizontal overflow at 390×844, 1024×768 or 1440×900 CSS px; no important content hidden.
- `VISUAL_REVIEW_STATUS=PENDING`; `USER_ACCEPTANCE_STATUS=PENDING`.
- Git HEAD before/after: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` — unchanged.
- Staged after: none. No commit, push, branch change, reset, clean or checkout overwrite.

## 1. Preflight / preservation

Started 2026-12-01 19:05:57. Before: `git status --short` had 369 lines, staged empty. After: 373 lines, staged empty. All pre-existing M03/M04/M04.1 source and QA evidence was preserved. No file or directory was deleted or overwritten; only the scoped Storage Manager source and new QA/report artifacts were changed.

## 2. Exact overflow source

The overflow was reproduced with real Chrome on an owned server (port 8316) and QA-owned profile. The diagnosis measured `document.documentElement`, `document.body`, every element and text clipping. The baseline blank page at forced 390px reported `document {scrollWidth:390, clientWidth:390}`, proving the harness did not create the overflow.

**Root cause:** the shared `.timeline-row` used by Storage Manager's **lifecycle and history panels** had fixed columns `110px minmax(0, 1fr) 74px`. Its third `<span>` (74px) and long path/text strings overflowed the row; measured examples included `0 READ_ONLY_CANDIDATE` `121 > 74`, `m4a053c819fcfa: STALE_CONFIRMED` `94 > 74`, and history report paths up to `237 > 109` on mobile. The overflow propagated into `.shell-main`, `body` and `document.documentElement`. Header, project selector, runtime status, sidebar, overview grid, candidate cards, archive list and Storage panels themselves were inside the viewport; the off-canvas sidebar at `left:-224` is intentional. Shared `v2/shell.css` was **not** changed.

## 3. Fix applied

- `v2/storage.html`: replaced the fixed three-column `rows()` output used by lifecycle/history with a Storage-scoped `.storage-timeline-row` grid using `minmax(0, …)` columns, `overflow-wrap: anywhere`, left-aligned last field, and a single-column stack below 700px. No data is hidden; all labels and values remain visible.
- No whole-page `overflow-x: hidden`, no data/API/lifecycle/retention/TTS change.
- New QA tooling: `tools/m411_verify.py`, `tools/m411_baseline_probe.py`, `tools/m411_diagnose.py`.

## 4. Before / after measurements

| Viewport | Before document scroll/client | Before body scroll/client | After document scroll/client | After body scroll/client |
|---|---|---|---|---|
| 390×844 | 391 / 375 | 391 / 375 | 375 / 375 | 375 / 375 |
| 1024×768 | 1025 / 1009 | 1025 / 1009 | 1009 / 1009 | 1009 / 1009 |
| 1440×900 | 1433 / 1425 | 1433 / 1425 | 1425 / 1425 | 1425 / 1425 |

After: zero overflow elements and zero clipped text nodes at all three viewports. Candidate cards, 21 archive rows, overview numbers and the candidate scope explanation remain readable. Manual refresh `?refresh=1` returned HTTP 200 with real data; console had no fatal errors. HTTP 200 alone was not treated as acceptance.

Chrome headless clamps a real window to roughly 500 CSS px; exact 390px geometry was measured in a same-origin iframe forced to 390×844 CSS px. Before/after screenshots are stored as `before-*.png` and `*.png` (`mobile.png`, `tablet.png`, `desktop.png`) in this directory.

## 5. Regression / data protection

Targeted QA only: Storage APIs, DOM, geometry, console and screenshots. No full regression suite was needed because shared header/sidebar CSS was not modified. Protected hashes (character records, IIFE/slim bundles and M5.8.2 MP4) remain unchanged. `workspace/tmp` (`292,941,742 bytes`), render/output/cache data, archives, voice models, `.venv`, retention policy, ownership manifest, Render Manager lifecycle, TTS/audio and job `m4a053c819fcfa` were not deleted, modified, restarted or cancelled. Server 8312 and Voice Worker 8130 were not restarted.

Evidence: `responsive-verification.json`, `browser-qa.json`, `diagnostic-*.json`, `baseline.html`, `overflow-probe.html`, screenshots and `git-before-after.txt`.

# ACTION REVIEW CORRECTION — RECOVERY-05

- Date: 2026-12-04
- Corrects: `docs/qa/recovery-04-evidence-verification/ACTION_REVIEW_VERIFICATION.md` and the Action Review rows of `EVIDENCE_VERIFICATION_REPORT.md`.
- Historical files are not edited. This is an additive correction.
- Evidence: `R04_SCREENSHOT_HASH_AUDIT.json`, `R04_TIMELINE_DURATION_AUDIT.json`, `R04_PACKAGE_INTEGRITY.json`, `screenshots/`.

## 1. Corrected summary

| Field | RECOVERY-04 claim | Corrected result | Evidence |
|---|---|---|---|
| Speak duration | 2.75 s | **2.75 s confirmed** | `action-speak-analysis.json`; `speak()` ends at 2.25 + 0.5 |
| Point duration | 2.2625 s | **2.05 s** | `action-point-analysis.json`; `point()` ends at 1.5 + 0.55 |
| Speak seek screenshots differ | YES | **NO — all five share `c6c4748d…`** | actual SHA-256; `R04_SCREENSHOT_HASH_AUDIT.json` |
| Point seek screenshots differ | YES | **NO — all five share `a8e7fd4d…`** | actual SHA-256; `R04_SCREENSHOT_HASH_AUDIT.json` |
| Playback images | differ | Only `playback-1` differs; `playback-2` equals every seek frame | actual SHA-256 |
| Changed elements | 26 speak / 24 point | **recomputed 26 / 24, matches** | independent diff of `seek_samples` |
| Timeline exists/runs | YES | **YES** | `hasTl:true`, `paused:false`, time 0.244→0.411 and 0.184→0.309 |
| Visual/user acceptance | NOT VERIFIED | **still PENDING_USER** | no human review |
| Console clean | YES | **only says no `console.error`/uncaught exception in the capture window** | `chrome_run.py` logging |
| Failed network | none | **NOT_VERIFIED — network capture was not enabled** | `chrome_run.py` requires `--offline` |

## 2. Screenshot correction (material)

The RECOVERY-04 seek screenshots are duplicates. This is a capture defect, not evidence that the animation is static.

- All five `speak-seek-*.png` = `c6c4748df5ba75cb740c11ecf7f50ca5bde1327f6e51323aa6ddd874495996a1`.
- All five `point-seek-*.png` = `a8e7fd4d0a3a5761b337fd7498ca3f1ebaacf45ce047f6908a73248a555f614e`.
- `speak-playback-2` and `point-playback-2` equal the seek frames.
- `speak-playback-1` and `point-playback-1` differ only because the page status banner had not settled yet.

Root cause: `tools/_tmp_recovery04_speak_point.py` used `Page.captureScreenshot` on the full 1366×768 viewport. `#actionPreview` is inside the left actions panel (`v2/scene.html:427`) and was outside the captured region. The visible composition preview is a different timeline; it did not change, so the saved pixels did not change.

A corrected capture was performed in this task: pause the existing timeline, seek to 0/25/50/75/100 %, call `rig.render()`, scroll `#actionPreview` into view, wait 500 ms, then capture. New hashes:

| Action | 0 % | 25 % | 50 % | 75 % | 100 % |
|---|---|---|---|---|---|
| speak | `4c2493ee…` | `1252bf60…` | `073a3588…` | `de34fd6f…` | `4c2493ee…` |
| point | `d6b3a30b…` | `1bea0a2a…` | `26c74a55…` | `8947e82d…` | `d6b3a30b…` |

Seek 0 % and 100 % are identical by design: both timelines start and end at the rest pose and the sequence breathing overlay fades to zero at both endpoints. The intermediate frames differ, which is the evidence RECOVERY-04 claimed but did not have. Full hashes are in `R04_SCREENSHOT_HASH_AUDIT.json`.

## 3. Duration correction

`tools/action-catalog.json` contains one step for each action:

- `speak`: `[["speak", "Xin chào các bạn, hôm nay chúng ta khám nhé.", 2.2]]`
- `point`: `[["point", { "x": 380, "y": 190 }]]`

`v2/scene.html:previewAction()` passes `row.steps` directly to `sequence(rig, steps, { gap: 0.08 })`. There is no `buildSteps()` in the repository. With a single step, the gap is not followed by another step and does not extend the timeline.

Source arithmetic:

- `speak()` calls `#khep(t, 0.5, dur + 0.05)` with `dur = 2.2` → ends at **2.75 s**.
- `point()` calls `#khep(t, 0.55, 1.5)` → ends at **2.05 s**.

The observed JSON timeline durations are exactly 2.75 s and 2.05 s. `2.2625` occurs only in the RECOVERY-04 reports and their generator script; no runtime, catalog, or sample JSON supports it. It is corrected to **2.05 s**.

The RECOVERY-04 claim that speak used `rest 0.2 → express happy 0.8 → speak 2.2 → rest 0.4` is also false. That chain with `gap 0.08` would run at least 4.39 s, not 2.75 s. The same applies to the claimed point rests.

## 4. Seek vs playback — keep the levels separate

| Level | Speak | Point | Basis |
|---|---|---|---|
| Timeline created | YES | YES | `hasTl:true`, `actionId` |
| Timeline seeked to 0/25/50/75/100 % | YES | YES | `seek_samples` times `[0, 0.6875, 1.375, 2.0625, 2.75]` / `[0, 0.5125, 1.025, 1.5375, 2.05]` |
| SVG attributes change | YES | YES | 26 / 24 elements recomputed |
| Pixels change at intermediate seek | YES (corrected capture) | YES (corrected capture) | new PNG hashes |
| Playback advances | YES | YES | 0.244→0.411 s, 0.184→0.309 s, `paused:false` |
| Full continuous playback watched | NOT_VERIFIED | NOT_VERIFIED | only two samples per action |
| Motion semantically correct / visually good | PENDING_USER | PENDING_USER | no human review |
| User accepted | PENDING_USER | PENDING_USER | no acceptance |

`paused:true` in seek samples is the intentional sampling state. It must not be read as "timeline does not run", and `paused:false` in two playback samples must not be read as "playback is good".

## 5. Changed elements — what the count does and does not mean

The 26 / 24 counts are reproducible from `seek_samples` and match the analysis JSON. However:

- The sequences last 2.75 s and 2.05 s; `sequence()` enables a breathing/sway overlay when duration > 1.5 s (`runtime/index.js:551-555`). Elements such as `ao`, `suon`, `sau`, `than`, `sauChan` are partly driven by that overlay, not by the action alone.
- For speak, 8 of 26 changed elements differ between 0 % and 100 %; the other 18 return to the start. For point, only 2 of 24 differ end-to-start; 22 return.
- Changed SVG attributes are not a measure of visual quality, semantic correctness, or user acceptance.

Because the actual handler uses a single `speak` step, the changes cannot be attributed to a `rest → express happy → speak → rest` chain in this evidence. That caution only applies to a caller that actually builds such a chain.

## 6. Console and network scope

- `speak-console.errors.txt` and `point-console.errors.txt` are 0 bytes. `chrome_run.py` writes only `Runtime.exceptionThrown` and `console.error` events to this file. Empty means **no such events were recorded during the capture window**. It does not mean "no console messages of any level" and does not cover the whole browser session.
- `speak-network.json` and `point-network.json` contain `[]`. `chrome_run.py` enables the Network domain only when `--offline` is passed (`tools/chrome_run.py:147`, `--network-log` help at line 99). RECOVERY-04 did not pass `--offline`, so the Network domain was not enabled. `[]` means **no network events were captured**, not "no requests" and not "no failed requests". Correct status: `NOT_VERIFIED`.
- The new RECOVERY-05 capture reuses the same tooling and therefore has the same network limitation. Its console log is again empty; only the same narrow claim is supported.

## 7. Corrected conclusion

- Speak/point timeline creation, seeking, SVG state change, and intermediate pixel change on seek have technical evidence.
- Pixel change is now demonstrated by a corrected capture, not by the duplicate RECOVERY-04 screenshots.
- Visual quality, semantic correctness, and user acceptance remain **PENDING_USER**. No PASS is claimed.

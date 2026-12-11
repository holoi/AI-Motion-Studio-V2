# VISUAL REVIEW 01 — Single Session

- Date prepared: 2026-12-04
- Workspace: `D:\AI-Motion-Studio-V2`
- Branch / HEAD: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Session status: **PENDING_USER**
- Source code modified: **NO**
- RECOVERY-01..05 evidence modified: **NO** (read-only references plus a new supplemental capture directory)

## 1. Objective

Run one human visual review session covering the motion items that are still blocked by
`PENDING_USER`, and record an accept/reject verdict per item. This document prepares the
session; it does not judge the motion and does not convert any item to PASS.

## 2. Items in scope

| # | Item | Area | Static evidence | Live surface | Status |
|---|---|---|---|---|---|
| 1 | Speak | Scene action preview | RECOVERY-05 corrected frames 0/25/50/75/100% | Scene Studio → Hành động | **PENDING_USER** |
| 2 | Point | Scene action preview | RECOVERY-05 corrected frames 0/25/50/75/100% | Scene Studio → Hành động | **PENDING_USER** |
| 3 | Happy | Scene expression preview | VISUAL-REVIEW-01 peak/settle captures | Scene Studio → Biểu cảm | **PENDING_USER** |
| 4 | Sad | Scene expression preview | VISUAL-REVIEW-01 peak/settle captures | Scene Studio → Biểu cảm | **PENDING_USER** |
| 5 | Angry | Scene expression preview | VISUAL-REVIEW-01 peak/settle captures | Scene Studio → Biểu cảm | **PENDING_USER** |
| 6 | Surprised | Scene expression preview | VISUAL-REVIEW-01 peak/settle captures | Scene Studio → Biểu cảm | **PENDING_USER** |
| 7 | Wave | Character Library | RECOVERY-02 frames 0/25/50/75/100% (approx.) | Character Library preview | **PENDING_USER** |
| 8 | Nod | Character Library | RECOVERY-02 frames 0/25/50/75/100% (approx.) | Character Library preview | **PENDING_USER** |
| 9 | Wave | Character Builder | VISUAL-REVIEW-01 frames at 0/400/800/1200/1700 ms | Character Builder preview | **PENDING_USER** |
| 10 | Nod | Character Builder | VISUAL-REVIEW-01 frames at 0/400/800/1200/1700 ms | Character Builder preview | **PENDING_USER** |

`neutral` is deliberately **not** in this session. Its semantics (reset state vs expression) and
its missing catalog/UI mapping are unresolved; it remains `MISSING_IN_UI / NOT_IMPLEMENTED`.

## 3. How to run the session

Open the single-page review console:

`docs/qa/visual-review-01/VISUAL_REVIEW.html`

It contains every static frame, the live-preview instructions, and a verdict form that
generates a JSON result block to paste back into the chat.

### 3.1 Live surfaces

The QA server was already running on `127.0.0.1:8392` and returned HTTP 200 for all three pages:

- Scene Studio: `http://127.0.0.1:8392/v2/scene.html`
- Character Library: `http://127.0.0.1:8392/v2/library.html`
- Character Builder: `http://127.0.0.1:8392/v2/builder.html`

If the server is not running, start it from the workspace root with `python tools/serve.py`
(it serves `127.0.0.1:8392`).

### 3.2 Speak / Point (Scene Studio)

1. Open Scene Studio and select the left tab **Hành động**.
2. Type `speak` (or `point`) in the action search field.
3. Click **Xem trước** on the matching action row.
4. Watch the full preview; use **Phát**, **Tạm dừng**, **Restart** to re-check playback.
5. Confirm the status text shows `Đang phát: speak` / `Đang phát: point` and that the
   character actually moves (no idle fallback).

### 3.3 Expressions (Scene Studio)

1. Open Scene Studio and select the left tab **Biểu cảm**.
2. Click **Xem trước** next to Happy, Sad, Angry and Surprised.
3. Judge whether the face is readable and distinct, whether the transition settles cleanly,
   and whether the preview framing is acceptable.
4. Known UI limitation: the small expression preview shows the upper face only; the mouth
   area is cropped by the preview box. Use the live preview and record the cropping as a
   defect if it prevents acceptance.

### 3.4 Library (Wave / Nod)

1. Open Character Library.
2. Select the default character card (the selected card shows the preview on the right).
3. Click **Wave**, then **Nod** in the preview action controls.
4. Judge the gesture, the return to rest, and whether any limb clips through the body.

### 3.5 Builder (Wave / Nod)

1. Open Character Builder.
2. Select/open the default human character so the preview rig is mounted.
3. Click **Wave**, then **Nod** in the preview action controls.
4. Judge at full-body scale; the supplemental captures use a 1440×1200 viewport so the
   entire character is visible.

## 4. Static evidence

All hashes, sizes and PNG dimensions are in `EVIDENCE_INDEX.json`.

### 4.1 Speak / Point — corrected seek frames

Source: `docs/qa/recovery-05-evidence-correction/screenshots/`.

| Action | 0% | 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|
| speak | `speak-seek-000-corrected.png` | `speak-seek-025-corrected.png` | `speak-seek-050-corrected.png` | `speak-seek-075-corrected.png` | `speak-seek-100-corrected.png` |
| point | `point-seek-000-corrected.png` | `point-seek-025-corrected.png` | `point-seek-050-corrected.png` | `point-seek-075-corrected.png` | `point-seek-100-corrected.png` |

These are the corrected RECOVERY-05 frames. 0% and 100% are identical by design (the actions
start and end at rest; the breathing overlay fades to zero at both ends). The 25/50/75%
intermediate frames differ. The frames are seek samples, not a continuous recording.

### 4.2 Expressions — supplemental captures

Source: `docs/qa/visual-review-01/screenshots/expressions/`.

| Expression | Peak (~400 ms) | Settle (~1200 ms) |
|---|---|---|
| happy | `happy-peak.png` | `happy-settle.png` |
| sad | `sad-peak.png` | `sad-settle.png` |
| angry | `angry-peak.png` | `angry-settle.png` |
| surprised | `surprised-peak.png` | `surprised-settle.png` |

These captures are supplemental and were taken at 1440×1200 to expose more of the page.
The expression preview box still crops the lower face. They are reference frames, not a
substitute for the live preview.

### 4.3 Library — Wave / Nod

Source: `docs/qa/recovery-02-character-preview/screenshots/`.

| Action | 0% | 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|
| wave | `library-wave-0.png` | `library-wave-25.png` | `library-wave-50.png` | `library-wave-75.png` | `library-wave-100.png` |
| nod | `library-nod-0.png` | `library-nod-25.png` | `library-nod-50.png` | `library-nod-75.png` | `library-nod-100.png` |

The percentages are labels from the original RECOVERY-02 capture; the frames were sampled
by time, not by exact timeline progress.

### 4.4 Builder — Wave / Nod

Source: `docs/qa/visual-review-01/screenshots/builder/`.

| Action | 0 ms | 400 ms | 800 ms | 1200 ms | 1700 ms |
|---|---|---|---|---|---|
| wave | `builder-wave-0.png` | `builder-wave-400.png` | `builder-wave-800.png` | `builder-wave-1200.png` | `builder-wave-1700.png` |
| nod | `builder-nod-0.png` | `builder-nod-400.png` | `builder-nod-800.png` | `builder-nod-1200.png` | `builder-nod-1700.png` |

These are new supplemental captures at 1440×1200. The original RECOVERY-02 builder frames
at 1366×768 cropped the body; these frames show the full character.

### 4.5 Watch points (not verdicts)

- Library Wave 100% and Builder Nod 0 ms show the arm in a raised position. Check in live
  playback whether the action returns to rest; if it does not, record a `REJECTED` defect.
- The expression preview crops the lower face. Judge whether this framing alone blocks
  acceptance or whether the expression is still readable.
- Speak/Point static frames are full-page screenshots; the action preview is small. Use the
  lightbox and live preview before deciding.

## 5. Acceptance criteria

For each item, judge all of the following:

1. The motion is visible and starts without an idle fallback.
2. The motion matches the label (speak gesture, point gesture, facial expression, wave, nod).
3. The pose is anatomically/visually acceptable; no severe clipping or broken deformation.
4. The motion returns to a stable rest pose (or holds a deliberate final pose).
5. The preview controls and status text reflect what is happening.

A single `REJECTED` verdict must include a concrete defect note: what is wrong, where it is
seen (live and/or which frame), and whether it blocks acceptance.

## 6. Recording results

Use the form in `VISUAL_REVIEW.html`. It produces JSON in this shape:

```json
{
  "review_session": "VISUAL-REVIEW-01",
  "status": "SUBMITTED",
  "reviewer": "...",
  "reviewed_at": "...",
  "items": [
    {
      "id": "speak",
      "verdict": "ACCEPTED | REJECTED | NEEDS_REVIEW",
      "defect": "",
      "notes": ""
    }
  ]
}
```

Alternatively, edit `VISUAL_REVIEW_RESULTS.template.json` directly. Until a human submits
results, the repository status stays `PENDING_USER` for every item in this session.

Do **not** convert an automated hash/state check into visual acceptance. Do **not** mark an
item PASS because the timeline exists, because a screenshot hash differs, or because the
console log is empty.

## 7. After the review (not part of this preparation)

Only after the user submits judgments:

1. Classify each `REJECTED` item by function (pose, timing, facial rig, preview UI, catalog).
2. Identify the technical root cause with source/evidence references.
3. Propose a fix order and estimate which items are quick fixes vs runtime work.
4. Decide the first technical candidate: M5.11 root velocity / double-support, or an explicit
   M5.14 tolerance policy. Do not tune gait or the validator merely to improve the metric.
5. Plan project completion with the remaining `PENDING_USER` items and regressions.

No source/runtime change is authorized by this document.

## 8. Provenance and verification

- Supplemental captures were taken with `tools/chrome_run.py` against the existing QA server
  `127.0.0.1:8392` at 1440×1200, with console/error logs captured in `capture/`.
- Capture exit code: `0`; `CHROME_RUN_FUNCTIONAL_STATUS=PASS` for the expression/builder
  captures and the console verification; error logs are 0 bytes.
- RECOVERY-05 evidence was re-hashed against its manifest: 23/23 files match, 0 mismatches.
- EVIDENCE_INDEX.json lists every review asset (PNGs, capture steps/logs, console screenshots)
  with SHA-256, byte size and PNG dimensions.
- The review console was loaded over HTTP in headless Chrome: 38 gallery frames, 10 review
  rows, 0 console errors. The form produced `DRAFT` for one verdict, `READY_TO_SUBMIT` for
  all ten, and reset back to `PENDING_USER`; the JSON output parsed successfully.
- This preparation did not modify `runtime/`, `v2/`, `characters/`, `dist/`, `modules/`,
  motion tools, catalogs, rigs, voice/audio/MP4, or any RECOVERY-01..05 evidence.
- No commit, push, reset, clean, restore or checkout was performed.

## 9. Current conclusion

**PARTIAL — session prepared, human review not yet performed.** All ten items remain
`PENDING_USER`. No visual PASS, user acceptance, or defect classification is claimed.

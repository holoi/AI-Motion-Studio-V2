# VISUAL REVIEW 01 — PRE-FLIGHT CORRECTION PACKAGE

Prepared: 2026-12-04
Workspace: `D:/AI-Motion-Studio-V2`
Branch / HEAD: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (unchanged)

## Open the review

1. Open `VISUAL_REVIEW_CORRECTED.html` directly in a browser.
2. Optionally run the project QA server for live preview:

   ```bash
   cd D:/AI-Motion-Studio-V2
   python tools/serve.py 8392
   ```

3. Live links in the page point to `http://127.0.0.1:8392/v2/...`.

No verdict is pre-filled. All 10 items start as `PENDING_USER`.

## Evidence in this package

- **Speak / Point** — RECOVERY-05 corrected seek frames at 0/25/50/75/100%, copied byte-for-byte. Originals remain untouched.
- **Expressions** — runtime SVG rasterized at 512x512 using the full face viewBox, at 50% timeline. The Scene Studio preview still clips the lower face; the UI limitation screenshot is included. This is a review-tool limitation, not an animation PASS.
- **Library Wave/Nod** — recaptured with exact timeline progress 0/25/50/75/100% (Default plain adult).
- **Builder Wave/Nod** — recaptured with exact timeline progress 0/25/50/75/100%. The old pre-click Nod frame that showed Wave is retired and is not in this package.

Every frame has a metadata JSON with action, character/profile, timeline progress/time/duration, paused state, viewport, crop, screenshot SHA-256, and SVG signature when available.

## Form semantics

- `PENDING_USER — DRAFT`: 0 verdicts.
- `DRAFT — n/10`: missing verdicts.
- `READY_TO_SUBMIT — a ACCEPTED / r REJECTED / n NEEDS_REVIEW`: all 10 verdicts present. This does **not** mean all items passed.
- `REJECTED` requires a defect note. Export is blocked and the JSON box is cleared while any REJECTED item lacks a defect.
- Reset returns every item to `PENDING_USER` and clears the local draft.
- The generated JSON is the same review schema, with documented added summary/state fields.

## Integrity

`PACKAGE_MANIFEST.json` lists every package file with size, SHA-256, source evidence, location (`package`), and purpose. The ZIP CRC and extracted file hashes were tested after packaging. No image was edited; no source, runtime, or RECOVERY-01..05 evidence was modified.

## Status boundary

This package prepares a review session only. It does not promote any animation, expression, page, validator, or milestone to PASS. User acceptance remains `PENDING_USER`.

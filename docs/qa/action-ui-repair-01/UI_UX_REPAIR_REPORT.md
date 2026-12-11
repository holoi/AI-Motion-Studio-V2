# UI / UX REPAIR REPORT — ACTION & UI REPAIR 01

**Date:** 2026-12-04  
**Screens:** Scene & Action Studio, Character Library, Character Builder, Scene Expressions  
**Viewports:** 1440×1000, 1366×768, 1920×1080  
**Verdict:** UI cleanup applied and browser-checked. Visual Review and User Acceptance remain **PENDING**.

## 1. Scene & Action Studio

### Before

- Duplicate title treatment: eyebrow “SCENE & ACTION STUDIO” plus H1 “Scene & Action Studio”.
- A long technical/marketing paragraph occupied the top of the page.
- A static guidance banner (“Đã nạp … action …”) was shown regardless of the real state.
- Action rows could overflow; the timeline could take too much vertical space.
- Scene preview column could be narrower than the requested 52–58%.

### Changes

| Issue | Repair | Evidence |
|---|---|---|
| Duplicated eyebrow + title | Removed the eyebrow; kept one H1. | `screenshots/after/scene-actions-1440x1000.png` |
| Long top description | Moved the description into the H1 `title` tooltip; the page no longer spends three lines on it. See [v2/scene.html:15](file:///D:/AI-Motion-Studio-V2/v2/scene.html#L15). | Same screenshot |
| Static guidance banner | Replaced with a real loaded-count notice from `state.library.counts`; later action/expression previews replace it with the real current state. | `screenshots/after/scene-actions-1440x1000.png`, `scene-expressions-1440x1000.png` |
| Column proportions | Grid changed to `minmax(260px, 22%) minmax(0, 1fr) minmax(240px, 22%)`. At 1440 the center preview is about 54%; at 1920 about 56%. See [v2/shell.css:219](file:///D:/AI-Motion-Studio-V2/v2/shell.css#L219). | 1440/1366/1920 screenshots |
| Timeline height | `clamp(220px, 26vh, 280px)`; at 1366×768 it is about 220 px, at 1920×1080 about 280 px. See [v2/shell.css:257](file:///D:/AI-Motion-Studio-V2/v2/shell.css#L257). | Same |
| Action rows | `flex-wrap: wrap`; the preview reason tag and buttons stay readable instead of forcing horizontal overflow. See [v2/shell.css:247](file:///D:/AI-Motion-Studio-V2/v2/shell.css#L247). | `screenshots/after/scene-actions-1366x768.png` |
| Preview count | The actions panel now reports `previewable/total` and explains that context-gated rows remain addable with **+ Shot**. | Screenshot and matrix |
| Expression preview | Face view is padded and centered in the preview rather than showing a tiny head; aspect changed from 400×240 to 400×300. | `screenshots/after/scene-expressions-1440x1000.png` |
| Favicon noise | Declared an inline empty favicon; removes the recurring 404 from browser evidence. | Network/resource count |

### Preserved behavior

- Save/dirty label, **Lưu**, **Mới**, **Mở**, **Import JSON**, **Xuất Scene**, **Xuất Project**.
- **Kiểm tra**, **Dựng composition**, **Xem lại**, **Xuất MP4**.
- Undo/redo, warnings, confirmations, and error states.
- Timeline transport and real render status.
- No static guidance text was replaced by a fake success banner.

### 1366×768 observation

The center preview remains usable at about 54% width and the timeline is about 220 px. The right inspector is intentionally scrollable inside its panel; at this height only its upper fields are visible without scrolling. This is a viewport limit, not hidden data. Save/dirty/validate controls remain reachable in the toolbar.

## 2. Character Library

- Removed the duplicate eyebrow “CHARACTER LIBRARY” and the long instruction paragraph.
- The full help text now lives in the H1 `title` attribute. See [v2/library.html:15](file:///D:/AI-Motion-Studio-V2/v2/library.html#L15).
- Kept the search/filter row, character grid, preview, action strip, save/dirty controls, and trash workflow.
- The action strip now benefits from the repaired `play()` mappings: `speak` no longer produces `text.trim is not a function`; `point` and the other human actions play their real timelines.
- Screenshot: `screenshots/after/library-actions-1440x1000.png` (human, six actions, no error notice).

## 3. Character Builder

- Removed the duplicate eyebrow “UNIVERSAL CHARACTER BUILDER” and the long technical paragraph from the visible header; the explanation is now the H1 tooltip. See [v2/builder.html:15](file:///D:/AI-Motion-Studio-V2/v2/builder.html#L15).
- Kept mode selector, preview, inspector, sliders, colors, outfit controls, and save/return actions.
- Action strip now:
  - stops the previous rig timeline before replacing the preview;
  - sets `_rig` for the direct anthropomorphic branch;
  - disables `pawAtCone` with the cone reason;
  - disables `standUp` for dogs (rest standing) and `sitDown` for cats/rabbits (rest seated);
  - shows the lock count in the species note.
- Screenshots: `builder-top-1440x1000.png`, `builder-actions-1440x1000.png`, `builder-dog-actions-1440x1000.png`.

## 4. Expressions

- Scene expressions remain editable and previewable.
- The expression preview gets a padded face framing; `happy` was captured in the after screenshot.
- The expression list remains reachable by scrolling the left panel. No expression semantics or mood catalog were changed.
- Screenshot: `scene-expressions-1440x1000.png`.

## 5. Evidence

### Before

- `screenshots/before/scene-actions.png`
- `screenshots/before/library-actions.png`
- `screenshots/before/builder-actions.png`

### After

- `screenshots/after/scene-actions-1440x1000.png`
- `screenshots/after/scene-actions-1366x768.png`
- `screenshots/after/scene-actions-1920x1080.png`
- `screenshots/after/library-actions-1440x1000.png`
- `screenshots/after/library-actions-1366x768.png`
- `screenshots/after/builder-top-1440x1000.png`
- `screenshots/after/builder-actions-1440x1000.png`
- `screenshots/after/builder-dog-actions-1440x1000.png`
- `screenshots/after/scene-expressions-1440x1000.png`

The before/after screenshots are supporting evidence, not the sole proof of action behavior. Action behavior is evidenced by timeline durations and state/DOM samples in the audit and regression JSON files. No two-hash comparison alone is used as a PASS condition.

## 6. Not changed / not claimed

- No M5.15 milestone was created.
- No full-workspace refactor or full-workspace backup was made.
- No save/build/render state was faked to make the page look complete.
- Scene build composition remains blocked in this environment (see runtime report); the UI still exposes the real buttons and real error state.
- Visual Review PASS and User Acceptance PASS are **not** claimed. All visual items remain `PENDING_USER`.

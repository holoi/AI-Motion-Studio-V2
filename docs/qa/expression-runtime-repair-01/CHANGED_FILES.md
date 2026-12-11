# CHANGED FILES — EXPRESSION RUNTIME REPAIR 01

**Date:** 2026-12-04  
**HEAD:** `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` (unchanged)  
**No commit, no push, no reset, no clean, no destructive restore/checkout.**

## 1. Source files changed by this task

| File | Change | Task status |
|---|---|---|
| `runtime/rig-svg.js` | Added `UI_EXPRESSIONS`, `EXPRESSION_FACE_CHANNELS`, `supportsExpression()`, persistent `setExpression()`; fixed blink to reopen to `NGHI.matY`. | IMPLEMENTED / TECHNICAL PASS |
| `runtime/rig-thu.js` | Added native pet `surprised`, `UI_EXPRESSIONS`, `supportsExpression()`, `setExpression()`. | IMPLEMENTED / TECHNICAL PASS |
| `v2/shared.js` | Added shared `UI_EXPRESSIONS`, labels, expression-timeline cleanup, and `applyExpression()` with support/rig checks and stale-action handling. | IMPLEMENTED / TECHNICAL PASS |
| `v2/library.html` | Added separate **Biểu cảm** group, five-button renderer, active/support state, character-change reset, shared apply call. | IMPLEMENTED / TECHNICAL PASS |
| `v2/builder.html` | Added separate **Biểu cảm** group, preview-only note, five-button renderer, re-apply after re-render, mode/species/profile/new resets, shared apply call. | IMPLEMENTED / TECHNICAL PASS |
| `v2/shell.css` | Added active style for expression buttons. | IMPLEMENTED / VISUAL REVIEW PENDING |
| `docs/PROJECT_STATUS.md` | Appended truthful status section for this repair. | DOCUMENTED |
| `docs/qa/expression-runtime-repair-01/**` | New evidence folder and reports. | EVIDENCE |

### Key locations

- Humanoid API: `runtime/rig-svg.js:3303`, `:3308`, `:3316`; blink fix `:2737`.
- Pet API: `runtime/rig-thu.js:2819`, `:2826`, `:2829`.
- Shared API: `v2/shared.js:368`, `:377`, `:389`.
- Library UI: `v2/library.html:50`, `:197`, `:209`, `:251`.
- Builder UI: `v2/builder.html:48`, `:340`, `:551`, `:600`, `:621`, `:668`, `:680`.
- Active style: `v2/shell.css:129`.

## 2. Files intentionally not changed

| Area | Reason |
|---|---|
| `runtime/index.js` | No factory/API change needed for expression runtime. |
| `characters/v2-records.js` | No character/profile data or schema change. |
| `v2/scene.html` | Scene expression behavior was only verified, not modified. Scene catalog remains 12 moods without neutral. |
| `dist/character.iife.js`, `dist/character.slim.js` | Not rebuilt for this task; V2 pages import `runtime/index.js` → live rig source. |
| Action catalog / presets / voice / validators / M5.12–M5.14 | Out of scope and untouched. |
| `v2/render/**`, scene/project/audio/video assets | Untouched. |

## 3. Pre-existing working-tree modifications

At the start and end of this task the worktree already contained unrelated tracked modifications from earlier work. They were preserved and not refactored:

`characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, `docs/M5_CHATGPT_WEB_HANDOFF.md`, `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `runtime/index.js`, `runtime/rig-svg.js`, `runtime/rig-thu.js`, `tools/serve.py`, `v2/builder.html`, `v2/library.html`, `v2/scene.html`, `v2/shared.js`, `v2/shell.css`, `v2/storage.html`.

Some of these files (notably `runtime/rig-svg.js`, `v2/shared.js`, `v2/library.html`, `v2/builder.html`, `v2/shell.css`) also contain expression-task hunks. Pre-existing gait/action/UI hunks in the same files were not rewritten. The after snapshot records 16 tracked modified files and 1,914 untracked files; see `GIT_SNAPSHOT_AFTER.txt`.

## 4. Evidence files created

| Path | Contents |
|---|---|
| `GIT_SNAPSHOT_BEFORE.txt` | branch/HEAD/status before repair |
| `GIT_SNAPSHOT_AFTER.txt` | branch/HEAD/status after repair |
| `capture/library-expressions.*` | Library five-rig expression capture |
| `capture/library-transitions.stdout.json` | pre-fix transition run retained |
| `capture/library-transitions-postfix.*` | post-fix transition/action run |
| `capture/library-actions-retest.*` | focused six-action retest |
| `capture/builder-expressions.*` | Builder five-rig expression capture |
| `capture/builder-transitions.*` | Builder transition/config/reset run (includes test-selector stop) |
| `capture/builder-pet-anthro-actions.*` | focused pet/anthro action + final neutral run |
| `capture/library-happy-playback.*`, `capture/builder-happy-playback.*` | measured expression playback frames |
| `capture/scene-expressions-v2.*` | valid Scene four-mood preview run |
| `capture/scene-expressions.*` | earlier null-host probe, retained but not used as proof |
| `capture/scene-action-controls.*` | Scene Play/Pause/Resume/Restart |
| `screenshots/before/` | pre-repair states |
| `screenshots/after/library/`, `screenshots/after/builder/` | five rigs × six states + playback frames/contact sheets |
| `screenshots/after/scene/` | valid `-v2` frames plus earlier probe frames |
| `dom/library-human-and-cat-face.json` | human and pet SVG/DOM samples |
| `dom/scene-preview-face.json` | Scene transient states |
| `metrics/face-pixel-metrics.json` | neutral face crop 0-diff and expression pair metrics |
| `logs/` | per-run error logs (zero-byte final runs) and network logs (`[]` offline) |
| `EXPRESSION_CAPABILITY_MATRIX.md` | runtime × page capability matrix |
| `EXPRESSION_RUNTIME_REPAIR_REPORT.md` | root causes, implementation, neutral exactness |
| `EXPRESSION_REGRESSION_REPORT.md` | test-by-test regression results |
| `CHANGED_FILES.md` | this file |
| `MANIFEST.json` | names, sizes, SHA-256 of evidence files |

## 5. Constraints observed

- No `git reset`, `git clean`, `git restore`, destructive checkout, commit, or push.
- No deletion/overwrite of pre-existing RECOVERY/Visual Review/ACTION evidence.
- Pre-fix Library transition and Scene probe files were retained rather than overwritten.
- No character/profile/scene/project/audio/video/resource deletion.
- No wide refactor, no schema change, no catalog change.
- No M5.12/M5.13/M5.14 source change.
- No M5.15 milestone created.
- No Visual Review or User Acceptance PASS claimed.
- `PROJECT_ROADMAP_TO_COMPLETION.md` was not found; it was not invented.

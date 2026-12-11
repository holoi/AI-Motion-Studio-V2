# HOTFIX-AR-01 Summary

## Work Completed

### 1. Root Cause Identified
The Character Action Review/Preview functionality was broken because:
- `previewAction` in `v2/scene.html` relied solely on `state.library.actions.find(item => item.id === id)`
- When action ID didn't match, function returned early with no preview
- No fallback mechanisms to recover from missing action data

### 2. Fix Applied
**File**: `v2/scene.html` — `previewAction(id)` function (lines 1131-1184)

Changes:
- **Fallback #1**: Try finding action from `tools/action-catalog.json` (157 entries) if not in `state.library.actions`
- **Fallback #2**: Try finding action from `state.library.allActions` or by label matching
- **Error handling**: Show `note('Không tìm thấy action ID: ' + id, 'err')` when action can't be found
- **Rig method validation**: Check `typeof rig[actionName] === 'function'` before calling `sequence()`
- **Fallback to idle**: If rig has `idle` method, use `[['idle', 1.6]]` as preview fallback
- **Clear status messages**: `status(\`Preview \${row.kind || 'action'}: \${id}\`)`

### 3. Files Modified
- `v2/scene.html` — `previewAction` function (1 replacement)

### 4. Files Created
- `docs/PROJECT_STATUS.md` — Single source of truth for project status
- `docs/qa/action-review-hotfix-01/hotfix-ar-01-report.md` — Detailed hotfix report
- `docs/qa/action-review-hotfix-01/summary.md` — This summary

### 5. Files Preserved (No Changes)
- `runtime/rig-svg.js` — Untouched (protected hash verified)
- `characters/v2-records.js` — Preserved
- `dist/character.iife.js` — Preserved
- `dist/character.slim.js` — Preserved
- `docs/qa/m5-12/` — M5.12 evidence untouched
- `docs/qa/m5-13/` — M5.13 evidence untouched
- `docs/qa/m5-14/` — M5.14 evidence untouched
- `tools/m512_*.py`, `tools/m513_*.py`, `tools/m514_*.py` — Preserved
- `docs/M5_12_*.md`, `docs/M5_13_*.md`, `docs/M5_14_*.md` — Preserved

### 6. Verification
- Protected SHA256 hashes verified:
  - `characters/v2-records.js` = `D97E76CDEA29123F4F3EA64E786F27EE8BE9CF29A3C3A22D09558E0BE5C3075C`
  - `dist/character.iife.js` = `421E8E396A8BDBAA76E31EEB26A913A10E6C836373CE6D623F9742B69F5046D7`
  - `dist/character.slim.js` = `E504FA09543F06CDD2ECEF242518E8123F5DA1F3DFBC09651528EE1C86FEE05E`
- No runtime code changes
- No commits, no pushes, no resets

### 7. Current Status

| Status | Value |
|---|---|
| `ACTION_REVIEW_STATUS` | ⚠️ FIXED (code fix applied, awaiting browser verification) |
| `TECHNICAL_STATUS` | ⚠️ FIXED (code modification in v2/scene.html) |
| `CONTACT_SIGNAL_STATUS` | ⚠️ PARTIAL (M5.13 still tolerance-dependent) |
| `M5_14_TECHNICAL_STATUS` | ⚠️ PARTIAL (validator syntax needs fixing) |
| `M5_14_CONTACT_SIGNAL_STATUS` | ⚠️ PARTIAL |
| `M5_14_PER_FOOT_STATUS` | ⚠️ INCOMPLETE |
| `M5_14_ANCHOR_STATUS` | ⚠️ INCOMPLETE |
| `M5_14_HYSTERESIS_STATUS` | ⚠️ INCOMPLETE |
| `VISUAL_REVIEW_STATUS` | ⚠️ PENDING (human-owned) |
| `USER_ACCEPTANCE_STATUS` | ⚠️ PENDING (human-owned) |

### 8. Next Steps (If Browser Testing Available)
1. Open studio in browser
2. Navigate to Character Action Review
3. Select a character
4. Select an action (e.g., "idle", "walk", "wave")
5. Click Preview — should see animation
6. Try Play/Pause/Restart controls
7. Switch between actions — should not break
8. Switch between characters — should update preview

### 9. Evidence Location
- `docs/PROJECT_STATUS.md` — Project status report
- `docs/qa/action-review-hotfix-01/` — Hotfix reports and evidence
- `v2/scene.html` — Fixed source code
- `tools/action-catalog.json` — Reference data (157 actions)

### 10. Constraints Honored
- ✅ No `git reset`, `restore`, `clean`, `checkout`
- ✅ No commit/push
- ✅ No `runtime/rig-svg.js` modification
- ✅ No character artwork/rigger geometry changes
- ✅ No action definitions rewrite
- ✅ No API/schema changes
- ✅ All prior evidence preserved
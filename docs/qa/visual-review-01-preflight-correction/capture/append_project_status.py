from datetime import datetime
from pathlib import Path

p = Path("docs/PROJECT_STATUS.md")
raw = p.read_bytes()
if raw[:3] == b"\xef\xbb\xbf":
    raise SystemExit("unexpected BOM")
text = raw.decode("utf-8")
if not text.endswith("\r\n"):
    text += "\r\n"

stamp = datetime.now().astimezone().isoformat(timespec="seconds")
section = f"""
## K. VISUAL REVIEW 01 — PRE-FLIGHT CORRECTION ({stamp})

- **Scope**: review-tool and evidence-capture correction only. No animation runtime, rig/gait/action preset, expression catalog, validator, voice, character data, or UI framing was changed to improve the images.
- **Builder Nod correction**: the older `builder-nod-0.png` was captured before clicking Nod and showed `Đang diễn: wave` with the Wave pose. That evidence is retired and is not used in the corrected review. The new `builder-nod-000..100.png` frames were captured after selecting Nod exactly once, then pausing and seeking by timeline progress. Metadata confirms `timeline_action: nod`, duration 1.40 s, paused true, and times 0 / 0.35 / 0.70 / 1.05 / 1.40 s. SVG signatures and pixel diffs distinguish 25/50/75%; frame 000 and 100 are rest poses.
- **Library correction**: Library Wave/Nod were also recaptured at exact timeline progress (2.25 s / 1.40 s). The earlier RECOVERY-02 frame numbers were wall-clock delay labels, not percentages; RECOVERY-02 originals remain untouched.
- **Expressions**: full-face evidence is a 512×512 rasterization of the runtime SVG at the face viewBox, 50% timeline (Happy/Sad/Angry 1.92 s; Surprised 1.76 s). Scene Studio still clips the lower face in its preview panel; the limitation is marked `STATIC_IMAGE_LIMITATION — LIVE PREVIEW REQUIRED`. The Scene Studio UI was not changed.
- **Review form**: `docs/qa/visual-review-01-preflight-correction/VISUAL_REVIEW_CORRECTED.html` has 10 items, all defaulting to `PENDING_USER`. 0 verdicts shows `PENDING_USER — DRAFT`; 9/10 shows `DRAFT`; 10/10 shows `READY_TO_SUBMIT — x ACCEPTED / y REJECTED / z NEEDS_REVIEW`. This label does not mean all items passed. REJECTED requires a defect; export is blocked and the JSON box is cleared while a defect is missing. Reset returns all items to `PENDING_USER`.
- **Form verification**: 35/35 checks passed in Chrome: 10 rows, 35 evidence images HTTP 200, 7 metadata links HTTP 200, 0/9/10-verdict states, mixed counts, missing-defect blocking, JSON export/parse, and reset. No page console errors were logged.
- **JSON schema**: 10 items with corrected evidence; added `review_tool_version`, `ui_state`, `repo_status_unchanged`, per-item `defect_required`/`defect_missing`, `summary`, `session_completion`, and exported `exported_at`. No auto-accept and no visual PASS.
- **Package**: `VISUAL_REVIEW_01_CORRECTED.zip`, 2,873,436 bytes, SHA-256 `5e953b6e828035add7449881529a93e9378da78f9c03685d84146f3cee4b0d38`. It contains 46 payload files plus `PACKAGE_MANIFEST.json` (47 ZIP members), with relative image paths and no external image references. ZIP CRC PASS; all 47 extracted hashes match the manifest; the extracted package opened over `file://` with 35/35 images loaded, 10 rows, working form, and 0 page errors. The old `visual-review-01.zip` was not modified.
- **PROJECT_STATUS repair**: the listed broken tokens were real missing characters in UTF-8, not display-only. Minimal fixes: `v2/shared.js`, `Neutral`, `rig-svg.js`, `v2/scene.html`, `audit-7.steps.json`, the RECOVERY-04 em dash, `Hạng mục`, `Kết luận`. UTF-8 without BOM and CRLF were preserved; the rest of the document was not rewritten. Backup: `docs/qa/visual-review-01-preflight-correction/pre-reconcile/PROJECT_STATUS.md`.
- **Git snapshot after ({stamp})**: branch `master`, HEAD `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d` unchanged; staged files: none; 11 tracked files modified (`characters/v2-records.js`, `dist/character.iife.js`, `dist/character.slim.js`, `docs/M5_CHATGPT_WEB_HANDOFF.md`, `modules/voice/backend/config.py`, `modules/voice/backend/main.py`, `runtime/rig-svg.js`, `tools/serve.py`, `v2/scene.html`, `v2/shared.js`, `v2/storage.html`). This supersedes the earlier “10 modified tracked” note: the actual count is 11 and includes `v2/shared.js`. There are 1,737 untracked files, dominated by pre-existing `v2/scenes`, `v2/projects`, and `docs/qa` data; the new correction folder is `docs/qa/visual-review-01-preflight-correction/`. Full snapshot: `GIT_SNAPSHOT_AFTER.txt`. No commit, push, reset, clean, restore, or checkout was run.
- **Source changes**: NO. The tracked `runtime/`, `v2/`, `characters/`, `dist/`, and `modules/` modifications shown by Git pre-existed this task and were preserved untouched. RECOVERY-01..05 evidence was not edited.
- **Status preserved**: M5.12 PARTIAL; M5.13 PARTIAL; M5.14 PARTIAL/UNSTABLE; Scene Expressions PARTIAL; Speak/Point PARTIAL; Library/Builder PARTIAL; Neutral MISSING_IN_UI/NOT_IMPLEMENTED; Visual Review PENDING_USER; User Acceptance PENDING_USER.
- **Conclusion**: `PRE-FLIGHT READY` for the corrected review package only. All 10 review items remain `PENDING_USER`; no animation or visual PASS is claimed. The next action is the user’s verdict submission.
"""
p.write_bytes((text + section).encode("utf-8"))
print("appended", len(section), "chars; bytes", p.stat().st_size)
print("section marker", "## K. VISUAL REVIEW 01 — PRE-FLIGHT CORRECTION" in p.read_text(encoding="utf-8"))

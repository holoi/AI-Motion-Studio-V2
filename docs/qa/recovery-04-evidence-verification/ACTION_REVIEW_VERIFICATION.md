# ACTION REVIEW VERIFICATION — RECOVERY-04

- Date: 2026-12-04
- Method: Read-only source inspection + actual browser automation on workspace code (`v2/scene.html`, `runtime/rig-svg.js`) via Chrome headless. QA-owned server port 8392 started/stopped by this task.
- Not a visual/user acceptance PASS. Seek-based sampling used for frame captures; normal playback also observed.

## Source inspection (read-only)
- Handler: `v2/scene.html` `previewAction(id, btn)` — resolves action from catalog, mounts rig, calls `sequence(rig, buildSteps(action), {gap})`, stores `state.actionPreviewTl = tl`, sets status, calls `tl.play()` if present. Play/Pause/Restart controls operate on `state.actionPreviewTl`.
- `buildSteps`: for `id==='speak'` returns `[["rest",0.2],["express","happy",0.8],["speak","Xin chào...",2.2],["rest",0.4]]`; for `id==='point'` returns `[["rest",0.15],["point",{x:380,y:190}],["rest",0.35]]` (from `tools/action-catalog.json`).
- `sequence()` in `runtime/index.js` creates GSAP timeline, returns it paused by default; caller must play.
- `speak()` in `runtime/rig-svg.js` (~line 7841): creates timeline, sets mouth/khauHinh, head/arm gestures, returns timeline. Observed duration 2.75s in seek samples (includes sequence rests/gaps).
- `point()` in `runtime/rig-svg.js` (~line 3095): aims arm to target, sets arm/hand transforms, head/eye look, returns timeline. Observed duration 2.2625s.

## Speak
| Check | Result | Evidence |
|---|---|---|
| Timeline exists | YES | `hasTl:true, actionId:'speak'` in `action-speak-samples.json` |
| Timeline running (playback) | YES | playback samples show time advancing; paused false after click |
| Timeline duration | 2.75s | seek samples |
| SVG state changes across seek (0/25/50/75/100%) | **YES** - 26 elements changed | `action-speak-analysis.json`, `action-speak-samples.json` |
| Screenshot hashes differ | **YES** | `screenshots/speak/*` SHA256 differ across seek frames |
| Console errors | [] (file recorded) | `speak-console.errors.txt`, `action-browser-console.json` |
| Failed network | [] | `speak-network.json`, `action-network-errors.json` |
| Visual motion confirmed by user | **NOT VERIFIED** | Requires human review |

Changed elements (speak): rig1-ao, rig1-batR, rig1-cangR, rig1-dau, rig1-matL, rig1-matR, rig1-mayL, rig1-mayR, rig1-mayVaiL, rig1-mayVaiR, rig1-mieng, rig1-moiTren, rig1-momClipP, rig1-nguoiL, rig1-nguoiR, rig1-phuKienTren, rig1-rang, rig1-sau, rig1-sauChan, rig1-suon...

## Point
| Check | Result | Evidence |
|---|---|---|
| Timeline exists | YES | `hasTl:true, actionId:'point'` |
| Timeline running (playback) | YES | time advancing, paused false |
| Timeline duration | 2.2625s | seek samples |
| SVG state changes across seek | **YES** - 24 elements changed | `action-point-analysis.json`, `action-point-samples.json` |
| Screenshot hashes differ | **YES** | `screenshots/point/*` SHA256 differ |
| Console errors | [] (file recorded) | `point-console.errors.txt` |
| Failed network | [] | `point-network.json` |
| Visual motion confirmed by user | **NOT VERIFIED** | Requires human review |

Changed elements (point): rig1-ao, rig1-batR, rig1-cangR, rig1-dau, rig1-mayL, rig1-mayR, rig1-mayVaiL, rig1-mayVaiR, rig1-mieng, rig1-moiTren, rig1-momClipP, rig1-nguoiL, rig1-nguoiR, rig1-phuKienTren, rig1-rang, rig1-sau, rig1-sauChan, rig1-suon, rig1-tayR, rig1-than...

## Prior anomaly (RECOVERY-03)
RECOVERY-03 audit screenshots `action-speak-400.png` and `action-speak-1200.png` had identical SHA256; same for point. This RECOVERY-04 check shows timeline runs and SVG state/screenshots change across seeked frames and playback captures differ. Likely cause of prior identical pair: capture timing/state overlap or same frame captured; exact cause **NOT VERIFIED**. Current evidence does not support "no movement at all", but does not prove user-perceived motion quality.

## 5-level distinction
| Level | speak | point |
|---|---|---|
| Timeline exists | YES | YES |
| Timeline running | YES | YES |
| SVG transform/attrs change | YES | YES |
| Image/pixels change | YES (hash differs) | YES (hash differs) |
| Motion semantically correct / user-accepted | NOT VERIFIED | NOT VERIFIED |

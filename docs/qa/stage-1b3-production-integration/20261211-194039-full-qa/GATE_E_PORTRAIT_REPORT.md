# Gate E — Portrait 1080×1920 Production Render

- Run ID: `20261211-194039-full-qa`
- Project: `s1b3_portrait_20261211`
- Flow: `create_project` → `import_source` → `validate_project_plan` → `compile_project` → `render_project`
- Result: **TECHNICAL PASS** (visual review remains `PENDING_USER`)

## Render specification

| Item | Observed |
|---|---|
| Resolution | 1080 × 1920 (9:16) |
| FPS | 30/1 |
| Video | H.264 |
| Audio | AAC, 44100 Hz, mono |
| Duration | 22.300s |
| Narration duration | 22.279569s |
| Frames | 669 (renderer timeline = 669) |
| File size | 1,885,123 bytes |
| SHA-256 | `28b1a82cd2a8f47e48a8396d676250c5c51f82073cb0562edafd532e152926c1` |
| Decode | clean (`ffmpeg -f null -`) |

Frame accounting: `narration × 30 = 668.387`, while the renderer frame-rounds each scene
(286 + 383 = 669). The MP4 matches the renderer timeline and is within one frame of the
narration duration; this is expected scene-boundary rounding, not a media defect.

## Scenes, characters and actions

- Scene 1: `yard`, 0–9.52s, Bình and An, dialogue segments `seg_0`, `seg_1`, `seg_2`
- Scene 2: `living-room`, 9.52–22.279569s, Bình and An, dialogue segments `seg_3`, `seg_4`, `seg_5`
- Transition: cut
- Actions: `s1_wave` (An), `s2_nod` (Bình), `s2_point` (An)
- Compile action timing: PASS
- Compile audio sync: PASS
- Scene 1 boundary: `SAFE_TAIL` (declared 9.52s, accepted by compile timeline)
- Scene 2 boundary: PASS

## Caption layout

Portrait defaults were used from `v2_scene_build.py`:

- `topPercent=83`, `widthPercent=86`, `fontSize=46`, `maxLines=2`, `maxChars=24`
- declared safe margins: top 96, right 48, bottom 180, left 48

Measured geometry:

| Scene | Estimated top | Estimated bottom | Frame height | Inside frame | Bottom inset vs safe margin |
|---|---:|---:|---:|---|---|
| s1 | 1593.6 | 1724.6 | 1920 | yes | 195.4 px ≥ 180 px → respected |
| s2 | 1593.6 | 1724.6 | 1920 | yes | 195.4 px ≥ 180 px → respected |

## Checks

All checks in `GATE_E_RESULT.json` are `true`, including:

- normal project creation, render ok, decode clean
- H.264, 1080×1920, 30 FPS
- render timeline PASS, frame count matches timeline, within scene rounding
- duration matches narration; audio/video within one frame; streams start at zero
- AAC mono with positive sample rate
- portrait caption defaults present; caption boxes inside frame
- contact sheet and frame samples created

## Visual evidence

- `renders/GATE_E_vertical_1080x1920.mp4`
- `frames_E/contact_sheet.jpg`
- `frames_E/start_0_5.png`, `scene1_mid.png`, `scene_boundary.png`, `scene2_mid.png`, `tail.png`
- `VIDEO_PROBE_PORTRAIT.json`
- `GATE_E_DECODE.log`

Agent observation only: both characters and subtitles are inside the frame; portrait captions
sit below the legs. Visual acceptance and motion/naturalness acceptance remain **PENDING_USER**.

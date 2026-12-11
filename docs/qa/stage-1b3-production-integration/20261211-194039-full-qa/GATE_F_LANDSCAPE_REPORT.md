# Gate F — Landscape 1280×720 Regression Render

- Run ID: `20261211-194039-full-qa`
- Project: `s1b3_landscape_20261211`
- Flow: `create_project` → `import_source` → `validate_project_plan` → `compile_project` → `render_project`
- Result: **TECHNICAL PASS WITH OBSERVATIONS** (visual review remains `PENDING_USER`)

## Resolution contract

The Director adapter previously accepted only 1920×1080 and 1080×1920, although the project
settings layer supports 320–4096. Gate F requires 1280×720, so a minimal scoped change was made
in `tools/v2_director.py` to allow `(1280, 720)` with landscape orientation. Existing portrait and
1080p landscape contracts are unchanged.

Focused tests: `tools.tests.test_stage1b3_director_resolution` — 6/6 PASS.

## Render specification

| Item | Observed |
|---|---|
| Resolution | 1280 × 720 (16:9) |
| FPS | 30/1 |
| Video | H.264 |
| Audio | AAC, 44100 Hz, mono |
| Duration | 22.300s |
| Narration duration | 22.279569s |
| Frames | 669 (renderer timeline = 669) |
| File size | 1,353,208 bytes |
| SHA-256 | `4400e46970ac55faa64eb372a3f54583959d985d62c441c9b24172e11a9ddc5c` |
| Decode | clean (`ffmpeg -f null -`) |

Frame accounting is the same as Gate E: 286 + 383 scene frames = 669; narration × 30 = 668.387.
The MP4 matches the renderer timeline.

## Scenes, characters and actions

- Scene 1: `living-room`, 0–9.52s, Bình and An
- Scene 2: `kitchen`, 9.52–22.279569s, Bình and An
- Transition: cut
- Actions: `s1_wave`, `s2_nod`, `s2_point`
- Compile action timing: PASS
- Compile audio sync: PASS
- Scene boundaries: `SAFE_TAIL`, `PASS`

## Caption layout

Landscape defaults were used from `v2_scene_build.py`:

- `bottomPercent=5`, `widthPercent=72`, `fontSize=44`, `maxLines=2`, `maxChars=42`
- declared safe margins: top 60, right 80, bottom 48, left 80

Measured geometry:

| Scene | Estimated top | Estimated bottom | Frame height | Inside frame | Bottom inset vs 48 px margin |
|---|---:|---:|---:|---|---|
| s1 | 554.0 | 684.0 | 720 | yes | 36.0 px < 48 px → observation |
| s2 | 554.0 | 684.0 | 720 | yes | 36.0 px < 48 px → observation |

No caption text or character is cropped by the frame edge. However, at 720p the caption box
overlaps the characters' feet/ankles in the sampled frames. This is an occlusion/layout
observation, not frame-edge cropping, and it is recorded for Visual Review.

## Checks

All technical checks in `GATE_F_RESULT.json` are `true`:

- normal project creation, render ok, decode clean
- H.264, 1280×720, 30 FPS
- render timeline PASS, frame count matches timeline, within scene rounding
- duration matches narration; audio/video within one frame; streams start at zero
- AAC mono with positive sample rate
- landscape caption defaults present; caption boxes inside frame
- contact sheet and frame samples created

`caption_geometry.safeAreaRespected` is `false` for both scenes (36 px actual bottom inset
vs 48 px declared), recorded as a non-blocking layout observation.

## Visual evidence

- `renders/GATE_F_landscape_1280x720.mp4`
- `frames_F/contact_sheet.jpg`
- `frames_F/start_0_5.png`, `scene1_mid.png`, `scene_boundary.png`, `scene2_mid.png`, `tail.png`
- `VIDEO_PROBE_LANDSCAPE.json`
- `GATE_F_DECODE.log`

The black last tile in the contact sheet is ffmpeg tile padding; a direct frame extraction at
22.1s is fully rendered and non-black.

# Visual Review and Audio Listening — PENDING USER

- Run ID: `20261211-194039-full-qa`
- Visual Review: **PENDING_USER**
- Audio Listening Review: **PENDING_USER**
- Agent technical observations are provided below; they are **not** user acceptance and do not
  constitute a Visual PASS.

## Files to review

### Gate E — portrait

- `renders/GATE_E_vertical_1080x1920.mp4`
- `frames_E/contact_sheet.jpg`
- `frames_E/start_0_5.png`
- `frames_E/scene1_mid.png`
- `frames_E/scene_boundary.png`
- `frames_E/scene2_mid.png`
- `frames_E/tail.png`

### Gate F — landscape

- `renders/GATE_F_landscape_1280x720.mp4`
- `frames_F/contact_sheet.jpg`
- `frames_F/start_0_5.png`
- `frames_F/scene1_mid.png`
- `frames_F/scene_boundary.png`
- `frames_F/scene2_mid.png`
- `frames_F/tail.png`

### Audio listening samples

- `audio_samples/listen_01_scene1.mp3` (0.0–9.5s)
- `audio_samples/listen_02_scene2.mp3` (9.5–17.0s)
- `audio_samples/listen_03_tail.mp3` (17.0–22.28s)

The samples are excerpts of the actual merged `final.mp3` used by both renders.

## Agent technical observations (not acceptance)

### Portrait 1080×1920

- Both characters are fully inside the frame; no frame-edge character cropping observed.
- Portrait captions are below the leg area and inside the declared 180 px bottom safe margin.
- The dialogue captions are paginated over time; sampled frames contain partial lines by design.
- The wave and point poses are visible in sampled frames; the nod is visible only as a pose change.
- The contact-sheet black final tile is ffmpeg tile padding, not black video. A direct frame at
  22.1s is fully rendered.
- Scene cut at 9.52s is present.

### Landscape 1280×720

- Both characters are fully inside the frame; no frame-edge character cropping observed.
- Captions are inside the frame, but the caption box overlaps the characters' feet/ankles in
  sampled frames.
- Actual bottom inset is 36 px at 720p, while the declared bottom safe margin is 48 px. This was
  not treated as a technical Gate F failure but is a layout observation for user review.
- Long dialogue lines paginate across frames; all text remains inside the caption box.
- The contact-sheet black final tile is ffmpeg tile padding, not black video.
- Scene cut at 9.52s is present.

## Audio technical measurements

- Integrated loudness: ≈ **-20.7 LUFS** (not normalized to a delivery target)
- True peak: **-0.43 dBTP**; no clipped samples
- Loudness range: **1.1 LU**
- Pauses: silent; final tail: 1.0s
- No clipping, DC offset ≈ 0.000134

## Required user confirmation

To close these reviews, the user must:

1. Watch both MP4s end-to-end.
2. Confirm character framing, action readability, subtitle placement/legibility and scene cuts.
3. Listen to the three samples and confirm voice quality, pronunciation, loudness and pause timing.
4. Explicitly accept or reject each render and the audio.

Until then, both reviews remain **PENDING_USER** and Stage 1B.3 is not user-accepted.

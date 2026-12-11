# Stage 1B.3 — Full Controlled QA Pipeline

- Run ID: `20261211-194039-full-qa`
- Repo: `D:\AI-Motion-Studio-V2`
- Branch / HEAD: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- QA root: `D:\AMS_QA_STAGE1B3\20261211-194039-full-qa`
- QA worker: `tools/m5_voice_service.py`, PID 16200, port 18141, mode `qa`
- Production port 8130: closed throughout

## Final status

| Gate / item | Status |
|---|---|
| Gate A — lazy HF init | **PASS** (prior evidence: `20261211-071500-gate-a-fix`) |
| Gate B — worker lifecycle | **PASS_WITH_OBSERVATIONS** (prior evidence: `20261211-081500-gate-b-reconciliation`) |
| Gate C — real Piper TTS + trim | **TECHNICAL_PASS** |
| Gate D — merge / pauses / timeline | **TECHNICAL_PASS** |
| Gate E — portrait 1080×1920 render | **TECHNICAL_PASS** |
| Gate F — landscape 1280×720 render | **TECHNICAL_PASS_WITH_OBSERVATIONS** |
| Worker stop / cleanup | **PASS** |
| Production integrity | **PASS** — 9 production trees unchanged |
| Stage 1B.3 regression tests | **PASS** — 17/17 Stage 1B.3 tests |
| Full regression suite | **NOT FULLY GREEN** — 57 tests run, 1 known pre-existing failure |
| Source integrity | **PASS** — no staged/deleted/committed changes |
| Visual Review | **PENDING_USER** |
| Audio Listening Review | **PENDING_USER** |
| User Acceptance | **PENDING_USER** |

Conclusion: **Stage 1B.3 technical audio/render pipeline PASS**, with one pre-existing
path-containment regression test failure outside this stage's changes. This is **not** visual
acceptance and **not** user acceptance.

## Gate C / D — audio

- 6 real Piper chunks, 2 voices (`minhquang`, `ngochuyen`), 2 characters, 2 scenes.
- All 6 chunks trimmed; raw vs processed independently measured.
- Retained pad: exactly 120 ms per trimmed chunk; speech preserved.
- Merged timeline: 22.279592s, no overlap, no double pause; gaps equal `pause_after`.
- Final tail: 1.0s, silent.
- SRT: 6 cues matching chunk times/text.
- Final WAV: 22050 Hz mono; final MP3: 44100 Hz mono.
- Audio quality: ≈ -20.7 LUFS, -0.43 dBTP, no clipped samples, LRA 1.1 LU.
- Listening samples: `audio_samples/listen_01_scene1.mp3`, `listen_02_scene2.mp3`,
  `listen_03_tail.mp3`.

## Gate E / F — video

| Item | Gate E portrait | Gate F landscape |
|---|---|---|
| Resolution | 1080×1920 | 1280×720 |
| FPS | 30 | 30 |
| Video | H.264 | H.264 |
| Audio | AAC 44100 mono | AAC 44100 mono |
| Duration | 22.300s | 22.300s |
| Narration | 22.279569s | 22.279569s |
| Frames | 669 | 669 |
| Size | 1,885,123 bytes | 1,353,208 bytes |
| SHA-256 | `28b1a82c…926c1` | `4400e469…ddc5c` |
| Decode | clean | clean |

Both renders used the normal `create_project` flow, imported the same real TTS task, compiled
through the Director, used 2 characters, 2 scenes, 3 actions, captions and a cut transition.

Frame accounting: each scene is frame-rounded separately (286 + 383 = 669), while
`narration × 30 = 668.387`. The MP4 matches the renderer timeline; the difference is expected.

## Observations

1. **Gate F caption layout at 720p**: caption boxes are inside the frame, but their bottom inset is
   36 px while the declared landscape safe margin is 48 px. They overlap the characters'
   feet/ankles in sampled frames. This is recorded as a layout observation for user review, not a
   frame-edge cropping failure.
2. **Contact-sheet black tile**: the final tile of each `fps=1/2` contact sheet is ffmpeg tile
   padding. Direct extraction at 22.1s is fully rendered and non-black.
3. **Gate E scene 1 boundary**: `SAFE_TAIL` (declared 9.52s); compile timeline is PASS.
4. **Gate F resolution contract**: the Director adapter needed a minimal scoped change to accept
   1280×720 landscape. Existing resolutions remain; see `SOURCE_DIFF_STAGE_SCOPE.md`.
5. **Pre-existing C2-B2A1 failure**: `test_static_routing_audit` expects manifest chunk path
   containment in `merge_chunks`; current `main.py` lacks that line. It predates this stage and
   was not fixed. Gate C/D did not exercise tampered manifest paths.
6. **Loudness**: measured only, not normalized to a delivery target.

## Evidence index

Required evidence files are present:

- `FULL_QA_REPORT.md`
- `GATE_C_TTS_REPORT.md`
- `GATE_D_MERGE_REPORT.md`
- `GATE_E_PORTRAIT_REPORT.md`
- `GATE_F_LANDSCAPE_REPORT.md`
- `AUDIO_TIMING.json`
- `AUDIO_QUALITY.json`
- `VIDEO_PROBE_PORTRAIT.json`
- `VIDEO_PROBE_LANDSCAPE.json`
- `VISUAL_REVIEW_REPORT.md`
- `WORKER_LIFECYCLE.json`
- `PRODUCTION_INTEGRITY.json`
- `REGRESSION_TESTS.json`
- `SOURCE_DIFF_STAGE_SCOPE.md`
- `SOURCE_GIT_STATUS_BEFORE.txt`
- `SOURCE_GIT_STATUS_AFTER.txt`
- `SHA256SUMS.txt`

Supporting artifacts:

- `renders/GATE_E_vertical_1080x1920.mp4`
- `renders/GATE_F_landscape_1280x720.mp4`
- `frames_E/`, `frames_F/` (5 frames + contact sheet each)
- `audio_samples/` (3 listening excerpts)
- `regression_logs/` (per-module logs)
- `_harness/` (reproducible Gate C/D/render/audio/worker/integrity scripts)
- QA data: `D:\AMS_QA_STAGE1B3\20261211-194039-full-qa\`

## Status discipline

- Implemented: yes.
- Technically verified: yes for C/D/E/F, worker stop, production integrity and scoped source tests.
- Visually reviewed: **NO — PENDING_USER**.
- Audio-listened: **NO — PENDING_USER**.
- User accepted: **NO — PENDING_USER**.

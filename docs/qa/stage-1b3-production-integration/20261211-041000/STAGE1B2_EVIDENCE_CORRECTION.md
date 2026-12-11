# Stage 1B.2 Evidence Correction (numeric/label only)

This file corrects verified numeric/label discrepancies found when reviewing Stage 1B.2 evidence. It does **not** alter any file under `docs/qa/stage-1b2-audio-layout/20261210-031500/`.

## Verified corrections

| Item | Stage 1B.2 report text | Verified value | Evidence |
|---|---|---:|---|
| Stage 1B.1 baseline MP4 size | 781527 B | **915482 B** | `Get-Item D:\AMS_QA_STAGE1B1\20261210-021500\output\s1b1_portrait_20261210-director-v2-93e7474c361c.mp4` (Length=915482) |
| Stage 1B.1 baseline MP4 SHA-256 | (size wrong; hash not paired to wrong size in report body) | **38ecaf1afd55714be16f9e8804061a3e08d3f2d8f7c598859a31b1371f11976f** | SHA-256 computed from same MP4 path |
| Stage 1B.2 QA MP4 size | 748982 B | 748982 B (matches) | `Get-Item D:\AMS_QA_STAGE1B2\20261210-031500\output\s1b2_portrait_20261210-director-v2-6939d5cd086e.mp4` |
| Stage 1B.2 QA MP4 SHA-256 | eb8eea45...294f | eb8eea45fabe205903240b4a8fc3d2877a2e384cbb6e4a99efd17ec0d6dc294f (matches) | SHA-256 computed |
| Stage 1B.2 report audio sample-rate text | "AAC 44100Hz mono" (outcome table) | **Stage 1B.2 ffprobe (`FFPROBE.json`) audio sample_rate = 22050 Hz, channels=1, codec=aac** | `docs/qa/stage-1b2-audio-layout/20261210-031500/FFPROBE.json` |
| Stage 1B.1 baseline audio sample-rate | (mismatch context) | **44100 Hz** (Stage 1B.1 evidence context; not re-measured here) | Prior Stage 1B.1 verified evidence |

## Gap table consistency (source of truth = JSON)

Source of truth: `docs/qa/stage-1b2-audio-layout/20261210-031500/TTS_BEFORE_AFTER.json` and `AUDIO_TIMING.json`.

### Before (estimated gap to next speech start, seconds)
- chunk0: **1.2314**
- chunk1: **1.1713**
- chunk2: **1.1051**
- chunk3: **1.0645** (last; no next speech start)

### Option A (`-40dB`, 0ms pad, min silence 100ms)
- chunk0: **0.9314**
- chunk1: **0.8713**
- chunk2: **0.8051**
- chunk3: **null** (last)

### Option B (`-35dB`, 120ms pad, min silence 120ms) — selected QA baseline
- chunk0: **0.6476**
- chunk1: **0.5126**
- chunk2: **0.5007**
- chunk3: **null** (last)

Machine JSON values above should be used over any hand-copied rounding in prose.

## Scope note
- No Stage 1B.2 evidence files were edited.
- This correction does not change pass/fail conclusions; all Stage 1B.1/1B.2 visual/audio/user acceptance remain **PENDING_USER**.

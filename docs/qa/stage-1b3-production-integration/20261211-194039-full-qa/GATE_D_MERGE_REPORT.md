# Gate D — Merge, Pause and Timeline Integrity

- Run ID: `20261211-194039-full-qa`
- TTS task ID: `d49943a8d71b`
- Result: **TECHNICAL PASS**

## Merge configuration

```json
{"task_id":"d49943a8d71b","output_format":"wav","fade_edges":true,
 "volume_match":true,"crossfade":false,"compressor":false}
```

## Timeline

| # | Actual start | Actual end | Pause after | Gap to next | Gap silence RMS |
|---|---:|---:|---:|---:|---:|
| 0 | 0.000 | 4.160 | 0.35 | 0.350 | -240.0 dB |
| 1 | 4.510 | 5.300 | 0.50 | 0.500 | -240.0 dB |
| 2 | 5.800 | 9.170 | 0.35 | 0.350 | -240.0 dB |
| 3 | 9.520 | 12.760 | 0.50 | 0.500 | -240.0 dB |
| 4 | 13.260 | 17.310 | 0.40 | 0.400 | -240.0 dB |
| 5 | 17.710 | 21.280 | 1.00 | — | — |

- Final WAV duration: **22.279592s**
- Final tail: **1.000s**, RMS **-240.0 dB**
- SRT: **6 cues**, timestamps and text match the merged chunks
- No overlap, no double pause, no missing or duplicated chunks
- Pause windows are silent; all speech windows are present

## Output files

| File | Format | Duration | Size | SHA-256 |
|---|---|---:|---:|---|
| `final.wav` | pcm_s16le, 22050 Hz, mono | 22.279592s | 982574 | `0dc25533853ddedb6e55f8059802390b35c2a350a48e7d192544f0874cb2fa64` |
| `final.mp3` | mp3, 44100 Hz, mono, 320806 bps | 22.279569s | 893430 | `e7392aaae8a6b5d27f939bfb1eae830657ef02c7595634144e42f4c4b18d9213` |
| `final.srt` | SubRip UTF-8 | — | 683 | `8d5aa09d3e6e3d4ed11c0d991a157b85da6ad0d5317377f9185b07ec11d6f101` |

## Checks

All checks in `GATE_D_RESULT.json` are `true`:

- order and text/speaker preservation
- timeline starts at zero
- speech spans match chunk metadata
- gaps match `pause_after`, no overlap, no double pause
- silent pause windows and present speech windows
- final WAV duration/tail match the timeline; tail is silent
- SRT cue count, times and text match chunks
- final WAV is 22050 Hz mono; final MP3 present; SRT present

## Evidence

- `GATE_D_STATUS_RAW.json`
- `GATE_D_MANIFEST.json`
- `GATE_D_RESULT.json`
- `AUDIO_TIMING.json`
- QA audio directory: `D:\AMS_QA_STAGE1B3\20261211-194039-full-qa\modules\voice\data\audio\d49943a8d71b\`

Status: `TECHNICAL_PASS`. Audio listening acceptance remains `PENDING_USER`.

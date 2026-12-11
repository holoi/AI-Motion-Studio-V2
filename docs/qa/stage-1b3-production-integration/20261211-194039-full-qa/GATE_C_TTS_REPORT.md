# Gate C — Real Piper TTS and Trailing-Silence Trimming

- Run ID: `20261211-194039-full-qa`
- Mode: QA path isolation (`AMS_PATH_MODE=qa`, `AMS_QA_ROOT=D:\AMS_QA_STAGE1B3`, `AMS_QA_RUN_ID=20261211-194039-full-qa`)
- Worker port: `18141` (production port `8130` stayed closed)
- TTS task ID: `d49943a8d71b`
- Result: **TECHNICAL PASS**

## Scope

- Real Piper voices `minhquang` and `ngochuyen`; no model download.
- 6 Vietnamese dialogue lines across 2 characters and 2 scenes.
- Raw WAV and processed WAV measured independently with `ffprobe` and `ffmpeg silencedetect(-35 dB, 50 ms)`.
- Trim policy measured from WAV samples: `trim_info.processed_duration_ms - speech_end_ms = 120 ms`, `pad_ms = 120`.

## Dialogue plan

| # | Speaker | Voice | Scene | Text | Pause after |
|---|---|---|---|---|---|
| 0 | binh | ngochuyen | scene1 | Chào bạn, hôm nay trời đẹp quá, chúng ta cùng đi dạo nhé. | 0.35s |
| 1 | an | minhquang | scene1 | Ừ, đi thôi! | 0.50s |
| 2 | binh | ngochuyen | scene1 | Nhưng mà bạn đã chuẩn bị đủ đồ ăn và nước uống cho chuyến đi chưa? | 0.35s |
| 3 | an | minhquang | scene2 | Mình chuẩn bị rồi, chỉ cần mang thêm một chiếc áo khoác mỏng thôi. | 0.50s |
| 4 | binh | ngochuyen | scene2 | Vậy thì tốt quá, mình sẽ đợi bạn ở trước cổng công viên lúc chín giờ. | 0.40s |
| 5 | an | minhquang | scene2 | Được, hẹn gặp bạn ở đó, nhớ mang theo điện thoại để liên lạc nhé! | 1.00s |

## Per-chunk measurements

| # | Raw WAV | Processed WAV | Trimmed | Speech (independent) | Retained pad |
|---|---:|---:|---:|---:|---:|
| 0 | 4.665986s | 4.160000s | 506 ms | 3.922s | 120 ms |
| 1 | 1.366168s | 0.789977s | 576 ms | 0.684s | 120 ms |
| 2 | 3.801678s | 3.369977s | 432 ms | 3.173s | 120 ms |
| 3 | 3.781043s | 3.240000s | 541 ms | 3.154s | 120 ms |
| 4 | 4.640181s | 4.049977s | 590 ms | 3.866s | 120 ms |
| 5 | 4.097098s | 3.569977s | 527 ms | 3.473s | 120 ms |

All 6 chunks were trimmed. Every trimmed chunk reduced independently measured trailing silence by at least 0.3s while preserving measured speech. No pause was baked into a chunk.

## Checks

All Gate C checks are `true` in `GATE_C_RESULT.json`:

- `chunk_count`, `both_voices_used`, `two_characters`, `two_scenes`, `four_or_more_dialogues`
- `diacritics_present`, `punctuation_present`, `short_and_long_sentences`
- `all_raw_processed_pairs`, `at_least_four_trimmed`, `all_trimmed_reduce_trailing`
- `pad_policy_120ms_samples`, `independent_trailing_reduced`, `speech_preserved`
- `manifest_trim_matches_wav`, `no_pause_baked_in`

## Evidence

- `GATE_C_PLAN.json`
- `GATE_C_TASK_ID.txt`
- `GATE_C_STATUS_RAW.json`
- `GATE_C_MANIFEST.json`
- `GATE_C_RESULT.json`
- QA audio: `D:\AMS_QA_STAGE1B3\20261211-194039-full-qa\modules\voice\data\audio\d49943a8d71b\`

Status: `TECHNICAL_PASS`. Audio listening acceptance remains `PENDING_USER`.

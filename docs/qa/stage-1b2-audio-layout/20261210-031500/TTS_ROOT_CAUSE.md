# Stage 1B.2 — TTS Root Cause

{
  "question": "Nguồn trailing silence và double-pause?",
  "answer": "YES - found (code+measurement evidence).",
  "findings": [
    "Piper raw WAV (chunk_*.wav) contains trailing silence at end (measured by ffmpeg silencedetect noise=-35dB:d=0.12): 0.655s/0.558s/0.505s/0.471s for chunks 0-3. Also present at -40dB and -45dB (slightly smaller) => not just -35dB threshold artifact.",
    "Internal silence also exists (e.g. chunk 0 has ~0.506s internal) - this is natural/pause-like inside utterance; NOT trimmed.",
    "_synthesize_one() normalizes volume but does not trim leading/trailing silence. merge_audio_segments() crossfades 30ms between Piper sub-segments only; no trim.",
    "synthesize_with_pauses() inserts inter-punctuation pauses inside text but does not add end-of-chunk padding; pause_after is NOT baked into chunk WAV (pause_baked_in=false).",
    "main.merge_chunks() computes actual_end = actual_start + speech_duration where speech_duration is ffprobe duration of the full chunk WAV (including trailing silence). It then appends pause_after as separate silence WAV after the full chunk. => double pause mechanism: trailing silence inside chunk + explicit pause_after after chunk.",
    "Director compile uses actual_start/actual_end span from manifest to trim/copy audio for scenes; when span equals full file duration it copies full chunk including trailing silence. So trailing silence is carried into MP4 scene audio.",
    "actual_end represents end-of-chunk-file (speech_duration=file duration), NOT speech endpoint. Speech endpoint estimate (file_dur - trailing_silence) differs by ~0.47-0.66s per chunk."
  ],
  "evidence": [
    "AUDIO_QA.json (Stage 1B.1)",
    "TTS_BEFORE_AFTER.json",
    "AUDIO_TIMING.json",
    "modules/voice/backend/main.py merge_chunks/_synthesize_one/synthesize_with_pauses",
    "tools/v2_director.py normalise_manifest/compile_plan"
  ]
}

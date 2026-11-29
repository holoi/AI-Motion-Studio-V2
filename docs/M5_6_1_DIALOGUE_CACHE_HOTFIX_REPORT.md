# M5.6.1 — Dialogue Cache & Runtime Evidence Integrity Hotfix

- Baseline: `12d99b2` (M5.6). No M5.6 rework, no new MP4, no push.
- Evidence run: `docs/qa/m5-6-1-20261129_1248_retry1/m5-6-1-evidence.json`
- Status index: `docs/qa/m5-6-1-verification.json`
- QA copy: `p26def00b958`; isolated voice task: `d46f710933ea`; fixture: `p6fd18ed3191` / task `634319544d2c`.
- Local commit: created at end of this run; no remote push.

## Root cause

`tools/m5_dialogue.py::normalize()` recomputed `audioFingerprint` and `audioRevision` from a single combined hash that included `pauseAfter`, `characterId`, `instanceId` and speaker metadata. A metadata-only voice switch therefore changed all six fingerprints, marked all six lines stale, and left the old artifacts pointing at the shared fixture task. The M5.6 evidence correctly showed `otherLineFingerprintsUnchanged=false`, `audioRegenerated=false`, `audioStale=true`: the audio was not actually invalidated per line.

## Fix

1. Added an explicit fingerprint schema `m5-dialogue-fp/1`.
2. Separated:
   - `contentFingerprint` (script + speaker/instance/pause/order metadata),
   - `synthesisFingerprint` / `synthesisRevision` (text + voice model fingerprint + speed only),
   - `audioSha256` (actual chunk bytes),
   - `audioRevision` / `acceptedAudioRevision` / `mergedSynthesisRevision` / `pendingAudioRevision` (revision contract),
   - `mergeFingerprint` (final merged bytes + task + duration).
3. Added stable one-time migration. Existing M5.5/M5.6 artifacts are accepted as the merged baseline; actual chunk SHA-256 values are recorded without re-synthesis, and the accepted audio revision is preserved across metadata-only saves.
4. Per-line audio state now follows the synthesis fingerprint. Reordering, speaker binding and pause changes do not invalidate waveform audio; only text/voice/model/speed changes do.
5. Added QA copy-on-write task isolation (`/dialogue/isolate` and `m5_dialogue.isolate_task()`). The QA copy gets its own voice task directory and manifest; the fixture task is never written.
6. Stale/pending lines block merge and Director handoff. Historical artifacts are retained as `historicalAudioArtifactId` and are not treated as current audio.
7. Merge now records `mergedSynthesisFingerprint`, `audioSha256`, accepted revision and a new merge fingerprint, then refreshes SRT/actual timestamps downstream.

## Real single-line switch

On the isolated QA copy, line 5 (index `4`) was switched from `minhquang` to `ngochuyen`:

- Only that line became stale; the other five synthesis fingerprints stayed unchanged.
- The pre-merge guard rejected the stale dialogue.
- One real `/tts/regenerate_chunk` call regenerated only that chunk.
- `/tts/merge` completed; the reloaded document remained merged and non-stale.
- Five unchanged chunk SHA-256 values match the fixture baseline.
- The changed chunk SHA-256 and model fingerprint both changed.
- Audio revision, merge fingerprint, SRT cues and actual timestamps changed as expected.
- All fixture task files (six chunks, final WAV/MP3/SRT, manifest, segments) have identical SHA-256 values before and after QA.

No pronunciation or subjective voice quality claim is made.

## Runtime evidence honesty

`m56_listen_nod.actualDuration=1.4` has `durationSource=plan` in M5.6 evidence. It is compiled/plan evidence, not a runtime measurement. No bounded runtime probe was needed inside the remaining budget, so `RUNTIME_TIMING_EVIDENCE_STATUS=NOT_MEASURED`. Categories are reported separately: planned, compiled, runtime-measured, render-verified.

## Composition duration contract

The scene span is `12.53s`; the compiled composition reports `15.1s`; the delivered MP4 is `12.533333s`. The extra `2.57s` is native runtime tail, not missing audio: `runtime/index.js` adds `SPEECH_SETTLE = 0.55s` per speech step, and the caption layout enforces a minimum `3s` final line. `tools/v2_director.py` trims each compiled scene to the planned `round((end-start)*30)` frames and muxes the `12.53s` master. No required event exceeds the scene span; no audio was stretched and no video was re-rendered.

## Browser QA script

`tools/m5_56_browser_qa.ps1` now waits on `window.__voiceState && window.__voiceState.dialogueLines === 6` with the existing finite `--timeout 35`. Full browser QA was not rerun; this is a static fix only.

## Status

| Key | Status |
| --- | --- |
| FINGERPRINT_MIGRATION_STATUS | PASS |
| TARGETED_INVALIDATION_STATUS | PASS |
| AUDIO_STALE_STATE_STATUS | PASS |
| QA_COPY_ISOLATION_STATUS | PASS |
| REAL_VOICE_SWITCH_STATUS | PASS |
| UNCHANGED_CHUNK_HASH_STATUS | PASS |
| ORIGINAL_FIXTURE_PRESERVATION_STATUS | PASS |
| AUDIO_MERGE_STATUS | PASS |
| RUNTIME_TIMING_EVIDENCE_STATUS | NOT_MEASURED |
| COMPOSITION_DURATION_CONTRACT_STATUS | PASS |
| BROWSER_QA_SCRIPT_STATUS | PASS |
| TIMEOUT_POLICY_STATUS | PASS |
| TECHNICAL_STATUS | PASS |

Timeout policy: source/Git, syntax, HTTP, one-line generation, merge and targeted QA all used bounded foreground commands. One retry was used after the root cause of the first QA failure (`done` vs `merged` legacy status) was fixed; no PASS test was rerun unnecessarily, no background agent or unbounded polling was used.

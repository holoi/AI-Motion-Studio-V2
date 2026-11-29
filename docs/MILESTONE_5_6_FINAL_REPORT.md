# Milestone 5.6 — Dialogue Performance, Voice Sync & Production UI

- Baseline: `3bab599` — M5.5 multi-character dialogue studio on internal Piper engine.
- Scope: M5.6 only. No engine/TTS rewrite, no new character/model, no V3/M5.7/M6.
- QA plan author: **QA-AUTHORED** (Coding AI). No ChatGPT Web action is claimed.
- Evidence run: `docs/qa/m5-6-20261129_1218/`.
- Local commit: pending at report generation time; no push.

## What changed

1. **Dialogue source of truth** (`tools/m5_dialogue.py`)
   - Added explicit `speakerId`, `voiceProfileId`, `characterId`, `instanceId` roles.
   - `bindings` is derived from `speakers`; `projectId` is persisted on save/merge.
   - `narration.text` / `currentSpokenText` are newline-joined lines of the current revision.
   - `narration.originalText` is the immutable selected script version, including speaker labels.
   - Added `dialogueRevision`, `audioRevision`, `instanceBindings` and stale-attached-narration guard.
   - Current text for line 4 is `Tưởng nay là Chủ nhật chứ!`; the old wording remains only in immutable source evidence.

2. **Director context and validation** (`tools/v2_director.py`)
   - Context exports text roles, revision fields, instance bindings and explicit speaker/instance policy.
   - Instructions explain off-screen narrator, revision compatibility, native speech and `together` listener actions.
   - Validator rejects wrong instance, wrong speaker, stale revision, unknown action, unsafe paths and unsupported anthropomorphic types; legacy plan shape still validates.
   - Compiler keeps off-screen narrator off rig tracks while preserving master audio/subtitle events.

3. **Unified UI** (`v2/script.html`, `v2/voice.html`)
   - One primary editor per mode: Narration text editor or structured Dialogue editor.
   - Dialogue editor supports speaker label, instance, character, voice, speed, pause, add/delete/reorder and revision display.
   - Voice Studio collapses the narration workflow in Dialogue Mode and shows per-line speaker/instance/voice/text/speed/pause/duration plus audio controls and Director handoff.
   - Browser action evidence is recorded separately in the run directory.

4. **QA tooling** (`tools/m5_56_qa.py`)
   - Bounded data, voice-switch metadata, identity/security negative, scheduling and compile evidence.
   - Reuses project `p6fd18ed3191`, Director `m5_p6fd18ed3191`, task `634319544d2c`; QA copy `p6e52d29cd9b`.
   - M5.5 evidence was not modified.

## Verified technical facts

- Re-merged existing audio without full regeneration: duration `12.53s`, MP3 SHA-256 `20c54c45…94051e0d`.
- Six SRT cues match the six current dialogue lines exactly.
- Director context revision `2:8e283746971efa6e`; dialogue revision `1`; audio revision `2a39d4d98815f2ed4deede95b4f5f89303ba2847f05c3e48c4c84bf3becf1321`.
- Compile: `ok:true`, one scene, six segments, compiled scene `v2/scenes/m4_m5_p6fd18ed3191_m56_dialogue_qa.json`.
- Compiled scene contains native `say` and `together`; `sync.json` status `PASS` with no segment outside one 30 FPS frame.
- Voice switch on QA copy changed `ngochuyen → minhquang` for line 4, changed model fingerprint and audio revision, and incremented dialogue revision. Per-line audio regeneration was intentionally skipped under the time budget, so this is metadata-level evidence only.
- Render job `m428022333b4ea`: `v2/output/m5_p6fd18ed3191-director-v2-8c747ab82628.mp4`, SHA-256 `f7a38aaee84f38112ed5842ad335c073b10411557fea438dca8c9550e5bdcdd1`, 12.533333s, 376 frames, H.264/AAC, 1920×1080 @ 30 FPS, mono AAC 44.1 kHz, decode PASS.
- Contact sheet markers: narrator (~0.70s), A speaking (~2.80s), B speaking (~5.20s), gap (~8.70s). See `contact-sheet-notes.txt`.
- Browser QA: Script Studio add/delete draft line (6→7→6), Voice Studio dialogue panel visible with narration hidden and 6 merged lines, Timeline subtitle toggle and restore.

## Acceptance status

| Status key | Result |
|---|---|
| DIALOGUE_SOURCE_OF_TRUTH_STATUS | PASS |
| DIALOGUE_UI_STATUS | PARTIAL — one editor per mode; three-page browser action evidence recorded |
| NARRATION_UI_REGRESSION_STATUS | PARTIAL — narration path retained; default mode verified, no full regression |
| VOICE_MODEL_SWITCH_STATUS | PARTIAL — fingerprint/revision verified; single-line regeneration not run |
| SPEAKER_INSTANCE_MAPPING_STATUS | PASS — wrong instance/speaker rejected; six bindings in context |
| SPEECH_ANIMATION_STATUS | PARTIAL — native `say` compiled; no phoneme claim, no visual sign-off |
| LISTENER_REACTION_STATUS | PARTIAL — `nod` scheduled concurrently on a different instance; visual pending |
| NARRATOR_INDEPENDENCE_STATUS | PASS — narrator off-screen, `talking:false`, no rig mouth trigger |
| SPEECH_ACTION_CONCURRENCY_STATUS | PARTIAL — compiled `together`; same-rig conflict rejected; visual pending |
| CAMERA_CONTINUITY_STATUS | PARTIAL — three native shot tracks; no visual approval |
| AUDIO_SYNC_STATUS | PASS — compile sync PASS; MP4 12.533333s, FFprobe/decode PASS |
| SUBTITLE_SYNC_STATUS | PASS — six cues match current lines and compiled timing |
| DIRECTOR_CONTEXT_STATUS | PASS |
| DIRECTOR_VALIDATION_STATUS | PASS — `200`, `errors:[]`, two catalog-only warnings |
| COMPILE_STATUS | PASS |
| RENDER_STATUS | PASS — one 1920×1080/30 FPS H.264/AAC MP4, 12.533333s, decode PASS |
| TARGETED_REGRESSION_STATUS | PARTIAL — legacy plan shape PASS; negative checks PASS; full regression not run |
| SECURITY_STATUS | PASS — unsafe path/code, unknown action and unsupported type rejected |
| TIMEOUT_POLICY_STATUS | PASS — bounded HTTP/compile/browser/render checks; no self-extension |
| TECHNICAL_STATUS | PARTIAL — all targeted technical checks bounded and recorded; perception gates pending |
| VOICE_QUALITY_REVIEW_STATUS | PENDING — not self-approved |
| VISUAL_REVIEW_STATUS | PENDING — not self-approved |
| USER_ACCEPTANCE_STATUS | PENDING — not self-approved |

## Honest limitations

- Native speech is duration-driven mouth animation via the existing runtime `say` path. This is **not** phoneme-level lip-sync.
- `nod` is runtime-verified for definition/timing but remains catalog-only / visual-pending.
- No new voice was generated for the QA switch; only fingerprint/revision behavior was exercised.
- Exactly one QA MP4 was rendered. No prior milestone video was regenerated.
- M5.2 aggregate regression failure remains untouched.
- The user-owned change to `characters/v2-records.js` was preserved and not staged.

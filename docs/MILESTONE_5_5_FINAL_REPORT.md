# M5.5 Final Report — Multi-Character Voice / Dialogue Studio

Date: 2026-11-29  
Baseline: `b322eb2 — M5.4: Extensible character capability contract and anthropomorphic boundary`  
Delivery: local commit only; no push; repository stays unpublished.

## 1. Outcome

M5.5 is **technically complete and verified** on the existing internal Piper CPU Voice Engine. The delivered path is:

`script → dialogue parse/review → voice/character binding → per-segment generation → bounded status → single-line regeneration → actual merge → project narration → real timeline → Director context`

The three perception/acceptance gates remain **PENDING_USER**. Render is **NOT_RUN** by explicit scope decision.

| Gate | Status |
|---|---|
| NARRATION_REGRESSION_STATUS | PASS |
| DIALOGUE_SCRIPT_STATUS | PASS |
| VOICE_PROFILE_STATUS | PASS |
| CHARACTER_VOICE_BINDING_STATUS | PASS |
| MULTI_VOICE_GENERATION_STATUS | PASS |
| SEGMENT_REGENERATION_STATUS | PASS |
| AUDIO_MERGE_STATUS | PASS |
| ACTUAL_DIALOGUE_TIMELINE_STATUS | PASS |
| SUBTITLE_SYNC_STATUS | PASS |
| DIRECTOR_CONTEXT_STATUS | PASS |
| DIRECTOR_COMPATIBILITY_STATUS | PASS |
| REVISION_INVALIDATION_STATUS | PASS |
| BROWSER_QA_STATUS | PASS |
| RENDER_STATUS | NOT_RUN |
| SECURITY_STATUS | PASS |
| TIMEOUT_POLICY_STATUS | PASS |
| TECHNICAL_STATUS | PASS |
| VOICE_QUALITY_REVIEW_STATUS | PENDING_USER |
| VISUAL_REVIEW_STATUS | PENDING_USER |
| USER_ACCEPTANCE_STATUS | PENDING_USER |

Machine-readable evidence: `docs/qa/milestone-5-5-verification.json`.

## 2. What was implemented

### Backend / orchestration
- `tools/m5_dialogue.py`: schema `m5-dialogue/1`, plain `Speaker: line` parser, validation/normalization, save/get, generation, bounded status, resume, single-line regeneration, merge, download/attach and Director handoff.
- `tools/serve.py`: fixed local API routes under `/v2/api/dialogue/...` and `/v2/api/projects/<pid>/dialogue/...`.
- `tools/v2_director.py`: backward-compatible `dialogue` metadata in Director context, including speaker, character instance, voice, actual timing, `estimatedFieldsUsed: false`, and explicit no-lip-sync policy.
- `tools/m5_55_qa.py`, `tools/m5_55_qa_resume.py`, `tools/m5_55_director_validate.py`: bounded QA and Director Plan validation evidence builders.

### UI
- `v2/script.html`: Dialogue Mode, parse/review grid, voice/character/speed/pause editing and revision save.
- `v2/voice.html`: multi-speaker generation, status refresh, per-line preview/regeneration, merge/download and Director push.
- `v2/timeline.html`: speaker, character, voice, actual start/end and timing source columns.

### Engine boundary
No Piper backend rewrite. The existing local routes `/tts/generate-plan`, `/tts/status/<task>`, `/tts/regenerate_chunk`, `/tts/resume/<task>`, `/tts/merge`, `/tts/download_file`, `/tts/preview` and `/narration/profiles` are reused through the browser-safe proxy. The browser never talks to the internal worker origin directly.

## 3. QA fixture and technical evidence

One QA project was used: `p6fd18ed3191`, task `634319544d2c`.

- 1 off-screen narrator, 2 existing human character instances: `default` and `vet`.
- 2 existing local voice profiles only: `minhquang`, `ngochuyen`.
- 6 short lines, pauses `[0.2, 0.6, 0.3, 0.8, 0.4, 0.2]` seconds.
- Final merged duration after regeneration: **12.53 s**.
- Model fingerprints: `minhquang=2481d5fb5a4a0c509fd3b83735e18f73`, `ngochuyen=f494be65c8b679925960a21dc32e3160`.
- Measured segment times (s): `0–1.375`, `1.575–4.067`, `4.667–6.100`, `6.400–8.228`, `9.028–10.554`, `10.954–12.225`.
- Single-line regeneration changed only line index `3`; unchanged chunk hashes remained equal.
- Director Plan validation returned HTTP `200`, `ok:true`, `errors:[]`, `warnings:[]`.
- Existing M5.4 project `p756aaf753ea` remained `narration.ready` with 5 segments; it was not regenerated.

Evidence files:

- `docs/qa/m5-55-targeted.json`
- `docs/qa/m5-55-director-plan-validate.json`
- `docs/qa/milestone-5-5-verification.json`
- `docs/qa/m5-5-evidence/dialogue-final.wav`
- `docs/qa/m5-5-evidence/dialogue-final.mp3`
- `docs/qa/m5-5-evidence/dialogue-final.srt`
- `docs/qa/m5-5-evidence/dialogue-manifest.json`
- `docs/qa/m5-5-evidence/narration.json`
- `docs/qa/m5-5-evidence/ai-context.json`
- `docs/qa/m5-5-evidence/director-validation.json`
- `docs/qa/screenshots/m5-5/script-dialogue.png`
- `docs/qa/screenshots/m5-5/voice-multi.png`
- `docs/qa/screenshots/m5-5/timeline-dialogue.png`

Browser QA loaded exactly those three pages headlessly; `script.log`, `voice.log` and `timeline.log` are empty.

## 4. QA retry record

The main run PASSed narration regression, script save, parse, dialogue save and security validation, then failed at `B_GENERATION_DONE` with `{"error":"worker route is not allowed"}`.

Root cause: `m5_dialogue.call_worker()` only allowed literal worker suffixes, so the required dynamic `/tts/status/<task>` route was blocked. The fix adds narrowly validated dynamic suffixes for `/tts/status/<task>` and `/tts/resume/<task>` while retaining the fixed allowlist.

One retry was run with the existing QA project. It reran only the failed status branch and downstream checks; unchanged PASS checks were carried forward, not rerun. All retry checks passed.

## 5. Security and data boundaries

- Invalid voice ID, unknown speaker, invalid character ID, invalid speed and unsafe `audioArtifactId` were each rejected with HTTP `400`.
- Speaker ID, character instance ID and narrator are separate concepts. A speaking character requires an existing-character binding; the narrator is off-screen.
- No new character record, no new character species/rig, no anthropomorphic character, no Capybara/mascot, no V3/M5.6/M6 and no `D:\TaoGiongDoc` edits.
- No cloud or paid API, no voice cloning, no new voice model.
- The worker suffix allowlist prevents arbitrary worker paths and arbitrary artifact filenames.
- `characters/v2-records.js` and all unrelated QA/cache/project outputs were excluded from the commit.

## 6. Timeout policy

All command classes used bounded limits: source/git 30 s, syntax 30 s, HTTP 15 s, startup 60 s, TTS preview 45 s, fixture generation 120 s, merge 60 s, browser QA 120 s, targeted batch 180 s, Director validation 120 s and render 300 s. No background agent, unbounded polling, concurrent heavy task, full regression, prior-video rerender, reset/clean, user-data deletion, force push or history rewrite was used.

## 7. Limitations and unresolved items

- **No phoneme-level lip-sync.** Director receives dialogue segments and speaking-character metadata, not phoneme timing.
- **Voice identity scope.** Region/dialect is not asserted; identity is the local ONNX model fingerprint.
- **Plain import needs review.** `Speaker: line` labels are metadata only and must be reviewed before generation; after parsing, the editor must bind existing characters and voices.
- **Render not run.** No render artifact or render acceptance is claimed.
- **User gates pending.** Screenshots prove page load, not visual approval. Audio artifacts are available for user review, but voice quality is not self-approved. No user acceptance was recorded.
- **Repository publication unresolved.** Repository visibility and ONNX redistribution license remain open decisions and are not changed by this milestone.

## 8. Delivery state

The implementation, reports and evidence are committed locally on top of `b322eb2`. Nothing was pushed. See `git log -1 --oneline` for the M5.5 commit hash.

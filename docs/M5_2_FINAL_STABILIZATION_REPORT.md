# M5.2 — Final stabilization & bounded acceptance (2026-11-29)

Session start `09:46:25`, report written ~`09:55`; deadline `10:06:25`. No reimplementation of M5.2, no new render, no full regression, no background agent, no push. Source changed locally only. Local commit: `e50bc5bceee5d7919d774495cb3a460b5aff52d0` (`fix(m5.2): stabilize voice, QA evidence and narration gap contract`); a following docs-only commit records this SHA in the JSON report.

## 1. Voice Worker

- Preflight: Studio 8300 healthy; Voice 8130 refused; Studio proxy `/v2/api/voice/tts/health` HTTP 503. Owned worker PID from `run/voice-service.json` was `26820` (started `09:15:20`), no longer alive at `09:47`.
- `run/voice.log` is 0 bytes; no crash trace, exit code or Windows event record found. `stop-studio.bat` would have removed `run/voice-service.json`, but the file remained; QA tools contain no voice kill/stop call. **Root cause UNCONFIRMED** — no evidence supports blaming source or environment conclusively.
- Restarted via the V2-owned launcher (`python tools/m5_voice_service.py start`): new PID `3680`, health 200, both voices `ready`, Studio proxy 200.
- TTS smoke through the Studio proxy: 1 short Vietnamese sentence, `minhquang`, reported duration 3.15 s; downloaded WAV 138,744 bytes, `pcm_s16le` 22,050 Hz mono, ffprobe duration 3.145125 s, ffmpeg decode exit 0; worker still healthy after smoke. Artifacts: `evidence/qa-runs/20261129T0948Z-stabilization/voice-smoke.json` + WAV. Manifest actual-timing evidence reused from `evidence/qa-fixtures/A/tts-manifest.json` (`duration: 21.53`, chunks with `actual_start`/`actual_end`).

## 2. QA evidence preservation

- `tools/m5_2_qa_fixtures.py` now writes every new QA run to `evidence/qa-runs/<runId>/<A|B>/` with `--run-id` (UTC timestamp by default). Reports include `runId`, `startedAt`, `finishedAt`, `sourceRevision`, `scope`, artifact path/hash manifest, structured timeout/network records and failure reason.
- Publishing logic keeps the last **successful** aggregate at `docs/qa/m5-2-qa-fixtures.json` and always writes the current attempt to `docs/qa/m5-2-latest-attempt.json` plus `<run>/run.json` and `<run>/aggregate.json`. A FAIL no longer erases an earlier PASS; a stale PASS no longer hides the current FAIL.
- Verified with a deliberate temp-directory test: FAIL published to latest-only while old PASS aggregate stayed intact; PASS then replaced the aggregate. Fixture A/B were **not** rerun and no report was fabricated. Fixture B stays PARTIAL: valid MP4/timings, incomplete report.

## 3. AI Context correctness

- Confirmed context A reported `narration.gaps = 0` while its five segments have four real gaps (0.68 / 0.58 / 0.68 / 0.68 s) and a 0.677 s tail. Root cause: exporter read `gapCount` from `pauseAfter`, which is absent in the stored narration.
- Fixed `tools/v2_director.py`: `narration_gap_contract()` now measures gaps from `actual_start`/`actual_end` and audio duration, keeps the legacy integer `gaps` field, adds `gapDetails`, `leadIn`, `tailPadding`, `gapPolicy`, and exports `actual_start`/`actual_end` aliases while preserving all original fields/cues/hash.
- Instructions now state absolute timeline, `talking:false` independence, multi-character concurrency, scene coverage, measured-duration limits, prop/partner requirements and visual-pending policy.
- Re-exported only to the QA audit folder `evidence/qa-runs/20261129T0948Z-stabilization/context-audit/` (from QA director project `m5_pd28702ad7b4`): 5 segments, 4 gaps, 0.677 s tail, 5 subtitle cues, same audio SHA-256 prefix `fba54d7f7138`, 0 `productionReady`, `m4-context/1`, revision `1:a94d22e30959d60e`. No user project/plan was overwritten.

## 4. Action duration contract (representative, evidence-based)

Checked catalog entries against `docs/qa/m5-1-action-review.json` provenance, not `defaultDuration=1.38s`:

| Action | Entry | Direct method | Median | Visual / prop note |
|---|---|---|---:|---|
| wave | people:1 | `wave` | 2.25 s | runtime-verified, visual-pending |
| walk | people:42 | `walk` | 2.43 s | runtime-verified, visual-pending |
| lookAt | people:34 | `lookAt` | 1.90 s | runtime-verified, needs declared target, visual-pending |
| sitDown → standUp | people:37 | `sitDown` only | 2.70 s | combo measurement incomplete; stool prop required; visual-pending |
| handOver / take | people:55 / people:56 | `handOver` / `take` | 1.33 s each | cup prop, `interactionVerified:false`, visual-pending |

Alias/variant/combo entries do not inherit another method's measurement. No new runtime measurement was attempted within the budget; contract remains PARTIAL for visual and combo completeness.

## 5. Scene duration boundary

Reused valid evidence: `evidence/qa-fixtures/A/report.json` → `video.timeline.status=PASS`, all 4 scene starts delta 0 frames, 3 inter-scene gaps rendered at declared frame counts (20/16/19), video 646 frames / 21.533333 s vs narration 21.53 s; `compile.sync.status=PASS`. Source `v2_director.render_project()` renders each scene, trims it to the compiled span (`span*30` frames), pads gaps to exact frames and muxes narration; the longer raw idle tails reported by the timing probe are cut correctly. No new render was needed.

## 6. Tests run, reused, skipped

| Test | Status | Evidence / note |
|---|---|---|
| Voice restart + health (worker, Studio proxy, voices) | PASS | `m5_voice_service.py start`, HTTP 200, both voices ready |
| Voice TTS smoke + WAV decode + hash | PASS | `voice-smoke.json`, 3.145125 s, decode rc 0 |
| Python syntax (3 changed tools) | PASS | `py_compile`, 09:50–09:54 |
| Intentional timeout probes (previous session) | PASS | structured TIMEOUT records |
| QA run isolation/publish logic | PASS | temp-directory simulation, no fixture rerun |
| Narration gap contract + QA-only export | PASS | context audit folder, gaps 4 / tail 0.677 |
| Representative action duration review (5 items) | PARTIAL | evidence-based, no new browser measurement |
| Scene duration boundary | PASS (reused) | fixture A render timeline, no new render |
| M5.1 baseline integrity | PASS | `git diff HEAD -- .../validation.json` clean; HEAD descends from `31f69b4` |
| MP4 checksum A | PASS | `885c1d49…4055` matches report |
| Targeted regression, no browser | FAIL | `evidence/qa-runs/20261129T0948Z-stabilization/regression/report-retry.json` — only `qaFixtureEvidencePresent` fails (stale aggregate). First run also failed the old exact-HEAD check; changed to ancestry check and retried once. Voice checks now PASS. |
| Browser QA (max 3 pages) | NOT_RUN | no source change requiring browser recheck; budget preserved |
| Fixture A/B rerender, full M0–M5.1 regression, 157-action retest | NOT_RUN | explicitly out of scope |

Command timeouts actually enforced (seconds): Git/file 30, health 10, voice start 60, voice smoke 90, syntax 30, targeted regression 180, context export 30, ffprobe/hash 30. No process tree needed cleanup; no timeout occurred this session.

## 7. Acceptance status

| Key | Status |
|---|---|
| VOICE_WORKER_ROOT_CAUSE_STATUS | UNCONFIRMED |
| VOICE_WORKER_STABILITY_STATUS | PASS (observed after restart + smoke; long-term cause unknown) |
| VOICE_GENERATION_STATUS | PASS |
| QA_EVIDENCE_PRESERVATION_STATUS | PASS |
| NARRATION_GAP_CONTRACT_STATUS | PASS |
| ACTION_DURATION_CONTRACT_STATUS | PARTIAL |
| SCENE_DURATION_BOUNDARY_STATUS | PASS |
| CONTEXT_EXPORT_STATUS | PASS |
| REGRESSION_STATUS | FAIL |
| BASELINE_PRESERVATION_STATUS | PASS |
| TIMEOUT_POLICY_STATUS | PASS |
| PRODUCTION_USER_GUIDE_STATUS | PASS |
| TECHNICAL_STATUS | PARTIAL |
| VISUAL_REVIEW_STATUS | PENDING_USER |
| USER_ACCEPTANCE_STATUS | PENDING_USER |

`REGRESSION_STATUS=FAIL` is honest: only the stale QA aggregate check remains. It was **not** edited to force PASS; once a clean fixture run succeeds, `m5_2_qa_fixtures.py` will publish a real PASS aggregate.

## 8. Next user step

Follow `docs/M5_2_PRODUCTION_USER_GUIDE.md` to create one real project, generate narration, export AI Context, send it to ChatGPT Web, import the returned Director JSON, then Validate → Compile → Preview → Render. Review the resulting MP4 yourself; only you can set `VISUAL_REVIEW_STATUS` and `USER_ACCEPTANCE_STATUS`. Do not start Milestone 6 or V3.

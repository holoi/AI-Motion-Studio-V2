# NOTICE — provenance, licensing and V2 changes

## Upstream

This repository is built from the approved upstream project:

- Project: `character-skill-build`
- URL: <https://github.com/tinhthanh/character-skill-build>
- Imported commit: `f7f3512ea5a5b0d2e69469c90ca387e684803a1d`
- Runtime version: `0.81.0`
- License: MIT, `Copyright (c) 2026 tinhthanh` — full text in `LICENSE`.
- Upstream README is preserved verbatim at `docs/UPSTREAM_README.md`; `CHANGELOG.md`, `SKILL.md`, `docs/` and `references/` were imported unchanged.

The import copied the upstream tree except `.git`, `.hyperframes`, `__pycache__/` and `*.pyc`. No code or assets were copied from `D:\AI-Motion-Studio`, `D:\AI-Motion-Studio-Archive` or `D:\TaoGiongDoc\CapCapTTS`; those directories were not modified. No V1 rig, Posecraft, OpenBone, Motion Capture, Blender or Procedural Limb code is present.

## Third-party components

| Component | How it is used | License / notice |
| --- | --- | --- |
| Character runtime, Studio, tools | Vendored from upstream commit above | MIT — `LICENSE` |
| GSAP 3.15.1 | `vendor/gsap-3.15.1.min.js`, loaded locally by Studio and copied into render compositions | GSAP has its own license; the bundled file keeps its upstream header (`https://gsap.com`). See <https://gsap.com/docs/v3/Installation/> for current terms. |
| HyperFrames CLI 0.9.52 | Cached with npm and invoked offline via `npx --offline hyperframes@0.9.52`; not checked into this repository | Apache-2.0, `Copyright 2026 HeyGen, Inc.` — <https://github.com/heygen-com/hyperframes> |
| FFmpeg 9.0.2 | Installed locally on the host; used to encode/probe MP4 evidence | FFmpeg build-specific licenses; see the installed `ffmpeg -L` output |
| Pillow 13.0.0 | Installed only in `D:\AI-Motion-Studio-V2\.venv` for upstream image checks | HPND / historical Pillow license |
| CapCapTTS CPU backend (M5) | Copied read-only source into `modules/voice`, adapted to V2-relative roots and PATH ffmpeg; no frontend/electron/GPU/clone code copied | Apache-2.0 — full text in `modules/voice/docs/SOURCE_LICENSE.txt` |
| Piper TTS 1.8.0 / ONNX Runtime 1.32.0 | Installed in the locally created `modules/voice/.venv`; CPU-only synthesis of the two existing Vietnamese voices | Upstream package licenses and notices are retained in the local `.venv` `*.dist-info` metadata; no license text was rewritten here |
| `minhquang.onnx`, `ngochuyen.onnx` | Existing Piper voice assets copied into `modules/voice/models/piper`; no new voice, no cloning | Apache-2.0 project notice in `modules/voice/docs/SOURCE_LICENSE.txt`; original assets came from `Hacht/CapCapResource` per the copied source docs |
| Be Vietnam Pro | No longer used: Google Fonts links were removed in Milestone 2; UI uses system fonts | SIL Open Font License 1.1 (not bundled, not requested at runtime) |

`references/img/*.jpg` (lighting examples) and the WAV clips under `examples/*/voice/` and `examples/voiceover/` came with upstream. No separate provenance or license file for those individual media assets was found in the upstream commit; they remain under the repository's MIT notice, and their original speaker/recording provenance was not asserted by these handoffs. No new third-party media was added in Milestone 2. Milestone 3 added only project-authored SVG backgrounds (`v2/data/backgrounds/*.svg`, CC0-1.0) and generated prop thumbnails (`v2/data/prop-thumbs/*.svg`); no external image, font, model or audio asset was imported.

### M5.7 voice provenance clarification

Milestone 5.7 did **not** add, rename, clone or redistribute any voice weights. `minhquang.onnx` and `ngochuyen.onnx` remain the two local files already present in V2; their copied source docs identify `Hacht/CapCapResource`, while dataset/voice-speaker rights and commercial redistribution of the weights remain `UNVERIFIED` in `modules/voice/registry/voices.json`. The registry keeps SHA-256/fingerprint values and reports license honestly instead of asserting commercial clearance.

Researched but **not integrated**: `vivos` (dataset CC BY-NC-SA 4.0 — noncommercial), `25hours_single` (dataset license Unknown), `vais1000` (Piper official but dialect/dataset rights unverified), `nmh19xx/mhtools-piper-voices` and `congchualong/piper-voices` (Apache-2.0 repo metadata only; provenance/voice rights unverified), and V-TTS `SM`/`SF` (Southern claim in a Space README, but ONNX repo returned 401 and the engine is not Piper). No third-party weight was downloaded or committed. Full URLs and revision IDs are in `docs/M5_7_VIETNAMESE_VOICE_RESEARCH.md`.

## Evidence

The following evidence files were generated **from V2**, not copied from V1 or upstream.

Milestone 1:

- `evidence/v2-home.png`
- `evidence/v2-character-studio.png`
- `evidence/v2-character-gallery.png`
- `evidence/v2-baseline.mp4`
- `evidence/v2-scene-json-test.mp4`

Milestone 2:

- `evidence/m2-character-library.png`
- `evidence/m2-character-builder.png`
- `evidence/m2-family-gallery.png`
- `evidence/m2-body-proportions.png`
- `evidence/m2-action-contact-sheet.png`
- `evidence/m2-character-action-test.mp4`
- `evidence/m2-family-scene-test.mp4`

Milestone 3:

- `evidence/m3-scene-studio.png`
- `evidence/m3-background-library.png`
- `evidence/m3-prop-library.png`
- `evidence/m3-action-studio.png`
- `evidence/m3-timeline.png`
- `evidence/m3-story-contact-sheet.png`
- `evidence/m3-family-story.mp4`
- `evidence/m3-vertical-story.mp4`
- `evidence/m3-family-story.scene.json`
- `evidence/m3-vertical-story.scene.json`

Milestone 3.1 (added, not replacing Milestone 3):

- `evidence/m3-1-scene-studio.png`
- `evidence/m3-1-scene-studio-1366.png`
- `evidence/m3-1-vertical-preview.png`
- `evidence/m3-1-vertical-preview-1366.png`
- `evidence/m3-1-preview-render-comparison.png`
- `evidence/m3-1-prop-interaction-sheet.png`
- `evidence/m3-1-story-contact-sheet.png`
- `evidence/m3-1-family-story.mp4`
- `evidence/m3-1-vertical-story.mp4`
- `evidence/m3-1-family-story.scene.json`
- `evidence/m3-1-vertical-story.scene.json`

Milestone 4 (added, not replacing Milestone 0–3.1):

- `evidence/m4-director-studio.png`
- `evidence/m4-narration-timeline.png`
- `evidence/m4-ai-context-export.png`
- `evidence/m4-director-validation.png`
- `evidence/m4-multiscene-preview.png`
- `evidence/m4-director-story.mp4`
- `evidence/m4-story-contact-sheet.png`
- `evidence/m4-audio-sync-report.json`
- `evidence/m4-ai-director-context.json`
- `evidence/m4-ai-director-instructions.md`
- `evidence/m4-director-plan.json`
- `evidence/m4-director-plan-a.json`
- `evidence/m4-director-plan-b.json`

Milestone 5 (added, not replacing Milestone 0–4):

- `evidence/m5-studio-home.png`
- `evidence/m5-projects.png`
- `evidence/m5-script.png`
- `evidence/m5-voice-studio.png`
- `evidence/m5-master-timeline.png`
- `evidence/m5-director-studio.png`
- `evidence/m5-render-manager.png`
- `evidence/m5-outputs.png`
- `evidence/m5-settings-qa.png`
- `evidence/m5-action-catalog.json`
- `evidence/m5-voice-preview.wav`
- `evidence/m5-voice-preview.srt`
- `evidence/m5-voice-manifest.json`

The M4 audio is a real MP3 imported read-only from `D:\TaoGiongDoc\CapCapTTS\data\audio\81ff6c13a307` (first 8 chunks, `41.312653s`, SHA256 `15ec5108f388a80a673f2a1a0b29438fdb1feda99ab26686f01ff8edd2dda213`). No TTS/Whisper model, voice conversion or ChatGPT API/key was used in M4. In M5 a *local copy* of the existing CPU TTS engine was placed under `modules/voice`; it uses the same two Piper voices, generates new audio only when the user asks, never reads `D:\TaoGiongDoc` at runtime, and performs no voice cloning. Older `evidence/character-*` files were already present and approved in Milestone 0; they were preserved and their SHA256 hashes were verified against `evidence/MANIFEST.txt`. The Milestone 0/1/2/3/3.1/4 hashes are unchanged after Milestone 5. See `evidence/MANIFEST.txt` (68 entries: 30 older + 11 M3.1 + 14 M4 + 13 M5) and `docs/qa/milestone-2-verification.json`, `docs/qa/milestone-3-verification.json`, `docs/qa/milestone-3-1-verification.json`, `docs/qa/milestone-4-verification.json`, `docs/qa/milestone-5-verification.json` for current hashes and technical checks.

## Changes made on top of upstream `f7f3512`

### Milestone 1 (baseline, `ee0c09a`)

1. `.gitignore` — ignore `.venv/`, `tmp/`, `run/`, generated scene outputs; allow `evidence/*.png`.
2. `tools/scene.py` — catch `ValueError` from `os.path.relpath()` when the tool's CWD and the scene output are on different drives (C: ↔ D:); print the absolute target instead. No scene logic changed.
3. `studio/index.html` — load the vendored `../vendor/gsap-3.15.1.min.js` instead of the cdnjs GSAP 3.12.2 URL.
4. New Windows launchers/environment: `env-v2.bat`, `check-environment.bat`, `start-studio.bat`, `stop-studio.bat`, `bin/python3`, `bin/start-studio.ps1`.
5. V2 presentation/render assets: `v2/index.html`, `v2/render/baseline/` (self-contained copies of `dist/character.slim.js` and `vendor/gsap-3.15.1.min.js`), `v2/scenes/v2-scene-test.json`, and the generated `v2/scenes/test-scene/` composition (JS/audio copies, cues and timings).
6. `configs/vet.json` was created temporarily by the Studio save/reopen test with `faceShape.halfWidth: 50.5`, then removed and `dist/` rebuilt to the pristine upstream state (`__setBakedConfigs({})`). The test logs remain in `docs/qa/`; no upstream character definition was edited in that handoff.
7. Handoff documentation and QA logs under `README.md`, `NOTICE.md`, `docs/` and `docs/qa/`.

### Milestone 2 (after `ef4246f`)

1. `characters/v2-adapter.js`, `characters/v2-records.js`, `configs/<id>.json`, `tools/v2_generate_characters.py` — one data-driven adapter and generated records/configs for six new presets plus user characters; `tools/build.py` bakes the configs into `dist/character.iife.js` and `dist/character.slim.js`.
2. `tools/v2_catalog.js`, `v2/data/catalog.json` — inventory generated from the runtime itself (`VGCharacter.list()`), distinguishing actions, combos, aliases and variants.
3. `tools/serve.py` — V2 JSON-filesystem API with atomic writes, config/ID validation, binary-safe thumbnails, trash/restore and runtime+catalog rebuild.
4. `v2/shell.css`, `v2/shared.js`, `v2/index.html`, `v2/library.html`, `v2/builder.html`, `v2/catalog.html` — unified Vietnamese desktop-first shell; library, builder and asset catalog pages.
5. `tools/chrome_run.py` — `--offline` DNS blocking, `--network-log` and awaitable `--steps` for driving the real Builder save flow.
6. `tools/v2_offline_check.py` — per-page timeouts; reports `PARTIAL` instead of hanging if a check cannot finish.
7. `studio/index.html` — Google Fonts links removed; system fonts instead.
8. `v2/render/action-test/`, `v2/scenes/m2-family-scene.json` and its generated composition — final action and user-character scene checks.
9. Documentation: `docs/MILESTONE_2_FINAL_REPORT.md`, `docs/qa/milestone-2-verification.json` and M2 QA logs.

### Milestone 3 (after `fde2834`)

1. `tools/serve.py` — added Scene/Background/Render APIs with atomic project writes, build worker, render job logs/timeouts/cancel. Milestone 2 routes and payload shapes were left intact.
2. `tools/v2_scene_data.py` — generated `v2/data/scene-library.json` (17 props, 10 held props, 157 actions, 12 moods, 16 combos) and 27 prop thumbnail SVGs from the existing runtime catalog.
3. `tools/v2_scene_build.py` — validates with upstream `tools/scene.py`, compiles through the same tool, injects per-character config snapshots into the generated composition, and records `build.json`. No JS is evaluated from JSON and invalid asset IDs are errors, not silent defaults.
4. `tools/m3_offline_check.py` — per-page offline check for Scene Studio and three M3 compositions; writes separate M3 results without touching M2 results.
5. `v2/scene.html`, `v2/shell.css`, `v2/shared.js`, `v2/index.html` — desktop-first three-column Scene Studio with library tabs, properties, seven-track timeline, preview transport, save/open/import/export/undo/redo, validate/compile/preview/render modal and an M3 card/nav item.
6. `v2/data/backgrounds/` — five original SVG backgrounds plus a vertical yard variant and full metadata; user imports are restricted to PNG/JPG/SVG data URLs and SVGs with scripts/external URLs/foreignObject are refused.
7. `v2/scenes/m3-family-story.json`, `v2/scenes/m3-vertical-story.json`, `v2/scenes/m3-camera-test.json` and generated compositions — acceptance scenes plus a compiler-only 3D camera pan/zoom check; project metadata and snapshots live separately in `v2/data/scenes/`.
8. Documentation: `docs/MILESTONE_3_FINAL_REPORT.md`, `docs/qa/milestone-3-verification.json`, M3 offline logs and evidence hashes in `evidence/MANIFEST.txt`.

### Milestone 3.1 (after `5fd9345`)

1. `tools/v2_scene_build.py` — orientation-aware caption layout and safe areas, disabled-caption handling, story-rule warnings, `durationSource`/`timelineDuration` build metadata and cross-drive `relpath` fallback. The authoritative duration comes from `timings.json`/`build.json`/`data-duration`; raw `tl.duration()` remains debug-only.
2. `tools/serve.py` — `GET /api/v2/scenes/<id>/validate`, render output restricted to `v2/output/<name>.mp4`, containment/shell-safety checks, static path traversal blocked, SVG script/external URL/foreignObject refused, env-only render worker, locked jobs and cancel scoped to the job's recorded PID/tree with `cancelKill` logging.
3. `v2/scene.html`, `v2/shell.css`, `v2/shared.js`, `v2/index.html` — crop-free fit preview at native 16:9/9:16, timeline using authoritative duration, fixed bottom timeline with independent panel scroll, action search/groups/selected state, subtitle controls, Vietnamese labels, main-UI Milestone labels removed, debug moved to Advanced and step/dialogue speed wording corrected.
4. `tools/m3_1_offline_check.py` — per-page offline check for V2 pages, Scene Studio, two M3.1 compositions and an M3 regression composition; writes a new result file and preserves M2/M3 results.
5. `v2/scenes/m3-1-family-story.json`, `v2/scenes/m3-1-vertical-story.json`, their project/snapshot files, generated compositions and two MP4s — final story has the child showing and drinking from the cup; the mother does not drink; there is no final `standUp`. The five-interaction proof used a temporary instrumented composition only.
6. Documentation: `docs/MILESTONE_3_1_FINAL_REPORT.md`, `docs/qa/milestone-3-1-verification.json`, `docs/qa/m3-1-*.json`/`.txt` detail files and 11 new `evidence/MANIFEST.txt` entries.

### Milestone 4 (after `b4bfbb3`)

1. `tools/v2_director.py` — read-only narration import from TaoGiongDoc manifests/WAV/MP3/SRT with ffprobe + full-decode verification; authoritative `actual_start`/`actual_end`; AI Context export, Director Plan validator, data-only Scene JSON adapter (`leadIn:0`, `gap:0`, idle waits), re-timing loop, absolute sync report, multi-scene compile/render with frame-exact gap/tail pads.
2. `tools/serve.py` — Director project/narration/context/validate/compile/render/cancel APIs with job worker; static handler rejects raw, encoded and double-encoded `..` segments and backslashes before `normpath`.
3. `tools/scene.py`, `tools/v2_scene_build.py` — accept only non-negative numeric `leadIn`/`gap` so the adapter can remove implicit lead-in without touching runtime; no action/rig changes.
4. `v2/director.html`, `v2/shared.js`, `v2/index.html` — six-step Director Studio and navigation/card. Director JSON is data only; validator refuses code, path traversal and prototype-pollution keys before compile.
5. `tools/m4_offline_check.py`, `tools/m4_security_check.py`, `v2/data/director/projects/m4-story/`, three generated compositions and `evidence/m4-director-story.mp4`.
6. Documentation: `docs/MILESTONE_4_FINAL_REPORT.md`, `docs/qa/milestone-4-verification.json`, M4 offline/security/sync detail files and 14 new `evidence/MANIFEST.txt` entries.

### Milestone 5 (after `b45c18e`)

1. Launchers: `check-environment.bat`, `start-studio.bat`, `stop-studio.bat` now run `tools/m5_preflight.py`; full mode resolves `npx.cmd` offline, so `hyperframes_offline` reports PASS. Default V2 address remains `http://127.0.0.1:8300/v2/`.
2. `modules/voice/` — independent copy of the approved CapCapTTS CPU backend, two Piper ONNX voices/configs, dictionaries, source docs/license/reports and a locally created `.venv`. Source caches, old task outputs, frontend/electron, GPU/clone code and source `.venv` were excluded. Locally generated QA task outputs were removed after evidence capture. No symlink/junction/reparse point; no absolute `D:\TaoGiongDoc` path in runtime code/config.
3. `tools/m5_voice_service.py` owns worker `127.0.0.1:8130` lifecycle with state + signature + command-line validation; `tools/m5_voice_proxy.py` exposes only an allowlist under `/v2/api/voice/*`; `tools/m5_voice_artifact_check.py` records real WAV/SRT/manifest evidence using `actual_start`/`actual_end`.
4. `tools/m5_projects.py` provides the unified `v2/projects/<id>/` store with immutable script versions, narration attach, Director handoff `m5_<id>`, ZIP package/import and trash/delete. `tools/serve.py` adds projects/catalog/system/voice routes without changing M2–M4 route shapes.
5. `tools/m5_action_catalog.py` builds the single-source 243-row qualification catalog; `tools/v2_director.py` overlays qualification fields without changing M4 keys or `m4-context/1`. `visual-approved` stays 0.
6. `v2/projects.html`, `script.html`, `voice.html`, `timeline.html`, `render.html`, `outputs.html`, `settings.html`, `m5.css`, plus `director.html?pid=<id>` and `index.html` nav changes. No runtime, rig, SVG/GSAP or preset file was rewritten.
7. QA/evidence tools: `m5_browser_qa.py`, `m5_endpoint_smoke.py`, `m5_security_offline_check.py`, `m5_copy_path_report.py`, `m5_director_qualification_check.py`, `m5_launcher_e2e.py`, `m5_manifest_update.py`. Documentation: `docs/M5_ARCHITECTURE.md`, `docs/M5_CHATGPT_WEB_HANDOFF.md`, `docs/MILESTONE_5_FINAL_REPORT.md`, `docs/qa/milestone-5-verification.json` and 13 new manifest entries.

No runtime, character definition, SVG geometry, skeleton, GSAP animation, action preset, facial expression or animal animation was rewritten in Milestone 3, 3.1, 4 or 5. No new Rig Engine was introduced; no character is drawn from basic primitives, and no new per-character render function exists. Milestone 4 used only existing runtime V2 configuration, existing backgrounds and the imported real narration audio. Milestone 5 copied the already-approved CPU TTS engine for internal use but did not alter it or add voice cloning. Production-ready actions were limited to the M3.1 runtime-verified set; `drink` remains visually PARTIAL.

## Offline status

**Full within the process scope.** All V2 pages and the original Studio load JavaScript, fonts and assets locally; `tools/v2_offline_check.py` opened 7/7 M2 pages, `tools/m3_offline_check.py` opened 4/4 M3 pages and `tools/m3_1_offline_check.py` opened 9/9 M3.1 pages with external DNS refused, recording 0 external requests and 0 page errors. `tools/m4_offline_check.py` applies the same process-scoped DNS/proxy denial to Director Studio and the three M4 compositions. `tools/m5_browser_qa.py` applies it to all nine unified M5 pages: 9/9 PASS, 0 external requests, 0 page errors. HyperFrames is pinned to cached `0.9.52` and invoked with `npx.cmd --offline`; M5 preflight verifies this. The voice worker binds only `127.0.0.1:8130` and the browser reaches it only through `/v2/api/voice/*`. Host firewall changes require admin and were not applied, so OS-wide isolation is not claimed (`HOST_NETWORK_ISOLATION_STATUS=PARTIAL`). See `docs/qa/m2-offline-results.json`, `docs/qa/m3-offline-results.json`, `docs/qa/m3-1-offline-results.json`, `docs/qa/m3-1-offline-render.json`, `docs/qa/m4-offline-results.json`, `docs/qa/m5-browser-qa.json` and `docs/qa/m5-security-offline.json`; this is a technical check, not an aesthetic review.

## Git

Baseline commit: `ee0c09a006e13ddb3116e7f265891639d87121a5`. Milestone 1 handoff: `ef4246f`. Milestone 2 implementation commit: `a1789a7dafc7a30ffbf07128ab0830c1eb2192c9` (followed by a docs-only commit recording this hash). Milestone 3 implementation commit: `602c39d6e136385769234a23412d7293ddcd191f` (followed by a docs-only commit recording this hash). Milestone 3.1 implementation commit: `5fd934584f25f319f1a78efb3d3128f4dffdd9b4` (followed by docs commit `b4bfbb388be632182655421fbce3ea21b3c4c24b` recording this hash). Milestone 4 implementation and docs commits are recorded in `docs/qa/milestone-4-verification.json`. Milestone 5 local commits: `e583073c9362afbd9338dc83040acfd1a1739cc3` (launchers/preflight), `738e644a0dc2210e23427ba8abb07321dccdc8b7` (voice runtime/service/proxy), `446dae63a7394204629883e4d8bbd202023a02e3` (project/catalog/Director UI), `a446c3a9595cd26cbcbb349c42748ceef1e871b8` (QA tools), followed by a docs/evidence commit. No push was performed. Git ownership on this host requires a per-command override:

```powershell
git -c safe.directory='D:/AI-Motion-Studio-V2' -C 'D:\AI-Motion-Studio-V2' <command>
```

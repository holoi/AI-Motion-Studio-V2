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
| HyperFrames CLI 0.9.52 | Fetched on demand with `npx --yes hyperframes@0.9.52`; not checked into this repository | Apache-2.0, `Copyright 2026 HeyGen, Inc.` — <https://github.com/heygen-com/hyperframes> |
| FFmpeg 9.0.2 | Installed locally on the host; used to encode/probe MP4 evidence | FFmpeg build-specific licenses; see the installed `ffmpeg -L` output |
| Pillow 13.0.0 | Installed only in `D:\AI-Motion-Studio-V2\.venv` for upstream image checks | HPND / historical Pillow license |
| Be Vietnam Pro | Linked by `studio/index.html` from Google Fonts; not bundled as a font file | SIL Open Font License 1.1 |

`references/img/*.jpg` (lighting examples) and the WAV clips under `examples/*/voice/` and `examples/voiceover/` came with upstream. No separate provenance or license file for those individual media assets was found in the upstream commit; they remain under the repository's MIT notice, and their original speaker/recording provenance was not asserted by this Milestone 1 handoff.

## Evidence

The following evidence files were generated **from V2**, not copied from V1 or upstream:

- `evidence/v2-home.png`
- `evidence/v2-character-studio.png`
- `evidence/v2-character-gallery.png`
- `evidence/v2-baseline.mp4`
- `evidence/v2-scene-json-test.mp4`

Older `evidence/character-*` files were already present and approved in Milestone 0; they were preserved and their SHA256 hashes were verified against `evidence/MANIFEST.txt`. See `evidence/MANIFEST.txt` and `docs/qa/milestone-1-verification.json` for current hashes and technical checks.

## V2 Windows/offline layer

Only these changes were made on top of upstream `f7f3512`:

1. `.gitignore` — ignore `.venv/`, `tmp/`, `run/`, generated scene outputs; allow `evidence/*.png`.
2. `tools/scene.py` — catch `ValueError` from `os.path.relpath()` when the tool's CWD and the scene output are on different drives (C: ↔ D:); print the absolute target instead. No scene logic changed.
3. `studio/index.html` — load the vendored `../vendor/gsap-3.15.1.min.js` instead of the cdnjs GSAP 3.12.2 URL. The Google Fonts links were intentionally left as upstream.
4. New Windows launchers/environment: `env-v2.bat`, `check-environment.bat`, `start-studio.bat`, `stop-studio.bat`, `bin/python3`, `bin/start-studio.ps1`.
5. V2 presentation/render assets: `v2/index.html`, `v2/render/baseline/` (self-contained copies of `dist/character.slim.js` and `vendor/gsap-3.15.1.min.js`), `v2/scenes/v2-scene-test.json`, and the generated `v2/scenes/test-scene/` composition (JS/audio copies, cues and timings).
6. `configs/vet.json` was created temporarily by the Studio save/reopen test with `faceShape.halfWidth: 50.5`, then removed and `dist/` rebuilt to the pristine upstream state (`__setBakedConfigs({})`). The test logs remain in `docs/qa/`; no upstream character definition was edited in the handoff.
7. Handoff documentation and QA logs under `README.md`, `NOTICE.md`, `docs/` and `docs/qa/`.

No runtime, character definition, SVG geometry, skeleton, GSAP animation, action preset, facial expression or animal animation was rewritten.

## Offline status

**Partial.** Studio JavaScript and all render assets are local; the Google Fonts stylesheet remains in `studio/index.html`, so without network access the UI falls back to `system-ui`. Do not describe this Milestone as fully offline.

## Git

Baseline commit: `ee0c09a006e13ddb3116e7f265891639d87121a5`. No push was performed. Git ownership on this host requires a per-command override:

```powershell
git -c safe.directory='D:/AI-Motion-Studio-V2' -C 'D:\AI-Motion-Studio-V2' <command>
```

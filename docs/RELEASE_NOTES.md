# AI-Motion-Studio V2 — Full Project Release

- Release date: 2026-12-11
- Branch: `release/v2-full-2026-12-11`
- Base: `master` at `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Scope: complete current project, not a Stage 1B.3-only release

## Highlights

- **Complete V2 studio:** Character Library/Builder, Scene Studio, Director/timeline, dialogue and lip-sync integration, Voice Studio, projects, render manager, outputs, settings, and Storage Manager.
- **Voice backend:** internal CPU voice worker, two tracked Piper models (`minhquang`, `ngochuyen`), voice registry, script analysis, TTS task lifecycle, chunk merge, and audio trim.
- **Path isolation:** shared `PathManager`, voice backend path resolution, QA/production root separation, canonical containment, fail-closed QA routing, and storage lifecycle.
- **Stage 1B.3 stabilization:** manifest chunk path containment, route-level task-ID validation, portrait/landscape caption geometry, 1280×720 compact landscape caption, and controlled QA evidence.
- **Tests and evidence:** complete `tools/tests` suite, Stage 1B.3 QA evidence, maintenance reports, and release-scope evidence index.

## Verification

```text
python -m pytest -q tools/tests
115 passed, 3 skipped, 0 failed
94 subtests passed
```

The three skips are Windows symlink-privilege limitations (`WinError 1314`), not product failures. The Stage 1B.3 landscape render was also verified at 1280×720, 30 fps, H.264/AAC mono, 669 frames, 22.300 s, with the compact caption inside safe margins and clear of character feet.

Visual Review, Audio Listening Review, and User Acceptance remain **PENDING_USER**. No human acceptance is claimed.

## Installation

1. Clone the repository on Windows.
2. Create/activate the project Python virtual environment and install voice dependencies:

   ```bat
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install -r modules\voice\requirements.txt
   ```

   The toolkit also uses Pillow and pytest; install them in the same environment if they are not already present.

3. Ensure FFmpeg/ffprobe and a local Chrome installation are available.
4. Use the pinned offline HyperFrames cache (`hyperframes@0.9.52`) as documented in `README.md`.
5. Start the studio:

   ```bat
   call check-environment.bat
   call start-studio.bat
   ```

   Default URL: <http://127.0.0.1:8300/v2/>.

The Piper ONNX models are tracked at `modules/voice/models/piper/`. No model download is required for the two supported voices.

## Run Tests

```bat
.venv\Scripts\python.exe -m pytest -q tools\tests
```

## Generate TTS and Render

Follow `README.md` for the launcher, Voice Studio, Director, Scene Studio, and HyperFrames render commands. QA isolation uses `AMS_PATH_MODE=qa`, `AMS_QA_ROOT`, and `AMS_QA_RUN_ID`; the default production paths remain unchanged.

## Not Included in Git

The release intentionally excludes local/generated state that is not needed to run the project:

- generated scenes/projects: `v2/scenes/`, `v2/projects/`, `v2/data/director/`, `v2/data/scenes/`
- render jobs/cache: `v2/render/jobs/`, `v2/render/cache/`, `v2/render/tmp/`
- local environment/state: `.venv/`, `tmp/`, `run/`, logs, PID files
- local media renders and audio not already tracked as project evidence
- QA ZIP bundles under `docs/qa/` (reports and manifests remain tracked)
- temporary `tools/_tmp_*` scratch scripts and `_x.ps1`

These files remain on the development machine; they are not deleted.

## Known Limitations

- Visual, audio-listening, and user acceptance are not completed.
- `tools/check_scene.py` remains PARTIAL on Windows due to upstream shell-script assumptions.
- Some motion/contact validators remain tolerance-sensitive and are reported as PARTIAL in the M5.12–M5.14 evidence.
- Host-level network isolation is PARTIAL; offline checks are process-scoped.
- Director JSON from ChatGPT Web and real long-form video acceptance remain user-owned steps.

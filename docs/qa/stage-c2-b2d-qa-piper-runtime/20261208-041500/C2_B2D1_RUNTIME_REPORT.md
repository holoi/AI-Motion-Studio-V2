# C2-B2D.1 Controlled QA Worker Startup + Real Piper TTS Smoke

## Scope
Runtime proof only. No model download, no VieNeu, no FFmpeg, no MP4 render.

## Changes in this pass
- `modules/voice/backend/main.py`: QA no-home-cache for VieNeu download check; QA offline resource catalog; QA VieNeu load guard.
- `tools/m5_voice_service.py`: narrow QA start wiring (explicit allow flag + QA containment checks + non-8130 port + env pass-through); QA-safe owned stop/status.

## Real runtime result
- QA worker started via service manager on temp QA root / run `run_piper_smoke_01`, port `18130` (not 8130).
- Health: 200 OK, ready=true, Piper voices ready (`minhquang`, `ngochuyen`).
- Real TTS request: POST `/tts/generate` text=`Xin ch?o, ??y l? ki?m tra gi?ng ??c c?a AI Motion Studio.` voice_mode=low voice_id=minhquang output_format=wav => task `2be0b1ffd95e`.
- Output: `chunk_0.wav` in QA audio task dir, 346574 bytes, WAV 22050Hz mono 16-bit ~7.858s. Manifest status `chunks_done`.
- QA containment: task/audio files under QA run root only.
- Production integrity diff (selected targets): ALL SAME.

## Process stop
- Service manager `stop` command refused due ownership-pattern mismatch (recorded). PID 6076 command line was confirmed as owned uvicorn main:app on port 18130; then terminated by targeted `taskkill /PID 6076 /T /F` only. Port released, PID not alive.

## Caveats
- Service-manager ownership detection needs follow-up for QA PID stop path.
- Smoke script initially queried wrong status endpoint (`/tts/tasks/{id}` 404); actual endpoint `/tts/status/{id}` and manifest/files confirm completion.
- Task ended as `chunks_done` with chunk WAV (no full.wav). Audio evidence is real; full-pipeline completion semantics need separate review.
- Production snapshot covers selected critical targets (not every file on disk).

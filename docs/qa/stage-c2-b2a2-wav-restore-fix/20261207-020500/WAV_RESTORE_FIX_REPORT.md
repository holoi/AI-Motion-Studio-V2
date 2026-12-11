# C2-B2A2 WAV Restore Fix Report ? Basename Aliasing

- Stage: `C2-B2A2-WAV-RESTORE-FIX` (narrow implementation + targeted verification)
- Run: `20261207-020500`
- Repo: `D:\AI-Motion-Studio-V2`
- Branch: `master`
- HEAD: `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Based on: `docs/qa/stage-c2-b2a2-implementation/20261207-003500/`, `docs/qa/stage-c2-b2a2-verification-addendum/20261207-012500/`

## 1) Scope

Fixed only `TaskManager._restore_unlocked()` basename-aliasing in `modules/voice/backend/tts_engine.py`. Added one targeted test. No other source files changed.

## 2) Audio path contract (source-verified)

Producer format (evidenced in `modules/voice/backend/main.py`): chunk `audio_path` is stored as
`/tts/download_file?path=<task_id>/<filename>` (generate + regenerate). Merge returns same URL shape.

Legacy plain basename (`chunk_0.wav`) was **not** found as a producer-written manifest format. Previous restore accepted basename implicitly (unsafe). This fix **rejects plain basename** as `LEGACY_FORMAT_NOT_VERIFIED` (fail-closed as missing) to avoid weakening integrity checks. If a real legacy producer format is later evidenced, it can be added explicitly with tests.

See `AUDIO_PATH_CONTRACT.json`.

## 3) Fix

File: `modules/voice/backend/tts_engine.py`

- Added `from urllib.parse import parse_qs, urlsplit`.
- Added `TaskManager._resolve_restored_chunk_wav(task_id, audio_path)`:
  - validates full original reference before basename extraction / exists / stat.
  - rejects empty/non-string/NUL/UNC/drive/absolute-wrong-shape/scheme/netloc/wrong endpoint.
  - accepts only exact producer endpoint `/tts/download_file` with exactly one `path` query value.
  - validates full relative path value before extracting filename: rejects abs/UNC/drive, backslash/forward-slash traversal segments, wrong segment count.
  - requires `ref_task_id == current task_id` (rejects sibling/foreign task refs).
  - resolves filename via existing `resolve_task_file(OUTPUT_DIR, task_id, filename)` (reuses canonical containment contract; no new resolver/PathManager).
  - returns `None` for invalid refs; restore keeps existing missing semantics (`status` becomes pending, `audio_path=None`, error set) and does **not** mark done.
- `_restore_unlocked()` now uses resolver result; no basename fallback.

No `exists()/stat()`/file open before validation. No outside-task stat.

## 4) Targeted tests

New: `tools/tests/test_c2b2a2_wav_restore_fix.py` (QA temp root, stubbed heavy deps, no main.py import, no worker/TTS/port 8130).

Cases (PASS 4/4):
- W1 valid current producer format accepted as done; plain basename not producer-verified => rejected/fail-closed pending.
- W2 invalid refs rejected (no alias): `../outside/chunk_0.wav`, `..\outside\chunk_0.wav`, absolute POSIX, Windows drive path, UNC, sibling task path, sibling traversal, percent-encoded traversal, double query, empty, malformed scheme, wrong endpoint.
- W3 basename-alias regression: internal `chunk_0.wav` exists but malicious traversal ref is rejected; internal file not used; outside file untouched.
- W4 percent-encoded traversal rejected.

Regression: `tools.tests.test_c2b2a2_task_manager_containment` PASS 7/7.

Not rerun (no affected scope): B2A1/B2B1/C2-A/full suite.

## 5) Safety / limits

- No production task/audio read/write/delete/move. No manifest production mutation.
- No TTS/dialogue, no worker start, no port 8130, no FFmpeg/render, no model/cache deletion.
- No git reset/restore/clean/checkout/commit/push.
- Pre-existing dirty worktree preserved (config/main/backend_paths/m5_voice_service/m5_voice_proxy + unrelated files). This slice changed only `tts_engine.py` (+ new test + evidence).
- `IMPLEMENTATION_PATCH.diff` is the git diff for `modules/voice/backend/tts_engine.py` only (this slice). `GIT_DIFF_STAT.txt` includes pre-existing dirty files from worktree.

## 6) Status

- C2-B2A1 Task/Audio paths: PASS (unchanged)
- C2-B2A2 TaskManager containment: PASS (unchanged)
- C2-B2A2 WAV restore: **PASS (scoped)**
- Voice Backend isolation: **PARTIAL / NOT PROVEN**
- QA Worker start: **BLOCKED**
- Stage 1B: **BLOCKED**

Do not interpret as full Voice Backend isolation.

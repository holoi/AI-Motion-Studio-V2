# C2-B2D.1 — QA Worker Path Isolation Closeout

**Date**: 2026-12-09  
**Branch / HEAD**: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`  
**Worktree**: dirty/uncommitted/unpushed, preserved as-is. No reset/clean/checkout/restore/commit/push/stage.  
**Scope**: close the four user-stated C2-B2D.1 gates, then hand off to Stage 1B planning. No Stage 1B run, no render, no FFmpeg, no VieNeu, no model download, no new milestone.

## Final decision

| Item | Result |
|---|---|
| C2-B2D.1 closeout | **CLOSED** — all four user-stated gates PASS |
| QA import `Path.home()` isolation | **PASS** |
| QA canonical containment | **PASS** |
| Service-manager lifecycle (start → owned → health → stop → PID dead → port closed) | **PASS** |
| Vietnamese UTF-8 preservation (manifest + chunk + segment metadata) | **PASS** |
| Old QA WAV read-only analysis | **ANALYZED** |
| Audio listening review | **PENDING_USER** |
| QA Worker readiness label | `READY_FOR_CONTROLLED_QA_WORKER_TEST` (not a full QA Worker certification) |
| Stage 1B | **UNBLOCKED / READY_TO_START**; no Stage 1B work performed |

The controlled QA runtime smoke in this closeout is scoped evidence. It does not claim full product QA, full Studio regression, visual acceptance, or Stage 1B completion.

## 1. Import-time `Path.home()` leak — PASS

**Source**: `modules/voice/backend/main.py`

`_RESOURCE_DEFS` is now built by a mode-aware `_resource_defs()` function. The `Path.home()` lookup itself is deferred into that function and is only executed on the dev branch; QA mode resolves the shared read-only resource dir and never touches the user-home Hugging Face cache. Dev mode keeps the existing `Path.home()/.cache/huggingface/hub` value and labels.

**Evidence**: `TEST_LOGS/path_home_import_tests.json`

- Fresh subprocess, `Path.home` patched **before** import.
- QA import: `home_calls=0`, `sizes_calls=0`, `mode=qa`, `vieneu_uses_user_home=false`, catalog count 3.
- Dev import: resource defs count 3, `vieneu_local_dir` contains `.cache`, labels exactly match `git show HEAD` (including U+00B7 `·`), and dev `_get_rdef_local_dir()` behavior is unchanged (`vieneu` → resource `huggingface/hub`, `piper` → Piper model dir, `f5_voices` → voices dir).

No QA home-cache fallback, no copy from production, no new path system.

## 2. Canonical QA containment — PASS

**Source**: `tools/m5_voice_service.py`

`_qa_start_allowed()` now delegates the backend-path containment decision to `_is_contained()`, which canonicalizes with `os.path.realpath()` and compares with `os.path.commonpath()`. A missing/invalid QA root/run ID, missing allow flag, default port, config-check failure, or any path escaping the QA run root fails closed.

**Evidence**: `TEST_LOGS/canonical_containment_tests.json`

| Test | Result |
|---|---|
| valid QA containment | PASS (`ok=true`, `mode=qa`) |
| sibling-prefix path (`qa1` vs `qa`) | REJECTED |
| traversal run ID (`../evil`) | REJECTED (`run_id must be a single path segment`) |
| missing `AMS_QA_ALLOW_WORKER_START=1` | BLOCKED |
| default port `8130` | BLOCKED |
| invalid/nonexistent QA root | REJECTED |
| absolute external path | REJECTED |
| same-drive sibling path | REJECTED |
| cross-drive path (`D:` vs `C:`) | REJECTED |
| production guard matrix (`production_containment_matrix`) | valid PASS; sibling/external/cross-drive all rejected |

The production matrix monkeypatches the backend config probe so the rejection is exercised by `_qa_start_allowed()` itself, not only by the helper.

## 3. Service-manager lifecycle — PASS

**Source**: `tools/m5_voice_service.py`

- Restored `--app-dir BACKEND` to the uvicorn command. This makes the child command line contain `modules\voice\backend`, satisfying the existing strict `owned()` check without loosening it.
- `owned()` still requires the expected signature, a live PID, `uvicorn`, `main:app`, and `modules\voice\backend` in the command line.

**Final non-inference lifecycle evidence**: `TEST_LOGS/service_lifecycle_final.json`

| Step | Result |
|---|---|
| start on QA port | rc 0 |
| status `owned` | `true` |
| health | HTTP 200 |
| stop via service manager | rc 0 |
| PID alive after stop | `false` |
| port open after stop | `false` |

Final run: QA temp root `C:\Users\hophu\AppData\Local\Temp\AMS_QA_CLOSEOUT_FINAL_1796821194`, port `18133`, PID `3476`. No Piper inference was performed in this lifecycle test. No manual `taskkill` was used as a substitute for the service-manager stop.

An earlier lifecycle run in `TEST_LOGS/service_lifecycle.json` also passed on port `18131` (PID `18572`) with `owned=true`, health 200, stop rc 0, PID dead, port closed.

## 4. Vietnamese UTF-8 preservation — PASS

**Why a new real request was necessary**: the older runtime-smoke manifest/segments stored literal `?` characters (`Xin ch?o, ??y l?...`). That old evidence cannot verify Vietnamese preservation. The closeout therefore used the one permitted real Piper request, with the request body and all assertions written as UTF-8 bytes / `\u` escapes so no console code page could mangle the text first.

**Evidence**: `TEST_LOGS/utf8_real_piper.json`

- Text: `Xin chào, đây là kiểm tra giọng đọc của AI Motion Studio.`
- QA temp root: `C:\Users\hophu\AppData\Local\Temp\AMS_QA_UTF8_REAL_1796820892`
- Port `18132` (not 8130), task `d5b1d00cdb0d`.
- Request body sent as UTF-8 JSON bytes with `charset=utf-8`.
- Manifest: text exact match, no `?`, no BOM.
- Chunk metadata: `chunk0.text` exact match, `chunk0.gen_text` exact match, status `done`.
- Segment metadata: `segment0.text` exact match.
- `chunk_0.wav` exists (161,668 bytes).
- Service-manager stop: rc 0, PID dead, port closed.

The real request ended at `chunks_done` (progress 85) with no `final.wav`. That is the known finalization residual recorded below; it is not a UTF-8 failure and does not invalidate the text/metadata proof.

After the real request, a small containment refactor was applied to `_qa_start_allowed()` (not to request/UTF-8 handling). A fresh non-inference lifecycle on the final code passed (section 3). `main.py` was unchanged by that refactor.

## 5. Old QA WAV read-only analysis — ANALYZED

**Evidence**: `AUDIO_SILENCE_ANALYSIS.json`

WAV: `C:\Users\hophu\AppData\Local\Temp\AMS_QA_RUNTIME_20261208_041500\run_piper_smoke_01\modules\voice\data\audio\2be0b1ffd95e\chunk_0.wav`  
SHA-256: `c5cd827e45dda0dcbe1affcba0eb46e56bec8a68afb3f428cdbd633f91df57c3`

Read-only analysis only; no replacement WAV, no speed/normalization/pause changes.

| Metric | Value |
|---|---|
| Format | mono, 22050 Hz, 16-bit |
| Frames / total duration | 173,265 / 7.858 s |
| Trailing silence | ~0.658–0.698 s depending on threshold |
| Internal gaps ≥ 0.1 s | 7 |
| Speech-active duration | ~2.1–2.84 s depending on threshold |
| 20 ms RMS p25 / p50 | 0.0 / 1.0 |
| Silence detector false-positive risk | MEDIUM–HIGH (simple energy threshold, no VAD) |

The old WAV came from the earlier smoke request whose stored text contained `?` substitutions. Piper likely treated those characters as pause-inducing punctuation, so the gap layout is **not representative of clean Vietnamese text**. Treat this as provenance-limited, heuristic analysis only.

**AUDIO_LISTENING_REVIEW: PENDING_USER** — no human listening verdict was submitted.

## Changed source files

| File | Change |
|---|---|
| `modules/voice/backend/main.py` | Lazy/mode-aware `_resource_defs()`; QA never uses `Path.home()`/user HF cache; `_get_rdef_local_dir()` QA containment fallback; dev labels/paths preserved exactly. |
| `tools/m5_voice_service.py` | Restored `--app-dir BACKEND`; `_is_contained()` realpath/commonpath guard used by `_qa_start_allowed()`; fail-closed QA config containment. |

`modules/voice/backend/config.py`, `tools/path_manager.py`, `modules/voice/taogiongdoc/storage.py`, and other C2 files were not changed in this closeout.

## Residuals / non-claims

1. **Task finalization**: both the old and new QA WAV smoke tasks ended at `chunks_done` with no `final.wav`; full finalization semantics should be reviewed during the Stage 1B flow.
2. **Audio listening**: `PENDING_USER`.
3. **Model download/staging**: still not fully QA-routed; downloads are blocked in QA, and the VieNeu metadata path needs continued lazy/mode-aware handling.
4. **Symlink runtime**: `NOT_VERIFIED` (`WinError 1314` in prior evidence).
5. **TOCTOU**: check-then-mutate races are reduced but not eliminated.
6. **No full regression**: no full test suite, no full C2 re-audit, no FFmpeg/render/VieNeu/model download in this closeout.
7. **Old manual kill**: the earlier PID 6076 manual `taskkill` remains historical context only; the new service-manager lifecycle is the stop proof.

## Git preservation

- Branch/HEAD unchanged: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`.
- No commit, push, reset, clean, restore, checkout, or stage.
- `GIT_BEFORE.txt`, `GIT_AFTER.txt`, `GIT_BRANCH.txt`, `GIT_HEAD.txt`, `DIFFSTAT.txt`, `CHANGED_FILES.patch`, and `SOURCE_CHANGED_FILES/` are in this evidence directory.
- `CHANGED_FILES.patch` is the full worktree diff for the two changed files. It therefore includes pre-existing uncommitted C2 hunks in those same files; no unrelated files are included. `git apply --check --reverse` on this worktree returned rc 0.
- `docs/PROJECT_STATUS.md` was appended with section N only (UTF-8, no BOM, CRLF preserved). Copy of that section: `PROJECT_STATUS_APPENDED_SECTION.md`.
- `SHA256SUMS.txt` lists the evidence artifacts.

## Handoff

C2-B2D.1 is closed for the stated gates. Stage 1B is unblocked for controlled planning/execution:

`Scene JSON → Validate → Compile → TTS → Render MP4 → frame/timing/audio verification`

No Stage 1B step was executed in this closeout.

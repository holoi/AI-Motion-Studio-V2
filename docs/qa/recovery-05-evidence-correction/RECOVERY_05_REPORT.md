# RECOVERY-05 — EVIDENCE CORRECTION & ROADMAP HANDOFF

- Date: 2026-12-04
- Workspace: `D:\AI-Motion-Studio-V2`
- Branch / HEAD: `master` / `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- Scope: evidence audit, documentation correction, roadmap handoff. **No runtime/animation source was modified.**
- Corrects: RECOVERY-04 (`docs/qa/recovery-04-evidence-verification/`) without editing any RECOVERY-04 file.

## 1. Result summary

| Area | RECOVERY-04 | RECOVERY-05 correction |
|---|---|---|
| Speak seek screenshot hashes | "differ: YES" | **NO — all five are identical** (`c6c4748d…`) |
| Point seek screenshot hashes | "differ: YES" | **NO — all five are identical** (`a8e7fd4d…`) |
| Point duration | 2.2625 s | **2.05 s** (source + JSON confirmed) |
| Speak duration | 2.75 s | **2.75 s confirmed** |
| Speak/point step chains | `rest → express → speak → rest`; `rest → point → rest` | **FALSE — catalog has one step each**; no `buildSteps()` exists |
| Changed elements | 26 / 24 | **26 / 24 reproduced**, but partly breathing overlay, not action-only |
| Console | "clean" | **no `console.error`/uncaught exception recorded in the capture window only** |
| Network | "no failed requests" | **NOT_VERIFIED — Network domain was never enabled** |
| R04 ZIP | — | **PASS** — 36 entries, CRC pass, all manifest hashes match |
| Visual / user acceptance | NOT VERIFIED | **PENDING_USER** (unchanged) |

## 2. Method and constraints

- Read Git state before any work: branch `master`, HEAD `a0592ed…`.
- Read RECOVERY-04 manifest, reports, samples, analysis JSON, capture scripts, and source functions (`previewAction`, `sequence`, `speak`, `point`, `#khep`).
- Re-hashed all PNGs from disk.
- Recomputed changed elements from raw seek samples.
- Tested the R04 ZIP in memory with Python `zipfile`; nothing extracted over the workspace.
- Ran one controlled browser capture on a QA-owned server at `127.0.0.1:8397`, then stopped it. The pre-existing `127.0.0.1:8392` server was not touched or killed.
- Did not run full render, full test suite, or cleanup. Did not delete any file. Did not commit or push.

## 3. Task A — screenshot hash audit

Actual hashes (from disk, not from the manifest):

- Say `speak`: `speak-playback-1` = `da3ef6cb…`; the other six (`playback-2` + five seeks) = `c6c4748d…`.
- Say `point`: `point-playback-1` = `8e2324f4…`; the other six = `a8e7fd4d…`.

The five seek frames per action are duplicates. The old images cannot be cited as five different frames.

Root cause, confirmed from the capture script and page layout:

- The R04 script used a full-viewport screenshot.
- `#actionPreview` sits inside the left actions panel (`v2/scene.html:427`) and was outside the captured region.
- The visible composition preview is a different timeline and did not change.
- Only the page status banner differed between `playback-1` and the later frames, which explains the single different hash.

Corrected capture: the existing timeline was paused, seeked to 0/25/50/75/100 %, rendered, `#actionPreview` was scrolled into view, and captured. Intermediate frames now have different hashes; 0 % and 100 % are identical by design because both actions start and end at rest and the breathing overlay fades to zero at both ends. Details and full hashes: `R04_SCREENSHOT_HASH_AUDIT.json`.

## 4. Task B — duration and changed elements

Source arithmetic:

- `speak()` ends at `#khep(0.5, dur + 0.05)` with `dur = 2.2` → **2.75 s**.
- `point()` ends at `#khep(0.55, 1.5)` → **2.05 s**.
- Both catalog entries have exactly one step; `sequence()` adds `gap` only after a step, so there is no trailing gap.
- JSON timeline durations: speak `2.75`, point `2.05`.
- `2.2625` appears only in the R04 reports and their generator. It has no source or JSON support and is corrected to **2.05**.

Changed elements were recomputed independently and match R04's 26 / 24. Caveat: the sequence enables a breathing/sway overlay for durations above 1.5 s, so body channels are partly overlay-driven. The count does not prove semantic or visual quality. Details: `R04_TIMELINE_DURATION_AUDIT.json`.

Seek vs playback are kept separate: `paused:true` is the sampling mechanism; `paused:false` with time advancing (speak `0.244→0.411`, point `0.184→0.309`) proves progress only, not a complete or good playback.

## 5. Task C — console and network scope

- Console files are 0 bytes. `chrome_run.py` records only `console.error` and uncaught exceptions, so this means no such events in the capture window. It is not "the browser had no messages".
- Network JSON is `[]`, but `chrome_run.py` enables the Network domain only with `--offline`. R04 did not use `--offline`. Therefore `[]` means "no network events captured", not "no requests" and not "no failed requests". Status: `NOT_VERIFIED`.
- The new R05 capture uses the same tool and has the same network limitation; its console log is also empty and only supports the narrow console claim.

## 6. Task D — R04 ZIP integrity

- ZIP exists: `docs/qa/recovery-04-evidence-verification/CHATGPT_HANDOFF_EVIDENCE_R04.zip` (1,558,709 bytes).
- SHA-256: `d13e3b045ad5cb50092d1f5987c6c75869c01e0a163a82eece361abf6d6da6bc`.
- `testzip()`: PASS, no bad member.
- 36 entries: 35 declared files + `MANIFEST.json` (self-excluded from its own list).
- No missing, extra (other than the manifest), duplicate, size-mismatched, or hash-mismatched entries.
- Workspace copies match the manifest for every declared file.
- Verdict: **PASS (structural integrity)**. The ZIP was not modified or regenerated.
- Note: structural integrity does not make the duplicate screenshots evidentially valid; that is a separate finding.

Details: `R04_PACKAGE_INTEGRITY.json`; entry-by-entry list: `package-audit/R04_ZIP_ENTRY_LIST.txt`.

## 7. Task E/F — files and roadmap handoff

Created in `docs/qa/recovery-05-evidence-correction/`:

- `RECOVERY_05_REPORT.md` (this file)
- `ACTION_REVIEW_CORRECTION.md`
- `R04_SCREENSHOT_HASH_AUDIT.json`
- `R04_TIMELINE_DURATION_AUDIT.json`
- `R04_PACKAGE_INTEGRITY.json`
- `ROADMAP_HANDOFF.md`
- `MANIFEST.json`
- `screenshots/` — corrected seek frames + capture steps/stdout/console/network logs
- `package-audit/R04_ZIP_ENTRY_LIST.txt`
- `pre-reconcile/PROJECT_STATUS.md` — byte-identical pre-edit backup

`HANDOFF_FOR_NEXT_AI.md` and `PROJECT_ROADMAP_TO_COMPLETION.md` are **NOT_FOUND** in this checkout and have no Git history. This is independently recorded in `docs/M5_10_CURRENT_STATE.md` and `docs/M5_CHATGPT_WEB_HANDOFF.md`. The handoff therefore uses `docs/M5_9_CURRENT_STATE.md`, `docs/M5_9_MOTION_QUALITY_REPORT.md`, M5.10/M5.11 docs, `docs/PROJECT_STATUS.md`, and `docs/qa/recovery-03-audit/CHATGPT_HANDOFF.md` as inputs. Details: `ROADMAP_HANDOFF.md`.

## 8. Files changed by this task

- **Created**: the RECOVERY-05 directory contents listed above, plus `CHATGPT_HANDOFF_EVIDENCE_R05.zip` (new package; R04 ZIP untouched).
- **Modified**: `docs/PROJECT_STATUS.md` — appended RECOVERY-05 section only; pre-edit copy preserved in `pre-reconcile/`.
- **Protected / untouched**: `runtime/`, `v2/`, `characters/`, `dist/`, `modules/`, motion/validator tools, catalogs, rigs, voice/audio/MP4, scene data, historical evidence, and the RECOVERY-04 ZIP.
- **Source code modified**: **NO**.

## 9. Completion criteria

| # | Criterion | Status |
|---|---|---|
| 1 | Screenshot hashes checked from manifest and disk | PASS |
| 2 | Point duration discrepancy resolved | PASS (corrected to 2.05 s) |
| 3 | Changed-element method checked | PASS (26/24 reproduced; overlay caveat) |
| 4 | Seek vs playback distinguished | PASS |
| 5 | Console/network limits stated accurately | PASS (network NOT_VERIFIED) |
| 6 | ZIP integrity and manifest checked | PASS |
| 7 | Correction report without overwriting R04 | PASS |
| 8 | Roadmap handoff with evidence | PASS (surrogate inputs; named files NOT_FOUND) |
| 9 | Status updated without losing history | PASS (append + pre-reconcile backup) |
| 10 | Source code untouched | PASS |
| 11 | Git HEAD before/after | PASS (unchanged) |
| 12 | SHA-256 manifest for new evidence | PASS (`MANIFEST.json`) |

RECOVERY-05 status: **COMPLETE for evidence correction and handoff**. It does not claim any visual or user acceptance PASS.

## 10. Limitations

- The corrected capture used the scene's default character/scene; it is seek-based, not a continuous playback recording.
- Only 25/50/75 % frames differ visibly; 0/100 % are identical by design.
- Network evidence remains `NOT_VERIFIED` because the tool's Network domain was not enabled.
- No human visual review was performed; no motion-quality judgment is made here.
- The named roadmap/handoff inputs do not exist; the handoff is based on the closest available evidence.

# Supplementary Audit 02 — Stage A/B Path & Action Safety

- **Folder:** `docs/qa/stage-ab-path-audit/20261205-123500-supplement-02/`
- **Date:** 2026-12-05
- **Baseline HEAD:** `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`
- **Mode:** audit / evidence only. No source, runtime, renderer, schema, config, character, preset, action, project, scene, audio, or data changes.
- **Not performed:** Import, Save, Validate, Compile, TTS, Render, Export; no project/scene creation; no delete/overwrite/move of data; no cache cleanup; no commit/push; no destructive git commands.

This supplement closes the open items from `20261205-121500-supplement/`:
Library action retest, Library 404 root cause, Scene playback safety, deep `m5_projects.py`
write/delete audit, and voice-worker side effects.

---

## 1. Status dashboard

| Item | Status |
|---|---|
| `LIBRARY_ACTION_RETEST` | **PASS** (`wave` and `nod` both real, client-side) |
| `LIBRARY_404_ROOT_CAUSE` | **IDENTIFIED — NON_BLOCKING** (missing legacy `configs/<id>.json`) |
| `SCENE_PLAYBACK_SAFETY` | **PASS** (play/pause/stop in-memory, pixel motion proven) |
| `M5_PROJECTS_WRITE_DELETE_AUDIT` | **COMPLETE** (22 mutating functions mapped) |
| `VOICE_WORKER_SIDE_EFFECT_AUDIT` | **COMPLETE** (paths/env/process mapped) |
| `QA_ISOLATION` | **PARTIAL** (no root redirect exists) |
| `STAGE_1B_REAL_RENDER` | **BLOCKED** (fixed production output paths) |
| `STAGE_C_READINESS` | **PARTIAL** |
| `SOURCE_CHANGES` | **NONE** |
| `DATA_CHANGES` | **NONE** |
| `OWNED_SERVER` | **STOPPED** (PID 29092 on port 8392) |

Git integrity: `GIT_BEFORE.txt` and `GIT_AFTER.txt` are byte-identical
(SHA-256 `12e7da75…fe23e`, 473 status lines); tracked `git diff --stat` is unchanged
(16 files, 836 insertions, 80 deletions). All new files live inside the already-untracked
`docs/qa/stage-ab-path-audit/` directory.

---

## 2. Task A — Library action retest (`wave`, `nod`)

**Result: PASS.** Real action buttons were found and clicked in the DOM:
`idle, wave, nod, speak, point, cheer`.

| Action | Clicked | DOM parts changed | Pixel delta (before vs during) | Before vs after |
|---|---|---|---|---|
| `wave` | true | 9 (`rig25-sau`, `rig25-mayVaiL`, `rig25-than`, `rig25-sauChan`, `rig25-vaiL`, `rig25-momClipP`, `rig25-ao`, `rig25-xaMaskG`, `rig25-vaiR`) | 12,034 px / 1,260,000 (0.955%), bbox (1108,34,1376,649) | 4,564 px (returns near start) |
| `nod` | true | 9 | 5,146 px / 1,260,000 (0.408%), bbox (1119,34,1382,651) | 5,093 px |

Network proof (`_library_network_proof.json`):
- All request methods: **GET only**; write-method requests: **0**.
- Requests created by the `wave` click: **0**; by the `nod` click: **0**.
- 14 × 404 for legacy configs (see Task B); 14 console warnings/errors from those 404s.
- Source proof: `v2/library.html:245-250` → `play(rig, a)`; `v2/shared.js:462-483`
  builds an in-memory GSAP timeline. No fetch/API/write in the action path.

SHA-256 checks for all six screenshots passed against the values recorded in
`LIBRARY_ACTION_RETEST.json`.

---

## 3. Task B — Library 404 root cause

**Result: identified, non-blocking legacy config fallback.**

- `v2/shared.js:349-357` `configFor(record)` does
  `fetch('/configs/<record.id>.json')`; on `!response.ok` or exception it returns `null`.
- `v2/shared.js:408-421` `mount()` calls `configFor` (line 413) and only applies config
  `if (cfg && Object.keys(cfg).length)` (line 416). A `null` config simply means defaults.
- `tools/serve.py:800-823 translate_path` statically maps `/configs/<id>.json` to
  `GOC/configs/<id>.json` (`CONFIGS` at line 36). There is no dynamic fallback.
- Filesystem check: `v2/data/catalog.json` people ids include 13 ids with no matching file in
  `configs/` — `default, vet, surgeon, nurse, doctor, receptionist, barista, granny, grandpa,
  clerk, girl, boy, manager`. `default` is requested twice (thumbnail + preview), giving exactly
  **14** 404s. Existing files are `elder_man, elder_woman, father, mother, qa_anthro_capybara,
  u_*, young_man, young_woman`.
- Impact: the 404 is swallowed; the character still renders and `wave`/`nod` still work. No
  library action, preview, or scene is blocked. No write, no delete, no create.

Fix options without touching source: add the 13 missing config files (data-only), or leave as
is. A code-side fallback would be a future task and was **not** performed.

---

## 4. Task C — Scene playback safety

**Result: PASS.** `playBtn` is safe to click and playback is real.

- Page: `/v2/scene.html`; scene `m3-family-story`; iframe
  `/v2/scenes/m3-family-story/index.html`; timeline duration 26.96 s.
- Source: handler at `v2/scene.html:1619-1625` only calls `frameTl().play()`, sets
  `state.playing = true`, and starts `startTicker()`; no fetch/API/write. `stopBtn` seeks to 0.
- Observed timeline: `0 → 0.811 s → 1.827 s → 3.943 s` with `playing=true`; `stopBtn` reset to 0.
- Network: 44 requests, **all GET**, 0 POST/PUT/PATCH/DELETE, 0 × 404, 0 console errors.
- Pixel diff (1400×900 = 1,260,000 px):
  - before vs 500 ms: 2,674 px changed (0.212%), bbox (373,406,892,899)
  - before vs 1200 ms: 4,602 px changed (0.365%), bbox (373,406,893,899)
  - before vs after: 5,301 px changed (0.421%), bbox (373,362,998,899)
  - before vs stopped: **0 px** (byte-identical hash) — stop restores the frame.
- SVG transform diff was 0 because this scene animates through the GSAP timeline/CSS rather than
  per-part `transform` attributes; the timeline + pixel deltas prove motion.

All five screenshot SHA-256 values verified against disk.

---

## 5. Task D — `tools/m5_projects.py` write/delete audit

**Result: COMPLETE.** 68 functions total; **22 mutating**.

Breakdown of the 22:
- **15 business mutations:** `create`, `update_settings`, `_save_script_unlocked`,
  `select_version`, `attach_narration`, `import_audio`, `handoff_to_director`,
  `export_package`, `delete_output`, `import_package`, `rename`, `duplicate`, `trash`,
  `restore`, `delete_permanent`.
- **6 internal write helpers:** `_ensure_json`, `locked`, `_atomic_bytes`, `_atomic_text`,
  `_atomic_json`, `_rewrite_ids`.
- **1 test harness:** `smoke`.

Destructive surface:
- **1 user-facing permanent delete:** `delete_permanent` (`shutil.rmtree`), gated by
  `confirm=True` and existence of `project.json`.
- **1 quarantine move:** `delete_output` uses `os.replace` into the project-local
  `.trash-outputs/` plus an audit record — recoverable, not permanent.
- **2 reversible moves:** `trash` (PROJECTS → TRASH) and `restore` (TRASH → PROJECTS).
- **`shutil.rmtree` appears in 4 functions:** `delete_permanent`, and staging/error cleanup in
  `import_package` and `duplicate`, plus `smoke` cleanup of its own fixtures.
- All ordinary writes are atomic (`tempfile` + `os.replace`) through the three `_atomic_*`
  helpers.

Containment:
- Roots are fixed and derived from `__file__` only: `PROJECTS=v2/projects`,
  `TRASH=v2/projects/.trash`, `DIRECTOR_PROJECTS=v2/data/director/projects`,
  `QA_FILE=docs/qa/m5-projects-smoke.json`, `LOCK_FILE=v2/projects/.m5-projects.lock`.
- Ids are regex-validated (`^[a-z][a-z0-9_-]{0,47}$`), so `/`, `\`, and `..` cannot enter ids.
- `delete_output` re-contains with `realpath`, allowed roots, filename allowlist, and symlink
  rejection. `import_package` validates every zip member and uses `commonpath` containment.
- Overwrites are limited to the same project's narrative files; cross-project overwrite is
  blocked by new-id generation, existence checks, and foreign-project refusal in
  `handoff_to_director`.

**Key gap:** there is **no QA/production separation**. No environment variable or redirect
exists for `PROJECTS`, `TRASH`, `DIRECTOR_PROJECTS`, or `QA_FILE`. Any QA call to the write or
delete endpoints mutates the real checkout.

---

## 6. Task E — Voice worker side effects

**Result: COMPLETE.** The worker is local-only and owner-verified, but it does write real data.

Lifecycle:
- Only `tools/m5_voice_service.py` starts/stops the worker. It runs
  `.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port <V2_VOICE_PORT|8130>`,
  detached, with `cwd=modules/voice`.
- `stop()` verifies PID liveness, signature hash, and command line (`uvicorn`, `main:app`,
  `modules\voice\backend`) before `taskkill /T /F`; foreign processes are refused.

Environment defaults:
`V2_VOICE_PORT=8130`, `V2_ROOT`, `V2_FFMPEG_DIR`, `V2_FFMPEG`, `V2_FFPROBE`,
`V2_PREVIEW_CACHE_MAX_BYTES=33554432`, `V2_PREVIEW_CACHE_MAX_AGE_SECONDS=86400`,
`V2_PREVIEW_CACHE_MAX_FILES=50`, `AUDIO_IO_WORKERS=2`, plus injected
`PYTHONUTF8`, `PYTHONIOENCODING`, `PYTHONPATH`, and HF cache vars.

Write locations:
- `run/voice-service.json`, `run/voice.log`
- `modules/voice/logs/backend.log` (rotating 5 MB × 3)
- `modules/voice/data/settings.json`, `data/custom_dict/_pause.json`,
  `data/custom_dict/_history.json`, `data/custom_dict/*.csv`
- `modules/voice/data/audio/<taskId>/` (`tts_task_manifest.json`, `chunk_*.wav`,
  `segments.json`, `final.wav`, `final.mp3`, `final.srt`)
- `modules/voice/data/audio/_preview/preview_*.wav`
- `modules/voice/data/trash/tasks/<taskId>/`
- `modules/voice/data/cache/m4-preview-cleanup-record.json`
- `modules/voice/data/huggingface/`
- `modules/voice/registry/voices.json` (voice-library refresh/toggle)
- `v2/projects/<pid>/dialogue/dialogue.json`, and `modules/voice/data/audio/<newid>/`
  from `m5_dialogue.isolate_task` (`shutil.copytree`)

Browser surface (`tools/m5_voice_proxy.py`): only the safe read/generate routes are forwarded.
`/tts/settings`, `/tts/dict/*`, `/tts/history*`, `/tts/library/*` (trash/permanent/cleanup),
`/tts/reset/*`, and open-folder routes are **not** forwarded. Generation routes still write
audio under `modules/voice/data/audio`.

**Key gap:** voice data roots (`DATA_DIR`, `OUTPUT_DIR`, `TRASH_DIR`,
`m5_dialogue.AUDIO_ROOT`) are fixed to the checkout; only the port is configurable. Voice Studio
cannot be fully isolated by configuration alone.

---

## 7. QA ↔ production cross-write risk

Today a QA run shares the same roots as production:

| Subsystem | Fixed production root | QA redirect? |
|---|---|---|
| `m5_projects` projects | `v2/projects` | none |
| `m5_projects` trash | `v2/projects/.trash` | none |
| Director handoff | `v2/data/director/projects` | none |
| `m5_projects` smoke | `docs/qa/m5-projects-smoke.json` | none |
| Dialogue audio | `modules/voice/data/audio` | none |
| Worker data (output/trash/settings/history) | `modules/voice/data` | none |
| Voice registry | `modules/voice/registry/voices.json` | none |
| Worker state/log | `run/voice-service.json`, `run/voice.log` | none |
| Worker port | `8130` | `V2_VOICE_PORT` only |

So: any create/save/attach/handoff/import/duplicate/trash/delete or TTS/dialogue generation run
from QA can write to or remove from the real production directories. Read-only navigation and
client-side previews are safe, but write-path QA is **not** isolated.

Required isolation work (for the Path Manager stage, not done here): introduce run-scoped
overrides for the project/trash/director/voice-data/registry roots, a run-scoped worker state
file, a separate port, and a disposable sandbox directory, then prove QA writes never resolve
inside the production roots.

---

## 8. Stage C readiness

**`STAGE_C_READINESS = PARTIAL`.**

- The critical write/delete map is now complete and source-verified (all 22 mutating functions,
  all fixed roots, all permanent/quarantine/reversible moves, all voice output locations).
- The **QA-isolation plan is not yet implemented or validated**. No root redirect exists for
  `m5_projects` or the voice data tree.
- Therefore the read-only Path Manager foundation may start, but **write/delete execution paths
  remain gated** until a disposable sandbox + root-redirect plan is approved and tested.
- **`STAGE_1B_REAL_RENDER = BLOCKED`** remains unchanged: real JSON → TTS → compile → render MP4
  has fixed production output paths and no safe output isolation.

This is deliberately **not** `READY_FOR_IMPLEMENTATION`: the conjunction required by the audit
rules (critical paths clear **and** QA-isolation plan clear) is only half met.

---

## 9. The 10 closing questions

1. **Do Library `wave` and `nod` actually work?**
   Yes. Both were clicked, produced 9 changed rig parts each, and changed real screenshot
   pixels (12,034 px for wave, 5,146 px for nod). They are client-side GSAP previews.
2. **What caused the 14 Library 404s, and do they block anything?**
   `configFor()` fetches `/configs/<id>.json`; 13 catalog people ids have no matching file
   (`default` is fetched twice → 14). The failure is swallowed and defaults are rendered, so
   actions/preview still work. Not a server, path, or permission bug.
3. **Is Scene `playBtn` safe to click, and does it prove playback?**
   Yes and yes. It only drives an in-memory timeline; the timeline advanced to 3.943 s and
   screenshots changed (4,602 px at 1.2 s; 0 px after stop). 44 GET requests, 0 writes, 0 errors.
4. **How many write/delete/move functions does `m5_projects.py` contain?**
   22 mutating functions: 15 business mutations, 6 internal write helpers, 1 smoke harness.
   Destructive moves: 1 permanent delete (`delete_permanent`), 1 quarantine move
   (`delete_output`), 2 reversible moves (`trash`, `restore`); `shutil.rmtree` appears in 4
   functions but only `delete_permanent` is a user-facing permanent delete.
5. **Which `m5_projects` operations can permanently destroy data?**
   Only `delete_permanent` (requires `confirm=True` and a valid `project.json`), plus the
   `smoke` harness deleting its own test fixtures. Everything else is atomic write, quarantine,
   or reversible trash/restore.
6. **Where does the voice worker write its outputs?**
   `run/voice-service.json`, `run/voice.log`, `modules/voice/logs/backend.log`,
   `modules/voice/data/{settings.json,custom_dict,audio,trash,huggingface,cache}`,
   `modules/voice/registry/voices.json`, and `v2/projects/<pid>/dialogue/dialogue.json`.
7. **Which modules still need the Path Manager?**
   `m5_projects` (PROJECTS/TRASH/DIRECTOR_PROJECTS/QA_FILE/LOCK_FILE), `m5_dialogue`
   (AUDIO_ROOT + dialogue.json), the voice backend config (DATA_DIR/OUTPUT_DIR/TRASH_DIR),
   the voice registry, the voice service state/log, and the `serve.py` static data roots.
8. **What is the QA ↔ production cross-write risk today?**
   High for any write/delete/generation run: QA resolves into the real `v2/projects`,
   `v2/projects/.trash`, `v2/data/director/projects`, and `modules/voice/data`. Only the worker
   port is isolatable. Read-only tests are safe.
9. **Were any source/runtime/data changes made in this audit?**
   No. Only new files were added under this QA folder. `GIT_BEFORE.txt` and `GIT_AFTER.txt` are
   identical; tracked `git diff --stat` is unchanged; no runtime data was written.
10. **Is Stage C (Path Manager) ready to implement?**
    **PARTIAL.** The audit prerequisites (critical write/delete paths) are complete; the
    read-only Path Manager can start, but write/delete execution must wait for the root-redirect
    isolation plan. Stage 1B real render remains **BLOCKED**.

---

## 10. Evidence index (SHA-256)

Root files:

```
12e7da758cdb3a8c070d0c4f0265bd229b926690a5f33df8000b9e43e87fe23e  35604  GIT_AFTER.txt
12e7da758cdb3a8c070d0c4f0265bd229b926690a5f33df8000b9e43e87fe23e  35604  GIT_BEFORE.txt
d0acefc69662582b04db8dcef45f3e66f6354bae9eb3191b2a6ede1c33711c88   1736  GIT_DIFF_STAT_AFTER.txt
dea27e5f9c46b18623f2cd8cdb858d1669a25e2cfbe8f2bc4940150cb0302b05   4892  GIT_DIFF_STAT_BEFORE.txt
2699986d3bad5edeb8eabd9d0b0ede819a029eb241392d9f0c46944c18f0afb7   4558  LIBRARY_404_ROOT_CAUSE.json
fafc632c2060402aaff487c8dea768c5574ea51591b652baffc70e4f3d4e7acc  45973  LIBRARY_ACTION_RETEST.json
b2c090efd2794e66724342967e49322ae6388bb577805dcb05dc8bf620ac2d7b  15891  M5_PROJECTS_WRITE_DELETE_AUDIT.json
55c20a4893c59ce83b3304956ce4ea6de481f2933538b29890b23a2a346af280  16015  SCENE_PLAYBACK_SAFETY.json
efc640099cad338ec43731b2ba7cb336ef04c6b8c0423ef37005697814e7607e   9157  VOICE_WORKER_SIDE_EFFECT_AUDIT.json
7071c9f0aa63e01dc7ec38dccb07ab8477f18d7110b49236227bc89b1ff8335a   4089  _augment_pixel_diff.py
3b0874bc09bc086dff09b1c7efdcefb414f1d2f5b1a073cd7be925eb875615ca   4913  _library_network.py
f35936c7c42a7972585000a100b49da37924e3007dbbabc296bc5745a882d381   4849  _library_network_proof.json
717d1ce03868deb6987a1df9e88c77882551840b58ff82375d8593da635e4299   6926  _library_retest.py
6df8a6f0917b99bdc6dcab21f2fef7856beefffca5413b51815d199ce4b08be9  17900  _m5_projects_funcs.json
345b2d10da4914eb1e1c8f234781cac6d574fcb5ff0b5da65298306481b404ef   8616  _scene_playback.py
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855      0  server_stderr.txt
e1179529d8e14f9262def34192a80a304c811d2212e37b6c681477054ad52f7c     76  server_stdout.txt
```

Screenshots (`BROWSER_EVIDENCE/`):

```
4e908611ef0cd29d36571fd5b9c87fc32d28611dee36c57c935ac7b59f99431f 232941 library_nod_after.png
70f6423992ace0eee94aa0ee443d0d3657ceda6bfa403b36a577ea256e11bd40 233144 library_nod_before.png
9f8981c66ed40a87f18f8ebd40533d318473254041bbb1355a2e7689ff89b4df 232906 library_nod_during.png
645da2e37d1652209f86f204b1f9c445c357613c36168deb32467b162ef647ac 233106 library_wave_after.png
11456c627ae5454eeacfe48b358e23930190acf3ab998b8bed197ebce600ba69 232985 library_wave_before.png
ed10bc1448c26f64af16fc3a6695230bbe78bf4d5a87818a5a33a7c637a5c240 234017 library_wave_during.png
0711086876937017a18149401882ca44ae8eddbd1a4077d2da7c86798e622b69 138017 scene_play_after.png
851ff5aa5099a07349db199be5581349c5516e169a63463c1545acfdf2480b5e 130794 scene_play_before.png
59e69affdad05f527d9062378730242b83bf582ed4aaea3e24b6964e18574836 133847 scene_play_during_0500ms.png
242ee77b7a7a459f3f126fdd0909908c63be7f2ac6f95d039226cd0c2b783bf0 135094 scene_play_during_1200ms.png
851ff5aa5099a07349db199be5581349c5516e169a63463c1545acfdf2480b5e 130794 scene_play_stopped.png
```

`SCENE_PLAYBACK_SAFETY.json` and `LIBRARY_ACTION_RETEST.json` each contain a
`screenshotSha256Verification` block confirming these hashes match the files on disk.

---

## 11. Cleanup / environment

- Owned QA server on port 8392: **stopped** (PID 29092, started from
  `20261205-112500/_start_server_safe2.py`). Port 8392 is now free.
- The earlier hung network-proof process (caused by `time.sleep(1000)`) was terminated; it was
  replaced with the corrected `_library_network.py` (2 s waits), which completed successfully.
- No non-owned processes were stopped.
- No commit, push, stage, reset, restore, clean, or checkout was run.

## 12. Kết luận (Vietnamese summary)

- **Library `wave`/`nod`: ĐẠT** — thao tác thật, chạy client-side, có thay đổi DOM và pixel.
- **404 của Library: đã rõ nguyên nhân** — thiếu 13 file `configs/<id>.json` cho id trong
  catalog (`default` bị gọi 2 lần ⇒ 14 lỗi). Lỗi được bỏ qua, không chặn chức năng.
- **Scene `playBtn`: AN TOÀN và CHẠY THẬT** — chỉ điều khiển timeline trong bộ nhớ; 0 request
  ghi; ảnh chụp thay đổi theo thời gian, dừng thì trở về khung gốc.
- **`m5_projects.py`: 22 hàm ghi/xóa/di chuyển** (15 nghiệp vụ, 6 helper, 1 smoke);
  chỉ 1 hàm xóa vĩnh viễn (`delete_permanent`, bắt buộc `confirm=True`), 1 hàm đưa vào
  quarantine, 2 hàm trash/restore có thể phục hồi.
- **Voice worker: cục bộ, có kiểm tra chủ sở hữu**, nhưng ghi thật vào
  `modules/voice/data/audio`, `dialogue.json`, và registry; không thể tách dữ liệu chỉ bằng
  cấu hình.
- **Rủi ro QA ghi nhầm production: CAO** với mọi thao tác ghi/xóa vì các gốc đường dẫn cố định.
- **Stage C: PARTIAL** — bản đồ ghi/xóa đã đầy đủ, có thể bắt đầu Path Manager ở chế độ
  read-only; nhưng thao tác ghi/xóa phải chờ kế hoạch cô lập gốc đường dẫn được duyệt và kiểm
  chứng. **Stage 1B render thật vẫn BLOCKED.**

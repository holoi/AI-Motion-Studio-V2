# AI-Motion-Studio V2 — Milestone 5

Lớp Scene & Action Studio thực dụng trên nền `character-skill-build@0.81.0`. Milestone 1 import upstream đã duyệt và dựng lại toàn bộ evidence bằng V2; Milestone 2 thêm thư viện nhân vật, Builder dùng config runtime thật, catalog lấy số liệu trực tiếp từ runtime; Milestone 3 thêm Scene Studio dựng phân cảnh bằng Scene JSON thật (`tools/scene.py`), background/prop/action/expression/timeline/camera và render hai video nghiệm thu; Milestone 3.1 sửa preview/duration/subtitle/story/UI/render/cancel/offline. Milestone 4 thêm Director Studio: import narration thật từ TaoGiongDoc (chỉ đọc) → AI Context → Director JSON của ChatGPT Web → validate → compile nhiều scene → preview → MP4 có audio, với timeline tuyệt đối sai số dưới một khung 30 FPS. Milestone 5 gói lại thành một studio duy nhất: một launcher, một địa chỉ V2, một kho dự án, một engine giọng nội bộ và một luồng Director → Render. Không đổi runtime/upstream hay evidence M0–M4; không dùng lại mã V1, không đụng vào `D:\AI-Motion-Studio`, `D:\AI-Motion-Studio-Archive` hay `D:\TaoGiongDoc\CapCapTTS` (chỉ đọc audit). Không ChatGPT API/key, voice cloning hay per-video coding.

## Full project release 2026-12-11

- **Branch:** `release/v2-full-2026-12-11`, created from `master` at `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`.
- **Scope:** the complete current project, not a Stage 1B.3-only release: application/backend, V2 frontend, Builder/Scene/Director, voice backend and registry, path manager/storage lifecycle, tests/fixtures, required assets, maintenance and QA evidence, and release documentation.
- **Included stabilization:** manifest chunk path containment, route-level task-ID validation, 1280×720 compact landscape caption, audio trim/merge integration, and the existing Stage 1B.3 QA evidence.
- **Required Python packages:** `.venv` plus `modules/voice/requirements.txt`. **Required Node tooling:** pinned offline `hyperframes@0.9.52`; **required media tooling:** FFmpeg/ffprobe. **Piper models:** `modules/voice/models/piper/{minhquang,ngochuyen}.onnx` and their `.onnx.json` files are tracked in this repository.
- **Verification:** full `tools/tests` suite is green: **115 passed, 3 skipped, 0 failed** (94 subtests passed). Skips are Windows symlink-privilege limitations.
- **Not required to run:** generated `v2/scenes/`, `v2/projects/`, `v2/render/jobs/`, `v2/data/director/`, `v2/data/scenes/`, local `tmp/`, `run/`, `.venv/`, media renders, and QA ZIP bundles. These remain local and are not part of the release commit.
- **Pending human review:** `VISUAL_REVIEW_STATUS`, `AUDIO_LISTENING_STATUS`, and `USER_ACCEPTANCE_STATUS` remain `PENDING_USER`; this release does not claim them.
- **Publication:** `RELEASE_PUBLISHED` on [release/v2-full-2026-12-11](https://github.com/holoi/AI-Motion-Studio-V2/tree/release/v2-full-2026-12-11) at `b23506477c5dfaf12216eeca9204ee1fea9c7674`; no force push, backup and master unchanged.
- **Release report:** `docs/qa/PRE_RELEASE_READINESS_REPORT.md`.

## Trạng thái

- Upstream: <https://github.com/tinhthanh/character-skill-build> · commit `f7f3512ea5a5b0d2e69469c90ca387e684803a1d`
- Baseline V2: `ee0c09a006e13ddb3116e7f265891639d87121a5` · handoff M1: `ef4246f`
- Runtime: `0.81.0` · 20 người (19 preset/upstream + 1 do Builder tạo), 12 thú, 124 động tác người, 16 combo
- HyperFrames CLI `0.9.52` (pin qua `npx --offline`), GSAP local `3.15.1`, FFmpeg H.264
- M3 Scene JSON: `m3-family-story` 27.6 s · `m3-vertical-story` 14.4 s · index SHA256 `208fd6f5…`/`438f53ff…`
- M3.1 implementation: `5fd934584f25f319f1a78efb3d3128f4dffdd9b4` (docs-only commit ghi hash này ngay sau) · scene `m3-1-family-story` `29.8s`/894 khung · `m3-1-vertical-story` `14.4s`/432 khung
- Offline: **Full** — M2 7/7 + M3 4/4 + M3.1 9/9 trang PASS, 0 request ngoài, 0 lỗi trang (`docs/qa/m2-offline-results.json`, `docs/qa/m3-offline-results.json`, `docs/qa/m3-1-offline-results.json`)
- Trạng thái M3.1: kỹ thuật PASS; thẩm mỹ/nghiệm thu người dùng PARTIAL; `tools/check_scene.py` PARTIAL trên Windows
- M4 narration: TaoGiongDoc `81ff6c13a307`, 8 chunk đầu, `41.312653s`, MP3 SHA256 `15ec5108…a213`, 7 khoảng lặng `0.12s`
- M4 pipeline: context `m4-context/1` · schema `m4-director/1` · adapter `m4-adapter/2` · render `m4-render/2`; 2 Director Plan đều validate PASS; 3 scene / 3 background / 2 nhân vật; MP4 `7D196A31…013C`, 1239 khung @30 fps
- Trạng thái M4: kỹ thuật PASS; thẩm mỹ/nghiệm thu người dùng PARTIAL; `tools/check_scene.py` vẫn PARTIAL trên Windows
- M5 launcher: default `http://127.0.0.1:8300/v2/`, preflight full PASS (kể cả `hyperframes_offline`), E2E start/stop/restore voice **12/12**
- M5 Voice Studio: worker nội bộ `127.0.0.1:8130`, browser chỉ qua `/v2/api/voice/*`; 2 giọng Piper; artifact thật task `60b02b960c45`, WAV `6.631882s`, SRT 2 cue theo `actual_start/actual_end`
- M5 catalog: 243 dòng, 86 `runtime-verified`, 157 `visual-pending`, 0 `visual-approved`; `defaultDuration=1.38` chỉ là gợi ý bước, không phải thời lượng đo
- M5 evidence: project 35/35, routes 30/30, endpoints 20/20, browser 9/9, director qualification 14/14, voice 20/20, security 34/34 technical, launcher 12/12, manifest 55 preserved + 13 M5
- Trạng thái M5: kỹ thuật PASS; `VISUAL_REVIEW_STATUS` / `USER_ACCEPTANCE_STATUS` / host firewall / `check_scene.py` PARTIAL; `CHATGPT_WEB_PILOT_STATUS=USER_INPUT_REQUIRED`; video ngắn/dài chờ người dùng
- Maintenance 03: scratch QA run-owned ngoài workspace; Storage Manager read-only tại `Hệ thống → Quản lý lưu trữ`; browser smoke `BLOCKED/NOT_RUN` trong phiên này
- Full release branch: `release/v2-full-2026-12-11` (base `a0592ed1fcc88f7ac4313dc33a1d3bd5603cac7d`); publication status and commit SHA are recorded in `docs/qa/PRE_RELEASE_READINESS_REPORT.md`

## Yêu cầu

| Thành phần | Phiên bản đã kiểm tra |
| --- | --- |
| Windows / PowerShell | môi trường hiện tại |
| Python | 3.12.10 (dùng `.venv` riêng của V2) |
| Pillow | 13.0.0 (cài trong `.venv`) |
| Node / npm | 26.13.0 / 11.20.0 |
| Git | 2.55.0.windows.5 |
| FFmpeg / ffprobe | 9.0.2-full_build |
| Google Chrome | `C:\Program Files\Google\Chrome\Application\chrome.exe` |
| HyperFrames CLI | 0.9.52 (cache npm, gọi bằng `npx --offline hyperframes@0.9.52`) |

`env-v2.bat` thiết lập `TMPDIR`/`TEMP`/`TMP` trên ổ D:, `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`, `CHROME` và PATH tới `bin/`, `.venv/Scripts/` và Git tools. Không cài gì ở mức hệ thống.

## Khởi động

Từ `cmd.exe`:

```bat
cd /d D:\AI-Motion-Studio-V2
call check-environment.bat
call start-studio.bat
```

Mặc định cổng `8300`; có thể chọn cổng khác: `call start-studio.bat 8400`.

| URL | Nội dung |
| --- | --- |
| `http://127.0.0.1:8300/v2/` | Trang chủ V2 |
| `http://127.0.0.1:8300/v2/storage.html` | Quản lý lưu trữ: số liệu thật, candidate read-only, archive/lịch sử Maintenance |
| `http://127.0.0.1:8300/v2/library.html` | Character Library: tìm kiếm, lọc nhóm, thumbnail, preview, action |
| `http://127.0.0.1:8300/v2/builder.html` | Builder: chỉnh definition/config runtime thật, lưu vào thư viện |
| `http://127.0.0.1:8300/v2/catalog.html` | Asset Catalog: người/thú/action/combo/gia đình/body/contact sheet |
| `http://127.0.0.1:8300/v2/scene.html` | Scene & Action Studio (M3): thư viện/timeline/preview/validate/compile/render |
| `http://127.0.0.1:8300/v2/scenes/m3-family-story/index.html` | Composition M3 ngang 1920×1080 |
| `http://127.0.0.1:8300/v2/scenes/m3-vertical-story/index.html` | Composition M3 dọc 1080×1920 |
| `http://127.0.0.1:8300/v2/director.html` | Director Studio (M4): narration → context → Director JSON → validate → compile → preview → render |
| `http://127.0.0.1:8300/v2/projects.html` | Dự án thống nhất M5: tạo/save/xuất/nhập/xóa dự án |
| `http://127.0.0.1:8300/v2/script.html` | Kịch bản với phiên bản bất biến `v000N` |
| `http://127.0.0.1:8300/v2/voice.html` | Voice Studio: analyze → generate → SRT actual → attach → handoff |
| `http://127.0.0.1:8300/v2/timeline.html` | Master Timeline: narration thật + scene đã compile trên cùng trục |
| `http://127.0.0.1:8300/v2/director.html?pid=<id>` | Director Studio cho project `m5_<id>` |
| `http://127.0.0.1:8300/v2/render.html` | Render Manager: compile/sync/render/cancel theo project |
| `http://127.0.0.1:8300/v2/outputs.html` | Outputs: MP4/report/log thật, không tạo file giả |
| `http://127.0.0.1:8300/v2/settings.html` | Settings/QA: preflight, trạng thái, catalog, offline |
| `http://127.0.0.1:8300/v2/scenes/m4_m4-story_s1/index.html` | Scene M4 `s1` (sân, `0–17.471s`) |
| `http://127.0.0.1:8300/v2/scene.html?scene=m3-1-family-story` | Scene Studio M3.1 với story gia đình 29.8 s |
| `http://127.0.0.1:8300/v2/scenes/m3-1-family-story/index.html` | Composition M3.1 ngang 1920×1080 |
| `http://127.0.0.1:8300/v2/scenes/m3-1-vertical-story/index.html` | Composition M3.1 dọc 1080×1920 |
| `http://127.0.0.1:8300/studio/` | Character Studio gốc (Milestone 1) |
| `http://127.0.0.1:8300/tools/gallery.html` | Gallery gốc |
| `http://127.0.0.1:8300/v2/render/baseline/index.html` | Composition baseline tự chứa |
| `http://127.0.0.1:8300/v2/render/action-test/index.html` | Composition kiểm tra action M2 |
| `http://127.0.0.1:8300/v2/scenes/m2-family-scene/index.html` | Scene dùng nhân vật Builder tạo |

Dừng server: `call stop-studio.bat`.

## Cấu trúc

```text
AI-Motion-Studio-V2\
├─ runtime\, studio\, tools\, dist\, vendor\   # upstream gần như nguyên dạng
├─ examples\, configs\, references\, docs\     # kèm LICENSE/provenance
├─ characters\
│  ├─ index.js                 # upstream + import adapter V2 (sửa tối thiểu)
│  ├─ v2-adapter.js            # MỘT adapter data-driven cho mọi nhân vật V2
│  └─ v2-records.js            # record sinh ra, không viết hàm render riêng
├─ v2\
│  ├─ index.html, shell.css, shared.js        # V2 Shell thống nhất
│  ├─ library.html, builder.html, catalog.html, scene.html, director.html
│  ├─ projects.html, script.html, voice.html, timeline.html, render.html, outputs.html, settings.html, m5.css
│  ├─ data\                    # catalog.json, body-profiles.json, scene-library.json
│  ├─ data\director\projects\  # narration/context/plan/validation/compile/sync/render theo project M4 + m5_<pid>
│  ├─ projects\                # kho dự án thống nhất M5: project.json/script/voice/context/render/output/.trash
│  ├─ data\backgrounds\        # 5 SVG gốc + uploads/ (import user)
│  ├─ data\prop-thumbs\        # 27 thumbnail SVG cho 17 prop / held prop
│  ├─ data\scenes\             # project meta + snapshot config (tách upstream)
│  ├─ render\baseline\, render\action-test\   # composition tự chứa asset
│  └─ scenes\                  # scene JSON (M1/M2/M3/M3.1) và composition sinh ra
├─ v2\data\characters\         # JSON người dùng + thumbs/ + trash/ (JSON filesystem)
├─ v2\output\                  # MP4 do UI render (job M3)
├─ modules\voice\              # engine giọng CPU nội bộ: backend, 2 ONNX, config, dictionaries, .venv local
├─ evidence\                   # MANIFEST.txt + ảnh/video nghiệm thu M0/M1/M2/M3/M3.1/M4/M5
├─ docs\qa\                    # log kiểm thử thật
├─ bin\, env-v2.bat, start-studio.bat, stop-studio.bat, check-environment.bat
└─ .venv\                      # venv riêng, không commit
```

Upstream README gốc được giữ tại `docs/UPSTREAM_README.md`; `CHANGELOG.md`, `SKILL.md`, `LICENSE` giữ nguyên.

## Nhân vật V2 và API

- 6 preset mới: `father`, `mother`, `young_man`, `young_woman`, `elder_man`, `elder_woman`; `boy`/`girl` gốc dùng cho trẻ em.
- 8 body preset (`chibi`, `less_chibi`, `adult`, `child`, `elder`, `slim`, `balanced`, `stocky`) tác động nhóm config thật của runtime, không scale toàn bộ nhân vật. `torsoWidth` là definition key: preset `stocky` không đổi độ rộng vai (đã ghi trong UI và `v2/data/body-profiles.json`).
- ID người dùng do server tạo `u_character_<hex>`; ID upstream/preset bị reserve, config được validate trước khi ghi, mọi ghi đều atomic.
- API M2: `GET /api/v2/health`, `GET|POST /api/v2/characters`, `GET|PUT|DELETE /api/v2/characters/<id>`, `POST /api/v2/characters/<id>/thumbnail|trash|restore`, `POST /api/v2/rebuild`.
- API M3/M3.1: `GET|POST /api/v2/scenes`, `GET /api/v2/scenes/<id>`, `GET /api/v2/scenes/<id>/validate`, `POST /api/v2/scenes/<id>/build`, `GET /api/v2/render`, `POST /api/v2/render`, `GET /api/v2/render/<job>`, `POST /api/v2/render/<job>/cancel`, `POST /api/v2/backgrounds`. Scene lưu atomic: `v2/scenes/<id>.json` + `v2/data/scenes/<id>.project.json`; không eval JS từ JSON. Output render chỉ nhận `v2/output/<name>.mp4`; cancel kill đúng cây tiến trình của job.
- API M4 Director: `GET /api/v2/director/sources`, `GET|POST /api/v2/director/projects`, `GET /api/v2/director/project/<id>`, `POST /api/v2/director/project/<id>/narration|context|validate|compile|render`, `GET /api/v2/director/render/<job>`, `POST /api/v2/director/render/<job>/cancel`. Director JSON là dữ liệu, bị validate trước khi compile; `__proto__`/`prototype`/`constructor`, eval/code, path tuyệt đối và `..` đều bị từ chối; server chặn static traversal cả dạng raw lẫn `%2e%2e`.
- API M5: `GET|POST /v2/api/projects`, `GET|PUT|DELETE /v2/api/projects/<id>`, `POST /v2/api/projects/<id>/script|narration|handoff|package|import`, `GET /v2/api/projects/<id>/outputs`; `GET /v2/api/voice/*` là proxy allowlist duy nhất tới worker `127.0.0.1:8130`; `GET /v2/api/catalog/qualification`, `/v2/api/system/preflight`, `/v2/api/system/status`. Trình duyệt không biết cổng 8130.

Luồng nghiệm thu quan trọng: tạo trong Builder → lưu → restart server → mở lại config không đổi → dùng ID trong Scene JSON → build/render MP4. Chi tiết: `docs/qa/m2-persistence.txt`.

## Render từ V2

Luôn gọi `call env-v2.bat` trong cùng một tiến trình `cmd`, và dùng `npx.cmd --offline hyperframes@0.9.52` (không dùng `npx hyperframes` — npm có thể chọn bản 0.9.98).

```bat
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && call npx.cmd --offline hyperframes@0.9.52 render v2\render\action-test -o evidence\m2-character-action-test.mp4 --strict"
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && call npx.cmd --offline hyperframes@0.9.52 check v2\scenes\m2-family-scene"
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && call npx.cmd --offline hyperframes@0.9.52 render v2\scenes\m2-family-scene -o evidence\m2-family-scene-test.mp4 --strict"
```

Dựng lại composition từ Scene JSON (cần `env-v2.bat` để có `sh` của Git):

```bat
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && .venv\Scripts\python.exe tools\scene.py v2\scenes\m2-family-scene.json --force"
```

Milestone 3 dùng builder riêng để validate schema upstream, compile, chèn snapshot config vào composition rồi ghi `build.json`:

```bat
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && .venv\Scripts\python.exe tools\v2_scene_build.py v2\scenes\m3-family-story.json --project v2\data\scenes\m3-family-story.project.json -o v2\scenes\m3-family-story"
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && .venv\Scripts\python.exe tools\v2_scene_build.py v2\scenes\m3-vertical-story.json --project v2\data\scenes\m3-vertical-story.project.json -o v2\scenes\m3-vertical-story"
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && .venv\Scripts\python.exe tools\v2_scene_build.py v2\scenes\m3-1-family-story.json --project v2\data\scenes\m3-1-family-story.project.json -o v2\scenes\m3-1-family-story"
cmd /c "call D:\AI-Motion-Studio-V2\env-v2.bat && cd /d D:\AI-Motion-Studio-V2 && .venv\Scripts\python.exe tools\v2_scene_build.py v2\scenes\m3-1-vertical-story.json --project v2\data\scenes\m3-1-vertical-story.project.json -o v2\scenes\m3-1-vertical-story"
```

M3.1 giữ `build.json.duration` làm nguồn đúng (`29.8s`/`14.4s`); `tl.duration()` thô chỉ để debug. Caption có safe area riêng theo orientation; `validate` trả `storyWarnings` trước khi render.

UI Scene Studio gọi cùng compiler qua `POST /api/v2/scenes/<id>/build`, rồi `POST /api/v2/render` chạy worker HyperFrames offline 30 fps với timeout 900 s; log nằm ở `v2/render/jobs/<job>.log`.

## Kiểm thử và evidence

```bat
.venv\Scripts\python.exe tools\v2_offline_check.py
.venv\Scripts\python.exe tools\m3_offline_check.py
.venv\Scripts\python.exe tools\m3_1_offline_check.py
.venv\Scripts\python.exe tools\m4_offline_check.py
.venv\Scripts\python.exe tools\m4_security_check.py
.venv\Scripts\python.exe tools\m5_projects.py smoke
.venv\Scripts\python.exe tools\m5_action_catalog.py report --check
.venv\Scripts\python.exe tools\m5_endpoint_smoke.py --base http://127.0.0.1:8301
.venv\Scripts\python.exe tools\m5_browser_qa.py --base http://127.0.0.1:8301
.venv\Scripts\python.exe tools\m5_security_offline_check.py
.venv\Scripts\python.exe tools\m5_voice_artifact_check.py
.venv\Scripts\python.exe tools\m5_copy_path_report.py
.venv\Scripts\python.exe tools\m5_launcher_e2e.py --port 8300
.venv\Scripts\python.exe tools\m5_manifest_update.py
```

Suite offline chạy từng trang trong Chrome với DNS ngoại bị chặn, ghi `docs/qa/m2-offline-results.json`, `docs/qa/m3-offline-results.json`, `docs/qa/m3-1-offline-results.json` và `docs/qa/m4-offline-results.json`; có timeout riêng/trang và báo `PARTIAL` nếu không hoàn tất. M3.1/M4 không ghi đè result cũ. `m4_security_check.py` gửi 15 plan thù địch + 4 đường dẫn traversal tới API rồi ghi `docs/qa/m4-security.json`.

- `docs/qa/m2-api-verification.txt` — API V2, 3 ca từ chối, sửa lỗi thumbnail nhị phân.
- `docs/qa/m2-persistence.txt` — tạo bằng UI, restart, hash config không đổi, scene dùng ID người dùng.
- `docs/qa/m2-body-profiles-validation.txt` — 8 preset qua `validateConfig()` thật.
- `docs/qa/m2-offline-results.json` — 7/7 trang PASS, 0 request ngoài.
- `docs/qa/m2-action-lint.txt`, `m2-action-render.txt`, `m2-family-check.txt`, `m2-family-render.txt` — lint/check/render thật.
- `docs/qa/m2-baseline-regression-render.txt` — render lại baseline M1, so sánh khung giải mã.
- `evidence/MANIFEST.txt` — SHA256 mọi ảnh/video và artifact (30 M0–M3 + 11 M3.1 + 14 M4 + 13 M5 = 68 entry); `docs/qa/milestone-2-verification.json`, `docs/qa/milestone-3-verification.json`, `docs/qa/milestone-3-1-verification.json`, `docs/qa/milestone-4-verification.json`, `docs/qa/milestone-5-verification.json` — bảng kết quả máy đọc được.
- `docs/qa/m3-1-build-validation.json`, `m3-1-ui-metrics.json`, `m3-1-runtime-interaction.json`, `m3-1-preview-render-comparison.json`, `m3-1-offline-results.json`, `m3-1-offline-render.json`, `m3-1-render-cancel.json`, `m3-1-render-security.json`, `m3-1-check-scene.txt` — chi tiết M3.1.
- `docs/MILESTONE_1_FINAL_REPORT.md`, `docs/MILESTONE_2_FINAL_REPORT.md`, `docs/MILESTONE_3_FINAL_REPORT.md`, `docs/MILESTONE_3_1_FINAL_REPORT.md`, `docs/MILESTONE_4_FINAL_REPORT.md`, `docs/MILESTONE_5_FINAL_REPORT.md` — báo cáo nghiệm thu; `docs/M5_ARCHITECTURE.md`, `docs/M5_CHATGPT_WEB_HANDOFF.md` — kiến trúc và bàn giao.
- `tools/check_scene.py` (self-test upstream) được thử có giới hạn nhưng dừng ở `sh tools/chrome.sh` / `FileNotFoundError [WinError 2]` trên Windows; ghi `PARTIAL` trong báo cáo M3 và M3.1. Không dùng làm bằng chứng nghiệm thu.

Evidence M2: `m2-character-library.png`, `m2-character-builder.png`, `m2-family-gallery.png`, `m2-body-proportions.png`, `m2-action-contact-sheet.png`, `m2-character-action-test.mp4`, `m2-family-scene-test.mp4`.

Evidence M3: `m3-scene-studio.png`, `m3-background-library.png`, `m3-prop-library.png`, `m3-action-studio.png`, `m3-timeline.png`, `m3-story-contact-sheet.png`, `m3-family-story.mp4`, `m3-vertical-story.mp4`, `m3-family-story.scene.json`, `m3-vertical-story.scene.json`. Hai video M3 không có audio; kiểm tra kỹ thuật bằng ffprobe/SHA256/log và trích frame — thẩm mỹ vẫn chờ người dùng duyệt.

Evidence M3.1 (thêm mới, không thay M3): `m3-1-scene-studio.png`, `m3-1-scene-studio-1366.png`, `m3-1-vertical-preview.png`, `m3-1-vertical-preview-1366.png`, `m3-1-preview-render-comparison.png`, `m3-1-prop-interaction-sheet.png`, `m3-1-story-contact-sheet.png`, `m3-1-family-story.mp4`, `m3-1-vertical-story.mp4`, `m3-1-family-story.scene.json`, `m3-1-vertical-story.scene.json`. MP4 M3.1 SHA256 `D5AB0DB0…` / `A7DD5F39…`; PSNR preview/MP4 tại 5.4s `39.03`/`40.26` dB. Kỹ thuật PASS; thẩm mỹ/nghiệm thu người dùng vẫn PARTIAL.

Evidence M4 (thêm mới, không thay M0–M3.1): `m4-director-studio.png`, `m4-narration-timeline.png`, `m4-ai-context-export.png`, `m4-director-validation.png`, `m4-multiscene-preview.png`, `m4-director-story.mp4`, `m4-story-contact-sheet.png`, `m4-audio-sync-report.json`, `m4-ai-director-context.json`, `m4-ai-director-instructions.md`, `m4-director-plan.json`, `m4-director-plan-a.json`, `m4-director-plan-b.json`. MP4 M4: H.264 1920×1080, 30 fps, 1239 khung, audio AAC 44100 mono, SHA256 `7D196A31190E683FB1EAB565315938DAD294BAEB2186751F28F0933D21B3013C`. Báo cáo: `docs/MILESTONE_4_FINAL_REPORT.md`, `docs/qa/milestone-4-verification.json`. Kỹ thuật PASS; thẩm mỹ/nghiệm thu người dùng vẫn PARTIAL.

Evidence M5 (thêm mới, không thay M0–M4): `m5-studio-home.png`, `m5-projects.png`, `m5-script.png`, `m5-voice-studio.png`, `m5-master-timeline.png`, `m5-director-studio.png`, `m5-render-manager.png`, `m5-outputs.png`, `m5-settings-qa.png`, `m5-action-catalog.json`, `m5-voice-preview.wav`, `m5-voice-preview.srt`, `m5-voice-manifest.json`. Báo cáo: `docs/MILESTONE_5_FINAL_REPORT.md`, `docs/qa/milestone-5-verification.json`, các file `docs/qa/m5-*.json`. Kỹ thuật PASS; thẩm mỹ/nghiệm thu người dùng PARTIAL; Director JSON từ ChatGPT Web và video thật vẫn chờ người dùng.

Hai video M2 không có audio; `hyperframes check` ghi cảnh báo `film_silent`. Đây là composition kiểm chứng nhân vật/scene, không phải sản phẩm lồng tiếng. Việc duyệt thẩm mỹ ảnh/video vẫn thuộc người dùng.

## Patch tối thiểu so với upstream

Chỉ các mục sau khác `f7f3512`; không viết lại runtime, rig, SVG, animation, preset hay UI gốc:

1. `.gitignore` — bỏ qua `.venv/`, `tmp/`, `run/`, output scene sinh ra; cho phép `evidence/*.png`.
2. `tools/scene.py` — fallback khi `os.path.relpath()` gặp CWD/output khác ổ (C: ↔ D:).
3. `studio/index.html` — nạp GSAP local thay CDN; bỏ Google Fonts ở Milestone 2.
4. `characters/index.js` — import adapter V2; mọi định nghĩa V2 đi qua `characters/v2-adapter.js`.
5. Launcher Windows, venv riêng và `bin/python3`, `bin/start-studio.ps1`.
6. `configs/vet.json` tạo tạm thời bởi test M1 rồi gỡ bỏ; `dist/` rebuilt về trạng thái upstream trước khi M2 bake preset/user config.
7. M3: `tools/serve.py` thêm API Scene/Background/Render (route M2 giữ nguyên), `tools/v2_scene_data.py`, `tools/v2_scene_build.py`, `tools/m3_offline_check.py`, `v2/scene.html`, CSS/nav/card M3, SVG nền gốc, scene-library/prop-thumbs và hai Scene JSON A/B. Không sửa runtime/animation/preset/action gốc của M2.
8. M3.1: `tools/serve.py` siết output regex/path containment, static traversal, validate route, render worker env-only và cancel theo PID/cây tiến trình; `tools/v2_scene_build.py` thêm caption layout theo canvas, story warnings và metadata thời lượng; `v2/scene.html`/`v2/shell.css`/`v2/shared.js` sửa fit preview, timeline cố định, panel cuộn độc lập, search/group/selected state, nhãn tiếng Việt và ẩn debug vào Advanced; thêm `tools/m3_1_offline_check.py`, hai Scene/project M3.1 và hai MP4 M3.1. Không đổi preset/geometry/skeleton/runtime/upstream.
9. M4: `tools/v2_director.py` (import narration chỉ đọc, phân tích SRT/ffprobe, AI Context, validator schema, compiler adapter timeline tuyệt đối, render multi-scene có audio), `tools/serve.py` thêm API Director và chặn `..`/`%2e%2e` trước `normpath`; `tools/scene.py`/`tools/v2_scene_build.py` chỉ nhận `leadIn`/`gap` không âm để adapter đặt `leadIn:0`; `v2/director.html` + nav/card V2; `tools/m4_offline_check.py`, `tools/m4_security_check.py`, project `m4-story`, 3 composition và MP4. Không sinh TTS, không Whisper, không ChatGPT API, không sửa action/rig/runtime, không chạy mã từ Director JSON, không Blender/MoCap.
10. M5: launcher/preflight dùng `npx.cmd` offline; `modules/voice` copy engine CPU + 2 model ONNX + local `.venv`, worker `8130` do `m5_voice_service.py` quản lý và browser chỉ qua `m5_voice_proxy.py`; `tools/m5_projects.py` kho dự án `v2/projects/<id>`; `tools/m5_action_catalog.py` + overlay qualification trong `v2_director.py` (không đổi key/version M4); `tools/serve.py` thêm API projects/catalog/system/voice; 7 trang V2 mới + `m5.css`; các tool QA `m5_*`. Không đổi runtime/rig/SVG/GSAP/TTS gốc, không voice cloning, không API/key, không per-video coding, không ghi vào TaoGiongDoc hay evidence M0–M4.

11. M5.7: `modules/voice/registry/voices.json` + `tools/m5_voice_registry.py` làm Voice Registry động; `v2/voice-library.html` (“Thư viện → Giọng đọc”) với search/filter, health thật, preview WAV thật, enable/disable và refresh; Narration/Dialogue/Script/Voice/Director dùng registry thay danh sách cứng. Không tải model mới, không import giả, không đổi fingerprint M5.6.1, không render MP4. Southern expansion bị block do không có ứng viên Piper có bằng chứng vùng + license rõ. Xem `docs/MILESTONE_5_7_FINAL_REPORT.md`.

Chi tiết licensing và provenance: `NOTICE.md`.

## Trạng thái offline

**Full (phạm vi tiến trình).** GSAP, font và mọi asset render đều nạp từ local; `tools/v2_offline_check.py` xác nhận M2 7/7 trang, `tools/m3_offline_check.py` xác nhận M3 4/4 trang, `tools/m3_1_offline_check.py` xác nhận M3.1 9/9 trang, `tools/m4_offline_check.py` kiểm tra Director Studio + 3 composition M4, `tools/m5_browser_qa.py` kiểm tra 9/9 trang M5 — 0 request ngoài, 0 lỗi trang. HyperFrames chạy từ cache npm bằng `npx.cmd --offline hyperframes@0.9.52`; preflight M5 xác nhận check này PASS. Voice worker chỉ bind `127.0.0.1:8130` và browser chỉ qua proxy. Bài render/offline dùng process-scoped invalid proxy + Chrome DNS block; **không** phải firewall toàn hệ thống (cần admin), nên `HOST_NETWORK_ISOLATION_STATUS=PARTIAL`. Đây là kiểm tra kỹ thuật, không phải duyệt ảnh/video.

## Dừng đúng phạm vi

Milestone 5 kết thúc tại bàn giao/nghiệm thu này. Chưa push, chưa bắt đầu Milestone 6/V3, chưa chỉnh sửa thư mục bảo toàn (M0–M4 và TaoGiongDoc giữ nguyên). Việc chấm điểm thẩm mỹ và nghiệm thu người dùng vẫn để lại cho người dùng; `VISUAL_REVIEW_STATUS` và `USER_ACCEPTANCE_STATUS` không tự nâng lên PASS. Director JSON thật phải do người dùng tạo từ ChatGPT Web; video ngắn chỉ render sau đó, video dài 2–3 phút chỉ sau khi video ngắn được nghiệm thu. Xem `docs/M5_CHATGPT_WEB_HANDOFF.md`.


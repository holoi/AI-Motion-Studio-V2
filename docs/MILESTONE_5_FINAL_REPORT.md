# Milestone 5 — Studio thống nhất · Voice · Director → Render

**Ngày:** 2026-11-27  
**Trạng thái chung:** **PARTIAL** — toàn bộ hạ tầng kỹ thuật M5 PASS; thẩm mỹ, nghiệm thu người dùng, Director JSON từ ChatGPT Web và video sản phẩm vẫn chờ người dùng.  
**Trạng thái kỹ thuật:** **PASS**  
**Commit local:** launcher/preflight `e583073c9362afbd9338dc83040acfd1a1739cc3` · voice `738e644a0dc2210e23427ba8abb07321dccdc8b7` · project/catalog/UI `446dae63a7394204629883e4d8bbd202023a02e3` · QA tools `a446c3a9595cd26cbcbb349c42748ceef1e871b8` · **chưa push**  
**Nền tảng giữ nguyên:** upstream `character-skill-build@f7f3512ea5a5b0d2e69469c90ca387e684803a1d` · runtime `0.81.0` · HyperFrames `0.9.52` · GSAP local `3.15.1` · FFmpeg `9.0.2` · M4 implementation `bcbe01b` · M4 docs/evidence `b45c18e`.

Milestone 5 gói toàn bộ hệ thống thành **một launcher, một địa chỉ V2, một kho dự án, một engine giọng nội bộ và một luồng Director → Render**. Không viết lại Character Runtime, Rig Engine, SVG/GSAP, TTS engine gốc, Blender/MoCap, upstream/V1/TaoGiongDoc source hay evidence M0–M4. Không dùng ChatGPT API/key, paid AI, voice cloning, Whisper, per-video coding hay thực thi mã từ JSON. Chi tiết kiến trúc: `docs/M5_ARCHITECTURE.md`; bàn giao ChatGPT Web: `docs/M5_CHATGPT_WEB_HANDOFF.md`.

## 1. Những gì đã hoàn thành

### 1.1 Launcher và độc lập đường dẫn

`start-studio.bat`, `stop-studio.bat`, `check-environment.bat` đều đi qua `env-v2.bat` và `tools/m5_preflight.py`. Root được suy từ vị trí file, không từ ổ cứng cố định. `m5_preflight.py --full` giờ resolve `npx.cmd`/`npx` bằng `shutil.which`, nên check `hyperframes_offline` trả **PASS** thay vì `WinError 2`. `tools/m5_voice_service.py` là chủ sở hữu duy nhất vòng đời worker `127.0.0.1:8130`, kiểm tra state, signature và command line trước khi dừng; không kill theo cổng.

E2E trên cổng mặc định: `python tools\m5_launcher_e2e.py --port 8300` → **12/12 PASS**: start, full preflight, stop, release port, restore voice worker. Evidence: `docs/qa/m5-launcher-e2e.json`, `docs/qa/m5-launcher-e2e.txt`.

### 1.2 Kho dự án thống nhất và Voice Studio

`tools/m5_projects.py` lưu mọi dữ liệu tại `v2/projects/<project_id>/`: `project.json` (`m5-project/1`), kịch bản có phiên bản bất biến, narration thật, context, render, output và `.trash`. Ghi atomic, ID/filename/manifest path được validate, symlink và `..` bị từ chối. Handoff tạo bản ghi `m5_<project_id>` tương thích M4 mà không ghi đè project `m4-story`.

`modules/voice` là bản copy nội bộ của engine CPU: hai giọng Piper `minhquang`/`ngochuyen`, dictionaries, docs/license và `.venv` tạo locally. Trình duyệt chỉ gọi `/v2/api/voice/*`; `tools/m5_voice_proxy.py` chuyển tiếp theo allowlist tới `8130`. Không có runtime dependency tới `D:\TaoGiongDoc`. Các task output sinh ra trong lúc QA đã được dọn khỏi module sau khi trích evidence, để bản delivered sạch cache/audio/task output.

Smoke: project **35/35**, routes **30/30**, endpoints **20/20**. Evidence tương ứng trong `docs/qa/`.

### 1.3 Catalog, Director, Master Timeline và Render

`tools/m5_action_catalog.py` chuẩn hóa **243** dòng từ catalog/runtime/docs/QA: **86 runtime-verified**, **157 visual-pending**, **0 visual-approved**, digest nguồn `1ddd1bb2f5512a4868518d3c6a4859e84474c0be12d5e4b42e016bdd93f322d4`. `defaultDuration=1.38` chỉ là gợi ý theo số bước, không phải thời lượng đo được.

`tools/v2_director.py` overlay các field định chất lượng vào AI Context mà không đổi key M4, `contextVersion=m4-context/1`, schema `m4-director/1`. Validator `persist=False` được dùng trong QA nên không ghi đè evidence M4. Alignment **14/14 PASS**. Các trang `projects/script/voice/timeline/director/render/outputs/settings` dùng chung `shared.js` và `m5.css`; `director.html?pid=<id>` tự load `m5_<id>`. Render vẫn dùng adapter/render M4; `render.html` chỉ render khi compile OK, audio sync PASS và narration không stale.

### 1.4 Giọng thật và timing nghiệm thu

`tools/m5_voice_artifact_check.py` tạo tác vụ TTS thật qua V2 proxy, task `60b02b960c45`, voice `minhquang`, WAV `6.631882s` `pcm_s16le` `22050 Hz` mono, SHA256 `609C83EA5F74A324CA4F5532DB86D7EF2FE2F32013E4BF9A2F3A520CF8FAECBC`, SRT 2 cue. SRT và manifest lấy **actual_start/actual_end** từ `tts_task_manifest.json`; `estimated_*` chỉ để lên kế hoạch. Evidence: `evidence/m5-voice-preview.wav`, `.srt`, `m5-voice-manifest.json`, `docs/qa/m5-voice-integration.json` (**20/20 PASS**).

### 1.5 Offline, bảo mật và evidence

Browser QA: **9/9 trang** PASS, 0 page error, 0 external request, screenshot đã lưu. Security/offline: **34/34 technical checks PASS** — traversal tĩnh, voice-proxy allowlist, project-id traversal và 6 plan Director thù địch đều bị từ chối; tổng thể vẫn **PARTIAL** vì chỉ chặn DNS/proxy ở mức tiến trình Chrome, không phải firewall toàn hệ thống. `HOST_NETWORK_ISOLATION_STATUS=PARTIAL`, `VISUAL_REVIEW_STATUS=PARTIAL`, `USER_ACCEPTANCE_STATUS=PARTIAL`.

`evidence/MANIFEST.txt` đã được verify: **55 entry M0–M4 giữ nguyên hash**, thêm **13 entry M5**, tổng **68**. Không đổi video M4 `evidence/m4-director-story.mp4` (SHA256 `7D196A31…013C`, 1239 khung @30 fps).

## 2. Bảng trạng thái máy đọc được

| Nhóm | Trạng thái | Bằng chứng |
| --- | --- | --- |
| Launcher/path independence, preflight | PASS | `docs/qa/m5-launcher-e2e.json`, `run/preflight.json` |
| Project store, script versions, handoff, package | PASS | `docs/qa/m5-projects-smoke.json` |
| Routes/endpoints | PASS | `docs/qa/m5-project-routes-smoke.json`, `m5-endpoints-smoke.json` |
| Voice engine, proxy, artifact, timing | PASS | `docs/qa/m5-voice-integration.json`, `m5-copy-path-report.json`, `m5-dependency-model-report.json` |
| Catalog, Director qualification | PASS | `docs/qa/m5-director-qualification.json`, `evidence/m5-action-catalog.json` |
| Unified UI, offline browser | PASS | `docs/qa/m5-browser-qa.json`, `docs/qa/screenshots/` |
| Technical security | PASS | `docs/qa/m5-security-offline.json` |
| Host firewall isolation | PARTIAL | Chỉ process-scoped DNS/proxy denial |
| Regression `check_scene.py` | PARTIAL | `docs/qa/m4-check-scene.txt` (`sh tools/chrome.sh` WinError 2 trên Windows) |
| Action visual qualification | PARTIAL | 157 pending, 0 explicitly approved |
| Visual review / User acceptance | PARTIAL | Không tự nâng; chờ người dùng xem trực tiếp |
| ChatGPT Web pilot | USER_INPUT_REQUIRED | Director JSON thật do người dùng dán từ ChatGPT Web |
| Video ngắn thật | USER_INPUT_REQUIRED | Chờ kịch bản thật + Director JSON thật |
| Video dài 2–3 phút | BLOCKED_ON_SHORT_ACCEPTANCE | Chỉ bắt đầu sau khi video ngắn được nghiệm thu |
| Milestone 6 / V3 | OUT_OF_SCOPE | Không bắt đầu |

Bảng đầy đủ 28 field: `docs/qa/milestone-5-verification.json`.

## 3. Giới hạn và điểm chưa thể tự PASS

- Assistant không thể tự coi screenshot là đẹp hay tự gán `VISUAL_REVIEW_STATUS=PASS`; người dùng phải xem trực tiếp.
- Assistant không tạo Director JSON rồi gán cho ChatGPT Web. `CHATGPT_WEB_PILOT_STATUS=USER_INPUT_REQUIRED`.
- Không có firewall toàn hệ thống; offline là process-scoped nên `HOST_NETWORK_ISOLATION_STATUS=PARTIAL`.
- `tools/check_scene.py` vẫn lỗi trên Windows; không dùng làm bằng chứng nghiệm thu.
- Không render video ngắn/dài thật trong M5 vì chưa có kịch bản và Director JSON từ người dùng; render workflow đã sẵn sàng và M4 MP4 được giữ nguyên.

## 4. Việc cần người dùng làm tiếp

1. Chạy `call start-studio.bat`, mở `http://127.0.0.1:8300/v2/`.
2. Tạo dự án, lưu kịch bản thật, vào Voice Studio generate/attach narration, bấm Handoff.
3. Trong Director Studio bấm **Xuất AI Context**, dán `context.json` + `instructions.md` vào **ChatGPT Web** do chính bạn thao tác, nhận một Director JSON thuần dữ liệu.
4. Dán JSON vào Director Studio → Validate → Compile → Preview → Render; xem output trong `outputs.html`.
5. Nếu bạn nói rõ đã duyệt, trạng thái nghiệm thu mới được nâng. Sau đó mới cung cấp kịch bản dài để làm video 2–3 phút.

Chi tiết thao tác: `docs/M5_CHATGPT_WEB_HANDOFF.md`. Không push; mọi commit ở trên là local.

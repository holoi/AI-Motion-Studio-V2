# Milestone 5 — Kiến trúc Studio thống nhất

Milestone 5 không thay thế Milestone 4; nó gói M4 vào một studio duy nhất: **một launcher, một địa chỉ V2, một kho dự án, một engine giọng nội bộ và một luồng Director → Render**. Runtime `0.81.0`, Rig/SVG/GSAP, TTS engine gốc, Blender/MoCap, upstream `f7f3512`, source V1/TaoGiongDoc và evidence M0–M4 đều giữ nguyên. Không có ChatGPT API/key, không voice cloning, không per-video coding, không thực thi mã từ JSON.

## 1. Hình ảnh tổng quát

```text
start-studio.bat / check-environment.bat / stop-studio.bat
        │
        ├─ tools/m5_preflight.py ──────────► run/preflight.json
        ├─ tools/m5_voice_service.py ──────► 127.0.0.1:8130 (modules/voice, private)
        └─ bin/start-studio.ps1 ───────────► 127.0.0.1:8300/v2/  (public UI)

Trình duyệt ──► /v2/api/voice/* ──► tools/m5_voice_proxy.py ──► 127.0.0.1:8130
            ──► /v2/api/projects/* ─► tools/m5_projects.py ────► v2/projects/<id>/
            ──► /v2/api/catalog/* ──► tools/m5_action_catalog.py ─► evidence/m5-action-catalog.json
            ──► /v2/api/system/* ──► preflight + milestone-4-verification.json
            ──► /api/v2/*, /v2/api/director/* (M2–M4 giữ nguyên)
                                  │
                                  └─► v2/data/director/projects/m5_<pid>/ ─► Director compile/render
```

Mọi URL người dùng dùng đều đi qua origin V2. Trình duyệt không bao giờ biết cổng `8130`; proxy chỉ chuyển tiếp một allowlist gắt, không nhận host/port từ request và không mở đường dẫn tùy ý.

## 2. Launcher và path independence

| File | Vai trò |
| --- | --- |
| `check-environment.bat` | Kiểm tra Python/sh/git/node/ffmpeg/chrome rồi chạy `m5_preflight.py --full`. |
| `start-studio.bat` | Preflight → kiểm tra cổng → start voice worker → start V2 trên cổng mặc định 8300 → health check `/v2/` → mở trình duyệt. |
| `stop-studio.bat` | Dừng đúng voice worker do V2 tạo (state + signature + command line), rồi dừng PID trong `run/studio.pid`. |
| `tools/m5_preflight.py` | Kiểm tra .venv giọng, hai model ONNX + config, dictionaries, ffmpeg/ffprobe, đường dẫn tương đối từ file tool. |
| `tools/m5_voice_service.py` | Chủ sở hữu duy nhất vòng đời worker `8130`; refuse process lạ, không bao giờ kill theo cổng mà không kiểm tra danh tính. |

Root luôn được suy từ `__file__`, không từ ổ cứng cố định hay biến môi trường ngoài `V2_ROOT` do `env-v2.bat` thiết lập. TaoGiongDoc chỉ là nguồn audit/read-only; runtime không đọc `D:\TaoGiongDoc`.

## 3. Kho dự án thống nhất

`tools/m5_projects.py` lưu mọi dữ liệu sản xuất tại `v2/projects/<project_id>/`:

- `project.json` — `m5-project/1`, orientation/resolution/fps, snapshot config, trạng thái dẫn xuất.
- `script/current.txt`, `script/versions.json`, `script/versions/v000N.txt` — mỗi lần lưu là một phiên bản bất biến; đổi kịch bản làm narration cũ trở nên stale.
- `voice/final.wav`, `voice/final.mp3`, `voice/final.srt`, `voice/tasks/*`, `voice/imports/*`, `voice/narration.json` — audio/SRT thật và manifest nguồn.
- `context/*`, `render/*`, `output/*` — artifact Director/compile/render.
- `.trash/` — trash/restore; `delete_permission(confirm=True)` mới xóa vĩnh viễn.

Mọi ghi đều atomic, ID/filename/manifest path bị validate, symlink bị từ chối, `..`/absolute path bị chặn. `compute_status()` không tin vào cờ do UI gửi: nó suy ra pipeline từ tệp thật, kể cả `v2/output/m5_<pid>-director.mp4` do Director render.

Gói dự án `m5-package/1` là ZIP với member tương đối, không có mã thực thi; import tạo ID mới và rewrite reference nội bộ.

## 4. Voice Studio

`modules/voice` là bản copy độc lập của engine CPU đã có: hai giọng Piper ONNX (`minhquang`, `ngochuyen`), style presets, dictionaries, docs/licenses và `.venv` riêng được tạo locally. Không có model mới, không cloning, không API(key), không tải từ mạng lúc chạy.

Luồng UI tại `v2/voice.html`:

1. `/v2/api/voice/narration/analyze` — gợi ý segment/style dựa trên văn bản thật.
2. `/v2/api/voice/tts/generate-plan` + `/tts/status/<task>` + `/tts/merge` — generate thật bằng worker nội bộ.
3. `/v2/api/voice/tts/srt/preview` với `timing=actual` — SRT lấy từ `tts_task_manifest.json` `chunks[*].actual_start`/`actual_end`.
4. `POST /v2/api/projects/<pid>/narration` — đính kèm WAV/MP3/SRT + manifest vào dự án, kèm `sourceTaskId`.
5. `POST /v2/api/projects/<pid>/handoff` — tạo/refresh Director project `m5_<pid>` ở dạng tương thích M4.

`estimated_start`/`estimated_end` chỉ dùng để lên kế hoạch trong UI; chúng không bao giờ được đưa vào AI Context như thời gian nghiệm thu và không được dùng làm bằng chứng sync.

## 5. Action Catalog — một nguồn sự thật

`tools/m5_action_catalog.py` chuẩn hóa 243 dòng (157 người + 86 thú) từ catalog, runtime, docs và QA. Phân loại ưu tiên:

| Tier | Số | Ý nghĩa |
| --- | ---: | --- |
| `runtime-verified` | 86 | Có bằng chứng runtime kỹ thuật M3.1/M4. |
| `visual-pending` | 157 | Chưa có record duyệt hình ảnh rõ ràng. |
| `visual-approved` | 0 | Không tự động cấp; chỉ có khi người dùng phê duyệt rõ ràng. |

`defaultDuration=1.38` là gợi ý theo số bước, **không** phải thời lượng đo được. `v2_director.py` chỉ overlay các field định chất lượng vào AI Context; key cũ của M4 và `contextVersion=m4-context/1` không đổi. Validator `persist=False` được dùng trong QA để không ghi đè evidence M4.

## 6. Director, Master Timeline và Render

`v2/projects.html` → `script.html` → `voice.html` → `timeline.html` → `director.html?pid=<pid>` → `render.html` → `outputs.html` tạo thành một luồng liên tục. `shared.js` cung cấp shell, `api/m5api/voiceApi`, `status/note` dùng chung; `m5.css` là style bổ sung, không sửa runtime.

Director vẫn dùng adapter/render đã có: schema `m4-director/1`, `m4-adapter/2`, `m4-render/2`. M5 chỉ thêm ID `m5_<pid>`, overlay qualification và detect render artifact thật. `timeline.html` hiển thị narration theo thời gian thật và scene đã compile trên cùng trục; `sync.json` được đọc lại từ Director project. `render.html` chỉ cho phép render khi compile OK, audio sync PASS và narration không stale; job được poll qua API thật, có nút huỷ có scoped PID. `outputs.html` liệt kê MP4/report/log từ project-local lẫn `v2/output/m5_<pid>-director.mp4`, không tạo tệp giả.

## 7. Trạng thái và giới hạn nghiệm thu

`/v2/api/system/status` đọc trực tiếp `docs/qa/milestone-4-verification.json`, nên `VISUAL_REVIEW_STATUS` và `USER_ACCEPTANCE_STATUS` vẫn là `PARTIAL`. M5 không tự nâng hai giá trị này.

`CHATGPT_WEB_PILOT_STATUS` vẫn là `USER_INPUT_REQUIRED`: Director JSON thật phải do người dùng tạo từ ChatGPT Web từ AI Context do chính studio xuất ra. Assistant không tự tạo Director JSON rồi gán cho ChatGPT Web. Video ngắn thật và video dài 2–3 phút chỉ được sản xuất sau khi người dùng cung cấp kịch bản/Plan thật và nghiệm thu video ngắn; Milestone 6 không nằm trong phạm vi.

## 8. Điều không thay đổi

- Không sửa runtime, rig, SVG, animation, preset, action, expression hay thêm character definition mới.
- Không viết lại TTS engine; chỉ copy, cấu hình và gọi qua proxy nội bộ.
- Không dùng Blender/MoCap, Whisper, ChatGPT API/key, paid AI, voice cloning.
- Không ghi vào `D:\TaoGiongDoc`, V1, upstream, hay evidence M0–M4.
- Không thực thi code từ Director JSON, không cho phép arbitrary JSON path/code, không per-video coding.
- Không push; chỉ commit local theo nhóm chức năng.

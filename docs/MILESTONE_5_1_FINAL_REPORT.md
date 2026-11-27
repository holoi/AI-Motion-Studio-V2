# Milestone 5.1 — Hoàn thiện M5 · Action Review · Pilot ChatGPT Web

**Ngày:** 2026-11-27  
**Trạng thái chung:** **PARTIAL** — kỹ thuật M5.1 đã hoàn thiện và có bằng chứng thật; thẩm mỹ, nghiệm thu người dùng, Director JSON từ ChatGPT Web và video sản phẩm vẫn do người dùng quyết.  
**Trạng thái kỹ thuật:** **PASS**  
**Baseline:** M5 committed `5cc7178a332ef5b397fa4239deeedd098d6c6a39`; mọi thay đổi M5.1 là local, **chưa push**.  
**Nền tảng giữ nguyên:** upstream `character-skill-build@f7f3512ea5a5b0d2e69469c90ca387e684803a1d` · runtime `0.81.0` · HyperFrames `0.9.52` · GSAP local `3.15.1` · FFmpeg `9.0.2` · `contextVersion=m4-context/1` · `m4-director/1` · `m4-adapter/2` · `m4-render/2`.

Milestone 5.1 hoàn thiện các phần M5 còn thiếu, khôi phục giao diện sản xuất, dựng Action Review bằng runtime thật và chuẩn bị **một pilot video dọc thật** đến điểm bàn giao cho ChatGPT Web do chính người dùng thao tác. Không dùng ChatGPT API/key, paid AI, voice cloning, per-video coding hay thực thi mã/path tuỳ ý từ JSON. Không tự tạo Director JSON và không tự nâng `VISUAL_REVIEW_STATUS` hoặc `USER_ACCEPTANCE_STATUS`.

## 1. Những gì đã hoàn thành

### 1.1 Giao diện thống nhất và một dự án dùng chung

`v2/shared.js` cung cấp `currentProject()`, `setActiveProject()`, `onActiveProject()`, `bindActiveProject()` và `projectLink()` cho mọi trang sản xuất. Thanh đầu trang giữ một dự án hiện tại duy nhất; đổi ở một trang thì các trang khác cùng nhận. Sidebar được nhóm lại thành Tổng quan / Sản xuất / Thư viện / Hệ thống.

Các trang `index`, `projects`, `script`, `voice`, `timeline`, `director`, `render`, `outputs`, `settings` dùng chung shell/CSS tối, textarea full-width, style form dùng chung, trạng thái loading/error/empty rõ ràng. Chỉ hiển thị tên dự án cho người dùng; ID nội bộ `m5_<project-id>` chỉ tồn tại trong API/dữ liệu tương thích M4, không phải tên hiển thị. Không có ô Task ID/path trong luồng chính; phần khôi phục task nằm trong chi tiết kỹ thuật của Voice Studio.

### 1.2 Voice Studio thật và proxy bị giới hạn

`v2/voice.html` nạp kịch bản theo dự án, lưu phiên bản mới khi người dùng chủ động, nạp profile/giọng/preset, cho phép sửa từng đoạn nhưng yêu cầu ghép lại **đúng 100% kịch bản nguồn**. Khi các chunk xong, Studio tự gọi `/tts/merge`; generator dừng nếu không có `audio_url`. Polling có stage/progress/số đoạn/thời gian chờ, deadline 10 phút, Resume/Restart và recovery theo dự án.

Sau khi ghép, Studio chỉ lấy mốc thời gian từ `tts_task_manifest.json` `chunks[*].actual_start` / `chunks[*].actual_end`; `estimated_*` chỉ là mốc lên kế hoạch. SRT actual được đối chiếu, WAV/MP3 được tải thật, và nút chính duy nhất **Sử dụng giọng đọc cho video** lưu narration rồi handoff sang Director trước khi mở liên kết Director.

`tools/m5_voice_proxy.py` chỉ cho phép các route GET/POST/PATCH an toàn cần thiết và `/tts/download_file?path=...[&format=...]` với kiểm tra path chặt. Chặn `open-folder`, `resource_catalog`, settings/history/library/dictionary/cleanup/reset, mọi DELETE, traversal, separator được encode, query lạ và tệp không hợp lệ. Browser chỉ nói chuyện với origin V2 `http://127.0.0.1:8300`; worker nội bộ vẫn là `127.0.0.1:8130`.

### 1.3 Director, Timeline, Render và Outputs

Director kiểm tra cổng narration (WAV/MP3/SRT, không stale), xuất AI Context qua `POST /v2/api/projects/<pid>/context`, nhập Director JSON bằng chọn tệp, kiểm tra `projectId` khớp `m5_<pid>`, validate rồi compile. Context/instructions được gắn `contextRevision` theo handoff/narration; `contextVersion` vẫn `m4-context/1`.

Timeline có đúng 8 track dùng chung một thước đo và con trò: Narration, Dialogue, Character, Action, Expression, Prop, Camera, Subtitle. Mốc narration lấy thời gian thật; mốc plan lấy `at` hoặc `start/end`; `defaultDuration=1.38` không được dùng làm thời lượng đo được. Render/Outputs dùng job thật, tiến độ/log/cancel/retry, link tải sau khi xong; xoá output yêu cầu xác nhận rồi mới gọi route có `confirm=1` and audit/quarantine.

Pilot **không render video** trong M5.1 vì Director JSON là tài sản do người dùng tạo trên ChatGPT Web; luồng render đã sẵn sàng và bị gate đúng chỗ.

### 1.4 Action Review bằng runtime thật

`tools/m5_action_review.py`, `tools/m5_action_review.html` và `docs/qa/m5-1-action-review.json` đo **192** lần `sequence(rig, steps)` → `timeline.duration()` thật: 24 action × 4 nhân vật × 2 biến thể. Kết quả: 0 lỗi đo, 0 dòng unsupported, 0 dòng `visual-approved`; mọi dòng vẫn là `runtime-verified / visual-pending`. Runtime `0.81.0`, GSAP `3.15.1`, HyperFrames `0.9.52` được xác nhận trong trình duyệt/offline; không dùng library hint `1.38` làm thời lượng.

Verification reel: `evidence/m5-1-actions/videos/verification-reel-young_man.mp4` — 3,578,679 bytes, SHA-256 `75facb5e87afaa8b67d04990de75f64e680fe2d14fa8b2995dfb36d8d35c7102`; 13 clip đi kèm. Đây là bằng chứng định nghĩa/thời lượng, **không phải** duyệt thị giác. Pet action chỉ review runtime; Director M4/M5 xác thực action của người.

### 1.5 Pilot video dọc thật, dừng đúng điểm bàn giao

Dự án **Cuộc gọi về cho mẹ** (`p877be90ae19`) dùng nguyên văn kịch bản 611 ký tự, SHA-256 `20174eef865fa0f5938df32d8a7a93b4e64578ef95a605eb3f4634666823bde7`. Kịch bản không bị chỉnh để ép dưới 60 giây. Giọng `minhquang`, style `cham_rai`, task thật `206883da9a6a`, 10 đoạn, thời lượng WAV thật **45,98 s**. Có một lần tạo thử đầu tiên không được attach; bản được lưu và bàn giao là task nêu trên.

Director handoff: `m5_p877be90ae19`, `handoffRevision=1`, `contextRevision=1:b562bc7ec87e16bf`. Tài liệu bàn giao nằm trong `evidence/m5-1/`: context, instructions, narration manifest, task manifest, WAV, MP3 và SRT. Assistant dừng tại `CHATGPT_WEB_PILOT_STATUS=USER_INPUT_REQUIRED`; không tạo hoặc gán Director JSON cho ChatGPT Web.

### 1.6 QA kỹ thuật, offline và bảo mật

- Browser QA: **27/27** lần chạy PASS — 9 trang × 1366×768 / 1440×900 / 1920×1080. Mỗi lần có `window.__m5Ready`, 0 page error, 0 external request, không overflow ngang, không `[object Object]`, có screenshot thật. Vẫn là bằng chứng kỹ thuật/layout, không phải duyệt thẩm mỹ.
- Security smoke: **24/24** PASS — allowlist voice, chặn route nguy hiểm, path download và output-delete guard. evidence: `docs/qa/m5-1-security-smoke.json`.
- Offline chỉ là chặn DNS/proxy theo tiến trình Chrome, không phải firewall toàn host: `HOST_NETWORK_ISOLATION_STATUS=PARTIAL`.
- Video M4 được giữ nguyên: `evidence/m4-director-story.mp4`, SHA-256 `7d196a31190e683fb1eab565315938dad294baeb2186751f28f0933d21b3013c`.

## 2. Trạng thái máy đọc được

Bảng đầy đủ: `docs/qa/milestone-5-1-verification.json`. Các field chưa giải quyết được giữ nguyên, không tự nâng:

| Field | Giá trị | Ghi chú |
| --- | --- | --- |
| `VISUAL_REVIEW_STATUS=PARTIAL` | PARTIAL | Người dùng phải xem trực tiếp |
| `USER_ACCEPTANCE_STATUS=PARTIAL` | PARTIAL | Chỉ người dùng mới nghiệm thu |
| `HOST_NETWORK_ISOLATION_STATUS=PARTIAL` | PARTIAL | Chỉ process-scoped DNS/proxy denial |
| `REGRESSION_STATUS=PARTIAL` | PARTIAL | `check_scene.py` chạy chưa đúng trên Windows |
| `CHECK_SCENE_STATUS=PARTIAL` | PARTIAL | `docs/qa/m4-check-scene.txt` |
| `ACTION_VISUAL_QUALIFICATION_STATUS=PARTIAL` | PARTIAL | 0 phê duyệt thị giác rõ ràng |
| `CHATGPT_WEB_PILOT_STATUS=USER_INPUT_REQUIRED` | USER_INPUT_REQUIRED | Chờ người dùng gửi Context lên ChatGPT Web |
| `REAL_SHORT_VIDEO_STATUS=USER_INPUT_REQUIRED` | USER_INPUT_REQUIRED | Chờ Director JSON thật |
| `REAL_LONG_VIDEO_STATUS=BLOCKED_ON_SHORT_ACCEPTANCE` | BLOCKED_ON_SHORT_ACCEPTANCE | Chưa bắt đầu |
| `MILESTONE_6_STATUS=OUT_OF_SCOPE` | OUT_OF_SCOPE | Không thuộc phạm vi |
| `V3_STATUS=OUT_OF_SCOPE` | OUT_OF_SCOPE | Không thuộc phạm vi |

Các field kỹ thuật M5.1 PASS: implementation, single active project, Voice Studio completion, proxy allowlist, action runtime review, browser layout QA, output-delete guard, narration timing authority. Pilot preparation là `HANDOFF_READY`; assistant Director JSON là `NOT_GENERATED`.

## 3. Bằng chứng chính và hash

| Đường dẫn | SHA-256 |
| --- | --- |
| `docs/qa/milestone-5-verification.json` | `a7888fc32746cc691dbe5305805596d4573dc7bfba69b8ab6e7d6d7eff728e81` |
| `docs/qa/m5-1-pilot.json` | `5258dbeeb88ead851cb6eb680e617105da1b80cede4a13545889c3da26736272` |
| `docs/qa/m5-1-security-smoke.json` | `397e9f7d59d4f06e28ec8cba7d80c0877c6c8675c61bc3213acc6b442197180b` |
| `docs/qa/m5-1-browser-qa.json` | `92e5ec3928364fee66ca8210fa608949664baf184ca6966d1d6555aeba5255f4` |
| `docs/qa/m5-1-action-review.json` | `e5644d5670cf3ba140f1b6baf3933b99fd98fdc486573c14ad33dfc67c33490d` |
| `docs/qa/m4-check-scene.txt` | `47698f0c2a3c51d072ffe93fb23526637d7be1327a6ab52a42fbcef4515bf58f` |

Pilot artifacts:

| Tệp | SHA-256 |
| --- | --- |
| `evidence/m5-1/m5-1-pilot-context.json` | `4c5e8df2e6f8537b3ff6332ebd7630627788b3b67cdf195b5cce39672c5d9734` |
| `evidence/m5-1/m5-1-pilot-instructions.md` | `9873b8004866d34e93538ed42dd80e5f42c6563ea7eb6f2016c272d9cb64a52b` |
| `evidence/m5-1/m5-1-pilot-narration-manifest.json` | `2da2b0f1df60e8b63715383e896767a45b971fa3cb96c45d6f62790f4557afee` |
| `evidence/m5-1/m5-1-pilot-tts-task-manifest.json` | `64a5747a5875eb26cfd6271cd78e99bc415e1b9d369318e5af3baea659d5c179` |
| `evidence/m5-1/m5-1-pilot-voice.wav` | `3e12bdc7c8d6747aae2a18ae0c88f6d51d5f6f87578f90b5801915fa8586407b` |
| `evidence/m5-1/m5-1-pilot-voice.mp3` | `8bfeadce40d6e526b092f58640b6b8f627d3b98b1110ddac1cc7d2cae5bb8aa5` |
| `evidence/m5-1/m5-1-pilot-voice.srt` | `cb2ef20401d417f460d5aa6dca3aecd9b2032831d9b49d91861a36b36ddce04f` |

27 screenshot được index trong `docs/qa/m5-1-browser-qa.json` tại `docs/qa/screenshots/m5-1/`. Chi tiết thao tác: `docs/M5_1_USER_GUIDE.md`; ranh giới bàn giao: `docs/M5_CHATGPT_WEB_HANDOFF.md`; đối chiếu tính hoàn thiện M5: `docs/M5_FEATURE_COMPLETION_AUDIT.md`.

## 4. Giới hạn và việc cần người dùng làm tiếp

1. Gửi `evidence/m5-1/m5-1-pilot-context.json` và `evidence/m5-1/m5-1-pilot-instructions.md` lên **ChatGPT Web do bạn thao tác**, rồi nhận một Director JSON thuần dữ liệu.
2. Vào Director Studio, chọn tệp JSON đó, Kiểm tra và Compile; xem Timeline/Render/Outputs. Assistant không tự tạo JSON này.
3. Xem trực tiếp output, chuyển động, cảm xúc và nhịp kể. Chỉ khi bạn nói rõ đã duyệt thì trạng thái nghiệm thu mới được nâng.
4. Sau khi video ngắn được nghiệm thu, mới cung cấp kịch bản dài cho video 2–3 phút. Milestone 6 / V3 vẫn ngoài phạm vi.

Không push. Mọi commit M5 và M5.1 đều là local.

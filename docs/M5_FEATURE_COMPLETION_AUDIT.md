# M5 Feature Completion Audit — Milestone 5.1

**Ngày:** 2026-11-27  
**Baseline:** `5cc7178a332ef5b397fa4239deeedd098d6c6a39` (M5 đã commit)  
**Kết luận:** kỹ thuật **PASS**, tổng thể **PARTIAL**. “PASS” trong bảng này chỉ nghĩa là tính năng đã được cài đặt và kiểm tra cơ học bằng bằng chứng thật; nó **không** bao hàm duyệt thị giác hay nghiệm thu người dùng.

Tài liệu đối chiếu các tính năng M5 với trạng thái sau M5.1. Không thay đổi M0–M4 evidence, không nâng field nghiệm thu, không push.

## 1. Bảng đối chiếu tính năng

| Tính năng | Trạng thái M5.1 | Bằng chứng thật | Giới hạn nghiệm thu |
| --- | --- | --- | --- |
| Launcher/path independence, preflight | COMPLETE | `docs/qa/m5-launcher-e2e.json`, `run/preflight.json`, `start-studio.bat` | Không tự đổi cổng mặc định; voice worker do `m5_voice_service.py` quản lý |
| Một kho dự án thống nhất | COMPLETE | `tools/m5_projects.py`, `docs/qa/m5-projects-smoke.json`, `v2/projects/p877be90ae19/` | Chỉ một active project; trashed/restore vẫn có nhưng không phải luồng chính |
| Active project dùng chung mọi trang | COMPLETE (M5.1) | `v2/shared.js`, `docs/qa/m5-1-browser-qa.json` (27/27) | Không hiện ID nội bộ thành tên dự án |
| Kịch bản bất biến theo phiên bản | COMPLETE | `v2/projects/p877be90ae19/script/versions/v0001.txt`, `docs/M5_1_USER_GUIDE.md` | Studio không tự sửa chữ để ép thời lượng |
| Voice Studio: load/analyze/edit/generate/merge/attach | COMPLETE (M5.1) | `v2/voice.html`, `docs/qa/m5-1-pilot.json`, task `206883da9a6a` | Generator dừng nếu không có `audio_url`; tự merge sau `chunks_done` |
| Voice proxy an toàn | COMPLETE (M5.1) | `tools/m5_voice_proxy.py`, `docs/qa/m5-1-security-smoke.json` 24/24 | Chặn destructive/settings/library/dictionary/open-folder; browser chỉ gọi V2 origin |
| Timing narration | COMPLETE | `tts_task_manifest.json` chunks `actual_start`/`actual_end`, `docs/qa/m5-1-pilot.json` | `estimated_*` chỉ planning, không bao giờ là mốc cuối |
| Catalog action | COMPLETE (M5) | `docs/qa/m5-director-qualification.json`, 243 rows | 86 runtime-verified, 157 visual-pending, 0 visual-approved |
| Action Review runtime | COMPLETE (M5.1) | `docs/qa/m5-1-action-review.json`, 192 measurements, reel hash `75facb…` | `runtime-verified / visual-pending`; không phải visual sign-off |
| Director handoff + AI Context | COMPLETE | `docs/qa/m5-1-pilot.json`, `contextRevision=1:b562bc7ec87e16bf` | `contextVersion=m4-context/1`, schema `m4-director/1` giữ nguyên |
| Import/validate/compile Director JSON | COMPLETE UI; chờ dữ liệu người dùng | `v2/director.html`, M4 validator evidence trong `docs/qa/m5-director-qualification.json` | Assistant không tạo Director JSON; `projectId` phải khớp `m5_<pid>` |
| Master Timeline 8 track | COMPLETE | `v2/timeline.html`, browser QA 27/27 | `defaultDuration=1.38` không được dùng làm thời lượng đo được |
| Render job + Outputs + delete guard | COMPLETE UI/pipeline; pilot chưa render | `v2/render.html`, `v2/outputs.html`, `tools/serve.py`, security smoke 24/24 | Render bị gate bởi narration/compile/sync; xoá cần `confirm=1` |
| UI tối, responsive, empty/error/loading | COMPLETE (M5.1) | `docs/qa/m5-1-browser-qa.json`, 27 screenshot | Layout QA không phải thẩm mỹ hay nghiệm thu |
| Offline browser QA | COMPLETE theo phạm vi | `docs/qa/m5-1-browser-qa.json`, 0 external request | Chỉ process-scoped DNS/proxy denial |
| Bảo vệ evidence M0–M5 | COMPLETE | `docs/qa/m5-manifest-verification.json`; M4 MP4 hash `7d196a31…013c` | Không ghi đè M4 plan/video/evidence |
| Pilot video dọc thật | HANDOFF_READY | `docs/qa/m5-1-pilot.json`, `evidence/m5-1/` | Dừng ở `USER_INPUT_REQUIRED` cho ChatGPT Web |
| Video ngắn thật | CHỜ NGƯỜI DÙNG | `CHATGPT_WEB_PILOT_STATUS=USER_INPUT_REQUIRED` | Cần Director JSON do người dùng nhận từ ChatGPT Web |
| Video dài 2–3 phút | BLOCKED | `REAL_LONG_VIDEO_STATUS=BLOCKED_ON_SHORT_ACCEPTANCE` | Chỉ bắt đầu sau khi video ngắn được nghiệm thu |
| Visual review / user acceptance | CHƯA | `VISUAL_REVIEW_STATUS=PARTIAL`, `USER_ACCEPTANCE_STATUS=PARTIAL` | Assistant không tự nâng |

## 2. Điều M5.1 đã sửa so với baseline

- Khôi phục shell dùng chung: sidebar nhóm, header active-project, CSS tối cho input/select/textarea, textarea full-width, bỏ Milestone wording khỏi trang sản xuất chính (`library`, `builder`, `catalog` cũng được dọn eyebrow).
- Chuẩn hoá một active project giữa mọi trang; Voice Studio đợi `bindActiveProject()` hoàn tất trước khi báo `window.__m5Ready`, nên không còn `scriptLoaded:false` hay `project:null`.
- Voice Studio thành luồng thật: phân tích → chỉnh segment → generate → poll → auto merge → manifest/SRT actual → tải WAV/MP3 → attach → handoff. Có recovery theo dự án trong phần kỹ thuật, không đưa Task ID/path vào luồng chính.
- Proxy voice bị thu hẹp thành allowlist browser-safe; route huỷ cấu trúc bị chặn rõ ràng bởi smoke test.
- Director/Timeline/Render/Outputs dùng dữ liệu và trạng thái thật; context export có `contextRevision`; timeline có đúng 8 track; render/output có gate và xác nhận xoá.
- Action Review thay mọi ước lượng `defaultDuration` bằng `timeline.duration()` của runtime thật; có reel và clip làm bằng chứng, nhưng vẫn để visual-pending.
- Pilot script được giữ nguyên 611 ký tự; thời lượng thật 45,98 s được ghi nhận trung thực.

## 3. Kiểm tra ranh giới

- `CHATGPT_API_STATUS`: **NOT_USED** — không API/key, không paid AI.
- `VOICE_CLONING_STATUS`: **NOT_USED** — chỉ Piper nội bộ, CPU.
- `PER_VIDEO_CODING_STATUS`: **NOT_USED** — không code riêng cho từng video.
- `ARBITRARY_JSON_EXECUTION_STATUS`: **BLOCKED** — JSON chỉ là dữ liệu; projectId/path/prototype/path traversal bị kiểm tra.
- `ASSISTANT_DIRECTION_JSON_STATUS`: **NOT_GENERATED** — Director JSON thuộc về ChatGPT Web do người dùng thao tác.
- `MILESTONE_6_STATUS` / `V3_STATUS`: **OUT_OF_SCOPE**.
- Không push; baseline và mọi commit M5/M5.1 đều là local.

## 4. Field trạng thái giữ nguyên

`VISUAL_REVIEW_STATUS=PARTIAL` · `USER_ACCEPTANCE_STATUS=PARTIAL` · `HOST_NETWORK_ISOLATION_STATUS=PARTIAL` · `REGRESSION_STATUS=PARTIAL` · `CHECK_SCENE_STATUS=PARTIAL` · `ACTION_VISUAL_QUALIFICATION_STATUS=PARTIAL` · `CHATGPT_WEB_PILOT_STATUS=USER_INPUT_REQUIRED` · `REAL_SHORT_VIDEO_STATUS=USER_INPUT_REQUIRED` · `REAL_LONG_VIDEO_STATUS=BLOCKED_ON_SHORT_ACCEPTANCE` · `MILESTONE_6_STATUS=OUT_OF_SCOPE`.

Bảng máy đọc được đầy đủ: `docs/qa/milestone-5-1-verification.json`. Báo cáo tổng kết: `docs/MILESTONE_5_1_FINAL_REPORT.md`. Hướng dẫn thao tác: `docs/M5_1_USER_GUIDE.md`.

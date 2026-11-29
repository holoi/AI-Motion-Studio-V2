# MILESTONE 5.7 — Extensible Voice Library & Vietnamese Southern Voice Expansion

Baseline: `1399f8d — M5.6.1: targeted dialogue audio cache and evidence integrity hotfix`.
Run ID: `m5-7-20261129_1902_retry1`. Started `18:50:40`, deadline `19:15:40` (25 min). No push.

## Tóm tắt

`VOICE_LIBRARY_FOUNDATION_STATUS=PASS`. Voice Registry, Voice Library UI, dynamic voice selection cho Narration/Dialogue/Script/Voice/Director và real preview đã hoạt động với hai model có sẵn (`minhquang`, `ngochuyen`).

`VOICE_EXPANSION_STATUS=BLOCKED`. Không có ứng viên giọng miền Nam nào vừa tương thích Piper CPU nội bộ, vừa có bằng chứng vùng giọng, vừa có provenance/weights license rõ ràng cho thương mại/phân phối lại. Không tải weight mới, không đổi tên model, không fake voice, không engine thứ hai, không clone, không render MP4, không full regression.

Evidence: `docs/qa/m5-7-20261129_1902_retry1/m5-7-evidence.json`. Status index: `docs/qa/milestone-5-7-verification.json`. Thiết kế: `docs/M5_7_VOICE_LIBRARY_ARCHITECTURE.md`. Nghiên cứu/license: `docs/M5_7_VIETNAMESE_VOICE_RESEARCH.md`. Hướng dẫn: `docs/M5_7_VOICE_LIBRARY_USER_GUIDE.md`.

## Đã làm

- Audit: hardcode nằm ở `PiperEngine.PREFERRED_VOICES`, `/narration/profiles`, `voice.html`, `script.html`, `m5_dialogue.normalize()`. Sample rate đọc từ `audio.sample_rate` trong config; fingerprint SHA-256 nội dung ONNX+config (`m5-dialogue-fp/1`). Worker CPU dùng Piper; concurrency do `PIPER_EXECUTOR` giới hạn; không GPU.
- Registry: `modules/voice/registry/voices.json` + `tools/m5_voice_registry.py`. Path tương đối/basename-only, không symlink/absolute/external. Health/readiness được tính từ file thật. Unknown voice và traversal bị từ chối. Không silent fallback.
- Backend: `tts_engine.py` đọc registry động cho model/config/status/list/load; `main.py` `/narration/profiles`, `/narration/analyze`, default voice và health lấy registry; `serve.py` thêm GET registry / POST refresh / POST toggle; `m5_dialogue.py` enrich profiles và bỏ hardcode voice mặc định.
- UI: `v2/voice-library.html` + nav `Thư viện → Giọng đọc`; search/filter, trạng thái thật, license/nguồn, preview thật, enable/disable, refresh. `v2/voice.html`, `v2/script.html`, `v2/index.html`, `v2/shared.js` bỏ fallback voice cứng. Không nút import giả.
- Audio mẫu thật: `samples/minhquang_dialogue.wav` (2.434 s) và `samples/ngochuyen_narration.wav` (3.677 s), PCM16 mono 22,050 Hz, SHA-256 ghi trong `samples/samples.json`. Không tự đánh giá chất lượng/giọng miền Nam.

## Nghiên cứu giọng miền Nam

- `rhasspy/piper-voices` `vivos`: license dataset `CC BY-NC-SA 4.0` → từ chối thương mại.
- `25hours_single`: dataset license `Unknown` → từ chối.
- `vais1000`: Piper chính thức, 22,050 Hz, nhưng `DIALECT_UNVERIFIED` và dataset rights không xác minh → không tích hợp.
- `nmh19xx/mhtools-piper-voices`, `congchualong/piper-voices`: metadata Apache-2.0 nhưng không có provenance/voice rights và không chứng minh vùng miền Nam → không tích hợp.
- V-TTS tuyên bố `SM`/`SF` miền Nam nhưng repo ONNX trả `401` và không phải Piper → feasibility-only.

Chi tiết URL, revision, sample rate, license, commercial/redistribution ở `docs/M5_7_VIETNAMESE_VOICE_RESEARCH.md`.

## Bảo toàn M5.6.1 / cache

Fingerprint hai voice vẫn bằng evidence M5.6.1: `2481d5fb…`, `f494be65…`. Không sửa `contentFingerprint`, `synthesisFingerprint`, revisions, `audioSha256`, `mergeFingerprint`, stale guard hay copy-on-write. QA copy `p26def00b958` và fixture `p6fd18ed3191` / task `634319544d2c` không bị ghi đè. Metadata-only toggle không đổi checksum model. Pause/order/merge path giữ nguyên; SRT/actual timestamps không bị chỉnh trong M5.7.

## Acceptance status

| Status | Value |
|---|---|
| VOICE_ENGINE_AUDIT_STATUS | PASS |
| VOICE_SOURCE_RESEARCH_STATUS | PASS |
| MODEL_LICENSE_VERIFICATION_STATUS | PARTIAL |
| MODEL_REDISTRIBUTION_STATUS | BLOCKED |
| SOUTHERN_VOICE_DISCOVERY_STATUS | PARTIAL |
| SOUTHERN_MALE_VOICE_STATUS | BLOCKED |
| SOUTHERN_FEMALE_VOICE_STATUS | BLOCKED |
| NEW_MODEL_INTEGRATION_STATUS | BLOCKED |
| DYNAMIC_VOICE_REGISTRY_STATUS | PASS |
| VOICE_LIBRARY_UI_STATUS | PASS |
| MODEL_IMPORT_STATUS | NOT_IMPLEMENTED |
| MODEL_PREVIEW_STATUS | PASS |
| NARRATION_COMPATIBILITY_STATUS | PASS |
| DIALOGUE_COMPATIBILITY_STATUS | PASS |
| AUDIO_CACHE_REGRESSION_STATUS | PASS |
| MERGE_TIMELINE_STATUS | PASS |
| DIRECTOR_CONTEXT_STATUS | PASS |
| SECURITY_STATUS | PASS |
| TIMEOUT_POLICY_STATUS | PASS |
| TECHNICAL_STATUS | PASS |
| VOICE_QUALITY_REVIEW_STATUS | PENDING_HUMAN_REVIEW |
| USER_ACCEPTANCE_STATUS | PENDING |
| VOICE_LIBRARY_FOUNDATION_STATUS | PASS |
| VOICE_EXPANSION_STATUS | BLOCKED |

Voice quality/user acceptance **không** tự nâng lên PASS. Browser smoke là HTTP page smoke (3 trang HTTP 200); không có browser automation nên không tuyên bố không có lỗi JS runtime.

## Retry / timeout

Một retry duy nhất: worker lần đầu không start do `ModuleNotFoundError: m5_voice_registry` (module nằm ở `tools/` nhưng worker chưa có path đó). Đã sửa root cause bằng cách thêm `tools/` vào `sys.path`, sau đó worker start healthy. Mọi request HTTP ≤ 15 s, preview ≤ 45 s, worker start ≤ 60 s; dừng đúng ngân sách, không poll vô hạn.

## Phạm vi không làm

Không V3/M5.8/M6, không render MP4, không full regression, không xoá dữ liệu, không git reset/clean, không push, không commit weights mới, không sửa TaoGiongDoc gốc, không thêm engine thứ hai, không tạo nhân vật/Capybara, không phoneme/lip-sync. `characters/v2-records.js` là user-owned, không stage/không commit trong change này.

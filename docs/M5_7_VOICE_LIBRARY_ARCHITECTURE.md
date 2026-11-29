# M5.7 — Voice Library architecture

Baseline: `1399f8d`. Scope: foundation registry/UI/dynamic selection; **no new voice model** (`VOICE_EXPANSION_STATUS=BLOCKED`). Engine vẫn là Piper CPU nội bộ; không engine thứ hai, không voice clone.

## Nguồn dữ liệu

`modules/voice/registry/voices.json` (`m5-voice-registry/1`) là nguồn duy nhất cho: Voice Worker (`PiperEngine`), `/narration/profiles`, `/tts/voices`, `/tts/health`, Dialogue profiles, Script Studio, Voice Studio, Voice Library UI và Director context. Mỗi record gồm stable ID, display name, engine, model/config path tương đối, language, region, characteristics, sample rate, SHA-256, model fingerprint, source/license/commercial/redistribution, installed/enabled, health/preview/review.

`tools/m5_voice_registry.py` thực hiện load/validate/refresh/toggle. Mọi path bị giới hạn là basename nằm trong `modules/voice/models/piper`; không symlink, không absolute path, không `D:\TaoGiongDoc`. Voice ID khớp `^[A-Za-z][A-Za-z0-9_-]{0,47}$`. ID không tồn tại hoặc path traversal bị từ chối trước khi gọi engine.

## Luồng runtime

```text
browser V2 → /v2/api/voice/* (m5_voice_proxy) → worker 127.0.0.1:8130
browser V2 → /v2/api/voice-library/* (serve.py) → m5_voice_registry
browser V2 → /v2/api/dialogue/profiles → m5_dialogue → worker + registry
```

- `PiperEngine.REGISTRY` đọc registry lúc import; `PREFERRED_VOICES` và `_meta` được tạo từ registry. `voice_status()`, `list_voices()`, `_load_voice()` dùng `modelPath`/`configPath` đã validate, không hardcode `{id}.onnx`. Thiếu model/config trả error thật; không fallback sang voice khác.
- `/narration/profiles` trả map voices từ registry kèm `ready`, sample rate, region, license, fingerprint. `/narration/analyze` gọi `validate_selection()`.
- `m5_dialogue.profiles()` lấy voices từ worker + registry, bổ sung engine/region/license/review mà vẫn giữ `modelFingerprint` M5.6.1. `normalize()` dùng voice đầu tiên trong registry thay vì hardcode.
- UI: `v2/voice-library.html` gọi registry thật; lọc/search, health, enable/disable, refresh, nghe thử qua `/v2/api/voice/tts/preview`; import bị ẩn có chủ đích (`MODEL_IMPORT_STATUS=NOT_IMPLEMENTED`). `v2/voice.html`, `v2/script.html` không còn danh sách fallback cứng.

## Cache / timeline

Không đổi logic `contentFingerprint`, `synthesisFingerprint`, `synthesisRevision`, `audioSha256`, `audioRevision`, `acceptedAudioRevision`, `mergeFingerprint` của M5.6.1. `model_fingerprint()` vẫn tạo `m5-dialogue-fp/1` từ nội dung ONNX + config; chỉ khác là tên file được lấy từ registry (với hai model hiện tại kết quả giữ nguyên). Metadata-only save không tạo lại waveform; đổi voice/pause/order vẫn đi qua fingerprint path cũ. QA thực hiện trên copy cô lập `p26def00b958`; fixture `p6fd18ed3191` / task `634319544d2c` không bị đụng.

## Bảo mật / giới hạn

- Chỉ bind localhost; proxy không lộ cổng worker hay đường dẫn tùy ý.
- Toggle/refresh là metadata-only; không xóa model, không cho import tự do, không cho xóa voice đang được project tham chiếu.
- Model chưa sẵn sàng → error UI, không generate. License chưa rõ → hiển thị `UNVERIFIED`.
- Ngân sách: worker restart 60 s, preview 45 s, API smoke 12 s/request, QA batch 120 s; một retry sau khi sửa root cause `ModuleNotFoundError` (thiếu `tools/` trong `sys.path` của worker).

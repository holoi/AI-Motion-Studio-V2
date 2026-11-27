# TaoGiongDoc — Báo cáo hotfix Generation failed

Ngày nghiệm thu: 17/11/2026  
Trạng thái kỹ thuật: **PASS**

## Nguyên nhân gốc

1. Backend trước đó lấy `PIPER_DIR` từ cấu trúc cũ nằm ngoài dự án. Khi chạy không có biến môi trường tương ứng, `PiperEngine` quét sai thư mục nên `/tts/voices` trả danh sách rỗng.
2. `/tts/model_status` gán Piper `loaded: true` cố định, dù không có model hợp lệ, làm UI hiển thị trạng thái sai.
3. Launcher có fallback tới Python, model và FFmpeg của VideoScriptAI/CapRocket; trong môi trường không có `python` trên PATH, launcher không khởi động ổn định.
4. Frontend bỏ nội dung response và chỉ báo `Generation failed`, nên lỗi model thật bị che khuất.
5. Frontend chưa gọi `/tts/resume`; nút “Tiếp tục” có thể tạo task mới thay vì tiếp tục manifest cũ.

## Runtime độc lập

- Python: `D:\TaoGiongDoc\CapCapTTS\.venv\Scripts\python.exe` — Python 3.12.10.
- Minh Quang: `TTS_Resource\piper-new\minhquang.onnx` và `minhquang.onnx.json`.
- Ngọc Huyền: `TTS_Resource\piper-new\ngochuyen.onnx` và `ngochuyen.onnx.json`.
- FFmpeg: `tools\ffmpeg\bin\ffmpeg.exe`.
- FFprobe: `tools\ffmpeg\bin\ffprobe.exe`.
- Audio/manifest mới: `data\audio\<task_id>\`.
- Log kỹ thuật: `logs\backend.log`.
- Server: `http://127.0.0.1:8001`.

Không còn tham chiếu runtime tới `VideoScriptAI`, `CapRocket`, virtual environment khác hoặc FFmpeg trong PATH. Các model/binary chỉ được sao chép một lần; toàn bộ lần Generate nghiệm thu dùng bản nội bộ TaoGiongDoc.

## API đã kiểm thử

| API | Kết quả |
|---|---|
| `GET /tts/health` | 200, `ready=true`, hai voice và FFmpeg/FFprobe hợp lệ |
| `GET /tts/voices` | 200, đúng `minhquang` và `ngochuyen` |
| `GET /tts/model_status` | 200, trả `ready/loaded/error` theo từng giọng và đường dẫn runtime thực |
| `POST /narration/analyze` | 200, 43 segment |
| `POST /tts/generate` | 200 cho cả hai giọng từ UI |
| `GET /tts/status/{task_id}` | Progress và trạng thái chunk đúng |
| `POST /tts/regenerate_chunk` | 200, chỉ WAV mục tiêu thay đổi |
| `POST /tts/resume/{task_id}` | 200 sau restart thật |
| `POST /tts/merge` | 200, tạo WAV/MP3/SRT |
| `GET /tts/download_file` | 200/206, nghe và tải được |

## E2E giao diện

### Minh Quang

- Task: `dfe9b7cd87aa`.
- 43/43 đoạn hoàn tất; timeline bảo toàn chính xác nội dung và thứ tự.
- WAV: 194,759 giây, PCM 16-bit mono 22.050 Hz.
- MP3: 194,795 giây, mono 44.100 Hz, 320 kbps.
- SRT: 43 cue, timestamp hợp lệ.
- UI/console error: không có.

### Ngọc Huyền

- Task: `7b3090439285`.
- 43/43 đoạn hoàn tất; timeline bảo toàn chính xác nội dung và thứ tự.
- WAV: 209,887 giây, PCM 16-bit mono 22.050 Hz.
- MP3: 209,920 giây, mono 44.100 Hz, 320 kbps.
- SRT: 43 cue, timestamp hợp lệ.
- UI/console error: không có.

### Regenerate

- Task: `d386bd49a374`.
- Sửa đoạn 1 và bấm Retry trên UI.
- `/tts/regenerate_chunk`: HTTP 200, `done`.
- Đối chiếu timestamp nano: chỉ `chunk_0.wav` thay đổi.

### Resume sau restart

- Task: `1d12a5b78d16`.
- Dừng riêng server TaoGiongDoc khi đã xong 4/43 WAV.
- Khởi động lại bằng launcher, UI khôi phục task từ localStorage/manifest và gọi Resume.
- Hoàn tất 43/43, merge thành công.
- Không WAV nào trong 4 đoạn đã hoàn tất bị tạo lại.

## Regression

- Python compile: PASS.
- JavaScript syntax (`node --check`): PASS.
- Unit test: **8/8 PASS**.
- Launcher: PASS; kiểm tra Python, dependency, model và FFmpeg trước khi bind cổng 8001.
- Quét đường dẫn tuyệt đối ngoài dự án trong source/runtime: không phát hiện.
- Git metadata tồn tại, nhánh `main`; không dùng reset/clean và không ghi đè thay đổi cũ.
- Apache License 2.0 vẫn giữ nguyên.

## File chính đã sửa/thêm

- `backend_cpu/config.py`
- `backend_cpu/main.py`
- `backend_cpu/tts_engine.py`
- `backend_cpu/settings.json`
- `backend_cpu/requirements.txt`
- `frontend/app.js`
- `run_taogiongdoc_cpu.bat`
- `setup_taogiongdoc_cpu.bat`
- `README.md`
- `.gitignore`
- `tests/test_independent_runtime.py`
- `scripts/acceptance_e2e.py`
- `scripts/ui_e2e.py`
- `scripts/ui_regenerate_e2e.py`
- `scripts/ui_resume_e2e.py`

## Cách chạy

1. Lần đầu hoặc sau khi chuyển sang máy khác: chạy `setup_taogiongdoc_cpu.bat`.
2. Chạy `run_taogiongdoc_cpu.bat`.
3. Mở `http://127.0.0.1:8001`.
4. Không cần chạy VideoScriptAI, CapRocket hoặc thêm Python/FFmpeg vào PATH.

## Giới hạn chất lượng

PASS ở đây xác nhận pipeline, file audio, timeline, Resume, Regenerate và runtime độc lập. Piper không có emotion/prosody conditioning native; preset chỉ điều chỉnh phân đoạn, tốc độ và khoảng nghỉ trong phạm vi an toàn. Mức độ tự nhiên, truyền cảm và phát âm của từng câu vẫn cần người dùng nghe hai file nghiệm thu để đánh giá chủ quan; không kết luận “giống người thật” chỉ từ test kỹ thuật.

# Báo cáo engine và phạm vi TaoGiongDoc

## Hai giọng ưu tiên

| Tên hiển thị | Voice ID | Engine | Model | Sample rate |
|---|---|---|---|---|
| Minh Quang | `minhquang` | Piper | `TTS_Resource/piper-new/minhquang.onnx` | 22.050 Hz |
| Ngọc Huyền | `ngochuyen` | Piper | `TTS_Resource/piper-new/ngochuyen.onnx` | 22.050 Hz |

Hai model dùng chung `TTS_Resource/piper-new/config.json`. Tài nguyên được tải từ repository `Hacht/CapCapResource` trên Hugging Face bằng cơ chế có sẵn của CapCapTTS. Không đổi model và không gán giọng khác vào hai tên này.

## Điều khiển thực tế

Piper hỗ trợ native `length_scale` (được ánh xạ từ tốc độ), `noise_scale=0.667` và `noise_w_scale=0.8`. Model không cung cấp API emotion, word emphasis, pitch contour hoặc prosody có điều kiện. Vì vậy Natural Narration Engine chỉ dùng:

- chia đoạn theo câu, mệnh đề và mạch kể;
- nhận diện câu hỏi tu từ, đoạn suy ngẫm, buồn nhẹ, bí ẩn và nhấn mạnh;
- tốc độ an toàn 0,80–1,20;
- khoảng nghỉ sau đoạn 0–3 giây;
- dấu câu và chuẩn hóa văn bản tương thích.

Nhãn “cảm xúc” là chỉ dẫn nhịp đọc, không phải khẳng định model có emotion conditioning.

## Chạy trên Windows

1. Cài Python 3.12 và FFmpeg theo cơ chế tài nguyên của dự án.
2. Chạy `run_taogiongdoc_cpu.bat`.
3. Mở `http://127.0.0.1:8000` nếu trình duyệt chưa tự mở.
4. Trong Tài nguyên, tải Piper Voices; chỉ một voice được nạp khi sử dụng.

Apache License 2.0 và thông báo bản quyền gốc được giữ nguyên trong `LICENSE`.

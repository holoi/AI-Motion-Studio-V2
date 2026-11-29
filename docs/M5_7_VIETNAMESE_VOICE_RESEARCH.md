# M5.7 — Nghiên cứu giọng tiếng Việt / miền Nam

Run ID: `m5-7-20261129_1902_retry1`. Ngân sách tra cứu: tối đa 4 phút; mỗi HTTP request tối đa 15 s. Không tải weights mới, không chạy script bên thứ ba, không clone giọng, không dùng API trả phí.

## Kết luận

Không có ứng viên nào đáp ứng **đồng thời**: Piper ONNX tương thích runtime hiện có + by chứng minh được giọng miền Nam + provenance/voice rights rõ ràng + weights license cho phép thương mại/phân phối lại. Vì vậy M5.7 **không tích hợp model mới**; `VOICE_EXPANSION_STATUS=BLOCKED`, `SOUTHERN_MALE_VOICE_STATUS=BLOCKED`, `SOUTHERN_FEMALE_VOICE_STATUS=BLOCKED`.

Không suy luận vùng giọng từ tên người Việt. Mọi model chưa có bằng chứng vùng được ghi `DIALECT_UNVERIFIED`.

## Ứng viên đã kiểm tra

| Model / nguồn | URL chính thức | Engine | Language / dialect | Gender / characteristics | Sample rate | Kích thước | Revision | Source code license | Weights license | Dataset / voice rights | Commercial | Redistribution | Feasibility |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `vi_VN/vais1000/medium` · rhasspy/piper-voices | https://huggingface.co/rhasspy/piper-voices/blob/main/vi/vi_VN/vais1000/medium/MODEL_CARD · download: https://huggingface.co/rhasspy/piper-voices/resolve/main/vi/vi_VN/vais1000/medium/ | Piper ONNX, Piper ≥ 1.5 | vi_VN, `DIALECT_UNVERIFIED` | 1 speaker, không có tuyên bố miền Nam | 22,050 Hz | Không đo (không tải) | `e929968` (model-card page) | MIT (repo) | Xem MODEL_CARD; repo MIT **không tự động** là weights license | Dataset URL/license để trống trong card | `UNVERIFIED` | `UNVERIFIED` | Không tích hợp: dialect/dataset rights chưa rõ |
| `vi_VN/vivos/x_low` · rhasspy/piper-voices | https://huggingface.co/rhasspy/piper-voices/blob/main/vi/vi_VN/vivos/x_low/MODEL_CARD | Piper ONNX | vi_VN, `DIALECT_UNVERIFIED` | 65 speakers, không có tuyên bố miền Nam | 16,000 Hz | Không đo | `2f8dbe0` | MIT (repo) | Dataset license `CC BY-NC-SA 4.0` | Giới hạn phi thương mại | `NO` | `NO` | Từ chối: không đủ điều kiện YouTube/TikTok thương mại |
| `vi_VN/25hours_single/low` · rhasspy/piper-voices | https://huggingface.co/rhasspy/piper-voices/blob/main/vi/vi_VN/25hours_single/low/MODEL_CARD | Piper ONNX | vi_VN, `DIALECT_UNVERIFIED` | 1 speaker | 16,000 Hz | Không đo | `2f8dbe0` | MIT (repo) | Dataset license `Unknown` | Không xác minh | `UNVERIFIED` | `UNVERIFIED` | Từ chối: rights không rõ |
| `nmh19xx/mhtools-piper-voices` | https://huggingface.co/api/models/nmh19xx/mhtools-piper-voices | Piper ONNX/VITS | vi, `DIALECT_UNVERIFIED` | Nhiều tên Việt (`doanhdoanh`, `maiphuong`, …), không có bằng chứng miền Nam | Mỗi config cần kiểm tra; không tải | Không đo | `e9e65802688648ffe6195493681df01cf248dd5d` | Apache-2.0 (repo metadata) | Apache-2.0 metadata repo; **không chứng minh** voice rights | Không có provenance dataset/người nói | `UNVERIFIED` | `UNVERIFIED` | Không tích hợp |
| `congchualong/piper-voices` | https://huggingface.co/api/models/congchualong/piper-voices · https://huggingface.co/congchualong/piper-voices/raw/main/voices.json | Piper ONNX | vi, `DIALECT_UNVERIFIED` | `namminh`, `doanhdoanh`, `ngochuyennew`, … theo `voices.json`; tự mô tả, không phải bằng chứng vùng | Mỗi config cần kiểm tra; không tải | Không đo | `f792c6a4e0d8c628a109d7b0b54cc4c8ec1726d2` | Apache-2.0 (repo metadata) | Apache-2.0 metadata repo; voice rights không rõ | Không có provenance dataset/người nói | `UNVERIFIED` | `UNVERIFIED` | Không tích hợp |
| V-TTS `SM` / `SF` | https://huggingface.co/spaces/letrggghieu/v-vietnamese-tts/raw/main/README.md | VITS/ONNX Web, **không phải Piper** | vi, README tuyên bố Southern Male/Female | `SM` conversational, `SF` friendly/casual | Không ghi rõ | Không đo | Không truy cập được repo weights | MIT (Space card) | `401` tại https://huggingface.co/v-tts/v-tts-onnx | Không xác minh | `UNVERIFIED` | `UNVERIFIED` | Chỉ ghi feasibility; không tích hợp do repo 401 + engine khác |

## Model hiện có trong V2

| Voice ID | Đường dẫn tương đối | Model SHA-256 | Config SHA-256 | Sample rate | Provenance/giấy phép |
|---|---|---|---|---|---|
| `minhquang` | `modules/voice/models/piper/minhquang.onnx` + `.onnx.json` | `0a559df4c4eaab442e0d2007f32888f87567900dfe1a4e9f1632f64070090e17` | `971f57f8d504223fee5b40d664f503cf769baf7db21f7d2ae0554a75d07de2f8` | 22,050 Hz | `PROVENANCE_NOT_RECORDED_IN_V2_BASELINE`, `UNVERIFIED` |
| `ngochuyen` | `modules/voice/models/piper/ngochuyen.onnx` + `.onnx.json` | `2140977786d76d834736c059dacfa553d4931dac2b2c7aaaea438bb2aa9da697` | `971f57f8d504223fee5b40d664f503cf769baf7db21f7d2ae0554a75d07de2f8` | 22,050 Hz | `PROVENANCE_NOT_RECORDED_IN_V2_BASELINE`, `UNVERIFIED` |

Fingerprint M5.6.1 giữ nguyên: `minhquang=2481d5fb5a4a0c509fd3b83735e18f73`, `ngochuyen=f494be65c8b679925960a21dc32e3160`.

## Khôi phục model local

Nếu mất file, chỉ khôi phục đúng checksum ở bảng trên từ bản sao V2 đã được kiểm tra. Không lấy model từ `D:\TaoGiongDoc` hoặc nguồn community trong bảng trên cho production. Sau khi khôi phục, gọi `POST /v2/api/voice-library/refresh`; registry sẽ tự tính lại SHA-256/fingerprint và báo `MISSING`/`INVALID_CONFIG` nếu file sai.

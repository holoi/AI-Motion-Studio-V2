# AI-Motion-Studio V2 — Milestone 1

Lớp sản xuất video hoạt hình kể chuyện trên nền `character-skill-build@0.81.0`. Milestone 1 import upstream đã duyệt, thêm lớp chạy Windows/offline tối thiểu, và render lại toàn bộ evidence bằng chính repository V2 này. Không dùng lại mã của V1, không đụng vào `D:\AI-Motion-Studio`, `D:\AI-Motion-Studio-Archive` hay `D:\TaoGiongDoc\CapCapTTS`.

## Trạng thái

- Upstream: <https://github.com/tinhthanh/character-skill-build> · commit `f7f3512ea5a5b0d2e69469c90ca387e684803a1d`
- Baseline V2: `ee0c09a006e13ddb3116e7f265891639d87121a5`
- Runtime: `0.81.0` · 13 người, 12 thú cưng, 124 động tác người, 16 combo
- Pipeline render: HyperFrames CLI `0.9.52` + FFmpeg H.264/AAC
- Chưa push; chỉ có Git local.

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
| HyperFrames CLI | 0.9.52 (npx, cache cục bộ) |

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
| `http://127.0.0.1:8300/studio/` | Character Studio |
| `http://127.0.0.1:8300/studio/?nv=vet` | Studio với nhân vật `vet` |
| `http://127.0.0.1:8300/tools/gallery.html` | Gallery toàn bộ nhân vật |
| `http://127.0.0.1:8300/v2/render/baseline/index.html` | Composition baseline tự chứa |
| `http://127.0.0.1:8300/v2/scenes/test-scene/index.html` | Composition dựng từ scene JSON |

Dừng server: `call stop-studio.bat`.

## Cấu trúc

```text
AI-Motion-Studio-V2\
├─ runtime\, characters\, studio\, tools\, dist\, vendor\   # upstream gần như nguyên dạng
├─ examples\, configs\, references\, docs\                  # kèm LICENSE/provenance
├─ v2\
│  ├─ index.html                    # trang chủ Milestone 1
│  ├─ render\baseline\              # composition tự chứa asset, render v2-baseline.mp4
│  └─ scenes\                       # scene JSON test + composition sinh ra
├─ evidence\                        # MANIFEST.txt + ảnh/video nghiệm thu
├─ docs\qa\                         # log kiểm thử thật
├─ bin\, env-v2.bat, start-studio.bat, stop-studio.bat, check-environment.bat
└─ .venv\                           # venv riêng, không commit
```

Upstream README gốc được giữ tại `docs/UPSTREAM_README.md`; `CHANGELOG.md`, `SKILL.md`, `LICENSE` giữ nguyên.

## Render từ V2

Luôn gọi `call env-v2.bat` trước trong cùng một tiến trình `cmd`.

Baseline (composition tự chứa trong `v2\render\baseline`):

```bat
cd /d D:\AI-Motion-Studio-V2\v2\render\baseline
call npx.cmd --yes hyperframes@0.9.52 lint .
call npx.cmd --yes hyperframes@0.9.52 render --fps 30 -o D:\AI-Motion-Studio-V2\evidence\v2-baseline.mp4 .
```

Scene JSON (`v2\scenes\v2-scene-test.json` → `v2\scenes\test-scene\index.html`):

```bat
cd /d D:\AI-Motion-Studio-V2
call python tools\scene.py v2\scenes\v2-scene-test.json
cd v2\scenes\test-scene
call npx.cmd --yes hyperframes@0.9.52 lint .
call npx.cmd --yes hyperframes@0.9.52 check .
call npx.cmd --yes hyperframes@0.9.52 render --fps 30 -o D:\AI-Motion-Studio-V2\evidence\v2-scene-json-test.mp4 .
```

Scene test dùng tệp audio có sẵn `examples/voiceover/voice.wav`, nên không cần `voice-tts` hay mạng.

## Kiểm thử và evidence

- `docs/qa/environment-check.txt` — khai báo môi trường, PASS.
- `docs/qa/runtime-catalog.json` — kiểm kê catalog runtime bằng `runtime/index.js list()`.
- `docs/qa/studio-save-errors.txt`, `docs/qa/studio-reopen-errors.txt` — log Chrome khi test lưu/mở lại cấu hình.
- `docs/qa/baseline-render.txt`, `docs/qa/scene-render.txt` — log lint/check/render thật.
- `docs/qa/upstream-check.txt`, `docs/qa/upstream-lint-examples.txt` — regression upstream.
- `evidence/MANIFEST.txt` — SHA256 mọi ảnh/video; `docs/qa/milestone-1-verification.json` — bảng kết quả máy đọc được.
- `docs/MILESTONE_1_FINAL_REPORT.md` — báo cáo nghiệm thu cuối.

Kết quả UI đã kiểm tra: kéo “Bề rộng” `50 → 50.5`, bấm Lưu, `configs/vet.json` ghi `faceShape.halfWidth: 50.5`, mở lại Studio vẫn thấy `50.5`.

## Patch tối thiểu so với upstream

Chỉ các mục sau khác `f7f3512`; không viết lại runtime, rig, SVG, animation, preset hay UI gốc:

1. `.gitignore` — bỏ qua `.venv/`, `tmp/`, `run/`, output scene sinh ra; cho phép `evidence/*.png`.
2. `tools/scene.py` — fallback khi `os.path.relpath()` gặp CWD/output khác ổ (C: ↔ D:).
3. `studio/index.html` — nạp GSAP từ `../vendor/gsap-3.15.1.min.js` thay CDN.
4. Launcher Windows, venv riêng và `bin/python3`, `bin/start-studio.ps1`.
5. `configs/vet.json` được tạo tạm thời bởi test lưu/mở lại Studio (`faceShape.halfWidth: 50.5`), sau đó gỡ bỏ và rebuild `dist/` để giữ trạng thái upstream; log test vẫn còn trong `docs/qa/`.

Chi tiết licensing và provenance: `NOTICE.md`.

## Trạng thái offline

**Partial.** GSAP và mọi asset render đã nạp từ local; Studio/render không cần CDN cho JS. Tuy nhiên `studio/index.html` vẫn giữ liên kết Google Fonts (`Be Vietnam Pro`); khi mất mạng trình duyệt rơi về `system-ui`. Không khẳng định “fully offline”.

## Dừng đúng phạm vi

Milestone 1 kết thúc tại bàn giao/nghiệm thu này. Chưa bắt đầu Milestone 2, chưa push, chưa chỉnh sửa các thư mục bảo toàn.

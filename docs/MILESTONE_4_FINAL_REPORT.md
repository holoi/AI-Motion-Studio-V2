# Milestone 4 — AI Director · Timeline tuyệt đối

**Ngày:** 2026-11-27  
**Trạng thái chung:** **PARTIAL** — kỹ thuật/narration/sync/render/security/offline PASS; thẩm mỹ và nghiệm thu người dùng vẫn chờ duyệt trực tiếp  
**Commit implementation:** `bcbe01bbd7a7d8c0625d38310b544e881a2f0739` (docs-only commit ghi hash này ngay sau) · **chưa push**  
**Nền tảng M3.1:** implementation `5fd934584f25f319f1a78efb3d3128f4dffdd9b4` · docs `b4bfbb388be632182655421fbce3ea21b3c4c24b` · upstream `character-skill-build@f7f3512ea5a5b0d2e69469c90ca387e684803a1d` · runtime `0.81.0` · HyperFrames `0.9.52` (`npx --offline`) · FFmpeg `9.0.2` · GSAP local `3.15.1`

Milestone 4 nối từ baseline M3.1: nhập narration thật từ TaoGiongDoc (chỉ đọc) → xuất AI Context → dán Director JSON do ChatGPT Web soạn → validate → compile nhiều scene → preview → render MP4 có audio thật. Timeline tuyệt đối được chứng minh sai số **0 khung** giữa manifest nguồn và timeline biên dịch, và dưới một khung giữa timeline biên dịch và MP4 đã render. Không sinh TTS mới, không Whisper, không đổi giọng, không dùng ChatGPT API/key, không sửa runtime/action/rig, không viết code cho từng video, không thực thi mã từ Director JSON, không dùng Blender/MoCap. Evidence M0–M3.1 giữ nguyên; dừng trước Milestone 5.

## 1. Phạm vi đã giao

| Nhóm | Kết quả |
| --- | --- |
| Narration import | Đọc trực tiếp `D:\TaoGiongDoc\CapCapTTS\data\audio\81ff6c13a307\tts_task_manifest.json` + WAV/MP3/SRT; ffprobe và giải mã toàn bộ MP3; 8 chunk đầu, `41.312653s`, SHA256 `15ec5108…a213`; 7 khoảng lặng `0.12s`. |
| Nguồn thời gian | `chunks[*].actual_start`/`actual_end` là nguồn duy nhất; `estimated_start`/`estimated_end` chỉ dùng để lên kế hoạch. Không stretch audio, không chèn silent tùy tiện. |
| AI Context | `contextVersion=m4-context/1`, schema `m4-director/1`, hash catalog `c24c5180…426a`; chứa narration, cast, action/expression đã kiểm chứng, background, prop, camera, constraint. Chỉ để dán vào ChatGPT Web; không API/key. |
| Director JSON | Hai plan khác nhau trên cùng schema: Plan A `boy`/`mother` + `yard`/`living-room`/`kitchen`; Plan B `father`/`boy` + `street`/`village`/`living-room`. Cả hai `ok=true`, `errors=[]`. |
| Adapter/compile | `m4-adapter/2`: Scene JSON thường, `leadIn:0`, `gap:0`, dùng `idle` để chờ, re-time theo `timings.json`. Speech-time action trên rig khác chạy `together`; speaking trùng rig bị từ chối. |
| Multi-scene | 3 scene `s1 0–17.471s`, `s2 17.591–30.523s`, `s3 30.643–41.172s`; fingerprint `3d0053a0…80d`; cùng casting/snapshot ở mọi scene. |
| Render | Job `m4939729710036` `done`; pad đóng băng đúng khung cho gap/tail giữ concat không trượt timeline; `m4-render/2`. MP4 H.264 1920×1080 30/1, 1239 khung, audio AAC 44100 mono. |
| An toàn | 15 plan thù địch bị từ chối HTTP 422; 4 path traversal (raw, `%2e%2e`, double-encoded, API) bị chặn HTTP 404; `sideEffects=[]`. |
| Offline | 5/5 trang PASS (V2 home, Director Studio, 3 composition M4), 0 request ngoài, 0 lỗi trang; DNS ngoại bị từ chối theo phạm vi tiến trình. |

## 2. Bảng trạng thái nghiệm thu

| Trường | Trạng thái | Căn cứ |
| --- | --- | --- |
| `NARRATION_IMPORT_STATUS` | **PASS** | ffprobe + full decode, SHA256 và thời lượng gốc được ghi trong `narration.json`/`m4-audio-sync-report.json`. |
| `NARRATION_PERSISTENCE_STATUS` | **PASS** | Import lưu vào `v2/data/director/projects/m4-story/`; mở lại project sau restart vẫn giữ 8 segment và audio hash. Không ghi đè thư mục TaoGiongDoc. |
| `ABSOLUTE_TIMELINE_STATUS` | **PASS** | 8 segment `deltaStart=0.0`, `framesStart=0`; 7 gap compile đúng `0.12s`; prototype `ff20769c9f73` cũng 0 khung. |
| `AI_CONTEXT_EXPORT_STATUS` | **PASS** | `evidence/m4-ai-director-context.json` + `m4-ai-director-instructions.md`, version `m4-context/1`, schema `m4-director/1`. |
| `DIRECTOR_SCHEMA_STATUS` | **PASS** | `m4-director/1`, `catalogHash` khớp, `narrationRef` khớp audio/tổng thời lượng; 2 plan cùng schema đều hợp lệ. |
| `DIRECTOR_VALIDATION_STATUS` | **PASS** | Plan A/B `ok=true`, `errors=[]`; chỉ cảnh báo `visual quality of 'drink' is PARTIAL`. |
| `DIRECTOR_STUDIO_STATUS` | **PASS** | UI 6 bước chạy không lỗi trang; `m4-director-studio.png`, `m4-director-validation.png`, `m4-multiscene-preview.png`. |
| `MULTI_SCENE_STATUS` | **PASS** | Compile `ok=true`, 3 composition, 3 background, 2 nhân vật, fingerprint ổn định. |
| `CHARACTER_CONTINUITY_STATUS` | **PASS** | Cùng `casting`, `assetId`, chiều cao, hướng mặt và prop (`cup`) ở cả 3 scene; không đổi snapshot giữa cảnh. |
| `AUDIO_SYNC_STATUS` | **PASS** | Mọi đầu segment 0 khung; render timeline s1/s2/s3 lệch `0`/`0.009`/`0.023667s` (<1 khung); gap render `0.133333s` so với `0.12s` declared (4 khung). |
| `SUBTITLE_SYNC_STATUS` | **PASS** | SRT sinh từ cùng `actual_start`/`actual_end`; caption được re-time cùng segment nên khớp audio đã kiểm tra. |
| `PREVIEW_STATUS` | **PASS** | 3 iframe composition trong Director Studio, `COMPILE PASS` hiển thị; contact sheet 9 khung giải mã từ MP4. |
| `RENDER_STATUS` | **PASS** | `done`, ffprobe `41.300658s`/1239 khung/1920×1080/30 fps; audio hash nguồn không đổi. |
| `REGRESSION_STATUS` | **PARTIAL** | `tools/check_scene.py` vẫn lỗi trên Windows; không sửa upstream để ép PASS. Baseline M3.1 không bị ghi đè. |
| `SECURITY_STATUS` | **PASS** | 15/15 plan + 4/4 static path bị từ chối, `sideEffects=[]`; `docs/qa/m4-security.json`. |
| `OFFLINE_STATUS` | **PASS** | 5/5 trang, 0 external, 0 page error; `docs/qa/m4-offline-results.json`. Phạm vi process-scoped. |
| `VISUAL_REVIEW_STATUS` | **PARTIAL** | Ảnh UI/contact sheet chỉ để kiểm bố cục kỹ thuật; màu sắc, chuyển động, cảm xúc và chất lượng thẩm mỹ chờ người dùng. |
| `USER_ACCEPTANCE_STATUS` | **PARTIAL** | Chưa có phê duyệt của người dùng; không tự nâng lên PASS. |

**Tổng thể:** **PARTIAL**. Tổng kỹ thuật: **PASS**.

## 3. Narration và timeline tuyệt đối

Audio nguồn: MP3 `44100 Hz`, mono, `320000 bps`, `1654116` byte, SHA256 `15ec5108f388a80a673f2a1a0b29438fdb1feda99ab26686f01ff8edd2dda213`; thời lượng gốc `52.797528s`, cắt 8 chunk đầu còn `41.312653s`.

| Segment | Scene | Nguồn start | Compile start | Khung lệch |
| --- | --- | ---: | ---: | ---: |
| `seg_0` | s1 | 0.000 | 0.000 | 0 |
| `seg_1` | s1 | 5.555 | 5.555 | 0 |
| `seg_2` | s1 | 10.236 | 10.236 | 0 |
| `seg_3` | s2 | 17.591 | 17.591 | 0 |
| `seg_4` | s2 | 21.071 | 21.071 | 0 |
| `seg_5` | s2 | 25.845 | 25.845 | 0 |
| `seg_6` | s3 | 30.643 | 30.643 | 0 |
| `seg_7` | s3 | 36.892 | 36.892 | 0 |

Bảy khoảng lặng giữa các chunk đều `declared=0.12s`, `compiled=0.12s`. Prototype M4A độc lập (`ff20769c9f73`, 4 segment) cho cùng kết quả `framesStart=0` ở mọi đoạn. Chi tiết: `evidence/m4-audio-sync-report.json`; ảnh timeline: `evidence/m4-narration-timeline.png`.

Adapter nằm ở tầng compiler/dữ liệu, không phải runtime: giữ Scene JSON thường, đặt `leadIn:0`, `gap:0`, dùng `idle` cho các khoảng chờ rồi re-time theo `timings.json` đã biên dịch. Hành động cùng thời điểm nói trên rig khác chạy song song (`together`); hai nhân vật cùng rig nói chồng nhau bị validator từ chối. Không stretch audio, không auto-silence, không per-video coding.

## 4. AI Context, Director JSON và validate

AI Context được xuất từ project đã import, mang tag `m4-context/1`, `directorSchemaVersion=m4-director/1`, hash catalog `c24c5180e9c47692df4e59fa8cce4e78f6870996544dfa205926063f314f426a`. Instructions hướng dẫn ChatGPT Web trả về **dữ liệu JSON**, không code, không đụng runtime, giữ nguyên timestamp và ID nhân vật/background có trong context.

Hai plan khác nhau được validate qua API cùng schema:

- **Plan A** (active): `boy` + `mother`; `yard` → `living-room` → `kitchen`; 8 segment; `walk`, `drink`, `showItem`; expression `happy`/`thinking`/`worried`/`sad`; camera `wide`→`chest`→`full`.
- **Plan B** (alternative): `father` + `boy`; `street` → `village` → `living-room`; cùng 8 segment; khác blocking, action và camera.

Cả hai `ok=true`, `errors=[]`; warnings duy nhất là `visual quality of 'drink' is PARTIAL`. `productionReady` chỉ giới hạn ở các action đã có bằng chứng runtime M3.1 (`walk`, `sitDown`, `standUp`, `showItem`, `drink`); validator dùng `VERIFIED_ACTIONS`, không dùng field `productionReady` của catalog để cảnh báo. Chi tiết: `evidence/m4-director-validation.json`, `m4-director-plan.json`, `m4-director-plan-a.json`, `m4-director-plan-b.json`; ảnh: `m4-ai-context-export.png`, `m4-director-validation.png`.

## 5. Multi-scene compile và preview

| Scene | Khoảng (s) | Composition | Background | Casting |
| --- | --- | --- | --- | --- |
| `s1` | 0.000 – 17.471 | `m4_m4-story_s1` | `yard` | `boy` (a), `mother` (b, holds cup) |
| `s2` | 17.591 – 30.523 | `m4_m4-story_s2` | `living-room` | giữ nguyên a/b |
| `s3` | 30.643 – 41.172 | `m4_m4-story_s3` | `kitchen` | giữ nguyên a/b |

Fingerprint compile `3d0053a0c01de767ed549d18883c21060a6b782d283ad4dc647c95c824f7880d`. Mỗi scene có `m4-compile.json`, `timings.json`, cues/audio riêng; snapshot config được chèn như M3.1, không định nghĩa action mới. Preview trong Director Studio báo `COMPILE PASS 3 scenes · PASS`. Ảnh: `evidence/m4-multiscene-preview.png`; contact sheet 9 khung: `evidence/m4-story-contact-sheet.png` (1440×900).

## 6. Render và audio

Job `m4939729710036` (log `v2/render/jobs/m4939729710036.log`) chạy `npx --offline hyperframes@0.9.52 render --fps 30 --strict` cho từng scene rồi concat và mux audio nguồn. Vì concat bỏ khoảng lặng, renderer thêm pad đóng băng đúng 4 khung cho mỗi gap và pad tail để tổng khung khớp narration.

| Mốc | Biên dịch | Render | Lệch |
| --- | ---: | ---: | ---: |
| s1 start | 0.000 | 0.000 | 0.000 |
| s2 start | 17.591 | 17.600 | 0.009 |
| s3 start | 30.643 | 30.666667 | 0.023667 |
| gap s1→s2 | 0.120 | 0.133333 | 0.013333 |
| gap s2→s3 | 0.120 | 0.133333 | 0.013333 |

Tất cả dưới `1/30s`. MP4: `evidence/m4-director-story.mp4`, H.264 High 1920×1080, `r_frame_rate=30/1`, `nb_frames=1239`, video duration `41.299674s`, format duration `41.300658s` (mục tiêu `41.312653s`), audio AAC 44100 Hz mono; SHA256 `7D196A31190E683FB1EAB565315938DAD294BAEB2186751F28F0933D21B3013C`.

## 7. An toàn, offline và regression

`tools/m4_security_check.py` gửi 15 plan thù địch (schema/project/catalog/hash sai, eval/script tag, `__proto__`, path traversal, action/character lạ, continuity, speech overlap, segment ngoài scene, duplicate id) — tất cả HTTP 422, `errors` nêu đúng nguyên nhân. Bốn path traversal tĩnh gồm `/v2/../tools/serve.py`, `/v2/%2e%2e/tools/serve.py`, `/v2/data/../../NOTICE.md`, `/api/v2/director/../../tools/serve.py` đều HTTP 404 sau khi `serve.py` chặn `..` raw/encoded/double-encoded và backslash trước `normpath`. File project active được khôi phục từ snapshot; `sideEffects=[]`.

`tools/m4_offline_check.py` mở 5 trang trong Chrome với DNS ngoại bị từ chối: `v2-home`, `director-studio`, `m4-scene-s1/2/3` — 5/5 PASS, 0 external request, 0 page error. Đây là chặn DNS/proxy **phạm vi tiến trình**, không phải firewall toàn hệ thống (cần admin); không tuyên bố cô lập OS-wide. Chi tiết: `docs/qa/m4-security.json`, `docs/qa/m4-offline-results.json`.

`python tools/check_scene.py` (self-test upstream) vẫn dừng trên Windows: `sh tools/chrome.sh` → `FileNotFoundError [WinError 2]`, sau đó `UnicodeDecodeError` (charmap) và `TypeError: argument of type 'NoneType' is not iterable`; log `docs/qa/m4-check-scene.txt`. Không sửa upstream/runtime để ép PASS; `REGRESSION_STATUS=PARTIAL`.

## 8. Evidence và giới hạn

Bảng hash đầy đủ 14 file M4 nằm trong `evidence/MANIFEST.txt` (tổng 55 entry; M0–M3.1 không đổi). Machine-readable QA: `docs/qa/milestone-4-verification.json`.

| Evidence chính | SHA256 |
| --- | --- |
| `m4-director-story.mp4` | `7D196A31190E683FB1EAB565315938DAD294BAEB2186751F28F0933D21B3013C` |
| `m4-director-studio.png` | `D5174A022EC291A59EB9B99A4D9D3C388D60E36B415345D5862B64285CF1C180` |
| `m4-narration-timeline.png` | `19A808B3D45F4087618B737EC9891058F078569EFE538C0E12C3057239F3B3A3` |
| `m4-ai-context-export.png` | `0CD6243A8AB82456307D4BAAE6061FBEF6C021427F66F56E97509272C06101CC` |
| `m4-director-validation.png` | `A63C0A724A6D6B351C15129672779A7A544D0CBCE7718082F3F2C34AAC2FD579` |
| `m4-multiscene-preview.png` | `F2CAD2BF8D98931AF16E473D166F3C6DC58646231A4B2B013A436D68BF471071` |
| `m4-story-contact-sheet.png` | `8D1F051A38E8A868E0618E1CF2454B59F183AC08465D84B4D4BB21C31EF18177` |
| `m4-audio-sync-report.json` | `38C2772160A674C98EC0D5CD4833D00369045E4E0709724BF730519C870448A7` |

`VISUAL_REVIEW_STATUS` và `USER_ACCEPTANCE_STATUS` **không** được tự nâng lên PASS: ảnh/video chỉ chứng minh bố cục, timeline và audio kỹ thuật; thẩm mỹ, cảm xúc và nghiệm thu cuối thuộc người dùng. Chỉ commit local, chưa push, chưa bắt đầu Milestone 5.

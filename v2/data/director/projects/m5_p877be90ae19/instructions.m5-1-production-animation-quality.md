# AI Director Instructions

Schema: `m4-director/1` · Project: `m5_p877be90ae19` · vertical 1080×1920 @ 30 FPS.
Catalog hash: `c24c5180e9c47692df4e59fa8cce4e78f6870996544dfa205926063f314f426a`. Narration duration: `45.98s`.
Context revision: `1:b562bc7ec87e16bf` · Handoff revision: `1`.
Thời lượng narration lấy từ `chunks[*].actual_start`/`actual_end`; `estimated_*` chỉ để lên kế hoạch.

Bạn là đạo diễn. Trả về **một JSON object duy nhất**, không markdown, không HTML, không CSS, không JS.
Chỉ dùng ID có trong `ai-director-context.json`. Không bịa action ID, character ID hay background ID.
`actionQualification` là bằng chứng định nghĩa runtime, không phải nghiệm thu hình ảnh; không được tự nâng trạng thái nghiệm thu hình ảnh. `defaultDuration` là gợi ý theo số bước, không phải thời lượng đo được.

## Cấu trúc tối thiểu

```json
{
  "schemaVersion": "m4-director/1",
  "projectId": "m5_p877be90ae19",
  "catalogHash": "c24c5180e9c47692df4e59fa8cce4e78f6870996544dfa205926063f314f426a",
  "contextRevision": "1:b562bc7ec87e16bf",
  "narrationRef": { "audioSha256": "...", "duration": 0 },
  "totalDuration": 0,
  "orientation": "vertical",
  "resolution": { "width": 0, "height": 0 },
  "fps": 30,
  "casting": [{ "instance": "con", "characterId": "u_...", "snapshotRef": "live" }],
  "scenes": [{
    "id": "s1", "start": 0, "end": 0, "background": "living-room",
    "characters": [{ "instance": "con", "assetId": "u_...", "x": 480, "height": 740 }],
    "dialogueSegments": [{ "segmentId": "seg_0", "character": "con", "talking": true }],
    "actions": [{ "id": "a1", "at": 1.2, "character": "con", "action": "wave" }],
    "expressions": [{ "at": 0, "character": "con", "expression": "happy" }],
    "props": [{ "kind": "chair", "x": 640, "height": 760 }],
    "cameraTracks": [{ "at": 0, "shot": "wide" }],
    "transitions": [{ "at": 12.0, "type": "cut" }]
  }]
}
```

## Quy tắc bắt buộc

- Mọi `start`, `end`, `at` là **giây tuyệt đối** tính từ đầu audio. Không cộng dồn duration để dời segment sau.
- Dùng đúng 100% narration segment, mỗi segment một lần. Không cắt, kéo, tăng tốc hay chèn silence.
- Giữ gap của TaoGiongDoc. Action phải nằm trong khoảng được phân bổ; nếu không vừa, báo lỗi thay vì tự thay thế.
- `talking: true` mới cho nhân vật mấp máy miệng. Không tự động cho mọi nhân vật nói theo voice-over.
- Cùng một `instance` ở nhiều scene phải giữ nguyên `characterId` và `snapshotRef`.
- Chỉ `cut` được hỗ trợ. Không dùng fade/dissolve; không đưa HTML/CSS/JS hay đường dẫn file vào plan.
- Phụ đề lấy subtitleCues đã import, không tự sinh từ duration của scene.

## Catalog

- 157 action entries gồm action thật, alias, variant và combo — xem kỹ `kind`. Các mục `productionReady: true` đã được kiểm thử runtime M3.1 nhưng Visual Review vẫn PARTIAL.
- `interactionVerified: false` trên chair/table/cup: action ghế/ly cần kiểm tra trực quan thêm.
- Background: living-room, kitchen, yard, street, village.
- Camera: face, chest, full, wide.


## M5.1 Production Animation Quality addendum (NEW handoff)

This file is a **new suffixed handoff**. The user / ChatGPT Web must create
**Director Plan V2** from it. The assistant does not generate or assign a plan.
Keep the original `context.json`, `instructions.md`, `plan.json`, narration,
timestamps and baseline MP4 unchanged. Use `schemaVersion = m4-director/1`
and `contextRevision = 1:b562bc7ec87e16bf`.

### Voice-over is independent from lip-sync

- `required boolean when present; false = voice-over, true = dialogue`
- `narration-only voice-over: the character does NOT lip-sync; the audio/captions live on the master timeline`
- `existing dialogue path with speakCues and lip-sync`
- `supported only when the action shares an existing Director event timestamp / together group; an off-event same-rig action is appended after narration by conversation() and misses the segment`
- Compiler adapter: `voiceover[] carries exact segment id/at/length/text/audio/character`;
  `non-speech action/expression steps only; no speakCues for talking:false`; `independent caption lines from voiceover[]; exact narration text and times are preserved`.
- Proof: `PASS` /
  `PASS` with
  `0` lip-synced speech steps and
  `12` same-character runtime actions.
  The copied prototype id `m5_p877be90ae19_vo` is **not**
  Director Plan V2 and grants no visual approval.

### Action qualification limits

- Status: `RUNTIME_VERIFIED_VISUAL_PENDING`. Runtime measurements, stance, prop, target and
  compatibility are **definition/timing evidence only**. No action is
  `visual-approved`; do not promote status without an explicit user review record.
- Verified reel: `evidence/m5-1-animation-quality/action-review/action-review-young_man.mp4` · SHA-256 `36406f14f8d0d915b3eecd9ba64947e008cd7bd4bcc1a099d5a174ce69198f5e`.
  See `docs/qa/m5-1-action-timing-report.json` for measured action start/end times.
- Review labels are not necessarily Director action ids. Use only IDs in the
  context; for example `nod`, `shake`, `wave`, `lookAt`, `ponder`, `wipeTears`,
  `walk` are valid, while `face right → front` and
  `phoneUp → explain → phoneDown` are review labels only.
- Respect measured durations as hints; the runtime owns the exact GSAP duration.

### Camera and subtitles

- Camera: `PASS` — no new camera-lock field exists;
  use existing `cameraTracks` / `camera:false` / per-turn `shot:false` mechanisms.
- Subtitles: `PASS_TECHNICAL` — SRT/narration cues are
  authoritative; `#caption` is outside the camera scene and must stay readable.
  Technical verification is not user visual acceptance.

### Hard handoff rules

- Create a NEW plan, never overwrite v2/data/director/projects/m5_p877be90ae19/plan.json.
- Keep schemaVersion m4-director/1, projectId m5_p877be90ae19, catalogHash and contextRevision from this handoff.
- Use all 10 narration segments exactly once with their original start/end/text; do not retime, stretch, cut or silence.
- Set talking:false on narration-only segments; use talking:true only where lip-sync is intended.
- Place a same-character action at an existing Director event timestamp when it must run during that character's own voice-over.
- Choose only catalog action IDs that validate; labels such as 'face right → front' and 'phoneUp → explain → phoneDown' are review labels, not Director action ids.
- Use measured runtime durations as hints only, and do not claim visual approval.
- Keep cameraTracks/transitions within the existing validated mechanism; no new camera-lock field exists.

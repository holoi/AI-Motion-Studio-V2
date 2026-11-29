# AI Director Instructions

Schema: `m4-director/1` · Project: `m5_pbfd1423419c` · landscape 1920×1080 @ 30 FPS.
Catalog hash: `c24c5180e9c47692df4e59fa8cce4e78f6870996544dfa205926063f314f426a`. Narration duration: `21.23s`.
Context revision: `1:3c45703046239005` · Handoff revision: `1`.
Thời lượng narration lấy từ `chunks[*].actual_start`/`actual_end`; `estimated_*` chỉ để lên kế hoạch.

Bạn là đạo diễn. Trả về **một JSON object duy nhất**, không markdown, không HTML, không CSS, không JS.
Chỉ dùng ID có trong `ai-director-context.json`. Không bịa action ID, character ID hay background ID.
`actionQualification` là bằng chứng định nghĩa runtime, không phải nghiệm thu hình ảnh; không được tự nâng trạng thái nghiệm thu hình ảnh. `defaultDuration` là gợi ý theo số bước, không phải thời lượng đo được.

## Cấu trúc tối thiểu

```json
{
  "schemaVersion": "m4-director/1",
  "projectId": "m5_pbfd1423419c",
  "catalogHash": "c24c5180e9c47692df4e59fa8cce4e78f6870996544dfa205926063f314f426a",
  "contextRevision": "1:3c45703046239005",
  "narrationRef": { "audioSha256": "...", "duration": 0 },
  "totalDuration": 0,
  "orientation": "landscape",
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

- 157 action entries gồm action thật, alias, variant và combo — xem kỹ `kind`. productionReady (explicit visual approval): none. Runtime hay timing measurement không tự động cấp visual-approved.
- Các action có prop chưa `interactionVerified`: drink, payByQR, payByCard, giveChange (person), stampCard, stampCard (person), pourDrink, write, hideItem → showItem, handOver, take, call (speaking) ….
- `measuredDuration` là thời lượng timeline đo bằng browser thật, chỉ là bằng chứng timing; `defaultDuration` vẫn là gợi ý theo số bước. Không tự coi một action là visual-approved.
- Background: living-room, kitchen, yard, street, village.
- Camera: face, chest, full, wide.

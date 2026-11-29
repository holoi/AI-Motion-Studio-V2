# AI Director Instructions

Schema: `m4-director/1` · Project: `m5_pm58anthroqa` · landscape 1920×1080 @ 30 FPS.
Catalog hash: `6307b00465a133630c5402ecc1e1651602a2544967de8af705ee97d947866600`. Narration duration: `12.55s`.
Context revision: `1:29ac7891aab35ae0` · Handoff revision: `1`.
Thời lượng narration lấy từ `chunks[*].actual_start`/`actual_end`; `estimated_*` chỉ để lên kế hoạch.

Bạn là đạo diễn. Trả về **một JSON object duy nhất**, không markdown, không HTML, không CSS, không JS.
Chỉ dùng ID có trong `ai-director-context.json`. Không bịa action ID, character ID hay background ID.
`actionQualification` là bằng chứng định nghĩa runtime, không phải nghiệm thu hình ảnh; không được tự nâng trạng thái nghiệm thu hình ảnh. `defaultDuration` là gợi ý theo số bước, không phải thời lượng đo được.
Động vật nằm ở `characters.customAnimals` / `animalTemplates`; dùng stable ID làm `assetId`, runtime sẽ chuyển sang `baseSpecies + config snapshot`. Không truyền custom ID vào `species`.
`petActions.groups` là nhóm loài (dog/cat/rabbit), KHÔNG phải action ID; action thú chỉ lấy từ `petActions.byGroup[nhóm]` / `petActions.ids`. Không dùng action người cho thú và ngược lại.
Mood của thú chỉ lấy từ `petActions.expressions`; mọi action/cảm xúc đều giữ trạng thái PARTIAL cho đến khi có nghiệm thu hình ảnh riêng.
Animal assets hợp lệ (stable ID → baseSpecies): `u_animal_m53_qa1` → `dog`, `u_animal_m54_qa1` → `cat`.
Anthropomorphic assets hợp lệ nằm ở `characters.customAnthropomorphic`; dùng stable ID làm `assetId` và giữ `geometryProfile` từ context. Chỉ dùng action/expression trong `compatibleActions`/`compatibleExpressions`; runtime là humanoid mở rộng geometry, không phải thú bốn chân.
`characterCapabilities.types` cho biết type nào có factory thật. Chỉ type có `supported=true` và profile được runtime-probe mới được đưa vào plan; trạng thái thẩm mỹ vẫn là PENDING_USER.
`actionCompatibility` mô tả characterType/rigFamily/species được phép của từng action; mảng rỗng nghĩa là "chưa khai báo", không phải "đã chứng minh là không có".
`speakerId`, `voiceProfileId`, `characterId` và `instanceId` là bốn định danh riêng. Không suy luận người nói từ voice ID. Với dialogue, `dialogueSegments[].character` PHẢI bằng `instanceId` của segment đó; `instanceBindings` là nguồn chuẩn. Cùng asset cho hai instance được phép nhưng hai instance vẫn phải khác nhau.
`narration.text` là current spoken text theo revision hiện hành; `narration.originalText` là kịch bản gốc bất biến, không được thay trong Director JSON. Mọi plan/compile/render phải cùng `contextRevision`, `dialogueRevision` và `audioRevision` với context hiện hành.
Narrator ngoài hình nằm trên audio master nhưng KHÔNG kích hoạt miệng nhân vật. Gap/tail vẫn phải nằm trong scene phủ timeline. Không tự đổi voice, script hay actual timestamp.

## Cấu trúc tối thiểu

```json
{
  "schemaVersion": "m4-director/1",
  "projectId": "m5_pm58anthroqa",
  "catalogHash": "6307b00465a133630c5402ecc1e1651602a2544967de8af705ee97d947866600",
  "contextRevision": "1:29ac7891aab35ae0",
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
- `talking: true` mới cho native speech animation, chỉ khi `character` khớp instance đang nói; không tự động cho mọi nhân vật nói theo voice-over. Đây là nhép miệng theo thời lượng native, không phải phoneme-level lip-sync.
- Voice-over độc lập với action: dùng `talking:false` cho nhân vật đang diễn trong lúc có narration; narrator spoken segment luôn giữ `talking:false`.
- Action người nghe có thể chạy `together` với speech nếu khác instance và không xung đột kênh; action cùng instance đang nói chỉ được phép khi channel tương thích đã kiểm chứng, nếu không báo lỗi.
- Nhiều nhân vật có thể diễn đồng thời nếu action không xung đột; tại một timestamp, mỗi instance chỉ được gán một action và phải nằm trọn trong scene được phân bổ.
- Mọi scene phải được phủ liên tục từ 0 đến `totalDuration`; không được bỏ narration segment, không tự cắt action tại ranh giới scene. Scene có phần dư idle được phép kết thúc sớm hơn compile thô miễn là timeline cuối khớp audio.
- `measuredDuration` chỉ áp dụng cho chính action đó; alias/variant/combo không kế thừa tự động. Prop và partner phải có trong `casting`/`props` thì mới dùng action yêu cầu chúng.
- Cùng một `instance` ở nhiều scene phải giữ nguyên `characterId` và `snapshotRef`.
- Chỉ `cut` được hỗ trợ. Không dùng fade/dissolve; không đưa HTML/CSS/JS hay đường dẫn file vào plan.
- Phụ đề lấy subtitleCues đã import, không tự sinh từ duration của scene.

## Catalog

- 157 action entries gồm action thật, alias, variant và combo — xem kỹ `kind`. productionReady (explicit visual approval): none. Runtime hay timing measurement không tự động cấp visual-approved.
- Các action có prop chưa `interactionVerified`: drink, payByQR, payByCard, giveChange (person), stampCard, stampCard (person), pourDrink, write, hideItem → showItem, handOver, take, call (speaking) ….
- `measuredDuration` là thời lượng timeline đo bằng browser thật, chỉ là bằng chứng timing; `defaultDuration` vẫn là gợi ý theo số bước. Không tự coi một action là visual-approved.
- Background: living-room, kitchen, yard, street, village.
- Camera: face, chest, full, wide.

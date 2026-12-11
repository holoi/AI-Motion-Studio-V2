# ACTION CAPABILITY MATRIX — ACTION & UI REPAIR 01

**Date:** 2026-12-04 · **Runtime:** `character-skill-build@0.81.0` · **Scene library:** 157 rows

This matrix is evidence, not an acceptance verdict. A row is `IMPLEMENTED_AND_SUPPORTED` only when the action timeline was measured at 0/25/50/75/100% and produced SVG/DOM or state changes. Rows that need a second actor (`@person`, `@pet`) or a scale object are `UNSUPPORTED_FOR_PROFILE` for the single-character Scene preview; this is a context restriction, not a missing runtime implementation. No row in this report is marked `VISUAL REVIEW PASS` or `USER ACCEPTANCE PASS`.

## Summary

| Surface | Displayed | Active timed + motion | Disabled with reason | Active without timeline/motion | Classification |
|---|---:|---:|---:|---:|---|
| Scene Action Studio, 157 catalog rows | 157 | 114 | 43 | 0 | Catalog itself **PARTIAL** (context-gated rows not independently previewed) |
| Character Library, 7 profile samples | 52 | 52 | 0 | 0 | All sampled actions `IMPLEMENTED_AND_SUPPORTED` |
| Character Builder, 5 profile samples | 154 | 148 | 6 | 0 | Displayed actions verified; 6 species/stance gates |

`Scene` totals: 114/157 action rows played with both a GSAP timeline and measured state/DOM motion. 43/157 rows were disabled before mounting and show the exact context reason in the UI. There were **zero** rows with a timeline but no motion, and **zero** enabled rows without a timeline. This still does not make the whole Action Catalog a PASS: the 43 gated rows were not independently timed in this run.

## Library and Builder coverage

### Character Library

| Profile | Character ID | Displayed actions | Played with motion | Console errors |
|---|---|---:|---:|---:|
| human | `default` | 6 | 6 | 0 |
| dog | `dog` | 10 | 10 | 0 |
| rabbit | `rabbit` | 7 | 7 | 0 |
| anthro-capybara | `qa_anthro_capybara` | 5 | 5 | 0 |
| cat | `cat` | 7 | 7 | 0 |
| shiba | `shiba` | 10 | 10 | 0 |
| orange-cat | `orange_cat` | 7 | 7 | 0 |

Library only exposes the tested action set for each profile; it does not show the full 157-row Scene catalog. The 6 human actions are `idle`, `wave`, `nod`, `speak`, `point`, `cheer`. Pet lists are species-specific; `cat`/`shiba`/`orange_cat` were sampled as extra evidence, not as a new product surface.

### Character Builder

| Mode | Profile | Displayed | Active motion | Disabled | Reason |
|---|---|---:|---:|---|---|
| human | `human` | 6 | 6 | 0 | — |
| animal-dog | `dog` | 51 | 49 | 2 | pawAtCone: Cần đeo cone trước; standUp: Giống này nghỉ ở tư thế đứng |
| animal-cat | `cat` | 51 | 49 | 2 | pawAtCone: Cần đeo cone trước; sitDown: Giống này nghỉ ở tư thế ngồi |
| animal-rabbit | `rabbit` | 40 | 38 | 2 | pawAtCone: Cần đeo cone trước; sitDown: Giống này nghỉ ở tư thế ngồi |
| anthro-capybara | `anthro` | 6 | 6 | 0 | — |

Builder kills the previous rig timeline before mounting a replacement. The rapid-action and profile-switch runs are in `capture/builder_regression.stdout.json` and `capture/library_regression.stdout.json`: the last action wins, the replaced timeline stays frozen, and the new rig advances.

## Scene catalog — all 157 rows

Columns: **Steps** = animation data used by `sequence()`; **Runtime** = functions resolved on the mounted human rig; **Root/contact** = declared locomotion or prop/contact anchor; **Duration** = measured GSAP duration or catalog hint if gated; **Library/Builder** = `OKprofile` means played with measured motion, `NOprofile` means disabled with a reason, `—` means the surface does not display that row; **Class** uses the required five labels.

Global behavior for every active row: `play()` stops the previous rig timeline, calls `datNghi()`, then creates a paused `sequence()` timeline and plays it; a new action replaces the old timeline. There is no declarative cross-fade API. `Library` and `Builder` use explicit argument mappings for `face`, `speak`, `point`, `express`, `hide`, `leanOnLeg`, `tugOfWar`; `Scene` expands combos before mounting and uses real prop items where a prop-only preview is possible.

| ID | Display label | Group / kind | Rig / profile | Steps (runtime mapping) | Root / contact | Duration / source | Interrupt | Props / context | Library | Builder | Scene preview | Class |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `idle` | idle | Đứng / nghỉ / action | human (RigSVG) | idle | — | 1.6s / GSAP measured | replace | — | OKhuman OKdog OKrabbit OKanthro OKcat OKshiba OKorange_cat | OKhuman; OKdog; OKcat; OKrabbit; OKanthro | PASS timeline+motion (3 state / 3 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `wave` | wave | Vẫy / chào / action | human (RigSVG) | wave | — | 2.25s / GSAP measured | replace | — | OKhuman OKanthro | OKhuman; OKanthro | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `thumbsUp` | thumbsUp | Vẫy / chào / action | human (RigSVG) | thumbsUp | — | 2s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `point` | point | Chỉ / giải thích / action | human (RigSVG) | point | — | 2.05s / GSAP measured | replace | — | OKhuman | OKhuman | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `present` | present | Chỉ / giải thích / action | human (RigSVG) | present | — | 2.2s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `nod` | nod | Gật đầu / lắc đầu / action | human (RigSVG) | nod | — | 1.4s / GSAP measured | replace | — | OKhuman | OKhuman | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `shake` | shake | Gật đầu / lắc đầu / action | human (RigSVG) | shake | — | 1.5s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `shrug` | shrug | Đứng / nghỉ / action | human (RigSVG) | shrug | — | 1.7s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `cheer` | cheer | Cảm xúc / action | human (RigSVG) | cheer | — | 1.9s / GSAP measured | replace | — | OKhuman | OKhuman | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `cheer narrow` | cheer narrow | Cảm xúc / alias | human (RigSVG) | cheer | — | 1.9s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `worry` | worry | Cảm xúc / action | human (RigSVG) | worry | — | 2.15s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `mark !` | mark ! | Khác / alias | human (RigSVG) | mark, idle, mark | — | 1.96s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `mark ?` | mark ? | Khác / alias | human (RigSVG) | mark, idle, mark | — | 1.96s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `mark heart` | mark heart | Khác / alias | human (RigSVG) | mark, idle, mark | — | 1.96s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `mark sweat` | mark sweat | Khác / alias | human (RigSVG) | mark, idle, mark | — | 1.96s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `mark anger` | mark anger | Khác / alias | human (RigSVG) | mark, idle, mark | — | 1.96s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `mark music` | mark music | Khác / alias | human (RigSVG) | mark, idle, mark | — | 1.96s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `mark zzz` | mark zzz | Khác / alias | human (RigSVG) | mark, idle, mark | — | 1.96s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express happy` | express happy | Cảm xúc / alias | human (RigSVG) | express | — | 1.92s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express sad` | express sad | Cảm xúc / alias | human (RigSVG) | express | — | 1.92s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express surprised` | express surprised | Cảm xúc / alias | human (RigSVG) | express | — | 1.76s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express angry` | express angry | Cảm xúc / alias | human (RigSVG) | express | — | 1.92s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express thinking` | express thinking | Cảm xúc / alias | human (RigSVG) | express | — | 1.92s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express laughing` | express laughing | Cảm xúc / alias | human (RigSVG) | express | — | 1.92s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express worried` | express worried | Cảm xúc / alias | human (RigSVG) | express | — | 1.92s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express confused` | express confused | Cảm xúc / alias | human (RigSVG) | express | — | 1.92s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express tired` | express tired | Cảm xúc / alias | human (RigSVG) | express | — | 1.92s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express crying` | express crying | Cảm xúc / alias | human (RigSVG) | express | — | 2.32s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express embarrassed` | express embarrassed | Cảm xúc / alias | human (RigSVG) | express | — | 2.12s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `express sleepy` | express sleepy | Cảm xúc / alias | human (RigSVG) | express | — | 3.72s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `speak` | speak | Trò chuyện / action | human (RigSVG) | speak | — | 2.75s / GSAP measured | replace | — | OKhuman OKanthro | OKhuman; OKanthro | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `explain` | explain | Trò chuyện / action | human (RigSVG) | explain | — | 3.15s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `turn` | turn | Khác / action | human (RigSVG) | turn | — | 2s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 4 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `face right → front` | face right → front | Khác / variant | human (RigSVG) | face, nod, face | — | 2.46s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `lookAt` | lookAt | Khác / action | human (RigSVG) | lookAt | — | 1.9s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 4 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `lookAt down → front` | lookAt down → front | Khác / variant | human (RigSVG) | lookAt, idle, lookAt | — | 1.86s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `sit` | sit | Ngồi / đứng dậy / action | human (RigSVG) | sit | stance | 2.35s / GSAP measured | replace | — | OKdog OKshiba | OKdog | PASS timeline+motion (4 state / 4 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `sitDown → standUp` | sitDown → standUp | Ngồi / đứng dậy / variant | human (RigSVG) | sitDown, nod, standUp | stance | 2.66s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `ride → getOff` | ride → getOff | Ngồi / đứng dậy / variant | human (RigSVG) | ride, speak, getOff | — | 3.71s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `march` | march | Đi bộ / vào cảnh / action | human (RigSVG) | march | in place | 1.92s / GSAP measured | replace | — | — | OKanthro | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `stroll` | stroll | Đi bộ / vào cảnh / action | human (RigSVG) | stroll | — | 2.56s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `stepInPlace` | stepInPlace | Đi bộ / vào cảnh / action | human (RigSVG) | stepInPlace | — | 2.03s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `walk` | walk | Đi bộ / vào cảnh / action | human (RigSVG) | walk | in place | 2.43s / GSAP measured | replace | — | OKdog OKrabbit OKcat OKshiba OKorange_cat | OKdog; OKcat; OKrabbit | PASS timeline+motion (4 state / 4 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `walkForward` | walkForward | Đi bộ / vào cảnh / action | human (RigSVG) | walkForward | root X | 2.73s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `walkAway → enter` | walkAway → enter | Đi bộ / vào cảnh / variant | human (RigSVG) | walkAway, enter | root X | 4.79s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `drink` | drink | Đạo cụ / tương tác / action | human (RigSVG) | drink | — | 1.85s / GSAP measured | replace | prop=cup | OKdog OKrabbit OKcat OKshiba OKorange_cat | OKdog; OKcat; OKrabbit | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `payByQR` | payByQR | Đạo cụ / tương tác / action | human (RigSVG) | payByQR | — | 4.1s / GSAP measured | replace | prop=phone; ctx=@qr | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `payByCard` | payByCard | Đạo cụ / tương tác / action | human (RigSVG) | payByCard | — | 4.4s / GSAP measured | replace | prop=card; ctx=@reader | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `giveChange (person)` | giveChange (person) | Đạo cụ / tương tác / alias | human (RigSVG) | giveChange | — | 1.38s hint / not timed | replace | prop=cash; ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `stampCard` | stampCard | Đạo cụ / tương tác / action | human (RigSVG) | stampCard | — | 3.9s / GSAP measured | replace | prop=stampcard | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `stampCard (person)` | stampCard (person) | Đạo cụ / tương tác / alias | human (RigSVG) | stampCard | — | 1.38s hint / not timed | replace | prop=stampcard; ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `pourDrink` | pourDrink | Đạo cụ / tương tác / action | human (RigSVG) | pourDrink | — | 5.7s / GSAP measured | replace | prop=cup | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `wipeCounter` | wipeCounter | Khác / action | human (RigSVG) | wipeCounter | — | 5.15s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `write` | write | Đạo cụ / tương tác / action | human (RigSVG) | write | — | 2.07s / GSAP measured | replace | prop=clipboard | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `hideItem → showItem` | hideItem → showItem | Chỉ / giải thích / variant | human (RigSVG) | hideItem, showItem | — | 0.58s / GSAP measured | replace | prop=cup | — | — | PASS timeline+motion (4 state / 4 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `handOver` | handOver | Đạo cụ / tương tác / action | human (RigSVG) | handOver | — | 1.33s / GSAP measured | replace | prop=cup | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `take` | take | Đạo cụ / tương tác / action | human (RigSVG) | take | — | 1.33s / GSAP measured | replace | prop=cup | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `call (speaking)` | call (speaking) | Trò chuyện / alias | human (RigSVG) | call | — | 3.05s / GSAP measured | replace | prop=phone | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `call (listening)` | call (listening) | Trò chuyện / alias | human (RigSVG) | call | — | 3.05s / GSAP measured | replace | prop=phone | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `phoneUp → explain → phoneDown` | phoneUp → explain → phoneDown | Trò chuyện / variant | human (RigSVG) | phoneUp, explain, phoneDown | — | 4.21s / GSAP measured | replace | prop=phone | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `tapPhone → showPhone` | tapPhone → showPhone | Chỉ / giải thích / variant | human (RigSVG) | tapPhone, showPhone | — | 5.03s / GSAP measured | replace | prop=phone | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `holdSign` | holdSign | Chỉ / giải thích / action | human (RigSVG) | holdSign | — | 3.78s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `holdSign (two lines + colour)` | holdSign (two lines + colour) | Chỉ / giải thích / alias | human (RigSVG) | holdSign | — | 3.78s / GSAP measured | replace | prop=clipboard | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `showSize small` | showSize small | Chỉ / giải thích / alias | human (RigSVG) | showSize | — | 2.3s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `showSize medium` | showSize medium | Chỉ / giải thích / alias | human (RigSVG) | showSize | — | 2.3s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `showSize big` | showSize big | Chỉ / giải thích / alias | human (RigSVG) | showSize | — | 2.3s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `takeSelfie` | takeSelfie | Đạo cụ / tương tác / action | human (RigSVG) | takeSelfie | — | 2.8s / GSAP measured | replace | prop=phone | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `takeSelfie (with a person)` | takeSelfie (with a person) | Đạo cụ / tương tác / alias | human (RigSVG) | takeSelfie | — | 1.38s hint / not timed | replace | prop=phone; ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `takeSelfie (with a pet)` | takeSelfie (with a pet) | Đạo cụ / tương tác / alias | human (RigSVG) | takeSelfie | — | 1.38s hint / not timed | replace | prop=phone; ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `yawnStretch` | yawnStretch | Đứng / nghỉ / action | human (RigSVG) | yawnStretch | — | 3.75s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `notify` | notify | Trò chuyện / action | human (RigSVG) | notify | — | 3s / GSAP measured | replace | prop=phone | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `notify → showPhone` | notify → showPhone | Trò chuyện / variant | human (RigSVG) | notify, showPhone | — | 4.88s / GSAP measured | replace | prop=phone | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `typing` | typing | Đạo cụ / tương tác / action | human (RigSVG) | typing | — | 2.9s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `clap` | clap | Vẫy / chào / action | human (RigSVG) | clap | — | 2.08s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `countFingers` | countFingers | Chỉ / giải thích / action | human (RigSVG) | countFingers | — | 3.3s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `checkWatch` | checkWatch | Lắng nghe / suy nghĩ / action | human (RigSVG) | checkWatch | — | 2.4s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `scratchHead` | scratchHead | Lắng nghe / suy nghĩ / action | human (RigSVG) | scratchHead | — | 1.76s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `headInHands` | headInHands | Lắng nghe / suy nghĩ / action | human (RigSVG) | headInHands | — | 2.35s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `bow` | bow | Vẫy / chào / action | human (RigSVG) | bow | — | 1.8s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 4 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `wai` | wai | Vẫy / chào / action | human (RigSVG) | wai | — | 2.05s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `handshake` | handshake | Khác / action | human (RigSVG) | handshake | — | 1.8s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `ponder` | ponder | Lắng nghe / suy nghĩ / action | human (RigSVG) | ponder | — | 2.7s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `crossArms` | crossArms | Đứng / nghỉ / action | human (RigSVG) | crossArms | — | 2.85s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `handsOnHips` | handsOnHips | Đứng / nghỉ / action | human (RigSVG) | handsOnHips | — | 2.85s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `introduce` | introduce | Trò chuyện / action | human (RigSVG) | introduce | — | 1.95s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `callOut` | callOut | Trò chuyện / action | human (RigSVG) | callOut | — | 2.05s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `relief` | relief | Cảm xúc / action | human (RigSVG) | relief | — | 2.35s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `startle` | startle | Cảm xúc / action | human (RigSVG) | startle | — | 1.45s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `lookAround` | lookAround | Lắng nghe / suy nghĩ / action | human (RigSVG) | lookAround | — | 2.45s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 4 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `hurry` | hurry | Đi bộ / vào cảnh / action | human (RigSVG) | hurry | — | 2.3s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `thumbsDown` | thumbsDown | Khác / action | human (RigSVG) | thumbsDown | — | 1.75s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `stopSign` | stopSign | Khác / action | human (RigSVG) | stopSign | — | 1.95s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `fingerWag` | fingerWag | Chỉ / giải thích / action | human (RigSVG) | fingerWag | — | 1.7s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `beckon` | beckon | Chỉ / giải thích / action | human (RigSVG) | beckon | — | 1.88s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `fingerHeart` | fingerHeart | Chỉ / giải thích / action | human (RigSVG) | fingerHeart | — | 2.25s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `vSign` | vSign | Vẫy / chào / action | human (RigSVG) | vSign | — | 2.15s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `laugh` | laugh | Cảm xúc / action | human (RigSVG) | laugh | — | 2.75s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `wipeTears` | wipeTears | Khác / action | human (RigSVG) | wipeTears | — | 5.55s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `facepalm` | facepalm | Cảm xúc / action | human (RigSVG) | facepalm | — | 2.5s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `shush` | shush | Đứng / nghỉ / action | human (RigSVG) | shush | — | 2s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `okSign` | okSign | Đứng / nghỉ / action | human (RigSVG) | okSign | — | 1.95s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `salute` | salute | Đứng / nghỉ / action | human (RigSVG) | salute | — | 2.05s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `holding a cup: wipeTears` | holding a cup: wipeTears | Đạo cụ / tương tác / variant | human (RigSVG) | wipeTears | — | 5.55s / GSAP measured | replace | prop=cup | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `holding a cup: salute → okSign` | holding a cup: salute → okSign | Vẫy / chào / variant | human (RigSVG) | salute, okSign | — | 4.08s / GSAP measured | replace | prop=cup | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `seated: laugh → shush → facepalm` | seated: laugh → shush → facepalm | Cảm xúc / variant | human (RigSVG) | sitDown, laugh, shush, facepalm, standUp | stance | 8.67s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `stroke (pet)` | stroke (pet) | Khác / alias | human (RigSVG) | stroke | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `listen (pet)` | listen (pet) | Lắng nghe / suy nghĩ / alias | human (RigSVG) | listen | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `wearing mask + gloves + cap: inject (pet)` | wearing mask + gloves + cap: inject (pet) | Khác / variant | human (RigSVG) | inject | — | 1.38s hint / not timed | replace | prop=syringe; ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `wearing mask: explain` | wearing mask: explain | Trò chuyện / variant | human (RigSVG) | explain | — | 2.95s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `inject (pet)` | inject (pet) | Khác / alias | human (RigSVG) | inject | — | 1.38s hint / not timed | replace | prop=syringe; ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `sitDown → carry → explain (pet on the lap)` | sitDown → carry → explain (pet on the lap) | Ngồi / đứng dậy / variant | human (RigSVG) | sitDown, carry, explain | stance | 1.74s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `carry → putDown (pet)` | carry → putDown (pet) | Đạo cụ / tương tác / variant | human (RigSVG) | carry, nod, putDown | — | 1.74s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `examine ears (pet)` | examine ears (pet) | Khác / alias | human (RigSVG) | examine | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `examine teeth (pet)` | examine teeth (pet) | Khác / alias | human (RigSVG) | examine | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `giveTreat (pet)` | giveTreat (pet) | Đạo cụ / tương tác / alias | human (RigSVG) | giveTreat | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `giveTreat pill (pet)` | giveTreat pill (pet) | Đạo cụ / tương tác / alias | human (RigSVG) | giveTreat | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `weigh (pet on a scale)` | weigh (pet on a scale) | Khác / alias | human (RigSVG) | weigh | — | 1.38s hint / not timed | replace | ctx=@pet,@scale | — | — | DISABLED: Cần @pet, @scale trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `takeTemp (pet)` | takeTemp (pet) | Đạo cụ / tương tác / alias | human (RigSVG) | takeTemp | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `givePill (pet)` | givePill (pet) | Đạo cụ / tương tác / alias | human (RigSVG) | givePill | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `clipNails (pet)` | clipNails (pet) | Khác / alias | human (RigSVG) | clipNails | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `eyeDrops (pet)` | eyeDrops (pet) | Khác / alias | human (RigSVG) | eyeDrops | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `cleanEars (pet)` | cleanEars (pet) | Khác / alias | human (RigSVG) | cleanEars | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `scanChip (pet)` | scanChip (pet) | Khác / alias | human (RigSVG) | scanChip | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `offerHand (pet)` | offerHand (pet) | Khác / alias | human (RigSVG) | offerHand | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `carry → offerCheek (pet)` | carry → offerCheek (pet) | Đạo cụ / tương tác / variant | human (RigSVG) | carry, offerCheek, putDown | — | 1.74s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `brush (pet)` | brush (pet) | Khác / alias | human (RigSVG) | brush | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `kneel → stroke → standUp (pet)` | kneel → stroke → standUp (pet) | Ngồi / đứng dậy / variant | human (RigSVG) | kneel, stroke, standUp | stance | 1.74s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `kneel (hold)` | kneel (hold) | Ngồi / đứng dậy / alias | human (RigSVG) | kneel, idle, standUp | stance | 2.71s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 4 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `throwBall` | throwBall | Khác / action | human (RigSVG) | throwBall | — | 2.15s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `leash → nod → unleash (pet)` | leash → nod → unleash (pet) | Đạo cụ / tương tác / variant | human (RigSVG) | leash, nod, unleash | — | 1.74s hint / not timed | replace | prop=leash; ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `bandage (pet)` | bandage (pet) | Khác / alias | human (RigSVG) | bandage, nod | — | 1.56s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `kneel → bandage → standUp (pet)` | kneel → bandage → standUp (pet) | Ngồi / đứng dậy / variant | human (RigSVG) | kneel, bandage, standUp | stance | 1.74s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `putCone (pet)` | putCone (pet) | Khác / alias | human (RigSVG) | putCone, nod | — | 1.56s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `readChart` | readChart | Chỉ / giải thích / action | human (RigSVG) | readChart | — | 7.6s / GSAP measured | replace | prop=clipboard | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `showXray` | showXray | Chỉ / giải thích / action | human (RigSVG) | showXray | — | 2.85s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 4 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `restrain (pet)` | restrain (pet) | Khác / alias | human (RigSVG) | restrain | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `washHands` | washHands | Đạo cụ / tương tác / action | human (RigSVG) | washHands | — | 3.55s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `putOnGloves` | putOnGloves | Đạo cụ / tương tác / action | human (RigSVG) | putOnGloves | — | 6.4s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `putOnGloves → nod → takeOffGloves` | putOnGloves → nod → takeOffGloves | Đạo cụ / tương tác / variant | human (RigSVG) | putOnGloves, nod, takeOffGloves | — | 12.26s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `combo greetCustomer` | combo greetCustomer | Trò chuyện / combo | human (RigSVG) | greetCustomer | — | 6.16s / GSAP measured | replace | — | — | — | PASS timeline+motion (4 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `combo goodNews` | combo goodNews | Khác / combo | human (RigSVG) | goodNews | — | 6.41s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `combo badNews` | combo badNews | Khác / combo | human (RigSVG) | badNews | — | 5.83s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `combo waitingImpatient` | combo waitingImpatient | Vẫy / chào / combo | human (RigSVG) | waitingImpatient | — | 7.46s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `combo fullCheckup (pet)` | combo fullCheckup (pet) | Khác / combo | human (RigSVG) | fullCheckup | — | 1.38s hint / not timed | replace | prop=clipboard; ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `combo vaccinationVisit (pet on a scale)` | combo vaccinationVisit (pet on a scale) | Ngồi / đứng dậy / combo | human (RigSVG) | vaccinationVisit | — | 1.38s hint / not timed | replace | prop=syringe; ctx=@pet,@scale | — | — | DISABLED: Cần @pet, @scale trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `combo groomingSession (pet)` | combo groomingSession (pet) | Khác / combo | human (RigSVG) | groomingSession | — | 1.38s hint / not timed | replace | ctx=@pet | — | — | DISABLED: Cần @pet trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `combo prepForExam` | combo prepForExam | Khác / combo | human (RigSVG) | prepForExam | — | 10.03s / GSAP measured | replace | — | — | — | PASS timeline+motion (5 state / 5 DOM) | `IMPLEMENTED_AND_SUPPORTED` |
| `combo celebrateWithKid (child)` | combo celebrateWithKid (child) | Khác / combo | human (RigSVG) | celebrateWithKid | — | 1.38s hint / not timed | replace | ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `combo farewellOwner (person)` | combo farewellOwner (person) | Khác / combo | human (RigSVG) | farewellOwner | — | 1.38s hint / not timed | replace | prop=bag; ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `highFive (person)` | highFive (person) | Vẫy / chào / alias | human (RigSVG) | highFive | — | 1.38s hint / not timed | replace | ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `highFive (child)` | highFive (child) | Vẫy / chào / alias | human (RigSVG) | highFive | — | 1.38s hint / not timed | replace | ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `hug (person)` | hug (person) | Khác / alias | human (RigSVG) | hug | — | 1.38s hint / not timed | replace | ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `hug (child)` | hug (child) | Khác / alias | human (RigSVG) | hug | — | 1.38s hint / not timed | replace | ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `patShoulder (person)` | patShoulder (person) | Khác / alias | human (RigSVG) | patShoulder | — | 1.38s hint / not timed | replace | ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `whisper (person)` | whisper (person) | Trò chuyện / alias | human (RigSVG) | whisper | — | 1.38s hint / not timed | replace | ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `whisper (child)` | whisper (child) | Trò chuyện / alias | human (RigSVG) | whisper | — | 1.38s hint / not timed | replace | ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |
| `handOverBag (person)` | handOverBag (person) | Đạo cụ / tương tác / alias | human (RigSVG) | handOverBag | — | 1.38s hint / not timed | replace | prop=bag; ctx=@person | — | — | DISABLED: Cần @person trong scene; preview một nhân vật không dựng được ngữ cảnh này. | `UNSUPPORTED_FOR_PROFILE` |

## Classification notes

- `IMPLEMENTED_AND_SUPPORTED`: 114 Scene rows mounted on the human preview and produced both a timeline and measured state/DOM motion. The six Library human actions and all active Builder profile actions are also in this class.
- `UNSUPPORTED_FOR_PROFILE`: 43 Scene rows that require `@person`, `@pet`, `@scale`, or a second actor. The UI disables **Xem trước** with the exact missing context and leaves **+ Shot** enabled; the runtime steps are not replaced with fake motion. No humanoid action was forced onto an anthropomorphic or quadruped rig in this run.
- `IMPLEMENTED_BUT_BROKEN`: zero after repair. Earlier failures (`speak`, `point`, pet `face`, `express`, `hide`, `leanOnLeg`, `tugOfWar`, `pawAtCone`, stale timelines) are documented in `ACTION_RUNTIME_REPAIR_REPORT.md`.
- `MISSING_IMPLEMENTATION` / `INVALID_MAPPING`: zero in the tested paths. Gated rows were not counted as implemented previews merely because metadata exists.

## Evidence

- Library: `capture/library_audit_after.stdout.json`, `capture/library_audit_extra_after.stdout.json`, `capture/library_regression.stdout.json`, `capture/library_after.errors.txt`.
- Builder: `capture/builder_audit_after.stdout.json`, `capture/builder_regression.stdout.json`, `capture/builder_after.errors.txt`.
- Scene: `capture/scene_audit_after.stdout.json`, `capture/scene_audit_after.errors.txt`, `capture/scene_regression.stdout.json`, `capture/scene_ops.stdout.json`, `capture/scene_build_attempt.stdout.json`.
- Screenshots: `screenshots/before/` and `screenshots/after/` (Scene 1440/1366/1920, Library, Builder, Builder dog gating, Scene Expressions).
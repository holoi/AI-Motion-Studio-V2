// rig-thu.js — THÚ BỐN CHÂN (chó, mèo) bằng SVG thuần, điều khiển bằng GSAP (global `gsap`).
//
// Bộ rig riêng, không dùng chung khung xương với `rig-svg.js` (người đứng hai
// chân, thú đi bốn chân) — nhưng giữ ĐÚNG các luật của nó, để studio và template
// dùng hai loại như nhau:
//  • Mọi động tác TRẢ VỀ timeline ở trạng thái paused, không tự chạy.
//  • Mọi động tác KHÉP về tư thế nghỉ (`NGHI`) nên nối liền không giật.
//  • Trạng thái sống trong `rig.s`; `apDung()` đổ trạng thái xuống SVG.
//  • `doiMau()` đổi màu, `datNghi()` về nghỉ, `RigThu.gieo(hat)` cố định ngẫu nhiên.
//
// HÌNH: thân nhìn NGANG (đầu quay sang phải màn hình), mặt quay ra người xem —
// kiểu linh vật quen thuộc, và hợp với đầu nhìn thẳng của các nhân vật người.
//
// CHÂN LÀ IK, không phải góc khớp. Mỗi bàn chân có một ĐIỂM ĐẶT (trên nền, hoặc
// treo theo vai khi nhấc lên); khớp giữa tự giải từ hông/vai tới điểm ấy. Nhờ thế
// hạ mông xuống là chân sau tự gập thành dáng ngồi, hạ ngực là chân trước tự
// khuỵu — không phải viết tay góc cho từng tư thế, và bàn chân không bao giờ lún.
//
// Trạng thái (`rig.s`):
//   x y mo co        vị trí, độ mờ, cỡ            huong   1 = quay phải, −1 = quay trái
//   ngoi 0..1        ngồi                          tho     hơi thở
//   truocX/Y sauX/Y  dời VAI và HÔNG (đơn vị, y dương = xuống) — cúi, vươn, đứng lên
//   cong 0..1        cong lưng (mèo xù lông)       xu 0..1 xù đuôi
//   dau dauX dauY    đầu nghiêng (độ) / dời         taiL taiR  tai: +1 vểnh, −1 cụp
//   matY 0..1 nhắm · nhinX nhinY · dongTu (1 = thường, <1 con ngươi hẹp, >1 giãn)
//   mieng 0..1 · luoi 0..1 thè lưỡi · cuoi
//   lanh 0..1 mắt long lanh (ướt, ngước — buồn, hối lỗi) · nhan 0..1 nhắm tịt hình > < (đau) · nanh 0..1 nhe nanh (gầm gừ)
//   duoi (độ, cộng vào góc đuôi) · duoiCong (cộng vào độ cuộn)
//   Bốn chân — tn/tx = TRƯỚC gần/xa, sn/sx = SAU gần/xa:
//     ..X ..Y   dời bàn chân tới (x dương = về phía đầu) và nhấc lên (y dương = lên)
//     tnNhac txNhac 0..1  chân trước rời đất, treo theo vai;  tnGoc txGoc góc treo
//                         (độ; 0 = thõng xuống, dương = đưa ra trước / lên)

import { MARKS, freshMark, attachMark, drawMark, markTweens, markOff } from './marks.js';
import { attachShade, outlinePoints } from './shading.js';

const KHUNG = { w: 400, h: 330 };
// DÁNG NẰM: hạ vai và hông xuống sát nền — chân tự gập nhờ IK — chân trước duỗi ra trước, chân sau thu vào. `nam` là
// THẾ GIỮ (như `ngoi`): đang nằm thì mọi động tác khép về dáng này chứ không về dáng đứng.
const LIE = { truocY: 48, sauY: 44, tnX: 46, txX: 46, snX: -8, sxX: -8 };
// DÁNG ĐƯỢC BẾ: thân gọn, chân trước GẬP dưới ngực, chân sau thu vào, đầu ngẩng nhìn ra. Dùng dáng nằm dưới sàn (chân
// trước duỗi) thì trong vòng tay con vật như đang trượt ra khỏi tay người bế.
const HELD = { truocY: 30, sauY: 38, tnX: -4, txX: 2, snX: -10, sxX: -10, dauY: -4 };
const DAT = 292;                                   // cao độ mặt nền

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const RAD = Math.PI / 180;
const mem = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const pha = (a, b, k) => a + (b - a) * k;
let ngau = Math.random;
// Trạng thái của dãy đã gieo (null = đang dùng Math.random) — `luuNgau` / `traNgau` chụp và trả lại nó, để một lần
// dựng NHÁP (sequence() dựng thử mỗi động tác) không ăn mất số ngẫu nhiên của lần dựng thật.
let hatHienTai = null;
const gieoHat = (hat) => {
  if (hat === null || hat === undefined) { ngau = Math.random; hatHienTai = null; return; }
  hatHienTai = hat >>> 0;
  ngau = () => { hatHienTai = (hatHienTai + 0x6D2B79F5) >>> 0; let t = hatHienTai; t = Math.imul(t ^ (t >>> 15), t | 1);
                 t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
};
const nhieu = (a, b) => a + ngau() * (b - a);
const chinhSang = (c, k) => {
  const n = parseInt(c.replace('#', ''), 16);
  const v = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((u) => (k < 0 ? u * (1 + k) : u + (255 - u) * k));
  return '#' + v.map((u) => Math.round(clamp(u, 0, 255)).toString(16).padStart(2, '0')).join('');
};

// Màu trong bảng màu phải là mã hex (#rgb hoặc #rrggbb), hoặc null với khoá cho phép tắt
// (vd. `vien`). Tên màu CSS như 'red' KHÔNG dùng được: các màu tối/sáng đi kèm được tính
// bằng số học trên mã hex, tên màu sẽ ra NaN và hỏng hình mà không báo gì.
const HEX_COLOR = /^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/i;
function assertColors(palette, where) {
  const bad = Object.entries(palette).filter(([, v]) => v !== null && !(typeof v === 'string' && HEX_COLOR.test(v)));
  if (bad.length) throw new Error(`[character] ${where}: colours must be hex (#rgb / #rrggbb) — invalid: ${bad.map(([k, v]) => `${k}: ${JSON.stringify(v)}`).join(', ')}`);
}

const NGHI = Object.freeze({
  x: 0, y: 0, mo: 1, co: 1, huong: 1,
  ngoi: 0, nam: 0, tho: 0, truocX: 0, truocY: 0, sauX: 0, sauY: 0, cong: 0, xu: 0,
  dau: 0, dauX: 0, dauY: 0, taiL: 0, taiR: 0,
  matY: 0, nhinX: 0, nhinY: 0, dongTu: 1, mieng: 0, luoi: 0, cuoi: 0.4,
  lanh: 0, nhan: 0, nanh: 0,
  duoi: 0, duoiCong: 0,
  nuoc: 0,                 // 0…1 các giọt nước văng ra quanh thân (`shakeOff`)
  ballMouth: 0,            // 1 = ngậm quả bóng (`fetch`)
  // ĐỢT 40 A — đồ chơi trong mõm (`toy`: 0 không, 1 dây thừng, 2 khúc xương — `carryToy`, `tugOfWar`), đồ chơi đã nhả xuống sàn (`toyF`: loại, `toyFA`: độ hiện,
  // `toyFX`: chỗ), tiếng tru (`howl` 0…1, `howlT` pha sóng), đất bới văng ra sau (`dirtA` 0…1, `dirt` pha — mỗi 1 là một lượt cục đất bay hết quãng).
  toy: 0, toyF: 0, toyFA: 0, toyFX: 0, howl: 0, howlT: 0, dirtA: 0, dirt: 0,
  tnX: 0, tnY: 0, tnNhac: 0, tnGoc: 0, txX: 0, txY: 0, txNhac: 0, txGoc: 0,
  snX: 0, snY: 0, sxX: 0, sxY: 0,
  lan: 0,                  // 0…1 LĂN NGỬA (`rollOver`): thân, chân, đuôi lật úp lên trời, lưng chạm sàn — đầu vẫn ngửa mặt ra người xem
  // ĐỢT 40 B — mèo & thỏ: các kênh mới (đều về 0 khi nghỉ)
  phong: 0,                // 0…1 LÔNG DỰNG (`archBack`): viền lông xù răng cưa quanh lưng, đuôi xù thêm
  nghieng: 0,              // độ NGHIÊNG cả con vật quanh chân (dương = ngửa mũi lên, theo hướng đang quay) — `binky` xoay mình, `flop` ngã nghiêng
  yarn: 0, toyX: 0, toyY: 0, toyR: 0,   // đợt 40 B: `yarn` (không phải `toy` — kênh đồ chơi chó ngậm của đợt 40 A) — cuộn len (`batToy`): hiện 0…1, cách tâm thân (đơn vị khung, + = phía đầu), cao khỏi sàn, góc lăn (độ)
  box: 0, boxX: 0,         // hộp các-tông (`sitInBox`): cỡ 0…1 (>1 là nảy), dời ngang so với tâm khung
  gp: 0,                   // 0…1 bàn chân trước gần vẽ ĐÈ LÊN mặt (`groomFace`): chân đang quệt qua má, tai
  nose: 0, ria: 0, twitch: 0,   // thỏ (`noseTwitch`): mũi giật 0…1, ria hất (độ), độ rõ 0…1 (ria dày lên, mũi to ra)
  flop: 0,                 // THẾ GIỮ (như `nam`): thỏ nằm vật ra, bốn chân duỗi — `standUp` để dậy
  rise: 0,                 // NÂNG CẢ CON VẬT LẪN BÓNG (đơn vị khung, dương = lên) — xa máy hơn trên sàn, không phải nhảy (đợt 35, lượt ba)
  spin: 0, spinA: 0, spinX: 0, spinR: 0,   // VỆT CHẠY VÒNG (đợt 35, lượt ba — `chaseTail`): độ hiện, góc hiện tại (rad), tâm (x khung), bán kính (dấu = hướng)
  sua: 0,                  // 0…1 VẠCH TIẾNG SỦA trước mõm (`bark`, đợt 35, lượt bốn) — tiếng sủa thấy được trên hình
  // ĐỢT 40 C — thú ở phòng khám
  vung: 0,                 // −1…1 cú giật khi vùng vẫy (`struggle`): người đang BẾ đọc nó mỗi lần vẽ để hai tay lắc theo (rig-svg.js, `đợt 40 C`)
  crumb: 0,                // 0…1 VỤN cà rốt rơi từ miệng sau mỗi miếng gặm (`eatCarrot`) — pha rơi; 0 = không có
  liem: 0, liemGoc: 0,     // LIẾM (đợt 35, lượt hai): lưỡi dài thêm tới 120 % và xoay `liemGoc` độ về phía trước (dương) — tới tay / mặt người
  carrot: 0,               // 0…1 củ cà rốt trong miệng (`eatCarrot`) — độ dài còn lại; 0 = không có
  gape: 0,                 // 0…1 HÁ MIỆNG LỚN (đợt 36): hàm dưới hạ hẳn xuống dưới cằm, thấy lưỡi và răng nanh — đọc được ở góc trung
});

/* MẮT LONG LANH (`lanh`): mắt ướt, ngước lên — "mắt cún con" lúc buồn, hối lỗi. Một đốm sáng to thêm ở trên, một vệt
 * sáng dài ở dưới tròng (nước mắt đọng), nằm trong nhóm con ngươi nên đi theo hướng nhìn. `rx` / `ry`: cỡ tròng mắt. */
const lanhMat = (p, b, rx, ry) => `<g id="${p}-lanh${b}" opacity="0"><circle cx="${(rx * 0.3).toFixed(2)}" cy="${(-ry * 0.45).toFixed(2)}" r="${(rx * 0.3).toFixed(2)}" fill="#fff"/>
      <path d="M ${(-rx * 0.62).toFixed(2)} ${(ry * 0.5).toFixed(2)} Q 0 ${(ry * 0.86).toFixed(2)} ${(rx * 0.62).toFixed(2)} ${(ry * 0.5).toFixed(2)}" stroke="#dff4ff" stroke-width="${(rx * 0.22).toFixed(2)}" fill="none" stroke-linecap="round" opacity=".9"/></g>`;
/* NHẮM TỊT (`nhan`): hai nét > < thay cho mắt (mắt thật nhắm hẳn cùng lúc) — nhăn mặt vì đau. Đặt NGOÀI nhóm mắt: nhóm
 * ấy co lại theo `matY`, nét này thì không. */
const nhanMat = (p, b, x, y) => { const g = b === 'L' ? 1 : -1; return `
  <path id="${p}-nhan${b}" opacity="0" transform="translate(${x} ${y})" d="M ${-5 * g} -4 L ${4 * g} 0 L ${-5 * g} 4" stroke="#2a1d1a" stroke-width="2.200" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`; };

/* CỦ CÀ RỐT (`eatCarrot`, đợt 35): nằm trong nhóm ĐẦU, đầu nhọn ở miệng — đi theo đầu khi gặm; `apDung` vẽ lại thân củ theo độ
 * dài còn lại (`carrot`), lá xanh ở đầu to. */
const carrotSVG = (p) => `<g id="${p}-carrot" style="display:none"><path id="${p}-carrotLeaf" stroke="#4caf50" stroke-width="3.400" fill="none" stroke-linecap="round"/>
        <path id="${p}-carrotBody" fill="#f08a24" stroke="#b85c12" stroke-width="1.300" stroke-linejoin="round"/>
        <path id="${p}-carrotRidge" stroke="#c8661a" stroke-width="1.300" fill="none" stroke-linecap="round"/>
        <path id="${p}-carrotCut" stroke="#ffd9a0" stroke-width="2.600" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>
      <g id="${p}-carrotCrumb" style="display:none">${[0, 1, 2, 3, 4].map((n) => `<rect data-crumb="${n}" x="-1.600" y="-1.200" width="3.200" height="2.400" rx="0.800" fill="#f08a24" stroke="#b85c12" stroke-width=".6"/>`).join('')}</g>`;

/* ĐỒ CHƠI (đợt 40 A, `carryToy` / `tugOfWar`): dây thừng thắt nút hai đầu (loại 1) và khúc xương (loại 2), nằm ngang, tâm ở gốc toạ độ, dài 56. Trong mõm
 * (`toyM`) đặt ở nét môi dưới; đầu dây phía +x là chỗ dây kéo của người buộc vào (`toyEnd`). */
const toyShapeSVG = (kind, tag) => kind === 1 ? `
      <g data-toy="1${tag}"><path d="M -24 0 Q 0 3 24 0" stroke="#7a4a1c" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M -24 0 Q 0 3 24 0" stroke="#e0a85a" stroke-width="5" fill="none" stroke-linecap="round"/>
        <path d="M -16 -3.400 l 3.400 6.800 M -8 -3.400 l 3.400 6.800 M 0 -2.800 l 3.400 6.800 M 8 -3.400 l 3.400 6.800 M 16 -3.400 l 3.400 6.800" stroke="#8a5a22" stroke-width="1.400" stroke-linecap="round"/>
        <circle cx="-26" cy="0" r="5" fill="#d6453d" stroke="#7a2520" stroke-width="1.200"/><circle cx="26" cy="0" r="5" fill="#d6453d" stroke="#7a2520" stroke-width="1.200"/></g>` : `
      <g data-toy="2${tag}"><rect x="-22" y="-3.600" width="44" height="7.200" rx="3" fill="#f6ecd0" stroke="#a08a58" stroke-width="1.200"/>
        ${[[-24, -4.600], [-24, 4.600], [24, -4.600], [24, 4.600]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="5" fill="#f6ecd0" stroke="#a08a58" stroke-width="1.200"/>`).join('')}
        <rect x="-21" y="-3" width="42" height="6" rx="3" fill="#f6ecd0"/></g>`;
const toyMouthSVG = (p, nv) => `
      <g id="${p}-toyM" style="display:none" transform="translate(0 ${(nv.mom.y + 6).toFixed(1)})"><g id="${p}-toyMRope" style="display:none">${toyShapeSVG(1, 'M')}</g><g id="${p}-toyMBone" style="display:none">${toyShapeSVG(2, 'M')}</g>
        <circle id="${p}-toyEnd" cx="30" cy="0" r="1" fill="none"/></g>`;

/* ───────────────────────────────────────────────────────────── ĐẦU CHÓ
 * Toạ độ tâm đầu. Tai cụp, mõm sáng, hai đốm mày, lưỡi thè được.
 */
const dauCho = (p, m, nv) => `
  ${['L', 'R'].map((b) => { const g = b === 'L' ? -1 : 1; return nv.ears === 'pointed' ? `
  <g id="${p}-tai${b}"><path d="M ${g * 37} -12 L ${g * 33} -54 L ${g * 6} -31 Z" fill="${m.long}" stroke="${m.long}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M ${g * 31.500} -20 L ${g * 30} -44 L ${g * 14} -30 Z" fill="${m.longSang}"/></g>` : `
  <g id="${p}-tai${b}"><path d="M ${g * 20} -31 Q ${g * 50} -36 ${g * 50} 0 Q ${g * 47} 15 ${g * 36} 8 Q ${g * 30} -10 ${g * 15} -24 Z" fill="${m.longToi}"/></g>`; }).join('')}
  <ellipse rx="40" ry="36" fill="${m.long}"/>
  <path d="M -8 -35 Q 0 -20 -3 -4 Q 0 0 3 -4 Q 0 -20 8 -35 Q 0 -37.500 -8 -35 Z" fill="${m.longSang}"/>
  <ellipse cx="0" cy="15" rx="23" ry="17.500" fill="${m.longSang}"/>
  <ellipse cx="-15.500" cy="-18" rx="4.600" ry="3" fill="${m.longSang}"/><ellipse cx="15.500" cy="-18" rx="4.600" ry="3" fill="${m.longSang}"/>
  <ellipse cx="-25" cy="11" rx="6" ry="3.600" fill="${m.ma}" opacity=".5"/><ellipse cx="25" cy="11" rx="6" ry="3.600" fill="${m.ma}" opacity=".5"/>
  ${['L', 'R'].map((b) => { const g = b === 'L' ? -1 : 1; return `
  <g id="${p}-mat${b}" transform="translate(${g * 16} -4)">
    <ellipse rx="6.400" ry="7.600" fill="${m.mat}"/>
    <g id="${p}-nguoi${b}"><circle cx="-2" cy="-2.800" r="2.300" fill="#fff"/><circle cx="2.200" cy="2.600" r="1.100" fill="#fff" opacity=".8"/>${lanhMat(p, b, 6.4, 7.6)}</g>
  </g>${nhanMat(p, b, g * 16, -4)}`; }).join('')}
  <g id="${p}-mom">
    <path id="${p}-jaw" fill="${m.longSang}"/>
    <path id="${p}-ham" fill="${m.mieng}"/>
    <path id="${p}-luoi" fill="${m.luoi}"/>
    <path id="${p}-luoiNet" stroke="${chinhSang(m.luoi, -0.25)}" stroke-width="1" fill="none" stroke-linecap="round"/>
    <path id="${p}-nanh" fill="#ffffff" stroke="#3a2a2a" stroke-width=".6" stroke-linejoin="round"/>
    <path id="${p}-moi" stroke="${m.mui}" stroke-width="1.800" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <path d="M -6.500 4 Q 0 1.200 6.500 4 Q 5.500 10.500 0 12 Q -5.500 10.500 -6.500 4 Z" fill="${m.mui}"/>
  <ellipse cx="-1.800" cy="5.200" rx="2.200" ry="1.100" fill="#fff" opacity=".45"/>`;

/* ───────────────────────────────────────────────────────────── ĐẦU MÈO
 * Tai nhọn lót hồng, mắt có tròng màu và con ngươi dọc, ria, vằn trán.
 */
const dauMeo = (p, m) => `
  ${['L', 'R'].map((b) => { const g = b === 'L' ? -1 : 1; return `
  <g id="${p}-tai${b}"><path d="M ${g * 33} -12 L ${g * 29} -49 L ${g * 5} -29 Z" fill="${m.long}" stroke="${m.long}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M ${g * 28} -19 L ${g * 26.500} -40 L ${g * 12} -28 Z" fill="${m.taiTrong}"/></g>`; }).join('')}
  <ellipse rx="37" ry="32" fill="${m.long}"/>
  ${m.patch ? `<path d="M -36 -6 Q -38 -28 -14 -31 Q -4 -32 -2 -24 Q -6 -12 -18 -8 Q -28 -2 -36 -6 Z" fill="${m.patch}"/>` : ''}
  <path d="M 0 -31 v 9 M -9 -30 l 2 8 M 9 -30 l -2 8" stroke="${m.dom}" stroke-width="3.200" stroke-linecap="round"/>
  <path d="M -36 -2 l 9 1.500 M -35 7 l 8 -0.500 M 36 -2 l -9 1.500 M 35 7 l -8 -0.500" stroke="${m.dom}" stroke-width="2.600" stroke-linecap="round"/>
  <ellipse cx="0" cy="17" rx="16" ry="12" fill="${m.longSang}"/>
  <ellipse cx="-24" cy="12" rx="5.500" ry="3.200" fill="${m.ma}" opacity=".45"/><ellipse cx="24" cy="12" rx="5.500" ry="3.200" fill="${m.ma}" opacity=".45"/>
  ${['L', 'R'].map((b) => { const g = b === 'L' ? -1 : 1; return `
  <g id="${p}-mat${b}" transform="translate(${g * 15} -2)">
    <ellipse rx="7.800" ry="8.600" fill="${m.mat}" stroke="${m.vienNet}" stroke-width="1.400"/>
    <g id="${p}-nguoi${b}"><ellipse id="${p}-dongTu${b}" rx="2.600" ry="6.800" fill="#17110c"/>
      <circle cx="-2.400" cy="-3.200" r="2" fill="#fff"/>${lanhMat(p, b, 7.8, 8.6)}</g>
  </g>${nhanMat(p, b, g * 15, -2)}`; }).join('')}
  <g id="${p}-mom">
    <path id="${p}-jaw" fill="${m.longSang}"/>
    <path id="${p}-ham" fill="${m.mieng}"/>
    <path id="${p}-luoi" fill="${m.luoi}"/>
    <path id="${p}-luoiNet" stroke="${chinhSang(m.luoi, -0.25)}" stroke-width="0.800" fill="none" stroke-linecap="round"/>
    <path id="${p}-nanh" fill="#ffffff" stroke="#3a2a2a" stroke-width=".6" stroke-linejoin="round"/>
    <path id="${p}-moi" stroke="${m.vienNet}" stroke-width="1.500" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <path d="M -4 9 Q 0 7.500 4 9 Q 2.500 13 0 13.800 Q -2.500 13 -4 9 Z" fill="${m.mui}"/>
  <path d="M -13 14 l -19 -4 M -13 17 l -20 1 M -13 20 l -18 6 M 13 14 l 19 -4 M 13 17 l 20 1 M 13 20 l 18 6"
        stroke="#ffffff" stroke-width="0.900" stroke-linecap="round" opacity=".85"/>`;

/* ───────────────────────────────────────────────────────────── ĐẦU THỎ
 * Hai tai dài dựng đứng (lót hồng), mặt tròn, mắt tròn đen to, mũi hồng nhỏ, hai răng cửa, má phồng.
 */
const dauTho = (p, m) => `
  ${['L', 'R'].map((b) => { const g = b === 'L' ? -1 : 1; return `
  <g id="${p}-tai${b}"><ellipse cx="${g * 13}" cy="-62" rx="10.500" ry="34" fill="${m.long}" transform="rotate(${g * 8} ${g * 13} -30)"/>
    <ellipse cx="${g * 13}" cy="-60" rx="5.500" ry="26" fill="${m.taiTrong}" transform="rotate(${g * 8} ${g * 13} -30)"/></g>`; }).join('')}
  <ellipse rx="36" ry="32" fill="${m.long}"/>
  <ellipse cx="0" cy="14" rx="19" ry="13" fill="${m.longSang}"/>
  <ellipse cx="-22" cy="9" rx="5.500" ry="3.200" fill="${m.ma}" opacity=".5"/><ellipse cx="22" cy="9" rx="5.500" ry="3.200" fill="${m.ma}" opacity=".5"/>
  ${['L', 'R'].map((b) => { const g = b === 'L' ? -1 : 1; return `
  <g id="${p}-mat${b}" transform="translate(${g * 15} -4)">
    <ellipse rx="6.600" ry="7.400" fill="${m.mat}"/>
    <g id="${p}-nguoi${b}"><circle cx="-2" cy="-2.600" r="2.300" fill="#fff"/><circle cx="2" cy="2.400" r="1" fill="#fff" opacity=".8"/>${lanhMat(p, b, 6.6, 7.4)}</g>
  </g>${nhanMat(p, b, g * 15, -4)}`; }).join('')}
  <g id="${p}-mom">
    <path id="${p}-jaw" fill="${m.longSang}"/>
    <path id="${p}-ham" fill="${m.mieng}"/>
    <path id="${p}-luoi" fill="${m.luoi}"/>
    <path id="${p}-luoiNet" stroke="${chinhSang(m.luoi, -0.25)}" stroke-width="0.800" fill="none" stroke-linecap="round"/>
    <path id="${p}-nanh" fill="#ffffff" stroke="#3a2a2a" stroke-width=".6" stroke-linejoin="round"/>
    <path id="${p}-moi" stroke="${m.vienNet}" stroke-width="1.400" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <rect x="-3.800" y="14.500" width="3.500" height="5" rx="1" fill="#ffffff" stroke="${m.vienNet}" stroke-width=".7"/>
  <rect x="0.300" y="14.500" width="3.500" height="5" rx="1" fill="#ffffff" stroke="${m.vienNet}" stroke-width=".7"/>
  <path id="${p}-nose" d="M -3.500 7.500 Q 0 6 3.500 7.500 Q 2 11 0 11.500 Q -2 11 -3.500 7.500 Z" fill="${m.mui}"/>
  <path id="${p}-riaL" d="M -10 12 l -14 -3 M -10 15 l -15 1" stroke="${m.vienNet}" stroke-width=".7" stroke-linecap="round" opacity=".5"/>
  <path id="${p}-riaR" d="M 10 12 l 14 -3 M 10 15 l 15 1" stroke="${m.vienNet}" stroke-width=".7" stroke-linecap="round" opacity=".5"/>`;

/* ─────────────────────────────────────────────────────────────── LOÀI
 * H0 / S0: hông và vai lúc ĐỨNG. chanT / chanS: hai đốt chân trước / sau (a = đốt
 * trên, b = đốt dưới, rong = bề dày, dui = bán kính khối đùi). `mom`: cỡ miệng.
 */
const LOAI = {
  dog: {
    ten: 'Chó — cún vàng', loai: 'dog',
    H0: { x: 150, y: 236 }, S0: { x: 232, y: 232 }, dayThan: 30,
    chanT: { a: 30, b: 31, rong: 17 }, chanS: { a: 31, b: 32, rong: 18, dui: 25 },
    dau: { dx: 26, dy: -50, r: 40 }, mom: { y: 15, co: 1 }, veDau: dauCho, taiTam: [22, -28], taiGoc: 16,
    duoi: { dai: 46, rong: 13, goc: 64, cong: 0.95, dx: -22, dy: -12 },
    nghi: {},
    mau: { long: '#dc9a4c', longToi: '#b87a34', longSang: '#fbead0', ma: '#f2a3a3', mui: '#2a2024', mat: '#2e1c12',
           mieng: '#5a2530', luoi: '#ef8a94', vongCo: '#d6453d', the: '#f1c232', vien: '#1d0d10', vienNet: '#2a1519' },
  },
  cat: {
    ten: 'Mèo — mướp xám', loai: 'cat',
    H0: { x: 154, y: 242 }, S0: { x: 224, y: 240 }, dayThan: 23,
    chanT: { a: 26, b: 27, rong: 12.5 }, chanS: { a: 27, b: 28, rong: 13.5, dui: 19 },
    dau: { dx: 18, dy: -42, r: 36 }, mom: { y: 14.5, co: 0.72 }, veDau: dauMeo, taiTam: [19, -22], taiGoc: 20,
    duoi: { dai: 82, rong: 8.5, goc: 58, cong: -0.55, dx: -17, dy: -8 },
    nghi: { ngoi: 1, cuoi: 0.25 },            // mèo nghỉ ở dáng NGỒI
    mau: { long: '#9ba4af', longToi: '#7c8591', longSang: '#f5f2ed', dom: '#6b7480', taiTrong: '#f0a9b4', ma: '#f2a3a3',
           mui: '#e58b96', mat: '#8cc45a', mieng: '#5a2530', luoi: '#ef8a94', vongCo: '#2f9e8f', the: '#f1c232',
           vien: '#1d0d10', vienNet: '#2a1519' },
  },
};

// GIỐNG khác của cùng một loài: lấy nguyên hình thể rồi đổi vài thứ. `loai` (dog / cat) quyết
// định bộ động tác; khoá của bảng là id giống.
LOAI.shiba = {
  ...LOAI.dog, ten: 'Chó — shiba', ears: 'pointed', taiTam: [22, -24], taiGoc: 14,
  duoi: { ...LOAI.dog.duoi, dai: 50, cong: 1.15 },
  mau: { ...LOAI.dog.mau, long: '#e08a3c', longToi: '#b96a25', longSang: '#fff3e0', vongCo: '#2f6fd0' },
};
LOAI.orange_cat = {
  ...LOAI.cat, ten: 'Mèo — mướp cam',
  mau: { ...LOAI.cat.mau, long: '#eda24a', longToi: '#c9802e', dom: '#c9712a', longSang: '#fff6e8', mat: '#7cb342', vongCo: '#d6453d' },
};
// THỎ: loài riêng — thân tròn, chân sau to (đùi lớn), chân trước ngắn, đuôi bông ngắn; nghỉ ở dáng NGỒI; đi bằng NHẢY
// CÓC (`gait: 'hop'`, xem #buoc).
LOAI.rabbit = {
  ten: 'Thỏ — trắng xám', loai: 'rabbit', gait: 'hop',
  H0: { x: 160, y: 244 }, S0: { x: 222, y: 246 }, dayThan: 27,
  chanT: { a: 19, b: 19, rong: 11 }, chanS: { a: 26, b: 27, rong: 15, dui: 26 },
  dau: { dx: 16, dy: -40, r: 34 }, mom: { y: 13, co: 0.6 }, veDau: dauTho, taiTam: [13, -30], taiGoc: -26,       // âm: tai thỏ dài dựng đứng — "cụp" là XOÈ ra hai bên (tai máy bay), không xoay vào bắt chéo nhau
  duoi: { dai: 9, rong: 19, goc: 40, cong: 0, dx: -20, dy: -6 },
  nghi: { ngoi: 1, cuoi: 0.3 },
  mau: { long: '#d9d6d2', longToi: '#b9b4ae', longSang: '#ffffff', taiTrong: '#f2aab6', ma: '#f2a3a3', mui: '#e58b96', mat: '#2b1d1a',
         mieng: '#5a2530', luoi: '#ef8a94', vongCo: '#2f9e8f', the: '#f1c232', vien: '#1d0d10', vienNet: '#2a1519' },
};
// Các GIỐNG chó / mèo dựng trên hình thể sẵn có: đổi màu, tai, đuôi và (qua `shape`) dáng — corgi chân ngắn mình dài.
LOAI.corgi = {
  ...LOAI.dog, ten: 'Chó — corgi', ears: 'pointed', taiTam: [22, -24], taiGoc: 14, shape: { legLength: 0.62, bodyLength: 1.22 },
  duoi: { ...LOAI.dog.duoi, dai: 22, cong: 0.4 },
  mau: { ...LOAI.dog.mau, long: '#e3974a', longToi: '#bf7631', longSang: '#fffaf2', vongCo: '#d6453d' },
};
LOAI.poodle = {
  ...LOAI.dog, ten: 'Chó — poodle', shape: { headSize: 1.06, legLength: 1.08, bodyThickness: 0.92 },
  duoi: { ...LOAI.dog.duoi, dai: 40, cong: 1.5, rong: 15 },
  mau: { ...LOAI.dog.mau, long: '#e8c39a', longToi: '#c99f74', longSang: '#f7e6d2', vongCo: '#8a5ad6' },
};
LOAI.husky = {
  ...LOAI.dog, ten: 'Chó — husky', ears: 'pointed', taiTam: [22, -24], taiGoc: 14, shape: { legLength: 1.08 },
  duoi: { ...LOAI.dog.duoi, dai: 52, cong: 1.0 },
  mau: { ...LOAI.dog.mau, long: '#7d8895', longToi: '#5f6975', longSang: '#f6f7f8', mat: '#3d8fd6', vongCo: '#d6453d' },
};
LOAI.black_dog = {
  ...LOAI.dog, ten: 'Chó — mực',
  mau: { ...LOAI.dog.mau, long: '#2f2b2b', longToi: '#1d1a1a', longSang: '#5b5352', ma: '#c98a8a', mat: '#1a1210', vongCo: '#f1c232' },
};
LOAI.white_cat = {
  ...LOAI.cat, ten: 'Mèo — trắng',
  mau: { ...LOAI.cat.mau, long: '#f4f1ec', longToi: '#d9d4cc', dom: '#f4f1ec', longSang: '#ffffff', mat: '#5aa9e6', vongCo: '#d6453d' },
};
LOAI.calico = {
  ...LOAI.cat, ten: 'Mèo — tam thể',
  // Tam thể: nền trắng, vằn cam, chân xa và đuôi sẫm như mảng lông đen.
  mau: { ...LOAI.cat.mau, long: '#f7f3ec', longToi: '#d9d2c6', dom: '#e08a3c', patch: '#3a3234', longSang: '#ffffff', mat: '#c9a227', vongCo: '#2f9e8f' },
};
LOAI.black_cat = {
  ...LOAI.cat, ten: 'Mèo — mun',
  // Mèo một màu: vằn trùng màu lông nên không hiện; mõm và bàn chân chỉ sáng hơn một nấc.
  mau: { ...LOAI.cat.mau, long: '#2f2d35', longToi: '#211f26', dom: '#2f2d35', longSang: '#4b4853', taiTrong: '#6b5560',
         mui: '#4a3f47', mat: '#f1c232', vongCo: '#8a5ad6' },
};

/* ───────────────────────────────────────────────────────── HÌNH DÁNG chỉnh được
 * Bảy núm, đều là hệ số so với hình thể gốc của giống (1 = như gốc), riêng `tailCurl` là
 * lượng CỘNG vào độ cuộn đuôi. Khoảng hợp lệ để `setShape` kẹp lại.
 */
const SHAPE_RANGE = {
  headSize: [0.7, 1.4], bodyLength: [0.7, 1.5], bodyThickness: [0.7, 1.4], legLength: [0.6, 1.5],
  tailLength: [0.3, 1.8], tailCurl: [-1, 1], earSize: [0.6, 1.6],
};
const DEFAULT_SHAPE = Object.freeze({ headSize: 1, bodyLength: 1, bodyThickness: 1, legLength: 1, tailLength: 1, tailCurl: 0, earSize: 1 });

// Hình thể của một giống sau khi áp các núm hình dáng.
function shapedSpecies(base, shape) {
  const half = (base.S0.x - base.H0.x) / 2, mid = (base.S0.x + base.H0.x) / 2;
  const leg = (c) => ({ ...c, a: c.a * shape.legLength, b: c.b * shape.legLength, rong: c.rong * (0.5 + 0.5 * shape.bodyThickness),
                        ...(c.dui ? { dui: c.dui * shape.bodyThickness } : {}) });
  // Hông và vai cao lên theo chân; vai–hông dãn ra theo chiều dài thân, quanh điểm giữa.
  const lift = (y) => DAT - (DAT - y) * (0.35 + 0.65 * shape.legLength) - base.dayThan * (shape.bodyThickness - 1) * 0.5;
  return {
    ...base,
    H0: { x: mid - half * shape.bodyLength, y: lift(base.H0.y) },
    S0: { x: mid + half * shape.bodyLength, y: lift(base.S0.y) },
    dayThan: base.dayThan * shape.bodyThickness,
    chanT: leg(base.chanT), chanS: leg(base.chanS),
    // Đầu to ra thì tâm đầu nhích lên và ra trước một nửa chừng ấy, để cằm vẫn tựa trên cổ.
    dau: { ...base.dau, dx: base.dau.dx * (0.5 + 0.5 * shape.headSize), dy: base.dau.dy * (0.45 + 0.55 * shape.headSize) - base.dayThan * (shape.bodyThickness - 1) * 0.3 },
    duoi: { ...base.duoi, dai: base.duoi.dai * shape.tailLength, cong: base.duoi.cong + shape.tailCurl * 0.6 },
    headScale: shape.headSize, earScale: shape.earSize,
  };
}

// Giải khớp giữa của một chân hai đốt: gốc R, bàn chân T, hai đốt a và b.
// `raTruoc` = khớp gập về phía ĐẦU (gối chân sau), ngược lại là về phía đuôi (khuỷu chân trước).
function khop(R, T, a, b, raTruoc) {
  let dx = T.x - R.x, dy = T.y - R.y, d = Math.hypot(dx, dy) || 1e-6;
  const dMax = a + b - 0.5, dMin = Math.abs(a - b) + 0.5;
  if (d > dMax || d < dMin) {                       // với không tới thì kéo bàn chân về trong tầm
    const k = clamp(d, dMin, dMax) / d;
    dx *= k; dy *= k; d *= k; T = { x: R.x + dx, y: R.y + dy };
  }
  const goc = Math.atan2(dy, dx), A = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1));
  const j1 = { x: R.x + a * Math.cos(goc + A), y: R.y + a * Math.sin(goc + A) };
  const j2 = { x: R.x + a * Math.cos(goc - A), y: R.y + a * Math.sin(goc - A) };
  let J = (j1.x > j2.x) === raTruoc ? j1 : j2;
  // Khớp không được chui xuống dưới nền (ngực ép sát đất thì khuỷu chân trước dễ lọt xuống).
  if (J.y > DAT - 4) J = j1.y < j2.y ? j1 : j2;
  return { J, T };
}

// Động tác TRIỆU CHỨNG và chăm sóc, chung cho chó và mèo (nội dung thú y: ngứa, khập khiễng, sợ hãi, biếng ăn, ho…).
const SYMPTOMS = ['scratchItch', 'limp', 'tremble', 'eat', 'drink', 'cough', 'openMouth', 'shakeOff', 'sneeze', 'pant', 'yawn', 'rub', 'fetch', 'greet', 'play', 'chew'];
// Phụ kiện đeo (`wear`): loa chống liếm sau mổ, băng ở chân trước phía người xem.
const WEARABLES = ['cone', 'bandage'];

export class RigThu {
  static KHUNG = KHUNG;
  static NGHI = NGHI;
  static LOAI = LOAI;
  static DONG_TAC = {
    dog: ['idle', 'wagTail', 'bark', 'sit', 'tiltHead', 'jump', 'beg', 'givePaw', 'sniff', 'unwell', 'walk', 'enter', 'exit', ...SYMPTOMS, 'express', 'rollOver', 'chaseTail', 'lick', 'hide',
          'playBow', 'howl', 'dig', 'carryToy', 'leanOnLeg', 'tugOfWar'],      // đợt 40 A
    cat: ['idle', 'meow', 'purr', 'lickPaw', 'stretch', 'hiss', 'tailSwish', 'tiltHead', 'pounce', 'unwell', 'walk', 'enter', 'exit', ...SYMPTOMS, 'express', 'rollOver', 'knead', 'lick', 'hide'],
    rabbit: ['idle', 'hop', 'thump', 'tiltHead', 'unwell', 'walk', 'enter', 'exit', ...SYMPTOMS.filter((name) => name !== 'fetch' && name !== 'greet'), 'express', 'hide', 'eatCarrot'],
  };
  static {
    // đợt 40 B: mèo — rửa mặt, nằm ổ bánh mì, chớp mắt chậm, vờn đồ chơi, cong lưng, chui hộp; thỏ — nhảy vui, nằm vật, đứng hai chân, giật mũi
    RigThu.DONG_TAC.cat.push('groomFace', 'loaf', 'slowBlink', 'batToy', 'archBack', 'sitInBox');
    RigThu.DONG_TAC.rabbit.push('binky', 'flop', 'periscope', 'noseTwitch');      // `flop` là thế giữ (như lieDown) nhưng chỉ của thỏ nên nằm trong danh sách thỏ, không trong STANCE chung
  }
  static gieo(hat) { gieoHat(hat); }
  static luuNgau() { return hatHienTai; }
  static traNgau(state) { if (state !== null && hatHienTai !== null) hatHienTai = state; }
  static #dem = 0;
  /** Tên màu công khai → khoá màu nội bộ. `index.js` gán bảng này lúc nạp thư viện. */
  static COLOR_ALIASES = {};
  static #withAliases(palette) {
    const m = { ...palette };
    for (const [alias, key] of Object.entries(RigThu.COLOR_ALIASES)) if (key in m && !(alias in m)) m[alias] = m[key];
    return m;
  }

  constructor(host, loai = 'dog') {
    const nv = typeof loai === 'string' ? LOAI[loai] : loai;
    if (!nv) throw new Error(`[character] no species "${loai}" (available: ${Object.keys(LOAI).join(', ')})`);
    this.host = host;
    this.base = nv;                               // hình thể gốc của giống — setShape tính lại từ đây
    this.shape = { ...DEFAULT_SHAPE, ...(nv.shape || {}) };          // giống có dáng riêng (corgi chân ngắn) — `setShape` chỉnh tiếp từ đó
    this.nv = shapedSpecies(nv, this.shape);
    this.mauKhai = { ...nv.mau };
    this.mau = this.nv.mau = RigThu.#withAliases(this.mauKhai);
    this.DONG_TAC = RigThu.DONG_TAC[nv.loai];
    this.NGHI = Object.freeze({ ...NGHI, ...(nv.nghi || {}) });
    this.id = `thu${++RigThu.#dem}`;
    this.wearing = new Set();
    this.careBy = new Set();                      // rig người đang đeo băng / loa cho nó (đợt 35, xem careLevel)
    this.s = this.#theoDoi({ ...this.NGHI });
    this.m = freshMark();                 // dấu cảm xúc trên đầu (marks.js) — ngoài `s`: động tác khác không xoá nó
    this.#dungLai();
  }

  // `rig.s` là một Proxy: hễ có ai GHI vào trạng thái thì hẹn vẽ lại ở cuối lượt chạy
  // hiện tại (microtask). Timeline vẫn gọi `apDung` qua `onUpdate` như cũ — lớp này để
  // phòng trường hợp bộ dựng video tua bằng `seek()`, vốn TẮT mọi callback của GSAP:
  // không có nó thì trạng thái đổi mà hình đứng yên. Vẽ lại hai lần trong một lượt
  // không sao, `apDung` chỉ là hàm của trạng thái.
  #choVe = false;
  #legNear = null;
  #dongBo = false;                 // đợt 40 C: đang vẽ lại người bế (chặn đệ quy)
  #vungCu = 0;                     // đợt 40 C: `vung` ở lần vẽ trước
  #theoDoi(o) {
    return new Proxy(o, { set: (dich, k, v) => {
      dich[k] = v;
      if (!this.#choVe && this.el) { this.#choVe = true; queueMicrotask(() => { this.#choVe = false; this.apDung(); }); }
      return true;
    } });
  }

  /* ------------------------------------------------------------------ SVG */

  #dungLai() {
    const khung = this.svg && this.svg.getAttribute('viewBox');
    this.host.innerHTML = this.#dungSVG();
    this.svg = this.host.querySelector('svg');
    if (khung) this.svg.setAttribute('viewBox', khung);
    // Thuộc tính của SVG khi nó ở NHÀ (trong host của chính nó) — người bế (`carry`) trả con vật về đúng như thế.
    this.homeAttrs = ['x', 'y', 'width', 'height'].map((name) => [name, this.svg.getAttribute(name)]);
    // Nối chuỗi, KHÔNG dùng template literal trong querySelector: bộ lint của HyperFrames
    // (và bộ đóng gói HTML của nó) từ chối selector có biến nội suy.
    const q = (n) => this.svg.querySelector('#' + this.id + '-' + n);
    this.el = Object.fromEntries(['goc', 'bong', 'chanXa', 'chanGan', 'duoi', 'duoiDau', 'than', 'thanE', 'mong', 'nguc', 'gu', 'bung', 'ucSang', 'van', 'co', 'vong', 'the',
      'dau', 'taiL', 'taiR', 'matL', 'matR', 'nguoiL', 'nguoiR', 'dongTuL', 'dongTuR', 'ham', 'luoi', 'luoiNet', 'moi', 'nanh', 'lanhL', 'lanhR', 'nhanL', 'nhanR',
      'duiN', 'duiX', 'nuoc', 'ballM', 'cone', 'bang', 'bangP', 'bangNet', 'lan', 'carrot', 'carrotBody', 'carrotRidge', 'carrotLeaf', 'trail', 'sua', 'jaw', 'toyM', 'toyMRope', 'toyMBone', 'toyEnd', 'howlG', 'dirtG', 'toyFG', ...['tn', 'tx', 'sn', 'sx'].flatMap((k) => [k, k + 'Ban'])].map((n) => [n, q(n)]));
    // Dấu cảm xúc: góc trên, PHÍA SAU đầu (về phía gáy), trên chóp tai. Đợt 36: phía trước (về phía mõm) là phía người đối diện con vật —
    // trái tim nổi đè lên miệng bác sĩ đứng sát bàn khám (Gemini, a.mp4 00:35).
    // ĐỢT 40 B: phần tử của cuộn len, hộp, bàn chân vẽ đè lên mặt, mũi và ria thỏ
    Object.assign(this.el, Object.fromEntries(['toy', 'toyBall', 'boxB', 'boxF', 'gPaw', 'gArm', 'gBan', 'nose', 'riaL', 'riaR', 'phong'].map((n) => [n, q(n)])));
    this.markEl = attachMark(this.el.dau, [this.nv.loai === 'rabbit' ? -30 : -26, this.nv.loai === 'rabbit' ? -78 : -66], 1.25);
    this.shadeEl = attachShade(this.svg, this.el.goc);      // đổ bóng trên thân theo hướng sáng (shading.js; bối cảnh 3D đặt)
    this.apDung();
  }

  #dungSVG() {
    const p = this.id, m = this.mau, nv = this.nv, V = ` filter="url(#${p}-vien)"`;
    const chan = (k, mau, c) => `<path id="${p}-${k}" stroke="${mau}" stroke-width="${c.rong}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
        <ellipse id="${p}-${k}Ban" rx="${(c.rong * 0.68).toFixed(1)}" ry="${(c.rong * 0.44).toFixed(1)}" fill="${m.longSang}"/>`;
    return `
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${KHUNG.w} ${KHUNG.h}" width="100%" height="100%" style="display:block;overflow:visible">
  <defs>
    <!-- Vùng lọc tính theo TOẠ ĐỘ KHUNG, không theo hộp bao của phần tử: cái đuôi dựng thẳng
         đứng có hộp bao rộng 0, mà 160% của 0 vẫn là 0 — bộ lọc xén sạch, đuôi còn một sợi chỉ. -->
    <filter id="${p}-vien" filterUnits="userSpaceOnUse" x="-400" y="-300" width="1200" height="900">
      <feMorphology in="SourceAlpha" operator="dilate" radius="1.3" result="d"/>
      <feFlood flood-color="${m.vien}" result="c"/><feComposite in="c" in2="d" operator="in" result="o"/>
      <feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>
  <g id="${p}-trail" style="display:none">${Array.from({ length: 16 }, (_, n) => `<ellipse rx="7" ry="3.2" fill="#ffffff" stroke="#b9ad9c" stroke-width="1"/>`).join('')}</g>
  <!-- ĐỢT 40 B: hộp các-tông (sitInBox) — mặt trong phía sau vẽ TRƯỚC con vật, mặt trước vẽ SAU (che thân, chỉ đầu và tai thò ra) -->
  <g id="${p}-boxB" style="display:none"><path d="M -58 -80 L 58 -80 L 62 -22 L -62 -22 Z" fill="#9a6c38" stroke="#6e4a22" stroke-width="2" stroke-linejoin="round"/></g>
  <g id="${p}-goc">
    <ellipse id="${p}-bong" cy="${DAT + 1}" ry="7" fill="#000" opacity=".26"/>
    <!-- NHÓM LẬT (lăn ngửa, kênh lan): thân, bốn chân, đuôi — lật dọc quanh sống lưng; đầu, vòng cổ ở ngoài, vẫn ngửa mặt lên. -->
    <!-- ĐỢT 40 A: hố đào và cục đất văng ra sau (dig) — vẽ SAU bóng, TRƯỚC thân: cục đất lọt giữa hai chân sau, dưới bụng. -->
    <g id="${p}-dirtG" style="display:none"><ellipse data-hole="1" rx="30" ry="6" fill="#5a3d22" stroke="#3e2914" stroke-width="1.400"/>${Array.from({ length: 8 }, (_, n) => `<g data-clod="${n}"><circle r="${(5.2 + (n % 3) * 1.6).toFixed(1)}" fill="${n % 2 ? '#8a5e34' : '#6f4a28'}" stroke="#3e2914" stroke-width="1.200"/></g>`).join('')}</g>
    <g id="${p}-lan">
    <g id="${p}-chanXa"${V}>
      <circle id="${p}-duiX" r="${nv.chanS.dui * 0.9}" fill="${m.longToi}"/>
      ${chan('sx', m.longToi, nv.chanS)}${chan('tx', m.longToi, nv.chanT)}
    </g>
    <g${V}><path id="${p}-duoi" stroke="${m.long}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
      <path id="${p}-duoiDau" stroke="${nv.loai === 'cat' ? m.dom : m.longSang}" fill="none" stroke-linecap="round"/></g>
    <g id="${p}-than"${V}>
      <path id="${p}-phong" fill="${m.long}" stroke="${m.long}" stroke-width="1.500" stroke-linejoin="round" style="display:none"/>
      <circle id="${p}-mong" r="${nv.dayThan + 1}" fill="${m.long}"/>
      <circle id="${p}-gu" r="${nv.dayThan * 0.92}" fill="${m.long}"/>
      <ellipse id="${p}-thanE" fill="${m.long}"/>
      <!-- cổ nằm CHUNG nhóm với thân: để riêng thì bộ lọc viền kẻ một vòng tròn ngang ngực -->
      <path id="${p}-co" stroke="${m.long}" stroke-width="${nv.dayThan * 1.25}" fill="none" stroke-linecap="round"/>
      <circle id="${p}-nguc" r="${nv.dayThan}" fill="${m.long}"/>
      <ellipse id="${p}-bung" fill="${m.longSang}"/>
      <circle id="${p}-ucSang" r="${nv.dayThan * 0.6}" fill="${m.longSang}"/>
      <g id="${p}-van">${nv.loai === 'cat'
        ? (m.patch ? `<ellipse cx="-14" cy="${(-nv.dayThan * 0.35).toFixed(1)}" rx="15" ry="${(nv.dayThan * 0.55).toFixed(1)}" fill="${m.patch}"/><ellipse cx="16" cy="${(-nv.dayThan * 0.5).toFixed(1)}" rx="9" ry="${(nv.dayThan * 0.4).toFixed(1)}" fill="${m.dom}"/>` : '')
          + [-17, -2, 13].map((x) => `<path d="M ${x} ${-nv.dayThan + 1} q 4 7 1 14" stroke="${m.dom}" stroke-width="3.400" fill="none" stroke-linecap="round"/>`).join('') : ''}</g>
    </g>
    <g id="${p}-chanGan"${V}>
      <circle id="${p}-duiN" r="${nv.chanS.dui}" fill="${m.long}"/>
      ${chan('sn', m.long, nv.chanS)}${chan('tn', m.long, nv.chanT)}
      <!-- BĂNG CHÂN (wear('bandage')): băng thú y màu XANH NHẠT quấn ống chân trước phía người xem, hai vạch quấn trắng —
           băng trắng thì lẫn vào bàn chân trắng của mèo (Gemini, đợt 5). -->
      <g id="${p}-bang" style="display:none"><path id="${p}-bangP" stroke="#7cc4e6" stroke-width="${(nv.chanT.rong + 3).toFixed(1)}" fill="none" stroke-linecap="round"/>
        <path id="${p}-bangNet" stroke="#ffffff" stroke-width="1.6" fill="none" stroke-linecap="round"/></g>
    </g>
    </g>
    <!-- ĐỢT 40 B: cuộn len (batToy), nằm TRÊN sàn trước chân trước; vị trí do apDung đặt -->
    <g id="${p}-toy" style="display:none"><g id="${p}-toyBall"><path d="M -10 5 Q -24 14 -40 8" stroke="#d94a6c" stroke-width="2.200" fill="none" stroke-linecap="round"/>
      <circle r="11.500" fill="#ec6a8a" stroke="#a82a4c" stroke-width="1.600"/>
      <path d="M -9 -4 Q 0 -9 9 -2 M -10 2 Q 0 -4 10 4 M -6 8 Q 2 3 8 9" stroke="#a82a4c" stroke-width="1.400" fill="none" stroke-linecap="round"/>
      <ellipse cx="-3.500" cy="-5" rx="3" ry="2" fill="#fff" opacity=".55"/></g></g>
    <g${V}>
      <path id="${p}-vong" stroke="${m.vongCo}" stroke-width="6" fill="none" stroke-linecap="round"/>
      <circle id="${p}-the" r="4.200" fill="${m.the}" stroke="${m.vienNet}" stroke-width="0.900"/>
    </g>
    <g id="${p}-nuoc" style="display:none">${[0, 1, 2, 3, 4, 5, 6, 7].map((n) => `<path data-drop="${n}" d="M 0 -10 Q 6.5 0 0 6.5 Q -6.5 0 0 -10 Z" fill="#7cc8f0" stroke="#3a8cc4" stroke-width="1.2"/>`).join('')}</g>
    <g id="${p}-dau"${V}>
      <!-- LOA CHỐNG LIẾM (wear('cone')): nhìn thẳng vào mặt, cái loa là một vành trong mờ bao quanh đầu, vẽ SAU đầu. -->
      <g id="${p}-cone" style="display:none"><ellipse rx="70" ry="63" fill="#e6f3fa" fill-opacity=".78" stroke="#8fb8cf" stroke-width="3"/>
        <ellipse rx="50" ry="45" fill="none" stroke="#8fb8cf" stroke-width="1.6" opacity=".55"/>
        <path d="M -70 0 Q -66 -30 -40 -50 M 66 22 Q 58 44 36 56" stroke="#ffffff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/></g>
      ${nv.veDau(p, m, nv)}
      <g id="${p}-ballM" style="display:none" transform="translate(0 ${(nv.mom.y + 7).toFixed(1)})"><circle r="10" fill="#d6e84a" stroke="#7d8a1c" stroke-width="1.4"/>
        <path d="M -9 -3 Q 0 4 9 -3 M -9 4 Q 0 -3 9 4" stroke="#ffffff" stroke-width="1.6" fill="none" opacity=".9"/></g>
      ${carrotSVG(p)}
      <g id="${p}-sua" style="display:none">${[12, 20, 28].map((r) => `<path d="M ${(16 + r * Math.cos(-0.7)).toFixed(1)} ${(nv.mom.y + r * Math.sin(-0.7)).toFixed(1)} A ${r} ${r} 0 0 1 ${(16 + r * Math.cos(0.7)).toFixed(1)} ${(nv.mom.y + r * Math.sin(0.7)).toFixed(1)}" stroke="#ffffff" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M ${(16 + r * Math.cos(-0.7)).toFixed(1)} ${(nv.mom.y + r * Math.sin(-0.7)).toFixed(1)} A ${r} ${r} 0 0 1 ${(16 + r * Math.cos(0.7)).toFixed(1)} ${(nv.mom.y + r * Math.sin(0.7)).toFixed(1)}" stroke="#e53935" stroke-width="3.400" fill="none" stroke-linecap="round"/>`).join('')}</g>
      ${toyMouthSVG(p, nv)}
      <g id="${p}-howlG" style="display:none">${[0, 1, 2].map(() => `<path fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><path fill="none" stroke="#e53935" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round"/>`).join('')}</g></g>
    <!-- ĐỢT 40 A: đồ chơi đã nhả xuống sàn (carryToy) — ở hệ của cả con vật, sau đầu. -->
    <g id="${p}-toyFG" style="display:none">${toyShapeSVG(1, 'F')}${toyShapeSVG(2, 'F')}</g>
  </g>
    <g id="${p}-gPaw" style="display:none" filter="url(#${p}-vien)"><path id="${p}-gArm" stroke="${m.long}" stroke-width="${nv.chanT.rong}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
      <ellipse id="${p}-gBan" rx="${(nv.chanT.rong * 0.74).toFixed(1)}" ry="${(nv.chanT.rong * 0.52).toFixed(1)}" fill="${m.longSang}"/></g>
  </g>
  <g id="${p}-boxF" style="display:none"><path d="M -62 -66 L -90 -50 L -84 -38 L -62 -52 Z M 62 -66 L 90 -50 L 84 -38 L 62 -52 Z" fill="#d9ad6c" stroke="#8a6330" stroke-width="2" stroke-linejoin="round"/>
    <path d="M -62 -66 L 62 -66 L 66 6 L -66 6 Z" fill="#c99a5b" stroke="#8a6330" stroke-width="2.400" stroke-linejoin="round"/>
    <path d="M -62 -66 L 62 -66 L 62 -58 L -62 -58 Z" fill="#dcb274"/>
    <path d="M -9 -66 L 9 -66 L 9 -26 L -9 -26 Z" fill="#efdfc0" opacity=".85"/>
    <path d="M -46 -30 h 22 M -46 -22 h 14 M 28 -22 h 20" stroke="#8a6330" stroke-width="2" stroke-linecap="round" opacity=".55"/></g>
</svg>`;
  }

  /** viewBox cắt sát mặt — cho nút "Cận mặt" của studio. */
  khungMat(nua = 70) {
    const { S } = this.#khung(), d = this.nv.dau, k = this.s.huong < 0 ? -1 : 1;
    const cx = 200 + (S.x + d.dx - 200) * k, cy = S.y + d.dy;
    return `${cx - nua} ${cy - nua + 2} ${nua * 2} ${nua * 2}`;
  }

  // Hông H và vai S theo trạng thái. Ngồi: mông hạ xuống chạm nền và dịch tới, vai lùi nhẹ.
  // Trạng thái để VẼ. Con vật đang được BẾ (SVG của nó nằm lồng trong SVG một người — xem `carry` của rig người) thì
  // vẽ ở dáng nằm cuộn trong tay, CỘNG THÊM vào trạng thái của chính nó: timeline riêng của con vật (gừ gừ, vẫy đuôi)
  // vẫn chạy, chỉ thân và chân được đặt nằm, không đứng / ngồi trên không trung.
  #view() {
    if (!(this.svg && this.svg.ownerSVGElement)) return this.#careView(this.s);       // đợt 38 A: cộng phần người đang giữ nó làm
    const s = this.s;
    // Khoá nào có trong HELD thì lấy dáng bế; riêng đầu (dauY) CỘNG thêm để con vật vẫn gật / nghiêng đầu được.
    // `heldBlend` (đợt 35, lượt bốn): người bế đặt theo độ nhấc lên — dáng đứng chuyển DẦN sang dáng cuộn trong tay, không bật một khung.
    const k = typeof this.heldBlend === 'number' ? clamp(this.heldBlend, 0, 1) : 1;
    return new Proxy(s, { get: (o, key) => (key === 'ngoi' ? o.ngoi * (1 - k) : key === 'dauY' ? o[key] + HELD.dauY * k : key in HELD ? pha(o[key], HELD[key], k) : o[key]) });
  }

  #khung() {
    const s = this.#view(), nv = this.nv, ng = mem(s.ngoi);
    const H = { x: nv.H0.x + 22 * ng + s.sauX, y: pha(nv.H0.y, DAT - nv.dayThan + 3, ng) + s.sauY };
    // Ngồi thì VAI NHẤC LÊN cho hai chân trước gần duỗi thẳng (96% chiều dài chân): để vai
    // ở cao độ lúc đứng thì chân trước khuỵu gập, nhìn ra con vật đang giơ tay chứ không ngồi.
    const T = nv.chanT, vaiNgoi = Math.min(nv.S0.y, DAT - T.rong * 0.36 - 4 - 0.96 * (T.a + T.b));
    const S = { x: nv.S0.x - 9 * ng + s.truocX, y: pha(nv.S0.y, vaiNgoi, ng) + s.truocY };
    return { H, S, ng };
  }

  /* ------------------------------------------------------ đổ trạng thái */

  apDung() {
    const s = this.#view(), e = this.el, nv = this.nv, { H, S, ng } = this.#khung();
    const held = !!(this.svg && this.svg.ownerSVGElement);       // (đợt 38 A: `#view` còn trả Proxy khi người giữ con vật làm — bế là khi SVG nằm trong SVG người)
    const fx = (v) => v.toFixed(2);
    // Cả con lật theo `huong` quanh trục giữa khung; co dãn quanh điểm chạm đất.
    // Giữa chừng cú lật KHÔNG ép con vật dẹt về 0: bề ngang chỉ co tới 30% rồi đổi bên. Co về 0 thì có một khung hình
    // con vật là một vạch dọc mảnh như sợi chỉ.
    const flip = (s.huong < 0 ? -1 : 1) * (RigThu.FLIP_MIN + (1 - RigThu.FLIP_MIN) * Math.min(1, Math.abs(s.huong)));
    // ĐANG ĐƯỢC BẾ (hình nằm trong tay người khác, không trong host của nó): bỏ phần dời của chính nó — người bế đặt cả khung
    // SVG vào tay. Để phần dời lại thì vị trí trong tay phụ thuộc thứ tự cập nhật: tua nhảy tới giữa cảnh, người bế đặt con mèo
    // theo `s.x` cũ của nó, rồi con mèo mới dời hình đi — nó lệch hẳn khỏi tay (đợt 29, b1 lúc 11,4 s).
    const away = this.isCarried();
    e.goc.setAttribute('transform', `translate(${fx(away ? 0 : s.x + this.dropX())} ${fx(away ? 0 : s.y - (s.rise || 0))}) translate(200 ${DAT}) scale(${fx(s.co * flip)} ${fx(s.co)})${s.nghieng ? ` rotate(${fx(-s.nghieng)})` : ''} translate(-200 ${-DAT})`);
    e.goc.setAttribute('opacity', s.mo);
    const cao = clamp(-s.y / 50, 0, 1);
    e.bong.setAttribute('cx', fx((H.x + S.x) / 2 + 6));
    e.bong.setAttribute('rx', fx(((S.x - H.x) / 2 + nv.dayThan + 14) * (1 - cao * 0.3)));
    e.bong.setAttribute('transform', `translate(0 ${fx(-s.y / (s.co || 1))})`);   // bóng ở lại mặt nền khi nhảy
    e.bong.setAttribute('opacity', held ? 0 : 0.26 - cao * 0.12);       // đang được bế: không có bóng dưới chân

    // ---- thân: hai khối tròn ở hông và vai, nối bằng một elip xoay theo đường hông–vai
    const mx = (H.x + S.x) / 2, my = (H.y + S.y) / 2, goc = Math.atan2(S.y - H.y, S.x - H.x) / RAD;
    const nua = Math.hypot(S.x - H.x, S.y - H.y) / 2, day = nv.dayThan * (1 + s.tho * 0.035);
    const xoay = `translate(${fx(mx)} ${fx(my)}) rotate(${fx(goc)})`;
    // LĂN NGỬA (`lan`, đợt 35): lật nhóm thân + chân + đuôi quanh sống lưng, nâng / hạ cho lưng chạm sàn.
    const roll = this.#roll(s, H, S);
    if (e.lan) e.lan.setAttribute('transform', roll ? `translate(0 ${fx(roll.shift + roll.axis)}) scale(1 ${fx(roll.sy)}) translate(0 ${fx(-roll.axis)})` : '');
    e.mong.setAttribute('transform', `translate(${fx(H.x)} ${fx(H.y)})`);
    e.nguc.setAttribute('transform', `translate(${fx(S.x)} ${fx(S.y)})`);
    e.thanE.setAttribute('transform', xoay);
    e.thanE.setAttribute('rx', fx(nua + nv.dayThan * 0.55)); e.thanE.setAttribute('ry', fx(day));
    e.gu.setAttribute('transform', `${xoay} translate(0 ${fx(-s.cong * nv.dayThan * 0.8)})`);
    e.bung.setAttribute('transform', `${xoay} translate(2 ${fx(day * 0.5)})`);
    e.bung.setAttribute('rx', fx(nua * 0.86)); e.bung.setAttribute('ry', fx(day * 0.42));
    e.ucSang.setAttribute('transform', `translate(${fx(S.x + 7)} ${fx(S.y + 8)})`);
    e.van.setAttribute('transform', `${xoay} translate(0 ${fx(-s.cong * nv.dayThan * 0.8)})`);

    // ---- chân. Điểm đặt chân sau dịch theo dáng ngồi; chân trước treo theo vai khi `Nhac`.
    const T = nv.chanT, C = nv.chanS;
    const dat = (k, goc0, xa) => {
      const truoc = k[0] === 't', R = truoc ? { x: S.x + (xa ? 9 : -1), y: S.y + 4 } : { x: H.x + (xa ? 9 : -1), y: H.y + 3 };
      const c = truoc ? T : C, x0 = goc0 + (xa ? 10 : 0);
      let dich = { x: x0 + s[k + 'X'], y: DAT - c.rong * 0.36 - s[k + 'Y'] };
      if (truoc) {
        const nh = clamp(s[k + 'Nhac'], 0, 1), g = s[k + 'Goc'] * RAD, dai = (c.a + c.b) * 0.8;
        const treo = { x: R.x + dai * Math.sin(g), y: R.y + dai * Math.cos(g) };
        dich = { x: pha(dich.x, treo.x, nh), y: pha(dich.y, treo.y, nh) };
      }
      const { J, T: ban } = khop(R, dich, c.a, c.b, !truoc);
      if (k === 'tn') this.#legNear = { J, ban };
      e[k].setAttribute('d', `M ${fx(R.x)} ${fx(R.y)} L ${fx(J.x)} ${fx(J.y)} L ${fx(ban.x)} ${fx(ban.y)}`);
      e[k + 'Ban'].setAttribute('transform', `translate(${fx(ban.x + c.rong * 0.22)} ${fx(ban.y)})`);
      return R;
    };
    const xTruoc = pha(nv.S0.x + 3, nv.S0.x - 5, ng), xSau = pha(nv.H0.x - 3, nv.H0.x + 52, ng);
    dat('tn', xTruoc, false); dat('tx', xTruoc, true);
    const hn = dat('sn', xSau, false), hx = dat('sx', xSau, true);
    e.duiN.setAttribute('transform', `translate(${fx(hn.x + 3)} ${fx(hn.y)})`);
    if (e.ballM) e.ballM.style.display = s.ballMouth >= 0.5 ? '' : 'none';
    // Giọt nước khi rũ mình: toả ra từ giữa thân theo `nuoc`, hiện rồi tắt theo nửa chu kỳ sin.
    if (e.nuoc) {
      const w = clamp(s.nuoc, 0, 1);
      e.nuoc.style.display = w > 0.02 && w < 0.98 ? '' : 'none';
      if (w > 0.02) [...e.nuoc.children].forEach((drop, n) => {
        const a = (n / 8) * Math.PI * 2 + 0.3, r = nv.dayThan * 1.3 + w * 46;
        drop.setAttribute('transform', `translate(${fx(mx + Math.cos(a) * r * 1.4)} ${fx(my - 6 + Math.sin(a) * r)}) rotate(${fx(a / RAD + 90)})`);
        drop.style.opacity = Math.sin(Math.PI * w).toFixed(2);
      });
    }
    // Phụ kiện: loa quanh đầu, băng quấn ống chân trước (từ 25% tới 80% đoạn khuỷu → bàn chân).
    // Người ĐANG ĐEO cho nó (`bandage` / `putCone` của rig người, đợt 35): mức 0…1 đọc từ trạng thái của người ấy — băng dài dần
    // theo từng vòng quấn, loa nở ra quanh đầu. Đeo sẵn (`wear`) là 1.
    const coneOn = this.wearing.has('cone') ? 1 : this.careLevel('petCone'), wrapOn = this.wearing.has('bandage') ? 1 : this.careLevel('petWrap');
    if (e.cone) {
      e.cone.style.display = coneOn > 0.01 ? '' : 'none';
      if (coneOn < 1) { e.cone.setAttribute('transform', `scale(${fx(0.55 + 0.45 * coneOn)})`); e.cone.setAttribute('opacity', fx(clamp(coneOn * 1.6, 0, 1))); }
      else { e.cone.removeAttribute('transform'); e.cone.removeAttribute('opacity'); }
    }
    if (e.bang) {
      e.bang.style.display = wrapOn > 0.01 ? '' : 'none';
      if (wrapOn > 0.01 && this.#legNear) {
        const { J, ban } = this.#legNear, at = (k) => ({ x: pha(J.x, ban.x, k), y: pha(J.y, ban.y, k) }), a = at(0.22), b = at(0.22 + 0.58 * clamp(wrapOn, 0, 1));
        e.bangP.setAttribute('d', `M ${fx(a.x)} ${fx(a.y)} L ${fx(b.x)} ${fx(b.y)}`);
        const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1, nx = -dy / len * (nv.chanT.rong * 0.55), ny = dx / len * (nv.chanT.rong * 0.55);
        e.bangNet.setAttribute('d', [0.35, 0.65].map((k) => { const c = { x: pha(a.x, b.x, k), y: pha(a.y, b.y, k) }; return `M ${fx(c.x - nx)} ${fx(c.y - ny + 2)} L ${fx(c.x + nx)} ${fx(c.y + ny - 2)}`; }).join(' '));
      }
    }
    e.duiX.setAttribute('transform', `translate(${fx(hx.x + 3)} ${fx(hx.y)})`);

    // ---- đuôi: ba đoạn nối nhau, mỗi đoạn lệch thêm một góc `cong` → cuộn hoặc lượn chữ S
    const D = nv.duoi, B = { x: H.x + D.dx, y: H.y + D.dy + ng * 8 };
    const th = (D.goc + s.duoi) * RAD, c = (D.cong + s.duoiCong) * 42 * RAD, L = D.dai / 3;
    const huong = (g) => ({ x: -Math.cos(g), y: -Math.sin(g) });
    const P = [B];
    for (let i = 0; i < 3; i++) { const h = huong(th + c * i); P.push({ x: P[i].x + L * h.x, y: P[i].y + L * h.y }); }
    const rongDuoi = D.rong * (1 + s.xu * 0.9);
    e.duoi.setAttribute('d', `M ${fx(P[0].x)} ${fx(P[0].y)} C ${fx(P[1].x)} ${fx(P[1].y)} ${fx(P[2].x)} ${fx(P[2].y)} ${fx(P[3].x)} ${fx(P[3].y)}`);
    e.duoi.setAttribute('stroke-width', fx(rongDuoi));
    const giua = { x: (P[2].x + P[3].x) / 2, y: (P[2].y + P[3].y) / 2 };
    e.duoiDau.setAttribute('d', `M ${fx(giua.x)} ${fx(giua.y)} L ${fx(P[3].x)} ${fx(P[3].y)}`);
    e.duoiDau.setAttribute('stroke-width', fx(rongDuoi * (nv.loai === 'cat' ? 1 : 0.86)));

    // ---- cổ, vòng cổ, đầu
    const dd = nv.dau;
    let tam = { x: S.x + dd.dx + s.dauX, y: S.y + dd.dy + s.dauY - ng * 2 };
    let goi = { x: S.x + 4, y: S.y - 8 }, coTam = tam;
    const goi0 = goi;
    if (roll) {
      // Lăn ngửa: đầu KHÔNG lật — nằm tựa trên sàn cạnh vai, mặt vẫn hướng ra người xem. Cổ (trong nhóm lật) nối tới đó.
      tam = { x: pha(tam.x, S.x + dd.dx * 1.1 + 10 + s.dauX, roll.k), y: pha(tam.y, DAT - dd.r * (nv.headScale || 1) * 0.92 + s.dauY, roll.k) };
      goi = { x: goi0.x, y: roll.axis + roll.sy * (goi0.y - roll.axis) + roll.shift };
      coTam = { x: tam.x, y: clamp(roll.axis + (tam.y - roll.shift - roll.axis) / roll.sy, goi0.y - 70, goi0.y + 70) };
    }
    e.co.setAttribute('d', `M ${fx(goi0.x)} ${fx(goi0.y)} L ${fx(pha(goi0.x, coTam.x, 0.75))} ${fx(pha(goi0.y, coTam.y, 0.75))}`);
    const cg = { x: pha(goi.x, tam.x, 0.42), y: pha(goi.y, tam.y, 0.42) };
    const dc = Math.atan2(tam.y - goi.y, tam.x - goi.x) + Math.PI / 2, rc = nv.dayThan * 0.6;
    e.vong.setAttribute('d', `M ${fx(cg.x - rc * Math.cos(dc))} ${fx(cg.y - rc * Math.sin(dc))} L ${fx(cg.x + rc * Math.cos(dc))} ${fx(cg.y + rc * Math.sin(dc))}`);
    e.the.setAttribute('transform', `translate(${fx(cg.x + rc * 0.75 * Math.cos(dc) + 2)} ${fx(cg.y + rc * 0.75 * Math.sin(dc) + 5)})`);
    e.dau.setAttribute('transform', `translate(${fx(tam.x)} ${fx(tam.y)}) rotate(${fx(s.dau)}) scale(${fx(nv.headScale)})`);

    const [tx, ty] = nv.taiTam;
    // Tai xoay quanh chân tai, rồi phóng theo `earScale` cũng quanh chân tai.
    const ear = (side, angle) => `rotate(${fx(angle)} ${side * tx} ${ty}) translate(${side * tx} ${ty}) scale(${fx(nv.earScale)}) translate(${-side * tx} ${-ty})`;
    e.taiL.setAttribute('transform', ear(-1, -s.taiL * nv.taiGoc));
    e.taiR.setAttribute('transform', ear(1, s.taiR * nv.taiGoc));
    const mi = Math.max(0.06, 1 - s.matY);
    for (const [b, g] of [['L', -1], ['R', 1]]) {
      const goc0 = e['mat' + b].getAttribute('transform').match(/translate\([^)]*\)/)[0];
      e['mat' + b].setAttribute('transform', `${goc0} scale(1 ${fx(mi)})`);
      e['nguoi' + b].setAttribute('transform', `translate(${fx(s.nhinX)} ${fx(s.nhinY)})`);
      if (e['dongTu' + b]) e['dongTu' + b].setAttribute('rx', fx(clamp(2.6 * s.dongTu, 0.7, 6.4)));
      if (e['lanh' + b]) e['lanh' + b].setAttribute('opacity', fx(clamp(s.lanh, 0, 1)));
      if (e['nhan' + b]) e['nhan' + b].setAttribute('opacity', fx(clamp(s.nhan, 0, 1)));
    }
    this.#veMom();
    if (e.carrot) this.#veCarrot();
    if (e.trail) this.#veTrail();
    if (e.sua) { const v = clamp(s.sua || 0, 0, 1); e.sua.style.display = v > 0.03 ? '' : 'none'; if (v > 0.03) { e.sua.setAttribute('opacity', v.toFixed(2)); e.sua.setAttribute('transform', `translate(${(4 * v).toFixed(2)} 0) scale(${(0.8 + 0.3 * v).toFixed(3)})`); } }
    if (e.toyM) this.#veDo40(H, S);
    this.#veDot40(s, H, S, ng);       // đợt 40 B
    if (this.markEl && this.m) drawMark(this.markEl, this.m);
    // đợt 40 C: đang vùng vẫy trong tay người bế (`vung` đổi) thì người bế vẽ lại — hai tay lắc theo (rig-svg.js `squirm`). Chặn đệ quy: người vẽ lại có thể gọi `apDung` của con vật.
    if (held && this.carrier && !this.#dongBo && (+s.vung || 0) !== this.#vungCu) {
      this.#vungCu = +s.vung || 0; this.#dongBo = true;
      try { this.carrier.apDung(); } finally { this.#dongBo = false; }
    } else if (!held) this.#vungCu = 0;
    // Ai đó cần vẽ lại theo con vật (dây dắt của người dắt nó — `leash` của rig người) thì gọi họ sau mỗi lần vẽ.
    if (this.onDraw) this.onDraw();
  }

  // ĐỢT 40 A — vẽ đồ chơi trong mõm / trên sàn, sóng tru, hố đào và cục đất văng ra sau. `H`, `S`: hông và vai của khung vừa tính.
  #veDo40(H, S) {
    const s = this.s, e = this.el, nv = this.nv, f = (v) => v.toFixed(2), show = (el, on) => { el.style.display = on ? '' : 'none'; };
    // đồ chơi trong mõm: 1 = dây thừng, 2 = khúc xương
    const kind = s.toy >= 1.5 ? 2 : s.toy >= 0.5 ? 1 : 0;
    show(e.toyM, kind > 0); show(e.toyMRope, kind === 1); show(e.toyMBone, kind === 2);
    // đồ chơi đã nhả xuống sàn
    const fk = s.toyF >= 1.5 ? 2 : s.toyF >= 0.5 ? 1 : 0, fa = clamp(s.toyFA, 0, 1);
    show(e.toyFG, fk > 0 && fa > 0.02);
    if (fk > 0 && fa > 0.02) {
      [...e.toyFG.children].forEach((g, n) => show(g, n + 1 === fk));
      e.toyFG.setAttribute('opacity', f(fa));
      e.toyFG.setAttribute('transform', `translate(${f(s.toyFX)} ${f(DAT - 5)})`);
    }
    // sóng tru: ba đường lượn bay lên từ mõm, luôn đứng thẳng (xoay ngược với đầu), lan ra theo `howl`, trôi theo pha `howlT`
    const hw = clamp(s.howl, 0, 1);
    show(e.howlG, hw > 0.03);
    if (hw > 0.03) {
      e.howlG.setAttribute('opacity', f(Math.min(1, hw * 1.6)));
      e.howlG.setAttribute('transform', `translate(${f(nv.mom.co * 16 + 6)} ${f(nv.mom.y - 8)}) rotate(${f(-s.dau)})`);
      const waves = [...e.howlG.children];
      for (let k = 0; k < 3; k++) {
        const L = (34 + k * 16) * hw, A = 4.5 + k * 1.4, ox = 6 + k * 15, pts = [];
        for (let i = 0; i <= 10; i++) { const u = i / 10; pts.push(`${f(ox + u * L * 0.32 + A * Math.sin((u * 1.6 - s.howlT * (0.7 + k * 0.1) + k * 0.4) * Math.PI * 2))} ${f(-u * L)}`); }
        const d = 'M ' + pts.join(' L ');
        waves[k * 2].setAttribute('d', d); waves[k * 2 + 1].setAttribute('d', d);
      }
    }
    // hố đào + cục đất: bay từ chỗ bàn chân trước cào, vòng cung qua bụng, rơi sau hông; mờ dần ở cuối
    const da = clamp(s.dirtA, 0, 1);
    show(e.dirtG, da > 0.03);
    if (da > 0.03) {
      const x0 = S.x + 30, x1 = H.x - 78, hole = e.dirtG.firstElementChild;
      hole.setAttribute('cx', f(x0 - 2)); hole.setAttribute('cy', f(DAT - 1)); hole.setAttribute('opacity', f(da));
      const clods = [...e.dirtG.children].slice(1), n = clods.length;
      clods.forEach((c, i) => {
        const raw = s.dirt + i / n, p = raw - Math.floor(raw), arc = 40 + (i % 3) * 10;
        const x = x0 + (x1 - x0) * p + (i % 2 ? 5 : -5);
        c.setAttribute('transform', `translate(${f(x)} ${f(DAT - 8 - arc * Math.sin(Math.PI * Math.min(1, p * 1.05)))})`);
        c.setAttribute('opacity', f(da * (p > 0.82 ? (1 - p) / 0.18 : 1)));
      });
    }
  }

  /** ĐỢT 40 A: chỗ buộc dây kéo ở đầu đồ chơi trong mõm, theo dáng ĐANG VẼ — điểm trên màn hình (`{ x, y }`, px), hay null khi chưa có hình. `pose`: dáng giả định
   * (kênh → giá trị) để đo trước khi tween chạy: tính xong thì trả lại trạng thái cũ. Người kéo (`pullToy` của rig người) vẽ dây từ tay tới đây. */
  ropeEnd(pose = null) {
    if (!this.el || !this.el.dau || !this.svg || !this.svg.getScreenCTM) return null;
    const keep = pose ? Object.fromEntries(Object.keys(pose).map((k) => [k, this.s[k]])) : null;
    if (pose) { Object.assign(this.s, pose); this.apDung(); }
    const ctm = this.el.dau.getScreenCTM();
    const q = ctm ? new DOMPoint(30, this.nv.mom.y + 6).matrixTransform(ctm) : null;
    if (pose) { Object.assign(this.s, keep); this.apDung(); }
    return q ? { x: q.x, y: q.y } : null;
  }

  // Mõm: nét môi hình chữ "w" dưới mũi, hàm mở ra phía dưới, lưỡi nằm trong hàm rồi thè ra.
  #veMom() {
    const s = this.s, e = this.el, k = this.nv.mom.co, y0 = this.nv.mom.y;
    const mo = clamp(s.mieng, 0, 1), cu = s.cuoi * 2.6 * k, w = 9.5 * k, f = (v) => v.toFixed(2);
    // Nét môi chữ "w": khi `cuoi` âm (buồn, hối lỗi, đau) hai vòng cung dẹt lại rồi úp xuống — giữ nguyên vòng cung thì
    // khoé môi có trễ xuống mõm vẫn như đang cười (Gemini soát cảnh thử đợt 13).
    const bow = 5 * k * (s.cuoi >= 0 ? 1 : Math.max(-0.6, 1 + s.cuoi * 1.6));
    e.moi.setAttribute('d', `M 0 ${f(y0 - 3.4 * k)} V ${f(y0)} M ${f(-w)} ${f(y0 - cu)} Q ${f(-w / 2)} ${f(y0 + bow)} 0 ${f(y0)} Q ${f(w / 2)} ${f(y0 + bow)} ${f(w)} ${f(y0 - cu)}`);
    // NANH (`nanh`): hai răng nanh nhọn chĩa xuống ở hai bên dưới môi trên — nhe răng gầm gừ. Môi trên kéo xệch lên theo.
    const fang = clamp(s.nanh, 0, 1);
    if (e.nanh) e.nanh.setAttribute('d', fang < 0.03 ? '' : [-1, 1].map((g) => { const x = g * w * 0.5, top = y0 + 1.2 * k, len = (2.2 + 4.2 * fang) * k;
      return `M ${f(x - 2 * k)} ${f(top)} L ${f(x + 2 * k)} ${f(top)} L ${f(x + g * 0.4 * k)} ${f(top + len)} Z`; }).join(' '));
    if (e.jaw) e.jaw.setAttribute('d', '');
    if (clamp(s.gape || 0, 0, 1) > 0.02 && e.jaw) { this.#veGape(mo, fang); return; }
    const sau = mo * 21 * k;
    e.ham.setAttribute('d', mo < 0.02 ? '' : `M ${f(-w * 0.82)} ${f(y0 + 2.4 * k)} Q 0 ${f(y0 + 2.4 * k + sau * 1.5)} ${f(w * 0.82)} ${f(y0 + 2.4 * k)} Q 0 ${f(y0 + 5.5 * k)} ${f(-w * 0.82)} ${f(y0 + 2.4 * k)} Z`);
    // Lưỡi: dài theo `luoi` (thè ra ngoài), tối thiểu nằm lọt trong hàm khi miệng mở.
    const lk = clamp(s.liem || 0, 0, 1), dai = Math.max(clamp(s.luoi, 0, 1) * 17 * k * (1 + RigThu.LICK_REACH * lk), mo * 9 * k), r = 4.6 * k;
    if (dai < 1.2) { e.luoi.setAttribute('d', ''); e.luoiNet.setAttribute('d', ''); return; }
    const ty = y0 + 3.6 * k, day = ty + Math.max(dai - r, 0.1);
    // Lưỡi liếm (đợt 35, lượt hai): xoay quanh gốc lưỡi về phía trước — tới bàn tay chìa ra, hay hất lên tới má người bế.
    const turn = lk > 0.01 ? `rotate(${f(-(s.liemGoc || 0) * lk)} 0 ${f(ty)})` : '';
    e.luoi.setAttribute('transform', turn); e.luoiNet.setAttribute('transform', turn);
    e.luoi.setAttribute('d', `M ${f(-r)} ${f(ty)} L ${f(-r)} ${f(day)} A ${f(r)} ${f(r)} 0 0 0 ${f(r)} ${f(day)} L ${f(r)} ${f(ty)} Z`);
    e.luoiNet.setAttribute('d', dai > r * 1.6 ? `M 0 ${f(ty + 1.5)} V ${f(day + r * 0.3)}` : '');
  }

  // HÁ MIỆNG LỚN (`gape`, đợt 36): người chấm xem thưa (~1 khung / giây) ở góc trung không thấy cái miệng há 0,9 cũ (hàm sâu ~12–16 %
  // đầu) — "miệng khép, không nhai". Ở đây HÀM DƯỚI hạ hẳn: khoang miệng tối sâu tới GAPE_DEPTH chiều cao đầu (bầu đầu, không tính
  // tai), cằm lông sáng tụt xuống dưới đường cằm cũ (viền ngoài của nhóm đầu bao luôn nó), lưỡi hồng nằm dưới đáy khoang, hai răng
  // nanh trên nhỏ và hai răng nanh dưới (thỏ: hai răng cửa sẵn có). Độ há cũ (`mieng`) vẫn giữ làm sàn: há lớn không bao giờ nhỏ hơn.
  static GAPE_DEPTH = 0.32;     // khoang miệng sâu tối đa = 32 % chiều cao bầu đầu (yêu cầu đợt 36: ≥ 25 % ở lúc được hỏi)
  static GAPE_WIDTH = 0.17;     // nửa bề ngang khoang lúc há hết = 17 % chiều cao bầu đầu
  /** Chiều cao BẦU ĐẦU (đơn vị khung của đầu, chưa nhân `headScale`) — không tính tai. */
  skullHeight() { return this.nv.dau.r * 1.8; }
  #veGape(mo, fang) {
    const s = this.s, e = this.el, k = this.nv.mom.co, y0 = this.nv.mom.y, f = (v) => v.toFixed(2);
    const g = clamp(s.gape || 0, 0, 1), hh = this.skullHeight(), w = 9.5 * k;
    const yt = y0 + 1.2 * k;
    const D = Math.max(g * RigThu.GAPE_DEPTH * hh, mo * 0.75 * 21 * k);
    const hw = w * 0.82 + (RigThu.GAPE_WIDTH * hh - w * 0.82) * Math.min(1, g * 1.6);
    // khoang miệng: mép trên theo nét môi, đáy tròn
    const cave = (x, top, d, lift) => `M ${f(-x)} ${f(top)} Q 0 ${f(top - lift)} ${f(x)} ${f(top)} C ${f(x * 1.05)} ${f(top + d * 0.55)} ${f(x * 0.72)} ${f(top + d)} 0 ${f(top + d)} C ${f(-x * 0.72)} ${f(top + d)} ${f(-x * 1.05)} ${f(top + d * 0.55)} ${f(-x)} ${f(top)} Z`;
    e.ham.setAttribute('d', cave(hw, yt, D, 1.5 * k));
    // cằm (hàm dưới phủ lông): rộng hơn khoang một chút, thấp hơn đáy khoang — tụt xuống dưới cằm khi há
    const rim = 3.2 + 0.04 * hh;
    e.jaw.setAttribute('d', cave(hw + rim * 0.8, yt + 1, D + rim, 0));
    // lưỡi nằm dưới đáy khoang; `luoi` lớn (thè ra) thì dài thêm ra khỏi miệng
    const lk = clamp(s.liem || 0, 0, 1), r = Math.max(4.6 * k, hw * 0.58), ty = yt + D * 0.42;
    const day = Math.max(yt + D - r * 0.85, ty + 0.1) + clamp(s.luoi, 0, 1) * 17 * k * (1 + RigThu.LICK_REACH * lk);
    const turn = lk > 0.01 ? `rotate(${f(-(s.liemGoc || 0) * lk)} 0 ${f(ty)})` : '';
    e.luoi.setAttribute('transform', turn); e.luoiNet.setAttribute('transform', turn);
    e.luoi.setAttribute('d', `M ${f(-r)} ${f(ty)} L ${f(-r)} ${f(day)} A ${f(r)} ${f(r)} 0 0 0 ${f(r)} ${f(day)} L ${f(r)} ${f(ty)} Z`);
    e.luoiNet.setAttribute('d', `M 0 ${f(ty + 1.5)} V ${f(day + r * 0.3)}`);
    // răng nanh: trên chĩa xuống ở hai góc khoang, dưới chĩa lên từ đáy (thỏ: răng cửa có sẵn, không vẽ nanh)
    if (!e.nanh) return;
    const big = Math.max(fang, 0), len = (0.035 + 0.025 * g) * hh + 4 * big * k, tw = Math.max(1.6, 0.022 * hh);
    if (this.nv.loai === 'rabbit' && big < 0.03) { e.nanh.setAttribute('d', ''); return; }
    const teeth = [-1, 1].map((side) => { const x = side * hw * 0.62, top = yt - 0.3, bottom = yt + D * 0.92;
      return `M ${f(x - tw)} ${f(top)} L ${f(x + tw)} ${f(top)} L ${f(x + side * 0.3)} ${f(top + len)} Z`
        + (g > 0.3 ? ` M ${f(x * 0.92 - tw * 0.8)} ${f(bottom)} L ${f(x * 0.92 + tw * 0.8)} ${f(bottom)} L ${f(x * 0.92)} ${f(bottom - len * 0.7)} Z` : ''); });
    e.nanh.setAttribute('d', teeth.join(' '));
  }

  // LĂN NGỬA (đợt 35): hệ số lật dọc `sy` (1 → −1, không dẹt hẳn về 0 — như cú lật hướng, xem FLIP_MIN), trục lật (giữa thân) và
  // phần nâng / hạ để khi đã ngửa thì LƯNG chạm sàn. null khi không lăn.
  #roll(s, H, S) {
    const lan = clamp(s.lan || 0, 0, 1);
    if (lan < 0.001 || s !== this.s) return null;               // đang được bế: không lăn
    const m = RigThu.FLIP_MIN, sy = lan < 0.5 ? 1 - (1 - m) * lan / 0.5 : -(m + (1 - m) * (lan - 0.5) / 0.5);
    const axis = (H.y + S.y) / 2, top = Math.min(H.y, S.y) - this.nv.dayThan - 1, k = mem(lan);
    return { sy, axis, k, shift: k * (DAT - 2 - (axis + (axis - top))) };
  }

  // VỆT CHẠY VÒNG (đợt 35, lượt ba): những cụm bụi nhỏ dọc nửa vòng tròn con chó vừa chạy qua trên sàn — vòng chạy thấy được cả
  // ở một khung hình tĩnh (người chấm xem video thưa, ~1 khung / giây, chỉ thấy con chó ở vài chỗ khác nhau). Vẽ ngoài nhóm `goc`:
  // không lật theo hướng, không dời theo bước.
  #veTrail() {
    const s = this.s, g = this.el.trail, a = clamp(s.spin || 0, 0, 1), f = (v) => v.toFixed(2);
    g.style.display = a > 0.02 && !this.isCarried() ? '' : 'none';
    if (g.style.display === 'none') return;
    const R = Math.abs(s.spinR || 0), dir = (s.spinR || 0) < 0 ? -1 : 1, depth = RigThu.SPIN_DEPTH, cx = 200 + (s.spinX || 0) + this.dropX(), co = 1;
    [...g.children].forEach((dot, n) => {
      const back = (n + 1) / g.children.length, phi = (s.spinA || 0) - back * Math.PI * 1.25, near = (1 + Math.cos(phi)) / 2;
      dot.setAttribute('transform', `translate(${f(cx + dir * R * Math.sin(phi) * co)} ${f(DAT + 4 - depth * (1 - near))}) scale(${f(0.75 + 0.5 * near)})`);
      dot.setAttribute('opacity', f(a * (1 - back) * 0.85));
    });
  }

  // CỦ CÀ RỐT trong miệng (`carrot` = độ dài còn lại): đầu nhọn ở miệng, chĩa xuống phía trước. Đợt 40 C: củ TO hơn (đọc được ở ~1 khung / giây)
  // và bị GẶM thật — phần mất là phần đầu nhọn nên đầu củ ở miệng thành mặt cắt phẳng (viền sáng) có các vết cắn lõm, củ vẫn dày như cũ mà
  // ngắn lại (không phải thu nhỏ đều); vụn cà rốt (`crumb`) rơi từ miệng sau mỗi miếng.
  static CARROT_LONG = 92;       // độ dài củ nguyên (đơn vị cỡ miệng `k`)
  static CARROT_WIDE = 13;       // nửa bề ngang đầu to
  #veCarrot() {
    const e = this.el, c = clamp(this.s.carrot || 0, 0, 1), f = (v) => v.toFixed(2);
    const k = this.nv.mom.co / 0.6, a = 62 * RAD, d = { x: Math.cos(a), y: Math.sin(a) }, n = { x: -d.y, y: d.x };
    const M = { x: 2 * k, y: this.nv.mom.y + 1.5 * k };
    // vụn rơi: năm mẩu bay ra khỏi miệng rồi rơi, mờ dần
    const crumbs = e.carrotCrumb || (e.carrotCrumb = this.svg.querySelector('#' + this.id + '-carrotCrumb')), u = clamp(this.s.crumb || 0, 0, 1);
    if (crumbs) {
      crumbs.style.display = u > 0.02 && u < 0.99 ? '' : 'none';
      if (u > 0.02) [...crumbs.children].forEach((bit, i) => {
        const vx = [-9, -3, 5, 11, 17][i] * k, vy = [-6, -11, -8, -5, -9][i] * k;
        bit.setAttribute('transform', `translate(${f(M.x + 6 * k + vx * u * 1.6)} ${f(M.y + 4 * k + vy * u * 1.6 + 46 * k * u * u)}) rotate(${f(i * 70 + u * 260)})`);
        bit.setAttribute('opacity', f(1 - u * u));
      });
    }
    e.carrot.style.display = c > 0.02 ? '' : 'none';
    if (c <= 0.02) return;
    const cut = e.carrotCut || (e.carrotCut = this.svg.querySelector('#' + this.id + '-carrotCut'));
    const Lfull = RigThu.CARROT_LONG * k, L = Lfull * (0.16 + 0.84 * c), wB = RigThu.CARROT_WIDE * k;
    const B = { x: M.x + d.x * L, y: M.y + d.y * L };
    const eaten = clamp(1 - L / Lfull, 0, 0.9), wM = 1.4 * k + (wB - 1.4 * k) * eaten;         // nửa bề ngang tại mặt cắt: củ thon dần về đầu nhọn nên cụt đoạn nào thì mặt cắt rộng chừng ấy
    const P = (o, along, side) => `${f(o.x + d.x * along + n.x * side)} ${f(o.y + d.y * along + n.y * side)}`;
    if (eaten < 0.02) e.carrotBody.setAttribute('d', `M ${P(M, -1.2 * k, 1.4 * k)} L ${P(B, 0, wB)} Q ${P(B, wB * 1.1, 0)} ${P(B, 0, -wB)} L ${P(M, -1.2 * k, -1.4 * k)} Z`);
    else {
      // mặt cắt: ba vết cắn lõm (đáy tròn vào trong củ), cái giữa sâu nhất
      const scallops = [0, 1, 2].map((i) => { const x1 = -wM + (2 * wM / 3) * (i + 1), mid = -wM + (2 * wM / 3) * (i + 0.5), dep = Math.min(wM * 0.55, 5 * k) * (i === 1 ? 1.25 : 0.85);
        return `Q ${P(M, dep * 2, mid)} ${P(M, 0, x1)}`; }).join(' ');
      e.carrotBody.setAttribute('d', `M ${P(M, 0, wM)} L ${P(B, 0, wB)} Q ${P(B, wB * 1.1, 0)} ${P(B, 0, -wB)} L ${P(M, 0, -wM)} ${scallops} Z`);
      // viền sáng của mặt cắt (thịt củ) chạy theo các vết cắn — chỉ có khi đã bị gặm
      if (cut) cut.setAttribute('d', `M ${P(M, 0, -wM)} ${scallops}`);
    }
    if (eaten < 0.02 && cut) cut.setAttribute('d', '');
    e.carrotRidge.setAttribute('d', [0.35, 0.62].map((t) => `M ${P(M, L * t, wB * t * 0.8)} L ${P(M, L * t + 2 * k, -wB * t * 0.5)}`).join(' '));
    e.carrotLeaf.setAttribute('d', [-28, 0, 26].map((g) => { const r = (62 + g) * RAD; return `M ${P(B, wB * 0.6, 0)} l ${f(Math.cos(r) * 20 * k)} ${f(Math.sin(r) * 20 * k)}`; }).join(' '));
  }

  /** Đổi MÀU — dựng lại SVG từ bảng màu mới. `long` đổi thì `longToi` (chân xa, tai) tự tối theo. */
  doiMau(kieu = {}) {
    kieu = Object.fromEntries(Object.entries(kieu).map(([name, v]) => [RigThu.COLOR_ALIASES[name] || name, v]));
    assertColors(kieu, 'doiMau');
    const k = { ...kieu };
    if (k.long && !k.longToi) k.longToi = chinhSang(k.long, -0.2);
    Object.assign(this.mauKhai, k);
    this.mau = this.nv.mau = RigThu.#withAliases(this.mauKhai);
    this.#dungLai();
    return { ...this.mau };
  }

  /**
   * Đổi HÌNH DÁNG — trả về bộ đang dùng. Chỉ truyền núm cần đổi; giá trị bị kẹp vào khoảng
   * hợp lệ. Dựng lại SVG (bán kính thân, đùi… nằm trong markup), trạng thái và timeline còn nguyên.
   *   headSize · bodyLength · bodyThickness · legLength · tailLength · earSize   hệ số, 1 = gốc
   *   tailCurl                                                                    −1…1, cộng vào độ cuộn
   */
  setShape(changes = {}) {
    for (const [key, value] of Object.entries(changes)) {
      if (!(key in SHAPE_RANGE)) throw new Error(`[character] no shape dial "${key}" (available: ${Object.keys(SHAPE_RANGE).join(', ')})`);
      if (!Number.isFinite(value)) throw new Error(`[character] shape.${key}: ${JSON.stringify(value)} must be a number`);
      this.shape[key] = clamp(value, SHAPE_RANGE[key][0], SHAPE_RANGE[key][1]);
    }
    const palette = this.nv.mau;
    this.nv = shapedSpecies(this.base, this.shape);
    this.nv.mau = palette;
    this.#dungLai();
    return { ...this.shape };
  }
  static SHAPE_RANGE = SHAPE_RANGE;
  static DEFAULT_SHAPE = DEFAULT_SHAPE;

  datNghi() { Object.assign(this.s, this.NGHI); this.apDung(); }

  /**
   * ĐEO / THÁO phụ kiện — có hiệu lực ngay và suốt mọi động tác sau (không phải một động tác trên timeline):
   *   wear('cone')       loa chống liếm sau mổ          wear('bandage')   băng ở chân trước phía người xem
   *   wear('cone', false) tháo ra. Trả về chính rig để gọi nối.
   */
  wear(kind, on = true) {
    if (!WEARABLES.includes(kind)) throw new Error(`[character] wear: no accessory "${kind}" (available: ${WEARABLES.join(', ')})`);
    if (on) this.wearing.add(kind); else this.wearing.delete(kind);
    this.apDung();
    return this;
  }
  static WEARABLES = WEARABLES;

  /** Tên tiếng Việt của từng động tác — cho giao diện. */
  static TEN_DONG_TAC = {
    idle: 'Đứng yên', walk: 'Đi', enter: 'Chạy vào', exit: 'Chạy ra', tiltHead: 'Nghiêng đầu',
    wagTail: 'Vẫy đuôi', bark: 'Sủa', sit: 'Ngồi', jump: 'Nhảy mừng', beg: 'Đứng xin', givePaw: 'Bắt tay', sniff: 'Đánh hơi',
    meow: 'Kêu meo', purr: 'Gừ gừ', lickPaw: 'Liếm chân', stretch: 'Vươn vai', hiss: 'Xù lông', tailSwish: 'Quẫy đuôi', pounce: 'Rình vồ',
    sleep: 'Ngủ', unwell: 'Mệt / ốm',
    hop: 'Nhảy cóc', thump: 'Giậm chân',
    rub: 'Dụi vào chân', fetch: 'Chạy nhặt bóng', greet: 'Mừng chủ', play: 'Rủ chơi', goIn: 'Vào lồng', comeOut: 'Ra khỏi lồng',
    shakeOff: 'Rũ nước', sneeze: 'Hắt hơi', pant: 'Thở hổn hển', yawn: 'Ngáp',
    express: 'Biểu cảm', mood: 'Giữ nét mặt',
    chew: 'Nhai', scratchItch: 'Gãi ngứa', limp: 'Đi khập khiễng', tremble: 'Run sợ', eat: 'Ăn', drink: 'Uống nước', cough: 'Ho', openMouth: 'Há miệng',
    playBow: 'Chổng mông rủ chơi', howl: 'Tru', dig: 'Đào đất', carryToy: 'Tha đồ chơi', leanOnLeg: 'Dựa chân', tugOfWar: 'Kéo co',   // đợt 40 A
    rollOver: 'Lăn ngửa', chaseTail: 'Đuổi đuôi', knead: 'Nhào', lick: 'Liếm', hide: 'Chạy nấp', eatCarrot: 'Gặm cà rốt',
    groomFace: 'Rửa mặt', loaf: 'Nằm ổ bánh mì', slowBlink: 'Chớp mắt chậm', batToy: 'Vờn đồ chơi', archBack: 'Cong lưng dựng lông', sitInBox: 'Chui hộp',   // đợt 40 B
    binky: 'Nhảy vui', flop: 'Nằm vật ra', periscope: 'Đứng hai chân', noseTwitch: 'Giật mũi',   // đợt 40 B
  };
  // đợt 40 C — bốn động tác thú ở phòng khám, cho cả ba loài; `pawAtCone` cần đang đeo loa nên không chạy trơn (như WITH_ITEM của rig người)
  static WITH_WEAR = ['pawAtCone'];
  static { for (const kind of Object.keys(this.DONG_TAC)) this.DONG_TAC[kind].push('shiverAtVet', 'struggle', 'groggy', 'pawAtCone'); Object.assign(this.TEN_DONG_TAC, { shiverAtVet: 'Sợ run ở phòng khám', struggle: 'Vùng vẫy', groggy: 'Lừ đừ sau thuốc mê', pawAtCone: 'Cào loa' }); }

  /* ------------------------------------------------------------ tiện ích */

  // `lazy: false`: xem chú thích ở `tl()` của rig-svg.js.
  tl() { return gsap.timeline({ paused: true, defaults: { lazy: false }, onUpdate: () => this.apDung(), onComplete: () => this.apDung() }); }

  #khep(t, d = 0.4, at = '>', giu = {}) {
    // `x` không thuộc tư thế nghỉ: con vật đi tới đâu thì đứng lại ở đó (xem rig-svg.js).
    // `ngoi` (đang ngồi) và `huong` (đang quay về bên nào) là THẾ ĐỨNG: động tác xong thì trả về
    // đúng giá trị lúc nó bắt đầu chứ không về tư thế nghỉ — chó đã `sitDown()` thì sủa, nghiêng
    // đầu xong vẫn ngồi; con vật đã `face('left')` thì vẫn quay trái. (Như rig người.)
    const { x, ...so } = this.NGHI;
    so.ngoi = this.s.ngoi; so.huong = this.s.huong; so.nam = this.s.nam;
    // Đang NẰM (hoặc động tác này đặt nằm xuống): khép về dáng nằm, không ngồi — trừ khoá nào động tác tự giữ.
    const lying = (giu.nam ?? so.nam) > 0.5;
    if (lying) Object.assign(so, LIE, { ngoi: 0 });
    so.flop = this.s.flop;
    if ((giu.flop ?? so.flop) > 0.5) Object.assign(so, RigThu.FLOP);       // đợt 40 B: thỏ nằm vật ra — khép về dáng ấy chứ không về dáng nằm thường
    t.to(this.s, { ...so, ...giu, duration: d, ease: 'power2.inOut' }, at);
    return t;
  }
  #chop(t, at) {
    // Mở lại tới độ mở của nét mặt nghỉ (đang `mood('sleepy')` thì mắt díp), không phải mở to — con mèo buồn ngủ chớp
    // mắt một cái là tỉnh hẳn dưới dấu "zzz" (cảnh thử đợt 13).
    t.to(this.s, { matY: 1, duration: 0.07, ease: 'power1.in' }, at).to(this.s, { matY: this.NGHI.matY, duration: 0.11, ease: 'power1.out' }, at + 0.07);
  }
  // Đứng dậy nếu đang ngồi (mèo nghỉ ở dáng ngồi; chó sau `sitDown`); trả về thời điểm đứng xong.
  #dung(t, at = 0) {
    if (!this.s.ngoi) return at;
    t.to(this.s, { ngoi: 0, duration: 0.32, ease: 'power2.inOut' }, at);
    return at + 0.32;
  }
  // Vẫy đuôi `n` nhịp quanh góc `tam`, biên độ `bien` độ, mỗi nhịp `h` giây.
  #vay(t, at, n, bien, h, tam = 0) {
    for (let i = 0; i < n; i++) t.to(this.s, { duoi: tam + (i % 2 ? -bien : bien), duration: h, ease: 'sine.inOut' }, at + i * h);
    return at + n * h;
  }

  /* ------------------------------------------------------------ bước đi
   * Bốn chân là HÀM CỦA PHA: chân trụ trượt lùi đều (60% chu kỳ), chân vung nhấc lên
   * đưa tới (40%). Hai cặp chéo lệch nhau nửa chu kỳ — kiểu đi nước kiệu.
   */
  #buoc(f, a, A, cao) {
    // THỎ nhảy cóc: mỗi chu kỳ một cú bật — cả thân vọt lên theo nửa vòng sin, chân sau duỗi ra sau, chân trước với ra
    // trước lúc bay; hai chân mỗi cặp đi cùng nhau.
    if (this.nv.gait === 'hop') {
      const c = ((f % 1) + 1) % 1, fly = Math.sin(Math.PI * c);
      return { y: -cao * 2.2 * fly * a, tnX: A * 0.9 * fly * a, txX: A * 0.9 * fly * a, snX: -A * 1.1 * fly * a, sxX: -A * 1.1 * fly * a, tnY: 4 * fly * a, txY: 4 * fly * a,
               snY: 0, sxY: 0, truocY: -3 * fly * a, sauY: 2 * fly * a, dauY: -2 * fly * a, duoi: 0 };
    }
    const chan = (p) => { p = ((p % 1) + 1) % 1;
      if (p < 0.6) return { x: A * (1 - 2 * p / 0.6), y: 0 };
      const u = (p - 0.6) / 0.4; return { x: -A + 2 * A * mem(u), y: cao * Math.sin(Math.PI * u) }; };
    const c1 = chan(f), c2 = chan(f + 0.5), nh = Math.cos(4 * Math.PI * f);
    return { tnX: c1.x * a, tnY: c1.y * a, sxX: c1.x * a, sxY: c1.y * a, txX: c2.x * a, txY: c2.y * a, snX: c2.x * a, snY: c2.y * a,
             truocY: -1.6 * nh * a, sauY: 1.6 * nh * a, dauY: 1.4 * nh * a, duoi: 7 * Math.sin(2 * Math.PI * f) * a };
  }
  // Đặt `chuKy` chu kỳ bước vào timeline; `quang` ≠ 0 thì dời cả con đúng chừng ấy (chân trụ không trượt).
  #di(t, at, chuKy, h, { vao = true, ra = true, quang = 0, x0 = 0, A = 13, cao = 9, bob = 1 } = {}) {
    const s = this.s;
    const bao = (c) => (vao ? mem(c / 0.5) : 1) * (ra ? mem((chuKy - c) / 0.5) : 1);
    // Chân trụ lùi 2A trong 0.6 chu kỳ ⇒ thân tiến (2A/0.6)·biên độ mỗi chu kỳ. Lập bảng quãng đường.
    const M = 60, n = Math.round(chuKy * M), X = [0];
    for (let i = 1; i <= n; i++) X.push(X[i - 1] + (2 * A / 0.6) * bao(i / M) / M);
    const tiLe = quang ? Math.abs(quang) / X[n] : 0, dau = quang < 0 ? -1 : 1;
    const dat = (c) => {
      const a = bao(c);
      const step = this.#buoc(c, a, A * (tiLe ? Math.min(1.35, Math.max(0.5, tiLe)) : 1), cao);
      // `bob` > 1: ĐI KHẬP KHIỄNG — ngực và đầu chúi xuống mạnh mỗi khi chân trước lành chịu sức (xem `limp`).
      if (bob !== 1) { step.truocY *= bob; step.dauY *= bob; }
      Object.assign(s, step);
      if (quang) { const v = clamp(c, 0, chuKy) * M, i = Math.min(n - 1, Math.floor(v)); s.x = x0 + dau * tiLe * (X[i] + (X[i + 1] - X[i]) * (v - i)); }
    };
    // Đổ qua SETTER chứ không qua `onUpdate` — tua bằng seek() hay tua ngược vẫn đúng (xem rig-svg.js).
    const pr = { _c: 0, get c() { return this._c; }, set c(v) { this._c = v; dat(v); } };
    t.to(pr, { c: chuKy, duration: chuKy * h, ease: 'none' }, at);
    return at + chuKy * h;
  }

  /**
   * Đi. `walk()` bước tại chỗ; `walk(4, 120)` đi thật 120 đơn vị về phía đầu rồi dừng,
   * `walk(4, -120)` quay đầu lại rồi đi về phía kia. Vị trí xuất phát đọc lúc dựng timeline.
   */
  walk(buoc = 4, quang = 0) {
    const t = this.tl(), s = this.s, x0 = s.x;
    let at = this.#dung(t, 0);
    // Đi về phía nào thì quay đầu về phía ấy; đi xong quay lại hướng ĐANG GIỮ (xem `face`).
    const held = s.huong < 0 ? -1 : 1, dir = quang < 0 ? -1 : quang > 0 ? 1 : held;
    if (dir !== held) { t.to(s, { huong: dir, duration: 0.22, ease: 'power1.inOut' }, at); at += 0.22; }
    t.to(s, { taiL: 0.5, taiR: 0.5, cuoi: 0.7, duration: 0.2 }, 0);
    // Quãng NGẮN thì đi thong thả (40 đơn vị mỗi nhịp, nửa giây một nhịp). Quãng dài mà giữ nhịp ấy thì
    // con vật mất gần chục giây để băng qua khung hình — nên đổi sang chạy lúp xúp: sải dài hơn, nhịp nhanh hơn.
    const far = Math.abs(quang) > 160;
    const chuKy = quang ? Math.max(2, Math.round(Math.abs(quang) / (far ? 62 : 40))) : buoc / 2;
    at = this.#di(t, at, chuKy, far ? 0.4 : 0.5, far ? { quang, x0, A: 16, cao: 11 } : { quang, x0 });
    this.#khep(t, 0.4, at, quang ? { x: x0 + quang, huong: dir } : {});
    if (dir !== held) t.to(s, { huong: held, duration: 0.22, ease: 'power1.inOut' }, '>');
    return t;
  }

  // Nhịp chạy cho một quãng `far`: quãng ngắn thì lúp xúp như trước (52 đơn vị mỗi chu kỳ 0,36 s); quãng DÀI (cảnh
  // rộng) thì phi — sải dài hơn, nhịp nhanh hơn — để băng qua nửa khung hình trong khoảng ba giây chứ không phải năm.
  #pace(far) {
    if (far <= 380) return { cycles: Math.max(6, Math.round(far / 52)), beat: 0.36, A: 16, lift: 11 };
    return { cycles: Math.max(6, Math.round(far / 86)), beat: 0.3, A: 22, lift: 15 };
  }

  // Quãng từ chỗ đứng gốc ra hẳn ngoài khung hình về phía `dir` — xem `#offstage` trong rig-svg.js.
  #offstage(dir) {
    const frame = this.svg.getBoundingClientRect();
    const scale = Math.min(frame.width / KHUNG.w, frame.height / KHUNG.h);
    if (!(scale > 0)) return 300;
    const stage = (this.svg.closest('[data-composition-id]') || this.svg.ownerDocument.documentElement).getBoundingClientRect();
    const centre = frame.left + frame.width / 2;
    return clamp((dir > 0 ? stage.right - centre : centre - stage.left) / scale + 110, 300, 700);
  }

  /** Chạy VÀO từ ngoài khung hình rồi dừng ở chỗ của mình. `from`: 'left' (mặc định) hoặc 'right'; `distance`: quãng chạy, bỏ trống thì tự tính. */
  enter(from = 'left', distance = null) {
    const t = this.tl(), s = this.s, dir = from === 'right' ? -1 : 1, far = distance > 0 ? distance : this.#offstage(-dir);
    t.set(s, { x: -far * dir, mo: 1, ngoi: 0, huong: dir, cuoi: 0.8, taiL: 0.6, taiR: 0.6 }, 0);
    const run = this.#pace(far), at = this.#di(t, 0, run.cycles, run.beat, { vao: false, quang: far * dir, x0: -far * dir, A: run.A, cao: run.lift });
    const shown = { get v() { return 0; }, set v(v) { s.mo = Math.min(1, v * at / 0.2); s.ngoi = 0; s.huong = dir; } };       // hiện, ĐỨNG và quay đúng hướng suốt quãng chạy — `set` ở trên không được ghi khi chạy trong `sequence()` (xem `enter` trong rig-svg.js): mèo từng trượt vào trong dáng ngồi
    t.to(shown, { v: 1, duration: at, ease: 'none' }, 0);
    this.#khep(t, 0.4, at, { x: 0, ngoi: this.NGHI.ngoi, huong: dir });    // vào xong: về dáng nghỉ của giống, đầu vẫn quay về hướng vừa chạy
    return t;
  }

  /* ----------------------------------------------------------- thế đứng */

  // Động tác đổi THẾ ĐỨNG và giữ nguyên cho các động tác sau.
  // `sleep` cũng đổi thế: ngủ xong con vật vẫn NẰM (thức dậy tại chỗ).
  static STANCE = ['sitDown', 'standUp', 'face', 'lieDown', 'sleep', 'goIn', 'comeOut'];
  static FLIP_MIN = 0.3;                 // bề ngang nhỏ nhất của con vật giữa một cú lật hướng

  /** Hoành độ TÂM con vật trên màn hình (px), tính cả quãng đã đi. */
  centerX() {
    const frame = this.svg.getBoundingClientRect();
    const scale = Math.min(frame.width / KHUNG.w, frame.height / KHUNG.h) || 1;
    return frame.left + frame.width / 2 + (this.s.x + this.dropX()) * scale;
  }

  /**
   * KHUNG NGẮM cho máy quay (`shot` trong index.js), đơn vị khung 400 × 330, ở trạng thái hiện tại.
   *   'face'  cận mặt        'chest' / 'full'  cả con vật
   */
  /**
   * CHỖ NGƯỜI NHẬN ĐẶT NÓ XUỐNG (đợt 30): phần dời thêm theo x (đơn vị khung) — người nhận con vật từ tay người khác
   * (`takePet`) đặt nó cạnh chân mình, không phải về chỗ nó được bế lần đầu. Lượng dời ghi ở `drops` (người nhận → số đơn vị),
   * bật bằng kênh `petDrop` của CHÍNH người nhận (0 → 1 lúc nhận): trạng thái người được dựng / trả về khung 0 cùng
   * timeline của họ — một kênh trên con vật thì tween của người nhận ghi nhầm giá trị đầu (con chó nhảy tới đó từ khung 0).
   */
  dropX() {
    let x = 0;
    if (this.drops) for (const [rig, amount] of this.drops) x += (rig.s.petDrop || 0) * amount;
    return x;
  }

  /** DÁNG ĐẦU lúc này (đợt 32): tâm đầu trong hệ của thân và góc nghiêng — mốc cho `follow`. */
  headPose() {
    const s = this.#view(), { S, ng } = this.#khung(), d = this.nv.dau;
    return { x: S.x + d.dx + (s.dauX || 0), y: S.y + d.dy + (s.dauY || 0) - ng * 2, turn: s.dau || 0 };
  }

  /**
   * ĐIỂM TRÊN ĐẦU, THEO ĐẦU (đợt 32): (x, y) trong khung của con vật, gắn vào đầu lúc nó ở dáng `from` (`headPose()`). Trả về
   * chỗ điểm ấy đang ở bây giờ — đầu đã dụi / gật / nghiêng, con vật đã ngồi xuống — để bàn tay vuốt bám theo từng khung.
   */
  follow(x, y, from = null) {
    const s = this.#view(), k = s.huong < 0 ? -1 : 1, away = this.isCarried(), ref = from || this.headPose(), now = this.headPose();
    const ox = away ? 0 : s.x + this.dropX(), oy = away ? 0 : s.y;
    // về hệ của thân (bỏ phần dời, lật lại theo hướng), bỏ dáng cũ, đặt dáng mới, rồi trả về khung
    const turn = (now.turn - ref.turn) * Math.PI / 180, vx = 200 + (x - ox - 200) * k - ref.x, vy = y - oy - ref.y;
    const nx = now.x + vx * Math.cos(turn) - vy * Math.sin(turn), ny = now.y + vx * Math.sin(turn) + vy * Math.cos(turn);
    return { x: 200 + (nx - 200) * k + ox, y: ny + oy };
  }

  /**
   * ĐƯỜNG VIỀN CỦA ĐẦU (cả tai) trên HÌNH ĐANG VẼ, trong khung con vật (đợt 32): các điểm cách nhau ~1 đơn vị trên viền các hình
   * tô trong đầu (không tính dấu cảm xúc, hình đang ẩn, nét không tô). Bàn tay vuốt đặt mép dưới lên mép trên của chúng.
   */
  crownPoints() {
    const head = this.el && this.el.dau;
    if (!head) return [];
    // NÉT VIỀN tô ra ngoài hình nửa bề dày: mép trên thấy được cao hơn đường hình chừng ấy.
    return outlinePoints(this.svg, head, (el) => !!(this.markEl && this.markEl.contains(el))).map((q) => ({ x: q.x, y: q.y - q.edge }));
  }


  /**
   * MỨC ĐEO do người khác đang đeo cho con vật này (đợt 35): lớn nhất của `rig.s[key]` qua các rig người đã `bandage` /
   * `putCone` nó (`careBy`). Trạng thái ấy nằm ở NGƯỜI (chuỗi của người được lấy mẫu sẵn — `sequence`), con vật chỉ đọc lại.
   */
  careLevel(key) {
    let level = 0;
    for (const rig of this.careBy || []) level = Math.max(level, clamp(+(rig.s && rig.s[key]) || 0, 0, 1));
    return level;
  }

  /* ------------------------------------------------ ĐỢT 38 A — cắt móng, nhỏ mắt, vệ sinh tai, quét chip
   * Người làm GIỮ con vật bằng tay: chân trước được nhấc lên (`petPaw`), cằm được nâng (`petChin`), mắt nhắm lại sau giọt thuốc
   * (`petBlink`), lắc đầu sau khi lau tai (`petShake`, −1…1) là trạng thái của NGƯỜI (như `petWrap`) — con vật đọc lại mỗi lần vẽ
   * (`#careView`) từ những người trong `heldBy38` (rig người ghi vào). Nhờ thế chân / đầu nó chỉ động đúng lúc bàn tay người ở đó, gọi
   * thẳng hay qua `sequence()` đều như nhau. Tập riêng, không dùng `careBy`: người đã băng chân con khác thì `petWrap` của họ vẫn là 1.
   */
  static PAW_LIFT = 100;       // góc treo chân trước lúc được nhấc lên (độ; chìa ra trước, cao ngang vai — thấy rõ trên mép bàn)
  static CHIN_UP = 17;         // đầu ngửa lên bấy nhiêu độ khi được nâng cằm (nhỏ mắt)
  static SHAKE_TURN = 22;      // lắc đầu: biên độ xoay đầu (độ)

  // Trạng thái để VẼ cộng thêm phần người đang giữ con vật làm (đợt 38 A) — không có ai thì chính `s`.
  #careView(s) {
    if (!this.heldBy38 || !this.heldBy38.size) return s;
    let paw = 0, chin = 0, blink = 0, shake = 0;
    for (const rig of this.heldBy38) {
      const q = rig && rig.s;
      if (!q) continue;
      paw = Math.max(paw, clamp(+q.petPaw || 0, 0, 1)); chin = Math.max(chin, clamp(+q.petChin || 0, 0, 1)); blink = Math.max(blink, clamp(+q.petBlink || 0, 0, 1));
      if (Math.abs(+q.petShake || 0) > Math.abs(shake)) shake = clamp(+q.petShake || 0, -1, 1);
    }
    if (!paw && !chin && !blink && !shake) return s;
    const add = { dau: -RigThu.CHIN_UP * chin + RigThu.SHAKE_TURN * shake, dauY: -3 * chin, dauX: 4 * shake, taiL: 1.3 * shake, taiR: -1.3 * shake };
    return new Proxy(s, { get: (o, key) => {
      if (key === 'tnNhac') return pha(o.tnNhac, 1, paw);
      if (key === 'tnGoc') return pha(o.tnGoc, RigThu.PAW_LIFT, paw);
      if (key === 'matY') return Math.max(o.matY, blink);
      if (key in add) return o[key] + add[key];
      return o[key];
    } });
  }

  // Điểm (x, y) trong hệ của phần tử `el` → khung 400 × 330 của con vật: nhân các phép biến đổi từ `el` lên SVG gốc (không qua màn
  // hình — bối cảnh 3D chiếu nghiêng) và KHÔNG gộp danh sách biến đổi (`consolidate` ghi đè thuộc tính; `apDung` còn đọc `translate` của mắt).
  #framePoint(el, x, y) {
    let m = new DOMMatrix();
    for (let node = el; node && node !== this.svg; node = node.parentNode) {
      const list = node.transform && node.transform.baseVal;
      if (!list) continue;
      let own = new DOMMatrix();
      for (let i = 0; i < list.numberOfItems; i++) { const q = list.getItem(i).matrix; own = own.multiply(new DOMMatrix([q.a, q.b, q.c, q.d, q.e, q.f])); }
      m = own.multiply(m);
    }
    const q = new DOMPoint(x, y).matrixTransform(m);
    return { x: q.x, y: q.y };
  }

  /**
   * CHỖ NGƯỜI CHĂM SÓC ĐẶT TAY / DỤNG CỤ (đợt 38 A), trong khung 400 × 330 của con vật, theo dáng ĐANG VẼ: 'paw' (giữa bàn chân trước
   * phía người xem), 'eye' (con mắt phía `side`: −1 trái, 1 phải màn hình), 'ear' (trong gốc tai phía `side`), 'chin' (dưới cằm),
   * 'crown' (đỉnh đầu), 'scruff' (gáy — sau cổ, trên vai), 'back' (giữa lưng).
   */
  carePoint(which, side = 1) {
    if (!this.el || !this.el.dau) return null;
    this.apDung();
    const e = this.el, nv = this.nv, r = nv.dau.r, pick = (a, b) => ((a.x - b.x) * side >= 0 ? a : b);
    if (which === 'paw') return this.#framePoint(e.tnBan, 0, 0);
    if (which === 'eye') return pick(this.#framePoint(e.matL, 0, 0), this.#framePoint(e.matR, 0, 0));
    if (which === 'ear') { const [tx, ty] = nv.taiTam; return pick(this.#framePoint(e.dau, -tx * 0.95, ty - 3), this.#framePoint(e.dau, tx * 0.95, ty - 3)); }
    if (which === 'chin') return this.#framePoint(e.dau, 0, r * 0.84);
    if (which === 'crown') return this.#framePoint(e.dau, 0, -r * 0.8);
    if (which === 'scruff') return this.#framePoint(e.nguc, -nv.dayThan * 0.35, -nv.dayThan * 0.92);
    if (which === 'back') { const ry = +e.thanE.getAttribute('ry') || nv.dayThan; return this.#framePoint(e.thanE, 0, -ry * 0.95); }
    throw new Error(`[character] carePoint: unknown spot ${JSON.stringify(which)} (paw, eye, ear, chin, crown, scruff, back)`);
  }

  /** Số đo cho tools/acting_check.py (đợt 38 A, `set.careProbe`): các phần tử và mức đang vẽ. */
  care38Probe() {
    const e = this.el, v = this.#careView(this.s), level = (key) => Math.max(0, ...[...(this.heldBy38 || [])].map((rig) => clamp(+(rig.s && rig.s[key]) || 0, 0, 1)));
    return { eyes: [e.matL, e.matR], paw: e.tnBan, head: e.dau, blink: +clamp(v.matY, 0, 1).toFixed(3), lift: +level('petPaw').toFixed(3), chin: +level('petChin').toFixed(3),
             shake: +(v.dau - this.s.dau + RigThu.CHIN_UP * level('petChin')).toFixed(2) };
  }

  /**
   * GIỮA ỐNG CHÂN TRƯỚC phía người xem (chỗ quấn băng), trong khung 400 × 330 của con vật: { x, y } — ghép phép biến đổi
   * từ nhóm chân lên SVG gốc, không qua màn hình (bối cảnh 3D chiếu nghiêng). `k`: 0 = khuỷu, 1 = bàn chân.
   */
  legPoint(k = 0.5) {
    if (!this.#legNear) this.apDung();
    const { J, ban } = this.#legNear, x = pha(J.x, ban.x, k), y = pha(J.y, ban.y, k);
    let m = new DOMMatrix();
    for (let node = this.el.tn; node && node !== this.svg; node = node.parentNode) {
      const list = node.transform && node.transform.baseVal, one = list && list.numberOfItems ? list.consolidate() : null;
      if (one) m = new DOMMatrix([one.matrix.a, one.matrix.b, one.matrix.c, one.matrix.d, one.matrix.e, one.matrix.f]).multiply(m);
    }
    const q = new DOMPoint(x, y).matrixTransform(m);
    return { x: q.x, y: q.y };
  }

  /** Đang được bế: hình nằm trong tay một người khác (không trong host của nó). */
  isCarried() { return !!(this.host && this.svg && this.svg.parentNode && this.svg.parentNode !== this.host && this.svg.ownerSVGElement); }

  shotBox(kind = 'full') {
    const { S } = this.#khung(), d = this.nv.dau, k = this.s.huong < 0 ? -1 : 1;
    const s = this.isCarried() ? { ...this.s, x: 0, y: 0 } : { ...this.s, x: this.s.x + this.dropX() };      // đang được bế: không có phần dời (xem apDung)
    const headX = 200 + (S.x + d.dx - 200) * k + s.x, headY = S.y + d.dy + s.y;
    if (kind === 'face') return { x: headX - 66, y: headY - 64, width: 132, height: 132 };
    if (kind !== 'chest' && kind !== 'full') throw new Error(`[character] no shot "${kind}" (available: face, chest, full)`);
    const top = headY - 72, bottom = DAT + 10;
    return { x: 200 + s.x - 125, y: top, width: 250, height: bottom - top };
  }

  /** NGỒI XUỐNG và ở yên trong dáng ngồi. */
  sitDown() { return this.#khep(this.tl(), 0.4, 0, { ngoi: 1 }); }

  /** ĐỨNG DẬY và ở yên trong dáng đứng (mèo vốn nghỉ ở dáng ngồi). Đang nằm thì cũng đứng dậy. */
  standUp() { return this.#khep(this.tl(), this.s.nam > 0.5 ? 0.55 : 0.35, 0, { ngoi: 0, nam: 0, flop: 0 }); }

  /** NẰM XUỐNG và ở yên trong dáng nằm: các động tác sau (vẫy đuôi, gừ gừ, nghiêng đầu…) diễn khi đang nằm. `standUp` để dậy. */
  lieDown() { return this.#khep(this.tl(), 0.6, 0, { nam: 1, ngoi: 0, flop: 0 }); }

  /**
   * NGỦ `dur` giây: nằm xuống (nếu chưa nằm), gục đầu, nhắm mắt, tai thả, thở chậm và sâu, đuôi cuộn vào thân. Xong thì
   * mở mắt, vẫn NẰM (thức dậy tại chỗ). `standUp()` để dậy hẳn.
   */
  sleep(dur = 3) {
    const t = this.tl(), s = this.s;
    t.to(s, { ...LIE, nam: 1, ngoi: 0, duration: s.nam > 0.5 ? 0.2 : 0.6, ease: 'power2.inOut' }, 0);
    t.to(s, { dauY: 16, dauX: 6, dau: -4, matY: 1, taiL: -0.5, taiR: -0.5, duoi: -20, duoiCong: 0.6, cuoi: 0.5, duration: 0.6, ease: 'sine.inOut' }, 0.3);
    // Thở ngủ: chậm (1,6 s một nhịp) và sâu hơn thở thường; đầu nhấp nhô theo.
    for (let a = 0.9; a + 1.6 <= 0.9 + dur; a += 1.6) {
      t.to(s, { tho: 1, dauY: 17.5, duration: 0.8, ease: 'sine.inOut' }, a).to(s, { tho: 0, dauY: 16, duration: 0.8, ease: 'sine.inOut' }, a + 0.8);
    }
    this.#khep(t, 0.5, 0.9 + dur, { nam: 1, flop: 0 });
    return t;
  }

  /** MỆT / ỐM `hold` giây: tai cụp, mắt lờ đờ, đầu cúi thấp, đuôi rủ, thở dài một hơi. Đứng hay nằm đều được. */
  unwell(hold = 2.5) {
    const t = this.tl(), s = this.s;
    t.to(s, { dauY: 10, dau: -3, matY: 0.55, nhinY: 1.2, taiL: -1, taiR: -1, duoi: -65, duoiCong: -0.2, cuoi: -0.3, duration: 0.6, ease: 'sine.inOut' }, 0);
    // Thở dài: một hơi sâu, đầu trĩu xuống thêm rồi thôi.
    t.to(s, { tho: 1, dauY: 13, duration: 0.7, ease: 'sine.inOut' }, 0.7).to(s, { tho: 0, dauY: 10, duration: 0.9, ease: 'sine.inOut' }, 1.4);
    if (hold > 2) this.#chop(t, 0.6 + hold * 0.6);
    this.#khep(t, 0.6, 0.6 + hold);
    return t;
  }

  /**
   * QUAY ĐẦU về một phía và giữ: face('left') · face('right') · face(element) · face(otherRig).
   * Con vật đứng nghiêng nên chỉ có hai hướng.
   */
  face(target = 'right') {
    let side = target === 'left' ? -1 : 1;
    if (target && typeof target === 'object') {
      const box = target.getBoundingClientRect ? target.getBoundingClientRect() : null;
      const dx = (typeof target.centerX === 'function' ? target.centerX() : box.left + box.width / 2) - this.centerX();
      side = dx < 0 ? -1 : 1;
    }
    return this.#khep(this.tl(), 0.3, 0, { huong: side });
  }

  /** Chạy RA khỏi khung và ẩn đi. `to`: 'right' (mặc định) hoặc 'left'. */
  exit(to = 'right', distance = null) {
    const t = this.tl(), s = this.s, dir = to === 'left' ? -1 : 1, x0 = s.x;
    let at = this.#dung(t, 0);
    // Đang quay đầu về phía kia thì QUAY LẠI rồi mới chạy: bản trước cứ thế chạy sang phải — con vật đã
    // `face('left')` là đi giật lùi ra khỏi khung. Xuất phát từ chỗ đang đứng (`x0`), không phải từ giữa.
    if ((s.huong < 0 ? -1 : 1) !== dir) { t.to(s, { huong: dir, duration: 0.22, ease: 'power1.inOut' }, at); at += 0.22; }
    const far = Math.max(60, (dir * (distance > 0 ? distance : this.#offstage(dir)) - x0) * dir);
    const run = this.#pace(far);
    at = this.#di(t, at, run.cycles, run.beat, { ra: false, quang: dir * far, x0, A: run.A, cao: run.lift });
    t.to(s, { mo: 0, duration: 0.2 }, at - 0.2);
    this.#khep(t, 0.2, at, { x: x0 + dir * far, mo: 0, huong: dir });
    return t;
  }

  /* ------------------------------------------------------- động tác chung */

  idle(dur = 4) {
    const t = this.tl(), s = this.s, ck = 2.6, meo = this.nv.loai === 'cat';
    for (let a = 0; a < dur; a += ck) { const d = Math.min(ck, dur - a);
      t.to(s, { tho: 1, duration: d * 0.45, ease: 'sine.inOut' }, a).to(s, { tho: 0, duration: d * 0.55, ease: 'sine.inOut' }, a + d * 0.45); }
    for (let b = nhieu(0.5, 1.2); b < dur - 0.3; b += nhieu(1.6, 3.4)) this.#chop(t, b);
    if (meo) {                                            // mèo: chóp đuôi lượn chậm
      for (let a = 0; a < dur - 0.2; a += 1.4) t.to(s, { duoiCong: (Math.round(a / 1.4) % 2 ? -0.16 : 0.16), duration: Math.min(1.4, dur - a), ease: 'sine.inOut' }, a);
    } else this.#vay(t, 0, Math.max(2, Math.floor(dur / 0.55)), 7, dur / Math.max(2, Math.floor(dur / 0.55)));
    if (dur > 2.4) {                                      // giật tai một cái, liếc mắt
      const a = dur * 0.45, tai = ngau() < 0.5 ? 'taiL' : 'taiR';
      const N = this.NGHI;                                  // mọi thứ trả về tư thế nghỉ của con vật, không về 0
      t.to(s, { [tai]: 0.9, duration: 0.08 }, a).to(s, { [tai]: N[tai], duration: 0.2 }, a + 0.1);
      t.to(s, { nhinX: N.nhinX + 2, dau: N.dau + 3, duration: 0.25, ease: 'power2.out' }, a + 0.4).to(s, { nhinX: N.nhinX, dau: N.dau, duration: 0.35, ease: 'power2.inOut' }, a + 1.3);
    }
    t.to(s, { duoi: this.NGHI.duoi, duoiCong: this.NGHI.duoiCong, duration: 0.2 }, dur - 0.2);
    return t;
  }

  tiltHead() {
    const t = this.tl(), s = this.s;
    t.to(s, { dau: 20, dauX: 4, taiL: 0.9, taiR: 0.6, nhinY: -0.6, cuoi: 0.2, duration: 0.3, ease: 'back.out(1.6)' }, 0);
    this.#chop(t, 0.55);
    t.to(s, { dau: -14, dauX: -3, taiL: 0.5, taiR: 0.9, duration: 0.35, ease: 'power2.inOut' }, 1.0);
    this.#chop(t, 1.5);
    this.#khep(t, 0.4, 1.9);
    return t;
  }

  /* ------------------------------------------------ TRIỆU CHỨNG, CHĂM SÓC */

  /**
   * GÃI NGỨA: ngồi xuống, co chân sau phía người xem lên cổ gãi lia lịa `times` nhịp, đầu nghiêng về phía chân, mắt lim
   * dim — ngứa da, ve rận. Chân sau chibi ngắn không tới tai: nó gãi ở cổ, nhìn vẫn ra "gãi tai".
   */
  scratchItch(times = 8) {
    const t = this.tl(), s = this.s, nv = this.nv, C = nv.chanS;
    t.to(s, { ngoi: 1, duration: 0.3, ease: 'power2.inOut' }, 0);
    // Đích của bàn chân: cổ, ngay dưới tai — tính ở dáng NGỒI (xem #khung); khớp chân tự kéo về trong tầm với.
    const T = nv.chanT, shoulderY = Math.min(nv.S0.y, DAT - T.rong * 0.36 - 4 - 0.96 * (T.a + T.b)), neck = { x: nv.S0.x - 9 + nv.dau.dx * 0.35, y: shoulderY + nv.dau.dy * 0.45 };
    const footX = neck.x - (nv.H0.x + 52), footY = (DAT - C.rong * 0.36) - neck.y;
    t.to(s, { snX: footX, snY: footY, dau: 22, dauX: -9, dauY: 9, matY: 0.55, cuoi: 0.6, mieng: 0.25, luoi: nv.loai === 'dog' ? 0.6 : 0, taiR: -0.4, duration: 0.3, ease: 'power2.out' }, 0.2);
    for (let i = 0; i < times * 2; i++) t.to(s, { snY: footY + (i % 2 ? 10 : -8), snX: footX + (i % 2 ? -5 : 4), dau: i % 2 ? 19 : 25, duration: 0.07, ease: 'sine.inOut' }, 0.5 + i * 0.07);
    const end = 0.5 + times * 0.14;
    this.#khep(t, 0.4, end);
    return t;
  }

  /**
   * ĐI KHẬP KHIỄNG: một chân trước co lên không dám chạm đất, đầu và ngực chúi xuống mỗi bước, tai cụp, đuôi rủ — đau
   * chân, xương khớp. `limp()` bước tại chỗ; `limp(4, 120)` đi thật 120 đơn vị (như `walk`).
   */
  limp(buoc = 4, quang = 0) {
    const t = this.tl(), s = this.s, x0 = s.x;
    let at = this.#dung(t, 0);
    const held = s.huong < 0 ? -1 : 1, dir = quang < 0 ? -1 : quang > 0 ? 1 : held;
    if (dir !== held) { t.to(s, { huong: dir, duration: 0.22, ease: 'power1.inOut' }, at); at += 0.22; }
    t.to(s, { tnNhac: 1, tnGoc: 62, taiL: -0.7, taiR: -0.7, cuoi: -0.2, duoi: -45, matY: 0.25, duration: 0.25, ease: 'power2.out' }, at);
    const chuKy = quang ? Math.max(2, Math.round(Math.abs(quang) / 32)) : buoc / 2;
    at = this.#di(t, at + 0.15, chuKy, 0.65, { quang, x0, A: 10, cao: 7, bob: 3.2 });
    this.#khep(t, 0.4, at, quang ? { x: x0 + quang, huong: dir } : {});
    if (dir !== held) t.to(s, { huong: held, duration: 0.22, ease: 'power1.inOut' }, '>');
    return t;
  }

  // ĐỢT 40 C — THÚ Ở PHÒNG KHÁM: sợ run trên bàn khám, vùng vẫy trong tay người bế, lừ đừ sau thuốc mê, cào cái loa chống liếm.

  /**
   * SỢ RUN Ở PHÒNG KHÁM `hold` giây (khác `tremble`: đó là RUN — còn đây là cả DÁNG SỢ rồi mới run): thụp sát bàn, vai rụt lại, tai ép
   * hẳn ra sau, đuôi cụp giữa hai chân, mắt long lanh mở TO ngước lên, miệng hé rên khẽ, giọt mồ hôi lạnh trên đầu; cả người rung nhanh,
   * nhỏ (0,05 s một nhịp — ở 30 khung / giây là 3 khung một chu kỳ, không bị lệch pha) suốt lúc ấy. Thấy rõ ở ~1 khung / giây: thấp hơn hẳn dáng đứng, mắt to, tai ra sau.
   */
  shiverAtVet(hold = 2) {
    const t = this.tl(), s = this.s;
    const up = this.#dung(t, 0);
    const pose = { truocY: 21, sauY: 24, truocX: -6, dauY: 15, dauX: -7, dau: 8, taiL: -1.9, taiR: -1.9, dongTu: 1.9, matY: -0.2, nhinY: -1.7, lanh: 1, cuoi: -1, mieng: 0.12, ...this.#duoiCua('scared') };
    t.to(s, { ...pose, duration: 0.35, ease: 'power2.out' }, up);
    const from = up + 0.35;
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, 'sweat', from, Math.max(0.4, hold - 0.6));
    // rung: lệch qua lại ~3 đơn vị, 0,05 s một nhịp, ngực nảy lên xuống nửa đơn vị, tai run theo
    for (let a = from, i = 0; a < from + hold - 1e-6; a += 0.05, i++) {
      const g = i % 2 ? -1 : 1;
      t.to(s, { sauX: g * 3, truocX: pose.truocX - g * 2.6, dauX: pose.dauX - g * 1.4, truocY: pose.truocY + (i % 4 < 2 ? 1 : -1), taiL: pose.taiL + g * 0.12, taiR: pose.taiR - g * 0.12, duration: 0.05, ease: 'none' }, a);
    }
    // rên khẽ: miệng hé ra khép lại chậm (0,5 s) — vẫn thấy được dưới lúc rung
    for (let a = from + 0.1, i = 0; a + 0.5 <= from + hold; a += 0.5, i++) t.to(s, { mieng: i % 2 ? 0.05 : 0.3, duration: 0.5, ease: 'sine.inOut' }, a);
    this.#khep(t, 0.45, from + hold);
    return t;
  }

  /**
   * VÙNG VẪY `hold` giây: đang được BẾ (`carry` của rig người) thì bốn chân đạp trong không khí, thân vặn qua lại, đầu quay đi, miệng kêu;
   * người bế giữ chặt — hai tay lắc theo (con vật ghi `vung`, `rig-svg.js` đọc ở `#placeCarried` / `apDung` của người). Đứng dưới sàn thì
   * LẶN NGƯỜI: bàn chân đứng yên, thân và đầu ngoáy qua lại. `{ carried: true }` báo đang trong tay (tools/scene.py tự thêm; lúc dựng
   * bước, hình con vật có thể chưa nằm trong tay — như `lick`).
   */
  struggle(hold = 1.6, { carried = null } = {}) {
    const t = this.tl(), s = this.s, held = carried === null ? this.isCarried() : !!carried, dog = this.nv.loai === 'dog', cat = this.nv.loai === 'cat';
    const up = held ? 0 : this.#dung(t, 0);
    t.to(s, { taiL: -1.5, taiR: -1.5, dongTu: 1.8, matY: -0.1, nhinX: -1.5, nhinY: -0.4, cuoi: -0.8, mieng: 0.5, dau: 20, dauX: -6, ...this.#duoiCua('scared'), duration: 0.25, ease: 'power2.out' }, up);
    if (RigThu.AUTO_MARKS && !held) markTweens(t, this.m, '!', up, Math.max(0.4, hold - 0.6));        // trong tay người bế: dấu "!" đè lên mặt người ấy — bỏ
    const half = 0.14, n = Math.max(2, Math.round((hold - 0.25) / half));
    for (let i = 0; i < n; i++) {
      const a = up + 0.25 + i * half, g = i % 2 ? -1 : 1;
      const body = { truocX: g * 9, sauX: -g * 9, cong: i % 2 ? 0.6 : 0.05, dau: 20 + g * 18, dauX: -6 + g * 5, mieng: i % 3 ? 0.55 : 0.3, duration: half, ease: 'sine.inOut' };
      if (held) Object.assign(body, { tnNhac: 1, txNhac: 1, tnGoc: 50 + g * 45, txGoc: 50 - g * 45, snY: g > 0 ? 24 : 2, sxY: g > 0 ? 2 : 24, snX: g * 10, sxX: -g * 10, vung: g });
      else Object.assign(body, { sauX: -g * 10, truocX: g * 9 });
      if (cat) body.duoi = g * 40;
      t.to(s, body, a);
    }
    this.#khep(t, 0.35, up + 0.25 + n * half);
    return t;
  }

  /**
   * LỪ ĐỪ SAU THUỐC MÊ `hold` giây: nằm (đang nằm thì giữ) hay ngồi, đầu gục xuống rồi giật lên, tai cụp, mắt hé một nửa chớp thật chậm,
   * con ngươi nhỏ, thân đung đưa chậm, dấu chóng mặt trên đầu — chưa tỉnh thuốc. Đầu rũ SÂU: đọc được ở ~1 khung / giây.
   */
  groggy(hold = 2.4) {
    const t = this.tl(), s = this.s, N = this.NGHI, dog = this.nv.loai === 'dog', lying = s.nam > 0.5;
    let at = 0;
    if (!lying) { t.to(s, { ngoi: 1, duration: 0.35, ease: 'power2.inOut' }, 0); at = 0.35; }
    const tail = dog ? { duoi: -70, duoiCong: -0.2 } : this.nv.loai === 'cat' ? { duoi: N.duoi - 30, duoiCong: 0.25 } : {};
    t.to(s, { dauY: 25, dau: 15, dauX: 5, taiL: -1.1, taiR: -1.1, matY: 0.62, nhinY: 1.4, dongTu: 0.75, cuoi: -0.2, mieng: dog ? 0.1 : 0, luoi: dog ? 0.25 : 0, ...tail, duration: 0.5, ease: 'sine.inOut' }, at);
    const from = at + 0.5;
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, 'dizzy', from, Math.max(0.5, hold - 0.4));
    // gật gù: đầu sụp dần (0,9 s), giật lên một cái (0,18 s), rũ lại (0,4 s) — chu kỳ 1,5 s
    let end = from + hold + 1.2;                                // chu kỳ gật cuối có thể dài quá `hold`: khép về nghỉ SAU nó (không thì tween chồng lên `#khep`)
    for (let a = from, i = 0; a < from + hold - 0.3; a += 1.5, i++) {
      end = Math.max(end, a + 1.5);
      t.to(s, { dauY: 34, dau: 27, dauX: 6, duration: 0.9, ease: 'sine.in' }, a)
       .to(s, { dauY: 28, dau: 8, dauX: 3, duration: 0.18, ease: 'power2.out' }, a + 0.9)
       .to(s, { dauY: 25, dau: 15, dauX: 5, duration: 0.42, ease: 'sine.inOut' }, a + 1.08);
    }
    // chớp thật chậm: nhắm hẳn 0,5 s, hé lại 0,6 s — mỗi 1,3 s
    for (let a = from + 0.2; a < from + hold - 0.4; a += 1.3) t.to(s, { matY: 0.97, duration: 0.5, ease: 'sine.in' }, a).to(s, { matY: 0.62, duration: 0.6, ease: 'sine.out' }, a + 0.55);
    // đung đưa chậm (nằm: ít hơn)
    const sway = lying ? 1.6 : 3.2;
    for (let a = from, i = 0; a < from + hold; a += 0.8, i++) t.to(s, { truocX: i % 2 ? -sway : sway, sauX: i % 2 ? sway * 0.4 : -sway * 0.4, duration: 0.8, ease: 'sine.inOut' }, a);
    this.#khep(t, 0.5, end);
    return t;
  }

  // Góc treo chân trước (`tnGoc`) để bàn chân chạm VÀNH loa (đợt 40 C): vành là elip 70 × 63 quanh tâm đầu, trong hệ của nhóm đầu — tính theo
  // dáng đầu và vai đã định (`pose`: truocX/Y, dau, dauX/Y), thử từng góc, lấy góc có đầu chân sát vành nhất ở NỬA DƯỚI của vành.
  #coneAngle(pose) {
    const nv = this.nv, T = nv.chanT, dai = (T.a + T.b) * 0.8, hs = nv.headScale || 1, dd = nv.dau;
    const S = { x: nv.S0.x + (pose.truocX || 0), y: nv.S0.y + (pose.truocY || 0) }, R = { x: S.x - 1, y: S.y + 4 };
    const head = { x: S.x + dd.dx + (pose.dauX || 0), y: S.y + dd.dy + (pose.dauY || 0) }, rot = -(pose.dau || 0) * RAD;
    let best = { g: 80, miss: Infinity };
    for (let g = 20; g <= 170; g += 1) {
      const tip = { x: R.x + dai * Math.sin(g * RAD), y: R.y + dai * Math.cos(g * RAD) };
      const dx = (tip.x - head.x) / hs, dy = (tip.y - head.y) / hs, px = dx * Math.cos(rot) - dy * Math.sin(rot), py = dx * Math.sin(rot) + dy * Math.cos(rot);
      const miss = Math.abs(Math.hypot(px / 70, py / 63) - 1.1) + (py < 0 ? 1 : 0);        // 1,1: đầu chân hơi NGOÀI vành — vành vẽ đè lên chân, ra ngoài một chút thì bàn chân còn thấy
      if (miss < best.miss) best = { g, miss };
    }
    return best.g;
  }

  /**
   * CÀO LOA `times` lượt (cần ĐANG ĐEO loa chống liếm — `wear('cone')` / `createPet({ wear: ['cone'] })` / sau `putCone` của người): đứng
   * dậy, giơ chân trước cào vào MÉP loa quanh đầu (ba nhát), lắc đầu lắc tai như muốn hất ra; hết `times` lượt thì bỏ cuộc — hạ chân,
   * ngồi xuống, mặt buồn, đầu gục trong cái loa — giữ gần 1,5 s rồi đứng lại.
   */
  pawAtCone(times = 3) {
    if (!(this.wearing.has('cone') || this.coneAsked || this.careLevel('petCone') > 0.5)) throw new Error('[character] pawAtCone: the pet is not wearing the cone — wear("cone") or createPet({ wear: ["cone"] }), or let a person putCone(pet) first');
    const t = this.tl(), s = this.s, N = this.NGHI, n = clamp(Math.round(times), 1, 6), rabbit = this.nv.loai === 'rabbit';
    let at = this.#dung(t, 0);
    const lean = { truocY: 4, truocX: 2, dauY: 12, dauX: -4, dau: 0 }, g0 = this.#coneAngle(lean);
    t.to(s, { ...lean, tnNhac: 1, tnGoc: g0, taiL: -0.5, taiR: -0.5, matY: 0.25, cuoi: -0.5, nhinY: 0.6, duration: 0.35, ease: 'power2.out' }, at);
    at += 0.35;
    for (let i = 0; i < n; i++) {
      // ba nhát cào dọc vành (chân quét lên xuống ±11°), đầu nghiêng theo
      for (let j = 0; j < 3; j++) t.to(s, { tnGoc: g0 + (j % 2 ? -16 : 16), dau: j % 2 ? -3 : 3, duration: 0.16, ease: 'sine.inOut' }, at + j * 0.16);
      at += 0.52;
      // lắc đầu: hai cú sang hai bên, tai bay theo — loa lắc cùng đầu
      for (let j = 0; j < 4; j++) t.to(s, { dau: j % 2 ? -17 : 17, dauX: lean.dauX + (j % 2 ? -4 : 4), taiL: j % 2 ? -1.3 : 0.4, taiR: j % 2 ? 0.4 : -1.3, tnGoc: g0 - 6, duration: 0.11, ease: 'sine.inOut' }, at + j * 0.11);
      t.to(s, { dau: 0, dauX: lean.dauX, tnGoc: g0, taiL: -0.5, taiR: -0.5, duration: 0.14, ease: 'sine.out' }, at + 0.44);
      at += 0.6;
    }
    // bỏ cuộc: hạ chân, ngồi, buồn
    t.to(s, { tnNhac: 0, tnGoc: 0, truocY: 0, truocX: 0, duration: 0.35, ease: 'power2.inOut' }, at);
    t.to(s, { ngoi: 1, ...RigThu.EXPRESSIONS.sad, ...this.#duoiCua('sad'), dauY: 13, dau: 8, dauX: 0, duration: 0.5, ease: 'sine.inOut' }, at + 0.1);
    at += 0.6;
    t.to(s, { tho: 1, duration: 0.7, ease: 'sine.inOut' }, at + 0.1).to(s, { tho: 0, duration: 0.7, ease: 'sine.inOut' }, at + 0.8);
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, 'sweat', at, 0.9);
    at += 1.5;
    this.#khep(t, 0.5, at, { ngoi: s.ngoi });
    return t;
  }

  /**
   * RUN SỢ `hold` giây: thụp thấp người, tai ép ra sau, đuôi cụp giữa hai chân, mắt mở to — sợ đi khám, sợ tiếng pháo.
   * Người rung bần bật suốt lúc ấy.
   */
  tremble(hold = 2) {
    const t = this.tl(), s = this.s, N = this.NGHI, dog = this.nv.loai === 'dog';
    // Đứng dậy (mèo nghỉ ở dáng ngồi) rồi thụp xuống; đuôi CỤP: chó gỡ độ cuộn của đuôi, mèo đuôi dài thì vòng sát
    // sàn ra sau chứ không chọc xuống dưới nền.
    const up = this.#dung(t, 0);
    t.to(s, { truocY: 9, sauY: 12, dauY: 9, dauX: -4, dau: 6, taiL: -1.6, taiR: -1.6, duoi: dog ? -112 : -84, duoiCong: dog ? -1.1 : 0.45, dongTu: 1.7, nhinY: -0.8, cuoi: -0.6, mieng: 0,
              duration: 0.3, ease: 'power2.out' }, up);
    // Run: lệch qua lại 1,3 đơn vị, 0,045 s một nhịp — nhanh hơn mọi nhịp thở hay bước chân, đọc ngay ra "run".
    for (let a = up + 0.3, i = 0; a < up + 0.3 + hold; a += 0.045, i++) t.to(s, { sauX: i % 2 ? -1.3 : 1.3, truocX: i % 2 ? 1 : -1, dauX: -4 + (i % 2 ? 1 : -1), duration: 0.045, ease: 'none' }, a);
    this.#chop(t, up + 0.3 + hold * 0.55);
    this.#khep(t, 0.45, up + 0.3 + hold, { dongTu: N.dongTu });
    return t;
  }

  // Cúi đầu xuống cái bát trước mặt (ăn, uống): dáng chung — trả về thời điểm đã cúi xong.
  #toBowl(t) {
    const s = this.s, nv = this.nv, at = this.#dung(t, 0);
    // Mõm xuống tới miệng bát trên sàn (cao ≈ 18 đơn vị): vai hạ (chân trước khuỵu) và đầu thò ra trước. Độ cúi tính theo
    // hình thể từng loài — một con số chung thì mèo (đầu thấp hơn chó) cúi lút đầu xuống dưới nền.
    this.bowlDip = DAT - 30 - (nv.S0.y + 20 + nv.dau.dy + nv.mom.y * (nv.headScale || 1));
    t.to(s, { truocY: 20, dauX: nv.dau.dx + 4, dauY: this.bowlDip, dau: 18, taiL: 0.2, taiR: 0.2, nhinY: 1.6, matY: 0.3, cuoi: 0.5, duration: 0.4, ease: 'power2.inOut' }, at);
    return at + 0.4;
  }

  /** ĂN `dur` giây: cúi xuống bát (đạo cụ `bowl`), nhai từng miếng, đầu nhấp nhô; chó vẫy đuôi chầm chậm. */
  eat(dur = 2) {
    const t = this.tl(), s = this.s, at = this.#toBowl(t);
    // Đợt 36: mỗi miếng há rõ (`gape`) — nhịp 0,35 s thay 0,2 s, hàm hạ thấy được ở góc trung.
    for (let a = at, i = 0; a + 0.35 <= at + dur + 1e-6; a += 0.35, i++) t.to(s, { mieng: i % 2 ? 0.05 : 0.4, gape: i % 2 ? 0 : 0.6, dauY: this.bowlDip + (i % 2 ? 0 : 3), duration: 0.35, ease: 'sine.inOut' }, a);
    if (this.nv.loai === 'dog') this.#vay(t, at, Math.max(2, Math.floor(dur / 0.3)), 18, 0.3, 10);
    this.#khep(t, 0.4, at + dur);
    return t;
  }

  /** UỐNG NƯỚC `dur` giây: cúi xuống bát, lưỡi liếm nước từng nhịp. */
  drink(dur = 2) {
    const t = this.tl(), s = this.s, at = this.#toBowl(t);
    for (let a = at, i = 0; a + 0.16 <= at + dur; a += 0.16, i++) t.to(s, { luoi: i % 2 ? 0.1 : 0.9, mieng: i % 2 ? 0.1 : 0.3, dauY: this.bowlDip + (i % 2 ? 0 : 2), duration: 0.16, ease: 'sine.inOut' }, a);
    this.#khep(t, 0.4, at + dur);
    return t;
  }

  /** HO `times` tiếng: rướn cổ ra trước, mỗi tiếng ho ngực giật, miệng mở, mắt nhắm lại — bệnh hô hấp. */
  cough(times = 3) {
    const t = this.tl(), s = this.s;
    t.to(s, { dauX: 8, dauY: 8, dau: 8, taiL: -0.6, taiR: -0.6, cuoi: -0.3, duration: 0.25, ease: 'power2.out' }, 0);
    for (let i = 0; i < times; i++) {
      const a = 0.3 + i * 0.5;
      t.to(s, { truocY: 5, sauY: 2, dauY: 4, duration: 0.08, ease: 'power2.in' }, a)                                         // lấy hơi
       .to(s, { truocY: -3, sauY: -1, dauY: 13, dauX: 12, mieng: 0.75, matY: 0.85, duration: 0.1, ease: 'power3.out' }, a + 0.08)    // ho
       .to(s, { truocY: 0, sauY: 0, dauY: 8, dauX: 8, mieng: 0.05, matY: 0.2, duration: 0.25, ease: 'sine.inOut' }, a + 0.2);
    }
    this.#khep(t, 0.4, 0.4 + times * 0.5);
    return t;
  }

  /** HÁ MIỆNG `hold` giây: ngẩng cằm, há to — cho bác sĩ khám răng (`examine(pet, 'teeth')` của rig người). */
  openMouth(hold = 1.2) {
    const t = this.tl(), s = this.s;
    // Đợt 36: há LỚN (`gape`) — hàm dưới hạ hẳn, thấy lưỡi, răng nanh; giữ suốt `hold` (há ~0,9 ở giữa, không khép lại giữa chừng).
    t.to(s, { dau: -10, dauY: -3, mieng: 0.95, gape: 1, luoi: 0.25, matY: 0.3, taiL: 0.3, taiR: 0.3, duration: 0.3, ease: 'power2.out' }, 0);
    t.to(s, { mieng: 0.85, gape: 0.9, duration: hold * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.3);
    this.#khep(t, 0.35, 0.3 + hold);
    return t;
  }

  /**
   * DỤI VÀO CHÂN (người đứng cạnh): đuôi dựng cong, đầu và má dụi qua dụi lại, thân lắc theo, mắt lim dim — làm nũng,
   * mừng chủ. Đặt con vật sát chân người ấy.
   */
  rub(times = 4) {
    const t = this.tl(), s = this.s;
    const at = this.#dung(t, 0);
    t.to(s, { duoi: 34, duoiCong: 0.7, matY: 0.75, cuoi: 1, taiL: 0.2, taiR: 0.2, duration: 0.3, ease: 'power2.out' }, at);
    for (let i = 0; i < times * 2; i++) {
      const g = i % 2 ? -1 : 1;
      t.to(s, { dau: g * 13, dauX: g * 5, dauY: 3, truocX: g * 4, sauX: -g * 3, tho: i % 2 ? 0 : 1, duration: 0.24, ease: 'sine.inOut' }, at + 0.3 + i * 0.24);
    }
    this.#khep(t, 0.4, at + 0.3 + times * 0.48);
    return t;
  }

  /**
   * CHẠY NHẶT BÓNG: chạy ra `distance` đơn vị về phía đang quay mặt (bóng do người `throwBall` ném), cúi ngậm quả
   * bóng, quay lại chạy về chỗ cũ, đứng vẫy đuôi khoe bóng rồi nhả. Đi cặp với `throwBall` của người: chạy `delay` giây
   * sau khi bắt đầu (đợi bóng bay).
   */
  fetch(distance = 260, { delay = 0.7 } = {}) {
    const t = this.tl(), s = this.s, x0 = s.x, dir = s.huong < 0 ? -1 : 1, d = Math.max(60, distance);
    let at = this.#dung(t, 0);
    t.to(s, { taiL: 0.9, taiR: 0.9, cuoi: 1, mieng: 0.4, luoi: 0.6, nhinX: dir * 2, duration: 0.25 }, at);
    at = Math.max(at, delay);
    const run = this.#pace(d);
    at = this.#di(t, at, run.cycles, run.beat, { ra: false, quang: dir * d, x0, A: run.A, cao: run.lift });
    // Cúi ngậm bóng.
    t.to(s, { truocY: 14, dauX: 18, dauY: 34, dau: 14, mieng: 0.6, duration: 0.25, ease: 'power2.in' }, at);
    t.set(s, { ballMouth: 1 }, at + 0.25);
    t.to(s, { truocY: 0, dauX: 0, dauY: 0, dau: 0, mieng: 0.3, duration: 0.25, ease: 'power2.out' }, at + 0.28);
    at += 0.55;
    t.to(s, { huong: -dir, duration: 0.22, ease: 'power1.inOut' }, at); at += 0.22;
    at = this.#di(t, at, run.cycles, run.beat, { vao: false, quang: -dir * d, x0: x0 + dir * d, A: run.A, cao: run.lift });
    t.to(s, { huong: dir, duration: 0.22, ease: 'power1.inOut' }, at); at += 0.22;
    at = this.#vay(t, at, 8, 40, 0.11);
    t.set(s, { ballMouth: 0 }, at);
    this.#khep(t, 0.35, at, { x: x0, huong: dir });
    return t;
  }

  // ĐỢT 40 A
  /* ------------------------------------------------ ĐỢT 40 A — sáu động tác của CHÓ
   * chổng mông rủ chơi (`playBow`), tru (`howl`), đào đất (`dig`), tha đồ chơi (`carryToy`), dựa vào chân người (`leanOnLeg`) và kéo co
   * (`tugOfWar` — đi cặp với `pullToy` của rig người). Đồ chơi: kênh `toy` (trong mõm), `toyF` (đã nhả xuống sàn); sóng tru `howl`; đất `dirt`. */
  static TOY_KINDS = { rope: 1, bone: 2, squeaky: 2 };   // tên → loại đồ chơi (1 dây thừng, 2 khúc xương)
  // KÉO CO: thế chân CHỐNG (cố định suốt lúc kéo — bàn chân không trượt) và hai thế thân: A = nó giật ngược lại (ngả ra sau), B = bị người kéo tới (chúi theo dây).
  static TUG_STANCE = { tnX: 12, txX: 8, snX: -12, sxX: -6, toy: 1, mieng: 0, matY: 0.45, cuoi: 0.2, taiL: -0.3, taiR: -0.3, duoi: 20, nhinY: 0 };
  static TUG_A = { truocX: -13, sauX: -9, truocY: 9, sauY: 5, dauY: 21, dauX: 9 };
  static TUG_B = { truocX: 2, sauX: 1, truocY: 5, sauY: 3, dauY: 21, dauX: 15 };
  static TUG_HALF = 0.45;      // giây mỗi nhịp kéo (một lần giật hay một lần bị lôi) — người chấm xem thưa (~1 khung / giây) thấy được cả hai thế
  static TUG_ROPE = { along: 0.15, reach: 0.14 };   // × chiều cao người: dây dài ngang chừng ấy từ tay tới mõm; tay người cầm dây ở trước người chừng ấy — mõm cách giữa người `along + reach`
  static LEAN_EDGE = 0.085;    // dựa chân: ngực con chó nằm cách giữa người chừng ấy × chiều cao người (mép ngoài ống chân ~0,09 — ép sát chân)

  // Số đo của người `person` từ phía con vật: x giữa người trên màn hình, chiều cao người (đơn vị khung của con vật), tỉ lệ px / đơn vị khung của con vật.
  #personMetrics(person, name) {
    const frame = this.svg.getBoundingClientRect(), scale = Math.min(frame.width / KHUNG.w, frame.height / KHUNG.h) || 1;
    const real = person && person.live ? person.live : person;        // mỏ neo của `conversation()` ({ centerX, live }) — cỡ lấy từ người thật
    const node = real && real.svg ? real.svg : real, box = node && node.getBoundingClientRect ? node.getBoundingClientRect() : null;
    const cx = person && typeof person.centerX === 'function' ? person.centerX() : box ? box.left + box.width / 2 : null;
    if (cx === null || !box) throw new Error(`[character] ${name}(person): needs a person rig (createCharacter(...).rig) or an element`);
    const unit = Math.min(box.width / 400, box.height / 470);        // khung người 400 × 470 (rig-svg.js)
    return { cx, H: unit * 470 * 0.96, scale };
  }

  // Quay về phía người (`side`: 1 phải màn hình, −1 trái) — thêm vào `t` tại `at`; trả về thời điểm xong.
  #quayVe(t, at, side) {
    if ((this.s.huong < 0 ? -1 : 1) === side) return at;
    t.to(this.s, { huong: side, duration: 0.22, ease: 'power1.inOut' }, at);
    return at + 0.22;
  }

  // Bước `dx` đơn vị khung (có dấu: + sang phải màn hình) tới chỗ đứng; trả về thời điểm xong. Dưới 3 đơn vị thì khỏi đi.
  #buocToi(t, at, dx, x0) {
    if (Math.abs(dx) < 3) return at;
    return this.#di(t, at, Math.max(2, Math.round(Math.abs(dx) / 40)), 0.5, { quang: dx, x0 });
  }
  #buocThoiGian(dx) { return Math.abs(dx) < 3 ? 0 : Math.max(2, Math.round(Math.abs(dx) / 40)) * 0.5; }

  // Như `#di` nhưng cộng thêm `add` (kênh → lượng) lên dáng bước: đầu ngẩng, đuôi dựng, ngực ưỡn khi tha đồ chơi đi (`#di` ghi đè các kênh `truocY`, `sauY`,
  // `dauY`, `duoi` mỗi khung, nên không đặt được dáng bằng tween riêng).
  #diThem(t, at, chuKy, h, { quang = 0, x0 = 0, A = 15, cao = 10 } = {}, add = {}) {
    const s = this.s, bao = (c) => mem(c / 0.5) * mem((chuKy - c) / 0.5);
    const M = 60, n = Math.round(chuKy * M), X = [0];
    for (let i = 1; i <= n; i++) X.push(X[i - 1] + (2 * A / 0.6) * bao(i / M) / M);
    const tiLe = quang ? Math.abs(quang) / X[n] : 0, dau = quang < 0 ? -1 : 1;
    const pr = { _c: 0, get c() { return this._c; }, set c(v) {
      this._c = v;
      const a = bao(v), step = this.owner.#buoc(v, a, A * (tiLe ? clamp(tiLe, 0.5, 1.35) : 1), cao);
      for (const k of Object.keys(add)) step[k] = (step[k] || 0) + add[k] * Math.min(1, a * 3);
      Object.assign(s, step);
      if (quang) { const q = clamp(v, 0, chuKy) * M, i = Math.min(n - 1, Math.floor(q)); s.x = x0 + dau * tiLe * (X[i] + (X[i + 1] - X[i]) * (q - i)); }
    } };
    pr.owner = this;
    t.to(pr, { c: chuKy, duration: chuKy * h, ease: 'none' }, at);
    return at + chuKy * h;
  }

  /**
   * CHỔNG MÔNG RỦ CHƠI (chó): hai chân trước duỗi dài ra trước, ngực sát sàn, mông nhổm cao, đuôi dựng vẫy nhanh, miệng há như sắp sủa — "chơi
   * với tao đi" — giữ `hold` giây (0,6…6), hai tiếng sủa ngắn. Rồi đứng dậy.
   */
  playBow(hold = 1.2) {
    this.#only('playBow', ['dog']);
    const t = this.tl(), s = this.s, h = clamp(+hold || 1.2, 0.6, 6);
    let at = this.#dung(t, 0);
    t.to(s, { truocY: 33, truocX: 8, sauY: -16, sauX: -2, tnX: 34, txX: 32, dauY: 12, dauX: 4, dau: 8, cuoi: 1, mieng: 0.6, gape: 0.35, luoi: 0.9, matY: 0.2, taiL: 0.9, taiR: 0.9,
              duoi: 34, duoiCong: 0.5, duration: 0.4, ease: 'power2.out' }, at);
    at += 0.4;
    const beats = Math.max(6, Math.round(h / 0.1));
    this.#vay(t, at, beats, 40, h / beats, 34);                                                    // đuôi vẫy nhanh
    for (let i = 0; i < beats; i++) t.to(s, { sauX: i % 2 ? -5 : 1, duration: h / beats, ease: 'sine.inOut' }, at + i * h / beats);      // lắc mông theo
    for (const f of h > 1.6 ? [0.15, 0.62] : [0.3]) {
      t.to(s, { mieng: 0.95, gape: 0.8, sua: 0.8, dauY: 8, dau: 4, duration: 0.12, ease: 'power2.out' }, at + h * f)
       .to(s, { mieng: 0.6, gape: 0.35, sua: 0, dauY: 12, dau: 8, duration: 0.25, ease: 'power2.in' }, at + h * f + 0.3);
    }
    at += h;
    this.#khep(t, 0.4, at);
    return t;
  }

  /**
   * TRU (chó): ngồi, ngửa đầu hết cỡ — mõm hướng lên trời, miệng tròn như chữ O, mắt nhắm —, ngực phập phồng, và `hold` giây (0,8…8) tiếng tru dài: ba
   * đường lượn sóng bay lên từ mõm (như vạch tiếng sủa của `bark` nhưng hướng lên và uốn lượn). Rồi hạ đầu xuống, đứng dậy.
   */
  howl(hold = 1.6) {
    this.#only('howl', ['dog']);
    const t = this.tl(), s = this.s, h = clamp(+hold || 1.6, 0.8, 8);
    t.to(s, { ngoi: 1, duoi: -22, cuoi: 0.2, taiL: -0.2, taiR: -0.2, duration: 0.45, ease: 'back.out(1.2)' }, 0);
    let at = 0.45;
    t.to(s, { dau: -38, dauY: -9, dauX: 7, truocY: -4, mieng: 0.7, gape: 0.6, matY: 1, luoi: 0, howl: 1, duration: 0.6, ease: 'power2.out' }, at);
    at += 0.6;
    t.fromTo(s, { howlT: 0 }, { howlT: h * 1.1, duration: h, ease: 'none', immediateRender: false }, at);
    for (let a = at, i = 0; a < at + h - 0.2; a += 0.55, i++) {            // ngực phập phồng, đầu rung nhẹ theo hơi tru
      t.to(s, { tho: i % 2 ? 0 : 1, dau: i % 2 ? -38 : -42, dauY: i % 2 ? -9 : -11, duration: 0.55, ease: 'sine.inOut' }, a);
    }
    at += h;
    t.to(s, { howl: 0, duration: 0.25, ease: 'power1.in' }, at - 0.1);
    t.to(s, { mieng: 0.15, gape: 0, dau: 0, dauY: 0, dauX: 0, matY: 1, duration: 0.35, ease: 'power2.inOut' }, at);
    this.#khep(t, 0.4, at + 0.35);
    return t;
  }

  /**
   * ĐÀO ĐẤT (chó): mõm chúi xuống, hai chân trước cào sàn thật nhanh, lần lượt từng chân (`times` lượt mỗi chân, 0,34 s một lượt) — mỗi lượt cào lùi
   * dọc sàn rồi nhấc lên đưa tới —, một hố tối hiện ra dưới chân, cục đất văng ra sau qua giữa hai chân sau, đuôi vẫy.
   */
  dig(times = 4) {
    this.#only('dig', ['dog']);
    const t = this.tl(), s = this.s, n = clamp(Math.round(+times || 4), 1, 12), beat = 0.34;
    let at = this.#dung(t, 0);
    t.to(s, { truocY: 14, truocX: 5, sauY: -5, dauY: 24, dauX: 9, dau: 16, mieng: 0.1, matY: 0.5, taiL: 0.2, taiR: 0.2, cuoi: 0.8, duoi: 16, dirtA: 1, duration: 0.35, ease: 'power2.out' }, at);
    at += 0.35;
    const total = n * beat + beat / 2;
    t.fromTo(s, { dirt: 0 }, { dirt: total / 0.55, duration: total, ease: 'none', immediateRender: false }, at);
    for (let i = 0; i < n; i++) for (const [k, off] of [['tn', 0], ['tx', beat / 2]]) {
      const a = at + i * beat + off;
      t.to(s, { [k + 'X']: -16, [k + 'Y']: 0, duration: beat * 0.55, ease: 'power1.in' }, a)                 // cào lùi trên sàn
       .to(s, { [k + 'X']: 22, [k + 'Y']: 12, duration: beat * 0.45, ease: 'power1.out' }, a + beat * 0.55);       // nhấc lên, đưa tới
    }
    for (let i = 0; i < n * 2; i++) t.to(s, { truocY: i % 2 ? 16 : 12, sauX: i % 2 ? 2 : -2, duration: beat / 2, ease: 'sine.inOut' }, at + i * beat / 2);       // thân nhún theo từng cú cào
    this.#vay(t, at, Math.max(2, Math.round(total / 0.18)), 26, 0.18, 22);
    at += total;
    t.to(s, { tnX: 0, tnY: 0, txX: 0, txY: 0, dirtA: 0, duration: 0.35, ease: 'power2.inOut' }, at);
    this.#khep(t, 0.4, at + 0.2);
    return t;
  }

  /**
   * THA ĐỒ CHƠI (chó): cúi ngậm đồ chơi (`{ kind }`: 'rope' dây thừng, thắt nút hai đầu — mặc định —, hay 'bone' / 'squeaky' khúc xương cao su), rồi KIỆU đi
   * `distance` đơn vị (0, mặc định: tại chỗ) về phía đang quay mặt — đầu ngẩng cao, ngực ưỡn, đuôi dựng, đắc ý — và nhả nó xuống sàn trước mặt. `carryToy(person)` hay
   * `{ target: person }`: kiệu tới người ấy và thả đồ chơi dưới chân họ (nhìn lên, vẫy đuôi), đồ chơi nằm ở đó chừng một giây rồi mờ đi.
   */
  carryToy(distance = 0, { kind = 'rope', target = null } = {}) {
    this.#only('carryToy', ['dog']);
    if (distance && typeof distance === 'object') { target = distance; distance = null; }
    const toy = RigThu.TOY_KINDS[kind];
    if (!toy) throw new Error(`[character] carryToy: no toy "${kind}" (available: ${Object.keys(RigThu.TOY_KINDS).join(', ')})`);
    const t = this.tl(), s = this.s, x0 = s.x, held = s.huong < 0 ? -1 : 1;
    let side = held, dx;
    if (target) {
      const { cx, H, scale } = this.#personMetrics(target, 'carryToy');
      side = cx - this.centerX() < 0 ? -1 : 1;
      // mõm dừng cách giữa người 0,2 × chiều cao (đồ chơi rơi ngay chân họ)
      const snout = this.centerX() + (this.nv.S0.x + this.nv.dau.dx + 30 - 200) * side * scale;
      dx = ((cx - side * 0.13 * H) - snout) / scale;
      if (dx * side < 0) dx = 0;
    } else dx = +distance > 0 ? held * Math.max(60, +distance) : 0;          // không đích, không quãng: kiệu tại chỗ
    const dir = dx < 0 ? -1 : dx > 0 ? 1 : side;
    let at = this.#dung(t, 0);
    at = this.#quayVe(t, at, target ? side : dir);
    // Cúi nhặt: đầu chúi xuống, đồ chơi hiện trong mõm, ngẩng lên đắc ý.
    t.to(s, { truocY: 12, dauY: 26, dauX: 14, dau: 14, mieng: 0.5, duration: 0.25, ease: 'power2.in' }, at);
    t.set(s, { toy }, at + 0.25);
    const proud = { dauY: -9, dauX: 5, dau: -7, truocY: -3, duoi: 38, duoiCong: 0.55, cuoi: 1, taiL: 0.9, taiR: 0.9, mieng: 0.1, matY: 0.25 };
    t.to(s, { ...proud, duration: 0.3, ease: 'power2.out' }, at + 0.28);
    at += 0.6;
    {
      const far = Math.abs(dx) >= 6 ? Math.abs(dx) : 0, cycles = far ? Math.max(3, Math.round(far / 46)) : 4;          // quãng 0: kiệu tại chỗ 4 nhịp
      at = this.#diThem(t, at, cycles, 0.4, { quang: far ? dx : 0, x0, A: 15, cao: 10 }, { dauY: proud.dauY, truocY: proud.truocY, duoi: proud.duoi - 4 });
      t.set(s, proud, at - 0.01);                       // hết bước: giữ dáng đắc ý
    }
    t.to(s, { ...proud, duration: 0.1 }, at);
    at += 0.35;
    // Nhả đồ chơi xuống sàn trước mõm, nhìn lên (người / phía trước), vẫy đuôi.
    t.to(s, { truocY: 12, dauY: 28, dauX: 16, dau: 14, duration: 0.25, ease: 'power2.in' }, at);
    t.set(s, { toy: 0, toyF: toy, toyFA: 1, toyFX: this.nv.S0.x + this.nv.dau.dx + 20 }, at + 0.25);
    t.to(s, { truocY: 0, dauY: -4, dauX: 2, dau: -8, mieng: 0.35, luoi: 0.7, matY: 0.3, duration: 0.35, ease: 'power2.out' }, at + 0.3);
    at += 0.65;
    this.#vay(t, at, 8, 38, 0.11, 30);
    at += 0.95;
    t.to(s, { toyFA: 0, duration: 0.3, ease: 'power1.in' }, at);
    t.set(s, { toyF: 0 }, at + 0.3);
    this.#khep(t, 0.4, at + 0.3, { x: x0 + dx, huong: target ? side : dir });
    return t;
  }

  /**
   * DỰA VÀO CHÂN (chó): đi tới người `person` đang đứng, dừng sát cạnh họ và tì sườn vào chân họ — thân nghiêng về phía người (bốn bàn chân đứng yên, vai và
   * hông ngả sang chân họ), ngực áp vào ống chân —, ngẩng đầu nhìn lên họ, mắt lim dim, đuôi vẫy chậm, `hold` giây (mặc định 2). Ở lại chỗ đó,
   * quay mặt về phía người ấy sau khi xong. Cần người đứng cùng mặt phẳng (cùng độ sâu) với con vật.
   */
  leanOnLeg(person = null, hold = 2) {
    this.#only('leanOnLeg', ['dog']);
    if (person !== null && typeof person !== 'object') throw new Error('[character] leanOnLeg(person): needs the standing person to lean on (a person rig)');
    const t = this.tl(), s = this.s, x0 = s.x, held = s.huong < 0 ? -1 : 1, h = clamp(+hold || 2, 0.8, 8);
    const { cx, H, scale } = person ? this.#personMetrics(person, 'leanOnLeg') : { cx: this.centerX() + held, H: 1, scale: 1 };       // không có người: dựa vào khoảng không, tại chỗ
    const side = cx - this.centerX() < 0 ? -1 : 1, lean = { truocX: 14, sauX: 10 };
    // ngực (mép trước thân) tới mép ống chân: tính ở dáng nghiêng, tại chỗ hiện tại
    const chest = this.centerX() + (this.nv.S0.x + lean.truocX + this.nv.dayThan + 2 - 200) * side * scale;
    let dx = person ? ((cx - side * RigThu.LEAN_EDGE * H) - chest) / scale : 0;
    if (Math.abs(dx) < 3) dx = 0;
    let at = this.#dung(t, 0);
    at = this.#quayVe(t, at, side);
    at = this.#buocToi(t, at, dx, x0);
    t.to(s, { ...lean, truocY: 3, dau: -16, dauY: -4, dauX: -6, matY: 0.55, nhinY: -1.6, cuoi: 1, mieng: 0.2, luoi: 0.25, taiL: -0.15, taiR: -0.15, duoi: 18, duoiCong: 0.3, duration: 0.5, ease: 'power2.out' }, at);
    at += 0.5;
    const beats = Math.max(2, Math.round(h / 0.45));
    this.#vay(t, at, beats, 20, h / beats, 26);                                              // đuôi vẫy chậm
    for (let a = at, i = 0; a + 0.9 <= at + h; a += 0.9, i++) t.to(s, { tho: i % 2 ? 0 : 1, duration: 0.9, ease: 'sine.inOut' }, a);
    this.#chop(t, at + h * 0.5);
    at += h;
    this.#khep(t, 0.45, at, { x: x0 + dx, huong: side });
    return t;
  }

  /**
   * KÉO CO (chó) với người `person` (cùng lúc người ấy `pullToy(pet)`): đứng cách người một sợi dây (mõm cách giữa người chừng 0,3 × chiều cao người — tools/scene.py tự đưa nó tới đó), cúi ngậm một đầu DÂY THỪNG, rồi `hold` giây (1…8) giằng co
   * — nó chống bốn chân (bàn chân đứng yên), giật ngả ra sau rồi bị lôi chúi tới, lắc đầu liên tục, đuôi vẫy; dây luôn căng giữa mõm và tay người
   * (người vẽ: `pullToy`). Rồi nhả dây, đứng dậy. `tugPlan(person)` cho thời điểm bắt đầu kéo và độ giật — rig người dùng nó để đặt tay.
   */
  tugOfWar(person = null, hold = 2.4) {
    this.#only('tugOfWar', ['dog']);
    if (person !== null && typeof person !== 'object') throw new Error('[character] tugOfWar(person): needs the person holding the other end (a person rig — they pullToy(pet) at the same time)');
    const t = this.tl(), s = this.s, h = clamp(+hold || 2.4, 1, 8), plan = this.tugPlan(person, h);
    const { A, B } = { A: RigThu.TUG_A, B: RigThu.TUG_B }, half = RigThu.TUG_HALF;
    let at = this.#dung(t, 0);
    at = this.#quayVe(t, at, plan.side);
    // Cúi ngậm đầu dây, nhấc lên, chống chân.
    t.to(s, { truocY: 10, dauY: 26, dauX: 14, dau: 12, mieng: 0.5, duration: 0.25, ease: 'power2.in' }, at);
    t.set(s, { toy: 1 }, at + 0.25);
    const stance = { ...RigThu.TUG_STANCE };
    delete stance.toy;
    t.to(s, { ...stance, ...A, duration: 0.3, ease: 'power2.out' }, at + 0.28);
    at += 0.6;
    const n = Math.max(2, Math.round(h / half));
    for (let i = 0; i < n; i++) t.to(s, { ...(i % 2 ? B : A), duration: half, ease: 'sine.inOut' }, at + i * half);        // giật ngược / bị lôi
    // lắc đầu liên tục (mỗi nhịp một cú) — `dau` / `dauX` chỉ ở đây, không tranh với hai thế thân
    for (let a = at, j = 0; a < at + n * half; a += 0.13, j++) t.to(s, { dau: 12 + (j % 2 ? 11 : -11), dauX: 12 + (j % 2 ? 3 : -3), duration: 0.13, ease: 'sine.inOut' }, a);
    this.#vay(t, at, Math.max(4, Math.round(n * half / 0.12)), 30, 0.12, 22);
    at += n * half;
    t.set(s, { toy: 0 }, at);                    // nhả dây
    this.#khep(t, 0.45, at, { huong: plan.side });
    return t;
  }

  /** Số đo cho tools/acting_check.py (đợt 40 A, `set.careProbe` → `p40`): trạng thái chính và các phần tử đang hiện (đồ chơi trong mõm / trên sàn, cục đất, sóng tru), đầu dây kéo co (px màn hình). */
  pet40Probe() {
    const e = this.el, s = this.s, on = (el) => (el && el.style.display !== 'none' ? el : null), keys = ['toy', 'toyF', 'truocX', 'truocY', 'sauY', 'dauY', 'dau', 'gape', 'mieng', 'matY', 'ngoi', 'howl', 'dirtA'];
    return { s: Object.fromEntries(keys.map((k) => [k, +(+s[k] || 0).toFixed(3)])), toy: on(e.toyM), floor: on(e.toyFG), howl: on(e.howlG),
             dirt: on(e.dirtG) ? [...e.dirtG.children].slice(1).filter((c) => +c.getAttribute('opacity') > 0.3) : [], end: s.toy >= 0.5 ? this.ropeEnd() : null };
  }

  /**
   * KẾ HOẠCH KÉO CO với người `person` (đợt 40 A) — rig người đọc để đặt tay: `{ side, lead, swing: { dx, dy } }`. `side`: người ở bên nào (1 phải màn hình, −1 trái);
   * `lead`: giây từ lúc bắt đầu tới lúc nó ngậm dây xong (bắt đầu giằng co); `swing`: chỗ buộc dây (`ropeEnd`) dời bao nhiêu px trên màn hình giữa thế giật ngược (A)
   * và thế bị lôi (B) — tay người dời đúng chừng ấy nên dây luôn căng.
   */
  tugPlan(person, hold = 2.4) {
    const held = this.s.huong < 0 ? -1 : 1, side = person ? (this.#personMetrics(person, 'tugOfWar').cx - this.centerX() < 0 ? -1 : 1) : held;        // không có người: giằng co với sợi dây trong không khí, theo hướng đang quay
    const a = this.ropeEnd({ huong: side, ...RigThu.TUG_STANCE, ...RigThu.TUG_A }), b = this.ropeEnd({ huong: side, ...RigThu.TUG_STANCE, ...RigThu.TUG_B });
    return { side, lead: (this.s.ngoi ? 0.32 : 0) + (held !== side ? 0.22 : 0) + 0.6, swing: a && b ? { dx: b.x - a.x, dy: b.y - a.y } : { dx: 0, dy: 0 } };
  }

  /**
   * MỪNG CHỦ: đứng dựng lên hai chân sau, hai chân trước chồm ra trước (lên chân người đứng trước mặt), đuôi vẫy lia lịa,
   * lưỡi thè, mắt híp — `hold` giây rồi xuống. Đặt con vật sát người, quay mặt về phía người ấy.
   */
  greet(hold = 1.4) {
    const t = this.tl(), s = this.s;
    const at = this.#dung(t, 0);
    t.to(s, { truocY: -38, truocX: 10, sauY: 2, tnNhac: 1, txNhac: 1, tnGoc: 118, txGoc: 108, dau: -8, dauY: -6, cuoi: 1, mieng: 0.55, luoi: 1, matY: 0.45, taiL: 0.8, taiR: 0.8,
              duration: 0.35, ease: 'back.out(1.6)' }, at);
    this.#vay(t, at + 0.2, Math.max(4, Math.round(hold / 0.1)), 46, 0.1, 20);
    for (let a = at + 0.35, i = 0; a < at + 0.35 + hold; a += 0.22, i++) t.to(s, { tnGoc: i % 2 ? 118 : 128, txGoc: i % 2 ? 112 : 102, truocY: i % 2 ? -38 : -34, duration: 0.22, ease: 'sine.inOut' }, a);
    this.#khep(t, 0.4, at + 0.35 + hold);
    return t;
  }

  /**
   * RỦ CHƠI: cúi rạp mời chơi (ngực sát đất, mông nhổm, đuôi vẫy), rồi nhảy qua lại hai lần — cho hai con vật đối mặt nhau
   * chạy cùng lúc trong một `together` là chúng đùa với nhau.
   */
  play(times = 2) {
    const t = this.tl(), s = this.s, x0 = s.x, dir = s.huong < 0 ? -1 : 1;
    const at = this.#dung(t, 0);
    t.to(s, { truocY: 22, truocX: 8, sauY: -6, tnX: 18, txX: 18, dauY: 12, dau: 6, cuoi: 1, mieng: 0.5, luoi: 0.6, taiL: 0.7, taiR: 0.7, duration: 0.3, ease: 'power2.out' }, at);
    this.#vay(t, at + 0.1, 6, 38, 0.12, 22);
    let a = at + 0.85;
    for (let i = 0; i < times; i++) {
      const g = i % 2 ? 1 : -1;
      t.to(s, { truocY: 0, sauY: 0, tnX: 0, txX: 0, dauY: 0, y: -26, x: x0 + g * dir * 18, tnY: 10, txY: 10, snY: 8, sxY: 8, duration: 0.2, ease: 'power2.out' }, a)
       .to(s, { y: 0, tnY: 0, txY: 0, snY: 0, sxY: 0, truocY: 14, duration: 0.18, ease: 'power2.in' }, a + 0.2);
      a += 0.45;
    }
    t.to(s, { x: x0, truocY: 0, duration: 0.25, ease: 'sine.inOut' }, a);
    this.#khep(t, 0.35, a + 0.25, { x: x0 });
    return t;
  }

  /**
   * VÀO LỒNG: đi `distance` đơn vị về phía đang quay mặt (vào trong lồng vận chuyển đặt ở đó) rồi NẰM xuống — và ở yên
   * trong đó (thế nằm, chỗ mới). Lồng che con vật nhờ thứ tự lớp: đặt lồng gần máy hơn chỗ con vật nằm (bối cảnh 3D: `z`
   * lớn hơn một chút; cảnh 2D: host của lồng SAU host con vật). `comeOut(distance)` đi ra.
   */
  goIn(distance = 90) {
    const t = this.tl(), s = this.s, x0 = s.x, dir = s.huong < 0 ? -1 : 1;
    let at = this.#dung(t, 0);
    at = this.#di(t, at, Math.max(2, Math.round(Math.abs(distance) / 40)), 0.5, { quang: dir * distance, x0 });
    this.#khep(t, 0.5, at, { x: x0 + dir * distance, nam: 1, ngoi: 0 });
    return t;
  }

  /** RA KHỎI LỒNG: đứng dậy, quay đầu ra phía cửa, đi `distance` đơn vị ra khỏi lồng, và giữ hướng vừa đi ra. */
  comeOut(distance = 120) {
    const t = this.tl(), s = this.s, x0 = s.x, held = s.huong < 0 ? -1 : 1, out = -held;
    let at = 0;
    if (s.nam > 0.5) { t.to(s, { nam: 0, ...Object.fromEntries(Object.keys(LIE).map((k) => [k, this.NGHI[k]])), duration: 0.5, ease: 'power2.inOut' }, 0); at = 0.5; }
    t.to(s, { huong: out, duration: 0.22, ease: 'power1.inOut' }, at); at += 0.22;
    at = this.#di(t, at, Math.max(2, Math.round(Math.abs(distance) / 40)), 0.5, { quang: out * distance, x0 });
    this.#khep(t, 0.4, at, { x: x0 + out * distance, huong: out, nam: 0 });
    return t;
  }

  /** RŨ NƯỚC sau khi tắm: cả người lắc mạnh từ đầu tới đuôi, tai văng ra, mắt nhắm. */
  shakeOff() {
    const t = this.tl(), s = this.s;
    const at = this.#dung(t, 0);
    t.to(s, { matY: 0.85, cuoi: 0.5, truocY: 3, sauY: 3, duration: 0.15 }, at);
    t.fromTo(s, { nuoc: 0 }, { nuoc: 1, duration: 0.75, ease: 'none', immediateRender: false }, at + 0.15);
    for (let i = 0; i < 10; i++) {
      const g = i % 2 ? -1 : 1, fade = 1 - i / 14;
      t.to(s, { dau: g * 18 * fade, dauX: g * 5 * fade, truocX: g * 4 * fade, sauX: -g * 3 * fade, taiL: g * 1.6 * fade, taiR: -g * 1.6 * fade, duoi: g * 35 * fade,
                duration: 0.07, ease: 'sine.inOut' }, at + 0.15 + i * 0.07);
    }
    this.#khep(t, 0.35, at + 0.9, { nuoc: 0 });
    return t;
  }

  /** HẮT HƠI: hít vào ngửa đầu, rồi gập đầu xuống thật nhanh, mắt nhắm, miệng bật mở. */
  sneeze() {
    const t = this.tl(), s = this.s;
    t.to(s, { dau: -14, dauY: -5, matY: 0.6, mieng: 0.35, taiL: 0.4, taiR: 0.4, duration: 0.35, ease: 'sine.in' }, 0);
    // Gập đầu thật mạnh và GIỮ một nhịp (0,25 s): chỉ vài khung thì ở khung trung không ai nhận ra (Gemini, đợt 5).
    t.to(s, { dau: 24, dauY: 13, dauX: 6, matY: 1, mieng: 0.8, truocY: 6, sauY: -2, taiL: -0.9, taiR: -0.9, duration: 0.1, ease: 'power3.out' }, 0.45);
    t.to(s, { dau: 4, dauY: 3, dauX: 0, mieng: 0.05, matY: 0.3, truocY: 0, sauY: 0, duration: 0.3, ease: 'sine.inOut' }, 0.8);
    this.#chop(t, 1.25);
    this.#khep(t, 0.35, 1.45);
    return t;
  }

  /** THỞ HỔN HỂN `dur` giây: há miệng, lưỡi thè dài, ngực phập phồng nhanh — trời nóng, say nắng, vừa chạy xong. */
  pant(dur = 2) {
    const t = this.tl(), s = this.s;
    t.to(s, { mieng: 0.75, luoi: 1, matY: 0.35, taiL: -0.3, taiR: -0.3, cuoi: 0.3, duration: 0.25 }, 0);
    for (let a = 0.25, i = 0; a + 0.13 <= 0.25 + dur; a += 0.13, i++) t.to(s, { tho: i % 2 ? 0 : 1, dauY: i % 2 ? 0 : 2, mieng: i % 2 ? 0.7 : 0.82, duration: 0.13, ease: 'sine.inOut' }, a);
    this.#khep(t, 0.4, 0.25 + dur);
    return t;
  }

  /** NGÁP: ngửa đầu, há miệng thật to, nhắm mắt, lưỡi cong, rồi chép miệng. */
  yawn() {
    const t = this.tl(), s = this.s;
    t.to(s, { dau: -12, dauY: -4, mieng: 1, gape: 1, luoi: 0.3, matY: 1, taiL: -0.5, taiR: -0.5, duration: 0.5, ease: 'sine.inOut' }, 0);
    t.to(s, { mieng: 0.05, gape: 0, luoi: 0, dau: 0, dauY: 0, matY: 0.4, duration: 0.35, ease: 'sine.inOut' }, 1.15);
    t.to(s, { mieng: 0.15, duration: 0.1, yoyo: true, repeat: 1 }, 1.55);
    this.#khep(t, 0.35, 1.8);
    return t;
  }

  /* ---------------------------------------------------------------- THỎ */

  /** NHẢY CÓC tại chỗ `times` cú: thụp lấy đà, bật lên (chân sau duỗi, tai ngả ra sau), đáp xuống. */
  hop(times = 2) {
    const t = this.tl(), s = this.s;
    let at = this.#dung(t, 0);
    for (let i = 0; i < times; i++) {
      t.to(s, { sauY: 6, truocY: 4, duration: 0.12, ease: 'power2.in' }, at)
       .to(s, { y: -40, sauY: -2, truocY: -6, snX: -16, sxX: -16, tnX: 12, txX: 12, taiL: -0.6, taiR: -0.6, duration: 0.22, ease: 'power2.out' }, at + 0.12)
       .to(s, { y: 0, snX: 0, sxX: 0, tnX: 0, txX: 0, sauY: 4, truocY: 3, taiL: 0.2, taiR: 0.2, duration: 0.2, ease: 'power2.in' }, at + 0.34)
       .to(s, { sauY: 0, truocY: 0, duration: 0.12 }, at + 0.54);
      at += 0.66;
    }
    this.#khep(t, 0.35, at);
    return t;
  }

  /** GIẬM CHÂN cảnh giác: tai dựng thẳng, mắt mở to, chân sau giậm mạnh xuống đất hai cái. */
  thump(times = 2) {
    const t = this.tl(), s = this.s;
    t.to(s, { taiL: -0.25, taiR: -0.25, matY: -0.1, nhinX: 1.5, dauY: -4, duration: 0.25, ease: 'power2.out' }, 0);      // tai DỰNG THẲNG, khép vào nhau (dương là xoè ra)
    for (let i = 0; i < times; i++) {
      const a = 0.35 + i * 0.4;
      t.to(s, { snY: 14, sxY: 14, sauY: -4, duration: 0.12, ease: 'power2.out' }, a).to(s, { snY: 0, sxY: 0, sauY: 2, duration: 0.07, ease: 'power3.in' }, a + 0.12).to(s, { sauY: 0, duration: 0.1 }, a + 0.19);
    }
    this.#khep(t, 0.4, 0.45 + times * 0.4);
    return t;
  }

  /* ---------------------------------------------------------------- CHÓ */

  wagTail() {
    const t = this.tl(), s = this.s;
    t.to(s, { taiL: 0.8, taiR: 0.8, cuoi: 1, mieng: 0.45, luoi: 0.7, dau: -3, duration: 0.2, ease: 'power2.out' }, 0);
    this.#vay(t, 0.1, 12, 44, 0.11);        // đuôi chó ngắn: biên nhỏ hơn thì ở cỡ toàn cảnh không thấy vẫy
    for (let i = 0; i < 12; i++) t.to(s, { sauX: i % 2 ? -2.2 : 2.2, duration: 0.11, ease: 'sine.inOut' }, 0.1 + i * 0.11);   // lắc cả mông theo đuôi
    this.#chop(t, 0.7);
    this.#khep(t, 0.4, 1.5);
    return t;
  }

  bark(lan = 2) {
    const t = this.tl(), s = this.s;
    t.to(s, { taiL: 1, taiR: 1, duoi: 14, duration: 0.15 }, 0);
    let at = 0.15;
    for (let i = 0; i < lan; i++) {
      // Thụp nhẹ lấy đà rồi hất đầu lên sủa, ngực nảy theo, miệng há to và GIỮ một nhịp, ba vạch tiếng sủa bật ra trước mõm (đợt 35,
      // lượt bốn: người chấm xem thưa ~1 khung / giây không thấy tiếng sủa 0,12 s).
      t.to(s, { dauY: 3, truocY: 2, duration: 0.07, ease: 'sine.in' }, at - 0.07)
       .to(s, { mieng: 0.95, gape: 0.85, dau: -18, dauY: -10, dauX: 5, truocY: -8, duoi: 24, taiL: 0.2, taiR: 0.2, sua: 1, duration: 0.12, ease: 'power2.out' }, at)
       .to(s, { mieng: 0.1, gape: 0, dau: 0, dauY: 0, dauX: 0, truocY: 0, duoi: 14, taiL: 1, taiR: 1, sua: 0, duration: 0.22, ease: 'power2.in' }, at + 0.42);
      at += 0.75;
    }
    this.#khep(t, 0.35, at);
    return t;
  }


  /** Ngồi xuống, thè lưỡi thở một lúc rồi đứng dậy. */
  sit(giu = 1.6) {
    const t = this.tl(), s = this.s;
    t.to(s, { ngoi: 1, cuoi: 0.9, duoi: -22, duration: 0.4, ease: 'back.out(1.3)' }, 0);
    t.to(s, { mieng: 0.5, luoi: 1, duration: 0.2 }, 0.35);
    for (let a = 0.5; a < 0.4 + giu; a += 0.26) t.to(s, { tho: 1, duration: 0.13, ease: 'sine.inOut' }, a).to(s, { tho: 0, duration: 0.13, ease: 'sine.inOut' }, a + 0.13);
    this.#chop(t, 0.4 + giu * 0.5);
    this.#khep(t, 0.4, 0.5 + giu);
    return t;
  }

  jump(lan = 2) {
    const t = this.tl(), s = this.s;
    t.to(s, { cuoi: 1, mieng: 0.5, luoi: 0.5, taiL: 0.8, taiR: 0.8, duration: 0.15 }, 0);
    let at = 0.05;
    for (let i = 0; i < lan; i++) {
      t.to(s, { truocY: 9, sauY: 9, duration: 0.14, ease: 'power2.in' }, at);                                   // nhún lấy đà
      t.to(s, { y: -46, truocY: -4, sauY: -2, tnY: 12, txY: 12, snY: 10, sxY: 10, taiL: -0.6, taiR: -0.6, duoi: 24, duration: 0.24, ease: 'power2.out' }, at + 0.14);
      t.to(s, { y: 0, tnY: 0, txY: 0, snY: 0, sxY: 0, taiL: 0.8, taiR: 0.8, duoi: -10, duration: 0.2, ease: 'power2.in' }, at + 0.38);
      t.to(s, { truocY: 7, sauY: 7, duration: 0.07 }, at + 0.58).to(s, { truocY: 0, sauY: 0, duration: 0.14, ease: 'power2.out' }, at + 0.65);   // chạm đất, lún rồi bật
      at += 0.82;
    }
    this.#khep(t, 0.35, at);
    return t;
  }

  /** Đứng hai chân sau "xin": ngồi, nhấc ngực, hai chân trước co lên ngực và vẫy vẫy. */
  beg() {
    const t = this.tl(), s = this.s;
    t.to(s, { ngoi: 1, duration: 0.3, ease: 'power2.inOut' }, 0);
    t.to(s, { truocX: -16, truocY: -34, dauX: -2, tnNhac: 1, txNhac: 1, tnGoc: 62, txGoc: 54, cuoi: 1, mieng: 0.4, luoi: 0.6, taiL: 0.7, taiR: 0.7,
              duration: 0.4, ease: 'back.out(1.5)' }, 0.25);
    for (let i = 0; i < 6; i++) t.to(s, { tnGoc: i % 2 ? 62 : 78, txGoc: i % 2 ? 70 : 54, duration: 0.16, ease: 'sine.inOut' }, 0.7 + i * 0.16);
    this.#vay(t, 0.6, 8, 14, 0.13, -22);
    this.#chop(t, 1.1);
    this.#khep(t, 0.45, 1.8);
    return t;
  }

  /** Ngồi rồi đưa một chân trước lên "bắt tay". */
  givePaw() {
    const t = this.tl(), s = this.s;
    t.to(s, { ngoi: 1, duoi: -22, duration: 0.3, ease: 'power2.inOut' }, 0);
    t.to(s, { tnNhac: 1, tnGoc: 84, dau: 6, cuoi: 0.9, taiL: 0.6, taiR: 0.6, duration: 0.3, ease: 'back.out(1.6)' }, 0.3);
    for (let i = 0; i < 4; i++) t.to(s, { tnGoc: i % 2 ? 84 : 70, duration: 0.17, ease: 'sine.inOut' }, 0.65 + i * 0.17);
    this.#chop(t, 0.9);
    this.#khep(t, 0.45, 1.45);
    return t;
  }

  /** Cúi xuống đánh hơi mặt đất. */
  sniff() {
    const t = this.tl(), s = this.s;
    t.to(s, { truocY: 13, dauX: 20, dauY: 40, dau: 16, taiL: -0.4, taiR: -0.4, duoi: -30, nhinY: 1.5, cuoi: 0, duration: 0.4, ease: 'power2.inOut' }, 0);
    for (let i = 0; i < 6; i++) t.to(s, { dauX: i % 2 ? 16 : 25, dauY: i % 2 ? 41 : 38, duration: 0.16, ease: 'sine.inOut' }, 0.4 + i * 0.16);
    this.#vay(t, 0.4, 6, 8, 0.16, -30);
    this.#khep(t, 0.4, 1.4);
    return t;
  }

  /* ---------------------------------------------------------------- MÈO */

  meow() {
    const t = this.tl(), s = this.s;
    t.to(s, { dau: -6, dauY: -3, taiL: -0.3, taiR: -0.3, duration: 0.15 }, 0);
    t.to(s, { mieng: 0.75, matY: 0.55, cuoi: 0.1, duration: 0.14, ease: 'power2.out' }, 0.12)
     .to(s, { mieng: 0.5, duration: 0.3, ease: 'sine.inOut' }, 0.3)
     .to(s, { mieng: 0, matY: 0, duration: 0.2, ease: 'power2.in' }, 0.62);
    t.to(s, { duoiCong: 0.3, duration: 0.5, ease: 'sine.inOut' }, 0.1);
    this.#khep(t, 0.35, 0.9);
    return t;
  }

  /** Gừ gừ khoái chí: lim dim, cười, người rung nhẹ, đầu dụi dụi. */
  purr() {
    const t = this.tl(), s = this.s;
    t.to(s, { matY: 0.92, cuoi: 1, taiL: 0.3, taiR: 0.3, dau: 7, dauY: 2, duration: 0.3, ease: 'power2.out' }, 0);
    for (let i = 0; i < 14; i++) t.to(s, { tho: i % 2 ? 0 : 1, duration: 0.09, ease: 'sine.inOut' }, 0.3 + i * 0.09);      // rung
    t.to(s, { dau: -7, dauX: -3, duration: 0.5, ease: 'sine.inOut' }, 0.5).to(s, { dau: 6, dauX: 3, duration: 0.5, ease: 'sine.inOut' }, 1.0);
    t.to(s, { duoiCong: 0.35, duration: 0.6, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.3);
    this.#khep(t, 0.4, 1.6);
    return t;
  }

  /** Liếm chân: nhấc một chân trước lên miệng, cúi đầu, lưỡi thè ra thụt vào. */
  lickPaw() {
    const t = this.tl(), s = this.s;
    t.to(s, { ngoi: 1, duration: 0.25 }, 0);
    t.to(s, { tnNhac: 1, tnGoc: 112, dau: 13, dauX: -3, dauY: 9, matY: 0.7, nhinY: 1.5, taiL: -0.2, taiR: -0.2, duration: 0.35, ease: 'power2.out' }, 0.15);
    for (let i = 0; i < 4; i++) {
      const a = 0.55 + i * 0.3;
      t.to(s, { luoi: 0.8, mieng: 0.3, dauY: 11, tnGoc: 116, duration: 0.13, ease: 'power1.out' }, a)
       .to(s, { luoi: 0, mieng: 0.05, dauY: 7, tnGoc: 108, duration: 0.15, ease: 'power1.in' }, a + 0.14);
    }
    this.#khep(t, 0.4, 1.8);
    return t;
  }

  /** Vươn vai: chổng mông, ép ngực sát đất, hai chân trước duỗi dài, ngáp. */
  stretch() {
    const t = this.tl(), s = this.s;
    let at = this.#dung(t, 0);
    t.to(s, { truocY: 24, truocX: 6, sauY: -7, tnX: 44, txX: 44, dauX: 12, dauY: 14, dau: 8, duoi: 26, duoiCong: 0.5, taiL: -0.5, taiR: -0.5,
              duration: 0.5, ease: 'power2.inOut' }, at);
    t.to(s, { mieng: 0.95, matY: 1, luoi: 0.35, duration: 0.3, ease: 'power2.out' }, at + 0.35)
     .to(s, { mieng: 0, luoi: 0, duration: 0.3, ease: 'power2.in' }, at + 1.0);
    t.to(s, { sauY: -10, duration: 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }, at + 0.5);
    this.#khep(t, 0.5, at + 1.6);
    return t;
  }

  /** Xù lông doạ: cong lưng, đuôi dựng xù, tai cụp, con ngươi hẹp, nhe miệng. */
  hiss() {
    const t = this.tl(), s = this.s;
    let at = this.#dung(t, 0);
    t.to(s, { cong: 1, xu: 1, truocY: -5, sauY: -7, duoi: 18, duoiCong: 1.1, taiL: -2.6, taiR: -2.6, dongTu: 0.35, matY: 0.38, cuoi: -0.8, dau: -6, dauY: 5,       // tai ÉP ra sau (−1 gần như không thấy với tai mèo), mắt nheo, đuôi cong xù
              duration: 0.22, ease: 'back.out(2)' }, at);
    t.to(s, { mieng: 0.8, duration: 0.12 }, at + 0.15);
    for (let i = 0; i < 8; i++) t.to(s, { dauX: i % 2 ? -1.6 : 1.6, duoi: i % 2 ? 27 : 33, duration: 0.08 }, at + 0.3 + i * 0.08);      // run lên
    t.to(s, { mieng: 0.1, duration: 0.15 }, at + 1.0);
    this.#khep(t, 0.5, at + 1.15);
    return t;
  }

  tailSwish() {
    const t = this.tl(), s = this.s;
    t.to(s, { nhinX: -2, dau: -5, taiL: 0.4, duration: 0.25 }, 0);
    for (let i = 0; i < 5; i++) t.to(s, { duoi: i % 2 ? -38 : 30, duoiCong: i % 2 ? 0.9 : -0.5, duration: 0.36, ease: 'sine.inOut' }, 0.1 + i * 0.36);
    this.#chop(t, 1.0);
    this.#khep(t, 0.4, 1.95);
    return t;
  }

  /** Rình rồi vồ: thụp người, lắc mông, con ngươi giãn, rồi bật lên chụp. */
  pounce() {
    const t = this.tl(), s = this.s;
    let at = this.#dung(t, 0);
    t.to(s, { truocY: 15, sauY: 5, dauY: 6, dauX: 8, taiL: 0.9, taiR: 0.9, dongTu: 1.9, duoi: -34, nhinX: 2, cuoi: 0, duration: 0.3, ease: 'power2.out' }, at);
    for (let i = 0; i < 6; i++) t.to(s, { sauX: i % 2 ? -3 : 3, duoi: i % 2 ? -40 : -28, duration: 0.09, ease: 'sine.inOut' }, at + 0.35 + i * 0.09);   // lắc mông
    const b = at + 0.92;
    t.to(s, { y: -34, truocY: -8, sauY: 2, sauX: 0, tnX: 18, txX: 18, tnY: 16, txY: 16, snY: 8, sxY: 8, taiL: -0.5, taiR: -0.5, duoi: 20, mieng: 0.3,
              duration: 0.22, ease: 'power2.out' }, b);
    t.to(s, { y: 0, truocY: 9, sauY: 0, tnX: 14, txX: 14, tnY: 0, txY: 0, snY: 0, sxY: 0, mieng: 0, duration: 0.18, ease: 'power2.in' }, b + 0.22);
    t.to(s, { truocY: 4, dongTu: 1, duration: 0.25, ease: 'power2.out' }, b + 0.42);
    this.#khep(t, 0.45, b + 0.75);
    return t;
  }

  /* ------------------------------------------------------------------------------------------------------------------
   * ĐỢT 40 B — MÈO: rửa mặt, nằm ổ bánh mì, chớp mắt chậm, vờn đồ chơi, cong lưng dựng lông, chui hộp;
   *            THỎ: nhảy vui, nằm vật ra, đứng hai chân, giật mũi.
   * Người xem thưa (~1 khung / giây): mỗi dáng chính GIỮ ≥ 1 s; `scene.py` cho các động tác này góc cận (PET_CLOSE).
   * ------------------------------------------------------------------------------------------------------------------ */

  static GROOM_BEAT = 0.9;       // giây mỗi lần quệt chân lên mặt (lên + xuống), chậm cho người xem thưa
  static GROOM_REACH = 176;      // góc treo của chân trước lúc quệt tới tai (độ; liếm chân là 112)
  static LOAF = { truocY: 30, sauY: 30, tnX: -10, txX: -6, snX: 4, sxX: -2, dauY: 14, dauX: -9, dau: -3, matY: 0.55, cuoi: 1, taiL: -0.2, taiR: -0.2, duoi: -30, duoiCong: 0.9, dongTu: 1.15 };
  static BLINK_BEAT = 2.6;       // giây mỗi lần chớp chậm: nhắm 0,8 — giữ 1,0 — mở 0,8
  static TOY_X = 74;             // cuộn len nằm cách tâm thân chừng ấy (đơn vị khung, về phía đầu)
  static TOY_HOP = 15;           // mỗi cú vờn cuộn len nảy xa thêm chừng ấy
  static BOX_X = 112;            // hộp cách tâm thân chừng ấy lúc hiện ra
  static FLOP = { truocY: 44, sauY: 40, tnX: 62, txX: 52, snX: -34, sxX: -42, dauY: 22, dauX: 6, dau: 62, matY: 0.72, taiL: -1.2, taiR: -1.2, cuoi: 0.9, duoi: -62, dongTu: 1.1 };

  // Vẽ phần thêm của đợt 40 B: viền lông dựng, cuộn len, hộp, bàn chân đè lên mặt, mũi và ria thỏ.
  #veDot40(s, H, S, ng) {
    const e = this.el, nv = this.nv, f = (v) => v.toFixed(2);
    // LÔNG DỰNG: một vòng viền răng cưa phủ lên lưng, cao hơn thân nửa thân — cả hình to ra, không chỉ cái gù.
    if (e.phong) {
      const pv = clamp(s.phong || 0, 0, 1);
      e.phong.style.display = pv > 0.02 ? '' : 'none';
      if (pv > 0.02) {
        const day = nv.dayThan, dx = S.x - H.x, dy = S.y - H.y, len = Math.hypot(dx, dy) || 1, tx = dx / len, ty = dy / len, nx = ty, ny = -tx;
        const A = { x: H.x - tx * day * 0.8, y: H.y - ty * day * 0.8 }, B = { x: S.x + tx * day * 0.7, y: S.y + ty * day * 0.7 };
        const apex = (day * 0.3 + Math.max(0, s.cong) * day * 0.8) * pv, N = 18, up = [];
        const at = (u, h) => ({ x: pha(A.x, B.x, u) + nx * h, y: pha(A.y, B.y, u) + ny * h });
        const top = (u) => day * 0.78 + apex * 4 * u * (1 - u);
        for (let i = 0; i <= N; i++) {
          const u = i / N, q = at(u, top(u));
          up.push(q);
          if (i < N) { const um = (i + 0.5) / N; up.push(at(um, top(um) + (6 + 4 * Math.sin(i * 2.3)) * pv)); }
        }
        const low = (u) => at(u, -day * 0.55);
        e.phong.setAttribute('d', 'M ' + up.map((q) => `${f(q.x)} ${f(q.y)}`).join(' L ') + ` L ${f(low(1).x)} ${f(low(1).y)} L ${f(low(0).x)} ${f(low(0).y)} Z`);
      }
    }
    if (e.toy) {
      const v = clamp(s.yarn || 0, 0, 1.2);
      e.toy.style.display = v > 0.02 ? '' : 'none';
      if (v > 0.02) { e.toy.setAttribute('transform', `translate(${f(200 + s.toyX)} ${f(DAT - 15 * v - s.toyY)}) scale(${f(v * 1.3)})`); e.toyBall.setAttribute('transform', `rotate(${f(s.toyR)})`); }
    }
    if (e.boxB) {
      const v = clamp(s.box || 0, 0, 1.3), on = v > 0.02;
      for (const g of [e.boxB, e.boxF]) { g.style.display = on ? '' : 'none'; if (on) g.setAttribute('transform', `translate(${f(200 + s.boxX)} ${DAT}) scale(${f(v)})`); }
    }
    if (e.gPaw) {
      const on = clamp(s.gp || 0, 0, 1) > 0.5 && !!this.#legNear;
      e.gPaw.style.display = on ? '' : 'none';
      if (on) {
        const { J, ban } = this.#legNear, c = nv.chanT;
        e.gArm.setAttribute('d', `M ${f(J.x)} ${f(J.y)} L ${f(ban.x)} ${f(ban.y)}`);
        e.gBan.setAttribute('transform', `translate(${f(ban.x + c.rong * 0.22)} ${f(ban.y)})`);
      }
    }
    if (e.nose) {
      const n = clamp(s.nose || 0, 0, 1), w = clamp(s.twitch || 0, 0, 1);
      e.nose.setAttribute('transform', `translate(0 ${f(9.4 - 1.4 * n)}) scale(${f(1 + 0.5 * n * w + 0.15 * w)} ${f(1 - 0.35 * n * w)}) translate(0 -9.4)`);
      for (const [el, g] of [[e.riaL, 1], [e.riaR, -1]]) {
        el.setAttribute('transform', `rotate(${f(g * (s.ria || 0))} ${g * -10} 13.500)`);
        el.setAttribute('stroke-width', f(0.7 + 0.9 * w)); el.setAttribute('opacity', f(0.5 + 0.45 * w));
      }
    }
  }

  /**
   * RỬA MẶT (mèo): ngồi, liếm một chân trước hai cái, rồi quệt chân lên má, lên tai `times` lần (1–6): chân giơ khỏi mặt tới tận tai, đầu
   * nghiêng theo, mắt nhắm híp. Bàn chân vẽ ĐÈ lên mặt (`gp`) — không thì mặt che mất chân.
   */
  groomFace(times = 3) {
    this.#only('groomFace', ['cat']);
    const t = this.tl(), s = this.s, n = clamp(Math.round(times), 1, 6), beat = RigThu.GROOM_BEAT, N = this.NGHI;
    t.to(s, { ngoi: 1, duration: 0.25, ease: 'power2.inOut' }, 0);
    t.to(s, { tnNhac: 1, tnGoc: 112, gp: 1, dau: 13, dauX: -3, dauY: 9, matY: 0.6, nhinY: 1.5, taiL: -0.2, taiR: -0.2, duration: 0.4, ease: 'power2.out' }, 0.15);
    // liếm lòng chân hai cái
    for (let i = 0; i < 2; i++) {
      const a = 0.6 + i * 0.45;
      t.to(s, { luoi: 0.8, mieng: 0.3, dauY: 11, duration: 0.15, ease: 'power1.out' }, a).to(s, { luoi: 0, mieng: 0.05, dauY: 8, duration: 0.2, ease: 'power1.in' }, a + 0.2);
    }
    // quệt: chân đưa lên qua má tới tai (đầu nghiêng đón chân, tai bên ấy gập), giữ trên cao một nhịp, rồi hạ về miệng
    let at = 1.55;
    for (let i = 0; i < n; i++) {
      t.to(s, { tnGoc: RigThu.GROOM_REACH, dau: -9, dauX: 4, dauY: 5, matY: 0.92, taiR: 0.5, taiL: -0.3, duration: beat * 0.4, ease: 'sine.inOut' }, at)
       .to(s, { tnGoc: 150, duration: beat * 0.2, ease: 'sine.inOut' }, at + beat * 0.4)
       .to(s, { tnGoc: 112, dau: 13, dauX: -3, dauY: 9, matY: 0.6, taiR: -0.2, taiL: -0.2, duration: beat * 0.4, ease: 'sine.inOut' }, at + beat * 0.6);
      if (i < n - 1 && i % 2 === 1) t.to(s, { luoi: 0.7, mieng: 0.25, duration: 0.12 }, at + beat).to(s, { luoi: 0, mieng: 0.05, duration: 0.15 }, at + beat + 0.12);
      at += beat;
    }
    t.to(s, { gp: 0, duration: 0.01 }, at + 0.25);
    this.#khep(t, 0.45, at + 0.3, { gp: N.gp });
    return t;
  }

  /**
   * NẰM Ổ BÁNH MÌ (mèo, `hold` giây — mặc định 2; KHÔNG phải thế giữ, xong thì ngồi dậy như lúc nghỉ): hạ người sát sàn, chân trước
   * và chân sau gập dưới bụng, đuôi quấn sát thân, đầu rụt vào vai — một khối tròn gọn như ổ bánh mì; mắt lim dim, thở chậm.
   */
  loaf(hold = 2) {
    this.#only('loaf', ['cat']);
    const t = this.tl(), s = this.s, h = Math.max(0.8, hold);
    t.to(s, { ngoi: 0, ...RigThu.LOAF, duration: 0.7, ease: 'power2.inOut' }, 0);
    for (let a = 0.8, i = 0; a < 0.7 + h; a += 0.7, i++) t.to(s, { tho: i % 2 ? 0 : 1, duration: 0.7, ease: 'sine.inOut' }, a);      // thở chậm
    this.#khep(t, 0.55, 0.7 + h);
    return t;
  }

  /**
   * CHỚP MẮT CHẬM (mèo, `times` lần — mặc định 2): nhìn người, từ từ nhắm mắt (0,8 s), GIỮ nhắm 1 s, từ từ mở (0,8 s) — dấu hiệu tin cậy
   * của mèo. Tai thả lỏng, nét mặt cười; mắt nhắm hẳn nên người xem thưa thấy được.
   */
  slowBlink(times = 2) {
    this.#only('slowBlink', ['cat']);
    const t = this.tl(), s = this.s, n = clamp(Math.round(times), 1, 4), beat = RigThu.BLINK_BEAT, N = this.NGHI;
    t.to(s, { dau: 5, dauY: -1, nhinX: 1.2, cuoi: 1, taiL: 0.25, taiR: 0.25, duration: 0.35, ease: 'power2.out' }, 0);
    for (let i = 0; i < n; i++) {
      const a = 0.5 + i * beat;
      t.to(s, { matY: 1, duration: 0.8, ease: 'sine.inOut' }, a).to(s, { matY: N.matY, duration: 0.8, ease: 'sine.inOut' }, a + 1.8);
      if (RigThu.AUTO_MARKS && i === 0) markTweens(t, this.m, 'heart', a + 0.7, 1.4);
    }
    this.#khep(t, 0.4, 0.5 + n * beat - 0.2);
    return t;
  }

  /**
   * VỜN ĐỒ CHƠI (mèo, `times` cú — mặc định 3): thụp người, lắc mông, một cuộn len hiện ra trước mặt; mỗi cú chân trước quệt trúng thì
   * cuộn len nảy lên, lăn xa thêm một đoạn (TOY_HOP), mèo chồm theo; xong cuộn len lăn mất.
   */
  batToy(times = 3) {
    this.#only('batToy', ['cat']);
    const t = this.tl(), s = this.s, n = clamp(Math.round(times), 1, 6), x0 = RigThu.TOY_X, hop = RigThu.TOY_HOP;
    let at = this.#dung(t, 0);
    t.set(s, { toyX: x0, toyY: 0, toyR: 0 }, at);
    t.to(s, { truocY: 16, sauY: 5, tnX: 8, dauY: 7, dauX: 10, taiL: 0.9, taiR: 0.9, dongTu: 1.9, duoi: -34, nhinX: 2, nhinY: 1, cuoi: 0, duration: 0.35, ease: 'power2.out' }, at);
    t.fromTo(s, { yarn: 0 }, { yarn: 1, duration: 0.3, ease: 'back.out(2)', immediateRender: false }, at + 0.05);
    at += 0.45;
    const per = 1.15;
    for (let i = 0; i < n; i++) {
      const a = at + i * per, hit = a + 0.62;
      for (let k = 0; k < 3; k++) t.to(s, { sauX: k % 2 ? -3 : 3, duoi: k % 2 ? -40 : -28, duration: 0.1, ease: 'sine.inOut' }, a + k * 0.1);      // lắc mông
      // giơ chân lên, vồ tới, trúng thì thu lại; vai chồm dần về phía cuộn len
      t.to(s, { tnNhac: 1, tnGoc: 28, truocX: 3 + 4 * i, truocY: 18, duration: 0.28, ease: 'power2.out' }, a + 0.3)
       .to(s, { tnGoc: 78 + 3 * i, truocY: 20, duration: 0.1, ease: 'power3.in' }, hit - 0.1)
       .to(s, { tnGoc: 36, duration: 0.22, ease: 'power2.out' }, hit + 0.1);
      t.to(s, { toyX: x0 + hop * (i + 1), duration: 0.5, ease: 'power1.out' }, hit)
       .to(s, { toyY: 26, duration: 0.2, ease: 'power2.out' }, hit).to(s, { toyY: 0, duration: 0.22, ease: 'bounce.out' }, hit + 0.2)
       .to(s, { toyR: 170 * (i + 1), duration: 0.5, ease: 'power1.out' }, hit);
      t.to(s, { nhinX: 2.4, dauX: 12 + 2 * i, duration: 0.25 }, hit);
    }
    at += n * per;
    t.to(s, { toyX: x0 + hop * (n + 1.5), toyR: 170 * (n + 1.5), yarn: 0, duration: 0.5, ease: 'power1.out' }, at);
    this.#khep(t, 0.45, at + 0.2);
    return t;
  }

  /**
   * CONG LƯNG DỰNG LÔNG (mèo, `hold` giây — mặc định 1,4): đứng nghiêng người, lưng cong vồng cao, lông dựng răng cưa (hình to ra), đuôi dựng
   * lên xù như bàn chải, chân cứng nhón lên, tai ép ra sau, khè. Khác `hiss` ở chỗ cả THÂN to ra, không chỉ gương mặt.
   */
  archBack(hold = 1.4) {
    this.#only('archBack', ['cat']);
    const t = this.tl(), s = this.s, h = Math.max(0.8, hold);
    let at = this.#dung(t, 0);
    // giật mình nhảy tại chỗ, rồi đáp xuống thành thế cong lưng
    t.to(s, { y: -14, cong: 1, phong: 0.6, xu: 1, duration: 0.14, ease: 'power2.out' }, at)
     .to(s, { y: 0, duration: 0.14, ease: 'power2.in' }, at + 0.14);
    t.to(s, { cong: 2.6, phong: 1, xu: 1.5, truocY: -10, sauY: -12, tnX: -6, snX: 6, duoi: 28, duoiCong: 0.95, taiL: -2.6, taiR: -2.6, dongTu: 0.35, matY: 0.3, cuoi: -0.8, dau: -6, dauY: 6,
              duration: 0.3, ease: 'back.out(1.6)' }, at);
    t.to(s, { mieng: 0.85, nanh: 1, duration: 0.15 }, at + 0.25);
    for (let i = 0; i < Math.round(h / 0.1); i++) t.to(s, { dauX: i % 2 ? -1.4 : 1.4, duoi: i % 2 ? 24 : 32, phong: i % 2 ? 0.92 : 1, duration: 0.1 }, at + 0.45 + i * 0.1);      // lông rung
    at += 0.45 + h;
    t.to(s, { mieng: 0.1, nanh: 0, duration: 0.15 }, at);
    this.#khep(t, 0.6, at + 0.1);
    return t;
  }

  /**
   * CHUI HỘP (mèo, `hold` giây — mặc định 2): một cái hộp các-tông hiện ra ngay trước mặt, mèo thụp người nhắm rồi nhảy vào, ngồi gọn trong
   * hộp — chỉ đầu và tai thò lên khỏi miệng hộp, mắt lim dim, gừ gừ, đuôi vẩy — rồi nhảy ra, hộp biến mất.
   */
  sitInBox(hold = 2) {
    this.#only('sitInBox', ['cat']);
    const t = this.tl(), s = this.s, h = Math.max(0.8, hold), x0 = s.x, dir = s.huong < 0 ? -1 : 1, bx = x0 + dir * RigThu.BOX_X, N = this.NGHI;
    t.set(s, { boxX: bx }, 0);
    t.fromTo(s, { box: 0 }, { box: 1, duration: 0.4, ease: 'back.out(2.2)', immediateRender: false }, 0);
    let at = this.#dung(t, 0.1);
    // ngó cái hộp, thụp người lấy đà, lắc mông
    t.to(s, { truocY: 14, sauY: 6, dauY: 5, dauX: 8, nhinX: 2, taiL: 0.8, taiR: 0.8, dongTu: 1.7, duoi: -30, duration: 0.3, ease: 'power2.out' }, at);
    for (let k = 0; k < 4; k++) t.to(s, { sauX: k % 2 ? -3 : 3, duoi: k % 2 ? -38 : -26, duration: 0.1, ease: 'sine.inOut' }, at + 0.3 + k * 0.1);
    at += 0.8;
    // nhảy vào: một vòng cung qua miệng hộp, đáp xuống ngồi
    t.to(s, { x: bx, duration: 0.5, ease: 'sine.inOut' }, at);
    t.to(s, { y: -62, truocY: -6, sauY: -2, tnX: 12, txX: 12, snX: -8, duration: 0.25, ease: 'power2.out' }, at).to(s, { y: 6, truocY: 0, sauY: 0, tnX: 0, txX: 0, snX: 0, duration: 0.25, ease: 'power2.in' }, at + 0.25);
    t.to(s, { ngoi: 1, duoi: 0, dongTu: 1, nhinX: 0, dauX: 0, dauY: -3, dau: 0, duration: 0.3 }, at + 0.3);
    at += 0.6;
    // ngồi gọn trong hộp: lim dim, cười, gừ gừ
    t.to(s, { matY: 0.85, cuoi: 1, taiL: 0.2, taiR: 0.2, duration: 0.35, ease: 'power2.out' }, at);
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, 'heart', at + 0.3, Math.max(0.4, h - 0.5));
    for (let a = at + 0.2, i = 0; a < at + h; a += 0.1, i++) t.to(s, { tho: i % 2 ? 0 : 1, duration: 0.1, ease: 'sine.inOut' }, a);
    t.to(s, { dau: 4, dauX: 2, duration: 0.7, ease: 'sine.inOut', yoyo: true, repeat: 1 }, at + 0.3);
    at += h;
    // nhảy ra
    t.to(s, { matY: N.matY, duration: 0.15 }, at);
    t.to(s, { x: x0, duration: 0.5, ease: 'sine.inOut' }, at + 0.1);
    t.to(s, { y: -58, truocY: -6, tnX: 12, txX: 12, duration: 0.25, ease: 'power2.out' }, at + 0.1).to(s, { y: 0, truocY: 3, tnX: 0, txX: 0, duration: 0.25, ease: 'power2.in' }, at + 0.35);
    t.to(s, { box: 0, duration: 0.35, ease: 'back.in(2)' }, at + 0.75);
    this.#khep(t, 0.4, at + 0.65, { x: x0 });
    return t;
  }

  /**
   * NHẢY VUI (thỏ, `times` cú — mặc định 2): thụp, bật cao, GIỮA KHÔNG TRUNG xoay mình — thân nghiêng, bề ngang hẹp lại như vặn người —
   * hai chân sau đá tung ra sau, tai bay, rồi đáp xuống; cú sau vặn về phía ngược lại.
   */
  binky(times = 2) {
    this.#only('binky', ['rabbit']);
    const t = this.tl(), s = this.s, n = clamp(Math.round(times), 1, 5), held = s.huong;
    let at = this.#dung(t, 0);
    for (let i = 0; i < n; i++) {
      const g = i % 2 ? -1 : 1;
      t.to(s, { sauY: 8, truocY: 6, dauY: 4, taiL: 0.3, taiR: 0.3, duration: 0.16, ease: 'power2.in' }, at);
      t.to(s, { y: -62, sauY: -4, truocY: -8, tnX: 14, txX: 14, snX: -34, sxX: -42, snY: 26, sxY: 32, nghieng: 20 * g, huong: held * 0.45, dau: -14 * g, taiL: -0.8, taiR: -0.8, matY: 0.5, cuoi: 1,
                mieng: 0.3, duoi: 0, duration: 0.3, ease: 'power2.out' }, at + 0.16);
      t.to(s, { snX: -44, sxX: -34, nghieng: -16 * g, huong: held * 0.6, duration: 0.2, ease: 'sine.inOut' }, at + 0.46);       // vặn nốt, đá cú thứ hai
      t.to(s, { y: 0, snX: 0, sxX: 0, snY: 0, sxY: 0, tnX: 0, txX: 0, nghieng: 0, huong: held, sauY: 5, truocY: 4, dau: 0, taiL: 0.2, taiR: 0.2, mieng: 0, duration: 0.24, ease: 'power2.in' }, at + 0.66);
      t.to(s, { sauY: 0, truocY: 0, dauY: 0, matY: 0, duration: 0.2 }, at + 0.9);
      at += 1.2;
    }
    this.#khep(t, 0.4, at, { huong: held });
    return t;
  }

  /**
   * NẰM VẬT RA (thỏ, THẾ GIỮ — `standUp()` để dậy, như `lieDown`): đột ngột đổ nghiêng, bẹp xuống sàn, bốn chân duỗi ra hai phía, đầu
   * gục nghiêng, tai xoè phẳng, mắt lim dim — thoải mái hết cỡ. Các động tác sau (nghiêng đầu, giật mũi…) vẫn diễn khi đang nằm vật.
   */
  flop() {
    this.#only('flop', ['rabbit']);
    const t = this.tl(), s = this.s;
    let at = this.#dung(t, 0);
    t.to(s, { nghieng: -7, truocY: -3, taiL: -0.3, taiR: -0.3, duration: 0.2, ease: 'power2.out' }, at);       // chao đảo trước khi đổ
    t.set(s, { nam: 1, flop: 1 }, at + 0.2);
    t.to(s, { y: -5, duration: 0.1, ease: 'power2.out' }, at + 0.2).to(s, { y: 0, duration: 0.15, ease: 'bounce.out' }, at + 0.3);
    this.#khep(t, 0.4, at + 0.2, { nam: 1, flop: 1, ngoi: 0 });
    t.to(s, { nghieng: 0, duration: 0.3, ease: 'power2.out' }, at + 0.35);
    // nằm thả lỏng thêm ~1,5 s (người xem thưa phải thấy dáng này): thở chậm, một tai khẽ giật
    for (let a = at + 0.7, i = 0; i < 2; a += 0.8, i++) t.to(s, { tho: 1 - i % 2, duration: 0.8, ease: 'sine.inOut' }, a);
    t.to(s, { taiR: -0.8, duration: 0.15, yoyo: true, repeat: 1 }, at + 1.5).to(s, { tho: 0, duration: 0.2 }, at + 2.3);
    return t;
  }

  /**
   * ĐỨNG HAI CHÂN (thỏ, `hold` giây — mặc định 1,6): vươn thẳng người trên hai chân sau, hai chân trước co gọn trước ngực, tai dựng cao, ngóng
   * sang trái rồi sang phải — như kính tiềm vọng — rồi hạ xuống ngồi.
   */
  periscope(hold = 1.6) {
    this.#only('periscope', ['rabbit']);
    const t = this.tl(), s = this.s, h = Math.max(0.8, hold);
    let at = this.#dung(t, 0);
    t.to(s, { truocY: -34, truocX: -22, sauY: -9, sauX: -4, snX: 6, sxX: 6, tnNhac: 1, txNhac: 1, tnGoc: 38, txGoc: 28, dauY: -4, dau: 0, taiL: -0.3, taiR: -0.3, matY: -0.1, nhinY: -0.6, dongTu: 1.2,
              duration: 0.45, ease: 'power2.out' }, at);
    at += 0.55;
    // ngóng: đầu quay qua lại, mắt liếc theo
    const look = [[-7, -1.4], [7, 1.4], [-5, -1], [5, 1]];
    const k = Math.max(2, Math.floor(h / 0.6));
    for (let i = 0; i < k; i++) { const [d, nx] = look[i % 4]; t.to(s, { dau: d, nhinX: nx, dauX: d * 0.6, duration: 0.3, ease: 'sine.inOut' }, at + i * (h / k)); }
    at += h;
    t.to(s, { dau: 0, nhinX: 0, dauX: 0, duration: 0.2 }, at);
    this.#khep(t, 0.5, at + 0.1);
    return t;
  }

  /**
   * GIẬT MŨI (thỏ, `hold` giây — mặc định 1,6; cận cảnh): mũi hồng giật liên tục (phình ra, nhích lên), ria hất lên hất xuống, hai tai xoay
   * mỗi bên một hướng như dò âm thanh, miệng nhóp nhép khẽ.
   */
  noseTwitch(hold = 1.6) {
    this.#only('noseTwitch', ['rabbit']);
    const t = this.tl(), s = this.s, h = Math.max(0.8, hold);
    let at = this.#dung(t, 0);
    t.to(s, { twitch: 1, dauY: -2, dau: 3, nhinY: 0.6, dongTu: 1.15, taiL: 0.3, taiR: -0.25, duration: 0.3, ease: 'power2.out' }, at);
    at += 0.3;
    const beat = 0.12, n = Math.floor(h / beat);
    for (let i = 0; i < n; i++) {
      const on = i % 2 === 0;
      t.to(s, { nose: on ? 1 : 0, ria: on ? 11 : -3, mieng: on ? 0.16 : 0.02, duration: beat, ease: 'sine.inOut' }, at + i * beat);
    }
    // tai xoay dò âm thanh: mỗi bên một hướng, đổi bên giữa chừng
    t.to(s, { taiL: -0.3, taiR: 0.45, duration: 0.4, ease: 'sine.inOut' }, at + h * 0.45);
    t.to(s, { dau: -3, dauX: -2, duration: 0.5, ease: 'sine.inOut' }, at + h * 0.3);
    at += h;
    t.to(s, { nose: 0, ria: 0, twitch: 0, mieng: 0, duration: 0.2 }, at);
    this.#khep(t, 0.4, at + 0.1);
    return t;
  }

  /**
   * NHAI: vừa đớp được bánh thưởng / viên thuốc — hàm nhóp nhép `times` nhịp, mắt híp khoái chí, rồi liếm mép hai cái.
   * `scene.py` tự cho con vật nhai khi người `giveTreat` nó.
   */
  chew(times = 4) {
    const t = this.tl(), s = this.s, N = this.NGHI;
    t.to(s, { dau: N.dau - 4, dauY: N.dauY - 2, matY: 0.4, cuoi: 0.8, taiL: 0.5, taiR: 0.5, duration: 0.15, ease: 'power2.out' }, 0);
    const beat = RigThu.CHEW_BEAT;
    for (let i = 0; i < times; i++) {
      const a = 0.15 + i * beat;
      // Đủ rõ ở cỡ trung cảnh: hàm há 0,5 và cả đầu nhấp theo (bản trước há 0,32 — Gemini không thấy con chó nhai).
      // Đợt 36: há LỚN (`gape` 0,8) giữ nửa nhịp rồi khép hẳn nửa nhịp — nhịp CHEW_BEAT (≥ 0,35 s; bản trước 0,24 s, người chấm vẫn
      // thấy "miệng khép, không nhai").
      t.to(s, { mieng: 0.5, gape: 0.8, dauY: N.dauY + 1.5, dau: N.dau - 1, duration: beat * 0.35, ease: 'sine.out' }, a)
       .to(s, { mieng: 0.04, gape: 0, dauY: N.dauY - 2.5, dau: N.dau - 5, duration: beat * 0.35, ease: 'sine.in' }, a + beat * 0.5);
    }
    const end = 0.15 + times * beat;
    for (let i = 0; i < 2; i++) t.to(s, { luoi: 0.55, mieng: 0.22, duration: 0.1, ease: 'power2.out' }, end + i * 0.3).to(s, { luoi: 0, mieng: 0, duration: 0.14, ease: 'power2.in' }, end + i * 0.3 + 0.12);
    this.#khep(t, 0.35, end + 0.65);
    return t;
  }

  static CHEW_BEAT = 0.45;      // giây mỗi nhịp nhai (đợt 36: 0,24 → 0,45)

  /* ------------------------------------------- ĐỢT 35: LĂN NGỬA, ĐUỔI ĐUÔI, NHÀO, LIẾM, NẤP, GẶM CÀ RỐT */

  // Động tác chỉ hợp với vài loài: báo lỗi rõ thay vì diễn sai (thỏ không đuổi đuôi, chó không nhào bột).
  #only(name, kinds) {
    if (kinds.includes(this.nv.loai)) return;
    const say = { dog: 'dogs', cat: 'cats', rabbit: 'the rabbit' };
    throw new Error(`[character] ${name}: not for ${this.nv.loai === 'rabbit' ? 'a rabbit' : `a ${this.nv.loai}`} — ${name} is for ${kinds.map((k) => say[k]).join(' and ')}`);
  }

  /**
   * LĂN NGỬA (chó, mèo): nằm xuống, lăn ngửa bụng lên trời, bốn chân co lại đạp đạp trên không, đuôi quét sàn, lưng uốn qua
   * lại `hold` giây — rồi lăn về và đứng (mèo: ngồi) dậy. Đầu không lộn ngược: tựa trên sàn cạnh vai, mặt ra người xem.
   */
  rollOver(hold = 2.4) {
    this.#only('rollOver', ['dog', 'cat']);
    const t = this.tl(), s = this.s, dog = this.nv.loai === 'dog';
    let at = this.#dung(t, 0);
    // Nằm xuống (thân hạ sát sàn), rồi lăn: chân trước co về ngực, chân sau co lên bụng — lật lên thì thành bốn chân chổng trời.
    t.to(s, { truocY: 12, sauY: 12, nam: 0, dau: 6, dauY: 6, taiL: 0.3, taiR: 0.3, cuoi: 0.8, duration: 0.35, ease: 'power2.in' }, at);
    at += 0.35;
    const up = { tnNhac: 1, txNhac: 1, tnGoc: -24, txGoc: -8, snX: 10, sxX: 18, snY: -12, sxY: -6 };
    t.to(s, { lan: 1, ...up, dau: -24, dauX: 0, dauY: 0, mieng: 0.5, luoi: dog ? 0.9 : 0.3, matY: 0.4, taiL: -0.5, taiR: -0.5, duoi: dog ? -96 : -70, duoiCong: dog ? -0.6 : 0.3,
              duration: 0.5, ease: 'power2.inOut' }, at);
    at += 0.5;
    // Đạp chân luân phiên, lưng uốn qua lại, đầu lắc lư khoái chí; đuôi quét sàn (chó vẫy nhanh, mèo quẫy chậm).
    for (let a = at, i = 0; a < at + hold - 0.05; a += 0.2, i++) {
      const g = i % 2 ? 1 : -1;
      t.to(s, { tnGoc: -24 + 16 * g, txGoc: -8 - 16 * g, snY: -12 + 8 * g, sxY: -6 - 8 * g, sauX: 3 * g, truocX: -2 * g, dau: -24 + 6 * g, duration: 0.2, ease: 'sine.inOut' }, a);
    }
    const beats = Math.max(2, Math.round(hold / (dog ? 0.13 : 0.3)));
    this.#vay(t, at, beats, dog ? 34 : 22, hold / beats, dog ? -96 : -70);
    this.#chop(t, at + hold * 0.55);
    at += hold;
    t.to(s, { lan: 0, tnNhac: 0, txNhac: 0, tnGoc: 0, txGoc: 0, snX: 0, sxX: 0, snY: 0, sxY: 0, sauX: 0, truocX: 0, dau: 6, dauY: 6, duration: 0.45, ease: 'power2.inOut' }, at);
    this.#khep(t, 0.4, at + 0.45);
    return t;
  }

  /**
   * ĐUỔI ĐUÔI (chó): chạy một vòng tròn nhỏ trên sàn `turns` vòng (1…5), một giây một vòng — quay qua quay lại, phía xa vòng nhỏ và
   * cao lên, đầu ngoảnh về cái đuôi cong lên, miệng đớp — rồi dừng
   * lại CHÓNG MẶT: người lảo đảo, mắt đảo vòng, lưỡi thè, dấu xoáy trên đầu. Xong đứng đúng chỗ cũ, quay đúng hướng cũ.
   */
  chaseTail(turns = 3) {
    this.#only('chaseTail', ['dog']);
    const t = this.tl(), s = this.s, x0 = s.x, y0 = s.y, co0 = s.co, held = s.huong < 0 ? -1 : 1, n = clamp(Math.round(turns), 1, 5);
    const R = RigThu.SPIN_RADIUS, per = RigThu.SPIN_TURN;
    let at = this.#dung(t, 0);
    // Thân CONG: đầu rụt hẳn ra sau, ngoảnh về phía đuôi, đuôi cong vồng lên ra trước — đầu và đuôi gần nhau trên lưng, như chữ C.
    t.to(s, { taiL: 0.9, taiR: 0.9, cuoi: 1, mieng: 0.5, luoi: 0.5, dongTu: 1.4, nhinX: -2.8, dauX: -28, dauY: -4, dau: 30, truocY: 8, sauY: -4, duoi: 70, duoiCong: 1.5,
              duration: 0.3, ease: 'power2.out' }, at);
    t.set(s, { spinX: x0, spinR: held * R }, at);
    t.to(s, { spin: 1, duration: 0.3 }, at);
    at += 0.25;
    // Pha `c` = số vòng đã chạy: con chó chạy trên một vòng tròn bán kính R trên SÀN, nhìn từ trước — sang ngang theo sin, quay mặt
    // theo cos (đổi bên ở hai mép vòng), nửa vòng phía sau nhỏ đi và cao lên (xa máy), nửa vòng phía trước to ra và thấp xuống.
    const go = (c) => {
      const th = 2 * Math.PI * c, cos = Math.cos(th), sin = Math.sin(th), a = Math.min(1, c * 3, (n - c) * 3);
      Object.assign(s, this.#buoc(c * 3.2, a, 14, 10));
      s.huong = held * (Math.abs(cos) < 0.02 ? (cos < 0 ? -0.02 : 0.02) : cos);
      s.x = x0 + held * R * sin;
      s.co = co0 * (1 - 0.16 * (1 - cos) / 2 * a);
      s.spinA = th; s.duoi = 70 + 14 * Math.sin(th * 3); s.mieng = 0.3 + 0.4 * Math.max(0, Math.sin(th * 4));
    };
    const pr = { _c: 0, get c() { return this._c; }, set c(v) { this._c = v; go(v); } };
    // Tốc độ ĐỀU (lượt ba): chậm-nhanh-chậm thì các vòng giữa chỉ ~1 s — người chấm xem thưa không thấy vòng.
    t.to(pr, { c: n, duration: n * per, ease: 'none' }, at);
    at += n * per;
    t.set(s, { huong: held, x: x0, y: y0, co: co0, rise: 0 }, at);
    t.to(s, { spin: 0, duration: 0.6 }, at);
    // CHÓNG MẶT: lảo đảo qua lại, đầu nghiêng theo, mắt đảo vòng (con ngươi chạy theo vòng tròn), một tai cụp một tai vểnh.
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, 'dizzy', at, 1.5);
    t.to(s, { matY: 0.4, mieng: 0.35, luoi: 0.9, taiL: -0.6, taiR: 0.7, dongTu: 1.1, dauX: 0, dauY: 0, truocY: 0, sauY: 0, duoi: -10, duoiCong: 0, duration: 0.3, ease: 'power2.out' }, at);
    for (let i = 0; i < 5; i++) {
      const g = i % 2 ? -1 : 1;
      t.to(s, { truocX: 6 * g, sauX: -4 * g, dau: 16 * g, dauX: 3 * g, duration: 0.34, ease: 'sine.inOut' }, at + i * 0.34);
    }
    const eye = { _a: 0, get a() { return this._a; }, set a(v) { this._a = v; s.nhinX = 2.2 * Math.cos(v); s.nhinY = 2.2 * Math.sin(v); } };
    t.to(eye, { a: Math.PI * 6, duration: 1.7, ease: 'none' }, at);
    this.#khep(t, 0.45, at + 1.7, { x: x0, huong: held, y: y0, co: co0 });
    return t;
  }
  static HIDE_SHORT = 36;      // nấp: thân dừng trước giữa người chừng ấy đơn vị (lượt bốn: 14 — đầu ló ra ngay dưới bàn tay buông của cô bé)
  static KNEAD_HEAD = { x: -12, y: -10 };   // lượt hai: đầu lùi / ngẩng lúc nhào
  static KNEAD_ANGLE = 108;    // đợt 36: chân nhấc TREO theo vai (`Nhac`), chĩa chéo lên trước 108° — như giơ chân bắt tay; bản trước dời bàn chân lên
                               // 36 đơn vị, bàn chân trắng nằm gọn trước ngực trắng, dưới cằm — ở góc trung không thấy
  static KNEAD_BEAT = 0.6;     // giây mỗi lần ấn (đợt 35, lượt ba: 0,36 — người chấm xem thưa chỉ thấy một chân nhấc nhẹ)
  static SPIN_RADIUS = 82;     // đường kính vòng ≥ một thân chó (vai–hông + hai bề dày thân ≈ 142)
  static SPIN_TURN = 1.3;      // giây mỗi vòng — người chấm xem thưa (~1 khung / giây)
  static SPIN_DEPTH = 14;      // vệt bụi: phía xa vòng cao hơn phía gần chừng ấy (đơn vị khung) — con chó KHÔNG nâng lên (bối cảnh 3D đổ bóng
                               // riêng trên sàn: nâng lên là lơ lửng); xa / gần chỉ bằng cỡ

  /**
   * NHÀO (mèo): ngồi xổm, ngực hạ thấp, hai chân trước luân phiên nhấc cao rồi ấn xuống `times` lần như nhào bột, mắt nhắm híp,
   * gừ gừ (người rung khẽ), đuôi dựng — mèo làm nũng trên chăn, trên đùi người.
   */
  knead(times = 6) {
    this.#only('knead', ['cat']);
    const t = this.tl(), s = this.s;
    let at = this.#dung(t, 0);
    // Ngồi xổm, ngực hạ thấp, mắt nhắm híp (không chớp: chớp mắt mở mắt ra lại), cười, đuôi dựng.
    // Lượt hai (đợt 36): đầu NGẨNG và LÙI về sau (KNEAD_HEAD) — đầu không che bàn chân đang giơ trước ngực.
    t.to(s, { truocY: 16, sauY: 6, tnX: 10, txX: 10, dau: -6, dauX: RigThu.KNEAD_HEAD.x, dauY: RigThu.KNEAD_HEAD.y, matY: 0.95, cuoi: 1, taiL: 0.3, taiR: 0.3, duoi: 30, duoiCong: 0.6, duration: 0.35, ease: 'power2.out' }, at);
    at += 0.3;
    const beat = RigThu.KNEAD_BEAT, end = at + times * beat;
    for (let i = 0; i < times; i++) {
      const a = at + i * beat, k = i % 2 ? 'tx' : 'tn', o = i % 2 ? 'tn' : 'tx';
      // nhấc hẳn một bàn lên cao (ngang ngực), GIỮ một nhịp, rồi ấn mạnh xuống — vai trĩu theo; bàn kia đang nằm ấn dưới sàn
      // Đợt 36: GIƠ HẲN chân ra trước (KNEAD_ANGLE) — bàn chân trắng ra ngoài hình ngực trắng, thấy trên nền; giữ trên
      // cao tới 65 % nhịp (người chấm xem thưa ~1 khung / giây: lượt đạt, lượt trượt khi bàn chân nằm trước ngực).
      t.to(s, { [k + 'Nhac']: 1, [k + 'Goc']: RigThu.KNEAD_ANGLE, [k + 'Y']: 0, [k + 'X']: 12, [o + 'Nhac']: 0, [o + 'Y']: 0, [o + 'X']: 10, truocY: 6, duration: 0.18, ease: 'power2.out' }, a)
       .to(s, { [k + 'Nhac']: 0, truocY: 20, duration: 0.18, ease: 'power2.in' }, a + beat * 0.65);
    }
    for (let a = at, i = 0; a < end; a += 0.09, i++) t.to(s, { tho: i % 2 ? 0 : 1, duration: 0.09, ease: 'sine.inOut' }, a);      // gừ gừ
    t.to(s, { dau: -2, dauX: RigThu.KNEAD_HEAD.x - 2, duration: 0.6, ease: 'sine.inOut', yoyo: true, repeat: 1 }, at + 0.4);
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, 'heart', at + 0.2, Math.max(0.4, times * beat - 0.6));      // làm nũng, khoái chí
    this.#khep(t, 0.4, end);
    return t;
  }

  // DÁNG LIẾM (đợt 35, lượt hai): dưới sàn — quay mặt về bàn tay, mõm hơi chúi, lưỡi dài chĩa chéo xuống về phía trước; trong
  // vòng tay — rướn hẳn lên, lưỡi hất ngược lên tới má người bế.
  static LICK_BEAT = 1.0;      // giây mỗi cái liếm (đợt 35, lượt ba: 0,4; đợt 40 C: 0,8 → 1,0 — cái liếm có đoạn giữ trên đích)
  static LICK_REACH = 1.9;     // lưỡi thè tối đa dài thêm bấy nhiêu lần (đợt 40 C: 1,2 → 1,9) — tools/scene.py dùng cùng số này cho bàn tay chìa ra
  static LICK_FLOOR = { dau: 8, dauX: 12, dauY: 0, liem: 1, liemGoc: 66 };
  static LICK_HELD = { dau: -18, dauX: 10, dauY: -62, liem: 1, liemGoc: 150 };
  // Người ĐỨNG (không quỳ): con vật chồm lên, hai chân trước tì lên chân người ấy, rướn mõm liếm bàn tay chìa ra ngang hông.
  static LICK_REAR = { truocY: -36, truocX: 10, sauY: 2, tnNhac: 1, txNhac: 1, tnGoc: 112, txGoc: 102, dau: -12, dauX: 12, dauY: -12, liem: 1, liemGoc: 108 };
  /** Người `who` đang đứng (không ngồi, không quỳ) — con vật chồm lên để liếm tay họ. */
  static standing(who) { return !!(who && who.s && typeof who.seatY === 'function' && !(who.s.seat > 0.5)); }

  /**
   * ĐẦU LƯỠI lúc liếm dưới sàn (đợt 35, lượt hai), trong khung 400 × 330 của con vật (tính cả quãng đã đi, theo hướng đang quay) —
   * người `offerHand` đặt lòng bàn tay ở đó (`set.target(…, 'tongue')`, hay đích là chính rig con vật).
   */
  // `side`: phía người chìa tay (1 = bên phải màn hình, −1 = bên trái) — con vật quay mặt về đó lúc liếm; bỏ trống = hướng đang quay.
  // `rear`: dáng chồm lên (người đứng — `LICK_REAR`).
  lickPoint(side = null, { rear = false } = {}) {
    const s = this.#view(), nv = this.nv, { S, ng } = this.#khung(), P = rear ? RigThu.LICK_REAR : RigThu.LICK_FLOOR, k = nv.mom.co, sc = nv.headScale || 1;
    const sx = S.x + (P.truocX || 0) - (s.truocX || 0), sy = S.y + (P.truocY || 0) - (s.truocY || 0);
    const head = { x: sx + nv.dau.dx + P.dauX, y: sy + nv.dau.dy + P.dauY - ng * 2 };
    const ty = nv.mom.y + 3.6 * k, len = 17 * k * (1 + RigThu.LICK_REACH) - 4.6 * k, g = P.liemGoc * RAD;
    const tip = { x: Math.sin(g) * len, y: ty + Math.cos(g) * len }, a = P.dau * RAD;
    const bx = head.x + sc * (tip.x * Math.cos(a) - tip.y * Math.sin(a)), by = head.y + sc * (tip.x * Math.sin(a) + tip.y * Math.cos(a));
    const flip = side ? (side < 0 ? -1 : 1) : s.huong < 0 ? -1 : 1, away = this.isCarried();
    return { x: 200 + (bx - 200) * flip + (away ? 0 : s.x + this.dropX()), y: by + (away ? 0 : s.y) };
  }

  /**
   * LIẾM (chó, mèo) `times` cái: con vật đang được BẾ (hay `{ face: true }`) thì rướn cổ lên liếm má người bế, lưỡi hất lên; đứng
   * dưới sàn thì quay về phía `target` (rig người, phần tử, { x, y } trong khung của nó) và liếm bàn tay chìa ra trước mõm — người
   * ấy `offerHand(pet)` cùng lúc (tools/scene.py tự thêm), lòng bàn tay ở đầu lưỡi (`lickPoint()`). Lưỡi dài thè ra thụt vào, mắt
   * híp, chó vẫy đuôi.
   */
  lick(target = null, times = 5, { face = null } = {}) {
    this.#only('lick', ['dog', 'cat']);
    // `face: true`: đang trong vòng tay `target` — liếm MẶT (tools/scene.py báo; lúc dựng bước, hình nó có thể chưa nằm trong tay).
    const t = this.tl(), s = this.s, carried = face === null ? this.isCarried() : !!face, dog = this.nv.loai === 'dog', held = s.huong < 0 ? -1 : 1;
    let at = 0, side = held;
    if (!carried && target && typeof target === 'object') {
      const box = target.getBoundingClientRect ? target.getBoundingClientRect() : null;
      const there = typeof target.centerX === 'function' ? target.centerX() : box ? box.left + box.width / 2 : null;
      if (there !== null) side = there - this.centerX() < 0 ? -1 : 1;
      else if (typeof target.x === 'number') side = target.x - 200 - s.x < 0 ? -1 : 1;
      if (side !== held) { t.to(s, { huong: side, duration: 0.22, ease: 'power1.inOut' }, 0); at = 0.22; }
    }
    if (!carried) at = this.#dung(t, at);
    // Lượt bốn: dưới sàn con vật ĐỨNG bốn chân liếm bàn tay người hạ xuống trước mõm (chồm lên thì trông như lơ lửng giữa không trung).
    const pose = carried ? RigThu.LICK_HELD : RigThu.LICK_FLOOR;
    t.to(s, { ...pose, luoi: 0.5, matY: 0.6, cuoi: 1, taiL: 0.6, taiR: 0.6, mieng: 0.45, duration: 0.3, ease: 'power2.out' }, at);
    at += 0.3;
    const beat = RigThu.LICK_BEAT;
    for (let i = 0; i < times; i++) {
      // Đợt 40 C — người chấm bảo liếm "đọc nhỏ": mỗi cái liếm là lưỡi thè DÀI hết cỡ (`LICK_REACH`), GIỮ trên tay / má gần nửa nhịp
      // và quệt qua lại hai lần (đầu nhích), rồi mới thụt nửa chừng — ở ~1 khung / giây khung nào cũng thấy lưỡi nằm trên đích.
      const a = at + i * beat;
      t.to(s, { luoi: 1, mieng: 0.6, dauX: pose.dauX + 4, dauY: pose.dauY - 2, dau: pose.dau - 2, duration: 0.18, ease: 'power2.out' }, a)
       .to(s, { dauX: pose.dauX + 1, dau: pose.dau + 3, duration: 0.26, ease: 'sine.inOut' }, a + 0.22)
       .to(s, { dauX: pose.dauX + 4, dau: pose.dau - 2, duration: 0.26, ease: 'sine.inOut' }, a + 0.48)
       .to(s, { luoi: 0.4, mieng: 0.4, dauX: pose.dauX, dauY: pose.dauY, dau: pose.dau, duration: 0.22, ease: 'power2.in' }, a + beat * 0.76);
    }
    if (dog) this.#vay(t, at, times * 3, 36, beat / 3);
    else t.to(s, { duoi: this.NGHI.duoi + 16, duoiCong: this.NGHI.duoiCong + 0.35, duration: 0.5, ease: 'sine.inOut' }, at);
    this.#khep(t, 0.45, at + times * beat, { huong: side });
    return t;
  }

  // Chỗ (s.x) để THÂN con vật đứng ngay sau `target`: rig (người), phần tử, hay { x } trong khung của chính nó (set.target).
  #behind(target) {
    const mid = (this.nv.H0.x + this.nv.S0.x) / 2;
    if (target && typeof target.x === 'number' && typeof target.centerX !== 'function' && !target.getBoundingClientRect) return target.x - mid;
    const frame = this.svg.getBoundingClientRect(), scale = Math.min(frame.width / KHUNG.w, frame.height / KHUNG.h) || 1;
    const box = target && target.getBoundingClientRect ? target.getBoundingClientRect() : null;
    const there = target && typeof target.centerX === 'function' ? target.centerX() : box ? box.left + box.width / 2 : null;
    if (there === null) throw new Error('[character] hide(target): target must be a rig, an element or { x, y } in the pet frame');
    return this.s.x + (there - this.centerX()) / scale + (200 - mid);
  }

  /**
   * NẤP (mọi loài): giật mình (tai cụp, mắt trợn, dấu "!"), chạy tới nấp SAU `target` (bỏ trống: nấp tại chỗ — đã đứng sau đồ đạc) — một người (rig), một phần tử, hay { x }
   * trong khung của nó — rồi quay lại thụp xuống và LÓ ĐẦU ra nhìn `peeks` lần, run run; ở lại chỗ nấp. Để nó khuất sau
   * người ấy: bối cảnh 3D — đặt con vật xa máy hơn (z nhỏ hơn 60–120: gần quá thì trông như chạy xuyên qua chân); cảnh 2D — host của người ấy SAU host con vật.
   */
  hide(target = null, { peeks = 2 } = {}) {
    const t = this.tl(), s = this.s, x0 = s.x, held = s.huong < 0 ? -1 : 1, dog = this.nv.loai === 'dog', rabbit = this.nv.loai === 'rabbit';
    // Không có đích: nấp TẠI CHỖ (đã đứng sau đồ đạc) — giật mình, quay lại, thụp xuống, ló đầu ra.
    const mid = target ? this.#behind(target) : x0, way = Math.abs(mid - x0) < 1 ? held : mid < x0 ? -1 : 1;
    // Thân dừng TRƯỚC giữa người ấy một chút (chưa chạy hết): quay lại nhìn về phía vừa chạy tới thì đầu nằm ngay mép chân họ, ló ra
    // là thấy cả đầu.
    const goal = target ? mid - way * RigThu.HIDE_SHORT : x0, dist = goal - x0, dir = Math.abs(dist) < 1 ? held : dist < 0 ? -1 : 1, back = target ? -dir : held;
    const scared = { taiL: -1.6, taiR: -1.6, dongTu: 1.8, matY: -0.1, cuoi: -0.6, mieng: 0, ...(rabbit ? {} : { duoi: dog ? -112 : -84, duoiCong: dog ? -1.1 : 0.45 }) };
    let at = this.#dung(t, 0);
    t.to(s, { ...scared, truocY: 7, sauY: 9, dauY: 6, duration: 0.18, ease: 'back.out(2)' }, at);
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, '!', at, 0.7);
    at += 0.3;
    if (dir !== held) { t.to(s, { huong: dir, duration: 0.2, ease: 'power1.inOut' }, at); at += 0.2; }
    if (Math.abs(dist) > 6) {
      t.to(s, { truocY: 0, sauY: 0, dauY: 0, duration: 0.12 }, at);
      at = this.#di(t, at, Math.max(2, Math.round(Math.abs(dist) / 50)), 0.3, { quang: dist, x0, A: 16, cao: 11 });
      t.to(s, { ...scared, duration: 0.1 }, at - 0.1);
    }
    // Quay mặt ra phía vừa chạy tới (cái làm nó sợ), thụp người sau chân người kia, đầu rụt lại.
    t.to(s, { huong: back, x: goal, duration: 0.25, ease: 'power1.inOut' }, at); at += 0.25;
    t.to(s, { truocY: 12, sauY: 13, dauX: -12, dauY: 10, dau: 4, duration: 0.3, ease: 'power2.out' }, at); at += 0.3;
    const from = at;
    for (let i = 0; i < Math.max(1, peeks); i++) {
      t.to(s, { dauX: 18, dauY: 4, dau: -8, nhinX: 2, truocX: 8, duration: 0.3, ease: 'power2.out' }, at)          // ló đầu ra
       .to(s, { dauX: 2, dauY: 10, dau: 4, nhinX: 0, truocX: 2, duration: 0.25, ease: 'power2.in' }, at + 1.0);     // rụt vào (ít: rụt sâu thì đầu nằm dưới bàn tay buông của người ấy)
      at += 1.5;
    }
    for (let a = from, i = 0; a < at; a += 0.045, i++) t.to(s, { sauX: i % 2 ? -1.2 : 1.2, duration: 0.045, ease: 'none' }, a);     // run
    this.#khep(t, 0.45, at - 0.2, { x: goal, huong: back });
    return t;
  }

  /**
   * GẶM CÀ RỐT (thỏ): ngồi, hai chân trước ôm củ cà rốt (hiện ra trong tay) đưa lên miệng, gặm `bites` miếng — miệng nhóp nhép,
   * đầu nhấp nhô, củ ngắn dần — rồi miếng cuối hết sạch, liếm mép.
   */
  eatCarrot(bites = 4) {
    this.#only('eatCarrot', ['rabbit']);
    const t = this.tl(), s = this.s, n = clamp(Math.round(bites), 2, 8), bite = RigThu.BITE;
    t.to(s, { ngoi: 1, duration: 0.25, ease: 'power2.inOut' }, 0);
    t.to(s, { tnNhac: 1, txNhac: 1, tnGoc: 132, txGoc: 122, truocY: -5, dau: 5, dauY: 3, nhinY: 1, matY: 0.25, cuoi: 0.6, taiL: 0.15, taiR: 0.15, duration: 0.35, ease: 'power2.out' }, 0.1);
    t.fromTo(s, { carrot: 0 }, { carrot: 1, duration: 0.12, ease: 'none', immediateRender: false }, 0.3);
    // Củ cà rốt NGUYÊN giữ 1 s cho thấy rõ, rồi mỗi miếng (`BITE` giây): hai cú cắn, củ CỤT hẳn một khúc ở mặt cắt có vết cắn (xem `#veCarrot`),
    // vụn rơi từ miệng, nhai hai nhịp — và củ ĐỨNG YÊN ở độ dài mới tới hết miếng (đợt 40 C: người chấm xem thưa, ~1 khung / giây, thấy
    // một bậc ngắn lại cho từng khung). Miếng cuối còn một ĐOẠN CỤT, giữ trong tay gần 1 s (nhai) rồi mới được nhét vào miệng và nuốt.
    let at = 1.4;
    const stub = 0.1, last = n - 1;
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < 2; j++) {
        const a = at + j * 0.2;
        t.to(s, { mieng: 0.5, gape: 0.4, dauY: 7, duration: 0.08, ease: 'sine.out' }, a).to(s, { mieng: 0.05, gape: 0, dauY: 3, duration: 0.1, ease: 'sine.in' }, a + 0.1);
      }
      t.to(s, { carrot: i === last ? stub : 1 - (i + 1) * (1 - stub) / n, tnGoc: 132 - (i + 1) * 5 / n, duration: 0.1, ease: 'power1.out' }, at + 0.34)
       .fromTo(s, { crumb: 0 }, { crumb: 1, duration: 0.85, ease: 'none', immediateRender: false }, at + 0.34);
      for (let j = 0; j < 2; j++) t.to(s, { mieng: 0.22, dauY: 4, duration: 0.12, ease: 'sine.inOut' }, at + 0.55 + j * 0.28).to(s, { mieng: 0.04, dauY: 3, duration: 0.14, ease: 'sine.inOut' }, at + 0.67 + j * 0.28);
      at += bite;
    }
    // đoạn cuối: nhai (củ cụt vẫn trong tay), rồi nhét cả vào miệng — thụt dần vào, không biến mất tức thì
    for (let j = 0; j < 3; j++) t.to(s, { mieng: 0.25, dauY: 4, duration: 0.14, ease: 'sine.inOut' }, at + j * 0.3).to(s, { mieng: 0.04, dauY: 3, duration: 0.16, ease: 'sine.inOut' }, at + 0.14 + j * 0.3);
    at += 0.95;
    t.to(s, { mieng: 0.55, gape: 0.5, dauY: 8, duration: 0.1, ease: 'sine.out' }, at).to(s, { carrot: 0.03, tnGoc: 128, duration: 0.55, ease: 'none' }, at + 0.05)
     .to(s, { mieng: 0.05, gape: 0, dauY: 3, duration: 0.14, ease: 'sine.in' }, at + 0.5)
     .fromTo(s, { crumb: 0 }, { crumb: 1, duration: 0.7, ease: 'none', immediateRender: false }, at + 0.5);
    at += 0.65;
    t.set(s, { carrot: 0 }, at);
    t.set(s, { crumb: 0 }, at + 0.6);                  // vụn cuối đã rơi hết — về 0 TRƯỚC khi `#khep` kéo các kênh về nghỉ (không thì vụn bay ngược lên)
    t.to(s, { tnNhac: 0, txNhac: 0, tnGoc: 0, txGoc: 0, truocY: 0, duration: 0.3, ease: 'power2.inOut' }, at);
    for (let i = 0; i < 2; i++) t.to(s, { luoi: 0.5, mieng: 0.2, duration: 0.1, ease: 'power2.out' }, at + 0.15 + i * 0.28).to(s, { luoi: 0, mieng: 0, duration: 0.13, ease: 'power2.in' }, at + 0.27 + i * 0.28);
    this.#khep(t, 0.35, at + 0.75);
    return t;
  }
  static BITE = 1.35;          // giây mỗi miếng gặm (đợt 35, lượt ba: 1,1; đợt 40 C: 1,35 — củ đứng yên ở độ dài mới lâu hơn)


  /* ------------------------------------------------------------ BIỂU CẢM
   * Con vật không có lông mày: cảm xúc nằm ở TAI (vểnh / cụp / ép ra sau), MẮT (híp, mở to, long lanh, nhắm tịt), CON
   * NGƯƠI (giãn khi sợ / tò mò, hẹp khi giận), MIỆNG (thè lưỡi, nhe nanh), ĐẦU (nghiêng, gục) và ĐUÔI (vẫy, rủ, cụp).
   * Bảng dưới là NÉT MẶT (giữ được qua động tác khác — xem `mood`); dáng người và nhịp (vẫy, run, nhún) do `express` thêm.
   */
  static EXPRESSIONS = {
    happy:   { taiL: 0.8, taiR: 0.8, matY: 0.45, cuoi: 1, mieng: 0.45, luoi: 0.7, dau: -4, dongTu: 1.1 },
    excited: { taiL: 1, taiR: 1, matY: 0.1, cuoi: 1, mieng: 0.6, luoi: 0.9, dau: -8, dauY: -3, dongTu: 1.35 },
    sad:     { taiL: -1.1, taiR: -1.1, matY: 0.12, nhinY: -1.3, dongTu: 1.45, lanh: 1, cuoi: -1, mieng: 0, dau: 7, dauY: 9 },
    scared:  { taiL: -1.6, taiR: -1.6, matY: -0.1, dongTu: 1.8, nhinY: -0.6, cuoi: -0.6, mieng: 0, dau: 6, dauY: 8, dauX: -4 },
    // Ngạc nhiên của thú: tai vểnh, mắt mở lớn, miệng há; khác happy (mắt híp, lưỡi) và scared (tai cụp).
    surprised: { taiL: 1.15, taiR: 1.15, matY: -0.14, dongTu: 1.9, cuoi: -0.15, mieng: 0.34, dau: -6, dauY: -3 },
    angry:   { taiL: -0.5, taiR: -0.5, matY: 0.35, dongTu: 0.5, cuoi: -0.9, mieng: 0.32, nanh: 1, dau: -4, dauY: 4 },
    curious: { taiL: 1, taiR: 0.25, matY: -0.08, dongTu: 1.55, nhinY: -0.5, cuoi: 0.25, mieng: 0, dau: 18, dauX: 4 },
    guilty:  { taiL: -1.3, taiR: -1.3, matY: 0.1, nhinY: -1.9, nhinX: 1.4, dongTu: 1.4, lanh: 0.7, cuoi: -0.6, mieng: 0, dau: 9, dauY: 12 },
    pain:    { taiL: -1.3, taiR: -1.3, matY: 1, nhan: 1, cuoi: -0.8, mieng: 0.18, dau: 5, dauY: 7 },
    sleepy:  { taiL: -0.5, taiR: -0.5, matY: 0.78, nhinY: 1, cuoi: 0, mieng: 0, dau: 5, dauY: 9 },
  };
  static UI_EXPRESSIONS = ['neutral', 'happy', 'sad', 'angry', 'surprised'];
  supportsExpression(name) { return name === 'neutral' || !!RigThu.EXPRESSIONS[name]; }
  /** Giữ biểu cảm bền vững: neutral = mood(null), còn lại dùng mood(name). */
  setExpression(name = 'neutral') {
    if (!this.supportsExpression(name)) throw new Error(`[character] no pet expression "${name}" (available: ${RigThu.UI_EXPRESSIONS.join(', ')})`);
    return this.mood(name === 'neutral' ? null : name);
  }
  // Đuôi theo loài: chó đuôi ngắn cong, mèo đuôi dài — cùng một "rủ" thì góc khác nhau (xem `tremble`). Thỏ đuôi bông: bỏ.
  #duoiCua(name) {
    const dog = this.nv.loai === 'dog', N = this.NGHI;
    if (this.nv.loai === 'rabbit') return {};
    const tail = {
      sad: dog ? { duoi: -62, duoiCong: -0.3 } : { duoi: N.duoi - 30, duoiCong: 0.25 },
      scared: dog ? { duoi: -112, duoiCong: -1.1 } : { duoi: -84, duoiCong: 0.45 },
      guilty: dog ? { duoi: -50, duoiCong: -0.2 } : { duoi: N.duoi - 24, duoiCong: 0.2 },
      pain: dog ? { duoi: -55, duoiCong: -0.2 } : { duoi: N.duoi - 20 },
      angry: dog ? { duoi: 26 } : {},
      curious: dog ? { duoi: 18 } : { duoiCong: N.duoiCong + 0.35 },
    };
    return tail[name] || {};
  }

  /**
   * Làm một BIỂU CẢM `hold` giây rồi trở về: `express('happy')`, `express('sad', 2)`. Tên: happy · excited · sad ·
   * scared · angry · curious · guilty · pain · sleepy (`RigThu.EXPRESSIONS`). Đang giữ `mood` thì trở về nét mặt ấy.
   */
  express(name = 'happy', hold = 1.4, { mark = null } = {}) {
    const face = RigThu.EXPRESSIONS[name];
    if (!face) throw new Error(`[character] no pet expression "${name}" (available: ${Object.keys(RigThu.EXPRESSIONS).join(', ')})`);
    const t = this.tl(), s = this.s, N = this.NGHI, loai = this.nv.loai, dog = loai === 'dog', cat = loai === 'cat';
    const into = name === 'scared' ? 0.18 : 0.32, end = into + hold;
    let at = 0;
    // Sợ, giận, hào hứng là thế ĐỨNG (khom, cong lưng, nhún) — đang ngồi thì đứng dậy trước.
    if (['scared', 'excited'].includes(name) || (name === 'angry' && cat)) at = this.#dung(t, 0);
    t.to(s, { ...face, ...this.#duoiCua(name), duration: into, ease: name === 'scared' ? 'back.out(2)' : 'power2.out' }, at);
    const stop = at + end;
    if (name === 'happy') {
      if (dog) this.#vay(t, at + 0.1, Math.max(2, Math.floor(hold / 0.13)), 40, hold / Math.max(2, Math.floor(hold / 0.13)));
      else if (cat) t.to(s, { duoi: N.duoi + 18, duoiCong: N.duoiCong + 0.4, duration: 0.5, ease: 'sine.inOut' }, at);                 // mèo vui: đuôi dựng, chóp cong
      this.#chop(t, at + hold * 0.6);
    } else if (name === 'excited') {
      // Nhún nhảy tại chỗ, đuôi vẫy tít (chó), tai giật.
      for (let a = at + 0.1; a < stop - 0.35; a += 0.36) t.to(s, { y: -14, duration: 0.16, ease: 'power2.out' }, a).to(s, { y: 0, duration: 0.16, ease: 'power2.in' }, a + 0.16);
      if (dog) this.#vay(t, at + 0.1, Math.max(2, Math.floor(hold / 0.09)), 46, hold / Math.max(2, Math.floor(hold / 0.09)));
      else if (cat) for (let a = at + 0.1, i = 0; a < stop - 0.2; a += 0.1, i++) t.to(s, { duoiCong: N.duoiCong + (i % 2 ? 0.5 : 0.3), duration: 0.1, ease: 'sine.inOut' }, a);
    } else if (name === 'sad') {
      // Một tiếng thở dài: phồng ngực, đầu trĩu xuống thêm rồi thôi; chớp chậm.
      t.to(s, { tho: 1, duration: 0.6, ease: 'sine.inOut' }, at + 0.35).to(s, { tho: 0, dauY: face.dauY + 3, duration: 0.8, ease: 'sine.inOut' }, at + 0.95);
      if (hold > 1.6) t.to(s, { matY: 0.85, duration: 0.18, ease: 'power1.in' }, at + hold * 0.7).to(s, { matY: face.matY, duration: 0.3, ease: 'power1.out' }, at + hold * 0.7 + 0.18);
    } else if (name === 'scared') {
      t.to(s, { truocY: 9, sauY: 12, duration: into, ease: 'power2.out' }, at);
      for (let a = at + into, i = 0; a < stop - 0.05; a += 0.045, i++) t.to(s, { sauX: i % 2 ? -1.3 : 1.3, truocX: i % 2 ? 1 : -1, duration: 0.045, ease: 'none' }, a);
    } else if (name === 'angry') {
      if (cat) {                                          // mèo: cong lưng, xù lông, đuôi dựng xù, há miệng khè
        t.to(s, { cong: 1, xu: 1, truocY: -5, sauY: -7, duoi: 18, duoiCong: 1.1, taiL: -2.6, taiR: -2.6, mieng: 0.75, duration: into, ease: 'back.out(2)' }, at);
      } else {                                            // chó: hạ thấp đầu, chân trước choãi, gầm gừ — đầu rung nhẹ
        t.to(s, { truocY: 5, dauY: 7, duration: into, ease: 'power2.out' }, at);
      }
      for (let a = at + into, i = 0; a < stop - 0.1; a += 0.07, i++) t.to(s, { dauX: (face.dauX || 0) + (i % 2 ? -0.9 : 0.9), duration: 0.07, ease: 'none' }, a);
    } else if (name === 'curious') {
      // Nghiêng đầu bên này rồi bên kia, tai đổi bên.
      if (hold > 1.2) t.to(s, { dau: -14, dauX: -3, taiL: 0.3, taiR: 1, duration: 0.35, ease: 'power2.inOut' }, at + hold * 0.55);
      this.#chop(t, at + hold * 0.35);
    } else if (name === 'guilty') {
      // Liếc lên rồi cụp mắt xuống, đuôi vẫy khẽ dưới thấp.
      t.to(s, { nhinY: 1.2, duration: 0.3, ease: 'sine.inOut' }, at + hold * 0.45).to(s, { nhinY: face.nhinY, duration: 0.3, ease: 'sine.inOut' }, at + hold * 0.75);
      if (dog) this.#vay(t, at + 0.2, Math.max(2, Math.floor((hold - 0.2) / 0.22)), 10, (hold - 0.2) / Math.max(2, Math.floor((hold - 0.2) / 0.22)), -50);
    } else if (name === 'pain') {
      // Rên khẽ: miệng mếu giật nhẹ, người co lại theo nhịp.
      for (let a = at + into + 0.1, i = 0; a < stop - 0.2; a += 0.32, i++) t.to(s, { mieng: i % 2 ? 0.18 : 0.3, truocY: i % 2 ? 2 : 4, duration: 0.16, ease: 'sine.inOut' }, a);
    } else if (name === 'sleepy') {
      // Gà gật: đầu gục dần rồi giật lên; ngáp một cái nếu còn thời gian.
      t.to(s, { dauY: face.dauY + 6, matY: 0.95, duration: Math.min(1.2, hold * 0.5), ease: 'sine.in' }, at + into)
       .to(s, { dauY: face.dauY - 1, matY: 0.6, duration: 0.18, ease: 'power2.out' }, at + into + Math.min(1.2, hold * 0.5));
      if (hold > 2) t.to(s, { mieng: 0.9, luoi: 0.3, matY: 1, duration: 0.35, ease: 'power2.out' }, at + hold * 0.7).to(s, { mieng: 0, luoi: 0, matY: face.matY, duration: 0.3, ease: 'power2.in' }, at + hold * 0.7 + 0.5);
    }
    // DẤU CẢM XÚC đi kèm (đọc được cả ở toàn cảnh, nơi nét mặt quá nhỏ): sợ "!", tò mò "?", buồn ngủ "zzz", vui tim,
    // giận gân giận, hối lỗi / đau giọt mồ hôi. `RigThu.AUTO_MARKS = false` (hay `{ mark: false }`) để tắt.
    const autoMark = { scared: '!', curious: '?', sleepy: 'zzz', happy: 'heart', excited: 'heart', angry: 'anger', guilty: 'sweat', pain: 'sweat' }[name];
    if (mark !== false && (mark || (RigThu.AUTO_MARKS && autoMark))) markTweens(t, this.m, mark || autoMark, at + 0.1, Math.max(0.3, end - 0.35));
    this.#khep(t, 0.45, stop);
    return t;
  }

  /**
   * DẤU CẢM XÚC trên đầu, giữ cho tới khi tắt: `mark('!')` · `mark('?')` · `mark('heart')` · `mark('zzz')` · `mark('sweat')`
   * · `mark('anger')` · `mark('music')`; `mark(null)` tắt. Hiện song song với các động tác sau (ngủ, đi, ăn).
   */
  mark(kind = null) {
    if (kind !== null && !MARKS.includes(kind)) throw new Error(`[character] no mark "${kind}" (available: ${MARKS.join(', ')})`);
    const t = this.tl();
    if (kind) markTweens(t, this.m, kind, 0, null); else markOff(t, this.m, 0);
    t.to({}, { duration: 0.3 }, 0);
    return t;
  }
  static MARKS = MARKS;
  /** Ánh sáng trên thân (do bối cảnh 3D gọi mỗi khung): hướng sáng trên màn hình, độ tối phía khuất, màu và độ nhuốm phía sáng. */
  lightShade(dx, dy, amount, rgb, glow, dark, fill, fillAmount) { if (this.shadeEl) this.shadeEl.set(dx, dy, amount, rgb, glow, dark, fill, fillAmount); }
  /** Ánh sáng PHẢN XẠ từ sàn lên phần dưới người / con vật (bối cảnh 3D gọi mỗi khung). */
  lightBounce(rgb, amount) { if (this.shadeEl && this.shadeEl.bounce) this.shadeEl.bounce(rgb, amount); }
  static AUTO_MARKS = true;

  /**
   * GIỮ một nét mặt cho tới khi đổi: `mood('sad')` — mọi động tác sau (đi khập khiễng, nằm, ăn) khép về nét mặt ấy chứ
   * không về nét mặt nghỉ. `mood(null)` thôi giữ. Chỉ giữ nét MẶT, tai và đuôi — dáng người vẫn do từng động tác.
   * `mood('scared', { mark: '!' })`: kèm dấu cảm xúc trên đầu suốt lúc giữ; `mood(null)` tắt mọi dấu đang hiện.
   */
  mood(name = null, { mark = null } = {}) {
    if (name !== null && !RigThu.EXPRESSIONS[name]) throw new Error(`[character] no pet mood "${name}" (available: ${Object.keys(RigThu.EXPRESSIONS).join(', ')})`);
    if (!this.baseRest) this.baseRest = this.NGHI;
    const face = name ? { ...RigThu.EXPRESSIONS[name], ...this.#duoiCua(name) } : {};
    // Chỉ các kênh của mặt / tai / đuôi; `dau` / `dauY` (đầu gục) giữ nhẹ hơn để còn nhìn thấy động tác.
    const keep = Object.fromEntries(Object.entries(face).filter(([key]) => !['dauX'].includes(key)).map(([key, value]) => [key, ['dau', 'dauY'].includes(key) ? value * 0.6 : value]));
    this.NGHI = Object.freeze({ ...this.baseRest, ...keep });
    this.moodName = name;
    const t = this.#khep(this.tl(), 0.4, 0);
    // `{ mark: '!' }`: dấu cảm xúc giữ cùng nét mặt; `mood(null)` tắt luôn dấu do `mood` bật.
    // (Không dùng cờ "dấu do mood bật": `sequence()` gọi mỗi bước HAI lần — bản nháp rồi bản thật — cờ bị lật ở bản
    // nháp và bản thật không tắt dấu nữa; trái tim ở lại trên đầu suốt mười giây, cảnh thử đợt 13.)
    if (name && mark) markTweens(t, this.m, mark, 0, null);
    else if (!name) markOff(t, this.m, 0);
    return t;
  }
}

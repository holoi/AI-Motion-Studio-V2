/* VGCharacter v0.81.0 — bản dựng một tệp của character-skill-build. SINH TỰ ĐỘNG bằng tools/build.py — đừng sửa tay. */
var VGCharacter = (function () {
'use strict';
const __m = {};
__m['runtime/marks.js'] = (function () {
const MARKS = ['!', '?', 'heart', 'zzz', 'sweat', 'anger', 'music', 'dizzy'];
const OUT = 'stroke="#ffffff" stroke-width="3.2" paint-order="stroke" stroke-linejoin="round"';
const ART = {
  '!': `<path d="M -5.500 -36 L 5.500 -36 L 3.200 -8 L -3.200 -8 Z" fill="#e53935" ${OUT}/><circle cy="3" r="4.800" fill="#e53935" ${OUT}/>`,
  '?': `<path d="M -10 -25 Q -10 -37 1 -37 Q 12 -37 12 -26 Q 12 -18 4 -14 Q 0.500 -12 0.500 -6" fill="none" stroke="#ffffff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M -10 -25 Q -10 -37 1 -37 Q 12 -37 12 -26 Q 12 -18 4 -14 Q 0.500 -12 0.500 -6" fill="none" stroke="#1e88e5" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="0.500" cy="4" r="4.400" fill="#1e88e5" ${OUT}/>`,
  heart: `<path d="M 0 2 C -4 -2 -16 -8 -16 -19 C -16 -27 -9 -31 -4 -28 C -2 -27 -0.500 -25 0 -23 C 0.500 -25 2 -27 4 -28 C 9 -31 16 -27 16 -19 C 16 -8 4 -2 0 2 Z" fill="#ef476f" ${OUT}/>
        <ellipse cx="-8" cy="-20" rx="3.200" ry="2" fill="#ffffff" opacity=".7" transform="rotate(-35 -8 -20)"/>`,
  zzz: [[-12, -2, 1], [0, -16, 0.8], [10, -28, 0.62]].map(([x, y, k], n) => `<path class="z${n}" transform="translate(${x} ${y}) scale(${k})" d="M -7 -7 H 7 L -7 7 H 7" fill="none" stroke="#ffffff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
        <path class="z${n}" transform="translate(${x} ${y}) scale(${k})" d="M -7 -7 H 7 L -7 7 H 7" fill="none" stroke="#5c6bc0" stroke-width="3.800" stroke-linecap="round" stroke-linejoin="round"/>`).join(''),
  sweat: `<path d="M 0 -26 Q 9 -12 9 -5 Q 9 4 0 4 Q -9 4 -9 -5 Q -9 -12 0 -26 Z" fill="#64b5f6" ${OUT}/><ellipse cx="-3.500" cy="-6" rx="2" ry="3.400" fill="#ffffff" opacity=".75"/>`,
  anger: [0, 90, 180, 270].map((r) => `<path transform="rotate(${r})" d="M -11 -4 Q -5 -5 -4 -11" fill="none" stroke="#ffffff" stroke-width="8" stroke-linecap="round"/>
        <path transform="rotate(${r})" d="M -11 -4 Q -5 -5 -4 -11" fill="none" stroke="#e53935" stroke-width="4" stroke-linecap="round"/>`).join(''),
  music: `<path d="M -6 -30 L 10 -35 L 10 -8" fill="none" stroke="#ffffff" stroke-width="7" stroke-linejoin="round"/>
        <path d="M -6 -30 L 10 -35 L 10 -8 M -6 -30 L -6 -3" fill="none" stroke="#7e57c2" stroke-width="3.400" stroke-linejoin="round"/>
        <ellipse cx="-10" cy="-2" rx="5.600" ry="4.400" fill="#7e57c2" ${OUT} transform="rotate(-20 -10 -2)"/>
        <ellipse cx="6" cy="-7" rx="5.600" ry="4.400" fill="#7e57c2" ${OUT} transform="rotate(-20 6 -7)"/>`,
  dizzy: `<path d="M 0 0 m -15 0 a 15 9 0 1 0 30 0 a 11 6.5 0 1 0 -22 0 a 7 4 0 1 0 14 0" fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round"/>
        <path d="M 0 0 m -15 0 a 15 9 0 1 0 30 0 a 11 6.5 0 1 0 -22 0 a 7 4 0 1 0 14 0" fill="none" stroke="#8e44ad" stroke-width="3.200" stroke-linecap="round"/>
        ${[[-19, -10], [17, -13], [2, 14]].map(([x, y]) => `<path transform="translate(${x} ${y}) scale(0.9)" d="M 0 -7 L 2 -2 L 7 -2 L 3 1.500 L 4.500 7 L 0 3.800 L -4.500 7 L -3 1.500 L -7 -2 L -2 -2 Z" fill="#fbc02d" ${OUT}/>`).join('')}`,
};
const freshMark = () => ({ kind: '', a: 0, p: 0 });
function attachMark(head, at, size = 1) {
  if (!head) return null;
  const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
  g.setAttribute('data-mark', '');
  g.dataset.x = at[0]; g.dataset.y = at[1]; g.dataset.size = size;
  head.appendChild(g);
  return g;
}
function drawMark(g, m) {
  if (!g) return;
  const kind = m && m.a > 0.01 ? m.kind : '';
  if (g.dataset.kind !== kind) { g.innerHTML = kind ? ART[kind] || '' : ''; g.dataset.kind = kind; }
  if (!kind) return;
  const a = Math.min(1, Math.max(0, m.a)), p = m.p || 0, wave = Math.sin(p * Math.PI * 4);
  let dx = 0, dy = 0, turn = 0, size = (0.45 + 0.55 * a) * (+g.dataset.size || 1);
  if (kind === 'heart' || kind === 'music') { dy = -12 * p; turn = 8 * Math.sin(p * Math.PI * 3); size *= 1 + 0.06 * wave; }
  else if (kind === 'zzz') { dy = -8 * p; dx = 3 * p; }
  else if (kind === 'sweat') { dy = 6 * p; }
  else if (kind === '!' || kind === 'anger' || kind === '?') { size *= 1 + 0.07 * Math.max(0, wave); }
  else if (kind === 'dizzy') { dy = -16; turn = 360 * p; }
  g.setAttribute('opacity', a.toFixed(3));
  g.setAttribute('transform', `translate(${(+g.dataset.x + dx).toFixed(2)} ${(+g.dataset.y + dy).toFixed(2)}) rotate(${turn.toFixed(2)}) scale(${size.toFixed(3)})`);
  if (kind === 'zzz') g.querySelectorAll('[class^="z"]').forEach((el) => { const n = +el.getAttribute('class').slice(1); el.setAttribute('opacity', (p > 0 ? Math.min(1, Math.max(0, p * 3 - n * 0.6 + 0.4)) : 1).toFixed(3)); });      // giữ tĩnh (p = 0): cả ba chữ
}
function markTweens(t, m, kind, at = 0, hold = 1.2) {
  t.set(m, { kind }, at);
  t.fromTo(m, { a: 0 }, { a: 1, duration: 0.28, ease: 'back.out(2.4)', immediateRender: false }, at);
  if (hold === null) return t;
  t.fromTo(m, { p: 0 }, { p: 1, duration: hold + 0.28, ease: 'none', immediateRender: false }, at);
  markOff(t, m, at + 0.28 + hold);
  return t;
}
function markOff(t, m, at) {
  t.to(m, { a: 0, duration: 0.22, ease: 'power2.in' }, at);
  t.set(m, { kind: '' }, at + 0.22);
  return t;
}
return { MARKS, freshMark, attachMark, drawMark, markTweens, markOff };
})();
__m['runtime/shading.js'] = (function () {
const NS = 'http://www.w3.org/2000/svg';
let counter = 0;
function localMatrix(node) {
  const list = node && node.transform && node.transform.baseVal;
  let m = new DOMMatrix();
  if (list) for (let i = 0; i < list.numberOfItems; i++) m = m.multiply(list.getItem(i).matrix);
  return m;
}
const outlineCache = new WeakMap();
const SHAPE_KEYS = ['d', 'x', 'y', 'width', 'height', 'cx', 'cy', 'r', 'rx', 'ry', 'points'];
function outlinePoints(svg, group, skip = null) {
  const out = [];
  for (const el of group.querySelectorAll('path, circle, ellipse, rect, polygon')) {
    if (typeof el.getTotalLength !== 'function' || (skip && skip(el))) continue;
    let hidden = false, m = new DOMMatrix();
    for (let node = el; node && node !== svg; node = node.parentNode) {
      if ((node.style && (node.style.display === 'none' || node.style.visibility === 'hidden')) || (node.getAttribute && (node.getAttribute('display') === 'none' || node.getAttribute('opacity') === '0'))) { hidden = true; break; }
      m = localMatrix(node).multiply(m);
    }
    if (hidden) continue;
    const key = SHAPE_KEYS.map((name) => el.getAttribute(name)).join('|');
    let shape = outlineCache.get(el);
    if (!shape || shape.key !== key) {
      const style = getComputedStyle(el), length = el.getTotalLength(), points = [];
      const fill = style.fill !== 'none', edge = style.stroke && style.stroke !== 'none' ? (parseFloat(style.strokeWidth) || 0) / 2 : 0;
      if (fill && length > 0) { const count = Math.max(16, Math.ceil(length)); for (let n = 0; n <= count; n++) points.push(el.getPointAtLength(length * n / count)); }
      shape = { key, edge, points };
      outlineCache.set(el, shape);
    }
    if (!shape.points.length) continue;
    const scale = Math.hypot(m.a, m.b), edge = shape.edge * scale;
    for (const p of shape.points) out.push({ x: m.a * p.x + m.c * p.y + m.e, y: m.b * p.x + m.d * p.y + m.f, edge });
  }
  return out;
}
function attachShade(svg, root) {
  if (!svg || !root || !root.id || typeof document === 'undefined') return null;
  const id = `shade${++counter}`;
  const defs = document.createElementNS(NS, 'defs');
  defs.innerHTML = `
    <filter id="${id}-white" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1 0"/></filter>
    <mask id="${id}-mask" maskUnits="userSpaceOnUse" x="-2000" y="-2000" width="4400" height="4400"><use href="#${root.id}" filter="url(#${id}-white)"/></mask>
    <linearGradient id="${id}-grad" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.4" stop-color="#000" stop-opacity="0"/><stop offset="0.62" stop-color="#000" stop-opacity="0"/><stop offset="0.86" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="${id}-bounce" gradientUnits="userSpaceOnUse" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>`;
  const cover = document.createElementNS(NS, 'rect');
  for (const [key, value] of Object.entries({ x: -2000, y: -2000, width: 4400, height: 4400, fill: `url(#${id}-grad)`, mask: `url(#${id}-mask)`, 'pointer-events': 'none', 'data-shade': '' })) cover.setAttribute(key, value);
  const up = cover.cloneNode();
  up.setAttribute('fill', `url(#${id}-bounce)`); up.removeAttribute('data-shade'); up.setAttribute('data-bounce', ''); up.style.display = 'none';
  cover.id = `${id}-cover`; up.id = `${id}-up`;
  svg.appendChild(defs); svg.appendChild(up); svg.appendChild(cover);
  const grad = defs.querySelector('linearGradient'), stops = grad.querySelectorAll('stop');
  const rise = defs.querySelectorAll('linearGradient')[1], riseStops = rise.querySelectorAll('stop');
  let box = null, last = '', lastBounce = '';
  const frame = () => {
    if (!box || !box.width) { try { box = root.getBBox(); } catch (error) { box = null; } }
    const b = box && box.width ? box : { x: 100, y: 0, width: 200, height: 470 };
    const list = root.transform && root.transform.baseVal;
    if (!list || !list.numberOfItems) return b;
    let m = new DOMMatrix();                                    // (không `consolidate()`: nó viết đè danh sách biến đổi của nhóm)
    for (let i = 0; i < list.numberOfItems; i++) m = m.multiply(list.getItem(i).matrix);
    const xs = [], ys = [];
    for (const [x, y] of [[b.x, b.y], [b.x + b.width, b.y], [b.x, b.y + b.height], [b.x + b.width, b.y + b.height]]) { xs.push(m.a * x + m.c * y + m.e); ys.push(m.b * x + m.d * y + m.f); }
    return { x: Math.min(...xs), y: Math.min(...ys), width: Math.max(...xs) - Math.min(...xs), height: Math.max(...ys) - Math.min(...ys) };
  };
  return {
    cover,
    set(dx, dy, amount, rgb = '255,255,255', glow = 0, dark = '0,0,0', fill = null, fillAmount = 0) {
      const key = `${dx.toFixed(2)},${dy.toFixed(2)},${amount.toFixed(3)},${rgb},${glow.toFixed(3)},${dark},${fill},${fillAmount.toFixed(3)},${root.getAttribute('transform')}`;
      if (key === last) return;
      last = key;
      if (amount <= 0.003 && glow <= 0.003) { cover.style.display = 'none'; return; }
      cover.style.display = '';
      const b = frame();
      const cx = b.x + b.width / 2, cy = b.y + b.height / 2, sx = (dx < 0 ? -1 : 1) * Math.max(Math.abs(dx), Math.abs(dy) * 0.6), sy = dy * 0.35, length = Math.hypot(sx, sy) || 1, ux = sx / length, uy = sy / length;
      const half = b.width * 0.5;
      grad.setAttribute('x1', (cx - ux * half).toFixed(1)); grad.setAttribute('y1', (cy - uy * half).toFixed(1));
      grad.setAttribute('x2', (cx + ux * half).toFixed(1)); grad.setAttribute('y2', (cy + uy * half).toFixed(1));
      stops[0].setAttribute('stop-color', `rgb(${rgb})`); stops[0].setAttribute('stop-opacity', Math.min(0.6, glow).toFixed(3));
      stops[2].setAttribute('stop-color', `rgb(${dark})`); stops[3].setAttribute('stop-color', `rgb(${dark})`);
      stops[2].setAttribute('stop-opacity', Math.min(0.75, amount * 0.95).toFixed(3));
      stops[3].setAttribute('stop-opacity', Math.min(0.7, amount).toFixed(3));
      const lift = fill && fillAmount > 0.003;
      stops[4].setAttribute('stop-color', lift ? `rgb(${fill})` : `rgb(${dark})`);
      stops[4].setAttribute('stop-opacity', (lift ? Math.min(0.5, fillAmount) : Math.min(0.7, amount)).toFixed(3));
    },
    bounce(rgb = '255,255,255', amount = 0) {
      const key = `${rgb},${amount.toFixed(3)},${root.getAttribute('transform')}`;
      if (key === lastBounce) return;
      lastBounce = key;
      if (amount <= 0.004) { up.style.display = 'none'; return; }
      up.style.display = '';
      const b = frame();
      rise.setAttribute('y1', (b.y + b.height).toFixed(1)); rise.setAttribute('y2', (b.y + b.height * 0.35).toFixed(1));
      for (const stop of riseStops) stop.setAttribute('stop-color', `rgb(${rgb})`);
      riseStops[0].setAttribute('stop-opacity', Math.min(0.5, amount).toFixed(3));
      riseStops[1].setAttribute('stop-opacity', Math.min(0.5, amount * 0.35).toFixed(3));
    },
  };
}
return { localMatrix, outlinePoints, attachShade };
})();
__m['runtime/rig-svg.js'] = (function () {
const { MARKS, freshMark, attachMark, drawMark, markTweens, markOff } = __m['runtime/marks.js'];
const { attachShade, outlinePoints } = __m['runtime/shading.js'];
const KHUNG = { w: 400, h: 470 };
const DOI_Y = 30;                              // chừa chỗ phía trên cho đầu to / tóc búi            // bao được tư thế rộng nhất (present)
const NGHI = Object.freeze({
  x: 0, y: 0, mo: 1, co: 1, huong: 0,
  than: 0, tho: 0, vai: 0,
  dau: 0, dauX: 0, dauY: 0,
  batL: 11, batR: 11, cangL: -17, cangR: -17, vungL: 0, vungR: 0,
  duiL: 0, duiR: 0, ongL: 0, ongR: 0, nhacL: 0, nhacR: 0,
  seat: 0,                 // 0…1 ngồi: đùi rút ngắn về phía người xem, ống chân giữ nguyên (xem apDung)
  ride: 0,                 // 0…1 CẦM LÁI xe máy (`ride`): nghiêng hẳn, đùi nằm ngang ra trước, hai tay nắm tay lái (xem apDung)
  kneel: 0,                // 0…1 QUỲ (cộng với `seat` = 1): ống chân cũng chĩa về phía người xem, rút ngắn một nửa — người hạ thêm
  matY: 0, nhinX: 0, nhinY: 0,
  mayL: 0, mayR: 0, mieng: 0, chum: 0, cuoi: 0.35,
  itemL: 1, itemR: 1,      // độ hiện của đồ vật cầm ở tay trái / phải (0 = cất đi)
  itemTiltL: 0, itemTiltR: 0,   // độ nghiêng thêm của đồ vật về phía mặt (độ) — nghiêng cốc khi uống
  itemZoomL: 1, itemZoomR: 1,   // món đồ phóng to quanh lòng bàn tay — giơ điện thoại khoe màn hình cho người xem đọc được
  itemBackL: 0, itemBackR: 0,
  phoneL: 0, phoneR: 0,
  toolL: 0, toolR: 0,
  gadgetL: 0, gadgetR: 0,       // dụng cụ nhỏ hiện trong tay ấy: 1 = đèn soi (`examine`), 2 = bánh thưởng, 3 = viên thuốc (`giveTreat`), 4 = lược (`brush`), 5 = đèn pin (`shine`), 6 = nhiệt kế (`takeTemp`), 7 = viên thuốc to (`givePill`), 8 = cuộn băng (`bandage`), 9 = loa cầm tay (`putCone`)
  ting: 0, inkL: 0, inkR: 0, pourL: 0, pourR: 0, tipL: 0, tipR: 0, brewL: 0, brewR: 0, fanL: 0, fanR: 0, foldL: 0, foldR: 0,
  note: 0,                      // 0…1 THẺ THÔNG BÁO bật ra trên điện thoại (`notify`): độ lớn / độ hiện
  ball: 0,                      // quả bóng ném đi (`throwBall`): 0 = không có, 0…1 đang bay, 1 = đã chạm đất ở xa
  leash: 0,                     // 1 = đang DẮT một con vật: vẽ dây từ tay cầm quai dây (`items: { R: 'leash' }`) tới vòng cổ nó
  rope: 0,                      // đợt 40 A: 1 = đang KÉO CO (`pullToy`) — dây thừng căng từ tay tới mõm con chó
  watchL: 0, watchR: 0,
  heartL: 0, heartR: 0,         // trái tim bật ra trên bàn tay 'tim' (bắn tim): 0 = chưa có, 1 = đủ lớn
  ovL: 0, ovR: 0, ovBatL: 0, ovBatR: 0, ovCangL: 0, ovCangR: 0,   // đặt góc tay CUỐI CÙNG (góc trên màn hình), trọng số 0…1 — xem apDung
  sauDauL: 0, sauDauR: 0,       // 1 = cánh tay ấy vẽ SAU đầu (gãi gáy: bàn tay vòng ra sau đầu)
  handZoomL: 1, handZoomR: 1,   // phóng to bàn tay (đếm ngón cho dễ đọc)
  khoc: 0, khocY: 0,            // nước mắt (0…1 hiện) và độ chảy của giọt nước mắt (0…1, xuống má)
  moHoi: 0, doMa: 0,            // giọt mồ hôi ở thái dương (ngượng, bối rối) · má đỏ thêm (0…1)         // 1 = đồng hồ đeo ở cổ tay ấy (`checkWatch`)
  petDrop: 0,                   // 0 / 1 đã nhận con vật từ tay người khác (`takePet`): nó được đặt xuống cạnh chân người này (RigThu.dropX, đợt 30)
  omGive: 0,                    // 0…1 đang TRAO con vật đang bế (`handOverPet`): nó và hai cánh tay đi ra điểm giữa hai người
  omHome: 0,                    // 1 trong lúc ĐẶT con vật xuống (`putDown`): nó hạ về CHỖ NHÀ của nó — kể cả khi nhận nó từ tay người khác
  om: 0, omRise: 0,             // đang BẾ một con vật (SVG của nó nằm trong ngăn `om`) / độ nhấc nó lên trước ngực 0…1           // 1 = mặt ống nghe hiện trong tay ấy (`listen`)
  plungerL: 0, plungerR: 0,     // 0…1 pít-tông ống tiêm ấn xuống (`inject`)         // 1 = đang ÁP ĐIỆN THOẠI lên má bằng tay ấy (thế giữ: `phoneUp` / `phoneDown`, xem apDung)   // 0 = mặt trước món đồ, 1 = mặt LƯNG (phần tử `data-back`) — điện thoại áp lên má thì quay lưng ra ngoài
  carryL: 1, carryR: 1,         // 1 = tay cầm đồ giữ dáng BƯNG khi quay nghiêng; động tác dùng tay ấy (uống, đưa, cất) hạ về 0
  aimL: 0, aimR: 0,             // 1 = góc của tay ấy là góc TRÊN MÀN HÌNH: dùng nguyên vẹn dù thân đang quay (xem apDung)
  onTopL: 0, onTopR: 0,         // 1 = bàn tay ấy đang VUỐT đỉnh đầu một con vật vẽ trên người này (`over`): bối cảnh 3D vẽ thêm nó trên con vật
  petWrap: 0,                   // 0…1 BĂNG đã quấn lên chân trước con vật (`bandage`, đợt 35) — con vật đọc lại (RigThu.careLevel); giữ sau động tác
  petCone: 0,                   // 0…1 LOA chống liếm đã đeo vào cổ con vật (`putCone`, đợt 35) — như `petWrap`
  gadgetTurnL: 0, gadgetTurnR: 0,   // độ xoay thêm của dụng cụ trong tay quanh lòng bàn tay (góc trên màn hình) — vành loa (`putCone`, đợt 35)
  ring: 0, ringX: 0, ringY: 0, ringR: 40, ringFront: 0,
  careFront: 0,                 // 1 = con vật đang được đeo đồ vẽ TRƯỚC người này (set3d; `putCone` — cánh tay sau nó, hai bàn tay chép trên nó)   // VÒNG LOA đang cầm (`putCone`, đợt 35 lượt hai): hiện / tâm / bán kính, khung của `#aimOf`
  pageL: 0, pageR: 0,           // 0…1 tờ trên cùng của bìa kẹp hồ sơ đang LẬT lên (`readChart`, đợt 35)
  tayL: 'mo', tayR: 'mo',
  readout: 0,                   // 0…1 THẺ SỐ ĐO bật lên (số cân trên cân `weigh`, nhiệt độ trên nhiệt kế `takeTemp`): độ lớn / độ hiện
  sign: 0, signN: 0,            // 0…1 tấm bảng hiện giữa hai bàn tay · bảng nào trong `rig.signs` (chữ, màu, cỡ) — như `readoutN`
  flash: 0,                     // 0…1 chớp sáng ở điện thoại (`takeSelfie`)
  readoutN: 0,                  // thẻ nào trong `rig.readings` (1, 2, …; 0 = không có) — chữ và chỗ đặt ghi lúc dựng động tác
  omSlot: 0,                    // ĐỢT 37: lần BẾ nào trong `rig.carriedList` (carry / weigh / takePet) — mỗi khung vẽ đúng lần bế của nó
  omScale: 0,                   // 1 = con vật đang bế ĐI TỚI / RỜI CÂN (`weigh`): chỗ "nhà" của nó trong lúc ấy là mặt bệ cân, không phải chỗ nó đứng
  headTurn: 0, headPitch: 0, headTilt: 0,
  nhayL: 0, nhayR: 0,
  petPaw: 0, petChin: 0, petBlink: 0, petShake: 0,
  snipL: 0, snipR: 0,           // 0…1 kìm cắt móng trong tay ấy KHÉP lại (gadget 10)
  dropL: 0, dropR: 0,           // 0…1 giọt thuốc rơi từ đầu lọ nhỏ mắt (gadget 11) tới mắt con vật; 0 = chưa / không có giọt
  foam: 0, gloveL: 0, gloveR: 0,
  pairFront: 0, pairSlot: 0,    // `pairSlot`: người kia là mục nào của `rig.pairList` (như `omSlot`) — mỗi khung đúng người của lần ấy
});
const MAU_MAC_DINH = {
  da: '#f1c3a0', daToi: '#d9a583', toc: '#2c2a33', ao: '#4a8ed6', aoToi: '#3a74b3',
  quan: '#2f3a4d', giay: '#1b2029', mat: '#1c1a22', mieng: '#5a2530', ma: '#e99a8c',
  miengToi: null,   // lòng miệng, tối hơn nét môi
  rang: '#fffaf4',
  luoi: null,       // lưỡi, sáng và hồng hơn nét môi
  may: null,        // màu chân mày; bỏ trống thì lấy đúng màu tóc
  vienNet: null,    // màu nét vẽ trên quần áo (mép túi, cổ áo); bỏ trống thì tự tối đi từ màu áo
};
function veKhuonMat({ rong = 50, cao = 54, cam = 56, yRong = -6,
                             tranVuong = 0, hamVuong = 0, rongTran = 1, rongCam = 1 } = {}) {
  const N = 34;
  const somu = (v) => 2 * Math.pow(2.4, v);
  const nua = (h, v, thu, xuong) => {
    const n = somu(v), k = 2 / n, ra = [];
    for (let i = 0; i <= N; i++) {
      const th = (i / N) * (Math.PI / 2);
      const sx = Math.pow(Math.cos(th), k), sy = Math.pow(Math.sin(th), k);
      const x = rong * sx * (1 + (thu - 1) * Math.pow(sy, 0.7));
      ra.push([x, yRong + (xuong ? h * sy : -h * sy)]);
    }
    return ra;
  };
  const tren = nua(cao + yRong, tranVuong, rongTran, false).reverse();
  const duoi = nua(cam - yRong, hamVuong, rongCam, true);
  const phai = [...tren, ...duoi.slice(1)];
  const r = ([x, y]) => `${x.toFixed(2)} ${y.toFixed(2)}`;
  const trai = phai.slice(0, -1).reverse().map(([x, y]) => [-x, y]);
  return `M ${phai.map(r).join(' L ')} L ${trai.map(r).join(' L ')} Z`;
}
function beRongTaiY(k, y) {
  const { rong = 50, cao = 54, cam = 56, yRong = -6 } = k;
  const tren = y < yRong;
  const h = tren ? cao + yRong : cam - yRong;
  const n = 2 * Math.pow(2.4, tren ? (k.tranVuong ?? 0) : (k.hamVuong ?? 0));
  const thu = tren ? (k.rongTran ?? 1) : (k.rongCam ?? 1);
  const sy = Math.min(1, Math.abs(y - yRong) / h);
  const sx = Math.pow(Math.max(0, 1 - Math.pow(sy, n)), 1 / n);
  return rong * sx * (1 + (thu - 1) * Math.pow(sy, 0.7));
}
function veChanMay({ dai = 10.5, day = 3, cong = 2.25, thon = 0, xech = 0 } = {}, ben = 'R') {
  const N = 40, lat = ben === 'L' ? -1 : 1;
  const g = -(xech * Math.PI) / 180, cosG = Math.cos(g), sinG = Math.sin(g);
  const vom = (st) => { const q = Math.pow(st, 1.15); return -cong * 4 * q * (1 - q); };
  const mu = (u) => (u >= 1 ? 1 : Math.sqrt(Math.max(0, 1 - (1 - u) * (1 - u))));
  const tren = [], duoi = [];
  for (let i = 0; i <= N; i++) {
    const st = i / N;                                  // 0 = đầu mày, 1 = đuôi
    const x = -dai + st * 2 * dai;
    const dayT = day * (1 - thon * Math.pow(st, 1.3));
    const e = Math.max(1e-3, dayT / 2 / (2 * dai));    // nửa bề dày, quy về đơn vị s
    const t = dayT * mu(st / e) * mu((1 - st) / e);
    const yc = vom(st);
    for (const [ds, kho] of [[-t / 2, tren], [t / 2, duoi]]) {
      const yy = yc + ds;
      kho.push([(x * cosG - yy * sinG) * lat, x * sinG + yy * cosG]);
    }
  }
  const doan = (ds) => ds.map(([x, y]) => `${x.toFixed(2)} ${y.toFixed(2)}`).join(' L ');
  return `M ${doan(tren)} L ${doan(duoi.reverse())} Z`;
}
const RHUBARB = {
  A: { mieng: 0.05, chum: 0.15, cuoi: 0.28 },   // M B P — mím
  B: { mieng: 0.36, chum: 0.04, cuoi: 0.46 },   // K S T — hé, răng gần khít
  C: { mieng: 0.66, chum: 0.02, cuoi: 0.60 },   // EH AE — mở vừa, kéo ngang
  D: { mieng: 0.86, chum: 0.03, cuoi: 0.48 },   // AA — mở to
  E: { mieng: 0.42, chum: 0.45, cuoi: 0.14 },   // AO ER — tròn vừa
  F: { mieng: 0.26, chum: 0.85, cuoi: 0.00 },   // UW OW W — chúm
  G: { mieng: 0.16, chum: 0.20, cuoi: 0.34 },   // F V — răng chạm môi
  H: { mieng: 0.38, chum: 0.04, cuoi: 0.40 },   // L
  X: { mieng: 0.00, chum: 0.00, cuoi: 0.35 },   // nghỉ / im
};
const KHAU = [
  { mieng: 0.86, cuoi: 0.60, chum: 0.05 },   // AA — mở to
  { mieng: 0.64, cuoi: 0.72, chum: 0.00 },   // EH AE — hé rộng (nới từ 0.46, cùng lý do với bảng trên)
  { mieng: 0.30, cuoi: 0.08, chum: 0.85 },   // UW OW W — chúm
  { mieng: 0.26, cuoi: 0.45, chum: 0.10 },   // phụ âm — gần mím (nới từ 0.15)
];
const HONG = { x: 200, y: 262 };
const VAI = { L: { x: 167, y: 172 }, R: { x: 233, y: 172 } };
const DAI = { canhTay: 62, cangTay: 58, dui: 78, ong: 78 };
const CHOT_VAI = { x: 33, y: -90 };
const UC_DON = { x: 6, y: -98 };
const GOC_VAI_MAX = 16;
const CALL_POSE = [100, -152, 25, 1.4];
const CALL_TILT = 15;
const SHOW_POSE = [70, -125];                             // giơ điện thoại cạnh mặt, màn hình về người xem
const TAP_POSE = { hold: [20, -110], finger: [24, -118] };   // tay cầm đưa lên trước ngực; tay kia chạm màn hình
const TYPE_POSE = [14, -72];                              // hai tay đưa ra trước trên bàn phím
const LOOK_DOWN = { head: 10, eyes: 4.5, lids: 0.5 };      // đầu hạ 10: 14 thì ở cảnh cận đầu lún vào cổ áo, hai vai trồi lên ngang cằm
const CLAP_POSE = [22, -138];             // hai bàn tay gặp nhau trước ngực
const WAI_POSE = [16, -150];              // hai lòng bàn tay áp nhau trước ngực, cao hơn vỗ tay
const COUNT_BEAT = 0.8;                   // mỗi nhịp đếm ngón giữ 0,8 s cho người xem kịp đọc
const RIDE_THIGH = 84;                    // cầm lái: đùi gần (độ) xoay ra trước — gần nằm ngang; đùi xa ít hơn 6° cho hai chân khỏi chồng khít
const RIDE_KNEE = 76;                     // …ống chân gập lại gần thẳng đứng, bàn chân hơi ra trước (sàn để chân)
const RIDE_LEAN = 7;                      // …lưng hơi đổ về trước
const RIDE_ARM = [56, 24];                // …hai tay (góc trên màn hình, về phía mặt): bắp tay ra trước–xuống, cẳng tay ngang hơn tới tay lái
const BANDAGE_LOOP = 7;                   // bàn tay quấn băng đi một vòng elip bán kính chừng ấy quanh ống chân (đơn vị khung)
const CONE_GRIP = 26;                     // loa chống liếm cầm ở mép: tâm vành cách lòng bàn tay chừng ấy (đơn vị khung, dọc cẳng tay)
const CHART_POSE = { hold: [24, -112], flip: [26, -122], zoom: 1.7 };
const CHART_FRONT = 0.65;                // đợt 37: đọc bệnh án khi đứng nghiêng — đầu quay về trước, bù chừng ấy phần hướng thân
const CHART_NOD_PITCH = 0.7;            // đợt 36: gật sau khi đọc bệnh án — đầu cúi (headPitch) ở đáy mỗi lần gật
const CHART_FLIP_ZOOM = 2.3;            // đợt 36: bìa hồ sơ phóng to lúc lật trang
const CHART_TILT = 14, CHART_DOWN = 11, CHART_NOD = 17;   // đọc bệnh án: đầu nghiêng (độ) và hạ về phía bảng; gật sâu (lượt ba: Gemini 1 khung / giây)   // bìa hồ sơ trước ngực (phóng to cho đọc được); tay kia lên mép trên lật trang
const XRAY_TURN = 0.55;                   // quay 3/4 về phía tấm phim lúc chỉ
const XRAY_LISTEN = 0.75, XRAY_FACE_HOLD = 1.0;   // chỉ xong: quay HẲN về người nghe (0,75) và giữ 1 s trong bước (lượt ba)
const COUNT_POSE = [35, 135];             // khuỷu HẠ, cẳng tay dựng lên: bàn tay giơ cạnh vai (khuỷu cao, cẳng tay chúc xuống thì bàn tay nằm dưới cẳng tay, ngón chĩa ngược vào tay áo)
const WATCH_POSE = [24, -120];            // cẳng tay NGANG trước ngực, mặt đồng hồ hướng ra (sát cằm thì ở cảnh cận chỉ còn mẩu tay áo cạnh cằm)
const SHAKE_POSE = [40, 50];
const FACE_HANDS_POSE = [35, -170];       // ôm mặt: khuỷu hạ, hai bàn tay áp hai bên má (đầu gục xuống đón)
const PONDER_POSE = [16, -179];           // tay chống cằm: khuỷu hạ, cẳng tay dựng sát người, bàn tay dưới cằm (đầu cúi xuống đón — tay chibi ngắn)
const HUG_ARM_POSE = [12, -98];           // cẳng tay vắt ngang bụng đỡ khuỷu tay kia (dáng suy nghĩ)
const FOLD_POSE = { L: [24, -132], R: [18, -118] };   // khoanh tay: hai cẳng tay chéo nhau trước ngực, một cao một thấp
const HIPS_POSE = [52, -100];             // chống nạnh: khuỷu dang ra, bàn tay úp vào hông
const CHEST_POSE = [20, -128];            // đặt tay lên ngực (giới thiệu bản thân, cảm ơn, thở phào)
const HAIL_POSE = [150, 18];              // giơ cao một tay vẫy gọi (tay chibi không khum tới miệng: khum tay chỉ thành tay đặt lên vai)
const STARTLE_POSE = [38, 138];           // giật mình: hai bàn tay xoè giơ lên cạnh vai
const STOP_POSE = [20, 162];              // giơ lòng bàn tay chặn trước ngực: khuỷu hạ, cẳng tay dựng
const WAG_POSE = [32, 150];               // ngón trỏ giơ cạnh vai để lắc "không không"
const BECKON_POSE = [34, 100];            // bàn tay ngửa đưa ra bên hông, ngón vẫy vào "lại đây"
const HEART_POSE = [22, -150];            // bắn tim: nắm tay trước ngực, lệch về giữa
const VSIGN_POSE = [36, 140];             // chữ V cạnh mặt
const NAPE_POSE = [135, 105];
const HANDOVER_AT = 0.55;                 // thời điểm con vật sang tay người nhận (`handOverPet` / `takePet` cùng nhịp)
const KNEEL_SHIN = 0.55;                  // quỳ: ống chân rút ngắn chừng này (chĩa về phía người xem) — người hạ thêm đúng chừng ấy             // gãi gáy: khuỷu giơ cạnh đầu, bàn tay vòng ra SAU đầu (cánh tay vẽ sau lớp đầu)              // tay đưa ra ngang hông về phía người kia
const CARRY_ZOOM = 1.15;
const UPRIGHT_HANDS = ['cai', 'mot', 'hai', 'ba', 'xuong', 'tim'];          // hình bàn tay vẽ dựng đứng, luôn xoay cho ngón chỉ lên trời
UPRIGHT_HANDS.push('suyt', 'ok');
const HANDS_39 = ['suyt', 'ok', 'chao'];
const LAUGH_BELLY = [16, -92];            // đợt 39 B — cười lớn: bàn tay xoè đặt lên bụng (khuỷu hạ, cẳng tay vắt ngang)
const CRADLE = [20, -78];                                 // dáng ôm con vật: cẳng tay nằm ngang trước bụng, con vật nằm TRÊN cẳng tay
const CAP_RADIUS = 24, CAP_DROP = 4, CAP_SOLID = 0.75;
const GLOVE = '#7b9be8', GLOVE_RIM = '#6d8ee0', GLOVE_LINE = '#4d6cc0';
const FOAM_BUBBLES = [[-12, 3, 5.5], [-3, -3, 4.5], [7, -1, 5.5], [14, 7, 4.8], [-15, 14, 4.6], [11, 18, 5.4], [-6, 23, 5], [4, 28, 4],
                      [0, 11, 6.5], [-9, 9, 3.6], [16, 25, 3.4], [-14, 26, 3.2], [-18, 6, 2.6], [19, 13, 2.8]];
const WASH_POSE = { rub: [22, -142], high: [26, -152], low: [18, -132] };   // hai bàn tay chụm trước ngực (thấp hơn chắp tay `WAI_POSE`) — xoa lên / xuống
const GLOVE_POSE = { hold: [24, -132], pull: [30, -160], flex: [34, -148] };  // tay đeo găng chìa ra trước ngực; tay kéo găng; giơ hai tay co duỗi ngón
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const chuanHoaGoc = (g) => ((((g + 180) % 360) + 360) % 360) - 180;
let ngau = Math.random;
let hatHienTai = null;
const gieoHat = (hat) => {
  if (hat === null || hat === undefined) { ngau = Math.random; hatHienTai = null; return; }
  hatHienTai = hat >>> 0;
  ngau = () => { hatHienTai = (hatHienTai + 0x6D2B79F5) >>> 0; let t = hatHienTai; t = Math.imul(t ^ (t >>> 15), t | 1);
                 t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
};
const nhieu = (a, b) => a + ngau() * (b - a);
const RAD = Math.PI / 180;
const mem = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };   // smoothstep
const pha = (a, b, t) => a + (b - a) * t;
const napTayAo = (ben) => {
  const sg = ben === 'L' ? -1 : 1;
  return `M ${-sg * 12} -5 Q ${-sg * 6} -8 ${sg * 2} -6 Q ${sg * 10} -4 ${sg * 12} 2`;
};
const gauTayAo = (nv, ben) => {
  const sg = ben === 'L' ? -1 : 1, r = 11 * nv.rongTayAo, y = 24 * nv.daiTayAo;
  return { xB: sg * r, yB: y, cx: 0, cy: y, ex: -sg * r, ey: y - nv.xeoTayAo };
};
const gauDemVai = (nv, ben, t) => {
  const sg = ben === 'L' ? -1 : 1, g = gauTayAo(nv, ben);
  return { xB: pha(g.xB, sg * 12, t), yB: pha(g.yB, 6, t),
           cx: pha(g.cx, sg * 6, t), cy: pha(g.cy, 9, t),
           ex: pha(g.ex, -sg * 5, t), ey: pha(g.ey, 9.5, t) };
};
const boGocTrong = (nv, ben, t) => {
  const sg = ben === 'L' ? -1 : 1, g = gauDemVai(nv, ben, t);
  const r = Math.min((nv.boGocTayAo || 0) * (1 - t),
                     Math.max(0, 11 * nv.rongTayAo - 12 * nv.dayTay));
  if (!(r > 0)) return null;
  const don = (x, y) => { const d = Math.hypot(x, y) || 1; return [x / d, y / d]; };
  const [hx, hy] = don(g.cx - g.ex, g.cy - g.ey);              // ngược lên theo gấu
  const [mx, my] = don(-sg * 12 - g.ex, -5 - g.ey);            // ngược lên theo mép nách
  return { r, p1: [g.ex + hx * r, g.ey + hy * r], p2: [g.ex + mx * r, g.ey + my * r] };
};
const veDemVai = (nv, ben, t) => {
  const g = gauDemVai(nv, ben, t), b = boGocTrong(nv, ben, t);
  const dau = `${napTayAo(ben)} L ${g.xB} ${g.yB}`;
  return b
    ? `${dau} Q ${g.cx} ${g.cy} ${b.p1[0]} ${b.p1[1]} Q ${g.ex} ${g.ey} ${b.p2[0]} ${b.p2[1]} Z`
    : `${dau} Q ${g.cx} ${g.cy} ${g.ex} ${g.ey} Z`;
};
const veTayAo = (nv, ben) => veDemVai(nv, ben, 0);
const veGauTayAo = (nv, ben) => {
  const g = gauTayAo(nv, ben), b = boGocTrong(nv, ben, 0);
  const d = Math.min(nv.lechGau || 0, g.yB * 0.35), k = d ? 0.88 : 1;
  const [ex, ey] = b ? b.p1 : [g.ex * k, g.ey];
  return `M ${g.xB * k} ${g.yB - d} Q ${g.cx} ${g.cy - d} ${ex} ${ey - d}`;
};
const veDuongMayVai = (nv, ben, t) => {
  const sg = ben === 'L' ? -1 : 1, g = gauDemVai(nv, ben, t);
  return `M ${-sg * 13} -4 Q ${-sg * 15.5} ${pha(8, 5, t)} ${g.ex - sg} ${g.ey}`;
};
const nhacChotVai = (ben, goc) => {
  const sg = ben === 'L' ? -1 : 1;
  const r = (goc * Math.PI) / 180, c = Math.cos(r), sn = Math.sin(r);
  const dx = sg * (CHOT_VAI.x - UC_DON.x), dy = CHOT_VAI.y - UC_DON.y;   // chốt so với tâm xoay: (±27, 8)
  return { x: dx * c + sg * dy * sn - dx, y: -sg * dx * sn + dy * c - dy };
};
const chinhSang = (c, k) => {
  const s = c.replace('#', '');
  const n = parseInt(s.length === 3 ? s.split('').map((x) => x + x).join('') : s, 16);
  const v = [(n >> 16) & 255, (n >> 8) & 255, n & 255]
    .map((u) => (k < 0 ? u * (1 + k) : u + (255 - u) * k));
  return '#' + v.map((u) => Math.round(clamp(u, 0, 255)).toString(16).padStart(2, '0')).join('');
};
const tron = (a, b, k) => {
  const ph = (c) => { const t = c.replace('#', ''); const n = parseInt(t.length === 3 ? t.split('').map((x) => x + x).join('') : t, 16);
                      return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
  const [x, y] = [ph(a), ph(b)];
  return '#' + x.map((u, i) => Math.round(u + (y[i] - u) * k).toString(16).padStart(2, '0')).join('');
};
const HEX_COLOR = /^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/i;
function assertColors(palette, where) {
  const bad = Object.entries(palette).filter(([, v]) => v !== null && !(typeof v === 'string' && HEX_COLOR.test(v)));
  if (bad.length) throw new Error(`[character] ${where}: colours must be hex (#rgb / #rrggbb) — invalid: ${bad.map(([k, v]) => `${k}: ${JSON.stringify(v)}`).join(', ')}`);
}
const NV_MAC_DINH = {
  ten: 'Mặc định',
  mau: {},
  toc: (p, m) => `
              <g id="${p}-tocTruoc" fill="${m.toc}">
                <path d="M -45 -6 Q -50 -50 -4 -52 Q 44 -54 44 -8 Q 39 -24 27 -32 Q 16 -35 6 -28 Q -5 -22 -17 -30 Q -33 -33 -45 -6 Z"/>
                <path d="M -46 -6 Q -49 -22 -40 -30 Q -44 -14 -42 4 Z"/>
                <path d="M 46 -6 Q 49 -22 40 -30 Q 44 -14 42 4 Z"/>
              </g>`,
  coAo: (p, m) => `
        <!-- hai góc vải che mũi nhọn của chân cổ: không có thì lòi hai tam giác da nhỏ ở hai đầu cổ áo -->
        <path d="M -22.5 -95 L -16 -102 L -15.5 -95 Z M 22.5 -95 L 16 -102 L 15.5 -95 Z" fill="${m.ao}"/>
        <path d="M -17 -100 Q 0 -84 17 -100 Q 0 -94 -17 -100 Z" fill="${m.aoToi}"/>
        <path d="M -17 -100 Q 0 -84 17 -100" stroke="${m.ao}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`,
  phuKien: () => '',
  phuKienTren: () => '',
  beard: () => '',
  mu: () => '',
  giay: (p, ben, m, ong) =>
    `<path id="${p}-ban${ben}" d="M -12 ${ong - 6} h 24 v 12 q 0 6 -6 6 h -16 q -8 0 -8 -8 z" fill="${m.giay}"/>`,
  net: () => '',
  mat: (p, ben, m) => `
            <g id="${p}-mat${ben}"><ellipse rx="6.5" ry="7.5" fill="#fff"/>
              <g id="${p}-nguoi${ben}"><circle r="3.6" fill="${m.mat}"/><circle cx="1.3" cy="-1.5" r="1.1" fill="#fff"/></g></g>`,
  nghi: {},          // ghi đè tư thế nghỉ (vd. tay đan trước bụng)
  coDau: 1,          // tỉ lệ đầu (chibi > 1)
  dauLech: 0,        // hạ đầu xuống (px) để cổ ngắn lại
  coThan: 1,         // tỉ lệ thân trên (tay, cổ, đầu co theo)
  torsoWidth: 1,     // bề NGANG của thân trên so với chiều cao của nó: >1 = người to ngang (vai, bụng, tay đều rộng ra); đầu giữ nguyên
  coChan: 1,         // tỉ lệ chiều dài chân (chibi < 1)
  daiCanhTay: 1,     // chiều dài cánh tay (vai → khuỷu)
  daiCangTay: 1,     // chiều dài cẳng tay (khuỷu → cổ tay)
  dayTay: 1,         // bề dày cả cánh lẫn cẳng (tay áo dày theo)
  coBanTay: 1,       // cỡ bàn tay
  daiDui: 1,         // chiều dài đùi (hông → gối)
  daiOng: 1,         // chiều dài ống chân (gối → cổ chân)
  dayChan: 1,        // bề dày cả đùi lẫn ống
  cachChan: 14,      // nửa khoảng cách hai chân (px, từ tim hông)
  coBanChan: 1,      // cỡ bàn chân / giày
  daiTayAo: 1,       // chiều dài tay áo (1 = gấu ngoài ở 24px dưới chốt)
  xeoTayAo: 6,       // gấu xéo: phía ngoài thấp hơn phía trong bao nhiêu px
  rongTayAo: 1,      // độ rộng gấu so với vai (>1 = loe)
  vienGau: 0,        // bề dày nét viền gấu (px, 0 = không viền)
  mauGau: null,      // màu nét gấu tay áo (null = tự tối đi từ màu áo)
  netGau: null,      // stroke-dasharray của nét gấu (null = nét liền)
  lechGau: 0,        // nét gấu thụt lên khỏi mép vải bao nhiêu đơn vị (0 = nằm đúng trên mép)
  boGocTayAo: 0,     // bán kính bo góc TRONG của gấu tay áo (0 = góc nhọn như cũ)
  tayDai: false,
  mauSoSau: 'toc',
  backHair: 'full',
  stoop: 0,
  skirt: null,
  heldItemL: () => '', heldItemR: () => '',
  damSuon: 0.45,     // độ đậm mảng tối hai bên sườn áo
  khuon: { rong: 44, cao: 44, cam: 51, yRong: 0, tranVuong: -0.06, hamVuong: -0.08, rongTran: 1.06, rongCam: 1.1 },
  dau: (m, nv) => veKhuonMat(nv.khuon),
  matX: 16, matY: -6, mayY: -22, maY: 16, maX: 24, miengY: 22, moiRong: 3, taiX: 43, maRong: 8, miengRong: 1, tocLech: 3, netLech: 18, buiLech: 12,   // bố cục mặt (toạ độ tâm đầu)
  matCo: 1,          // cỡ mắt, nhân vào cỡ đã vẽ trong slot `mat()`
  muiY: 0, muiCo: 1,
  netTheoMat: true,
  mui: (m) => `<path d="M -3 -6 Q -6 6 2 8" stroke="${m.daToi}" stroke-width="2" stroke-linecap="round" fill="none"/>`,
  may: { dai: 10.5, day: 3, cong: 2.25, thon: 0, xech: -2.5 },
  mayX: null,        // khoảng cách hai chân mày; bỏ trống thì lấy đúng `matX`
  vien: null,        // màu viền nét (null = kiểu phẳng không viền)
  vienRong: 2.2,
  ao: () => 'M -28 6 L -30 -40 Q -36 -78 -35 -88 Q -30 -97 -20 -101 Q -10 -105 0 -105 Q 10 -105 20 -101 Q 30 -97 35 -88 Q 36 -78 30 -40 L 28 6 Q 0 13 -28 6 Z',   // đường bao thân áo (toạ độ hông)
  suon: 'M -28 6 Q -30 -20 -31 -44 Q -35 -70 -30 -90 Q -31 -60 -25 -20 Q -24 -6 -28 6 Z',   // mảng tối bên sườn, phải nằm TRONG `ao`
};
const CHI_TIM = '#7d4472';        // chỉ may — hạ sáng cho khớp bề dày nét thật vẽ được
const ONG_TIM = '#8c4680';        // ống nghe
const MANH_CHI = 0.5;
const rongGau = (nv) => nv.vienGau * (nv.netGau ? MANH_CHI : 1);
const AO_KHOAC = 'M -35 20 Q 0 26 35 20 Q 31 0 27 -30 Q 27.5 -70 35 -88'
               + ' Q 30 -97 20 -101 Q 10 -105 0 -105 Q -10 -105 -20 -101 Q -30 -97 -35 -88'
               + ' Q -27.5 -70 -27 -30 Q -31 0 -35 20 Z';
const SUON_KHOAC = ['L', 'R'].map((b) => { const g = b === 'L' ? -1 : 1;
  return `M ${g * 35} -88 Q ${g * 27.5} -70 ${g * 27} -30 Q ${g * 31} 0 ${g * 35} 20`
       + ` L ${g * 30} 21 Q ${g * 26} 0 ${g * 22} -30 Q ${g * 22.5} -68 ${g * 30} -86 Z`; }).join(' ');
const chiMay = (d, m, rong = 1.05) =>
  `<path d="${d}" stroke="${m.phuKien}" stroke-width="${rong}" fill="none"
         stroke-dasharray="3 2.6" stroke-linecap="round"/>`;
const tuiNgucKhoac = (m) => `
        <path d="M 6.5 -66 h 15 a 1.6 1.6 0 0 1 1.6 1.6 v 18.4 a 3 3 0 0 1 -3 3 h -12.2 a 3 3 0 0 1 -3 -3 v -18.4 a 1.6 1.6 0 0 1 1.6 -1.6 z"
              fill="${chinhSang(m.ao, 0.06)}" stroke="${m.vienNet}" stroke-width="1.5" stroke-linejoin="round"/>
        ${chiMay('M 5.6 -61.5 h 16.8', m, 1)}
        ${'__HUYHIEU__'}`;
const tuiHongKhoac = (ben, m) => { const g = ben === 'L' ? -1 : 1; return `
          <path d="M ${g * 25} -12 L ${g * 15} 4" stroke="${m.vienNet}" stroke-width="1.8" fill="none" stroke-linecap="round"/>
          ${chiMay(`M ${g * 23} -11.5 L ${g * 13.4} 3.8`, m)}`; };
const NHANH_TAI = ['M -19 -65.5 Q -26.5 -55 -20.8 -45', 'M -19 -65.5 Q -9 -55 -13.2 -45'];
const ongNghe = (m) => `
        <g>
          ${[ 'M -13.5 -103 Q -30 -90 -19 -66', 'M 13.5 -103 Q 23 -89 17.7 -75.5', ...NHANH_TAI ]
              .map((d) => `<path d="${d}" stroke="${m.vienNet}" stroke-width="5" fill="none" stroke-linecap="round"/>`).join('')}
          <path d="M -13.5 -103 Q -30 -90 -19 -66" stroke="${ONG_TIM}" stroke-width="3" fill="none" stroke-linecap="round"/>
          <path d="M 13.5 -103 Q 23 -89 17.7 -75.5" stroke="${ONG_TIM}" stroke-width="3" fill="none" stroke-linecap="round"/>
          ${NHANH_TAI.map((d) => `<path d="${d}" stroke="${ONG_TIM}" stroke-width="3" fill="none" stroke-linecap="round"/>
          <path d="${d}" stroke="#cdd3da" stroke-width="2.8" fill="none" stroke-linecap="round"
                pathLength="100" stroke-dasharray="0 34 66 0"/>`).join('')}
          <circle cx="-20.8" cy="-44.6" r="2.6" fill="#e6eaef" stroke="${m.vienNet}" stroke-width="1.2"/>
          <circle cx="-13.2" cy="-44.6" r="2.6" fill="#e6eaef" stroke="${m.vienNet}" stroke-width="1.2"/>
          <circle cx="17.7" cy="-75.5" r="5.6" fill="#c3c9d1" stroke="${m.vienNet}" stroke-width="1.6"/>
          <circle cx="17.7" cy="-75.5" r="3.1" fill="#eef0f4" stroke="#8d949f" stroke-width="1.3"/>
        </g>`;
const NV_BAC_SI_THU_Y = {
  ...NV_MAC_DINH,
  ten: 'Bác sĩ thú y',
  coDau: 1.37, coThan: 0.94, coChan: 0.68, dauLech: 9,
  daiCanhTay: 1.09, daiCangTay: 0.7, dayTay: 0.68, coBanTay: 0.95,
  daiDui: 1.4, daiOng: 1.25, dayChan: 1, cachChan: 14, coBanChan: 1,
  tayDai: true, daiTayAo: 1, xeoTayAo: 3, rongTayAo: 1.1, vienGau: 0, boGocTayAo: 4,
  may: { dai: 10, day: 3.6, cong: 2, thon: 0.45, xech: 1 },
  khuon: { rong: 50, cao: 54, cam: 56, yRong: -6, tranVuong: 0.1, hamVuong: -0.05, rongTran: 1.06, rongCam: 1.1 },   // dò từ path cũ, lệch tối đa 1.26px
  matX: 20, matY: 2, mayY: -18, maX: 31, maY: 24, miengY: 30, moiRong: 1.2, taiX: 51, maRong: 10, miengRong: 1.45, tocLech: 5, netLech: 21, buiLech: 15,
  mui: (m) => `<path d="M -1 8 q -3 4 1 5" stroke="${m.daToi}" stroke-width="1.6" stroke-linecap="round" fill="none"/>`,
  vien: '#1d0d10', vienRong: 1.15,
  huyHieu: 'C+',                                 // chữ trên túi ngực ('' = dấu chân thú)
  damSuon: 0.34,
  nghi: { batL: 14, batR: 14, cangL: -82, cangR: -82, cuoi: 1, mieng: 0.6, mayL: 0.15, mayR: 0.15 },
  mau: { da: '#f7d9c4', daToi: '#e2b39a', toc: '#151319', tocSang: '#3a3644', ao: '#4f5b64', aoToi: '#3b454a',
         quan: '#4f5b64', giay: '#eef0f2', mieng: '#7d2f3d', ma: '#f2a3a3', phuKien: CHI_TIM, mat: '#3a2416',
         vien: '#1d0d10', vienNet: '#2a1519' },
  toc: (p, m) => `
              <g id="${p}-tocTruoc" fill="${m.toc}">
                <g id="${p}-tocBui">
                  <ellipse cx="2" cy="-76" rx="26" ry="19"/>
                  <path d="M -14 -88 Q -2 -96 14 -90" stroke="${m.tocSang}" stroke-width="3.4" fill="none" stroke-linecap="round"/>
                </g>
                <path d="M -22 -62 Q 2 -70 24 -62" stroke="${m.tocSang}" stroke-width="2.2" fill="none" stroke-linecap="round" opacity=".55"/>
                <path d="M -50 34 Q -66 -28 -32 -68 Q 0 -84 32 -68 Q 66 -28 50 34 Q 50 22 47 8 Q 48 -34 0 -42 Q -48 -34 -47 8 Q -50 22 -50 34 Z"/>
                <path d="M -4 -42 Q 2 -52 -2 -62" stroke="${m.tocSang}" stroke-width="1.8" fill="none" stroke-linecap="round" opacity=".9"/>
                <path d="M -42 -44 Q -28 -60 -8 -62" stroke="${m.tocSang}" stroke-width="3.6" fill="none" stroke-linecap="round" opacity=".9"/>
                <path d="M 16 -62 Q 34 -56 42 -44" stroke="${m.tocSang}" stroke-width="2.8" fill="none" stroke-linecap="round" opacity=".7"/>
                <path d="M -52 8 Q -56 -10 -50 -24" stroke="${m.tocSang}" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".6"/>
              </g>`,
  mat: (p, ben, m) => `
            <g id="${p}-mat${ben}">
              <ellipse rx="11.5" ry="13" fill="#fff"/>
              <g id="${p}-nguoi${ben}">
                <circle r="8.8" cy="0.5" fill="${m.mat}"/>
                <circle r="5" cy="2" fill="#17110c"/>
                <circle cx="-3.2" cy="-4" r="3.2" fill="#fff"/>
                <circle cx="3.6" cy="4" r="1.5" fill="#fff" opacity=".9"/>
              </g>
              <path d="M -11.5 -4 Q 0 -15.5 11.5 -4" stroke="#17110c" stroke-width="2.6" fill="none" stroke-linecap="round"/>
              <path d="${ben === 'L' ? 'M -11 -6 l -3.4 -2.2 M -10 -9.5 l -2.6 -3.2' : 'M 11 -6 l 3.4 -2.2 M 10 -9.5 l 2.6 -3.2'}" stroke="#17110c" stroke-width="1.9" stroke-linecap="round"/>
            </g>`,
  coAo: (p, m) => `
        <path d="M -28.5 -96 Q -22 -102.5 -12.2 -103.5 L -8.5 -96 Z" fill="${m.ao}"/>
        <path d="M 28.5 -96 Q 22 -102.5 12.2 -103.5 L 8.5 -96 Z" fill="${m.ao}"/>
        <path d="M -15 -104 Q -13 -90 0 -88 Q 13 -90 15 -104 L 9.5 -104.5 Q 8.5 -94.5 0 -93.5 Q -8.5 -94.5 -9.5 -104.5 Z" fill="${m.aoToi}"/>
        <path d="M -15 -104 Q -13 -90 0 -88 Q 13 -90 15 -104 M -9.5 -104.5 Q -8.5 -94.5 0 -93.5 Q 8.5 -94.5 9.5 -104.5"
              stroke="${m.vienNet}" stroke-width="1.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`,
  phuKien: (p, m) => `
      <g id="${p}-phuKien">
        <clipPath id="${p}-aoCat"><path d="${AO_KHOAC}"/></clipPath>
        <g clip-path="url(#${p}-aoCat)">
          <path d="M 0 -88 V 26" stroke="${m.vienNet}" stroke-width="1.5" fill="none"/>
          <path d="M -36 12.5 Q 0 18.5 36 12.5 L 36 30 L -36 30 Z" fill="${m.aoToi}" opacity=".55"/>
          ${chiMay('M -36 12.5 Q 0 18.5 36 12.5', m)}
          ${tuiHongKhoac('L', m)}${tuiHongKhoac('R', m)}
        </g>
        <rect x="-1.9" y="-88" width="3.8" height="6.4" rx="1.2" fill="#c3c9d1" stroke="${m.vienNet}" stroke-width="1"/>
        ${tuiNgucKhoac(m)}
        ${ongNghe(m)}
      </g>`,
  phuKienTren: (p, m) => ongNghe(m),
  ao: () => AO_KHOAC,
  suon: SUON_KHOAC,
  giay: (p, ben, m, ong) => `
          <g id="${p}-ban${ben}">
            <path d="M -12 ${ong - 6} h 24 v 10 q 0 6 -7 6 h -10 q -7 0 -7 -6 z" fill="${m.giay}"/>
            <path d="M -12 ${ong + 5.5} q 1 4.5 7 4.5 h 10 q 6 0 7 -4.5 z" fill="${m.quan}"/>
            <path d="M -5 ${ong - 1} h 10 M -4.5 ${ong + 2} h 9" stroke="${m.quan}" stroke-width="1" stroke-linecap="round" opacity=".45"/>
          </g>`,
  net: () => '',
};
NV_BAC_SI_THU_Y.phuKien = ((goc) => (p, m, nv) => goc(p, m).replace('__HUYHIEU__',
  nv && nv.huyHieu
    ? `<text x="14" y="-49.5" font-family="Arial, sans-serif" font-size="12" font-weight="800" fill="#fff" text-anchor="middle" data-layout-ignore="" data-layout-allow-occlusion="">${nv.huyHieu}</text>`     // chữ là HOẠ TIẾT trên áo, không phải chữ để đọc — báo cho bộ kiểm bố cục của HyperFrames
    : `<g fill="#fff" transform="translate(14 -54)"><ellipse cx="0" cy="2.2" rx="4.4" ry="3.6"/><circle cx="-5" cy="-2.8" r="1.8"/><circle cx="-1.7" cy="-5" r="1.8"/><circle cx="1.7" cy="-5" r="1.8"/><circle cx="5" cy="-2.8" r="1.8"/></g>`))(NV_BAC_SI_THU_Y.phuKien);
class RigSVG {
  static KHUNG = KHUNG;
  static NGHI = NGHI;
  static DONG_TAC = ['idle', 'wave', 'thumbsUp', 'point', 'present', 'nod',
                     'shake', 'shrug', 'march', 'stroll', 'stepInPlace', 'walkForward', 'walkAway',
                     'speak', 'explain', 'worry', 'express', 'turn', 'sit', 'cheer', 'drink', 'stroke', 'write',
                     'call', 'typing', 'listen', 'clap', 'countFingers', 'checkWatch', 'scratchHead', 'headInHands', 'bow', 'wai',
                     'examine', 'giveTreat', 'shine', 'ponder', 'crossArms', 'handsOnHips', 'introduce', 'callOut', 'relief', 'startle', 'lookAround',
                     'thumbsDown', 'stopSign', 'fingerWag', 'beckon', 'fingerHeart', 'vSign', 'brush', 'throwBall', 'takeTemp',
                     'laugh', 'wipeTears', 'facepalm', 'shush', 'okSign', 'salute',          // đợt 39 B
                     'bandage', 'putCone', 'showXray', 'offerHand', 'offerCheek',
                     'clipNails', 'eyeDrops', 'cleanEars', 'scanChip',          // đợt 38 A
                     'restrain', 'washHands',                                     // đợt 38 B
                     'holdSign', 'showSize', 'yawnStretch'];                      // đợt 39 C
  static DI_NGANG = ['walk', 'enter', 'exit', 'hurry'];
  static SIDESTEP = 70;                  // quãng `walk` ngắn hơn chừng này (đơn vị khung) thì bước nhích, không quay ngang
  static STANCE = ['sitDown', 'standUp', 'face', 'hideItem', 'showItem', 'phoneDown', 'kneel', 'ride', 'getOff', 'lookAt', 'putOnGloves'];
  static EXCHANGE = ['handOver', 'take', 'carry', 'handshake', 'handOverPet', 'takePet', 'weigh', 'givePill', 'highFive', 'hug', 'patShoulder', 'whisper', 'hearWhisper', 'handOverBag', 'takeBag',
                     'joinSelfie'];       // đợt 39 C — `givePill`: cần con vật và hai tay rảnh
  static WITH_ITEM = ['showPhone', 'tapPhone', 'phoneUp', 'inject', 'putDown', 'leash', 'unleash', 'notify', 'readChart', 'takeOffGloves',
                       'takeSelfie'];       // đợt 39 C — `phoneUp` cũng là một THẾ GIỮ (xem STANCE)
  static { this.DONG_TAC.push('wipeCounter'); this.EXCHANGE.push('giveChange', 'takeChange', 'takeCard'); this.WITH_ITEM.push('payByQR', 'payByCard', 'stampCard', 'pourDrink'); }       // đợt 39 A
  static { this.EXCHANGE.push('pullToy'); }       // đợt 40 A — kéo co: cần con chó (`tugOfWar` cùng lúc)
  static gieo(hat) { gieoHat(hat); }
  static luuNgau() { return hatHienTai; }
  static traNgau(state) { if (state !== null && hatHienTai !== null) hatHienTai = state; }
  static #dem = 0;
  static COLOR_ALIASES = {};
  static NHAN_VAT = { default: NV_MAC_DINH, vet: NV_BAC_SI_THU_Y };
  static dangKy(ten, dinhNghia) { RigSVG.NHAN_VAT[ten] = { ...NV_MAC_DINH, ...dinhNghia }; return RigSVG.NHAN_VAT[ten]; }
  constructor(host, nhanVat = 'default') {
    const nv = typeof nhanVat === 'string' ? RigSVG.NHAN_VAT[nhanVat] : nhanVat;
    if (!nv) throw new Error(`[character] no character "${nhanVat}"`);
    this.host = host;
    this.wearing = new Set();                     // phụ kiện đang đeo (`wear`): khẩu trang, găng tay, mũ phẫu thuật
    this.nv = { ...NV_MAC_DINH, ...nv };
    this.mauKhai = { ...(nv.mau || {}) };
    this.#suyMau();
    const K = this.nv.khuon, w = (y) => beRongTaiY(K, y) || 1;
    this.nv.tiNgang = {
      taiX: this.nv.taiX / w(4),
      matX: this.nv.matX / w(this.nv.matY),
      maX: this.nv.maX / w(this.nv.maY),
      mayX: (this.nv.mayX ?? this.nv.matX) / w(this.nv.mayY),
    };
    this.nv.khuonGoc = { ...K };
    this.nv.dauLechGoc = this.nv.dauLech;
    this.nv.netGoc = { matX: this.nv.matX, matY: this.nv.matY };
    this.NGHI = Object.freeze({ ...NGHI, ...(this.nv.nghi || {}) });
    this.id = `rig${++RigSVG.#dem}`;
    this.s = this.#theoDoi({ ...this.NGHI });
    this.m = freshMark();                 // dấu cảm xúc trên đầu (marks.js) — ngoài `s`: động tác khác không xoá nó
    this.#dungLai();
  }
  #choVe = false;
  #theoDoi(o) {
    return new Proxy(o, { set: (dich, k, v) => {
      dich[k] = v;
      if (!this.#choVe && this.el) { this.#choVe = true; queueMicrotask(() => { this.#choVe = false; this.apDung(); }); }
      return true;
    } });
  }
  #suyMau() {
    const m = { ...MAU_MAC_DINH, ...this.mauKhai };
    if (!m.vienNet) m.vienNet = chinhSang(m.ao, -0.62);
    if (!m.miengToi) m.miengToi = chinhSang(m.mieng, -0.45);
    if (!m.luoi) m.luoi = tron(m.mieng, '#e8848f', 0.62);
    if (!m.rang) m.rang = '#fffaf4';
    if (!m.may) m.may = m.toc;
    if (!m.phuKien) m.phuKien = '#d6453d';
    if (!m.tocSang) m.tocSang = chinhSang(m.toc, 0.22);
    for (const [alias, key] of Object.entries(RigSVG.COLOR_ALIASES)) if (key in m && !(alias in m)) m[alias] = m[key];
    this.mau = this.nv.mau = m;
  }
  #dungLai() {
    this.holds = { L: !!String(this.nv.heldItemL(this.id, this.mau, this.nv) || '').trim(), R: !!String(this.nv.heldItemR(this.id, this.mau, this.nv) || '').trim() };
    const khung = this.svg && this.svg.getAttribute('viewBox');   // trang chỉnh có thể đang zoom vào mặt
    this.host.innerHTML = this.#dungSVG();
    this.svg = this.host.querySelector('svg');
    if (khung) this.svg.setAttribute('viewBox', khung);
    this.#layPhanTu();
    this.#applyWear();                          // dựng lại (đổi màu, đổi dáng) thì phụ kiện đang đeo vẫn đeo
    this.apDung();
  }
  doiMau(kieu = {}) {
    kieu = Object.fromEntries(Object.entries(kieu).map(([name, v]) => [RigSVG.COLOR_ALIASES[name] || name, v]));
    assertColors(kieu, 'doiMau');
    const k = { ...kieu };
    if (k.ao && !k.aoToi) k.aoToi = chinhSang(k.ao, -0.21);
    if (k.da && !k.daToi) k.daToi = chinhSang(k.da, -0.12);
    if (k.toc && !k.tocSang && this.mauKhai.tocSang) k.tocSang = chinhSang(k.toc, 0.16);
    if (k.mu && !k.muSang && this.mauKhai.muSang) k.muSang = chinhSang(k.mu, 0.22);
    if (k.ao && !k.vienNet) delete this.mauKhai.vienNet;
    if (k.mieng) { if (!k.miengToi) delete this.mauKhai.miengToi; if (!k.luoi) delete this.mauKhai.luoi; }
    Object.assign(this.mauKhai, k);
    this.#suyMau();
    this.#dungLai();
    return { ...this.mau };
  }
  #tay(ben) {
    const p = `${this.id}-tay${ben}`, da = this.mau.da, toi = this.mau.daToi;
    const ngon = (x, dai, xoay) =>
      `<rect x="${x}" y="11" width="4.5" height="${dai}" rx="2.25" fill="${da}" transform="rotate(${xoay} ${x + 2.25} 11)"/>`;
    const ke = (x, xoay) => `<path d="M ${x} 16 L ${x} 25" stroke="${toi}" stroke-width="1" stroke-linecap="round" opacity=".45" transform="rotate(${xoay} ${x} 11)"/>`;
    const nam = `
      <rect x="-10" y="-3" width="20" height="24" rx="8" fill="${da}"/>
      <circle cx="-7" cy="20" r="3.4" fill="${da}"/><circle cx="-2.3" cy="21" r="3.4" fill="${da}"/>
      <circle cx="2.3" cy="21" r="3.4" fill="${da}"/><circle cx="7" cy="20" r="3.4" fill="${da}"/>
      <path d="M -4.5 21 L -4.5 23 M 0 22 L 0 24 M 4.5 21 L 4.5 23" stroke="${toi}" stroke-width="1" stroke-linecap="round" opacity=".5"/>
      <rect x="-11" y="7" width="15" height="7.5" rx="3.7" fill="${da}"/>
      <path d="M -10 14.5 Q -3 15.5 4 13.5" stroke="${toi}" stroke-width="1" stroke-linecap="round" fill="none" opacity=".45"/>`;
    return `
      <g id="${p}">
        <g data-tay="mo">
          <!-- Bàn tay buông, nhìn từ cạnh: MỘT khối thon dần tới các đầu ngón hơi cong vào thân, ngón cái nằm phía trước. -->
          <path d="M -6.5 -3 Q -9.5 6 -8.6 15 Q -9.4 23 -7 28.5 Q -4.6 32.5 -1.6 30.6 Q 0.6 33.4 3.2 30.4 Q 5.8 31 6.8 27 Q 9.4 20 8.6 12 Q 9.4 4 6.5 -3 Q 0 -5 -6.5 -3 Z" fill="${da}"/>
          <path d="M -1.8 30 Q -1.2 26 -1.6 22 M 3 30 Q 3.4 26.5 3 23" stroke="${toi}" stroke-width="1" stroke-linecap="round" fill="none" opacity=".45"/>
          <path d="M -4.6 3 Q -9.6 8 -7.4 17.5" stroke="${da}" stroke-width="5.6" stroke-linecap="round" fill="none"/>
          <path d="M -4.4 12 Q -3.6 15.5 -5.6 18.6" stroke="${toi}" stroke-width="1" stroke-linecap="round" fill="none" opacity=".4"/>
        </g>
        <g data-tay="xoe">
          <!-- Lòng bàn tay hẹp ở cổ tay, rộng dần tới gốc ngón; ngón cái là một khối RIÊNG chĩa chéo ra ngoài. -->
          <path d="M -6.5 -3 Q -10.5 3 -9.6 14 L 9.6 13 Q 10.5 3 6.5 -3 Q 0 -5 -6.5 -3 Z" fill="${da}"/>
          <rect x="-12.2" y="0" width="6.2" height="16" rx="3.1" fill="${da}" transform="rotate(44 -9 3)"/>
          ${ngon(-9.5, 18, -7)}${ngon(-4.7, 20.5, -2.2)}${ngon(0.1, 19, 2.6)}${ngon(4.9, 15, 8)}
          ${ke(-4.9, -4.5)}${ke(-0.1, 0.2)}${ke(4.7, 5.2)}
          <path d="M -8.5 6 Q -3 9.5 3 7" stroke="${toi}" stroke-width="1" stroke-linecap="round" fill="none" opacity=".35"/>
        </g>
        <g data-tay="nam">${nam}</g>
        <!-- ĐỢT 39 B. SUỴT: nắm tay nhìn nghiêng, NGÓN TRỎ dựng thẳng (viền mảnh, tách khỏi nắm tay) — vẽ đứng thẳng như 'cai'.
             \`data-tip39\`: chỗ ngón trỏ đặt lên môi (đo, không vẽ). -->
        <g data-tay="suyt">
          <rect x="-2.9" y="-23" width="5.8" height="28" rx="2.9" fill="${da}" stroke="${toi}" stroke-width=".9"/>
          <rect x="-8.5" y="-0.5" width="17" height="20" rx="7" fill="${da}"/>
          <path d="M -7.5 5.5 Q 0 7.5 7.5 5 M -7.5 10.5 Q 0 12.5 7.5 10 M -7.5 15 Q 0 16.5 7 14.5" stroke="${toi}" stroke-width="1" stroke-linecap="round" fill="none" opacity=".5"/>
          <path d="M -8 3 Q -3 2 -1 6" stroke="${da}" stroke-width="5" stroke-linecap="round" fill="none"/>
          <circle data-tip39="1" cx="0" cy="-13" r="0.6" fill="none"/>
        </g>
        <!-- ĐỢT 39 B. RA DẤU OK: ngón cái và ngón trỏ khép thành VÒNG TRÒN (lỗ giữa để trống), ba ngón còn lại giơ xoè — vẽ đứng thẳng.
             \`data-tip39\`: tâm vòng tròn. -->
        <g data-tay="ok">
          ${[[1.6, 2, 24], [6, 12, 22], [9.6, 22, 18.5]].map(([x, turn, h]) => `<rect x="${x - 2.7}" y="${-17 + (24 - h)}" width="5.4" height="${h}" rx="2.7" fill="${da}" stroke="${toi}" stroke-width=".9" transform="rotate(${turn} ${x} 7)"/>`).join('')}
          <circle cx="-5.5" cy="-4" r="8.6" fill="none" stroke="${toi}" stroke-width=".9"/>
          <rect x="-10.5" y="-0.5" width="21" height="20" rx="7.5" fill="${da}"/>
          <circle cx="-5.5" cy="-4" r="6.3" fill="none" stroke="${da}" stroke-width="4.6"/>
          <circle cx="-5.5" cy="-4" r="4" fill="none" stroke="${toi}" stroke-width=".9"/>
          <path d="M -9 10 Q -1 12.5 7 9" stroke="${toi}" stroke-width="1" stroke-linecap="round" fill="none" opacity=".5"/>
          <circle data-tip39="1" cx="-5.5" cy="-4" r="0.6" fill="none"/>
        </g>
        <!-- ĐỢT 39 B. BÀN TAY DUỖI THẲNG, bốn ngón khép sát (chào kiểu quân đội; che trán): một lưỡi dài, ngón cái ép dọc mép trong.
             Đi theo cẳng tay như 'xoe'. \`data-tip39\`: đầu các ngón (chạm chân mày khi chào). -->
        <g data-tay="chao">
          <path d="M -7 -3 Q -9.8 8 -8.6 19 L -8 31 Q -7.4 36.5 -3 36.5 L 3.6 36.8 Q 8 36.6 8.2 31.5 L 8.6 18 Q 9.8 6 7 -3 Q 0 -5 -7 -3 Z" fill="${da}"/>
          <path d="M -3.9 19 V 35 M 0.2 19.5 V 35.8 M 4.3 19 V 35" stroke="${toi}" stroke-width=".9" stroke-linecap="round" opacity=".45"/>
          <path d="M -6.2 3 Q -10.6 9 -9.4 18" stroke="${da}" stroke-width="5.4" stroke-linecap="round" fill="none"/>
          <path d="M -6.6 10 Q -7.6 14 -6.8 17.5" stroke="${toi}" stroke-width="1" stroke-linecap="round" fill="none" opacity=".4"/>
          <circle data-tip39="1" cx="0" cy="35" r="0.6" fill="none"/>
        </g>
        <g data-tay="cai">
          <!-- Vẽ trong hệ ĐỨNG THẲNG quanh lòng bàn tay (0, 9): apDung xoay cả nhóm cho ngón cái luôn chỉ lên trời.
               Nắm tay nhìn từ phía mu: bốn ngón cuộn là bốn dải NGANG, ngón cái mọc lên từ mép trên, lệch về phía thân. -->
          <rect x="-4.6" y="-13" width="8.6" height="20" rx="4.3" fill="${da}" transform="rotate(-8 -1 2)"/>
          <rect x="-11" y="-1.5" width="22" height="21" rx="7.5" fill="${da}"/>
          <path d="M -1 4 L 9.5 4 M -2 9 L 10 9 M -1 14 L 9.5 14" stroke="${toi}" stroke-width="1" stroke-linecap="round" opacity=".5"/>
          <path d="M -5.2 -1 Q -6 3 -3.4 6" stroke="${toi}" stroke-width="1" stroke-linecap="round" fill="none" opacity=".45"/>
        </g>
        <g data-tay="chi">${nam}
          <rect x="-3.5" y="15" width="7" height="23" rx="3.5" fill="${da}"/>
        </g>
        ${[1, 2, 3].map((count) => `<g data-tay="${['mot', 'hai', 'ba'][count - 1]}">
          <!-- ĐẾM NGÓN: vẽ trong hệ ĐỨNG THẲNG như 'cai' (apDung xoay cho ngón chỉ lên trời). Mỗi ngón có VIỀN MẢNH và xoè
               ra quanh gốc bàn tay — không viền thì hai, ba ngón dính thành một khối. Ngón cái gập ngang lòng bàn tay. -->
          ${[[0], [-11, 11], [-17, 0, 17]][count - 1].map((turn, n) => `<rect x="-2.7" y="${-18 + (turn === 0 && count === 3 ? -1.5 : 0)}" width="5.4" height="24" rx="2.7" fill="${da}" stroke="${toi}" stroke-width=".9" transform="rotate(${turn} 0 7)"/>`).join('')}
          <rect x="-10.5" y="-0.5" width="21" height="20" rx="7.5" fill="${da}"/>
          <path d="M -9 7 Q -1 9.5 7 5.5" stroke="${da}" stroke-width="5.4" stroke-linecap="round" fill="none"/>
          <path d="M -8 10.5 Q -1 12.5 6 9.5" stroke="${toi}" stroke-width="1" stroke-linecap="round" fill="none" opacity=".55"/>
        </g>`).join('')}
        <g data-tay="xuong">
          <!-- NGÓN CÁI CHĨA XUỐNG: đúng hình 'cai' lật ngược quanh lòng bàn tay (apDung giữ nó đứng thẳng như 'cai'). -->
          <g transform="rotate(180 0 9)">
            <rect x="-4.6" y="-13" width="8.6" height="20" rx="4.3" fill="${da}" transform="rotate(-8 -1 2)"/>
            <rect x="-11" y="-1.5" width="22" height="21" rx="7.5" fill="${da}"/>
            <path d="M -1 4 L 9.5 4 M -2 9 L 10 9 M -1 14 L 9.5 14" stroke="${toi}" stroke-width="1" stroke-linecap="round" opacity=".5"/>
          </g>
        </g>
        <g data-tay="tim">
          <!-- BẮN TIM: nắm tay, ngón cái và ngón trỏ bắt chéo ở đỉnh (có viền mảnh cho hai ngón tách nhau), một trái tim
               đỏ bật ra phía trên (độ lớn theo kênh heart). Vẽ đứng thẳng như 'cai'. -->
          <rect x="-10.5" y="-0.5" width="21" height="20" rx="7.5" fill="${da}"/>
          <rect x="-4.5" y="-13" width="5.4" height="17" rx="2.7" fill="${da}" stroke="${toi}" stroke-width=".9" transform="rotate(-24 -2 2)"/>
          <rect x="-1" y="-13.5" width="5.4" height="17" rx="2.7" fill="${da}" stroke="${toi}" stroke-width=".9" transform="rotate(20 1.5 2)"/>
          <path d="M -8 10.5 Q -1 12.5 6 9.5" stroke="${toi}" stroke-width="1" stroke-linecap="round" fill="none" opacity=".55"/>
          <path data-heart="1" d="M 0 -20 C -4 -25 -11 -23 -10 -17.5 C -9 -13 -3 -10 0 -7 C 3 -10 9 -13 10 -17.5 C 11 -23 4 -25 0 -20 Z" fill="#e8425b" stroke="#a5223a" stroke-width="1"/>
        </g>
        <!-- ĐỢT 38 B: MÉP GĂNG (cổ găng cuộn) — apDung dời nó từ giữa bàn tay lên cổ tay theo kênh \`glove\` (đeo găng: thấy mép găng bị kéo lên). -->
        <g data-cuff style="display:none"><rect x="-11.5" y="-4.5" width="23" height="7.5" rx="3.4" fill="${GLOVE_RIM}" stroke="${GLOVE_LINE}" stroke-width="1.2"/>
          <path d="M -9 -1 H 9" stroke="#a9bff2" stroke-width="1.2" stroke-linecap="round" opacity=".8"/></g>
      </g>`;
  }
  #canhTay(ben) {
    const p = this.id, c = DAI.canhTay, g = DAI.cangTay, daThat = this.mau.da;
    const dai = this.nv.tayDai, da = dai ? this.mau.ao : daThat;   // tay áo dài: tô cả tay bằng màu áo
    return `
      <g id="${p}-canh${ben}">
        <g id="${p}-canhHinh${ben}">
          <circle cx="0" cy="4" r="9" fill="${da}"/>
          <path d="M -10 0 Q -12.5 ${c * 0.45} -8 ${c} L 8 ${c} Q 12.5 ${c * 0.45} 10 0 Z" fill="${da}"/>
          <path id="${p}-tayAo${ben}" d="${veTayAo(this.nv, ben)}" fill="${this.mau.ao}"/>
          <path id="${p}-gauTayAo${ben}" d="${veGauTayAo(this.nv, ben)}" fill="none" stroke="${this.nv.mauGau || chinhSang(this.mau.ao, -0.45)}" stroke-width="${rongGau(this.nv)}" stroke-linecap="round"${this.nv.netGau ? ` stroke-dasharray="${this.nv.netGau}"` : ''}/>
        </g>
        <g id="${p}-cang${ben}">
          <g id="${p}-cangHinh${ben}">
            <circle cx="0" cy="0" r="8" fill="${da}"/>
            <path d="M -8 0 Q -9.5 ${g * 0.4} -6 ${g} L 6 ${g} Q 9.5 ${g * 0.4} 8 0 Z" fill="${da}"/>
            <circle cx="0" cy="${g}" r="${dai ? 4.6 : 6}" fill="${daThat}"/>
            ${dai ? `<path d="M -6.6 ${g - 5} Q 0 ${g - 2.5} 6.6 ${g - 5} L 6.2 ${g - 1} Q 0 ${g + 1.5} -6.2 ${g - 1} Z" fill="${da}"/>
            <path d="M -6.6 ${g - 5} Q 0 ${g - 2.5} 6.6 ${g - 5}" stroke="${this.mau.vienNet}" stroke-width="1.1" fill="none" stroke-linecap="round" opacity=".7"/>` : ''}
          </g>
          <g id="${p}-coTay${ben}" transform="translate(0 ${g})">${this.#tay(ben)}<g id="${p}-item${ben}">${this.nv['heldItem' + ben](p, this.mau, this.nv)}</g>
            <g id="${p}-watch${ben}" style="display:none"><rect x="-10" y="-8" width="20" height="10" rx="3" fill="#3b3f47"/><circle cx="0" cy="-3" r="8.4" fill="#f4f1e8" stroke="#3b3f47" stroke-width="1.8"/><path d="M 0 -3 V -8.6 M 0 -3 H 4.2" stroke="#3b3f47" stroke-width="1.5" stroke-linecap="round"/></g>
            <g id="${p}-tool${ben}" style="display:none"><path d="M 0 10 C ${ben === 'L' ? 14 : -14} 0 ${ben === 'L' ? 4 : -4} -18 ${ben === 'L' ? 12 : -12} -32" fill="none" stroke="#3b3f47" stroke-width="2.6" stroke-linecap="round"/>
              <circle cx="0" cy="12" r="7.5" fill="#c7ccd4" stroke="#3b3f47" stroke-width="1.4"/><circle cx="0" cy="12" r="3.8" fill="#8a929e"/></g>
            <defs>
              <linearGradient id="${p}-beam${ben}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbe4" stop-opacity=".9"/><stop offset=".35" stop-color="#fff6c8" stop-opacity=".42"/><stop offset="1" stop-color="#fff2b0" stop-opacity="0"/></linearGradient>
              <radialGradient id="${p}-spot${ben}"><stop offset="0" stop-color="#ffffff" stop-opacity=".95"/><stop offset=".45" stop-color="#fff6cc" stop-opacity=".5"/><stop offset="1" stop-color="#fff2b0" stop-opacity="0"/></radialGradient>
              <filter id="${p}-soft${ben}" x="-50%" y="-20%" width="200%" height="140%"><feGaussianBlur stdDeviation="1.8"/></filter>
            </defs>
            <g id="${p}-gadget${ben}" style="display:none">
              <!-- ĐỢT 39 A — KHĂN LAU (20: khăn trải phẳng dưới nắm tay / \`data-folded\` gấp lại), CON DẤU (21: cán gỗ trong nắm tay, mặt cao su đỏ chúc xuống),
                   BÌNH RÓT (22: bình thuỷ tinh cầm ở quai, vòi quay về phía thân; \`data-pitcher\` nghiêng theo \`tip\`, \`data-stream\` là dòng nước theo \`pour\`),
                   XẤP TIỀN ĐANG ĐẾM (23: \`data-n\` = tờ thứ n, hiện theo \`fan\`). -->
              <g data-gadget="20"><g data-spread><path d="M -18 14 Q -20 24 -17 33 Q -9 36 0 33 Q 9 36 17 33 Q 20 24 18 14 Q 0 11 -18 14 Z" fill="#f4e3b8" stroke="#9a7634" stroke-width="1.2" stroke-linejoin="round"/>
                  <path d="M -9 12.600 Q -10 24 -8.500 34 M 0 12.200 Q 0 24 0 34 M 9 12.600 Q 10 24 8.500 34 M -18 20 Q 0 18 18 20 M -18 27 Q 0 25 18 27" stroke="#5aa6d6" stroke-width="1.700" fill="none" opacity=".75"/>
                  <path d="M -13 30 q 4 3 9 1" stroke="#ffffff" stroke-width="1.500" fill="none" opacity=".7"/></g>
                <g data-folded style="display:none"><rect x="-10" y="17" width="20" height="14" rx="2.500" fill="#f1dca6" stroke="#9a7634" stroke-width="1.300"/>
                  <path d="M -10 21 h 20 M -10 25 h 20 M -3 17 v 14 M 4 17 v 14" stroke="#5aa6d6" stroke-width="1.400" opacity=".7"/></g></g>
              <g data-gadget="21"><rect x="-3.200" y="-3" width="6.400" height="16" rx="2.800" fill="#b27a45" stroke="#6b4223" stroke-width="1.100"/>
                <ellipse cx="0" cy="-3" rx="5.600" ry="3.600" fill="#c8894f" stroke="#6b4223" stroke-width="1.100"/>
                <rect x="-11" y="15" width="22" height="5.500" rx="2.200" fill="#8e5a31" stroke="#5b3a1e" stroke-width="1.100"/>
                <rect x="-9.500" y="20.500" width="19" height="4.200" rx="1.200" fill="#d1263b" stroke="#8c1626" stroke-width="1"/></g>
              <g data-gadget="22"><g data-pitcher><path d="M -26.500 3 L -22.500 36 Q -14 39.500 -5.500 36 L -1.500 3 Z" fill="#e6f3f8" fill-opacity=".62" stroke="#5f7f90" stroke-width="1.300" stroke-linejoin="round"/>
                  <path d="M -25 14 L -22.500 36 Q -14 39.500 -5.500 36 L -3 14 Z" fill="#8a5432" opacity=".92"/>
                  <path d="M -26.500 3 L -32 0 L -29.500 6.500 Z" fill="#e6f3f8" fill-opacity=".85" stroke="#5f7f90" stroke-width="1.300" stroke-linejoin="round"/>
                  <path d="M -2 6 Q 8.500 8 7.500 20 Q 6.500 31 -3.500 32" fill="none" stroke="#5f7f90" stroke-width="3.200" stroke-linecap="round"/>
                  <path d="M -22 8 L -21 24" stroke="#ffffff" stroke-width="1.800" stroke-linecap="round" opacity=".7"/></g>
                <g data-stream style="display:none"><path data-flow d="M 0 0 L 0 10" stroke="#8a5432" stroke-width="3" fill="none" stroke-linecap="round"/>
                  <path data-flowlight d="M 0 0 L 0 10" stroke="#c18a5e" stroke-width="1" fill="none" stroke-linecap="round" opacity=".8"/>
                  <ellipse data-splash cx="0" cy="0" rx="5" ry="1.800" fill="#a4663a" opacity=".85" style="display:none"/></g></g>
              <g data-gadget="23">${[0, 1, 2, 3, 4].map((n) => `<g data-n="${n + 1}" transform="translate(${(n - 2) * 3.4} ${20 - Math.abs(n - 2) * 1.4}) rotate(${(n - 2) * 9})"><rect x="-15" y="-7" width="30" height="14" rx="1.600" fill="${['#bfe3c6', '#d8e7c4', '#cfe8d4', '#c9e0bf', '#bfe3c6'][n]}" stroke="#2f7a4f" stroke-width="1"/>
                  <rect x="-12.600" y="-4.800" width="25.200" height="9.600" rx="1" fill="none" stroke="#2f7a4f" stroke-width=".6" opacity=".7"/><circle cx="-5" cy="0" r="3.300" fill="#2f7a4f" opacity=".55"/><path d="M 1.500 -2.400 h 8 M 1.500 0.400 h 6 M 1.500 3 h 8" stroke="#2f7a4f" stroke-width="1.100" stroke-linecap="round" opacity=".8"/></g>`).join('')}</g>
              <!-- ĐỢT 38 B — BỌT XÀ PHÒNG quanh bàn tay (\`washHands\`; \`data-foam\` co giãn theo kênh \`foam\`) và CHIẾC GĂNG cầm ở cổ
                   găng, rũ xuống (\`putOnGloves\` / \`takeOffGloves\`), cùng màu găng trên tay. -->
              <g data-gadget="14"><g data-foam>${FOAM_BUBBLES.map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#ffffff" fill-opacity=".93" stroke="#a8cbe2" stroke-width="1"/>`).join('')}
                ${FOAM_BUBBLES.filter((b, n) => n % 2 === 0).map(([x, y, r]) => `<circle cx="${(x - r * 0.35).toFixed(1)}" cy="${(y - r * 0.35).toFixed(1)}" r="${(r * 0.28).toFixed(1)}" fill="#dff1fb"/>`).join('')}</g></g>
              <g data-gadget="15"><path d="M -7.5 13 L 7.5 13 L 8.5 20 L -8.5 20 Z" fill="${GLOVE_RIM}" stroke="${GLOVE_LINE}" stroke-width="1.1" stroke-linejoin="round"/>
                <path d="M -8.5 20 Q -11 31 -8.5 42 L 8.5 42 Q 11 31 8.5 20 Z" fill="${GLOVE}" stroke="${GLOVE_LINE}" stroke-width="1.1"/>
                ${[[-8.4, 11], [-4.1, 13], [0.2, 12.5], [4.5, 10.5]].map(([x, h]) => `<rect x="${x}" y="40" width="3.9" height="${h}" rx="1.95" fill="${GLOVE}" stroke="${GLOVE_LINE}" stroke-width="1"/>`).join('')}
                <rect x="7" y="25" width="4" height="11" rx="2" fill="${GLOVE}" stroke="${GLOVE_LINE}" stroke-width="1" transform="rotate(-28 9 25)"/>
                <path d="M -5 24 Q -6 32 -4.5 38 M 2 24 Q 3 31 2 38" stroke="#a9bff2" stroke-width="1.1" fill="none" stroke-linecap="round" opacity=".8"/></g>
              <!-- LUỒNG SÁNG có thật: sáng ở đầu đèn, tan dần ra xa, mép nhoè; ĐIỂM RỌI sáng trắng ở cuối luồng (Gemini đợt 20: luồng
                   vàng đặc như miếng dán). <circle data-tip> là chỗ điểm rọi — bối cảnh 3D đọc nó để chiếu sáng con vật, và vẽ lại luồng
                   sáng (\`data-beam\`) thành một lớp riêng trên màn hình: trong hình nhân vật nó bị lớp tối của nhân vật phủ xám. -->
              <g data-gadget="1"><path data-beam d="M -3.4 27 L -12 52 Q 0 57 12 52 L 3.4 27 Z" fill="url(#${p}-beam${ben})" filter="url(#${p}-soft${ben})"/>
                <ellipse data-beam cx="0" cy="49" rx="11" ry="7" fill="url(#${p}-spot${ben})" filter="url(#${p}-soft${ben})"/><circle data-tip cx="0" cy="49" r="0.6" fill="none"/><circle data-lens cx="0" cy="27" r="0.6" fill="none"/>
                <rect x="-3" y="2" width="6" height="22" rx="2.5" fill="#3d7fd0" stroke="#24415f" stroke-width="1.1"/><rect x="-3.6" y="21" width="7.2" height="6" rx="1.5" fill="#d9dde3" stroke="#24415f" stroke-width="1"/>
                <ellipse cx="0" cy="27.4" rx="3.4" ry="1.6" fill="#fffbe0"/></g>
              <!-- ĐÈN PIN (\`shine\`): thân đen, đầu loe, luồng sáng dài. -->
              <g data-gadget="5"><path data-beam d="M -6 31 L -40 150 Q 0 166 40 150 L 6 31 Z" fill="url(#${p}-beam${ben})" filter="url(#${p}-soft${ben})"/>
                <ellipse data-beam cx="0" cy="148" rx="30" ry="14" fill="url(#${p}-spot${ben})" filter="url(#${p}-soft${ben})" opacity=".7"/><circle data-tip cx="0" cy="148" r="0.6" fill="none"/><circle data-lens cx="0" cy="31" r="0.6" fill="none"/>
                <rect x="-4.6" y="-2" width="9.2" height="25" rx="3" fill="#2f3440" stroke="#15181e" stroke-width="1.1"/><rect x="-1.6" y="6" width="3.2" height="5" rx="1" fill="#e8553f"/>
                <path d="M -4.6 22 L -7.4 31 H 7.4 L 4.6 22 Z" fill="#555c69" stroke="#15181e" stroke-width="1.1"/><ellipse cx="0" cy="31" rx="7" ry="2.4" fill="#fffbe0"/></g>
              <g data-gadget="2" transform="translate(0 16)"><path d="M -8 -2.6 H 8 M -8 2.6 H 8" stroke="#a5784a" stroke-width="1"/><rect x="-8" y="-2.8" width="16" height="5.6" fill="#ecc893"/>
                <circle cx="-9" cy="-2.6" r="3.2" fill="#ecc893" stroke="#a5784a" stroke-width="1"/><circle cx="-9" cy="2.6" r="3.2" fill="#ecc893" stroke="#a5784a" stroke-width="1"/>
                <circle cx="9" cy="-2.6" r="3.2" fill="#ecc893" stroke="#a5784a" stroke-width="1"/><circle cx="9" cy="2.6" r="3.2" fill="#ecc893" stroke="#a5784a" stroke-width="1"/>
                <rect x="-8" y="-1.6" width="16" height="3.2" fill="#ecc893"/></g>
              <g data-gadget="3" transform="translate(0 19) rotate(30) scale(1.7)"><rect x="-6.5" y="-3.2" width="13" height="6.4" rx="3.2" fill="#ffffff" stroke="#4a5562" stroke-width="1"/>
                <rect x="0" y="-3.2" width="6.5" height="6.4" rx="3.2" fill="#e8553f" stroke="#4a5562" stroke-width="1"/></g>
              <g data-gadget="4"><rect x="-3" y="2" width="6" height="18" rx="3" fill="#a0683a" stroke="#6b4223" stroke-width="1"/>
                <rect x="-9" y="19" width="18" height="9" rx="3" fill="#c98a52" stroke="#6b4223" stroke-width="1"/>
                <path d="M -7 28 v 5 M -3.5 28 v 5 M 0 28 v 5 M 3.5 28 v 5 M 7 28 v 5" stroke="#4a3a2c" stroke-width="1.4" stroke-linecap="round"/></g>
              <!-- NHIỆT KẾ ĐIỆN TỬ (\`takeTemp\`, đợt 35): thân trắng dẹt, ô số xanh, nút xanh, đầu đo bạc thon dài chĩa ra như đèn soi. -->
              <g data-gadget="6"><rect x="-4.2" y="-4" width="8.4" height="26" rx="3.6" fill="#f4f7fa" stroke="#3d4b58" stroke-width="1.1"/>
                <rect x="-2.9" y="0" width="5.8" height="9" rx="1" fill="#1d2b33"/><path d="M -1.6 2.4 h 3.2 M -1.6 4.6 h 3.2 M -1.6 6.8 h 2" stroke="#7dffb0" stroke-width="1"/>
                <circle cx="0" cy="14" r="2" fill="#2f9e8f"/><path d="M -2 22 L -1 36 Q 0 38.5 1 36 L 2 22 Z" fill="#c9d1d9" stroke="#3d4b58" stroke-width="1"/></g>
              <!-- VIÊN THUỐC TO (\`givePill\`, đợt 35): trắng, viền đậm, kẹp giữa ngón cái và ngón trỏ ở đầu bàn tay — đủ to để thấy ở góc trung. -->
              <g data-gadget="7" transform="translate(0 24) rotate(90)"><rect data-pill x="-8" y="-4.5" width="16" height="9" rx="4.5" fill="#ffffff" stroke="#1f2a33" stroke-width="1.8"/>
                <path d="M -4.5 -1.5 H -1" stroke="#c9d1d9" stroke-width="1.5" stroke-linecap="round"/></g>
              <!-- CUỘN BĂNG (\`bandage\`, đợt 35): cuộn băng thú y xanh nhạt như băng trên chân con vật, một dải thả ra. -->
              <g data-gadget="8"><path d="M 0 16 q 6 8 2 16" stroke="#7cc4e6" stroke-width="4.5" fill="none" stroke-linecap="round"/>
                <rect x="-8" y="8" width="16" height="13" rx="4" fill="#7cc4e6" stroke="#3f86a8" stroke-width="1.2"/><path d="M -8 12.5 h 16 M -8 16.5 h 16" stroke="#ffffff" stroke-width="1.2" opacity=".8"/></g>
              <!-- LOA CHỐNG LIẾM cầm ở mép (\`putCone\`, đợt 35): cùng vành trong mờ như loa trên đầu con vật, tâm cách lòng bàn tay CONE_GRIP. -->
              <g data-gadget="9"><ellipse cx="0" cy="${10 + CONE_GRIP}" rx="${CONE_GRIP}" ry="${CONE_GRIP * 0.9}" fill="#e6f3fa" fill-opacity=".72" stroke="#8fb8cf" stroke-width="2.4"/>
                <ellipse cx="0" cy="${10 + CONE_GRIP}" rx="${CONE_GRIP * 0.68}" ry="${CONE_GRIP * 0.62}" fill="none" stroke="#8fb8cf" stroke-width="1.3" opacity=".6"/>
                <path d="M ${-CONE_GRIP * 0.9} ${10 + CONE_GRIP * 0.6} Q ${-CONE_GRIP * 0.7} ${10 + CONE_GRIP * 0.1} ${-CONE_GRIP * 0.3} ${10 + CONE_GRIP * 0.05}" stroke="#ffffff" stroke-width="2.2" fill="none" stroke-linecap="round" opacity=".8"/></g>
              <!-- ĐỢT 38 A. KÌM CẮT MÓNG (\`clipNails\`): hai cán cam, đầu kìm thép ở đầu ngón; má trên (\`data-snip\`) xoay quanh chốt, khép theo \`snip\`. -->
              <g data-gadget="10"><path d="M -1.5 21 L -8.5 -2" stroke="#d9472f" stroke-width="5" stroke-linecap="round"/>
                <path d="M -1.2 20 Q -6 29 -1.6 41 L 1.6 40 Q -1 30 1 21 Z" fill="#c9d1d9" stroke="#2f3a45" stroke-width="1.2" stroke-linejoin="round"/>
                <g data-snip="1"><path d="M 1.5 21 L 8.5 -2" stroke="#e8553f" stroke-width="5" stroke-linecap="round"/>
                  <path d="M 1.2 20 Q 6 29 1.6 41 L -1.6 40 Q 1 30 -1 21 Z" fill="#e3e8ec" stroke="#2f3a45" stroke-width="1.2" stroke-linejoin="round"/></g>
                <circle cx="0" cy="21" r="2.4" fill="#8a929e" stroke="#2f3a45" stroke-width="1"/></g>
              <!-- LỌ NHỎ MẮT (\`eyeDrops\`): lọ trắng nhãn xanh, vòi nhỏ chúc theo hướng bàn tay; GIỌT THUỐC (\`data-drop\`) rơi từ đầu vòi theo \`drop\`. -->
              <g data-gadget="11"><rect x="-7" y="-7" width="14" height="22" rx="3.5" fill="#f7fafc" stroke="#2f3a45" stroke-width="1.3"/>
                <rect x="-7" y="-1" width="14" height="9" fill="#2f9e8f"/><path d="M -4 2.5 h 8 M -4 5 h 5" stroke="#ffffff" stroke-width="1.2"/>
                <path d="M -5 15 L -1.8 28 Q 0 30.5 1.8 28 L 5 15 Z" fill="#ffffff" stroke="#2f3a45" stroke-width="1.3" stroke-linejoin="round"/>
                <path data-drop="1" d="M 0 -5.5 Q 5 1.5 0 5 Q -5 1.5 0 -5.5 Z" fill="#4fb3f0" stroke="#17588a" stroke-width="1.3" style="display:none"/></g>
              <!-- BÔNG LAU TAI (\`cleanEars\`): miếng bông tròn trắng kẹp ở đầu ngón. -->
              <g data-gadget="12"><circle cx="0" cy="25" r="8.5" fill="#ffffff" stroke="#b8c2cc" stroke-width="1.6"/>
                <path d="M -5 22 q 3 -3 6 0 q 3 3 5 0 M -6 27 q 3 -3 6 0 q 3 3 5 0" stroke="#d6dde4" stroke-width="1.3" fill="none" stroke-linecap="round"/></g>
              <!-- MÁY QUÉT CHIP (\`scanChip\`): cán xám trong nắm tay, đầu đọc tròn xanh có màn hình; vạch "bíp" (\`data-beep\`) bật khi đọc được. -->
              <g data-gadget="13"><rect x="-4.5" y="-6" width="9" height="24" rx="3" fill="#3b414b" stroke="#1d2128" stroke-width="1.1"/>
                <rect x="-12" y="17" width="24" height="26" rx="10" fill="#2f7fd0" stroke="#173f66" stroke-width="1.4"/>
                <rect x="-7.5" y="21" width="15" height="9" rx="2" fill="#16232b"/><path d="M -5 25.5 h 10" stroke="#7dffb0" stroke-width="1.6"/>
                <circle cx="0" cy="36" r="3.4" fill="#e8f4ff" stroke="#173f66" stroke-width="1"/>
                <g data-beep="1" style="display:none" stroke="#38c172" stroke-width="2.4" fill="none" stroke-linecap="round"><path d="M 15 22 q 5 8 0 16 M 20 18 q 8 12 0 24"/><path d="M -15 22 q -5 8 0 16 M -20 18 q -8 12 0 24"/></g></g>
            </g></g>
        </g>
      </g>`;
  }
  #chan(ben) {
    const p = this.id, V = this.#V();
    return `
      <g id="${p}-chan${ben}"${V}>
        <g id="${p}-duiHinh${ben}">
          <rect x="-13" y="-6" width="26" height="${DAI.dui + 8}" rx="12" fill="${this.mau.quan}"/>
        </g>
        <g id="${p}-ong${ben}">
          <g id="${p}-ongHinh${ben}">
            <circle cx="0" cy="0" r="11" fill="${this.mau.quan}"/>
            <rect x="-11" y="-2" width="22" height="${DAI.ong + 2}" rx="10" fill="${this.mau.quan}"/>
          </g>
          <g id="${p}-banChanG${ben}">
          ${this.nv.giay(p, ben, this.mau, DAI.ong)}
          <!-- Vạch đế nằm CHUNG nhóm với giày nghiêng: để rời thì nó không xoay, không lật, không ẩn theo giày — nhìn thẳng vẫn hiện một vạch ngang qua mũi giày. -->
          <g id="${p}-banNg${ben}"><path d="M -10 ${DAI.ong - 3} Q -13 ${DAI.ong + 6} -6 ${DAI.ong + 10} L 18 ${DAI.ong + 10} Q 27 ${DAI.ong + 10} 26 ${DAI.ong + 5} Q 25 ${DAI.ong + 1} 15 ${DAI.ong - 1} L 5 ${DAI.ong - 4} Q -3 ${DAI.ong - 7} -10 ${DAI.ong - 3} Z" fill="${this.mau.giay}"/>
          <path d="M -8 ${DAI.ong + 5} L 18 ${DAI.ong + 5}" stroke="#2c3442" stroke-width="1.2" opacity=".6" data-de="1"/></g>
          </g>
        </g>
      </g>`;
  }
  static #lanBanChan(dui, ong) {
    const k = clamp(ong / 40, 0, 1);
    return (1 - k) * (Math.max(0, dui) * 1.4 - Math.max(0, -dui) * 0.45) + k * (dui + ong + 12);
  }
  #backSkullColor() {
    const hasHat = String(this.nv.mu(this.id, this.mau, this.nv) || '').trim() !== '';
    return (hasHat && this.mau[this.nv.mauSoSau]) || this.mau.toc;
  }
  #V() { return this.mau.vien ? ` filter="url(#${this.id}-vien)"` : ''; }
  #Vda() { return ''; }
  #Vtay() { return this.nv.tayDai ? this.#V() : this.#Vda(); }
  #armBody(ben) {
    const p = this.id;
    if (!this.#Vtay()) return this.#canhTay(ben);
    return `<use href="#${p}-arm${ben}" filter="url(#${p}-vienTay)" mask="url(#${p}-capMask${ben})"/><g id="${p}-arm${ben}">${this.#canhTay(ben)}</g>`;
  }
  #dungSVG() {
    const p = this.id, V = this.#V();
    return `
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${KHUNG.w} ${KHUNG.h}" width="100%" height="100%" style="display:block;overflow:visible">
  <defs>
    ${this.mau.vien ? `<filter id="${p}-vien" x="-30%" y="-30%" width="160%" height="160%">
    <feMorphology in="SourceAlpha" operator="dilate" radius="${this.nv.vienRong}" result="d"/>
    <feFlood flood-color="${this.mau.vien}" result="c"/><feComposite in="c" in2="d" operator="in" result="o"/>
    <feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>` : ''}
    ${this.#Vtay() ? `<filter id="${p}-vienTay" x="-30%" y="-30%" width="160%" height="160%">
    <feMorphology in="SourceAlpha" operator="dilate" radius="${this.nv.vienRong}" result="d"/>
    <feFlood flood-color="${this.mau.vien}" result="c"/><feComposite in="c" in2="d" operator="in"/></filter>
    <radialGradient id="${p}-capGrad"><stop offset="0" stop-color="#000"/><stop offset="${CAP_SOLID}" stop-color="#000"/><stop offset="1" stop-color="#fff"/></radialGradient>
    <clipPath id="${p}-thanCat" clipPathUnits="userSpaceOnUse"><use href="#${p}-ao"/><use href="#${p}-vaiL"/><use href="#${p}-vaiR"/></clipPath>
    ${['L', 'R'].map((ben) => `<mask id="${p}-capMask${ben}" maskUnits="userSpaceOnUse" x="-400" y="-500" width="800" height="1000">
      <rect x="-400" y="-500" width="800" height="1000" fill="#fff"/>
      <g id="${p}-capInv${ben}"><circle id="${p}-cap${ben}" r="0" fill="url(#${p}-capGrad)" clip-path="url(#${p}-thanCat)"/></g></mask>`).join('')}` : ''}
    <clipPath id="${p}-momClip"><path id="${p}-momClipP"/></clipPath>
    <style>${['L', 'R'].map((b) => `.${p}-glove${b} #${p}-tay${b} [fill="${this.mau.da}"], .${p}-glove${b} #${p}-item${b} [data-grip] [fill="${this.mau.da}"]`).join(', ')} { fill: ${GLOVE}; }</style>
    <clipPath id="${p}-vaiCat"><rect id="${p}-vaiCatL" x="-70" y="-150" width="52" height="80"/><rect id="${p}-vaiCatR" x="18" y="-150" width="52" height="80"/></clipPath>
    <clipPath id="${p}-phuKienClip" clipPathUnits="userSpaceOnUse"><rect id="${p}-phuKienRect" x="-400" y="-500" width="800" height="1000"/></clipPath>
    <mask id="${p}-xaMask" maskUnits="userSpaceOnUse" x="-400" y="-500" width="800" height="1000">
      <rect x="-400" y="-500" width="800" height="1000" fill="#fff"/>
      <g id="${p}-xaMaskG" style="filter:brightness(0)"><use href="#${p}-ao"/><use href="#${p}-vaiL"/><use href="#${p}-vaiR"/></g>
    </mask>
    <clipPath id="${p}-lowHairClip"><rect id="${p}-lowHairClipR" x="-200" width="400" height="300"/></clipPath>
    <clipPath id="${p}-matClip"><path id="${p}-matClipP" d="${this.nv.dau(this.mau, this.nv)}"/></clipPath>
  </defs>
  <!-- VÒNG LOA CHỐNG LIẾM đang cầm (\`putCone\`, đợt 35 lượt hai): ở GỐC SVG, SAU người (hai bàn tay vẽ trên mép vòng), đặt theo \`ringX/ringY\` (khung của \`#aimOf\`) và cỡ \`ringR\` —
       vòng luôn đúng chỗ, hai bàn tay đặt lên mép nó. -->
  <g id="${p}-ring" style="display:none"><ellipse rx="40" ry="36" fill="#e6f3fa" fill-opacity=".72" stroke="#8fb8cf" stroke-width="3"/>
    <ellipse rx="28" ry="25" fill="none" stroke="#8fb8cf" stroke-width="1.6" opacity=".6"/>
    <path d="M -36 14 Q -32 -14 -12 -30" stroke="#ffffff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/></g>
  <g id="${p}-goc">
    <ellipse id="${p}-bong" cx="200" cy="428" rx="62" ry="8" fill="#000" opacity=".28"/>
    <g id="${p}-sauChan"></g>
    <g id="${p}-chanG" transform="translate(${HONG.x} ${HONG.y})">
      <g id="${p}-hongL" transform="translate(-14 0)">${this.#chan('L')}</g>
      <g id="${p}-hongR" transform="translate(14 0)">${this.#chan('R')}</g>
      ${this.nv.skirt ? `<path id="${p}-skirt" fill="${this.mau.skirt || this.mau.ao}" stroke-linejoin="round"${V}/>` : ''}
    </g>
    <g id="${p}-than">
      <g id="${p}-sau"><g id="${p}-batL">${this.#armBody('L')}</g></g>
      <g${V}>
      <path id="${p}-ao" d="${this.nv.ao(this.mau)}" fill="${this.mau.ao}"/>
      <path id="${p}-vaiL" d="${veDemVai(this.nv, 'L', 0)}" fill="${this.mau.ao}" transform="translate(${-CHOT_VAI.x} ${CHOT_VAI.y})"/>
      <path id="${p}-vaiR" d="${veDemVai(this.nv, 'R', 0)}" fill="${this.mau.ao}" transform="translate(${CHOT_VAI.x} ${CHOT_VAI.y})"/>
      <path id="${p}-mayVaiL" d="${veDuongMayVai(this.nv, 'L', 0)}" fill="none" stroke="${chinhSang(this.mau.ao, -0.45)}" stroke-width="1.5" stroke-linecap="round" opacity=".85" transform="translate(${-CHOT_VAI.x} ${CHOT_VAI.y})"/>
      <path id="${p}-mayVaiR" d="${veDuongMayVai(this.nv, 'R', 0)}" fill="none" stroke="${chinhSang(this.mau.ao, -0.45)}" stroke-width="1.5" stroke-linecap="round" opacity=".85" transform="translate(${CHOT_VAI.x} ${CHOT_VAI.y})"/>
      <path id="${p}-suon" d="${this.nv.suon}" fill="${this.mau.aoToi}" opacity="${this.nv.damSuon}"/>
      </g>
      <g id="${p}-phuKienCat" clip-path="url(#${p}-phuKienClip)">${this.nv.phuKien(p, this.mau, this.nv)}</g>
      <g id="${p}-tren">
        <g id="${p}-co"${this.#Vda()}>
        <path id="${p}-coDa" d="M -13 -130 L 13 -130 L 13.5 -106 Q 15 -100 20 -96 L -20 -96 Q -15 -100 -13.5 -106 Z" fill="${this.mau.da}"/>
        <path d="M -13 -130 L 13 -130 L 13 -118 Q 0 -113 -13 -118 Z" fill="${this.mau.daToi}" opacity=".55"/>
        </g>
        <g id="${p}-coAo">${this.nv.coAo(p, this.mau)}</g>
        <g id="${p}-dau"${V}>
          <g transform="translate(0 -62)">
            <g id="${p}-veTay">
            <g id="${p}-tocLung"><ellipse id="${p}-tocLungE" fill="${this.nv.backHair === 'full' ? this.#backSkullColor() : this.mau.da}"/>
              ${this.nv.backHair === 'low' ? `<g clip-path="url(#${p}-lowHairClip)"><ellipse id="${p}-tocLungLow" fill="${this.mau.toc}"/></g>` : ''}</g>
            <path id="${p}-khuon" d="${this.nv.dau(this.mau, this.nv)}" fill="${this.mau.da}"/>
            <g id="${p}-tocG">${this.nv.toc(p, this.mau)}
            </g>
            <g clip-path="url(#${p}-matClip)"><g id="${p}-tocGay" fill="${this.mau.toc}"><path id="${p}-tocGayP"/></g></g>
            <g id="${p}-taiL"><ellipse rx="7" ry="9" fill="${this.mau.da}"/>
              <path id="${p}-taiNetL" d="M 1.8 -4.5 Q -3.2 -1 0.8 4.5" stroke="${this.mau.daToi}" stroke-width="1.6" stroke-linecap="round" fill="none" opacity="0"/></g>
            <g id="${p}-taiR"><ellipse rx="7" ry="9" fill="${this.mau.da}"/>
              <path id="${p}-taiNetR" d="M -1.8 -4.5 Q 3.2 -1 -0.8 4.5" stroke="${this.mau.daToi}" stroke-width="1.6" stroke-linecap="round" fill="none" opacity="0"/></g>
            <g id="${p}-muG">${this.nv.mu(p, this.mau, this.nv)}${this.#veMuMo(p)}</g>
            <g clip-path="url(#${p}-matClip)"><g id="${p}-ma">
            <ellipse id="${p}-maL" cy="${this.nv.maY}" ry="${this.nv.maRong * 0.62}" fill="${this.mau.ma}" opacity=".55"/>
            <ellipse id="${p}-maR" cy="${this.nv.maY}" ry="${this.nv.maRong * 0.62}" fill="${this.mau.ma}" opacity=".55"/>
            </g></g>
            </g>
            <g id="${p}-net">
            ${this.nv.mat(p, 'L', this.mau)}
            ${this.nv.mat(p, 'R', this.mau)}
            <!-- NƯỚC MẮT (biểu cảm khóc): một dòng dưới mỗi mắt và một giọt chảy xuống má theo \`khocY\`. -->
            <g id="${p}-nuocMat" opacity="0">${['L', 'R'].map((b) => { const x = (b === 'L' ? -1 : 1) * this.nv.matX; return `
              <path d="M ${x - 4} ${this.nv.matY + 9} Q ${x} ${this.nv.matY + 12} ${x + 4} ${this.nv.matY + 9}" stroke="#8fd0f0" stroke-width="3" fill="none" stroke-linecap="round"/>
              <path class="giot" d="M ${x} ${this.nv.matY + 12} q -4 6 0 9 q 4 -3 0 -9 z" fill="#8fd0f0" stroke="#5aa9d6" stroke-width=".8"/>`; }).join('')}</g>
            <!-- GIỌT MỒ HÔI ở thái dương (ngượng, bối rối). -->
            <path id="${p}-moHoi" d="M ${this.nv.matX + 22} -40 q -9 13 0 19 q 9 -6 0 -19 z" fill="#bfe6f7" stroke="#5aa9d6" stroke-width="1.4" opacity="0"/>
            <path id="${p}-mayL" d="${veChanMay(this.nv.may, 'L')}" fill="${this.mau.may}"/>
            <path id="${p}-mayR" d="${veChanMay(this.nv.may, 'R')}" fill="${this.mau.may}"/>
            <g id="${p}-mui">${this.nv.mui(this.mau)}</g>
            <g id="${p}-netThem">${this.nv.net(p, this.mau)}</g>
            <g id="${p}-beard">${this.nv.beard(p, this.mau, this.nv)}</g>
            <g id="${p}-momG">
              <path id="${p}-mieng" fill="${this.mau.miengToi}" stroke="${this.mau.mieng}" stroke-linejoin="round" stroke-linecap="round"/>
              <g clip-path="url(#${p}-momClip)">
                <path id="${p}-luoi" fill="${this.mau.luoi}" opacity="0"/>
                    <path id="${p}-rang" fill="${this.mau.rang}" opacity="0"/>
              </g>
              <path id="${p}-moiTren" fill="none" stroke="${this.mau.mieng}" stroke-linecap="round"/>
            </g>
            ${this.#veKhauTrang(p)}
            </g>
          </g>
        </g>
        <!-- xaCang SAU xaTruoc: bàn tay bưng đồ (ở xaCang) phải nằm trên phần cẳng tay ló ra ngoài mép áo của chính nó. -->
        <g id="${p}-xaTruoc" mask="url(#${p}-xaMask)"></g>
        <g id="${p}-xaCang"${this.#Vtay()}></g>
        <!-- Ngăn BẾ THÚ: sau đầu và sau các lớp tay xa, trước tay gần — tay gần ôm đè lên con vật, tay xa nằm sau nó. -->
        <g id="${p}-om"></g>
        <g id="${p}-batR">${this.#armBody('R')}</g>
        <g id="${p}-phuKienTren" clip-path="url(#${p}-vaiCat)">${this.nv.phuKienTren(p, this.mau, this.nv)}</g>
      </g>
    </g>
  </g>
  <!-- DÂY DẮT (leash): ở GỐC SVG, ngoài mọi phép biến đổi — hai đầu dây đo trên màn hình rồi đổi về hệ này. -->
  <path id="${p}-leash" fill="none" stroke="#c0392b" stroke-width="3.2" stroke-linecap="round" style="display:none"/>
  <!-- DÂY KÉO CO (đợt 40 A, \`pullToy\`): như dây dắt — ở gốc SVG, đầu tay và đầu mõm đo trên màn hình; hai nét: sợi nâu, sợi be bện lên trên. -->
  <g id="${p}-rope" style="display:none"><path data-rope="base" fill="none" stroke="#7a4a1c" stroke-linecap="round"/><path data-rope="top" fill="none" stroke="#e0a85a" stroke-linecap="round"/>
    <path data-rope="twist" fill="none" stroke="#8a5a22" stroke-linecap="round"/><circle data-rope="knot" r="4" fill="#d6453d" stroke="#7a2520" stroke-width="1.200"/></g>
  <g id="${p}-note" style="display:none">
    <path d="M -86 -46 H 86 Q 96 -46 96 -36 V 6 Q 96 16 86 16 H 10 L 0 28 L -10 16 H -86 Q -96 16 -96 6 V -36 Q -96 -46 -86 -46 Z" fill="#ffffff" stroke="#c8d3da" stroke-width="1.6"/>
    <rect x="-86" y="-38" width="22" height="22" rx="6" fill="#2f9e8f"/><path d="M -75 -33 q -6 1 -6 8 v 4 h 12 v -4 q 0 -7 -6 -8 z M -77 -19 h 4" stroke="#ffffff" stroke-width="1.8" fill="none" stroke-linecap="round"/>
    <text data-note="1" x="-56" y="-27" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#16303a" data-layout-ignore=""></text>
    <text data-note="2" x="-56" y="-10" font-family="Arial, sans-serif" font-size="13" fill="#3b5560" data-layout-ignore=""></text>
  </g>
  <!-- THẺ SỐ ĐO (đợt 35): màn hình số lớn bật lên trên cân (\`weigh\`) hay trên nhiệt kế (\`takeTemp\`), đuôi chỉ xuống chỗ đo. -->
  <g id="${p}-readout" style="display:none">
    <path d="M -58 -50 H 58 Q 66 -50 66 -42 V -12 Q 66 -4 58 -4 H 9 L 0 8 L -9 -4 H -58 Q -66 -4 -66 -12 V -42 Q -66 -50 -58 -50 Z" fill="#ffffff" stroke="#9fb0bc" stroke-width="1.6"/>
    <rect x="-58" y="-44" width="116" height="34" rx="5" fill="#16232b"/>
    <text data-readout="1" x="0" y="-19" font-family="Arial, sans-serif" font-size="23" font-weight="700" fill="#7dffb0" text-anchor="middle" data-layout-ignore=""></text>
  </g>
  <!-- …và bản vẽ TRƯỚC người (\`ringFront\`): lúc giơ vòng lên trước bụng — sau thân thì khuất; mờ hơn cho thấy hai bàn tay qua nó. -->
  <g id="${p}-ringFront" style="display:none"><ellipse rx="40" ry="36" fill="#e6f3fa" fill-opacity=".38" stroke="#8fb8cf" stroke-width="3"/>
    <ellipse rx="28" ry="25" fill="none" stroke="#8fb8cf" stroke-width="1.6" opacity=".6"/>
    <path d="M -36 14 Q -32 -14 -12 -30" stroke="#ffffff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/></g>
  <!-- ĐỢT 39 C: TẤM BẢNG CHỮ (\`holdSign\`) — ở GỐC SVG, trên thân, đầu và cánh tay (cánh tay không vắt ngang chữ); hai bàn tay vẽ lại
       trên nó (\`use\`), đúng chỗ, đúng hình — nắm hai mép bảng. -->
  <g id="${p}-signRef"></g>
  <g id="${p}-sign" style="display:none"><g data-sign-card=""></g><use data-sign-hand="L" href="#${p}-tayL"/><use data-sign-hand="R" href="#${p}-tayR"/></g>
  <!-- ĐỢT 39 C: CHỚP SÁNG ở điện thoại lúc chụp ảnh tự sướng (\`takeSelfie\`). -->
  <g id="${p}-flash" style="display:none"><circle r="30" fill="#ffffff" opacity=".55"/><circle r="15" fill="#ffffff"/>
    <path d="M 0 -46 L 5 -10 L 46 0 L 5 10 L 0 46 L -5 10 L -46 0 L -5 -10 Z" fill="#fffbe0"/></g>
  <g id="${p}-ball" style="display:none"><circle r="11" fill="#d6e84a" stroke="#7d8a1c" stroke-width="1.5"/>
    <path d="M -10 -3 Q 0 5 10 -3 M -10 4 Q 0 -4 10 4" stroke="#ffffff" stroke-width="1.8" fill="none" opacity=".9"/></g>
</svg>`;
  }
  #layPhanTu() {
    const q = (n) => this.svg.querySelector('#' + this.id + '-' + n);
    this.el = {
      goc: q('goc'), bong: q('bong'), chanG: q('chanG'), than: q('than'), ao: q('ao'), tren: q('tren'), sau: q('sau'), sauChan: q('sauChan'), xaTruoc: q('xaTruoc'), xaCang: q('xaCang'), canhL: q('canhL'), canhR: q('canhR'), xaMaskG: q('xaMaskG'), phuKienRect: q('phuKienRect'), dau: q('dau'),
      hongL: q('hongL'), hongR: q('hongR'), tocG: q('tocG'), tocSau: q('tocSau'), tocTruoc: q('tocTruoc'), tocBui: q('tocBui'), coAo: q('coAo'), muG: q('muG'), co: q('co'), coDa: q('coDa'), phuKienTren: q('phuKienTren'), vaiCatL: q('vaiCatL'), vaiCatR: q('vaiCatR'),
      tocLungE: q('tocLungE'), tocLungLow: q('tocLungLow'), lowHairClipR: q('lowHairClipR'), tocGay: q('tocGay'), tocGayP: q('tocGayP'), taiNetL: q('taiNetL'), taiNetR: q('taiNetR'), matClipP: q('matClipP'), phuKien: q('phuKien'), suon: q('suon'), banL: q('banL'), banR: q('banR'), banNgL: q('banNgL'), banNgR: q('banNgR'), net: q('net'), ma: q('ma'), maL: q('maL'), maR: q('maR'), taiL: q('taiL'), taiR: q('taiR'),
      chanL: q('chanL'), chanR: q('chanR'), ongL: q('ongL'), ongR: q('ongR'), skirt: q('skirt'), itemL: q('itemL'), itemR: q('itemR'), toolL: q('toolL'), toolR: q('toolR'), gadgetL: q('gadgetL'), gadgetR: q('gadgetR'), leash: q('leash'), rope: q('rope'), ball: q('ball'), ring: q('ring'), ringFront: q('ringFront'), note: q('note'), readout: q('readout'), watchL: q('watchL'), watchR: q('watchR'), om: q('om'),
      batL: q('batL'), batR: q('batR'), cangL: q('cangL'), cangR: q('cangR'),
      vaiL: q('vaiL'), vaiR: q('vaiR'), capL: q('capL'), capR: q('capR'), capInvL: q('capInvL'), capInvR: q('capInvR'), mayVaiL: q('mayVaiL'), mayVaiR: q('mayVaiR'),
      tayAoL: q('tayAoL'), tayAoR: q('tayAoR'), gauTayAoL: q('gauTayAoL'), gauTayAoR: q('gauTayAoR'),
      canhHinhL: q('canhHinhL'), canhHinhR: q('canhHinhR'), cangHinhL: q('cangHinhL'), cangHinhR: q('cangHinhR'),
      coTayL: q('coTayL'), coTayR: q('coTayR'),
      duiHinhL: q('duiHinhL'), duiHinhR: q('duiHinhR'), ongHinhL: q('ongHinhL'), ongHinhR: q('ongHinhR'),
      banChanGL: q('banChanGL'), banChanGR: q('banChanGR'),
      matL: q('matL'), matR: q('matR'), nguoiL: q('nguoiL'), nguoiR: q('nguoiR'),
      mayL: q('mayL'), mayR: q('mayR'), mieng: q('mieng'), rang: q('rang'),
      khuon: q('khuon'), mui: q('mui'), netThem: q('netThem'),
      momG: q('momG'), khauTrang: q('khauTrang'), muMo: q('muMo'), momClipP: q('momClipP'), luoi: q('luoi'),
      moiTren: q('moiTren'), nuocMat: q('nuocMat'), moHoi: q('moHoi'),
      tayG: { L: q('tayL'), R: q('tayR') },
      tay: {
        L: Object.fromEntries([...q('tayL').children].map((g) => [g.dataset.tay, g])),
        R: Object.fromEntries([...q('tayR').children].map((g) => [g.dataset.tay, g])),
      },
    };
    if (this.el.tocSau) this.el.tocSau.style.display = 'none';   // slot kiểu cũ: rig tự sinh tóc sau đầu
    this.markEl = attachMark(this.el.dau, [70, -128], 1.35);
    this.shadeEl = attachShade(this.svg, this.el.goc);      // đổ bóng trên thân theo hướng sáng (shading.js; bối cảnh 3D đặt)
  }
  apDung() {
    const s = this.s, e = this.el;
    const doiChan = this.hangChan();
    const seatDrop = this.#lowered();
    e.goc.setAttribute('transform', `translate(${s.x} ${s.y + seatDrop + DOI_Y + doiChan}) translate(200 428) scale(${s.co}) translate(-200 -428)`);
    e.goc.setAttribute('opacity', s.mo);
    const nhac = clamp(-s.y / 40, 0, 1);
    e.bong.setAttribute('transform', `translate(200 ${428 - doiChan - seatDrop / (s.co || 1)}) scale(${1 - nhac * 0.25} 1) translate(-200 -428)`);   // trừ seatDrop: bóng nằm lại dưới bàn chân
    e.bong.setAttribute('opacity', 0.28 - nhac * 0.12);
    const h = s.huong, ah = Math.abs(h);
    const { daiDui, daiOng, dayChan, cachChan, coBanChan } = this.nv;
    const turnDetail = Math.sin(Math.PI * Math.min(1, ah) * 0.9), legShift = Math.sign(h) * turnDetail * 3;
    e.hongL.setAttribute('transform', `translate(${-cachChan * (1 - ah * 0.7) - ah * 3 + legShift} 0)`);
    e.hongR.setAttribute('transform', `translate(${cachChan * (1 - ah * 0.7) + ah * 3 + legShift} 0)`);
    for (const ben of ['L', 'R']) {
      e['duiHinh' + ben].setAttribute('transform', `scale(${dayChan} ${daiDui})`);
      e['ongHinh' + ben].setAttribute('transform', `scale(${dayChan} ${daiOng})`);
      e['banChanG' + ben].setAttribute('transform',
        `translate(0 ${DAI.ong * daiOng}) scale(${coBanChan}) translate(0 ${-DAI.ong})`);
    }
    const dauH = Math.sign(h || 1);
    const ride = clamp(s.ride || 0, 0, 1);
    const legDui = (ben) => s['dui' + ben] - dauH * ride * (ben === (h >= 0 ? 'L' : 'R') ? RIDE_THIGH : RIDE_THIGH - 6);
    const legOng = (ben) => s['ong' + ben] + dauH * ride * RIDE_KNEE;
    const goc = (dui, ong) => ah * dauH * (RigSVG.#lanBanChan(dauH * dui, dauH * ong) - dauH * (dui + ong));
    for (const ben of ['L', 'R']) {
      const dui = legDui(ben), ong = legOng(ben);
      e['ban' + ben].setAttribute('opacity', 1 - ah);
      e['banNg' + ben].setAttribute('opacity', ah);
      const tf = `rotate(${goc(dui, ong)} 0 ${DAI.ong}) scale(${h < 0 ? -1 : 1} 1)`;
      e['ban' + ben].setAttribute('transform', tf);
      e['banNg' + ben].setAttribute('transform', tf);
    }
    const xa = ah > 0.1 ? (h > 0 ? 'R' : 'L') : null;
    const restFar = xa ? this.#restArm(xa) : [0, 0];
    const atRest = xa && !(this.holds[xa] && s['item' + xa] > 0.5) && ah < 0.8 ? clamp(2 - Math.max(Math.abs(s['bat' + xa] - restFar[0]), Math.abs(s['cang' + xa] - restFar[1])) / 10, 0, 1) : 0;
    const fold = restFar[1] <= -45 && Math.abs(s['aim' + xa]) < 0.9 ? atRest : 0;
    const clasp = fold >= 0.5 ? xa : null;
    const carryFront = xa && !clasp && this.holds[xa] && s['item' + xa] > 0.5 && ah < 0.8 && s['phone' + xa] < 0.5
      && !(Math.abs(s['aim' + xa]) >= 0.5 && s['cang' + xa] > -30) ? xa : null;
    const front = clasp || carryFront;
    for (const ben of ['L', 'R']) {
      const acting = ben === xa && Math.abs(s['aim' + ben]) >= 0.9 && s['cang' + ben] <= -30 && !(this.holds[ben] && s['item' + ben] > 0.5);
      e['canhHinh' + ben].style.visibility = acting && ah >= 0.175 ? 'hidden' : '';
      const fore = e['cang' + ben], home = ben === clasp ? e.xaCang : e['canh' + ben];
      if (fore.parentNode !== home) home.appendChild(fore);
      const wrist = e['coTay' + ben], wristHome = ben === carryFront ? e.xaCang : fore;
      if (wrist.parentNode !== wristHome) wristHome.appendChild(wrist);
    }
    e.xaCang.style.opacity = clasp && fold < 1 ? ((fold - 0.5) * 2).toFixed(3) : '';       // hai ba khung mờ dần lúc tay rời dáng nghỉ, thay cho biến mất đột ngột
    for (const ben of ['L', 'R']) {
      const carrying = ben === xa && this.holds[ben] && s['item' + ben] > 0.5;
      const aimed = Math.abs(s['aim' + ben]), inward = s['cang' + ben] <= -30;
      const tay = e['bat' + ben];
      const cho = ben !== xa || s['phone' + ben] >= 0.5 || s.om >= 0.5 ? e.tren : ben === carryFront || (aimed >= 0.5 && !inward) ? e.xaTruoc : (carrying && ah < 0.8) || (aimed >= 0.9 && inward) ? e.tren : e.sauChan;
      if (tay.parentNode !== cho) cho.appendChild(tay);
      const far = ben === (h > 0 ? 'R' : 'L'), mo = far && !carrying ? ah * (1 - clamp(s['aim' + ben], 0, 1)) : 0;
      for (const [limb, dim] of [[e['chan' + ben], far ? ah : 0], [tay, mo]]) {
        const outline = limb.getAttribute('filter');
        limb.style.filter = dim ? `${outline ? outline + ' ' : ''}brightness(${1 - dim * 0.28})` : '';
      }
      if (ben === clasp) { const outline = e.xaCang.getAttribute('filter'); e.xaCang.style.filter = `${outline ? outline + ' ' : ''}brightness(${1 - ah * 0.28})`; }
      else if (ben === carryFront) e.xaCang.style.filter = '';          // tay bưng đồ không tối đi (giữ màu món đồ), như khi nó cả cánh ở lớp trước
    }
    if (xa && e['bat' + xa].parentNode === e.tren) e.tren.appendChild(e['bat' + (xa === 'L' ? 'R' : 'L')]);      // tay gần vẫn nằm trên tay xa đang cầm đồ
    if (!xa) {
      const diem = (b) => Math.abs(s['bat' + b]) + Math.abs(s['cang' + b]);
      const tren = diem('L') > diem('R') + 8 ? e.batL : e.batR, duoi = tren === e.batL ? e.batR : e.batL;
      if (duoi.compareDocumentPosition(tren) & Node.DOCUMENT_POSITION_PRECEDING) e.tren.appendChild(tren);
    }
    const farHug = ah > 0.3 ? xa : null;
    if (s.om >= 0.5) for (const ben of ['L', 'R']) {
      const arm = e['bat' + ben];
      if (arm.parentNode !== e.tren) continue;
      const before = !!(arm.compareDocumentPosition(e.om) & Node.DOCUMENT_POSITION_FOLLOWING);
      if (ben === farHug && !before) e.tren.insertBefore(arm, e.om);
      else if (ben !== farHug && before) e.tren.insertBefore(arm, e.phuKienTren);
    }
    if (e.tren.lastElementChild !== e.phuKienTren) e.tren.appendChild(e.phuKienTren);
    for (const ben of ['L', 'R']) {
      const arm = e['bat' + ben];
      if (arm.parentNode !== e.tren) continue;
      const beforeHead = !!(arm.compareDocumentPosition(e.dau) & Node.DOCUMENT_POSITION_FOLLOWING);
      if (s['sauDau' + ben] >= 0.5 && !beforeHead) e.tren.insertBefore(arm, e.dau);
      else if (s['sauDau' + ben] < 0.5 && beforeHead) e.tren.insertBefore(arm, e.phuKienTren);
    }
    e.phuKienTren.style.display = ah > 0.12 ? 'none' : '';
    const gan = h > 0 ? e.hongL : e.hongR;                  // chân gần vẽ sau cùng (nằm trên)
    if (e.chanG.lastElementChild !== gan && e.chanG.lastElementChild !== e.skirt) e.chanG.appendChild(gan);
    else if (e.skirt && e.skirt.previousElementSibling !== gan) e.chanG.insertBefore(gan, e.skirt);      // váy luôn nằm trên cả hai chân
    const hd = clamp(h + (s.headTurn || 0), -1, 1), ahd = Math.abs(hd), pitch = clamp(s.headPitch || 0, -1, 1);
    const nv = this.nv, K = nv.khuon, k = mem(ahd), sg = h < 0 ? -1 : 1, sgd = hd < 0 ? -1 : 1;
    const co = 1 - ahd * 0.15, lech = hd * nv.netLech;
    const pitchY = pitch * RigSVG.PITCH_SHIFT;
    e.net.setAttribute('transform', `translate(${lech} ${pitchY.toFixed(2)}) scale(${co} ${(1 - Math.abs(pitch) * 0.08).toFixed(3)})`);
    for (const [ben, dau] of [['L', -1], ['R', 1]]) {
      const xa = Math.max(0, dau * hd);                    // 1 = má này nằm phía mặt đang quay tới
      e['ma' + ben].setAttribute('cx', lech + co * dau * nv.maX);
      e['ma' + ben].setAttribute('cy', nv.maY + pitchY);
      e['ma' + ben].setAttribute('rx', nv.maRong * co * (1 - xa * 0.25) * (1 + 0.6 * clamp(s.doMa, 0, 1)));
      e['ma' + ben].setAttribute('ry', nv.maRong * 0.62 * (1 + 0.35 * clamp(s.doMa, 0, 1)));
      e['ma' + ben].setAttribute('opacity', (0.55 + 0.45 * clamp(s.doMa, 0, 1)).toFixed(3));     // ngượng: má đỏ đậm và lan rộng ra
    }
    if (e.nuocMat) {
      e.nuocMat.setAttribute('opacity', clamp(s.khoc, 0, 1).toFixed(3));
      for (const drop of e.nuocMat.querySelectorAll('.giot')) drop.setAttribute('transform', `translate(0 ${(clamp(s.khocY, 0, 1) * 14).toFixed(2)})`);
    }
    if (e.moHoi) e.moHoi.setAttribute('opacity', clamp(s.moHoi, 0, 1).toFixed(3));
    const G = nv.khuonGoc;
    const coToc = `scale(${(K.rong / G.rong).toFixed(4)} ${((K.cao + K.yRong) / (G.cao + G.yRong)).toFixed(4)})`;
    e.tocG.setAttribute('transform', coToc);
    e.muG.setAttribute('transform', `${coToc} translate(${hd * nv.tocLech} 0)`);   // mũ đi đúng theo mái tóc
    e.tocTruoc.setAttribute('transform', `translate(${hd * nv.tocLech} ${(pitch * RigSVG.PITCH_SHIFT * 0.3).toFixed(2)})`);
    if (e.tocBui) e.tocBui.setAttribute('transform', `translate(${-hd * (nv.buiLech + nv.tocLech)} ${ahd * 3})`);
    e.tocLungE.setAttribute('cx', -hd * K.rong * 0.3);
    e.tocLungE.setAttribute('cy', -K.cao * 0.22);
    e.tocLungE.setAttribute('rx', K.rong - 1);
    e.tocLungE.setAttribute('ry', K.cao * 0.78 - 1);
    const hairline = -K.cao * 0.3;
    e.lowHairClipR.setAttribute('y', hairline);
    if (e.tocLungLow) for (const a of ['cx', 'cy', 'rx', 'ry']) e.tocLungLow.setAttribute(a, e.tocLungE.getAttribute(a));
    const xN = -K.rong - 8, tai = -nv.taiX * (1 - 0.18 * k), X = (d) => (xN + (d - xN) * k).toFixed(2);
    e.tocGay.setAttribute('transform', `scale(${sgd} 1)`);
    const napeTop = nv.backHair === 'low'
      ? `M ${xN} ${hairline} L ${X(tai + 6)} ${hairline} Q ${X(tai + 10)} ${(hairline + 2) / 2} ${X(tai + 1)} 3`
      : `M ${xN} ${-K.cao - 8} L ${X(-K.rong * 0.1)} ${-K.cao - 8} Q ${X(tai + 15)} ${-K.cao * 0.5} ${X(tai + 7)} -5`;
    e.tocGayP.setAttribute('d', k < 0.001 || nv.backHair === 'none' ? '' :
      `${napeTop} L ${X(tai)} 3 Q ${X(tai - 1)} ${K.cam * 0.3} ${xN} ${K.cam * 0.6} Z`);
    e.suon.setAttribute('opacity', 0.45 * (1 - ah));           // vệt tối sườn chỉ hợp khi nhìn thẳng
    const w4 = beRongTaiY(K, 4);
    for (const [ben, dau] of [['L', -1], ['R', 1]]) {
      const gan = Math.max(0, -dau * hd), xa = Math.max(0, dau * hd);
      const x = gan ? nv.taiX * (1 - 0.18 * mem(gan)) : nv.taiX + (w4 - 6 - nv.taiX) * mem(xa);
      e['tai' + ben].setAttribute('transform', `translate(${dau * x} ${(4 - pitch * RigSVG.PITCH_SHIFT * 0.45).toFixed(2)}) scale(${1 - 0.15 * gan - 0.5 * xa} 1)`);
      e['taiNet' + ben].setAttribute('opacity', mem(gan));
    }
    const splay = RigSVG.SEAT_SPLAY * clamp(s.seat, 0, 1) * (1 - ah) * (1 - clamp(s.seat, 0, 1) * clamp(ah / 0.2, 0, 1) * (1 - clamp(s.kneel || 0, 0, 1)));
    const sideSit = clamp(s.seat, 0, 1) * clamp(ah / 0.2, 0, 1) * (1 - clamp(s.kneel || 0, 0, 1));
    const sitFold = -Math.sign(h) * 75 * sideSit;                                      // xoay dương = về bên trái màn hình
    const thighSeen = (1 - clamp(s.seat, 0, 1) * 0.72) / Math.cos(splay * RAD) / Math.cos(sitFold * RAD), shinFix = ` scale(1 ${((1 - KNEEL_SHIN * clamp(s.kneel || 0, 0, 1)) / thighSeen).toFixed(4)})`;
    e.chanL.setAttribute('transform', `rotate(${legDui('L') + s.nhacL * 6 + splay + sitFold}) scale(1 ${(1 - s.nhacL * 0.42) * thighSeen})`);
    e.chanR.setAttribute('transform', `rotate(${legDui('R') - s.nhacR * 6 - splay + sitFold}) scale(1 ${(1 - s.nhacR * 0.42) * thighSeen})`);
    e.ongL.setAttribute('transform', `translate(0 ${DAI.dui * daiDui})${shinFix} rotate(${legOng('L') - splay - sitFold})`);      // co ngược TRƯỚC rồi mới xoay: xoay trước thì phép co làm ống chân xiên đi
    e.ongR.setAttribute('transform', `translate(0 ${DAI.dui * daiDui})${shinFix} rotate(${legOng('R') + splay - sitFold})`);      // co ngược TRƯỚC rồi mới xoay: xoay trước thì phép co làm ống chân xiên đi
    if (e.skirt) {
      const K = this.nv.skirt, thigh = DAI.dui * daiDui, halfLeg = 13 * dayChan, flare = K.flare ?? 4;
      const reach = (K.length ?? 1) * thigh;                     // gấu cách hông bao xa, đo dọc theo chân
      const along = (side, offset) => {
        const hipX = (side === 'L' ? -1 : 1) * (cachChan * (1 - ah * 0.7) + ah * 3) + legShift;
        const a = (legDui(side) + (side === 'L' ? 1 : -1) * (s['nhac' + side] * 6 + splay) + sitFold) * RAD;
        const squash = (1 - s['nhac' + side] * 0.42) * thighSeen;                // đùi rút ngắn khi nhấc gối / khi ngồi
        const onThigh = Math.min(reach, thigh) * squash, past = Math.max(0, reach - thigh);
        const b = a + (legOng(side) - (side === 'L' ? 1 : -1) * splay - sitFold) * RAD;
        return [hipX + offset * Math.cos(a) - onThigh * Math.sin(a) - past * Math.sin(b), offset * Math.sin(a) + onThigh * Math.cos(a) + past * Math.cos(b)];
      };
      const waist = cachChan * (1 - ah * 0.7) + ah * 3 + halfLeg;
      let L, R, top;
      if (K.kind === 'apron') {
        const cL = along('L', 0), cR = along('R', 0), mid = [(cL[0] + cR[0]) / 2 + h * waist * 0.55, Math.max(cL[1], cR[1])];
        const half = waist * 0.66 * (1 - ah * 0.5);
        L = [mid[0] - half - flare * 0.4, mid[1]]; R = [mid[0] + half + flare * 0.4, mid[1]];
        top = [h * waist * 0.5 - half * 0.92, h * waist * 0.5 + half * 0.92];
      } else {
        L = along('L', -(halfLeg + flare)); R = along('R', halfLeg + flare);
        if (L[0] > R[0]) [L, R] = [R, L];
        const waistTop = waist * (1 - ah * 0.3);                 // thân nhìn nghiêng hẹp hơn hai chân chụm lại
        top = [-waistTop, waistTop];
      }
      const sag = Math.max(L[1], R[1]) + 3.5;
      e.skirt.setAttribute('d', `M ${top[0].toFixed(2)} -4 L ${top[1].toFixed(2)} -4 L ${R[0].toFixed(2)} ${R[1].toFixed(2)} Q ${((L[0] + R[0]) / 2).toFixed(2)} ${sag.toFixed(2)} ${L[0].toFixed(2)} ${L[1].toFixed(2)} Z`);
    }
    const stoop = clamp(this.nv.stoop || 0, 0, 1);
    const wide = clamp(this.nv.torsoWidth || 1, 0.7, 1.6);
    e.than.setAttribute('transform', `translate(${HONG.x} ${HONG.y}) rotate(${s.than + h * stoop * 10 + dauH * ride * RIDE_LEAN}) scale(${this.nv.coThan * wide} ${this.nv.coThan * (1 - stoop * 0.05)})`);
    e.chanG.setAttribute('transform', `translate(${HONG.x} ${HONG.y}) scale(1 ${this.nv.coChan})`);
    const nhacY = -s.tho * 2.5 + s.vai;
    const bienAo = `translate(${h * 2} ${nhacY}) scale(${(1 + s.tho * 0.03) * (1 - ah * 0.4)} 1)`;  // ngực nở khi hít, hẹp khi xoay
    e.ao.setAttribute('transform', bienAo);
    if (e.suon) e.suon.setAttribute('transform', bienAo);
    const CHEST_SHIFT = 7.2;     // về 0 khi nghiêng hẳn: lúc ấy `ah * 0.4` đã ép chi tiết lại, dịch nữa là trôi khỏi thân
    const scaleAo = (1 + s.tho * 0.03) * (1 - ah * 0.4);
    if (e.phuKien) e.phuKien.setAttribute('transform', `translate(${h * 2 + Math.sign(h) * turnDetail * CHEST_SHIFT} ${nhacY}) scale(${scaleAo * (1 - 0.1 * turnDetail)} 1)`);
    if (e.phuKienRect) {
      if (!e.aoBox) { const box = e.ao.getBBox(); if (box.width > 0) e.aoBox = box; }
      const half = ah > 0.02 && e.aoBox ? Math.max(Math.abs(e.aoBox.x), Math.abs(e.aoBox.x + e.aoBox.width)) * scaleAo : 400;
      e.phuKienRect.setAttribute('x', (h * 2 - half).toFixed(2)); e.phuKienRect.setAttribute('width', (half * 2).toFixed(2));
    }
    e.phuKienTren.setAttribute('transform', `translate(${h * 2} 0) scale(${(1 + s.tho * 0.03) * (1 - ah * 0.4)} 1)`);
    const caoCat = 150 + CHOT_VAI.y + (24 * this.nv.daiTayAo - this.nv.xeoTayAo) * this.nv.daiCanhTay + 2;
    e.vaiCatL.setAttribute('height', caoCat);
    e.vaiCatR.setAttribute('height', caoCat);
    e.tren.setAttribute('transform', `translate(0 ${nhacY})`);
    e.sau.setAttribute('transform', `translate(0 ${nhacY})`);
    e.xaMaskG.setAttribute('transform', `translate(0 ${-nhacY})`);            // mặt nạ nằm trong hệ của `tren` (đã nhấc `nhacY`), thân áo thì không
    e.sauChan.setAttribute('transform', `${e.than.getAttribute('transform')} translate(0 ${nhacY})`);        // lớp tay xa nằm ngoài nhóm thân nên phải mang theo phép biến đổi của thân
    e.coAo.setAttribute('transform', `translate(${h * 3 + Math.sign(h) * turnDetail * CHEST_SHIFT * 0.5} 0) scale(${1 - ah * 0.45} 1)`);   // cổ áo hẹp theo thân, lệch về phía ngực
    const coHep = 1 - ah * 0.2, chanCo = 20 * (1 - ah * 0.5) / coHep, eoCo = 15 - ah * 4;
    e.co.setAttribute('transform', `translate(${h * 3} 0) scale(${coHep} 1)`);
    e.coDa.setAttribute('d', `M -13 -130 L 13 -130 L 13.5 -106 Q ${eoCo} -100 ${chanCo} -96 L ${-chanCo} -96 Q ${-eoCo} -100 -13.5 -106 Z`);
    const onPhone = clamp(s.phoneR, 0, 1) - clamp(s.phoneL, 0, 1);
    e.dau.setAttribute('transform', `translate(${s.dauX + onPhone * CALL_TILT * 0.4 + h * (2.5 + stoop * 7) + (s.headTurn || 0) * 2.5} ${-103 + this.nv.dauLech + s.dauY + stoop * 9 + pitch * 3}) rotate(${s.dau + onPhone * CALL_TILT + (s.headTilt || 0)}) scale(${this.nv.coDau / wide} ${this.nv.coDau})`);
    e.itemL.setAttribute('opacity', clamp(s.itemL, 0, 1));
    e.itemR.setAttribute('opacity', clamp(s.itemR, 0, 1));
    const tayTheoSau = (bat, cang, v) => {
      const truoc = Math.max(0, v), sau = Math.max(0, -v);
      return {
        bat: bat - truoc * 5 + sau * 11,
        cang: cang - truoc * 44 - sau * 10,
        co: 1 - Math.abs(v) * 0.26,
      };
    };
    const near = xa === 'R' ? 'L' : xa === 'L' ? 'R' : null, restNearArm = near ? this.#restArm(near) : null;
    const farFolded = xa && !(this.holds[xa] && s['item' + xa] > 0.5) && this.#restArm(xa)[1] <= -45;
    const hangNear = near && !farFolded && !(this.holds[near] && s['item' + near] > 0.5) && restNearArm[1] <= -45
      ? clamp((ah - 0.1) / 0.15, 0, 1) * clamp(1 - (Math.max(Math.abs(s['bat' + near] - restNearArm[0]), Math.abs(s['cang' + near] - restNearArm[1])) - 10) / 50, 0, 1) : 0;
    const armAngle = (side, key) => s[key + side] + (side === near && hangNear ? ((key === 'bat' ? NGHI.batL : NGHI.cangL) - s[key + side]) * hangNear : 0);
    const tL = tayTheoSau(armAngle('L', 'bat'), armAngle('L', 'cang'), s.vungL), tR = tayTheoSau(armAngle('R', 'bat'), armAngle('R', 'cang'), s.vungR);
    const psi = ah * 90 * RAD, cF = Math.cos(psi), sF = Math.sin(psi) * sg;
    const tayNghieng = (cang, v) => {
      const gap = Math.max(0, -cang) * 0.75;        // gập vào trước bụng → nhìn nghiêng là gập ra TRƯỚC
      return { bat: 24 * v - gap * 0.2, cang: clamp(4 + gap + 6 * v + 16 * Math.max(0, v), 2, 150) };
    };
    const nL = tayNghieng(armAngle('L', 'cang'), s.vungL), nR = tayNghieng(armAngle('R', 'cang'), s.vungR);
    for (const [side, arm] of [['L', nL], ['R', nR]]) if (this.holds[side] && s['item' + side] > 0.5) {
      const carry = clamp(s['carry' + side], 0, 1), profile = carry * clamp((ah - 0.55) / 0.3, 0, 1);
      arm.bat += (Math.max(arm.bat, 26) - arm.bat) * profile;
      arm.cang += (Math.max(arm.cang, 86 - 24 * profile) - arm.cang) * carry;
    }
    const gocVai = { L: GOC_VAI_MAX * mem((Math.abs(tL.bat) * cF - 40) / 110), R: GOC_VAI_MAX * mem((Math.abs(tR.bat) * cF - 40) / 110) };
    const ghep = { L: mem((Math.abs(tL.bat) * cF - 15) / 50), R: mem((Math.abs(tR.bat) * cF - 15) / 50) };
    const chotX = { L: -CHOT_VAI.x * (1 - ah * 0.92) - ah * 2, R: CHOT_VAI.x * (1 - ah * 0.92) + ah * 2 };
    if (ah > 0) chotX[h > 0 ? 'L' : 'R'] = (h > 0 ? -1 : 1) * (CHOT_VAI.x * (0.08 + 0.92 * Math.cos(ah * Math.PI / 2)) + ah * 2);
    const tuck = Math.sin(Math.PI * Math.min(1, ah)) * 8;
    if (h > 0) chotX.R -= tuck; else if (h < 0) chotX.L += tuck;
    const doiChot = {};
    const { daiCanhTay, daiCangTay, dayTay, coBanTay } = this.nv;
    for (const ben of ['L', 'R']) {
      const sg = ben === 'L' ? -1 : 1;
      doiChot[ben] = nhacChotVai(ben, gocVai[ben]);
      e['canhHinh' + ben].setAttribute('transform', `scale(${dayTay} ${daiCanhTay})`);
      e['cangHinh' + ben].setAttribute('transform', `scale(${dayTay} ${daiCangTay})`);
      e['coTay' + ben].setAttribute('transform', `translate(0 ${DAI.cangTay * daiCangTay}) scale(${coBanTay})`);
      const bienDoi = `translate(${chotX[ben]} ${CHOT_VAI.y + nhacY}) rotate(${-sg * gocVai[ben]} ${-sg * (CHOT_VAI.x - UC_DON.x)} ${UC_DON.y - CHOT_VAI.y}) scale(${dayTay} ${daiCanhTay})`;
      e['vai' + ben].setAttribute('d', veDemVai(this.nv, ben, ghep[ben]));
      e['vai' + ben].setAttribute('transform', bienDoi);
      e['mayVai' + ben].setAttribute('d', veDuongMayVai(this.nv, ben, ghep[ben]));
      e['mayVai' + ben].setAttribute('transform', bienDoi);
      e['mayVai' + ben].setAttribute('opacity', 0.85 * (1 - mem(ah * 2)));
    }
    const rotation = {
      batL: tL.bat * cF - sF * nL.bat, batR: -tR.bat * cF - sF * nR.bat,
      cangL: tL.cang * cF - sF * nL.cang, cangR: -tR.cang * cF - sF * nR.cang,
    };
    for (const [side, pose, sign] of [['L', tL, 1], ['R', tR, -1]]) {
      const aim = clamp(s['aim' + side], 0, 1);
      if (!aim) continue;
      rotation['bat' + side] += (sign * pose.bat - rotation['bat' + side]) * aim;
      rotation['cang' + side] += (sign * pose.cang - rotation['cang' + side]) * aim;
    }
    const MIN_ELBOW = 9;
    for (const side of ['L', 'R']) {
      const upper = rotation['bat' + side], dir = Math.sign(upper) || 1, bend = rotation['cang' + side] * dir;
      const raised = clamp((Math.abs(upper) - 40) / 25, 0, 1);
      const add = MIN_ELBOW * raised * Math.max(0, 1 - Math.abs(bend) / (2 * MIN_ELBOW));
      if (!add) continue;
      rotation['cang' + side] += dir * add;
      rotation['bat' + side] -= dir * add * 0.45;
    }
    const shrink = { L: 1, R: 1 };
    const pivot = { L: { x: chotX.L + doiChot.L.x, y: CHOT_VAI.y + doiChot.L.y }, R: { x: chotX.R + doiChot.R.x, y: CHOT_VAI.y + doiChot.R.y } };
    if (clasp) {
      const near = clasp === 'L' ? 'R' : 'L', out = clasp === 'R' ? 1 : -1, RAD_ = Math.PI / 180;
      const upper = DAI.canhTay * daiCanhTay, fore = DAI.cangTay * daiCangTay;
      const restNear = this.#restArm(near), front = tayTheoSau(restNear[0], restNear[1], 0), side = tayNghieng(restNear[1], 0), sign = near === 'L' ? 1 : -1;
      const restUpper = sign * front.bat * cF - sF * side.bat, restFore = sign * front.cang * cF - sF * side.cang;
      const a0 = restUpper * RAD_, b0 = (restUpper + restFore) * RAD_;
      const wrist = { x: pivot[near].x - upper * Math.sin(a0) - fore * Math.sin(b0), y: pivot[near].y + upper * Math.cos(a0) + fore * Math.cos(b0) };
      const target = { x: wrist.x + out * 12 * coBanTay, y: wrist.y + 4 };
      const ease = clamp((ah - 0.1) / 0.15, 0, 1);
      pivot[clasp].x += out * 6 * ease;
      const from = pivot[clasp], gap = clamp(Math.hypot(target.x - from.x, target.y - from.y), Math.abs(upper - fore) + 1, upper + fore - 1);
      const toward = Math.atan2(-(target.x - from.x), target.y - from.y), open = Math.acos(clamp((upper * upper + gap * gap - fore * fore) / (2 * upper * gap), -1, 1));
      const lift = toward - out * open;                                             // góc bắp tay (rad)
      const elbow = { x: from.x - upper * Math.sin(lift), y: from.y + upper * Math.cos(lift) };
      const bend = Math.atan2(-(target.x - elbow.x), target.y - elbow.y) - lift;      // góc cẳng tay so với bắp tay
      rotation['bat' + clasp] += (lift / RAD_ - rotation['bat' + clasp]) * ease;
      rotation['cang' + clasp] += (chuanHoaGoc(bend / RAD_) - rotation['cang' + clasp]) * ease;
    } else if (xa && !(this.holds[xa] && s['item' + xa] > 0.5) && s.om < 0.5) {
      const pose = xa === 'L' ? tL : tR, inward = xa === 'L' ? -1 : 1;
      const tuck = clamp(ah / 0.2, 0, 1) * clamp((0.9 - ah) / 0.2, 0, 1) * clamp(-pose.cang / 45, 0, 1) * (Math.abs(s['aim' + xa]) >= 0.9 ? 0 : 1)
        * (Math.abs(s['aim' + xa]) > 0.02 ? 1 : atRest);          // chỉ giấu tay đang NGHỈ, hoặc đang rời dáng nghỉ để diễn một cử chỉ `aim` — không giấu tay đang giơ ngón cái
      shrink[xa] = 1 - 0.35 * tuck;               // …và ngắn lại (như đang đưa ra sau), kẻo bàn tay thò xuống dưới gấu áo cạnh đùi
      rotation['bat' + xa] += (inward * 12 * clamp(1 - ah * 1.3, 0, 1) - rotation['bat' + xa]) * tuck;      // quay càng nhiều thân càng hẹp: khép ít lại, kẻo bàn tay lòi ra phía sau lưng
      rotation['cang' + xa] += (0 - rotation['cang' + xa]) * tuck;                // …và duỗi cẳng tay theo, không thì bàn tay văng ra phía sau lưng
    }
    for (const [side, sign] of [['L', 1], ['R', -1]]) {
      const w = clamp(s['ov' + side], 0, 1);
      if (!w) continue;
      rotation['bat' + side] += (sign * s['ovBat' + side] - rotation['bat' + side]) * w;
      rotation['cang' + side] += (sign * s['ovCang' + side] - rotation['cang' + side]) * w;
    }
    for (const [side, sign] of [['L', 1], ['R', -1]]) {
      const phone = clamp(s['phone' + side], 0, 1);
      if (!phone) continue;
      rotation['bat' + side] += (sign * CALL_POSE[0] - rotation['bat' + side]) * phone;
      rotation['cang' + side] += (sign * CALL_POSE[1] - rotation['cang' + side]) * phone;
    }
    const cradle = clamp(s.omRise, 0, 1) * (1 - clamp(s.omGive || 0, 0, 1));
    if (cradle) for (const [side, sign] of [['L', 1], ['R', -1]]) {
      rotation['bat' + side] += (sign * CRADLE[0] - rotation['bat' + side]) * cradle;
      rotation['cang' + side] += (sign * CRADLE[1] - rotation['cang' + side]) * cradle;
    }
    const held40 = cradle ? this.#carriedNow() : null, squirm = held40 && held40.pet && held40.pet.s ? clamp(+held40.pet.s.vung || 0, -1, 1) : 0;
    if (squirm) for (const [side, sign] of [['L', 1], ['R', -1]]) {
      rotation['bat' + side] += squirm * 7 * cradle + sign * Math.abs(squirm) * 4 * cradle;
      rotation['cang' + side] += -squirm * 5 * cradle + sign * Math.abs(squirm) * 3 * cradle;
    }
    const rideGrip = { L: 0, R: 0 };
    if (ride) for (const side of ['L', 'R']) {
      const off = Math.abs(s['bat' + side] - this.#restArm(side)[0]);         // chỉ BẮP TAY giơ lên mới tính: cử chỉ lúc nói chủ yếu gập cẳng tay
      const w = ride * clamp(1 - (off - 40) / 40, 0, 1) * (1 - clamp(s['ov' + side], 0, 1));
      rideGrip[side] = w;
      if (!w) continue;
      rotation['bat' + side] += (-dauH * RIDE_ARM[0] - rotation['bat' + side]) * w;
      rotation['cang' + side] += (-dauH * RIDE_ARM[1] - rotation['cang' + side]) * w;
    }
    e.batL.setAttribute('transform', `translate(${pivot.L.x} ${pivot.L.y}) rotate(${rotation.batL}) scale(1 ${(1 - (1 - tL.co) * cF) * shrink.L})`);
    e.batR.setAttribute('transform', `translate(${pivot.R.x} ${pivot.R.y}) rotate(${rotation.batR}) scale(1 ${(1 - (1 - tR.co) * cF) * shrink.R})`);
    for (const ben of ['L', 'R']) {
      const cap = e['cap' + ben];
      if (!cap) continue;
      const parent = e['bat' + ben].parentNode, lift = parent === e.tren || parent === e.xaTruoc ? nhacY : 0;
      const sy = Math.max(0.05, (1 - (1 - (ben === 'L' ? tL : tR).co) * cF) * shrink[ben]);
      e['capInv' + ben].setAttribute('transform', `scale(1 ${1 / sy}) rotate(${-rotation['bat' + ben]}) translate(${-pivot[ben].x} ${-pivot[ben].y - lift})`);
      cap.setAttribute('cx', pivot[ben].x); cap.setAttribute('cy', pivot[ben].y + lift + CAP_DROP * daiCanhTay);
      cap.setAttribute('r', parent === e.sauChan ? 0 : CAP_RADIUS * dayTay);
    }
    e.cangL.setAttribute('transform', `translate(0 ${DAI.canhTay * daiCanhTay}) rotate(${rotation.cangL})`);
    e.cangR.setAttribute('transform', `translate(0 ${DAI.canhTay * daiCanhTay}) rotate(${rotation.cangR})`);
    if (front) e.xaCang.setAttribute('transform', e['bat' + front].getAttribute('transform') + (front === carryFront ? ' ' + e['cang' + front].getAttribute('transform') : ''));
    this.#placeCarried();
    const armTurn = { L: rotation.batL + rotation.cangL, R: rotation.batR + rotation.cangR };
    for (const side of ['L', 'R']) if (e['tool' + side]) e['tool' + side].style.display = s['tool' + side] >= 0.5 ? '' : 'none';
    for (const side of ['L', 'R']) if (e['watch' + side]) e['watch' + side].style.display = s['watch' + side] >= 0.5 ? '' : 'none';
    for (const side of ['L', 'R']) {
      const box = e['gadget' + side], kind = Math.round(s['gadget' + side]);
      if (!box) continue;
      box.style.display = kind > 0 ? '' : 'none';
      const spin = +(s['gadgetTurn' + side] || 0);
      if (spin) box.setAttribute('transform', `rotate(${(side === 'L' ? -spin : spin).toFixed(2)} 0 10)`); else box.removeAttribute('transform');
      for (const child of box.children) child.style.display = +child.getAttribute('data-gadget') === kind ? '' : 'none';
    }
    this.#drawTools38();                     // đợt 38 A: kìm khép, giọt thuốc rơi, vạch "bíp" của máy quét chip
    this.#drawTools39();                     // đợt 39 A: dòng nước rót, mức nước trong cốc, tờ tiền đang đếm, khăn gấp, dấu đỏ trên thẻ, tick "ting"
    this.#veGang(e, s);                                       // đợt 38 B: găng trên từng tay, mép găng, đám bọt xà phòng
    const gripping = { L: false, R: false };
    for (const side of ['L', 'R']) if (this.holds[side]) {
      const upright = chuanHoaGoc(-90 - armTurn[side] - s.than);
      const phone = clamp(s['phone' + side], 0, 1);
      const tilt = s['itemTilt' + side] + CALL_POSE[2] * phone;
      const itemTurn = upright + (side === 'L' ? 1 : -1) * tilt;
      const zoom = Math.max(0.05, s['itemZoom' + side] + (CALL_POSE[3] - 1) * phone);
      const lift = e['item' + side].querySelector('[data-syringe]') ? 0 : tilt * 0.6;
      e['item' + side].setAttribute('transform', `rotate(${itemTurn.toFixed(2)} 0 10) translate(0 ${(-lift).toFixed(2)})` + (zoom !== 1 ? ` translate(0 10) scale(${zoom.toFixed(3)}) translate(0 -10)` : ''));
      const back = s['itemBack' + side] >= 0.5 || phone >= 0.5;
      const plunger = e['item' + side].querySelector('[data-plunger]');
      if (plunger) plunger.setAttribute('transform', `translate(0 ${(clamp(s['plunger' + side], 0, 1) * +(plunger.dataset.plunger || 10)).toFixed(2)})`);
      const sheet = e['item' + side].querySelector('[data-page]');
      if (sheet) {
        const flip = clamp(s['page' + side] || 0, 0, 1), top = +(sheet.dataset.page || 0), shape = sheet.querySelector('[data-sheet]');
        sheet.style.display = flip > 0.93 ? 'none' : '';
        sheet.removeAttribute('transform');
        if (shape) {
          const span = 32, yb = top + span * Math.cos(Math.PI * flip), bulge = 10 * Math.sin(Math.PI * flip), mid = (top + yb) / 2, curl = -4 * Math.sin(Math.PI * flip);
          shape.setAttribute('d', `M -12 ${top} L 12 ${top} Q ${(12 + bulge).toFixed(2)} ${(mid + curl).toFixed(2)} 12 ${yb.toFixed(2)} Q 0 ${(yb + curl * 1.5).toFixed(2)} -12 ${yb.toFixed(2)} Q ${(-12 - bulge).toFixed(2)} ${(mid + curl).toFixed(2)} -12 ${top} Z`);
          shape.setAttribute('fill', flip > 0.5 ? '#e4e9ee' : shape.dataset.paper || '#ffffff');
        }
        for (const ink of sheet.querySelectorAll('[data-ink]')) ink.style.display = flip > 0.02 ? 'none' : '';
      }
      for (const face of e['item' + side].querySelectorAll('[data-back]')) face.style.display = back ? '' : 'none';
      for (const face of e['item' + side].querySelectorAll('[data-front]')) face.style.display = back ? 'none' : '';
      const groups = e['item' + side].querySelectorAll('[data-grip]'), fingers = groups[0];
      for (const group of groups) group.setAttribute('transform', Math.cos(itemTurn * RAD) < 0 ? 'translate(0 20) scale(1 -1)' : '');      // SOI GƯƠNG qua lòng bàn tay, không xoay: ngón cái vẫn phải chĩa về phía miệng món đồ
      gripping[side] = fingers ? clamp(s['item' + side], 0, 1) : 0;          // độ hiện của các ngón ôm món đồ (mờ theo món đồ)
    }
    for (const ben of ['L', 'R']) {
      const grip = this.NGHI['tay' + ben] !== 'mo' ? this.NGHI['tay' + ben] : 'nam';
      const chon = this.holds[ben] && s['item' + ben] > 0.5 ? grip : s.omRise >= 0.5 || rideGrip[ben] >= 0.5 ? 'nam' : s['tay' + ben];
      const bat = Math.abs(armAngle(ben, 'bat')), cang = Math.abs(armAngle(ben, 'cang')), vung = Math.abs(s['vung' + ben]);      // góc THẬT đang vẽ (kể cả tay gần thả xuôi)
      const xoe = chon !== 'mo' ? 1 : clamp(Math.max(bat - 30, cang - 44) / 22, 0, 1)   // chỉ xoè khi giơ tay cao hoặc gập cẳng tay lên; vung tay khi đi vẫn thả lỏng;
      const dangXoe = xoe >= 0.5;
      const guong = ben === 'L' ? -1 : 1;
      e.tayG[ben].style.visibility = gripping[ben] >= 0.999 ? 'hidden' : '';
      e.tayG[ben].style.opacity = gripping[ben] > 0.001 && gripping[ben] < 0.999 ? (1 - gripping[ben]).toFixed(3) : '';
      for (const [k, g] of Object.entries(e.tay[ben])) {
        const op = chon === 'mo' ? (k === (dangXoe ? 'xoe' : 'mo') ? 1 : 0) : (k === chon ? 1 : 0);
        g.setAttribute('opacity', op);
        if (HANDS_39.includes(k)) g.style.display = op ? '' : 'none';
      }
      const huongTay = chuanHoaGoc(ben === 'L' ? 90 + armAngle('L', 'bat') + armAngle('L', 'cang') : 90 - armAngle('R', 'bat') - armAngle('R', 'cang'));   // 90 = xuống, -90 = lên (đã chuẩn hoá về ±180)
      const len = clamp((-huongTay - 15) / 45, 0, 1);
      const m = chuanHoaGoc(guong * (armTurn[ben] + s.than));
      const side = m > 0 ? clamp((135 - m) / 12, 0, 1) : clamp((m + 30) / 10, 0, 1);
      let lat = chon === 'mo' ? 2 * side - 1 : (len < 0.5 ? 1 : -1);
      const lon = s['aim' + ben] > 0.02 || ben === clasp ? 0 : (ben === 'R' ? h : -h) > 0.5 ? 1 : 0;
      lat *= 1 - 2 * lon;
      const hz = Math.max(0.2, s['handZoom' + ben]);
      if (chon === 'tim') {
        const heart = e.tayG[ben].querySelector('[data-heart]'), k = clamp(s['heart' + ben], 0, 1.6);
        heart.setAttribute('transform', `translate(0 ${(-6 * k).toFixed(2)}) translate(0 -15) scale(${(0.15 + k).toFixed(3)}) translate(0 15)`);
        heart.style.opacity = k < 0.05 ? 0 : 1;
      }
      if (UPRIGHT_HANDS.includes(chon)) e.tayG[ben].setAttribute('transform', `rotate(${chuanHoaGoc(-armTurn[ben] - s.than).toFixed(2)} 0 9) scale(${(guong * hz).toFixed(3)} ${hz.toFixed(3)})`);
      else e.tayG[ben].setAttribute('transform',
        `scale(${guong * lat} 1) rotate(${-12 * (1 - xoe)}) scale(${0.68 + 0.32 * xoe} 1)`);
      if (chon === 'chao') e.tayG[ben].setAttribute('transform', `scale(${(guong * lat * hz).toFixed(3)} ${hz.toFixed(3)})`);
    }
    const mi = Math.max(0.05, 1 - s.matY);
    const mc = this.nv.matCo;
    e.matL.setAttribute('transform', `translate(${-this.nv.matX} ${this.nv.matY}) scale(${mc * (1 - Math.max(0, -hd) * 0.3)} ${mc * mi})`);
    e.matR.setAttribute('transform', `translate(${this.nv.matX} ${this.nv.matY}) scale(${mc * (1 - Math.max(0, hd) * 0.3)} ${mc * mi})`);
    for (const [ben, el, sg] of [['L', e.matL, -1], ['R', e.matR, 1]]) if (s['nhay' + ben] > 0.001) {
      el.setAttribute('transform', `translate(${sg * this.nv.matX} ${this.nv.matY}) scale(${mc * (1 - Math.max(0, sg * hd) * 0.3)} ${mc * Math.max(0.05, 1 - clamp(s.matY + s['nhay' + ben], 0, 1))})`);
    }
    if (e.mui) e.mui.setAttribute('transform', `translate(${hd * 3} ${this.nv.muiY}) scale(${this.nv.muiCo})`);
    if (e.netThem && this.nv.netTheoMat && this.nv.netGoc) {
      const g = this.nv.netGoc;
      e.netThem.setAttribute('transform',
        `translate(0 ${(this.nv.matY - g.matY).toFixed(2)}) scale(${(this.nv.matX / g.matX).toFixed(4)} ${this.nv.matCo})`);
    }
    e.nguoiL.setAttribute('transform', `translate(${s.nhinX + hd * 1.2} ${s.nhinY})`);   // mắt nhìn theo hướng đi
    e.nguoiR.setAttribute('transform', `translate(${s.nhinX + hd * 1.2} ${s.nhinY})`);
    const mx = this.nv.mayX ?? this.nv.matX;
    e.mayL.setAttribute('transform', `translate(${-mx} ${this.nv.mayY - s.mayL * 5}) scale(${1 - Math.max(0, -hd) * 0.28} 1) rotate(${-s.mayL * 8})`);
    e.mayR.setAttribute('transform', `translate(${mx} ${this.nv.mayY - s.mayR * 5}) scale(${1 - Math.max(0, hd) * 0.28} 1) rotate(${s.mayR * 8})`);
    this.#veMom();
    this.#drawLeash();
    this.#drawBall();
    this.#drawRope40();
    this.#drawNote();
    this.#drawReadout();
    this.#drawSign39();                       // đợt 39 C: tấm bảng giữa hai bàn tay, chớp sáng ở điện thoại
    this.#drawScales();
    for (const [el, on] of [[e.ring, s.ring >= 0.5 && !(s.ringFront >= 0.5)], [e.ringFront, s.ring >= 0.5 && s.ringFront >= 0.5]]) {
      if (!el) continue;
      el.style.display = on ? '' : 'none';
      if (on) el.setAttribute('transform', `translate(${(s.ringX + s.x).toFixed(2)} ${(s.ringY + s.y + DOI_Y).toFixed(2)}) scale(${(s.ringR / 40).toFixed(4)})`);
    }
    if (this.markEl && this.m) drawMark(this.markEl, this.m);
    for (const pet of this.caring || []) if (pet.el) pet.apDung();
  }
  mark(kind = null) {
    if (kind !== null && !MARKS.includes(kind)) throw new Error(`[character] no mark "${kind}" (available: ${MARKS.join(', ')})`);
    const t = this.tl();
    if (kind) markTweens(t, this.m, kind, 0, null); else markOff(t, this.m, 0);
    t.to({}, { duration: 0.3 }, 0);
    return t;
  }
  static MARKS = MARKS;
  lightShade(dx, dy, amount, rgb, glow, dark, fill, fillAmount) { if (this.shadeEl) this.shadeEl.set(dx, dy, amount, rgb, glow, dark, fill, fillAmount); }
  lightBounce(rgb, amount) { if (this.shadeEl && this.shadeEl.bounce) this.shadeEl.bounce(rgb, amount); }
  #drawNote() {
    const e = this.el, s = this.s, n = this.noted;
    if (!e || !e.note) return;
    const k = clamp(s.note, 0, 1);
    if (!n || k < 0.02) { e.note.style.display = 'none'; return; }
    const hand = e['coTay' + n.side], ctm = hand && hand.getScreenCTM(), root = this.svg.getScreenCTM();
    if (!ctm || !root) { e.note.style.display = 'none'; return; }
    const p = new DOMPoint(0, 4).matrixTransform(ctm).matrixTransform(root.inverse());
    const x = clamp(p.x, 110, KHUNG.w - 110), y = p.y - 40 - 20 * k;
    e.note.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${(0.4 + 0.6 * k).toFixed(3)})`);
    e.note.style.opacity = Math.min(1, k * 1.6).toFixed(2);
    e.note.style.display = '';
  }
  #drawReadout() {
    const e = this.el, s = this.s;
    if (!e || !e.readout) return;
    const k = clamp(s.readout, 0, 1), r = (this.readings || [])[Math.round(s.readoutN) - 1];
    if (!r || k < 0.02) { e.readout.style.display = 'none'; return; }
    let x = r.x, y = r.y;
    if (r.side) {
      const hand = e['coTay' + r.side], ctm = hand && hand.getScreenCTM(), root = this.svg.getScreenCTM();
      if (!ctm || !root) { e.readout.style.display = 'none'; return; }
      const p = new DOMPoint(0, 0).matrixTransform(ctm).matrixTransform(root.inverse());
      x = p.x + (r.side === 'L' ? -1 : 1) * 118; y = p.y - 8;           // cạnh bàn tay, lệch hẳn ra ngoài: không che mặt
    }
    const text = e.readout.querySelector('[data-readout]');
    if (text.textContent !== r.text) text.textContent = r.text;
    const half = (r.w || 116) / 2 + 8;
    if (e.readout.getAttribute('data-half') !== String(half)) {
      const [card, screen] = e.readout.children, a = half - 8;
      card.setAttribute('d', `M ${-a} -50 H ${a} Q ${half} -50 ${half} -42 V -12 Q ${half} -4 ${a} -4 H 9 L 0 8 L -9 -4 H ${-a} Q ${-half} -4 ${-half} -12 V -42 Q ${-half} -50 ${-a} -50 Z`);
      screen.setAttribute('x', -a); screen.setAttribute('width', 2 * a);
      e.readout.setAttribute('data-half', String(half));
    }
    e.readout.setAttribute('transform', `translate(${(r.side || r.w ? x : clamp(x, half + 4, KHUNG.w - half - 4)).toFixed(1)} ${(y - 6 * k).toFixed(1)}) scale(${((0.45 + 0.55 * k) * (r.w ? 0.82 : 1)).toFixed(3)})`);      // thẻ rộng (mã chip) nhỏ lại một chút: chữ vẫn ≥ 8 % khung ở góc cận
    e.readout.style.opacity = Math.min(1, k * 1.6).toFixed(2);
    e.readout.style.display = '';
  }
  #drawBall() {
    const e = this.el, s = this.s, b = this.thrown;
    if (!e || !e.ball) return;
    const k = s.ball;
    if (!b || k <= 0.001 || k >= 0.999) { e.ball.style.display = 'none'; return; }
    const x = b.x0 + b.dir * b.distance * k, y = pha(b.y0, 446, k) - 4 * b.apex * k * (1 - k);
    e.ball.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(k * 540 * b.dir).toFixed(0)})`);
    e.ball.style.display = '';
  }
  #drawLeash() {
    const line = this.el && this.el.leash, pet = this.leashed;
    if (!line) return;
    if (!pet || this.s.leash < 0.5 || !pet.el || !pet.el.vong || !this.svg.getScreenCTM) { line.style.display = 'none'; return; }
    const k = this.leashHand, hand = this.el['coTay' + k], toRoot = this.svg.getScreenCTM();
    const handCTM = hand && hand.getScreenCTM();
    if (!toRoot || !handCTM) { line.style.display = 'none'; return; }
    const inverse = toRoot.inverse();
    const a = new DOMPoint(0, 16).matrixTransform(handCTM).matrixTransform(inverse);
    const collar = pet.el.vong.getBoundingClientRect();
    const b = new DOMPoint(collar.left + collar.width / 2, collar.top + collar.height / 2).matrixTransform(inverse);
    const span = Math.hypot(b.x - a.x, b.y - a.y), sag = Math.min(40, span * 0.16);
    const mx = (a.x + b.x) / 2, my = Math.max(a.y, b.y) + sag;
    line.setAttribute('d', `M ${a.x.toFixed(1)} ${a.y.toFixed(1)} Q ${mx.toFixed(1)} ${my.toFixed(1)} ${b.x.toFixed(1)} ${b.y.toFixed(1)}`);
    line.style.display = '';
  }
  #veMom() {
    const s = this.s, e = this.el, R = this.nv.miengRong;
    if (!e.momG) return;
    e.momG.setAttribute('transform', `translate(0 ${this.nv.miengY})`);
    const chum = clamp(s.chum || 0, 0, 1);
    const mo = clamp(s.mieng, 0, 1) * 10.1 * (1 + 0.55 * chum);
    const w = (11 + clamp(s.mieng, 0, 1) * 2) * R * (1 - 0.55 * chum);
    const vong = s.cuoi * 3.5 * R;          // đỉnh nét cười
    const nhac = mo * 0.26;                 // môi trên nhấc lên khi hé
    const dinhTren = vong - nhac, dinhDuoi = dinhTren + mo;
    const cungTren = `M ${-w} 0 Q 0 ${2 * dinhTren} ${w} 0`;
    const khoang = `${cungTren} C ${w * 0.42} ${dinhDuoi / 0.75} ${-w * 0.42} ${dinhDuoi / 0.75} ${-w} 0 Z`;
    e.mieng.setAttribute('d', khoang);
    e.mieng.setAttribute('stroke-width', this.nv.moiRong * 0.72);
    e.momClipP.setAttribute('d', khoang);
    const day = Math.min(mo * 0.55, 4.2);
    e.rang.setAttribute('opacity', day > 0.25 ? 1 : 0);
    if (day > 0.25) {
      const d0 = 0.15;
      e.rang.setAttribute('d',
        `M ${-w} ${d0} Q 0 ${2 * dinhTren + d0} ${w} ${d0}`
        + ` Q 0 ${2 * dinhTren + d0 + 2 * day} ${-w} ${d0} Z`);
    }
    const loLuoi = clamp((mo - 6) / 4, 0, 1);
    e.luoi.setAttribute('opacity', loLuoi * 0.9);
    if (loLuoi > 0) {
      const ry = mo * 0.34, cy = dinhDuoi - ry * 0.45;
      e.luoi.setAttribute('d',
        `M ${-w * 0.6} ${cy} Q 0 ${cy - ry} ${w * 0.6} ${cy} Q 0 ${cy + ry * 1.6} ${-w * 0.6} ${cy} Z`);
    }
    e.moiTren.setAttribute('d', cungTren);
    e.moiTren.setAttribute('stroke-width', this.nv.moiRong * 1.15);
  }
  doiThan(kieu) {
    for (const k of ['dauLech', 'coDau', 'coThan', 'coChan'])
      if (kieu[k] !== undefined) this.nv[k] = kieu[k];
    if (kieu.dauLech !== undefined) this.nv.dauLechGoc = this.nv.dauLech;
    this.apDung();
    const { dauLech, coDau, coThan, coChan } = this.nv;
    return { dauLech, coDau, coThan, coChan };
  }
  doiTay(kieu) {
    for (const k of ['daiCanhTay', 'daiCangTay', 'dayTay', 'coBanTay'])
      if (kieu[k] !== undefined) this.nv[k] = kieu[k];
    const nghi = {};
    if (kieu.batNghi !== undefined) { nghi.batL = kieu.batNghi + (this.NGHI.batL - this.NGHI.batR); nghi.batR = kieu.batNghi; }
    if (kieu.cangNghi !== undefined) { nghi.cangL = kieu.cangNghi + (this.NGHI.cangL - this.NGHI.cangR); nghi.cangR = kieu.cangNghi; }
    if (Object.keys(nghi).length) {
      this.nv.nghi = { ...(this.nv.nghi || {}), ...nghi };
      this.NGHI = Object.freeze({ ...this.NGHI, ...nghi });
    }
    this.datNghi();
    const { daiCanhTay, daiCangTay, dayTay, coBanTay } = this.nv;
    return { daiCanhTay, daiCangTay, dayTay, coBanTay, batNghi: this.NGHI.batR, cangNghi: this.NGHI.cangR };
  }
  doiDang(posture) {
    if (posture.stoop !== undefined) this.nv.stoop = clamp(posture.stoop, 0, 1);
    const skirt = this.nv.skirt;
    if (skirt) {
      const next = { ...skirt };
      if (posture.skirtLength !== undefined) next.length = clamp(posture.skirtLength, 0.2, 2);
      if (posture.skirtFlare !== undefined) next.flare = clamp(posture.skirtFlare, 0, 30);
      this.nv.skirt = next;
    }
    this.apDung();
    return { stoop: this.nv.stoop || 0, skirtLength: (this.nv.skirt && this.nv.skirt.length) ?? 1, skirtFlare: (this.nv.skirt && this.nv.skirt.flare) ?? 4 };
  }
  doiTayAo(kieu) {
    for (const k of ['daiTayAo', 'xeoTayAo', 'rongTayAo', 'vienGau', 'boGocTayAo'])
      if (kieu[k] !== undefined) this.nv[k] = kieu[k];
    for (const ben of ['L', 'R']) {
      this.el['tayAo' + ben].setAttribute('d', veTayAo(this.nv, ben));
      this.el['gauTayAo' + ben].setAttribute('d', veGauTayAo(this.nv, ben));
      this.el['gauTayAo' + ben].setAttribute('stroke-width', rongGau(this.nv));
    }
    this.apDung();
    const { daiTayAo, xeoTayAo, rongTayAo, vienGau, boGocTayAo } = this.nv;
    return { daiTayAo, xeoTayAo, rongTayAo, vienGau, boGocTayAo };
  }
  doiChan(kieu) {
    for (const k of ['daiDui', 'daiOng', 'dayChan', 'cachChan', 'coBanChan'])
      if (kieu[k] !== undefined) this.nv[k] = kieu[k];
    this.apDung();
    const { daiDui, daiOng, dayChan, cachChan, coBanChan } = this.nv;
    return { daiDui, daiOng, dayChan, cachChan, coBanChan };
  }
  seatY() {
    const nv = this.nv;
    return HONG.y + DOI_Y + this.hangChan() + DAI.dui * nv.daiDui * nv.coChan * 0.72 + 13 * nv.dayChan * nv.coChan;
  }
  shotBox(kind = 'face') {
    const nv = this.nv, s = this.s;
    const drop = this.hangChan() + this.#lowered() + s.y;
    const headY = HONG.y + (nv.coDau * -62 + (-103 + nv.dauLech)) * nv.coThan + DOI_Y + drop;
    const head = 64 * nv.coDau * nv.coThan;                    // nửa bề cao đầu, tính cả tóc
    const centre = KHUNG.w / 2 + s.x, hip = HONG.y + DOI_Y + drop;
    const box = (top, bottom, aspect = 1) => ({ x: centre - (bottom - top) * aspect / 2, y: top, width: (bottom - top) * aspect, height: bottom - top });
    if (kind === 'face') return box(headY - head * 1.3, headY + head * 1.08 + 5);     // chừa chỗ cho búi tóc / mũ phía trên
    if (kind === 'chest') return box(headY - head * 1.2, hip + 12, 0.8);
    if (kind === 'full') return box(headY - head * 1.25, 428 + DOI_Y + 14, 0.55);
    throw new Error(`[character] no shot "${kind}" (available: face, chest, full)`);
  }
  hangChan() {
    const nv = this.nv;
    return (428 - HONG.y) - (DAI.dui * nv.daiDui + DAI.ong * nv.daiOng + 10 * nv.coBanChan) * nv.coChan;
  }
  doiNetMat(kieu) {
    for (const k of ['matX', 'matY', 'matCo', 'muiY', 'muiCo', 'miengY', 'miengRong'])
      if (kieu[k] !== undefined) this.nv[k] = kieu[k];
    const w = beRongTaiY(this.nv.khuon, this.nv.matY) || 1;
    this.nv.tiNgang.matX = this.nv.matX / w;
    this.apDung();
    const { matX, matY, matCo, muiY, muiCo, miengY, miengRong } = this.nv;
    return { matX, matY, matCo, muiY, muiCo, miengY, miengRong };
  }
  doiKhuonMat(kieu) {
    this.nv.khuon = { ...this.nv.khuon, ...kieu };
    this.el.khuon.setAttribute('d', veKhuonMat(this.nv.khuon));
    this.el.matClipP.setAttribute('d', veKhuonMat(this.nv.khuon));   // má và tóc gáy cắt theo viền mới
    const K = this.nv.khuon, ti = this.nv.tiNgang, w = (y) => beRongTaiY(K, y);
    this.nv.taiX = w(4) * ti.taiX;
    this.nv.matX = w(this.nv.matY) * ti.matX;
    this.nv.maX = Math.min(w(this.nv.maY) * ti.maX, w(this.nv.maY) - this.nv.maRong * 0.7);
    this.nv.mayX = w(this.nv.mayY) * ti.mayX;
    const G = this.nv.khuonGoc;
    this.nv.dauLech = this.nv.dauLechGoc - (K.cam - G.cam) * this.nv.coDau;
    this.apDung();
    return { ...this.nv.khuon };
  }
  doiChanMay(kieu) {
    const { mayX, mayY, ...hinh } = kieu;
    if (mayX !== undefined) this.nv.mayX = mayX;
    if (mayY !== undefined) this.nv.mayY = mayY;
    if (Object.keys(hinh).length) {
      this.nv.may = { ...this.nv.may, ...hinh };
      this.el.mayL.setAttribute('d', veChanMay(this.nv.may, 'L'));
      this.el.mayR.setAttribute('d', veChanMay(this.nv.may, 'R'));
    }
    this.apDung();
    return { ...this.nv.may, mayX: this.nv.mayX ?? this.nv.matX, mayY: this.nv.mayY };
  }
  datNghi() { Object.assign(this.s, this.NGHI); this.apDung(); }
  tl() {
    return gsap.timeline({ paused: true, defaults: { lazy: false }, onUpdate: () => this.apDung(), onComplete: () => this.apDung() });
  }
  #restArm(side, shown = this.s['item' + side]) {
    if (this.holds[side] && shown <= 0.5) return [NGHI['bat' + side], NGHI['cang' + side]];
    return [this.NGHI['bat' + side], this.NGHI['cang' + side]];
  }
  #khep(t, d = 0.5, at = '>', giu = {}) {
    const so = {};
    for (const k in this.NGHI) if (typeof this.NGHI[k] === 'number' && k !== 'x') so[k] = this.NGHI[k];
    so.seat = this.s.seat; so.huong = this.s.huong; so.kneel = this.s.kneel; so.ride = this.s.ride;
    so.itemL = this.s.itemL; so.itemR = this.s.itemR;          // đồ vật đã cất thì vẫn cất
    so.phoneL = this.s.phoneL; so.phoneR = this.s.phoneR;      // đang áp điện thoại thì vẫn áp
    so.om = this.s.om; so.omRise = this.s.omRise;              // đang bế thú thì vẫn bế
    so.omSlot = this.s.omSlot;                                 // … và vẫn là lần bế ấy (đợt 37)
    so.petDrop = this.s.petDrop;                               // con vật đã nhận thì đặt xuống ở chỗ mới (`takePet`, đợt 30)
    so.leash = this.s.leash;                                   // đang dắt thú thì vẫn dắt
    so.petWrap = this.s.petWrap; so.petCone = this.s.petCone;  // băng đã quấn, loa đã đeo cho con vật thì vẫn còn trên nó (đợt 35)
    so.gloveL = this.s.gloveL; so.gloveR = this.s.gloveR;      // găng đã đeo thì vẫn đeo (đợt 38 B)
    const target = { ...so, ...giu }, hands = { tayL: this.NGHI.tayL, tayR: this.NGHI.tayR };
    for (const side of ['L', 'R']) {
      if (!this.holds[side] || target['item' + side] > 0.5) continue;
      const [upper, fore] = this.#restArm(side, target['item' + side]);
      target['bat' + side] = upper; target['cang' + side] = fore; hands['tay' + side] = 'mo';
    }
    t.to(this.s, { ...target, duration: d, ease: 'power2.inOut' }, at);
    t.set(this.s, hands, `>-${d * 0.5}`);
    return t;
  }
  #chop(t, at) {
    t.to(this.s, { matY: 1, duration: 0.07, ease: 'power1.in' }, at)
     .to(this.s, { matY: this.blinkTo || 0, duration: 0.11, ease: 'power1.out' }, at + 0.07);
  }
  #tuTheDi(f, a, kA = 1) {
    const N = this.NGHI, nv = this.nv, cc = nv.coChan, P = 2 * Math.PI;
    const Ld = DAI.dui * nv.daiDui, Lo = DAI.ong * nv.daiOng;       // chiều dài thật sau `doiChan`
    const u = (p, m, rong) => { const d = Math.abs(((((p - m) % 1) + 1.5) % 1) - 0.5); return Math.exp(-((d / rong) ** 2)); };
    const A = (Math.atan(Math.tan(21 * RAD) * cc) / RAD) * kA;
    const goi = (38 + 12 * kA) * (0.55 + 0.45 * cc);
    const chan = (p) => ({
      dui: -A * (Math.cos(P * p) + 0.3),
      ong: 2 + 11 * u(p, 0.1, 0.075) + goi * u(p, 0.7, 0.125),
    });
    const L = chan(f), R = chan(f + 0.5);
    const vung = Math.cos(P * (f - 0.05));                          // tay trễ hơn chân
    const nhip = (tre) => Math.cos(2 * P * (f - tre));              // nhịp theo BƯỚC (2 lần mỗi chu kỳ)
    const than = 3 - 0.9 * Math.cos(P * f) + 0.4 * nhip(0);
    const d = {
      duiL: L.dui, ongL: L.ong, duiR: R.dui, ongR: R.ong,
      vungL: -0.85 * kA * vung, vungR: 0.85 * kA * vung,
      batL: 5, batR: 5, cangL: -8, cangR: -8,
      than,
      dau: -0.55 * (than - 3) - 0.5 * nhip(0.06),      // đầu giữ thăng bằng: xoay ngược thân
      dauY: 0.7 - 0.7 * nhip(0.08), vai: 0.7 * nhip(0.11),
    };
    const o = {};
    for (const key in d) o[key] = N[key] + (d[key] - N[key]) * a;
    const de = (g, og) => {
      const ph = RigSVG.#lanBanChan(g, og) * RAD;                    // gót ở x −8, mũi ở x 24, đế ở y +10
      return nv.coBanChan * (Math.max(-8 * Math.sin(ph), 24 * Math.sin(ph)) + 10 * Math.cos(ph));
    };
    const tam = (g, og) => Ld * Math.cos(g * RAD) + Lo * Math.cos((g + og) * RAD) + de(g, og);
    const xa = (g, og) => -(Ld * Math.sin(g * RAD) + Lo * Math.sin((g + og) * RAD));
    const l = tam(o.duiL, o.ongL), r = tam(o.duiR, o.ongR);
    o.y = (Ld + Lo + 10 * nv.coBanChan - 0.5 * (l + r + Math.hypot(l - r, 3) - 3)) * cc;
    return { o, l, r, xl: xa(o.duiL, o.ongL), xr: xa(o.duiR, o.ongR) };
  }
  #baoDi(buoc, vao, ra) {
    return (b) => (vao ? mem(b / 0.7) : 1) * (ra ? mem((buoc - b) / 0.7) : 1);
  }
  #bangDi(buoc, vao, ra, kA) {
    const M = 40, n = buoc * M, X = [0], bao = this.#baoDi(buoc, vao, ra);
    let tr = this.#tuTheDi(0.75, bao(0), kA);
    for (let i = 1; i <= n; i++) {
      const b = i / M, ht = this.#tuTheDi(0.75 + b / 2, bao(b), kA);
      const tru = tr.l + ht.l >= tr.r + ht.r ? 'xl' : 'xr';          // chân trụ = chân đang thấp hơn
      X.push(X[i - 1] + Math.max(0, tr[tru] - ht[tru]));
      tr = ht;
    }
    return { tong: X[n], x: (b) => { const v = clamp(b, 0, buoc) * M, i = Math.min(n - 1, Math.floor(v)); return X[i] + (X[i + 1] - X[i]) * (v - i); } };
  }
  #doBuoc(quang, vao, ra) {
    let buoc = 2, b;
    do { buoc++; b = this.#bangDi(buoc, vao, ra, 1); } while (b.tong * 1.04 < quang && buoc < 14);
    let kA = 1;
    for (let i = 0; i < 4; i++) { kA *= quang / b.tong; b = this.#bangDi(buoc, vao, ra, kA); }
    return { buoc, kA, x: (v) => b.x(v) * (quang / b.tong) };
  }
  #di(t, at, buoc, h, { vao = true, ra = true, kA = 1, x = null, chieu = 1 } = {}) {
    const s = this.s, bao = this.#baoDi(buoc, vao, ra);
    const dat = (b) => {
      const o = this.#tuTheDi(0.75 + b / 2, bao(b), kA).o;
      if (chieu < 0) {
        const a = { ...o }, N = this.NGHI;
        for (const [l, r] of [['duiL', 'duiR'], ['ongL', 'ongR']]) { o[l] = -a[r]; o[r] = -a[l]; }
        o.vungL = a.vungR; o.vungR = a.vungL;
        o.than = N.than - (a.than - N.than); o.dau = N.dau - (a.dau - N.dau);
      }
      for (const side of ['L', 'R']) if (this.holds[side] && s['item' + side] > 0.5) o['vung' + side] *= 0.15;
      Object.assign(s, o);
      if (x) s.x = x(b);
    };
    const pr = { _b: 0, get b() { return this._b; }, set b(v) { this._b = v; dat(v); } };
    t.to(pr, { b: buoc, duration: buoc * h, ease: 'none' }, at);
    return at + buoc * h;
  }
  idle(dur = 4) {
    const t = this.tl(), s = this.s, ck = 3.2;
    for (let a = 0; a < dur; a += ck) {                // thở
      const d = Math.min(ck, dur - a);
      t.to(s, { tho: 1, duration: d * 0.45, ease: 'sine.inOut' }, a)
       .to(s, { tho: 0, duration: d * 0.55, ease: 'sine.inOut' }, a + d * 0.45);
    }
    t.to(s, { than: this.NGHI.than + 1.2, duration: dur / 2, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0);
    for (let b = nhieu(0.6, 1.2); b < dur - 0.3; b += nhieu(1.6, 3.6)) this.#chop(t, b);
    if (dur > 2.5) {                                   // liếc mắt một cái
      const a = dur * 0.4;
      const N = this.NGHI;
      t.to(s, { nhinX: N.nhinX + 2.6, nhinY: N.nhinY - 0.6, dau: N.dau + 1.5, duration: 0.25, ease: 'power2.out' }, a)
       .to(s, { nhinX: N.nhinX, nhinY: N.nhinY, dau: N.dau, duration: 0.35, ease: 'power2.inOut' }, a + 1.1);
    }
    return t;
  }
  static GESTURE_TURN = 0.3;
  static SEAT_SPLAY = 12;               // độ xoè của mỗi đùi khi ngồi (nhìn từ trước)
  #openUp(t) {
    const held = this.s.huong, limit = RigSVG.GESTURE_TURN;
    if (Math.abs(held) > limit) t.to(this.s, { huong: Math.sign(held) * limit, duration: 0.4, ease: 'sine.inOut' }, 0);
  }
  #stage(t, arms, at = 0) {
    if (!RigSVG.SCREEN_AIM) return this.#openUp(t);
    for (const arm of arms) t.to(this.s, { ['aim' + arm]: 1, duration: 0.3, ease: 'sine.inOut' }, at);
  }
  #chestHand(hand = 'auto') {
    if (hand === 'L' || hand === 'R') return hand;
    const busy = (side) => this.holds[side] && this.s['item' + side] > 0.5;
    const near = this.s.huong > 0.1 ? 'L' : this.s.huong < -0.1 ? 'R' : null;
    return near && !busy(near) ? near : this.#freeHand(hand);
  }
  #stageSpeech(t, hand = null) {
    const h = this.s.huong, busy = (side) => this.holds[side] && this.s['item' + side] > 0.5;
    const order = hand === 'L' || (hand !== 'R' && h < -0.1) ? ['L', 'R'] : ['R', 'L'], lead = order.find((side) => !busy(side));
    if (!RigSVG.SCREEN_AIM || (lead && Math.abs(h) > 0.1 && lead !== (h < 0 ? 'L' : 'R'))) this.#openUp(t);
  }
  #freeHand(hand = 'auto') {
    if (hand === 'L' || hand === 'R') return hand;
    const busy = (side) => this.holds[side] && this.s['item' + side] > 0.5;
    const toward = this.s.huong < -0.1 ? 'L' : this.s.huong > 0.1 ? 'R' : null;
    if (toward && !busy(toward)) return toward;
    return busy('R') && !busy('L') ? 'L' : 'R';
  }
  #handsFull(hand) {
    return hand === 'auto' && ['L', 'R'].every((side) => this.holds[side] && this.s['item' + side] > 0.5);
  }
  #headGesture(t, end, tilt) {
    const s = this.s, N = this.NGHI;
    t.to(s, { dau: N.dau + tilt, cuoi: 1, mieng: 0.15, mayL: 0.6, mayR: 0.6, nhinX: tilt < 0 ? 1.2 : -1.2, duration: 0.35, ease: 'back.out(1.4)' }, 0.1);
    for (let i = 0; i < 2; i++) {
      t.to(s, { dauY: 4, duration: 0.16, ease: 'power2.out' }, 0.55 + i * 0.42)
       .to(s, { dauY: 0, duration: 0.24, ease: 'power2.inOut' }, 0.71 + i * 0.42);
    }
    this.#chop(t, end * 0.55);
    this.#khep(t, 0.5, end - 0.5);
    return t;
  }
  wave(hand = 'auto') {
    const t = this.tl(), s = this.s;
    if (this.#handsFull(hand)) return this.#headGesture(t, 2.25, -7);
    const side = this.#freeHand(hand), m = side === 'L' ? -1 : 1;                 // m lật các nghiêng thân / đầu
    this.#stage(t, [side]);
    const handK = 'tay' + side, upperK = 'bat' + side, foreK = 'cang' + side;
    t.set(s, { [handK]: 'mo' }, 0);
    t.to(s, { [upperK]: this.NGHI[upperK] - 4, [foreK]: this.NGHI[foreK] - 6, duration: 0.12, ease: 'sine.in' }, 0);
    const raise = 128 - (RigSVG.SCREEN_AIM ? Math.min(Math.abs(s.huong), 0.7) * 48 : 0), bend = 128 - raise;
    t.to(s, { [upperK]: raise, vai: -3, than: -3 * m, dau: -6 * m, nhinX: 1.5 * m, cuoi: 1, mieng: 0.15, mayL: 0.5, mayR: 0.5,
              duration: 0.5, ease: 'power2.out' }, 0.12);
    t.to(s, { [foreK]: 22 + bend, duration: 0.5, ease: 'power2.out' }, 0.16);
    const swings = [44, 8, 38, 14];
    swings.forEach((angle, i) => {
      t.to(s, { [foreK]: angle + bend, dau: (i % 2 ? -6 : -8.5) * m, duration: 0.25, ease: 'sine.inOut' }, 0.66 + i * 0.25);
      t.to(s, { [upperK]: raise + (i % 2 ? 3 : -3), duration: 0.25, ease: 'sine.inOut' }, 0.7 + i * 0.25);
    });
    this.#chop(t, 0.95);
    this.#khep(t, 0.55, 1.7);
    return t;
  }
  thumbsUp(hand = 'auto') {
    const t = this.tl(), s = this.s;
    if (this.#handsFull(hand)) return this.#headGesture(t, 2, -5);
    this.#openUp(t);
    const side = this.#chestHand(hand), m = side === 'L' ? -1 : 1;
    const handK = 'tay' + side, upperK = 'bat' + side, foreK = 'cang' + side;
    t.set(s, { [handK]: 'nam' }, 0);
    t.to(s, { [upperK]: -2, [foreK]: -30, duration: 0.15, ease: 'power1.in' }, 0);
    t.to(s, { [upperK]: 22, [foreK]: -140, than: -2 * m, dau: -5 * m, cuoi: 1, mieng: 0.12, mayL: 0.6, mayR: 0.6,
              duration: 0.4, ease: 'back.out(1.6)' }, 0.15);
    t.set(s, { [handK]: 'cai' }, 0.38);
    t.to(s, { dauY: 4, [foreK]: -146, duration: 0.15, ease: 'power2.out' }, 0.65)   // gật nhẹ kèm nhấn tay
     .to(s, { dauY: 0, [foreK]: -140, duration: 0.3, ease: 'power2.inOut' }, 0.8);
    this.#chop(t, 1.15);
    this.#khep(t, 0.5, 1.5);
    return t;
  }
  static SCREEN_AIM = true;              // tắt để so sánh với cách cũ (mở người về phía người xem rồi pha trộn góc)
  #shoulderX(side) {
    const h = this.s.huong, ah = Math.abs(h), tuck = Math.sin(Math.PI * Math.min(1, ah)) * 8;
    let x = (side === 'L' ? -1 : 1) * (CHOT_VAI.x * (1 - ah * 0.92) + ah * 2);
    if (h > 0 && side === 'R') x -= tuck; else if (h < 0 && side === 'L') x += tuck;
    else if (ah > 0) x = (side === 'L' ? -1 : 1) * (CHOT_VAI.x * (0.08 + 0.92 * Math.cos(ah * Math.PI / 2)) + ah * 2);      // vai gần: theo cos (xem apDung)
    return HONG.x + x * this.nv.coThan;
  }
  #lowered() {
    const nv = this.nv, s = this.s;
    return DAI.dui * nv.daiDui * nv.coChan * 0.72 * clamp(s.seat, 0, 1) + DAI.ong * nv.daiOng * nv.coChan * KNEEL_SHIN * clamp(s.kneel || 0, 0, 1)
      + DAI.dui * nv.daiDui * nv.coChan * clamp(s.ride || 0, 0, 1);          // cầm lái: đùi nằm ngang — hông hạ đúng một đùi, bàn chân vẫn trên nền
  }
  #shoulderY() {
    const seatDrop = this.#lowered();
    return HONG.y + this.hangChan() + seatDrop + CHOT_VAI.y * this.nv.coThan;
  }
  #aimOf(muc) {
    const s = this.s, screen = RigSVG.SCREEN_AIM;
    let tx = 380, ty = 165;
    if (muc && muc.svg && muc.el) muc = (muc.el.dau || muc.svg);
    if (muc && typeof muc.x === 'number' && typeof muc.y === 'number' && !(muc instanceof Element)) {
      tx = muc.x - s.x; ty = muc.y - s.y - DOI_Y;      // toạ độ viewBox trực tiếp
    } else if (muc) {
      if (!(muc instanceof Element) && typeof muc.left !== 'number') throw new Error('[character] point(target): target must be an element, a rig, { x, y } in the 400 × 470 frame, or a DOMRect');
      const r = muc instanceof Element ? muc.getBoundingClientRect() : muc;
      const sv = this.svg.getBoundingClientRect();
      const k = Math.min(sv.width / KHUNG.w, sv.height / KHUNG.h) || 1;   // svg chưa có kích thước → coi như 1:1
      const ox = sv.left + (sv.width - KHUNG.w * k) / 2, oy = sv.top + (sv.height - KHUNG.h * k) / 2;
      tx = (r.left + r.width / 2 - ox) / k - s.x;
      ty = (r.top + r.height / 2 - oy) / k - s.y - DOI_Y;
    }
    if (!muc) ty = (screen ? this.#shoulderY() : VAI.R.y) - 6;
    if (!Number.isFinite(tx) || !Number.isFinite(ty)) { tx = 380; ty = (screen ? this.#shoulderY() : VAI.R.y) - 6; }      // đích chưa có kích thước (chưa gắn vào trang): chỉ ngang sang phải
    const ben = tx < HONG.x ? 'L' : 'R', v = screen ? { x: this.#shoulderX(ben), y: this.#shoulderY() } : VAI[ben];
    const goc = Math.atan2(ty - v.y, tx - v.x) * 180 / Math.PI;
    const bat = clamp(chuanHoaGoc(ben === 'L' ? goc - 90 : 90 - goc), -15, 172);
    const dau = clamp((tx - HONG.x) * 0.05, -10, 10);
    const nhinX = clamp((tx - HONG.x) * 0.02, -3, 3), nhinY = clamp((ty - 88) * 0.02, -2.5, 2.5);
    return { ben, bat, dau, nhinX, nhinY };
  }
  shine(muc = null, hold = 2) {
    const t = this.tl(), s = this.s, screen = RigSVG.SCREEN_AIM;
    if (!screen) this.#openUp(t);
    const { ben, bat, dau, nhinX, nhinY } = this.#aimOf(muc);
    const batK = 'bat' + ben, cangK = 'cang' + ben;
    this.shineAim = { target: muc, side: ben };
    t.set(s, { ['tay' + ben]: 'nam', ['gadget' + ben]: 5 }, 0.05);
    if (screen) t.to(s, { ['aim' + ben]: 1, duration: 0.3, ease: 'sine.inOut' }, 0.1);
    t.to(s, { [batK]: bat, [cangK]: 0, than: ben === 'L' ? 1.5 : -1.5, dau, nhinX, nhinY, cuoi: 0.1, chum: 0.2, duration: 0.45, ease: 'sine.out' }, 0.05);
    t.to(s, { [batK]: bat + 4, duration: hold * 0.3, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.5);
    this.#khep(t, 0.45, 0.5 + hold);
    return t;
  }
  point(muc = null) {
    const t = this.tl(), s = this.s, screen = RigSVG.SCREEN_AIM;
    if (!screen) this.#openUp(t);
    const { ben, bat, dau, nhinX, nhinY } = this.#aimOf(muc);
    const tay = 'tay' + ben, batK = 'bat' + ben, cangK = 'cang' + ben;
    t.set(s, { [tay]: 'nam' }, 0);
    if (screen) t.to(s, { ['aim' + ben]: 1, duration: 0.3, ease: 'sine.inOut' }, 0.1);        // góc chỉ là góc trên màn hình, giữ nguyên hướng đang quay
    t.to(s, { [batK]: -3, [cangK]: -35, duration: 0.15, ease: 'power1.in' }, 0);          // rút tay lấy đà
    t.to(s, { [batK]: bat, [cangK]: 0, than: ben === 'L' ? 2.5 : -2.5, vai: bat > 90 ? -3 : 0,
              dau, nhinX, nhinY, cuoi: 0.6, mieng: 0.2, mayL: 0.5, mayR: 0.5,
              duration: 0.4, ease: 'back.out(1.3)' }, 0.15);
    t.set(s, { [tay]: 'chi' }, 0.3);
    t.to(s, { [cangK]: ben === 'L' ? 4 : 4, dauY: 3, duration: 0.18, ease: 'power2.out' }, 0.75)   // nhấn "kia kìa"
     .to(s, { [cangK]: 0, dauY: 0, duration: 0.25, ease: 'power2.inOut' }, 0.93);
    this.#khep(t, 0.55, 1.5);
    return t;
  }
  present() {
    const t = this.tl(), s = this.s;
    const arms = ['L', 'R'].filter((side) => !(this.holds[side] && s['item' + side] > 0.5));
    this.#stage(t, arms);
    const pose = (values) => Object.fromEntries(arms.flatMap((side) => [['bat' + side, values[side][0]], ['cang' + side, values[side][1]]]));
    t.set(s, Object.fromEntries(arms.map((side) => ['tay' + side, 'mo'])), 0);
    t.to(s, { ...pose({ L: [8, -75], R: [8, -75] }), dauY: 1, duration: 0.25, ease: 'power2.in' }, 0); // gom trước ngực
    t.to(s, { ...pose({ L: [40, 72], R: [46, 76] }), than: 2, dau: 6, dauX: 3,
              mayL: 0.7, mayR: 0.7, cuoi: 0.9, mieng: 0.3, nhinX: 1.5,
              duration: 0.5, ease: 'back.out(1.2)' }, 0.25);                       // mở ra
    const lead = arms.includes('R') ? 'R' : arms[0];
    t.to(s, { ...(lead ? { ['bat' + lead]: 54, ['cang' + lead]: 84 } : {}), dau: 8, duration: 0.3, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.95); // nhấn
    this.#chop(t, 1.2);
    this.#khep(t, 0.55, 1.65);
    return t;
  }
  nod() {
    const t = this.tl(), s = this.s, N = this.NGHI;
    t.to(s, { cuoi: 0.7, mayL: 0.3, mayR: 0.3, duration: 0.2 }, 0);
    for (let i = 0; i < 2; i++) {
      const a = i * 0.5;
      t.to(s, { dauY: 15, dau: N.dau + 1.5, nhinY: 2, than: N.than + 2.2, vai: N.vai + 2.5, duration: 0.2, ease: 'power2.out' }, a)
       .to(s, { dauY: 0, dau: N.dau, nhinY: 0, than: N.than, vai: N.vai, duration: 0.3, ease: 'power2.inOut' }, a + 0.2);
    }
    this.#chop(t, 0.55);
    this.#khep(t, 0.35, 1.05);
    return t;
  }
  shake() {
    const t = this.tl(), s = this.s;
    t.to(s, { cuoi: -0.1, mieng: 0, mayL: -0.4, mayR: -0.4, duration: 0.2 }, 0);
    const bien = [-16, 16, -13, 10, -5];           // lắc đủ rộng để thấy ở cỡ toàn thân
    bien.forEach((d, i) => {
      t.to(s, { dauX: d, dau: -d * 0.4, nhinX: -d * 0.3, duration: 0.18, ease: 'sine.inOut' }, i * 0.18);
    });
    t.to(s, { dauX: 0, dau: 0, nhinX: 0, duration: 0.2, ease: 'power2.out' }, bien.length * 0.18);
    this.#khep(t, 0.35, 1.15);
    return t;
  }
  cheer({ narrow = false } = {}) {
    const t = this.tl(), s = this.s;
    this.#openUp(t);
    const busy = (side) => this.holds[side] && s['item' + side] > 0.5;
    const up = {};
    const [upper, fore, pump] = narrow ? [70, 108, 14] : [122, 6, 26];
    for (const side of ['L', 'R']) if (!busy(side)) { up['bat' + side] = upper; up['cang' + side] = fore; }
    t.set(s, Object.fromEntries(['L', 'R'].filter((side) => !busy(side)).map((side) => ['tay' + side, narrow ? 'nam' : 'xoe'])), 0);
    t.to(s, { ...Object.fromEntries(Object.keys(up).map((key) => [key, key.startsWith('bat') ? -4 : 24])), dauY: 3, duration: 0.14, ease: 'power1.in' }, 0);     // lấy đà
    t.to(s, { ...up, vai: -5, dau: -3, dauY: 0, cuoi: 1, mieng: 0.55, mayL: 0.9, mayR: 0.9, duration: 0.36, ease: 'back.out(1.6)' }, 0.14);
    const hop = s.seat > 0.5 ? 0 : -16;                                            // y âm là lên
    for (let i = 0; i < 2; i++) {
      t.to(s, { y: hop, duiL: 0, duiR: 0, duration: 0.17, ease: 'power2.out' }, 0.42 + i * 0.42)
       .to(s, { y: 0, duration: 0.2, ease: 'power2.in' }, 0.59 + i * 0.42);
      for (const key of Object.keys(up).filter((name) => name.startsWith('cang'))) t.to(s, { [key]: narrow ? fore + pump : pump, duration: 0.17, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.42 + i * 0.42);
    }
    this.#chop(t, 0.9);
    this.#khep(t, 0.5, 1.4, { y: 0 });
    return t;
  }
  shrug() {
    const t = this.tl(), s = this.s;
    this.#openUp(t);
    t.set(s, { tayL: 'mo', tayR: 'mo' }, 0);
    t.to(s, { vai: 2, batL: 4, batR: 4, duration: 0.15, ease: 'power1.in' }, 0);    // hạ vai lấy đà
    t.to(s, { vai: -9, batL: 38, batR: 38, cangL: 112, cangR: 112, dau: 7, dauX: 2,
              mayL: 1, mayR: 1, cuoi: -0.4, mieng: 0.06, nhinX: 1, nhinY: -1,
              duration: 0.4, ease: 'back.out(1.5)' }, 0.15);
    t.to(s, { vai: -7, dau: 5, duration: 0.55, ease: 'sine.inOut' }, 0.6);           // giữ, buông nhẹ
    this.#chop(t, 0.9);
    this.#khep(t, 0.5, 1.2);
    return t;
  }
  #dam(t, at, h, ben, tay = 1, goiCao = 1, arms = null) {
    const s = this.s, L = ben === 'L';
    const goi = L ? 'nhacL' : 'nhacR';
    t.to(s, { [goi]: goiCao, y: -5 * goiCao, than: (L ? 2 : -2) * goiCao, dauY: -1, duration: h * 0.5, ease: 'power2.out' }, at);
    t.to(s, { [goi]: 0, y: 0, dauY: 1.5, duration: h * 0.5, ease: 'power2.in' }, at + h * 0.5);
    t.to(s, { vungL: (L ? -1 : 1) * tay, vungR: (L ? 1 : -1) * tay, vai: -tay,
              duration: h * 0.9, ease: 'sine.inOut' }, at + h * 0.1);
    if (arms) for (const side of ['L', 'R']) {
      if (this.holds[side] && s['item' + side] > 0.5) continue;                // tay cầm đồ đứng yên
      const [upper, fore] = side === ben ? arms.back : arms.front;
      t.to(s, { ['bat' + side]: upper, ['cang' + side]: fore, duration: h * 0.9, ease: 'sine.inOut' }, at + h * 0.1);
    }
    return at + h;
  }
  march(buoc = 6) {
    const t = this.tl(), h = 0.38;
    let at = 0;
    t.set(this.s, { tayL: 'nam', tayR: 'nam' }, 0);
    t.to(this.s, { cuoi: 0.6, mayL: 0.3, mayR: 0.3, duration: 0.2 }, 0);
    for (let i = 0; i < buoc; i++) at = this.#dam(t, at, h, i % 2 ? 'R' : 'L', 1, 1, { front: [22, -78], back: [5, -10] });
    this.#khep(t, 0.4, at);
    return t;
  }
  stroll(buoc = 6) {
    const t = this.tl(), h = 0.54;
    let at = 0;
    t.to(this.s, { cuoi: 0.45, duration: 0.25 }, 0);
    for (let i = 0; i < buoc; i++) at = this.#dam(t, at, h, i % 2 ? 'R' : 'L', 0.3, 0.5, { front: [15, -20], back: [7, -4] });      // tay buông, đung đưa nhẹ; gối nhấc thấp, nhịp chậm
    this.#khep(t, 0.4, at);
    return t;
  }
  stepInPlace(buoc = 6) {
    const t = this.tl(), h = 0.42;
    let at = 0;
    for (let i = 0; i < buoc; i++) at = this.#dam(t, at, h, i % 2 ? 'R' : 'L', 0, 0.85);
    this.#khep(t, 0.35, at);
    return t;
  }
  walkForward(buoc = 8) {
    const t = this.tl(), s = this.s, h = 0.38, T = buoc * h;
    t.set(s, { co: 0.42, y: -150, mo: 0, tayL: 'nam', tayR: 'nam' }, 0);
    t.to(s, { mo: 1, duration: 0.3 }, 0);
    t.to(s, { co: 1, y: 0, duration: T, ease: 'power1.in' }, 0);     // càng gần càng lớn nhanh (phối cảnh)
    t.to(s, { cuoi: 0.7, duration: 0.3 }, 0);
    let at = 0;
    for (let i = 0; i < buoc; i++) at = this.#dam(t, at, h, i % 2 ? 'R' : 'L');
    this.#khep(t, 0.45, at);
    return t;
  }
  walkAway(buoc = 8) {
    const t = this.tl(), s = this.s, h = 0.38, T = buoc * h;
    t.set(s, { tayL: 'nam', tayR: 'nam' }, 0);
    t.to(s, { co: 0.4, y: -150, duration: T, ease: 'power1.out' }, 0);
    t.to(s, { mo: 0, duration: 0.35 }, T - 0.35);
    let at = 0;
    for (let i = 0; i < buoc; i++) at = this.#dam(t, at, h, i % 2 ? 'R' : 'L');
    this.#khep(t, 0.3, at, { co: 0.4, y: -150, mo: 0 });        // khép tư thế nhưng vẫn ở xa và ẩn
    return t;
  }
  static EXPRESSIONS = {
    happy:     { cuoi: 1, mieng: 0.5, mayL: 0.55, mayR: 0.55, matY: 0.18, dau: -3, dauY: -1 },
    sad:       { cuoi: -0.85, mieng: 0, mayL: 0.75, mayR: 0.75, matY: 0.3, dau: 5, dauY: 5, nhinY: 1.6, vai: 3 },
    surprised: { cuoi: 0, mieng: 0.72, chum: 0.6, mayL: 1, mayR: 1, matY: -0.16, dauY: -3, vai: -3 },
    angry:     { cuoi: -0.6, mieng: 0.12, mayL: -0.9, mayR: -0.9, matY: 0.22, dau: 0, dauY: 2, than: 1.5 },
    thinking:  { cuoi: 0.1, mieng: 0, chum: 0.25, mayL: 0.7, mayR: -0.2, nhinX: 2.2, nhinY: -1.8, dau: 6, dauX: 2 },
    laughing:  { cuoi: 1, mieng: 0.85, mayL: 0.75, mayR: 0.75, matY: 0.6, dau: -4, dauY: -2, vai: -2 },        // mắt híp, miệng há
    worried:   { cuoi: -0.5, mieng: 0.14, mayL: 0.95, mayR: 0.95, matY: 0.06, dau: 3, dauY: 2, nhinY: 0.6, vai: 2 },
    confused:  { cuoi: -0.15, mieng: 0.08, mayL: 0.9, mayR: -0.45, dau: -8, dauX: -2, nhinX: -1.6, nhinY: -0.8 },  // một mày nhướn, đầu nghiêng
    tired:     { cuoi: -0.3, mieng: 0, mayL: 0.15, mayR: 0.15, matY: 0.5, dau: 4, dauY: 6, nhinY: 1.2, vai: 4 },   // mắt sụp, vai xệ
    crying:    { cuoi: -0.9, mieng: 0.4, chum: 0.2, mayL: 0.95, mayR: 0.95, matY: 0.7, dau: 3, dauY: 5, vai: 4, khoc: 1 },   // mắt nhắm tịt, miệng mếu, nước mắt
    embarrassed: { cuoi: 0.35, mieng: 0.04, mayL: 0.7, mayR: 0.7, matY: 0.15, dau: 6, dauY: 3, nhinX: 1.6, nhinY: 1, doMa: 1, moHoi: 1 },   // cười ngượng, liếc đi, má đỏ, giọt mồ hôi
    sleepy:    { cuoi: 0, mieng: 0, mayL: 0.1, mayR: 0.1, matY: 0.72, dau: 6, dauY: 7, nhinY: 1, vai: 3 },              // mắt díp, đầu gục, ngáp
  };
  express(name = 'happy', hold = 1.2) {
    const face = RigSVG.EXPRESSIONS[name];
    if (!face) throw new Error(`[character] no expression "${name}" (available: ${Object.keys(RigSVG.EXPRESSIONS).join(', ')})`);
    const t = this.tl(), s = this.s, into = name === 'surprised' ? 0.16 : 0.32, N = this.NGHI;
    t.to(s, { ...face, duration: into, ease: name === 'surprised' ? 'back.out(2.2)' : 'power2.out' }, 0);
    const standing = s.seat < 0.5, free = ['L', 'R'].filter((side) => !(this.holds[side] && s['item' + side] > 0.5));
    const arm = (side, upper, fore, at, d, ease = 'power2.out') => t.to(s, { ['bat' + side]: upper, ['cang' + side]: fore, duration: d, ease }, at);
    if (name === 'happy') {                                   // nhún người một cái, vai nhấc
      if (standing) t.to(s, { y: -15, duration: 0.18, ease: 'power2.out' }, 0.05).to(s, { y: 0, duration: 0.2, ease: 'power2.in' }, 0.23);
      if (standing && into + hold >= 0.7) t.to(s, { y: -6, duration: 0.12, ease: 'power2.out' }, 0.43).to(s, { y: 0, duration: 0.14, ease: 'power2.in' }, 0.55);      // nhịp nảy thứ hai, chỉ khi còn kịp trước lúc khép
      t.to(s, { vai: -5, duration: 0.2, ease: 'power2.out' }, 0.05).to(s, { vai: -1, duration: 0.4, ease: 'sine.inOut' }, 0.3);
      if (into + hold >= 1.06) t.to(s, { dau: face.dau + 7, duration: 0.3, ease: 'sine.inOut' }, 0.45).to(s, { dau: face.dau, duration: 0.3, ease: 'sine.inOut' }, 0.75);
    } else if (name === 'surprised') {                        // giật mình: người bật lên, hai tay bung ra
      if (standing) t.to(s, { y: -5, duration: 0.12, ease: 'power2.out' }, 0).to(s, { y: 0, duration: 0.25, ease: 'power2.inOut' }, 0.12);
      for (const side of free) { t.set(s, { ['tay' + side]: 'mo' }, 0); arm(side, 26, 30, 0, into + 0.06, 'back.out(1.8)'); }
    } else if (name === 'thinking' && free.length) {          // đưa tay lên cằm
      const side = this.#freeHand();
      if (free.includes(side)) { t.set(s, { ['tay' + side]: 'mo' }, 0.05); arm(side, 34, -146, 0.05, 0.45, 'power2.inOut'); }
    } else if (name === 'angry') {                            // nắm tay, tay gồng xuống
      for (const side of free) { t.set(s, { ['tay' + side]: 'nam' }, 0.1); arm(side, 16, -8, 0, 0.3); }
      t.to(s, { vai: -3, duration: 0.3, ease: 'power2.out' }, 0);
    } else if (name === 'tired') {                            // thở dài: phồng ngực rồi xệ vai
      t.to(s, { tho: 1, duration: 0.45, ease: 'sine.inOut' }, 0).to(s, { tho: 0, vai: face.vai + 2, dauY: face.dauY + 2, duration: 0.6, ease: 'sine.inOut' }, 0.45);
      for (const side of free) arm(side, N['bat' + side] - 3, Math.abs(N['cang' + side]) > 40 ? N['cang' + side] : -6, 0.4, 0.6, 'sine.inOut');
    } else if (name === 'sad') {
      t.to(s, { than: N.than + 1.5, duration: 0.5, ease: 'sine.inOut' }, 0);
    } else if (name === 'crying') {                           // nấc: vai giật lên theo nhịp, nước mắt chảy xuống má
      const sobs = Math.max(2, Math.round(hold / 0.45));
      for (let n = 0; n < sobs; n++) t.to(s, { vai: face.vai - 4, dauY: face.dauY - 2, duration: 0.14, ease: 'power2.out' }, into + n * 0.45).to(s, { vai: face.vai, dauY: face.dauY, duration: 0.3, ease: 'sine.inOut' }, into + n * 0.45 + 0.14);
      t.fromTo(s, { khocY: 0 }, { khocY: 1, duration: Math.max(0.6, hold * 0.8), ease: 'power1.in', immediateRender: false }, into);
    } else if (name === 'sleepy') {                           // ngáp: miệng há to, mắt nhắm, rồi gật gù
      t.to(s, { mieng: 1, chum: 0.45, matY: 1, tho: 1, dauY: face.dauY - 6, vai: face.vai - 4, duration: 0.45, ease: 'sine.inOut' }, into)
       .to(s, { mieng: 0, chum: 0, matY: face.matY, tho: 0, dauY: face.dauY, vai: face.vai, duration: 0.45, ease: 'sine.inOut' }, into + 1.55);
      if (hold > 2.4) t.to(s, { dauY: face.dauY + 12, dau: face.dau + 5, duration: 0.45, ease: 'sine.in', yoyo: true, repeat: 1 }, into + 2.05);      // gật gù
    }
    if (name === 'laughing') {
      const beats = Math.max(1, 2 * Math.round(hold / 0.3) - 1);
      t.to(s, { dauY: face.dauY + 9, vai: face.vai + 7, tho: 1, duration: 0.13, ease: 'sine.inOut', yoyo: true, repeat: beats }, into);
      if (standing) t.to(s, { y: -4, duration: 0.13, ease: 'sine.inOut', yoyo: true, repeat: beats }, into);
    }
    else if (!['surprised', 'crying', 'sleepy'].includes(name) && hold > 0.8) { this.blinkTo = face.matY || 0; this.#chop(t, into + hold * 0.5); this.blinkTo = 0; }      // ngạc nhiên thì không chớp mắt
    this.#khep(t, 0.4, into + hold);
    return t;
  }
  turn(direction = 'right', hold = 1.5, amount = 0.55) {
    const t = this.tl(), s = this.s, side = direction === 'left' ? -1 : 1;
    t.to(s, { huong: side * clamp(amount, 0, 1), nhinX: side * 1.2, duration: 0.4, ease: 'power2.inOut' }, 0);
    if (hold > 1) this.#chop(t, 0.4 + hold * 0.5);
    this.#khep(t, 0.4, 0.4 + hold);
    return t;
  }
  centerX() {
    const frame = this.svg.getBoundingClientRect();
    const scale = Math.min(frame.width / KHUNG.w, frame.height / KHUNG.h) || 1;
    return frame.left + frame.width / 2 + this.s.x * scale;
  }
  face(target = 'right', amount = 0.55) {
    let side = target === 'left' ? -1 : target === 'front' ? 0 : 1;
    if (target && typeof target === 'object') {
      const box = target.getBoundingClientRect ? target.getBoundingClientRect() : null;
      const dx = (typeof target.centerX === 'function' ? target.centerX() : box.left + box.width / 2) - this.centerX();
      side = Math.abs(dx) < 1 ? 0 : dx < 0 ? -1 : 1;
    }
    const t = this.tl(), s = this.s, to = side * clamp(amount, 0, 1);
    t.to(s, { nhinX: side * 1.6, duration: 0.2, ease: 'power2.out' }, 0);          // mắt đi trước
    this.#khep(t, 0.4, 0.05, { huong: to });
    return t;
  }
  hideItem(side = 'R') { return this.#toggleItem(side, 0); }
  showItem(side = 'R') { return this.#toggleItem(side, 1); }
  #toggleItem(side, value) {
    const t = this.tl(), s = this.s, keep = {};
    if (side !== 'R') keep.itemL = value;
    if (side !== 'L') keep.itemR = value;
    const acting = (side === 'both' ? ['L', 'R'] : [side]).filter((k) => this.holds[k] && (s['item' + k] > 0.5) !== (value > 0.5));
    if (!acting.length) return this.#khep(t, 0.25, 0, keep);
    for (const k of acting) {
      if (value > 0.5) t.set(s, { ['tay' + k]: 'nam' }, 0);
      t.to(s, { ['bat' + k]: -12, ['cang' + k]: -4, ['carry' + k]: 0, duration: 0.3, ease: 'power2.inOut' }, 0);
      t.to(s, { ['item' + k]: value, duration: 0.13 }, 0.22);
    }
    t.to(s, { dauY: 2.5, nhinY: 1.2, duration: 0.3, ease: 'sine.inOut' }, 0);            // liếc xuống theo tay
    this.#khep(t, 0.38, 0.36, keep);
    return t;
  }
  setItem(side, draw, { shown = true } = {}) {
    if (side !== 'L' && side !== 'R') throw new Error(`[character] setItem(side, …): side must be 'L' or 'R', got ${JSON.stringify(side)}`);
    if (typeof draw !== 'function') throw new Error('[character] setItem(side, draw): draw must be a function returning SVG');
    this.nv = { ...this.nv, ['heldItem' + side]: draw };
    const carry = { ['bat' + side]: 14, ['cang' + side]: -85, ['tay' + side]: 'nam' };
    const free = side === 'L' && !this.holds.R && this.NGHI.cangR < -40 ? { batR: NGHI.batR, cangR: NGHI.cangR, tayR: 'mo' } : {};
    this.NGHI = Object.freeze({ ...this.NGHI, ...carry, ...free, ['item' + side]: shown ? 1 : 0 });
    this.#dungLai();
    Object.assign(this.s, free, shown ? carry : { ['bat' + side]: NGHI['bat' + side], ['cang' + side]: NGHI['cang' + side], ['tay' + side]: 'mo' }, { ['item' + side]: shown ? 1 : 0 });
    this.apDung();
    return this;
  }
  #towards(target, side) {
    if (target === 'left') return -1;
    if (target === 'right') return 1;
    if (target && typeof target.centerX === 'function') { const dx = target.centerX() - this.centerX(); if (Math.abs(dx) > 1) return dx < 0 ? -1 : 1; }
    else if (target && target.getBoundingClientRect) { const box = target.getBoundingClientRect(), dx = box.left + box.width / 2 - this.centerX(); if (Math.abs(dx) > 1) return dx < 0 ? -1 : 1; }
    return side === 'L' ? -1 : 1;
  }
  #reach(t, side, dir, at, target = null) {
    const s = this.s, N = this.NGHI, own = (side === 'R') === (dir > 0), aimed = own && target ? this.#meetAngles(target, side, 0.5) : null;
    const [upper, fore] = aimed ? [aimed.bat, aimed.cang] : own ? [44, 56] : [28, -124];
    t.to(s, { ['bat' + side]: upper, ['cang' + side]: fore, than: N.than - dir * 4, dau: N.dau + dir * 3, nhinX: dir * 1.6, cuoi: 0.8, mayL: 0.4, mayR: 0.4,
              duration: 0.42, ease: 'power2.out' }, at);
  }
  handOver(target = null, side = 'auto') {
    const s = this.s, held = ['R', 'L'].filter((k) => this.holds[k] && s['item' + k] > 0.5), k = side === 'auto' ? held[0] : side;
    if (!k || !held.includes(k)) throw new Error('[character] handOver: this character is not holding an item' + (side === 'auto' ? '' : ` in hand ${side}`) + ' — give it one with heldItemL / heldItemR, or createCharacter(host, { id, items: { R: "cup" } })');
    const t = this.tl(), dir = this.#towards(target, k);
    this.#stage(t, [k]);
    t.to(s, { ['bat' + k]: this.NGHI['bat' + k] - 3, ['carry' + k]: 0, duration: 0.12, ease: 'sine.in' }, 0);            // lấy đà
    this.#reach(t, k, dir, 0.12, target);
    t.to(s, { ['item' + k]: 0, duration: 0.15 }, 0.62);                                                // món đồ rời tay
    t.set(s, { ['tay' + k]: 'mo' }, 0.7);
    this.#khep(t, 0.45, 0.88, { ['item' + k]: 0 });
    return t;
  }
  take(source = null, side = 'auto') {
    const s = this.s, stored = ['R', 'L'].filter((k) => this.holds[k] && s['item' + k] <= 0.5), k = side === 'auto' ? stored[0] : side;
    if (!k || !stored.includes(k)) throw new Error('[character] take: this character has no put-away item to receive' + (side === 'auto' ? '' : ` in hand ${side}`) + ' — create it with createCharacter(host, { id, items: { R: "cup" }, itemsHidden: true })');
    const t = this.tl(), dir = this.#towards(source, k);
    this.#stage(t, [k]);
    t.set(s, { ['tay' + k]: 'mo', ['carry' + k]: 0 }, 0);
    this.#reach(t, k, dir, 0.12, source);
    t.set(s, { ['tay' + k]: 'nam' }, 0.62);
    t.to(s, { ['item' + k]: 1, duration: 0.15 }, 0.62);                                                // món đồ vào tay
    this.#khep(t, 0.45, 0.88, { ['item' + k]: 1 });
    return t;
  }
  drink(side = 'auto') {
    const t = this.tl(), s = this.s, N = this.NGHI;
    const held = ['R', 'L'].filter((k) => this.holds[k] && s['item' + k] > 0.5), k = side === 'auto' ? held[0] || this.#freeHand() : side, m = k === 'L' ? -1 : 1;
    if (Math.abs(s.huong) > 0.02) t.to(s, { huong: 0, duration: 0.3, ease: 'sine.inOut' }, 0);
    t.set(s, { ['tay' + k]: 'nam' }, 0);
    t.to(s, { ['carry' + k]: 0, duration: 0.15 }, 0);
    t.to(s, { ['bat' + k]: 10, ['cang' + k]: -155, vai: N.vai - 5, dau: N.dau + m * 4, dauX: m * 3, dauY: 5, mieng: 0.3, chum: 0.6, nhinY: 1.5, duration: 0.42, ease: 'power2.out' }, 0);
    t.to(s, { ['itemTilt' + k]: 30, dauY: 9, matY: 0.7, duration: 0.3, ease: 'sine.inOut' }, 0.42);                                   // nghiêng cốc, nhắm mắt uống
    t.to(s, { ['itemTilt' + k]: 0, dauY: 3, matY: 0, duration: 0.28, ease: 'sine.inOut' }, 1.0);
    t.to(s, { cuoi: 1, mieng: 0.2, chum: 0, mayL: 0.5, mayR: 0.5, duration: 0.2 }, 1.2);                                              // "à…"
    this.#khep(t, 0.5, 1.35);
    return t;
  }
  static PAY_ZOOM = 1.55;           // điện thoại / thẻ phóng to khi quét — mặt lưng máy, dấu tick đọc được ở cảnh trung
  static PAY_SCAN_GAP = 14;         // quét QR: tâm điện thoại lệch khỏi tâm mã QR chừng này đơn vị về phía người cầm — che nửa mã, không chạm máy quẹt thẻ bên cạnh
  static CASH_ZOOM = 1.4;
  static COUNT_NOTES = 4;           // số tờ đếm sang tay kia
  static COUNT_EVERY = 0.62;        // giây mỗi tờ
  static STAMP_ZOOM = 1.35;
  static STAMP_PRESS = 0.75;        // giây ấn con dấu xuống thẻ (giữ nguyên)
  static POUR_SECONDS = 1.9;        // giây rót (mức nước dâng từ 0 tới đầy)
  static POUR_TIP = 42;             // độ nghiêng bình lúc rót
  static WIPE_LOOP = 1.15;          // giây mỗi vòng lau
  static DESK_TURN = 0.1;           // quay nhẹ về người kia: quá 0,1 thì tay GẦN bị thả xuôi dần (xem `hangNear` trong apDung) — hai tay cùng làm việc trước ngực
  static FACE_COUNTER = 0.1;        // thân quay tối đa (đơn vị `huong`) khi làm việc ở quầy — như GESTURE_TURN
  #heldWith(selector, side = 'auto', stowed = false) {
    const s = this.s, has = (k, shown) => this.holds[k] && (shown ? s['item' + k] > 0.5 : s['item' + k] <= 0.5) && this.el['item' + k] && this.el['item' + k].querySelector(selector);
    if (side === 'L' || side === 'R') return has(side, true) || (stowed && has(side, false)) ? side : null;
    return ['R', 'L'].find((k) => has(k, true)) || (stowed ? ['R', 'L'].find((k) => has(k, false)) : null) || null;
  }
  #spinDown(k, pose) { const d = 90 - (k === 'R' ? 90 - pose.bat - pose.cang : 90 + pose.bat + pose.cang); return chuanHoaGoc(k === 'R' ? d : -d); }
  #spot39(patch, el, local = [0, 0]) {
    const s = this.s;
    if (!el || !el.getScreenCTM || !this.svg.getScreenCTM || !this.svg.getScreenCTM()) return null;
    const was = Object.fromEntries(Object.keys(patch).map((key) => [key, s[key]]));
    Object.assign(s, patch);
    try {
      this.apDung();
      const q = new DOMPoint(local[0], local[1]).matrixTransform(this.svg.getScreenCTM().inverse().multiply(el.getScreenCTM()));
      return Number.isFinite(q.x) && Number.isFinite(q.y) ? { x: q.x - s.x, y: q.y - (s.y || 0) - DOI_Y } : null;
    } catch (error) { return null; } finally { Object.assign(s, was); this.apDung(); }
  }
  #deskLift39(top, lowest, mine) {
    const p = top ? this.#lookPoint(top) : null;
    if (!p) return 0;
    return clamp(p.y - 12 * this.nv.coThan - lowest, -Math.max(0, lowest - (mine.L.y + 16 * this.nv.coThan)), 0);
  }
  #faceOf39(anchor, name, turnThem = 0.2) {
    const pair = this.#pair(anchor, name), o = pair.other;
    return { pair, face: pair.back(RigSVG.#screenGeo(o, pair.them, o.#poseGeo({ huong: -pair.dir * turnThem })).face) };
  }
  payByQR(target = null, hold = 1.4, { side = 'auto' } = {}) { return this.#pay39('payByQR', target, hold, side); }
  payByCard(target = null, hold = 1.2, { side = 'auto' } = {}) { return this.#pay39('payByCard', target, hold, side); }
  #pay39(name, target, hold, side) {
    const qr = name === 'payByQR', s = this.s, N = this.NGHI, k = this.#heldWith(qr ? '[data-back]' : '[data-card]', side, true);
    if (!k) throw new Error(`[character] ${name}: the character is not holding ${qr ? 'a phone' : 'a bank card'}${side === 'L' || side === 'R' ? ' in hand ' + side : ''} — give it one: createCharacter(host, { id, items: { R: "${qr ? 'phone' : 'card'}" } })`);
    if (!(Number.isFinite(hold) && hold > 0 && hold <= 8)) throw new Error(`[character] ${name}: hold must be a number of seconds between 0 and 8, got ${JSON.stringify(hold)}`);
    const t = this.tl(), c = this.nv.coThan, cB = this.nv.coBanTay || 1, z = RigSVG.PAY_ZOOM, m = k === 'L' ? -1 : 1;
    const huong = clamp(s.huong, -RigSVG.FACE_COUNTER, RigSVG.FACE_COUNTER), mine = this.#poseGeo({ huong });
    const spot = this.#lookPoint(target) || { x: HONG.x + m * 52 * c, y: mine[k].y + 34 * c };
    const toward = Math.sign(spot.x - HONG.x) || m;
    const at = qr ? { x: spot.x - toward * RigSVG.PAY_SCAN_GAP * c, y: spot.y + 3 * c } : { x: spot.x - toward * 9 * c, y: spot.y + 4 * c };
    const rise = (qr ? 5 : 11) * z * cB, lift = 15 * c;
    const hit = this.#palmTo(k, { x: at.x, y: at.y + rise }, mine), ready = this.#palmTo(k, { x: at.x - toward * 18 * c, y: at.y + rise + lift }, mine), off = this.#palmTo(k, { x: at.x - toward * 8 * c, y: at.y + rise + 6 * c }, mine);
    const look = this.#lookAngles(spot, { huong });
    const gaze = { ...look, cuoi: 0.5, mayL: 0.3, mayR: 0.3 };
    const stowed = s['item' + k] <= 0.5;
    if (stowed) { t.set(s, { ['tay' + k]: 'nam' }, 0); t.to(s, { ['item' + k]: 1, duration: 0.15 }, 0); }          // đang cất: lấy ra
    this.#stage(t, [k]);
    t.to(s, { huong, ['carry' + k]: 0, ['aim' + k]: 1, ['itemBack' + k]: qr ? 1 : 0, duration: 0.3, ease: 'sine.inOut' }, 0);
    t.to(s, { ['bat' + k]: ready.bat, ['cang' + k]: ready.cang, ['itemZoom' + k]: z, than: N.than + toward * 2.5, ...gaze, duration: 0.5, ease: 'power2.out' }, 0.05);
    let at1 = 0.6;
    if (qr) t.to(s, { ['bat' + k]: hit.bat, ['cang' + k]: hit.cang, duration: 0.4, ease: 'power2.inOut' }, at1);
    else {
      t.to(s, { ['bat' + k]: hit.bat, ['cang' + k]: hit.cang, duration: 0.3, ease: 'power2.in' }, at1);
      t.to(s, { ['bat' + k]: off.bat, ['cang' + k]: off.cang, duration: 0.2, ease: 'power2.out' }, at1 + 0.4);
      t.to(s, { ['bat' + k]: hit.bat, ['cang' + k]: hit.cang, duration: 0.25, ease: 'power2.in' }, at1 + 0.75);
      at1 += 0.5;
    }
    const scanned = at1 + 0.45 + hold;
    for (let a = at1 + 0.45; a + 0.3 < scanned; a += 0.3) t.to(s, { ['cang' + k]: hit.cang + (a % 0.6 < 0.3 ? 1.2 : -1.2), duration: 0.15, ease: 'sine.inOut', yoyo: true, repeat: 1 }, a);
    t.to(s, { ting: 1, duration: 0.2, ease: 'back.out(2.2)' }, scanned);
    t.to(s, { cuoi: 1, mieng: 0.2, mayL: 0.55, mayR: 0.55, duration: 0.25 }, scanned + 0.05);
    t.to(s, { dauY: 6, duration: 0.25, ease: 'sine.inOut' }, scanned + 0.3).to(s, { dauY: 0, duration: 0.3, ease: 'sine.inOut' }, scanned + 0.7);
    this.#chop(t, scanned + 0.5);
    const end = scanned + 1.15;                       // tick giữ ≥ 1 s trước khi hạ máy
    t.to(s, { ting: 0, duration: 0.2 }, end - 0.05);
    this.#khep(t, 0.5, end, stowed ? { ['item' + k]: 0 } : {});
    return t;
  }
  #drawTools39() {
    const e = this.el, s = this.s;
    for (const side of ['L', 'R']) {
      const box = e['gadget' + side], kind = Math.round(s['gadget' + side]);
      const tool = box && kind >= 20 && kind <= 23 ? [...box.children].find((child) => +child.getAttribute('data-gadget') === kind) : null;
      if (tool && kind === 20) {
        const folded = clamp(s['fold' + side] || 0, 0, 1) >= 0.5;
        tool.querySelector('[data-spread]').style.display = folded ? 'none' : '';
        tool.querySelector('[data-folded]').style.display = folded ? '' : 'none';
      }
      if (tool && kind === 22) {
        const tip = s['tip' + side] || 0, len = s['pour' + side] || 0, r = tip * RAD, stream = tool.querySelector('[data-stream]');
        tool.querySelector('[data-pitcher]').setAttribute('transform', `${side === 'L' ? 'scale(-1 1) ' : ''}rotate(${(-tip).toFixed(2)} 0 10)`);       // tay trái: vòi quay sang phải (về phía thân)
        stream.style.display = len > 0.5 ? '' : 'none';
        if (len > 0.5) {
          const x = (side === 'L' ? -1 : 1) * (-31 * Math.cos(r) - 9.5 * Math.sin(r)), y = 10 + 31 * Math.sin(r) - 9.5 * Math.cos(r);
          stream.querySelector('[data-flow]').setAttribute('d', `M ${x.toFixed(2)} ${(y - 1).toFixed(2)} L ${x.toFixed(2)} ${(y + len).toFixed(2)}`);
          stream.querySelector('[data-flowlight]').setAttribute('d', `M ${(x - 0.6).toFixed(2)} ${(y + 1).toFixed(2)} L ${(x - 0.6).toFixed(2)} ${(y + len - 1).toFixed(2)}`);
          const splash = stream.querySelector('[data-splash]');
          splash.style.display = len > 6 ? '' : 'none';
          splash.setAttribute('transform', `translate(${x.toFixed(2)} ${(y + len).toFixed(2)})`);
        }
      }
      if (tool && kind === 23) {
        const n = Math.round(clamp(s['fan' + side] || 0, 0, 5));
        for (const note of tool.querySelectorAll('[data-n]')) note.style.display = +note.getAttribute('data-n') <= n ? '' : 'none';
      }
      const item = e['item' + side];
      if (!item) continue;
      const ting = item.querySelector('[data-ting]');
      if (ting) { const f = clamp(s.ting || 0, 0, 1.3); ting.style.display = f > 0.02 && s['item' + side] > 0.5 ? '' : 'none'; ting.setAttribute('transform', `translate(0 10) scale(${f.toFixed(3)}) translate(0 -10)`); }
      const stamp = item.querySelector('[data-stampink]');
      if (stamp) stamp.style.display = stamp.getAttribute('data-stampink') === 'always' || (s['ink' + side] || 0) > 0.5 ? '' : 'none';
      const cup = item.querySelector('[data-cup]');
      if (cup) {
        const brew = clamp(s['brew' + side] || 0, 0, 1), full = cup.hasAttribute('data-full') ? 1 : 0, open = cup.getAttribute('data-cup') === 'open' || brew > 0, f = brew > 0 ? brew : full;
        const body = cup.querySelector('[data-cupbody]'), level = cup.querySelector('[data-level]'), sleeve = cup.querySelector('[data-sleeve]'), lid = cup.querySelector('[data-lid]');
        body.setAttribute('fill', open ? '#e3f1f7' : body.getAttribute('data-cupbody')); body.setAttribute('fill-opacity', open ? '0.6' : '1');
        sleeve.style.display = open ? 'none' : ''; lid.style.display = open ? 'none' : '';
        const top = 13 - f * 28, half = (y) => 6.5 + (13 - y) / 30 * 2;
        level.style.display = open && f > 0.01 ? '' : 'none';
        if (open && f > 0.01) level.setAttribute('d', `M ${(-half(top)).toFixed(2)} ${top.toFixed(2)} L ${half(top).toFixed(2)} ${top.toFixed(2)} L 6.5 13 Q 0 15 -6.5 13 Z`);
      }
    }
  }
  desk39Probe() {
    const e = this.el, s = this.s, out = { ting: null, ink: null, spot: null, stamp: null, stream: null, mouth: null, cup: null, cloth: null, level: 0, notes: 0 };
    for (const side of ['L', 'R']) {
      const item = e['item' + side], shown = item && this.holds[side] && s['item' + side] > 0.5;
      if (shown) {
        const q = (sel) => item.querySelector(sel);
        out.ting = out.ting || q('[data-ting]'); out.ink = out.ink || q('[data-stampink]'); out.spot = out.spot || q('[data-stampspot]');
        out.mouth = out.mouth || q('[data-mouth]'); out.cup = out.cup || q('[data-cupbody]');
        if (q('[data-cup]')) { const brew = clamp(s['brew' + side] || 0, 0, 1); out.level = Math.max(out.level, brew > 0 ? brew : q('[data-cup]').hasAttribute('data-full') ? 1 : 0); }
      }
      const kind = Math.round(s['gadget' + side] || 0), box = e['gadget' + side], tool = box && kind >= 20 && kind <= 23 ? [...box.children].find((child) => +child.getAttribute('data-gadget') === kind) : null;
      if (!tool) continue;
      if (kind === 20) out.cloth = tool;
      if (kind === 21) out.stamp = tool.querySelector('rect:last-of-type');
      if (kind === 22) out.stream = tool.querySelector('[data-flow]');
      if (kind === 23) out.notes = Math.round(clamp(s['fan' + side] || 0, 0, 5));
    }
    return out;
  }
  static get CHANGE_AT() { return 0.6 + RigSVG.COUNT_NOTES * RigSVG.COUNT_EVERY + 1.05; }
  static get STAMP_GIVE_AT() { return 1.35 + RigSVG.STAMP_PRESS + 1.4; }       // `stampCard(other)`: giây trao thẻ (sau khi ngắm dấu)
  #give39(t, k, other, at, face) {
    const s = this.s, N = this.NGHI, dir = this.#towards(other, k);
    t.to(s, { ['carry' + k]: 0, duration: 0.1 }, at);
    this.#reach(t, k, dir, at + 0.12, other);
    if (face) t.to(s, { ...face, duration: 0.35, ease: 'power2.inOut' }, at);
    t.to(s, { ['item' + k]: 0, duration: 0.15 }, at + 0.62);
    t.set(s, { ['tay' + k]: 'mo' }, at + 0.7);
    this.#khep(t, 0.45, at + 0.88, { ['item' + k]: 0, ...(face || {}) });
  }
  #takeLater39(name, giver, selector, at, zoom) {
    const s = this.s, N = this.NGHI, stored = ['R', 'L'].filter((k) => this.holds[k] && s['item' + k] <= 0.5 && this.el['item' + k] && this.el['item' + k].querySelector(selector)), k = stored[0];
    if (!k) throw new Error(`[character] ${name}: this character has no put-away ${selector === '[data-cash]' ? 'banknotes' : 'stamp card'} to receive — createCharacter(host, { id, items: { R: "${selector === '[data-cash]' ? 'cash' : 'stampcard'}" }, itemsHidden: true })`);
    const { pair, face } = this.#faceOf39(giver, name), dir = pair.dir, t = this.tl(), huong = dir * RigSVG.DESK_TURN;
    const watch = this.#lookAngles({ x: face.x, y: face.y + 1.9 * 64 * pair.other.nv.coDau * pair.other.nv.coThan * pair.tu / pair.u }, { huong, up: RigSVG.PAIR_UP }), eyes = this.#lookAngles(face, { huong, up: RigSVG.PAIR_UP });
    this.#stage(t, [k]);
    t.to(s, { huong, ...watch, cuoi: 0.5, duration: 0.45, ease: 'sine.inOut' }, 0.05);
    t.set(s, { ['tay' + k]: 'mo', ['carry' + k]: 0 }, at);
    t.to(s, { ...eyes, duration: 0.3 }, at - 0.1);
    this.#reach(t, k, dir, at + 0.12, giver);
    const handScale = (rig, side) => { const m = rig.el['coTay' + side] && rig.el['coTay' + side].getScreenCTM(); return m ? Math.hypot(m.a, m.b) : 1; };
    const giverSide = ['R', 'L'].find((side) => pair.other.holds[side] && pair.other.el['item' + side].querySelector(selector)) || 'R';
    t.set(s, { ['tay' + k]: 'nam', ['itemZoom' + k]: zoom * handScale(pair.other, giverSide) / (handScale(this, k) || 1) }, at + 0.62);
    t.to(s, { ['item' + k]: 1, duration: 0.15 }, at + 0.62);
    t.to(s, { dauY: 6, cuoi: 1, duration: 0.2, ease: 'power2.out' }, at + 1.0).to(s, { dauY: 0, duration: 0.25, ease: 'power2.inOut' }, at + 1.2);
    this.#khep(t, 0.45, at + 0.88, { ['item' + k]: 1, huong, headTurn: eyes.headTurn, headPitch: eyes.headPitch, headTilt: eyes.headTilt });
    return t;
  }
  giveChange(other, { top = null } = {}) {
    const s = this.s, N = this.NGHI, k = this.#heldWith('[data-cash]', 'auto', true);
    if (!k) throw new Error('[character] giveChange: this character is not holding banknotes — createCharacter(host, { id, items: { R: "cash" } })');
    const o = k === 'R' ? 'L' : 'R', m = k === 'L' ? -1 : 1;
    if (this.holds[o] && s['item' + o] > 0.5) throw new Error('[character] giveChange: needs a free second hand to count the notes into');
    const { pair, face } = this.#faceOf39(other, 'giveChange'), dir = pair.dir, t = this.tl(), c = this.nv.coThan, cB = this.nv.coBanTay || 1, z = RigSVG.CASH_ZOOM;
    const huong = dir * RigSVG.DESK_TURN, mine = this.#poseGeo({ huong }), base0 = mine[k].y + 44 * c + 14 * z * cB, y0 = base0 + this.#deskLift39(top, base0, mine);
    const home = this.#palmTo(k, { x: HONG.x + m * 22 * c, y: y0 }, mine), fanAt = this.#palmTo(o, { x: HONG.x - m * 22 * c, y: y0 }, mine);
    const meet = this.#palmTo(k, { x: HONG.x - m * 4 * c, y: y0 - 2 * c }, mine), join = this.#palmTo(o, { x: HONG.x + m * 14 * c, y: y0 }, mine);
    const hands = { x: HONG.x, y: y0 - 18 * c }, down = this.#lookAngles(hands, { huong });
    const spin = chuanHoaGoc(this.#spinDown(o, fanAt) + 180);                         // xấp tiền xoè LÊN trên nắm tay
    const look = this.#lookAngles(face, { huong, up: RigSVG.PAIR_UP });
    if (s['item' + k] <= 0.5) { t.set(s, { ['tay' + k]: 'nam' }, 0); t.to(s, { ['item' + k]: 1, duration: 0.15 }, 0); }          // đang cất: lấy ra
    this.#stage(t, [k, o]);
    t.set(s, { ['tay' + o]: 'nam', ['gadget' + o]: 23, ['fan' + o]: 0, ['gadgetTurn' + o]: spin }, 0.05);
    t.to(s, { huong, ['carry' + k]: 0, ['carry' + o]: 0, ['aimL']: 1, ['aimR']: 1, ['bat' + k]: home.bat, ['cang' + k]: home.cang, ['bat' + o]: fanAt.bat, ['cang' + o]: fanAt.cang, ['itemZoom' + k]: z,
              ...down, cuoi: 0.4, mayL: 0.3, mayR: 0.3, duration: 0.55, ease: 'power2.out' }, 0);
    let a = 0.6;
    for (let n = 1; n <= RigSVG.COUNT_NOTES; n++, a += RigSVG.COUNT_EVERY) {
      t.to(s, { ['bat' + k]: meet.bat, ['cang' + k]: meet.cang, duration: RigSVG.COUNT_EVERY * 0.4, ease: 'power2.inOut' }, a);
      t.set(s, { ['fan' + o]: n }, a + RigSVG.COUNT_EVERY * 0.4);
      t.to(s, { ['bat' + k]: home.bat, ['cang' + k]: home.cang, duration: RigSVG.COUNT_EVERY * 0.4, ease: 'power2.inOut' }, a + RigSVG.COUNT_EVERY * 0.45);
      t.to(s, { mieng: 0.28, duration: 0.1, ease: 'sine.out', yoyo: true, repeat: 1 }, a + 0.05);
      t.to(s, { dauY: LOOK_DOWN.head + 1.5, duration: 0.1, ease: 'sine.out', yoyo: true, repeat: 1 }, a + 0.05);
    }
    const done = a + 0.35, merged = done + 0.55;
    t.to(s, { ['bat' + o]: join.bat, ['cang' + o]: join.cang, duration: 0.5, ease: 'power2.inOut' }, done);
    t.set(s, { ['fan' + o]: 0, ['gadget' + o]: 0 }, merged);
    t.to(s, { ['bat' + o]: N['bat' + o], ['cang' + o]: N['cang' + o], duration: 0.4, ease: 'power2.inOut' }, merged);
    t.set(s, { ['tay' + o]: 'mo' }, merged + 0.1);
    t.to(s, { ...look, dauY: 0, mieng: 0, cuoi: 0.9, duration: 0.4, ease: 'power2.inOut' }, merged - 0.1);
    this.#give39(t, k, other, RigSVG.CHANGE_AT, null);
    return t;
  }
  takeChange(giver) { return this.#takeLater39('takeChange', giver, '[data-cash]', RigSVG.CHANGE_AT, RigSVG.CASH_ZOOM); }
  stampCard(other = null, { top = null } = {}) {
    const s = this.s, N = this.NGHI, k = this.#heldWith('[data-stampcard]', 'auto', true);
    if (!k) throw new Error('[character] stampCard: this character is not holding a stamp card — createCharacter(host, { id, items: { L: "stampcard" } })');
    const p = k === 'R' ? 'L' : 'R', m = k === 'L' ? -1 : 1;
    if (this.holds[p] && s['item' + p] > 0.5) throw new Error('[character] stampCard: needs a free second hand for the stamp');
    const t = this.tl(), c = this.nv.coThan, cB = this.nv.coBanTay || 1, z = RigSVG.STAMP_ZOOM;
    const pair = other ? this.#faceOf39(other, 'stampCard') : null, dir = pair ? pair.pair.dir : 0;
    const huong = pair ? dir * RigSVG.DESK_TURN : clamp(s.huong, -RigSVG.FACE_COUNTER, RigSVG.FACE_COUNTER), mine = this.#poseGeo({ huong });
    const baseCard = mine[k].y + 58 * c + 14.5 * z * cB, cardAt = { x: HONG.x + m * 12 * c, y: baseCard + this.#deskLift39(top, baseCard, mine) }, cardPose = this.#palmTo(k, cardAt, mine);
    const inkEl = this.el['item' + k].querySelector('[data-stampspot]');
    const ink = this.#spot39({ ['item' + k]: 1, ['bat' + k]: cardPose.bat, ['cang' + k]: cardPose.cang, ['aim' + k]: 1, ['carry' + k]: 0, ['itemZoom' + k]: z, huong }, inkEl, [13.5, -16])
      || { x: cardAt.x + 13.5 * z * cB, y: cardAt.y - 26 * z * cB };
    const face = 14 * cB;                                                                   // mặt con dấu cách lòng bàn tay chừng ấy (khi dụng cụ chúc thẳng xuống)
    const hover = this.#palmTo(p, { x: ink.x, y: ink.y - face - 24 * c }, mine), press = this.#palmTo(p, { x: ink.x, y: ink.y - face + 1.2 * c }, mine);
    const away = this.#palmTo(p, { x: ink.x + (m ? -m : 1) * 34 * c, y: ink.y - face - 14 * c }, mine), touch = this.#palmTo(p, { x: ink.x, y: ink.y - face }, mine);
    const spin = this.#spinDown(p, hover), look = this.#lookAngles(ink, { huong });
    const showCard = this.#lookAngles({ x: cardAt.x, y: cardAt.y - 20 * c }, { huong });
    const T = { press: 1.35, lift: 1.35 + RigSVG.STAMP_PRESS };
    const stowed = s['item' + k] <= 0.5;
    if (stowed) { t.set(s, { ['tay' + k]: 'nam' }, 0); t.to(s, { ['item' + k]: 1, duration: 0.15 }, 0); }          // đang cất: lấy ra
    this.#stage(t, [k, p]);
    t.set(s, { ['tay' + p]: 'nam', ['gadget' + p]: 21, ['gadgetTurn' + p]: spin }, 0.05);
    t.to(s, { huong, ['carry' + k]: 0, ['carry' + p]: 0, aimL: 1, aimR: 1, ['bat' + k]: cardPose.bat, ['cang' + k]: cardPose.cang, ['itemZoom' + k]: z,
              ['bat' + p]: away.bat, ['cang' + p]: away.cang, ...look, cuoi: 0.35, mayL: 0.25, mayR: 0.25, duration: 0.55, ease: 'power2.out' }, 0);
    t.to(s, { ['bat' + p]: hover.bat, ['cang' + p]: hover.cang, duration: 0.5, ease: 'power2.inOut' }, 0.6);                   // dừng trên ô trống
    t.to(s, { ['bat' + p]: touch.bat, ['cang' + p]: touch.cang, duration: 0.22, ease: 'power3.in' }, 1.15);                    // hạ xuống: chạm thẻ
    t.to(s, { ['bat' + p]: press.bat, ['cang' + p]: press.cang, dauY: LOOK_DOWN.head, than: N.than + 1.5, duration: 0.14, ease: 'power2.out' }, T.press - 0.0);    // ẤN CHẶT
    t.set(s, { ['ink' + k]: 1 }, T.press + 0.05);                                                                              // dấu in lên thẻ (con dấu đang che)
    t.to(s, { ['bat' + p]: press.bat, ['cang' + p]: press.cang + 0.4, duration: RigSVG.STAMP_PRESS - 0.14, ease: 'none' }, T.press + 0.14);     // giữ
    t.to(s, { ['bat' + p]: hover.bat, ['cang' + p]: hover.cang, dauY: 0, than: N.than, duration: 0.3, ease: 'power2.out' }, T.lift);             // nhấc lên: lộ dấu đỏ
    t.to(s, { ['bat' + p]: away.bat, ['cang' + p]: away.cang, duration: 0.4, ease: 'power2.inOut' }, T.lift + 0.45);
    t.to(s, { dauY: 5, cuoi: 0.9, duration: 0.25, ease: 'sine.inOut' }, T.lift + 0.5).to(s, { dauY: 0, duration: 0.3 }, T.lift + 0.95);
    const end = T.lift + 1.3;
    if (!other) {
      t.set(s, { ['gadget' + p]: 0, ['gadgetTurn' + p]: 0, ['tay' + p]: 'mo' }, end + 0.05);
      this.#khep(t, 0.5, end, { ['ink' + k]: 1, ...(stowed ? { ['item' + k]: 0 } : {}) });
    } else {
      t.to(s, { ['bat' + p]: N['bat' + p], ['cang' + p]: N['cang' + p], ['itemZoom' + k]: z, duration: 0.4, ease: 'power2.inOut' }, end - 0.25);
      t.set(s, { ['gadget' + p]: 0, ['gadgetTurn' + p]: 0, ['tay' + p]: 'mo' }, end + 0.2);
      this.#give39(t, k, other, RigSVG.STAMP_GIVE_AT, this.#lookAngles(pair.face, { huong, up: RigSVG.PAIR_UP }));
    }
    return t;
  }
  takeCard(giver) { return this.#takeLater39('takeCard', giver, '[data-stampcard]', RigSVG.STAMP_GIVE_AT, RigSVG.STAMP_ZOOM); }
  pourDrink({ top = null } = {}) {
    const s = this.s, N = this.NGHI, c0 = this.#heldWith('[data-cup]', 'auto', true);
    if (!c0) throw new Error('[character] pourDrink: this character is not holding a cup — createCharacter(host, { id, items: { L: "cup" } })');
    const p = c0 === 'R' ? 'L' : 'R', m = c0 === 'L' ? -1 : 1, sp = p === 'R' ? -1 : 1;             // `sp`: vòi bình quay về phía cốc (trên màn hình)
    if (this.holds[p] && s['item' + p] > 0.5) throw new Error('[character] pourDrink: needs a free second hand for the pitcher');
    const t = this.tl(), c = this.nv.coThan, cB = this.nv.coBanTay || 1, z = 1.2;
    const huong = clamp(s.huong, -RigSVG.FACE_COUNTER, RigSVG.FACE_COUNTER), mine = this.#poseGeo({ huong });
    const baseCup = mine[c0].y + 76 * c, lift = this.#deskLift39(top, baseCup, mine), cupAt = { x: HONG.x + m * 4 * c, y: baseCup + lift }, cupPose = this.#palmTo(c0, cupAt, mine);
    const mouthEl = this.el['item' + c0].querySelector('[data-mouth]');
    const mouth = this.#spot39({ ['item' + c0]: 1, ['bat' + c0]: cupPose.bat, ['cang' + c0]: cupPose.cang, ['aim' + c0]: 1, ['carry' + c0]: 0, ['itemZoom' + c0]: z, huong }, mouthEl, [0, -17])
      || { x: cupAt.x + 2 * z * cB, y: cupAt.y - 22.1 * z * cB };
    const surface = (f) => mouth.y + (38.9 - 36.4 * f) * z * cB;                           // y mặt nước khi mức nước = f (0 = đáy, 1 = miệng)
    const tip = RigSVG.POUR_TIP, r = tip * RAD, spout = [-31 * Math.cos(r) - 9.5 * Math.sin(r), 31 * Math.sin(r) - 9.5 * Math.cos(r)];
    const gap = 17 * c, palmP = { x: mouth.x - sp * Math.abs(spout[0]) * cB, y: mouth.y - gap - spout[1] * cB };
    const pourPose = this.#palmTo(p, palmP, mine), readyPose = this.#palmTo(p, { x: palmP.x + sp * -14 * c, y: palmP.y - 6 * c }, mine);
    const spin = this.#spinDown(p, pourPose), L0 = (surface(0) - (palmP.y + spout[1] * cB)) / cB, L1 = (surface(1) - (palmP.y + spout[1] * cB)) / cB;
    const look = this.#lookAngles({ x: mouth.x, y: mouth.y + 6 * c }, { huong });
    const offerAt = { x: HONG.x + m * 50 * c, y: mine[c0].y + 48 * c + lift }, offerPose = this.#palmTo(c0, offerAt, mine);
    const offerLook = this.#lookAngles({ x: offerAt.x + m * 20 * c, y: offerAt.y - 40 * c }, { huong });
    const T = { tip: 0.95, pour: 1.25 }, D = RigSVG.POUR_SECONDS, tEnd = T.pour + D;
    if (s['item' + c0] <= 0.5) { t.set(s, { ['tay' + c0]: 'nam' }, 0); t.to(s, { ['item' + c0]: 1, duration: 0.15 }, 0); }          // đang cất: lấy ra (cốc ở lại trong tay)
    this.#stage(t, [c0, p]);
    t.set(s, { ['brew' + c0]: 0, ['tay' + p]: 'nam', ['gadget' + p]: 22, ['gadgetTurn' + p]: spin, ['tip' + p]: 0, ['pour' + p]: 0 }, 0.05);
    t.to(s, { huong, ['carry' + c0]: 0, ['carry' + p]: 0, aimL: 1, aimR: 1, ['bat' + c0]: cupPose.bat, ['cang' + c0]: cupPose.cang, ['itemZoom' + c0]: z,
              ['bat' + p]: readyPose.bat, ['cang' + p]: readyPose.cang, ...look, cuoi: 0.4, mayL: 0.25, mayR: 0.25, duration: 0.6, ease: 'power2.out' }, 0);
    t.to(s, { ['bat' + p]: pourPose.bat, ['cang' + p]: pourPose.cang, ['tip' + p]: tip, dauY: LOOK_DOWN.head, duration: 0.5, ease: 'power2.inOut' }, T.tip - 0.3);   // nghiêng bình trên miệng cốc
    t.to(s, { ['pour' + p]: L0, duration: 0.18, ease: 'power1.out' }, T.pour - 0.05);                                        // nước bắt đầu chảy
    t.to(s, { ['pour' + p]: L1, ['brew' + c0]: 1, duration: D, ease: 'none' }, T.pour);                                      // dâng dần tới đầy
    t.to(s, { ['tip' + p]: tip + 6, duration: D, ease: 'sine.inOut' }, T.pour);
    t.to(s, { ['pour' + p]: 0, ['tip' + p]: 0, duration: 0.25, ease: 'power2.in' }, tEnd);                                    // dựng bình, dòng nước dứt
    t.to(s, { ['bat' + p]: readyPose.bat, ['cang' + p]: readyPose.cang, dauY: 0, duration: 0.4, ease: 'power2.inOut' }, tEnd + 0.1);
    t.to(s, { ['bat' + p]: N['bat' + p], ['cang' + p]: N['cang' + p], duration: 0.4, ease: 'power2.inOut' }, tEnd + 0.5);
    t.set(s, { ['gadget' + p]: 0, ['gadgetTurn' + p]: 0, ['tay' + p]: 'mo' }, tEnd + 0.9);
    const offer = tEnd + 0.45;
    t.to(s, { ['bat' + c0]: offerPose.bat, ['cang' + c0]: offerPose.cang, ...offerLook, cuoi: 1, mieng: 0.2, mayL: 0.55, mayR: 0.55, duration: 0.5, ease: 'power2.inOut' }, offer);
    t.to(s, { dauY: 6, duration: 0.25, ease: 'sine.inOut' }, offer + 0.7).to(s, { dauY: 0, mieng: 0, duration: 0.3, ease: 'sine.inOut' }, offer + 1.15);
    this.#khep(t, 0.55, offer + 1.55, { ['brew' + c0]: 1, ['item' + c0]: 1 });
    return t;
  }
  wipeCounter(hold = 2, target = null) {
    if (!(Number.isFinite(hold) && hold >= 0.8 && hold <= 12)) throw new Error(`[character] wipeCounter: hold must be a number of seconds between 0.8 and 12, got ${JSON.stringify(hold)}`);
    const s = this.s, N = this.NGHI, busy = (side) => this.holds[side] && s['item' + side] > 0.5;
    const k = this.#freeHand(), o = k === 'R' ? 'L' : 'R', m = k === 'L' ? -1 : 1;
    if (busy(k)) throw new Error('[character] wipeCounter: needs a free hand for the cloth');
    const t = this.tl(), c = this.nv.coThan, cB = this.nv.coBanTay || 1;
    const huong = clamp(s.huong, -RigSVG.FACE_COUNTER, RigSVG.FACE_COUNTER), mine = this.#poseGeo({ huong });
    const top = this.#lookPoint(target) || { x: HONG.x + m * 28 * c, y: mine[k].y + 66 * c };
    const rx = 24 * c, ry = 7 * c, below = 14 * cB;                                           // khăn nằm dưới nắm tay: tâm khăn cách lòng bàn tay chừng ấy
    const centre = { x: top.x, y: top.y - below };
    const at = (th) => this.#palmTo(k, { x: centre.x + rx * Math.cos(th), y: centre.y + ry * Math.sin(th) }, mine);
    const first = at(0), spin = this.#spinDown(k, first), look = this.#lookAngles(top, { huong });
    const loops = Math.max(1, hold / RigSVG.WIPE_LOOP), steps = Math.round(loops * 12), seg = hold / steps;
    const lean = Math.sign(top.x - HONG.x) || m;
    this.#stage(t, [k]);
    t.set(s, { ['tay' + k]: 'nam', ['gadget' + k]: 20, ['gadgetTurn' + k]: spin, ['fold' + k]: 0 }, 0.05);
    t.to(s, { huong, ['carry' + k]: 0, ['bat' + k]: first.bat, ['cang' + k]: first.cang, ...look, dauY: Math.max(look.dauY || 0, LOOK_DOWN.head), than: N.than + lean * 3, cuoi: 0.25, mayL: 0.2, mayR: 0.2, duration: 0.55, ease: 'power2.out' }, 0);
    for (let n = 1; n <= steps; n++) {
      const pose = at(2 * Math.PI * n / 12);
      t.to(s, { ['bat' + k]: pose.bat, ['cang' + k]: pose.cang, duration: seg, ease: 'none' }, 0.55 + (n - 1) * seg);
    }
    const wiped = 0.55 + hold;
    t.to(s, { than: N.than, duration: 0.3 }, wiped);
    const chest = this.#palmTo(k, { x: HONG.x + m * 8 * c, y: mine[k].y + 40 * c }, mine), help = this.#palmTo(o, { x: HONG.x - m * 12 * c, y: mine[k].y + 38 * c }, mine);
    const upright = chuanHoaGoc(this.#spinDown(k, chest) + 90);
    t.to(s, { ['bat' + k]: chest.bat, ['cang' + k]: chest.cang, ['gadgetTurn' + k]: upright, dauY: LOOK_DOWN.head - 2, duration: 0.5, ease: 'power2.inOut' }, wiped);
    t.set(s, { ['tay' + o]: 'xoe' }, wiped + 0.2);
    t.to(s, { aimL: 1, aimR: 1, ['bat' + o]: help.bat, ['cang' + o]: help.cang, duration: 0.45, ease: 'power2.out' }, wiped + 0.15);
    t.to(s, { ['fold' + k]: 0.5, ['bat' + o]: help.bat - 6, duration: 0.3, ease: 'sine.inOut' }, wiped + 0.75);
    t.to(s, { ['fold' + k]: 1, ['bat' + o]: help.bat, duration: 0.3, ease: 'sine.inOut' }, wiped + 1.15);
    const tuck = this.#palmTo(k, { x: HONG.x + m * 34 * c, y: mine[k].y + 74 * c }, mine);
    t.to(s, { ['bat' + o]: N['bat' + o], ['cang' + o]: N['cang' + o], dauY: 0, duration: 0.4, ease: 'power2.inOut' }, wiped + 1.55);
    t.set(s, { ['tay' + o]: 'mo' }, wiped + 1.7);
    t.to(s, { ['bat' + k]: tuck.bat, ['cang' + k]: tuck.cang, duration: 0.45, ease: 'power2.inOut' }, wiped + 1.6);
    t.set(s, { ['gadget' + k]: 0, ['gadgetTurn' + k]: 0, ['fold' + k]: 0, ['tay' + k]: 'mo' }, wiped + 2.1);                 // khăn nhét vào thắt lưng, trong tay vừa hạ xuống
    this.#khep(t, 0.45, wiped + 2.15);
    return t;
  }
  write(dur = 1.2) {
    const t = this.tl(), s = this.s, N = this.NGHI;
    const held = ['L', 'R'].filter((k) => this.holds[k] && s['item' + k] > 0.5), pad = held[0] || 'L', pen = pad === 'L' ? 'R' : 'L', m = pen === 'L' ? -1 : 1;
    this.#openUp(t);
    if (!held.length) { t.set(s, { ['tay' + pad]: 'mo' }, 0); t.to(s, { ['bat' + pad]: 14, ['cang' + pad]: -85, duration: 0.3, ease: 'power2.out' }, 0); }
    t.set(s, { ['tay' + pen]: 'chi' }, 0.1);
    t.to(s, { ['bat' + pen]: 20, ['cang' + pen]: -104, dauY: 7, dau: N.dau - m * 4, nhinY: 2.4, nhinX: -m * 1.2, mayL: 0.2, mayR: 0.2, cuoi: 0.3, duration: 0.35, ease: 'power2.out' }, 0);
    const strokes = Math.max(2, Math.round(dur / 0.15));
    for (let n = 0; n < strokes; n++) {
      t.to(s, { ['cang' + pen]: -104 + (n % 2 ? 4 : -5) - (n % 8 < 4 ? 0 : 6), ['bat' + pen]: 20 + (n % 2 ? 1.5 : -1.5), duration: dur / strokes, ease: 'sine.inOut' }, 0.38 + n * dur / strokes);
    }
    if (dur > 0.8) this.#chop(t, 0.38 + dur * 0.6);
    this.#khep(t, 0.45, 0.42 + dur);
    return t;
  }
  #phoneHand(side = 'auto') {
    if (side === 'L' || side === 'R') return side;
    const held = ['R', 'L'].filter((k) => this.holds[k] && this.s['item' + k] > 0.5);
    return held.find((k) => this.el['item' + k].querySelector('[data-back]')) || held[0] || this.#freeHand();
  }
  #talkInto(t, text, dur, at, mood) {
    const s = this.s, tone = this.#tone(mood), soAm = this.#soAm(text, dur), nhip = dur / soAm, talk = gsap.timeline();
    t.to(s, { ...tone.start, duration: 0.2 }, at);
    this.#khauHinh(talk, soAm, nhip, tone.corner);
    t.add(talk, at);
    t.to(s, { mieng: 0, duration: 0.15 }, at + dur);
  }
  call(text = null, dur = 2.4, { mood = null, side = 'auto' } = {}) {
    const t = this.tl(), s = this.s, k = this.#phoneHand(side), held = this.holds[k] && s['item' + k] > 0.5, was = s['phone' + k];
    if (Math.abs(s.huong) > 0.02) t.to(s, { huong: 0, duration: 0.3, ease: 'sine.inOut' }, 0);
    if (held) t.to(s, { ['phone' + k]: 1, ['carry' + k]: 0, vai: this.NGHI.vai - 3, nhinX: (k === 'L' ? 1 : -1) * 1.2, duration: was >= 1 ? 0.01 : 0.5, ease: 'power2.inOut' }, 0);
    else {
      const m = k === 'L' ? -1 : 1;
      t.set(s, { ['tay' + k]: 'nam' }, 0);
      t.to(s, { ['bat' + k]: CALL_POSE[0], ['cang' + k]: CALL_POSE[1], ['aim' + k]: 1, dau: this.NGHI.dau + m * CALL_TILT, dauX: m * CALL_TILT * 0.4, duration: 0.5, ease: 'power2.inOut' }, 0);
    }
    const at = 0.55;
    if (text) this.#talkInto(t, text, dur, at, mood);
    else {
      const nods = Math.max(1, Math.round(dur / 0.9));
      for (let n = 0; n < nods; n++) {
        const a = at + 0.15 + n * dur / nods;
        t.to(s, { dauY: 3, mieng: 0.12, duration: 0.22, ease: 'sine.out' }, a).to(s, { dauY: 0, mieng: 0, duration: 0.3, ease: 'sine.inOut' }, a + 0.22);
      }
      t.to(s, { nhinY: 0.8, mayL: mood ? 0 : 0.25, mayR: mood ? 0 : 0.25, duration: 0.3 }, at);
    }
    if (dur > 1.2) this.#chop(t, at + dur * 0.5);
    this.#khep(t, 0.5, at + dur, held ? { ['phone' + k]: was } : {});
    return t;
  }
  phoneUp(side = 'auto') {
    const t = this.tl(), s = this.s, k = this.#phoneHand(side);
    if (!(this.holds[k] && s['item' + k] > 0.5)) throw new Error('[character] phoneUp: the character is not holding anything in hand ' + k + ' — give it a phone: createCharacter(host, { id, items: { R: "phone" } })');
    t.to(s, { ['phone' + k]: 1, ['carry' + k]: 0, duration: 0.5, ease: 'power2.inOut' }, 0);
    t.to(s, { nhinX: (k === 'L' ? 1 : -1) * 1.2, duration: 0.3 }, 0.1);
    return this.#khep(t, 0.3, 0.5, { ['phone' + k]: 1 });
  }
  phoneDown() {
    const t = this.tl();
    return this.#khep(t, 0.5, 0, { phoneL: 0, phoneR: 0 });
  }
  showPhone(hold = 1.8, { side = 'auto', zoom = 2.6 } = {}) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#phoneHand(side), m = k === 'L' ? -1 : 1;
    if (!(this.holds[k] && s['item' + k] > 0.5)) throw new Error('[character] showPhone: the character is not holding anything in hand ' + k + ' — give it a phone: createCharacter(host, { id, items: { R: "phone" } })');
    this.#stage(t, [k]);
    t.to(s, { ['carry' + k]: 0, duration: 0.15 }, 0);
    t.to(s, { ['bat' + k]: SHOW_POSE[0], ['cang' + k]: SHOW_POSE[1], ['itemZoom' + k]: zoom, dau: N.dau - m * 4, dauX: -m * 2, nhinX: m * 1.4, cuoi: 1, mayL: 0.5, mayR: 0.5,
              duration: 0.5, ease: 'back.out(1.4)' }, 0);
    t.to(s, { ['itemTilt' + k]: 6, duration: 0.18, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.5);
    t.to(s, { nhinX: 0, duration: 0.3 }, 0.9);                 // liếc sang màn hình rồi nhìn lại người xem
    if (hold > 1) this.#chop(t, 0.5 + hold * 0.6);
    this.#khep(t, 0.5, 0.5 + hold);
    return t;
  }
  static SIGN_FONT = [44, 34, 27];        // cỡ chữ tối đa (đơn vị khung) cho bảng 1 / 2 / 3 dòng
  static SIGN_PAD = 12;                   // lề chữ trong bảng
  static SIGN_GRIP = 6;                   // lòng bàn tay nằm vào trong mép bảng chừng ấy (nắm tay đè lên mép)
  static SIGN_MIN = 130; static SIGN_MAX = 260; static SIGN_NARROW = 170;  // bề ngang bảng (đơn vị khung, người lớn — trẻ con theo tầm với)
  static SIGN_TILT = 4;                   // độ nghiêng tấm bảng lúc giơ (hai tay lệch nhau)
  static SIZE_GAP = { small: 44, medium: 130, big: 250 };   // `showSize`: khe giữa hai lòng bàn tay (đơn vị khung, người lớn)
  static SELFIE_AT = [1.9, 0.9];         // `takeSelfie`: lòng bàn tay cầm máy ở cách giữa mặt 1,6 bán kính mặt ra ngoài, 0,55 bán kính LÊN TRÊN — máy ngang đỉnh đầu
  static SELFIE_ZOOM = 1.7;               // điện thoại phóng to lúc chụp (thấy rõ trong tay)
  static STRETCH_POSE = [146, 34];        // `yawnStretch`: bắp tay giơ chữ V, cẳng tay gập vào một chút — nắm tay ngang trán, ngoài đầu
  #reachOut(k, p, geo, low = false) {
    const c = this.nv.coThan, a = DAI.canhTay * this.nv.daiCanhTay * c, b = DAI.cangTay * this.nv.daiCangTay * c, deg = 180 / Math.PI;
    const sh = geo[k], out = k === 'L' ? -1 : 1, hand = 10 * c;
    let wx = p.x, wy = p.y, res = null;
    for (let n = 0; n < 3; n++) {
      const d = clamp(Math.hypot(wx - sh.x, wy - sh.y), Math.abs(a - b) + 1, a + b - 0.5), phi = Math.atan2(wy - sh.y, wx - sh.x) * deg;
      const alpha = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)) * deg;
      const ex = (u) => sh.x + a * Math.cos(u / deg);
      const ey = (u) => Math.sin(u / deg), pick = low ? ey(phi + alpha) >= ey(phi - alpha) : out * (ex(phi + alpha) - ex(phi - alpha)) >= 0;      // `low`: khuỷu THẤP (tay ôm trước ngực), không thì khuỷu ra ngoài
      const phiU = pick ? phi + alpha : phi - alpha, exU = ex(phiU), eyU = sh.y + a * Math.sin(phiU / deg);
      const phiF = Math.hypot(wx - sh.x, wy - sh.y) > a + b - 0.5 ? phiU : Math.atan2(wy - eyU, wx - exU) * deg;
      res = { bat: clamp(chuanHoaGoc(k === 'R' ? 90 - phiU : phiU - 90), -60, 172), cang: chuanHoaGoc(k === 'R' ? phiU - phiF : phiF - phiU), dir: phiF };
      wx = p.x - Math.cos(phiF / deg) * hand; wy = p.y - Math.sin(phiF / deg) * hand;
    }
    return res;
  }
  #signEntry(text, color, maxW) {
    const lines = (Array.isArray(text) ? text : String(text).split(/\n|\s*\|\s*/)).map((line) => String(line).trim()).filter(Boolean);
    if (!lines.length || lines.length > 3) throw new Error(`[character] holdSign: text must be 1–3 short lines (split with "\\n" or "|"), got ${JSON.stringify(text)}`);
    const longest = Math.max(...lines.map((line) => [...line].length)), pad = RigSVG.SIGN_PAD;
    const minW = Math.min(RigSVG.SIGN_MIN, maxW);
    const font = Math.max(14, Math.min(RigSVG.SIGN_FONT[lines.length - 1], (maxW - 2 * pad) / (longest * 0.58)));
    const w = clamp(longest * 0.58 * font + 2 * pad, minW, maxW), h = lines.length * font * 1.16 + 2 * pad;
    if (color !== null && !HEX_COLOR.test(String(color))) throw new Error(`[character] holdSign: color must be a hex colour such as "#2f9e8f", got ${JSON.stringify(color)}`);
    const fill = color || '#ffffff', dark = (() => { const c = fill.length === 4 ? fill.replace(/^#(.)(.)(.)$/, '#$1$1$2$2$3$3') : fill, v = parseInt(c.slice(1), 16);
      return ((v >> 16) * 0.299 + ((v >> 8) & 255) * 0.587 + (v & 255) * 0.114) < 150; })();
    const entry = { lines, font: +font.toFixed(2), w: +w.toFixed(2), h: +h.toFixed(2), fill, ink: dark ? '#ffffff' : '#16303a', edge: color ? chinhSang(fill, -0.35) : '#1f8a70' };
    this.signs = this.signs || [];
    const key = JSON.stringify(entry), found = this.signs.findIndex((item) => JSON.stringify(item) === key);
    if (found >= 0) return { n: found + 1, entry: this.signs[found] };
    this.signs.push(entry);
    return { n: this.signs.length, entry };
  }
  redrawSign() { if (this.s && (this.s.sign > 0.02 || this.s.flash > 0.02)) this.#drawSign39(); }
  #drawSign39() {
    const e = this.el, s = this.s;
    if (!e || !this.svg) return;
    const sign = e.sign39 || (e.sign39 = this.svg.querySelector('#' + this.id + '-sign')), flash = e.flash39 || (e.flash39 = this.svg.querySelector('#' + this.id + '-flash'));
    const ref = e.signRef39 || (e.signRef39 = this.svg.querySelector('#' + this.id + '-signRef')), rm = ref && ref.getCTM(), inv = rm ? rm.inverse() : null;
    const palm = (k) => { const m = e['coTay' + k] && e['coTay' + k].getCTM(); return m && inv ? new DOMPoint(0, 9).matrixTransform(inv.multiply(m)) : null; };
    if (sign) {
      const k = clamp(s.sign, 0, 1), r = (this.signs || [])[Math.round(s.signN) - 1], a = palm('L'), b = palm('R');
      if (!r || k < 0.02 || !a || !b) sign.style.display = 'none';
      else {
        const card = sign.firstElementChild;
        if (sign.getAttribute('data-n') !== String(Math.round(s.signN))) {
          card.innerHTML = `<rect x="${-r.w / 2}" y="${-r.h / 2}" width="${r.w}" height="${r.h}" rx="9" fill="${r.fill}" stroke="${r.edge}" stroke-width="4.5"/>`
            + `<rect x="${-r.w / 2 + 6}" y="${-r.h / 2 + 6}" width="${r.w - 12}" height="${r.h - 12}" rx="6" fill="none" stroke="${r.edge}" stroke-width="1.2" opacity=".55"/>`
            + r.lines.map((line, n) => `<text data-sign-line="${n}" x="0" y="${((n - (r.lines.length - 1) / 2) * r.font * 1.16 + r.font * 0.36).toFixed(2)}" font-family="Arial, Helvetica, sans-serif" font-size="${r.font}" font-weight="700" fill="${r.ink}" text-anchor="middle" data-layout-ignore="">${line.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</text>`).join('');
          sign.setAttribute('data-n', String(Math.round(s.signN)));
        }
        const cx = (a.x + b.x) / 2, cy = (a.y + b.y) / 2, turn = clamp(Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI, -25, 25), size = 0.55 + 0.45 * k;
        card.setAttribute('transform', `translate(${cx.toFixed(2)} ${cy.toFixed(2)}) rotate(${turn.toFixed(2)}) scale(${size.toFixed(3)})`);
        card.style.opacity = Math.min(1, k * 2).toFixed(2);
        for (const hand of sign.querySelectorAll('[data-sign-hand]')) {
          const el = this.svg.querySelector('#' + this.id + '-tay' + hand.getAttribute('data-sign-hand')), m = el && el.getCTM && el.getCTM();
          if (!m || !inv) continue;
          const q = inv.multiply(m);
          hand.setAttribute('transform', `matrix(${[q.a, q.b, q.c, q.d, q.e, q.f].map((v) => v.toFixed(4)).join(' ')})`);
        }
        sign.style.display = '';
      }
    }
    if (flash) {
      const k = clamp(s.flash, 0, 1), side = this.selfieSide, p = side && k > 0.02 ? palm(side) : null;
      if (!p) flash.style.display = 'none';
      else {
        flash.setAttribute('transform', `translate(${p.x.toFixed(1)} ${(p.y - 26 * this.nv.coThan).toFixed(1)}) scale(${(0.5 + 0.7 * k).toFixed(3)})`);
        flash.style.opacity = k.toFixed(2);
        flash.style.display = '';
      }
    }
  }
  holdSign(text = 'Hello!', hold = 2, { color = null, narrow = false } = {}) {
    if (!(Number.isFinite(hold) && hold > 0)) throw new Error(`[character] holdSign: hold must be a number of seconds > 0, got ${JSON.stringify(hold)}`);
    const t = this.tl(), s = this.s, N = this.NGHI, keep = this.#stowBoth(t), geo = this.#poseGeo({ huong: 0 });
    this.#faceFront(t);
    const face = geo.face, arm = (DAI.canhTay * this.nv.daiCanhTay + DAI.cangTay * this.nv.daiCangTay) * this.nv.coThan * 0.88;
    const top = face.y + face.r * 0.92, guessH = 80 * this.nv.coThan, cy0 = top + guessH / 2;
    const reachX = (geo.R.x - HONG.x) + Math.sqrt(Math.max(0, arm * arm - (cy0 - geo.R.y) ** 2));
    const { n, entry } = this.#signEntry(text, color, Math.min(narrow ? RigSVG.SIGN_NARROW : RigSVG.SIGN_MAX, 2 * (reachX + RigSVG.SIGN_GRIP)));
    const cy = top + entry.h / 2, half = entry.w / 2 - RigSVG.SIGN_GRIP;
    const pose = (y, tilt = 0) => { const L = this.#reachOut('L', { x: HONG.x - half, y: y + tilt }, geo), R = this.#reachOut('R', { x: HONG.x + half, y: y - tilt }, geo);
      return { batL: L.bat, cangL: L.cang, batR: R.bat, cangR: R.cang }; };
    const low = pose(geo.hip.y - 6 * this.nv.coThan), up = pose(cy), tilted = pose(cy, RigSVG.SIGN_TILT), back = pose(cy, -RigSVG.SIGN_TILT * 0.6);
    t.set(s, { tayL: 'nam', tayR: 'nam', signN: n }, 0.02);
    t.to(s, { aimL: 1, aimR: 1, carryL: 0, carryR: 0, duration: 0.25, ease: 'sine.inOut' }, 0);
    t.to(s, { ...low, dauY: 3, nhinY: 1.2, duration: 0.32, ease: 'power2.inOut' }, 0);
    t.to(s, { sign: 1, duration: 0.22, ease: 'power2.out' }, 0.24);
    t.to(s, { ...up, dauY: 0, nhinY: 0, cuoi: 1, mieng: 0.3, mayL: 0.6, mayR: 0.6, duration: 0.45, ease: 'back.out(1.5)' }, 0.42);
    t.to(s, { ...tilted, dau: N.dau - 5, duration: 0.3, ease: 'sine.inOut' }, 0.9).to(s, { ...back, duration: 0.3, ease: 'sine.inOut' }, 1.2);
    this.#lookTo(t, { x: HONG.x, y: cy }, 0.9, { d: 0.3, huong: 0 });
    this.#lookTo(t, null, 1.35, { d: 0.3, huong: 0 });
    t.to(s, { mieng: 0.15, dau: N.dau + 3, duration: 0.3, ease: 'sine.inOut' }, 1.35);
    const U = 0.87 + Math.max(hold, 1.2);
    if (hold > 1.4) this.#chop(t, 1.7);
    t.to(s, { ...low, dau: N.dau, cuoi: 0.6, mieng: 0, duration: 0.4, ease: 'power2.inOut' }, U);
    t.to(s, { sign: 0, duration: 0.16, ease: 'power2.in' }, U + 0.3);
    this.#khep(t, 0.45, U + 0.46, keep);
    return t;
  }
  showSize(size = 'medium', hold = 1.4, { narrow = false } = {}) {
    const gap0 = typeof size === 'number' ? size : RigSVG.SIZE_GAP[size];
    if (!(Number.isFinite(gap0) && gap0 > 0)) throw new Error(`[character] showSize: size must be 'small', 'medium', 'big' or a number of frame units > 0, got ${JSON.stringify(size)}`);
    if (!(Number.isFinite(hold) && hold > 0)) throw new Error(`[character] showSize: hold must be a number of seconds > 0, got ${JSON.stringify(hold)}`);
    const t = this.tl(), s = this.s, N = this.NGHI, keep = this.#stowBoth(t), geo = this.#poseGeo({ huong: 0 }), c = this.nv.coThan;
    this.#faceFront(t);
    const arm = (DAI.canhTay * this.nv.daiCanhTay + DAI.cangTay * this.nv.daiCangTay) * c;
    const big = gap0 > 160, y = big ? geo.R.y + 10 * c : geo.R.y + 26 * c;
    const most = 2 * ((geo.R.x - HONG.x) + Math.sqrt(Math.max(0, (arm * 0.86) ** 2 - (y - geo.R.y) ** 2)));
    const gap = Math.min(gap0 * c, most, narrow ? 150 * c : Infinity);       // khung dọc: khe hẹp — hai bàn tay còn trong khung
    const pose = (g) => { const L = this.#reachOut('L', { x: HONG.x - g / 2, y }, geo, !big), R = this.#reachOut('R', { x: HONG.x + g / 2, y }, geo, !big);
      return { batL: L.bat, cangL: L.cang, batR: R.bat, cangR: R.cang }; };
    const at = pose(gap), wide = pose(gap * 1.12 + 4 * c), small = gap < 40 * c;
    t.set(s, { tayL: 'mo', tayR: 'mo' }, 0.02);
    t.to(s, { aimL: 1, aimR: 1, carryL: 0, carryR: 0, duration: 0.25, ease: 'sine.inOut' }, 0);
    t.to(s, { ...at, mayL: 0.8, mayR: 0.8, cuoi: 0.6, mieng: small ? 0.1 : 0.45, chum: small ? 0.5 : 0.3, duration: 0.45, ease: 'back.out(1.4)' }, 0);
    for (let i = 0; i < 2; i++) t.to(s, { ...wide, dauY: 3, duration: 0.17, ease: 'sine.out' }, 0.5 + i * 0.4).to(s, { ...at, dauY: 0, duration: 0.2, ease: 'sine.inOut' }, 0.67 + i * 0.4);
    this.#lookTo(t, { x: HONG.x, y }, 0.15, { d: 0.3, huong: 0 });
    this.#lookTo(t, null, 0.5 + Math.max(0.6, hold * 0.45), { d: 0.3, huong: 0 });
    const end = 0.45 + Math.max(hold, 1.1);
    if (hold > 1.2) this.#chop(t, end - 0.35);
    this.#khep(t, 0.45, end, keep);
    return t;
  }
  takeSelfie(hold = 1.6, { with: partner = null, side = 'auto' } = {}) {
    if (!(Number.isFinite(hold) && hold > 0)) throw new Error(`[character] takeSelfie: hold must be a number of seconds > 0, got ${JSON.stringify(hold)}`);
    const s = this.s, N = this.NGHI, isPhone = (k) => this.holds[k] && this.el['item' + k] && this.el['item' + k].querySelector('[data-back]');
    const k = side === 'L' || side === 'R' ? side : ['R', 'L'].find((x) => isPhone(x) && s['item' + x] > 0.5) || ['R', 'L'].find(isPhone);
    if (!k || !isPhone(k)) throw new Error('[character] takeSelfie: the character is not holding a phone' + (side === 'L' || side === 'R' ? ` in hand ${side}` : '') + ' — give it one: createCharacter(host, { id, items: { R: "phone" } })');
    if (partner !== null && !(partner && (typeof partner.centerX === 'function' || partner.live || (typeof partner.x === 'number')))) throw new Error('[character] takeSelfie: with must be another character or pet (a rig)');
    const t = this.tl(), o = k === 'L' ? 'R' : 'L', m = k === 'L' ? -1 : 1, stowed = s['item' + k] < 0.5, otherBusy = this.holds[o] && s['item' + o] > 0.5;
    this.selfieSide = k;
    const towards = partner ? this.#towards(partner.live || partner, k) : m, lean = towards;
    this.#faceFront(t);
    if (stowed) t.to(s, { ['item' + k]: 1, duration: 0.15 }, 0);
    if (otherBusy) t.to(s, { ['item' + o]: 0, ['carry' + o]: 0, duration: 0.15 }, 0);
    const geo = this.#poseGeo({ huong: 0 }), fc = geo.face, phoneAt = { x: fc.x + m * fc.r * (RigSVG.SELFIE_AT[0] - (partner && towards !== m ? 0.35 : 0)), y: fc.y - fc.r * RigSVG.SELFIE_AT[1] };
    const reach = this.#reachOut(k, phoneAt, geo);
    t.set(s, { ['tay' + k]: 'nam' }, 0.02);
    t.to(s, { ['aim' + k]: 1, ['carry' + k]: 0, ['bat' + k]: reach.bat, ['cang' + k]: reach.cang, ['itemZoom' + k]: RigSVG.SELFIE_ZOOM, ['itemBack' + k]: 1, ['itemTilt' + k]: 0,
              duration: 0.5, ease: 'back.out(1.3)' }, 0);
    this.#lookTo(t, phoneAt, 0.15, { d: 0.4, huong: 0, up: 1 });
    t.to(s, { dau: N.dau + lean * 9, dauX: lean * 3, than: N.than + lean * 2, vai: N.vai - 6, cuoi: 1, mieng: 0.45, mayL: 0.7, mayR: 0.7, duration: 0.4, ease: 'power2.out' }, 0.15);
    t.to(s, { ['ovBat' + o]: VSIGN_POSE[0], ['ovCang' + o]: VSIGN_POSE[1], duration: 0.02 }, 0.3);      // đồ ở tay kia đã cất (lấy ra lại sau)
    t.to(s, { ['ov' + o]: 1, ['carry' + o]: 0, ['handZoom' + o]: 1.5, duration: 0.3, ease: 'back.out(1.6)' }, 0.3);
    t.set(s, { ['tay' + o]: 'hai' }, 0.35);
    const shot = 0.75 + Math.max(0.5, hold * 0.45);
    t.to(s, { flash: 1, duration: 0.06, ease: 'power2.out' }, shot).to(s, { flash: 0, duration: 0.3, ease: 'power2.in' }, shot + 0.06);
    t.to(s, { ['itemTilt' + k]: -4, duration: 0.08, ease: 'sine.inOut', yoyo: true, repeat: 1 }, shot - 0.02);
    const end = 0.7 + Math.max(hold, 1.2);
    t.set(s, { ['tay' + o]: 'mo' }, end + 0.1);
    this.#khep(t, 0.5, end, { ...(stowed ? { ['item' + k]: 0 } : {}), ...(otherBusy ? { ['item' + o]: 1 } : {}) });
    return t;
  }
  joinSelfie(taker = null, hold = 1.6) {
    if (!(Number.isFinite(hold) && hold > 0)) throw new Error(`[character] joinSelfie: hold must be a number of seconds > 0, got ${JSON.stringify(hold)}`);
    const t = this.tl(), s = this.s, N = this.NGHI, dir = taker ? this.#towards(taker.live || taker, 'R') : 1, outer = dir > 0 ? 'L' : 'R';
    const busy = this.holds[outer] && s['item' + outer] > 0.5;
    this.#faceFront(t);
    const face = this.#faceCentre(0);
    this.#lookTo(t, { x: face.x + dir * face.r * 2.2, y: face.y - face.r * 2.4 }, 0.15, { d: 0.4, huong: 0, up: 1 });
    t.to(s, { dau: N.dau + dir * 10, dauX: dir * 3, than: N.than + dir * 4, cuoi: 1, mieng: 0.45, mayL: 0.7, mayR: 0.7, duration: 0.45, ease: 'power2.out' }, 0.1);
    if (!busy) {
      t.to(s, { ['ovBat' + outer]: VSIGN_POSE[0], ['ovCang' + outer]: VSIGN_POSE[1], duration: 0.02 }, 0.3);
      t.to(s, { ['ov' + outer]: 1, ['carry' + outer]: 0, ['handZoom' + outer]: 1.5, duration: 0.3, ease: 'back.out(1.6)' }, 0.3);
      t.set(s, { ['tay' + outer]: 'hai' }, 0.35);
    }
    const end = 0.7 + Math.max(hold, 1.2);
    if (!busy) t.set(s, { ['tay' + outer]: 'mo' }, end + 0.1);
    this.#khep(t, 0.5, end);
    return t;
  }
  yawnStretch(hold = 1.3) {
    if (!(Number.isFinite(hold) && hold > 0)) throw new Error(`[character] yawnStretch: hold must be a number of seconds > 0, got ${JSON.stringify(hold)}`);
    const t = this.tl(), s = this.s, N = this.NGHI, keep = this.#stowBoth(t), [upper, fore] = RigSVG.STRETCH_POSE, standing = s.seat < 0.5;
    this.#faceFront(t);
    t.set(s, { tayL: 'nam', tayR: 'nam' }, 0.02);
    t.to(s, { aimL: 1, aimR: 1, carryL: 0, carryR: 0, duration: 0.25 }, 0);
    t.to(s, { batL: upper, batR: upper, cangL: fore, cangR: fore, vai: N.vai - 7, tho: 1, ...(standing ? { y: -6 } : {}), duration: 0.55, ease: 'power2.inOut' }, 0);
    t.to(s, { mieng: 1, chum: 0.45, cuoi: 0, matY: 1, mayL: 0.55, mayR: 0.55, headPitch: -0.45, dauY: -3, duration: 0.45, ease: 'sine.inOut' }, 0.25);
    const top = 0.7, H = Math.max(hold, 1.1);
    t.to(s, { batL: upper + 5, batR: upper + 5, cangL: fore - 6, cangR: fore - 6, duration: H * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }, top);      // duỗi thêm, run run
    const down = top + H;
    t.to(s, { batL: N.batL, batR: N.batR, cangL: N.cangL, cangR: N.cangR, vai: N.vai, tho: 0, y: 0, mieng: 0.08, chum: 0, headPitch: 0, dauY: 0, matY: 0.35, cuoi: 0.2, duration: 0.5, ease: 'power2.inOut' }, down);
    t.to(s, { mieng: 0, duration: 0.15 }, down + 0.5);
    [-11, 11, -8, 5].forEach((d, i) => t.to(s, { dauX: d, dau: N.dau - d * 0.45, duration: 0.14, ease: 'sine.inOut' }, down + 0.55 + i * 0.14));
    t.to(s, { dauX: 0, dau: N.dau, matY: 0, duration: 0.18 }, down + 1.11);
    this.#chop(t, down + 1.3);
    this.#khep(t, 0.4, down + 1.35, keep);
    return t;
  }
  tapPhone(dur = 1.6, { side = 'auto', zoom = 2, keep = false } = {}) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#phoneHand(side), pen = k === 'L' ? 'R' : 'L', m = pen === 'L' ? -1 : 1;
    if (!(this.holds[k] && s['item' + k] > 0.5)) throw new Error('[character] tapPhone: the character is not holding anything in hand ' + k + ' — give it a phone: createCharacter(host, { id, items: { R: "phone" } })');
    this.#openUp(t);
    t.to(s, { ['carry' + k]: 0, duration: 0.15 }, 0);
    t.to(s, { ['bat' + k]: TAP_POSE.hold[0], ['cang' + k]: TAP_POSE.hold[1], ['itemZoom' + k]: zoom, dauY: LOOK_DOWN.head, dau: N.dau + m * 3, nhinY: LOOK_DOWN.eyes, matY: LOOK_DOWN.lids,
              nhinX: m * 0.6, cuoi: 0.5, duration: 0.4, ease: 'power2.out' }, 0);
    t.set(s, { ['tay' + pen]: 'chi' }, 0.1);
    t.to(s, { ['bat' + pen]: TAP_POSE.finger[0], ['cang' + pen]: TAP_POSE.finger[1], duration: 0.4, ease: 'power2.out' }, 0.05);
    const taps = Math.max(2, Math.round(dur / 0.4));
    for (let n = 0; n < taps; n++) {
      const a = 0.45 + n * dur / taps, d = dur / taps, swipe = n % 3 === 2;
      if (swipe) t.to(s, { ['cang' + pen]: TAP_POSE.finger[1] - 14, duration: d * 0.6, ease: 'sine.inOut', yoyo: true, repeat: 1 }, a);
      else t.to(s, { ['bat' + pen]: TAP_POSE.finger[0] + 4, ['cang' + pen]: TAP_POSE.finger[1] + 6, dauY: LOOK_DOWN.head + 1, duration: d * 0.35, ease: 'sine.in', yoyo: true, repeat: 1 }, a);
    }
    if (dur > 1) t.to(s, { cuoi: 0.9, duration: 0.25 }, 0.45 + dur * 0.7);        // tìm được rồi: cười
    this.#khep(t, 0.45, 0.5 + dur, keep ? { ['bat' + k]: TAP_POSE.hold[0], ['cang' + k]: TAP_POSE.hold[1], ['itemZoom' + k]: zoom, ['carry' + k]: 0 } : {});
    return t;
  }
  typing(dur = 2) {
    const t = this.tl(), s = this.s;
    this.#openUp(t);
    t.set(s, { tayL: 'mo', tayR: 'mo' }, 0);
    t.to(s, { batL: TYPE_POSE[0], batR: TYPE_POSE[0], cangL: TYPE_POSE[1], cangR: TYPE_POSE[1], carryL: 0, carryR: 0, dauY: LOOK_DOWN.head, nhinY: LOOK_DOWN.eyes,
              matY: LOOK_DOWN.lids, dau: this.NGHI.dau + 3, cuoi: 0.35, mayL: 0.15, mayR: 0.15, duration: 0.4, ease: 'power2.out' }, 0);
    const beats = Math.max(4, Math.round(dur / 0.12));
    for (let n = 0; n < beats; n++) {
      const side = n % 2 ? 'L' : 'R', a = 0.4 + n * dur / beats;
      t.to(s, { ['cang' + side]: TYPE_POSE[1] + 6 + (n % 3), vai: (n % 2 ? 1.6 : -1.6) * (side === 'L' ? 1 : 1), dauY: LOOK_DOWN.head + (n % 4 === 0 ? 1.2 : 0),
                duration: dur / beats * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }, a);
    }
    if (dur > 1.4) t.to(s, { dauY: LOOK_DOWN.head * 0.4, nhinY: LOOK_DOWN.eyes * 0.6, matY: 0, duration: 0.3, ease: 'sine.inOut', yoyo: true, repeat: 1, repeatDelay: 0.35 }, 0.4 + dur * 0.45);
    this.#khep(t, 0.45, 0.45 + dur);
    return t;
  }
  static SEATED_LEAN = 25;              // người ngồi cúi qua đầu gối tới con vật dưới sàn: tối đa bấy nhiêu độ (đợt 30)
  static STROKE_GLIDE = 0.2; static STROKE_MAX = 10; static STROKE_LIFT = 4; static STROKE_SUNK = 0.25; static STROKE_TOUCH = 0.16; static STROKE_BAND = 1.2;
  #reachLow(target, hand = null, part = 'head', maxCrouch = 0.5) {
    const s = this.s;
    let tx = 300, ty = 400, span = 0;                 // span: bề ngang đầu con vật (khung của người) — quãng tay trượt khi vuốt
    const live = target && target.live ? target.live : target;
    if (live && typeof live.x === 'number' && typeof live.y === 'number' && !live.el) { tx = live.x - s.x; ty = live.y - s.y - DOI_Y; span = typeof live.span === 'number' ? live.span : 0; }
    else if (live) {
      const body = (part === 'body' || part === 'rear') && live.el && (live.el.thanE || live.el.nguc);
      const headAt = { head: 0.2, eyes: 0.45, mouth: 0.7, chin: 0.94, lips: 0.5, leg: 0.5 }[part] ?? 0.2;
      const lips = part === 'lips' && live.el && live.el.moi && live.el.moi.getBoundingClientRect().width > 0 ? live.el.moi : null;
      const leg = part === 'leg' && live.el && live.el.tn;
      const node = body || lips || leg || (live.el && live.el.dau ? live.el.dau : live.getBoundingClientRect ? live : null);
      const anchored = target !== live && typeof target.centerX === 'function' && typeof live.centerX === 'function' && typeof live.apDung === 'function';
      if (anchored && node) live.apDung();
      const tongue = part === 'tongue' && typeof live.lickPoint === 'function' && live.svg && live.svg.getScreenCTM ? live.lickPoint(typeof live.centerX === 'function' && this.centerX() < live.centerX() ? -1 : 1) : null;
      if (tongue) {
        const q = new DOMPoint(tongue.x, tongue.y + 7).matrixTransform(live.svg.getScreenCTM()), sv = this.svg.getBoundingClientRect();
        const unit = Math.min(sv.width / KHUNG.w, sv.height / KHUNG.h) || 1, ox = sv.left + (sv.width - KHUNG.w * unit) / 2, oy = sv.top + (sv.height - KHUNG.h * unit) / 2;
        tx = (q.x - ox) / unit - s.x; ty = (q.y - oy) / unit - s.y - DOI_Y; span = 0;
      } else if (node) {
        const r = node.getBoundingClientRect(), sv = this.svg.getBoundingClientRect();
        const unit = Math.min(sv.width / KHUNG.w, sv.height / KHUNG.h) || 1, ox = sv.left + (sv.width - KHUNG.w * unit) / 2, oy = sv.top + (sv.height - KHUNG.h * unit) / 2;
        const shift = anchored ? (target.centerX() - live.centerX()) / unit : 0;
        tx = (r.left + r.width / 2 - ox) / unit - s.x + shift; ty = (r.top + r.height * (body ? 0.35 : headAt) - oy) / unit - s.y - DOI_Y;
        if (part === 'rear' && body && live.el.dau) { const h = live.el.dau.getBoundingClientRect(); tx += Math.sign(r.left + r.width / 2 - (h.left + h.width / 2)) * r.width * 0.25 / unit; }
        span = r.width / unit;
      }
    }
    let k = hand || (tx < HONG.x ? 'L' : 'R');
    if (!hand && this.holds[k] && s['item' + k] > 0.5) k = k === 'L' ? 'R' : 'L';
    const crouch = s.seat > 0.5 ? 0 : clamp((ty - HONG.y) / 140, 0, maxCrouch), drop = DAI.dui * this.nv.daiDui * this.nv.coChan * 0.72 * crouch;
    const armUpper = DAI.canhTay * this.nv.daiCanhTay, armFore = DAI.cangTay * this.nv.daiCangTay;
    const across = (k === 'L') !== (tx < HONG.x);
    let shoulder = { x: HONG.x + (VAI[k].x - HONG.x) * this.nv.coThan, y: this.#shoulderY() };
    let lean = clamp((tx - HONG.x) * 0.06, -9, 9), tilt = Math.abs(lean), bend = 0;
    if (s.seat > 0.5 && !across) {
      const px = HONG.x, py = HONG.y + this.hangChan() + this.#lowered(), bx = this.#shoulderX(k), by = this.#shoulderY();
      const dir = tx >= px ? 1 : -1, far = (armUpper + armFore) * 0.92;
      const at = (deg) => { const a = dir * deg * Math.PI / 180; return { x: px + (bx - px) * Math.cos(a) - (by - py) * Math.sin(a), y: py + (bx - px) * Math.sin(a) + (by - py) * Math.cos(a) }; };
      let phi = 0;
      while (phi < RigSVG.SEATED_LEAN && Math.hypot(tx - at(phi).x, ty - at(phi).y) > far) phi = Math.min(phi + 2, RigSVG.SEATED_LEAN);
      shoulder = at(phi); lean = -dir * phi; tilt = -phi; bend = phi;
    }
    const solve = (x, y) => {
      const angle = Math.atan2(y - (shoulder.y + drop), x - shoulder.x) * 180 / Math.PI;
      let upper = across ? 8 : clamp(chuanHoaGoc(k === 'L' ? angle - 90 : 90 - angle) - tilt, -10, 95), fore = across ? -58 : 0;
      const d = Math.hypot(x - shoulder.x, y - (shoulder.y + drop));
      let dir = angle;
      const bent = !across && d < (armUpper + armFore) * 0.96;
      if (bent) {
        const alpha = Math.acos(clamp((armUpper * armUpper + d * d - armFore * armFore) / (2 * armUpper * d), -1, 1)) * 180 / Math.PI;
        const beta = Math.acos(clamp((armUpper * armUpper + armFore * armFore - d * d) / (2 * armUpper * armFore), -1, 1)) * 180 / Math.PI;
        upper = clamp(upper - alpha, -15, 95); fore = 180 - beta;
        dir = k === 'R' ? angle - (180 - alpha - beta) : angle + (180 - alpha - beta);
      }
      return { upper, fore, dir, bent };
    };
    const { upper, fore, dir } = solve(tx, ty);
    const follow = live && !live.el && typeof live.follow === 'function' ? (x, y) => live.follow(x, y, typeof this.bakeTime === 'number' ? this.bakeTime : null) : null;
    const crown = live && !live.el && typeof live.crown === 'function' ? (x0, x1, bins) => live.crown(x0, x1, typeof this.bakeTime === 'number' ? this.bakeTime : null, bins) : null;
    return { k, upper, fore, dir, lean, crouch, tx, ty, span, across, bend, solve, follow, crown, shoulderX: shoulder.x };
  }
  #leanTo(t, reach, hand) {
    const s = this.s, N = this.NGHI, { k, upper, fore, lean, crouch, tx } = reach;
    this.#openUp(t);
    t.to(s, { ['aim' + k]: 1, duration: 0.3, ease: 'sine.inOut' }, 0);
    t.set(s, { ['tay' + k]: hand }, 0.02);
    if (crouch) t.to(s, { seat: crouch, duration: 0.45, ease: 'power2.inOut' }, 0);
    if (reach.bend) { const other = k === 'L' ? 'R' : 'L'; t.to(s, { ['bat' + other]: -reach.bend, ['cang' + other]: -20, ['aim' + other]: 0, duration: 0.45, ease: 'power2.out' }, 0); }
    t.to(s, { ['bat' + k]: upper, ['cang' + k]: fore, than: N.than - lean, dau: N.dau + lean * 0.8, dauY: 7, nhinX: clamp((tx - HONG.x) * 0.02, -3, 3), nhinY: 2.4, vai: N.vai + 3,
              cuoi: 0.9, mayL: 0.5, mayR: 0.5, duration: 0.45, ease: 'power2.out' }, 0);
  }
  #outline(group) {
    let x0 = Infinity, x1 = -Infinity, bottom = -Infinity;
    const points = [];
    for (const q of outlinePoints(this.svg, group)) {
      x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); bottom = Math.max(bottom, q.y + q.edge); points.push({ x: q.x, y: q.y - q.edge }, { x: q.x, y: q.y + q.edge });
    }
    const columns = (n) => {
      const out = new Array(n).fill(null), width = (x1 - x0) / n || 1;
      for (const q of points) {
        const i = Math.min(n - 1, Math.floor((q.x - x0) / width));
        if (!out[i]) out[i] = { high: q.y, low: q.y }; else { out[i].high = Math.min(out[i].high, q.y); out[i].low = Math.max(out[i].low, q.y); }
      }
      return out;
    };
    return Number.isFinite(bottom) ? { x0, x1, bottom, columns } : null;
  }
  stroke(target = null) {
    const t = this.tl(), reach = this.#reachLow(target), { k, upper, fore } = reach, s = this.s;
    this.#leanTo(t, reach, 'xoe');          // bàn tay XOÈ úp lên lưng con vật; dáng thả lỏng nhìn cạnh ở đầu một cánh tay duỗi chéo chỉ là một cái gai
    const glide = reach.span && !reach.across ? Math.min(RigSVG.STROKE_MAX, reach.span * RigSVG.STROKE_GLIDE) : 0;
    let box = { x: -20, y: -23, width: 31, height: 61 }, scale = 0.9;
    try {
      const el = this.el['coTay' + k], m = this.svg.getScreenCTM().inverse().multiply(el.getScreenCTM());
      const b = el.getBBox();
      if (b.height > 0) { box = b; scale = Math.hypot(m.a, m.b) || scale; }
    } catch (error) { /* chưa vẽ: số đo của bàn tay mẫu */ }
    const below = (deg) => {
      const a = deg * Math.PI / 180, sin = Math.sin(a), cos = Math.abs(Math.cos(a)), half = box.width / 2;
      return scale * (Math.max(box.y * sin, (box.y + box.height) * sin) + half * cos);
    };
    const line = reach.ty + below(reach.dir) - RigSVG.STROKE_LIFT;
    const place = (x, y = line) => {
      let pose = reach.solve(x, y - below(reach.dir));
      for (let n = 0; n < 4; n++) pose = reach.solve(x, y - below(pose.dir));
      return pose;
    };
    const reachable = (sign) => {
      let g = glide, pose = place(reach.tx + sign * g);
      while (g > 1 && !pose.bent && reach.solve(reach.tx, reach.ty).bent) { g *= 0.7; pose = place(reach.tx + sign * g); }
      return g;
    };
    if (glide) {
      const limit = (sign) => { let g = 0; while (g < 40 && place(reach.tx + sign * (g + 1)).bent) g += 1; return reach.tx + sign * g; };
      const bentHere = reach.solve(reach.tx, reach.ty).bent, far = bentHere ? limit(1) : reach.tx + glide, near = bentHere ? limit(-1) : reach.tx - glide;
      const crowned = !!(reach.crown && this.el['coTay' + k] && reach.crown(reach.tx - 1, reach.tx + 1, 1));      // đích 'crown' đo được đỉnh đầu
      const back = reachable(-1), ahead = reachable(1), knots = [0, -1, 1, -1, 1, -1, 1], glider = { u: 0 }, lead = 0.23, span = 1.2 + lead;
      const ease = (f) => (1 - Math.cos(Math.PI * f)) / 2;
      t.to(glider, { u: 1, duration: span, ease: 'none', onUpdate: () => {
        if (glider.u <= 0) return;                                  // tua về trước lúc trượt: để các tween cúi người lo
        const time = glider.u * span, at = Math.max(0, time - lead) / 0.2, n = Math.min(5, Math.floor(at)), f = ease(at - n), p = knots[n] + (knots[n + 1] - knots[n]) * f;
        const width = crowned ? reach.crown(0, 0, 0) : null;
        const centre = width ? (width.x0 + width.x1) / 2 : reach.follow ? reach.follow(reach.tx, line).x : reach.tx;
        let x = Math.max(near, Math.min(far, centre + p * (p < 0 ? back : ahead)));
        let y = line;
        if (reach.follow) {
          const a = reach.follow(x - 10, line), b = reach.follow(x + 10, line);
          y = a.y + (b.y - a.y) * (x - a.x) / ((b.x - a.x) || 1);
        }
        let pose = place(x, y);
        const w = time < lead ? ease(time / lead) : 1;
        const apply = (q) => { s['bat' + k] = upper + (q.upper - upper) * w; s['cang' + k] = fore + (q.fore - fore) * w; };
        if (crowned) {
          const judge = (h) => {
            const q = place(x, h); apply(q);
            const extra = this.bakeBreath, was = { than: s.than, tho: s.tho };
            if (extra) { s.than = was.than + extra.than; s.tho = Math.min(1, was.tho + extra.tho); }
            this.apDung();
            if (extra) { s.than = was.than; s.tho = was.tho; }
            const hand = this.#outline(this.el['coTay' + k]);
            if (!hand) return null;
            const bins = Math.max(1, Math.round((hand.x1 - hand.x0) / 2)), tops = reach.crown(hand.x0, hand.x1, bins), cols = hand.columns(bins);
            let area = 0, sunk = 0, touch = 0;
            cols.forEach((col, i) => {
              if (!col) return;
              area += col.low - col.high;
              if (tops[i] === null) return;
              sunk += Math.max(0, col.low - Math.max(tops[i], col.high)); touch += Math.max(0, col.low - Math.max(tops[i] - RigSVG.STROKE_BAND, col.high));
            });
            return area > 0 ? { h, sunk: sunk / area, touch: touch / area, off: Math.abs(h - y) } : null;
          };
          const rank = (p) => (p.sunk > RigSVG.STROKE_SUNK ? 0 : p.touch < RigSVG.STROKE_TOUCH ? 1 : 2), near = (a, b) => Math.abs(a - b) < 0.005;
          const pick = (p, q, a, b, more) => (near(a, b) ? (p.off <= q.off ? p : q) : (more ? a > b : a < b) ? p : q);
          const better = (p, q) => (!q ? p : !p ? q : rank(p) !== rank(q) ? (rank(p) > rank(q) ? p : q)
            : rank(p) === 1 ? pick(p, q, p.touch, q.touch, true) : pick(p, q, p.sunk, q.sunk, false));
          const last = this.strokeFit && Math.abs(this.strokeFit.time - (this.bakeTime ?? -1)) < 0.05 ? this.strokeFit.offset : null;
          const search = () => {
            let best = null;
            if (last !== null) for (let d = -6; d <= 6; d += 2) best = better(best, judge(y + last + d));
            else for (let d = -24; d <= 12; d += 3) best = better(best, judge(y + d));
            if (best) { const coarse = best.h; for (const d of [-2, -1, 1, 2]) best = better(best, judge(coarse + d)); const fine = best.h; for (const d of [-0.5, 0.5]) best = better(best, judge(fine + d)); }
            return best;
          };
          let best = search();
          for (let n = 0; n < 5 && (!best || best.touch <= 0); n++) { x -= 3 * (Math.sign(x - reach.shoulderX) || 1); best = search(); }
          if (best) { this.strokeFit = { time: this.bakeTime ?? -1, offset: best.h - y }; y = best.h; pose = place(x, y); }
        }
        apply(pose);
      } }, 0.48 - lead);
      if (crowned) t.to(s, { ['onTop' + k]: 1, duration: 0.02 }, 0.3).to(s, { ['onTop' + k]: 0, duration: 0.02 }, 0.48 - lead + span);
    } else {
      for (let n = 0; n < 3; n++) {
        t.to(s, { ['cang' + k]: fore - 4, ['bat' + k]: upper - 2, duration: 0.2, ease: 'sine.inOut' }, 0.48 + n * 0.4)
         .to(s, { ['cang' + k]: fore + 5, ['bat' + k]: upper + 3, duration: 0.2, ease: 'sine.inOut' }, 0.68 + n * 0.4);
      }
    }
    this.#chop(t, 1.0);
    this.#khep(t, 0.5, 1.7);
    return t;
  }
  clap(times = 4) {
    const t = this.tl(), s = this.s;
    this.#faceFront(t);
    t.set(s, { tayL: 'xoe', tayR: 'xoe' }, 0.05);
    t.to(s, { batL: CLAP_POSE[0], batR: CLAP_POSE[0], cangL: CLAP_POSE[1] + 22, cangR: CLAP_POSE[1] + 22, carryL: 0, carryR: 0, cuoi: 1, mieng: 0.35, mayL: 0.6, mayR: 0.6,
              duration: 0.3, ease: 'power2.out' }, 0);
    for (let n = 0; n < times; n++) {
      const a = 0.3 + n * 0.32;
      t.to(s, { cangL: CLAP_POSE[1], cangR: CLAP_POSE[1], dauY: 2, duration: 0.12, ease: 'power2.in' }, a)            // chạm
       .to(s, { cangL: CLAP_POSE[1] + 22, cangR: CLAP_POSE[1] + 22, dauY: 0, duration: 0.2, ease: 'power2.out' }, a + 0.12);
    }
    this.#khep(t, 0.45, 0.35 + times * 0.32);
    return t;
  }
  countFingers(count = 3, { hand = 'auto' } = {}) {
    const t = this.tl(), s = this.s, k = this.#freeHand(hand), m = k === 'L' ? -1 : 1, n = clamp(Math.round(count), 1, 3);
    this.#stage(t, [k]);
    t.to(s, { ['ovBat' + k]: COUNT_POSE[0], ['ovCang' + k]: COUNT_POSE[1], duration: 0.02 }, 0);      // tween ngắn, không `set` ở mốc 0 (xem checkWatch)
    t.set(s, { ['tay' + k]: 'nam' }, 0.02);
    t.to(s, { ['ov' + k]: 1, ['handZoom' + k]: 1.7, dau: this.NGHI.dau - m * 3, cuoi: 0.8, mayL: 0.5, mayR: 0.5, duration: 0.35, ease: 'back.out(1.5)' }, 0);
    for (let i = 0; i < n; i++) {
      const a = 0.35 + i * COUNT_BEAT;
      t.set(s, { ['tay' + k]: ['mot', 'hai', 'ba'][i] }, a);
      t.to(s, { ['ovCang' + k]: COUNT_POSE[1] + 8, dauY: 2, duration: 0.12, ease: 'power2.out' }, a)                  // nhấn mỗi ngón
       .to(s, { ['ovCang' + k]: COUNT_POSE[1], dauY: 0, duration: 0.25, ease: 'sine.inOut' }, a + 0.12);
    }
    this.#khep(t, 0.45, 0.45 + n * COUNT_BEAT);
    return t;
  }
  checkWatch() {
    const t = this.tl(), s = this.s, k = this.#holdsFree('L'), m = k === 'L' ? -1 : 1;
    this.#faceFront(t);
    t.to(s, { ['ovBat' + k]: WATCH_POSE[0], ['ovCang' + k]: WATCH_POSE[1], ['watch' + k]: 1, duration: 0.02 }, 0);
    t.set(s, { ['tay' + k]: 'nam' }, 0.02);
    t.to(s, { ['ov' + k]: 1, ['carry' + k]: 0, dauY: 8, nhinY: LOOK_DOWN.eyes, matY: LOOK_DOWN.lids, nhinX: m * 1.2, dau: this.NGHI.dau + m * 4,
              duration: 0.4, ease: 'power2.out' }, 0);
    t.to(s, { mayL: -0.4, mayR: -0.4, cuoi: -0.2, duration: 0.3 }, 0.7);                                             // trễ rồi…
    t.to(s, { dauY: 0, nhinY: -0.6, matY: 0, nhinX: -m * 1.4, dau: this.NGHI.dau, duration: 0.35, ease: 'sine.inOut' }, 1.25);  // ngẩng lên nhìn quanh
    t.to(s, { mieng: 0.12, chum: 0.5, duration: 0.15, yoyo: true, repeat: 1 }, 1.6);                                  // "chậc"
    t.set(s, { ['watch' + k]: 0 }, 2.35);
    this.#khep(t, 0.45, 1.95);
    return t;
  }
  #ovPose(t, poses, extra = {}, d = 0.4, ease = 'power2.out') {
    const s = this.s, angles = {}, weights = {};
    for (const [k, [upper, fore]] of Object.entries(poses)) { angles['ovBat' + k] = upper; angles['ovCang' + k] = fore; weights['ov' + k] = 1; weights['carry' + k] = 0; }
    t.to(s, { ...angles, duration: 0.02 }, 0);
    t.to(s, { ...weights, ...extra, duration: d, ease }, 0);
  }
  #gestureHand(hand) {
    const k = this.#freeHand(hand);
    return this.holds[k] && this.s['item' + k] > 0.5 ? null : k;
  }
  ponder(hold = 1.8, { hand = 'auto' } = {}) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand(hand), m = k === 'L' ? -1 : 1;
    if (!k) return this.express('thinking', hold + 0.6);
    const other = k === 'L' ? 'R' : 'L', otherFree = !(this.holds[other] && s['item' + other] > 0.5);
    this.#faceFront(t);
    this.#ovPose(t, otherFree ? { [k]: PONDER_POSE, [other]: HUG_ARM_POSE } : { [k]: PONDER_POSE },
      { dau: N.dau - m * 6, dauY: 17, nhinX: m * 2.2, nhinY: -1.8, mayL: m > 0 ? 0.2 : 0.75, mayR: m > 0 ? 0.75 : 0.2, chum: 0.45, cuoi: 0.2, duration: 0.45 });
    t.set(s, { ['tay' + k]: 'nam', ...(otherFree ? { ['tay' + other]: 'mo' } : {}) }, 0.05);
    for (let a = 0.6, n = 0; a + 0.3 < 0.45 + hold; a += 0.5, n++) t.to(s, { ['ovCang' + k]: PONDER_POSE[1] + 6, duration: 0.12, ease: 'sine.out', yoyo: true, repeat: 1 }, a);
    this.#khep(t, 0.45, 0.45 + hold);
    return t;
  }
  crossArms(hold = 2) {
    const t = this.tl(), s = this.s, N = this.NGHI;
    if (['L', 'R'].some((side) => this.holds[side] && s['item' + side] > 0.5)) return this.#headGesture(t, 2, -5);
    this.#faceFront(t);
    this.#ovPose(t, FOLD_POSE, { dau: N.dau + 5, dauY: -2, mayL: 0.85, mayR: 0.1, cuoi: 0.15, nhinX: -1, vai: N.vai - 2 });
    t.set(s, { tayL: 'nam', tayR: 'nam' }, 0.05);
    t.to(s, { dau: N.dau + 8, duration: 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.5 + hold * 0.3);
    this.#khep(t, 0.45, 0.4 + hold);
    return t;
  }
  handsOnHips(hold = 2) {
    const t = this.tl(), s = this.s, N = this.NGHI;
    const sides = ['L', 'R'].filter((side) => !(this.holds[side] && s['item' + side] > 0.5));
    if (!sides.length) return this.#headGesture(t, 2, -5);
    this.#faceFront(t);
    this.#ovPose(t, Object.fromEntries(sides.map((side) => [side, HIPS_POSE])), { dauY: -3, vai: N.vai - 3, cuoi: 1, mayL: 0.6, mayR: 0.6, tho: 1 });
    t.set(s, Object.fromEntries(sides.map((side) => ['tay' + side, 'nam'])), 0.05);
    t.to(s, { dau: N.dau + 4, duration: 0.35, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.6);
    this.#khep(t, 0.45, 0.4 + hold);
    return t;
  }
  introduce(hand = 'auto') {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand(hand);
    if (!k) return this.nod();
    this.#ovPose(t, { [k]: CHEST_POSE }, { cuoi: 1, mayL: 0.55, mayR: 0.55, dau: N.dau + (k === 'L' ? 4 : -4) });
    t.set(s, { ['tay' + k]: 'xoe' }, 0.05);
    t.to(s, { dauY: 9, matY: 0.4, duration: 0.25, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.55);
    this.#khep(t, 0.45, 1.5);
    return t;
  }
  callOut(hold = 1.2, { hand = 'auto' } = {}) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand(hand), m = k === 'L' ? -1 : 1;
    if (!k) return this.#headGesture(t, 2, -5);
    this.#faceFront(t);
    this.#ovPose(t, { [k]: HAIL_POSE }, { dauY: -5, dau: N.dau - m * 4, mayL: 0.8, mayR: 0.8, cuoi: 0.5, nhinX: m * 1.5, duration: 0.35 });
    for (let n = 0; n < 4; n++) t.to(s, { ['ovCang' + k]: HAIL_POSE[1] + (n % 2 ? -16 : 16), duration: 0.18, ease: 'sine.inOut' }, 0.4 + n * 0.18);
    t.set(s, { ['tay' + k]: 'xoe' }, 0.05);
    for (const a of [0.4, 0.4 + hold * 0.55]) t.to(s, { mieng: 0.9, chum: 0, dauY: -8, duration: 0.12, ease: 'power2.out' }, a).to(s, { mieng: 0.25, dauY: -5, duration: hold * 0.4, ease: 'sine.inOut' }, a + 0.12);
    this.#khep(t, 0.4, 0.45 + hold);
    return t;
  }
  relief(hand = 'auto') {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand(hand);
    if (!k) return this.express('happy', 1.6);
    this.#ovPose(t, { [k]: CHEST_POSE }, { matY: 0.85, mieng: 0.3, chum: 0.6, cuoi: 0.4, tho: 1, vai: N.vai - 3, dauY: -2, duration: 0.45 });
    t.set(s, { ['tay' + k]: 'xoe' }, 0.05);
    t.to(s, { tho: 0, vai: N.vai + 4, dauY: 8, mieng: 0.15, duration: 0.8, ease: 'sine.inOut' }, 0.5);
    t.to(s, { matY: 0, chum: 0, cuoi: 1, mayL: 0.6, mayR: 0.6, dauY: 2, duration: 0.35, ease: 'power2.out' }, 1.35);
    this.#khep(t, 0.45, 1.9);
    return t;
  }
  startle() {
    const t = this.tl(), s = this.s, N = this.NGHI;
    const sides = ['L', 'R'].filter((side) => !(this.holds[side] && s['item' + side] > 0.5));
    this.#faceFront(t, 0.1);
    this.#ovPose(t, Object.fromEntries(sides.map((side) => [side, STARTLE_POSE])), { dauY: -7, vai: N.vai - 6, mieng: 0.85, chum: 0.6, cuoi: -0.2, mayL: 1, mayR: 1, nhinY: -0.6, duration: 0.14, ease: 'back.out(2)' });
    if (sides.length) t.set(s, Object.fromEntries(sides.map((side) => ['tay' + side, 'xoe'])), 0.03);
    t.to(s, { x: s.x - 5, duration: 0.12, ease: 'power2.out' }, 0).to(s, { x: s.x, duration: 0.4, ease: 'sine.inOut' }, 0.6);
    this.#chop(t, 0.75);
    t.to(s, { mieng: 0.3, chum: 0.2, duration: 0.3 }, 0.7);
    this.#khep(t, 0.45, 1.0);
    return t;
  }
  lookAround() {
    const t = this.tl(), s = this.s, N = this.NGHI, h = s.huong;
    t.to(s, { huong: clamp(h - 0.35, -1, 1), dau: N.dau + 5, dauX: -4, nhinX: -2.6, mayL: 0.6, mayR: 0.6, cuoi: 0.3, duration: 0.4, ease: 'power2.inOut' }, 0);
    t.to(s, { huong: clamp(h + 0.35, -1, 1), dau: N.dau - 5, dauX: 4, nhinX: 2.6, duration: 0.6, ease: 'power2.inOut' }, 0.9);
    this.#chop(t, 1.6);
    this.#khep(t, 0.45, 2.0);
    return t;
  }
  hurry(buoc = 6, quang = 0) {
    const t = this.tl(), s = this.s, chieu = quang < 0 ? -1 : 1;
    t.to(s, { huong: chieu, cuoi: 0.2, mayL: 0.85, mayR: 0.85, mieng: 0.25, duration: 0.25, ease: 'power2.inOut' }, 0);
    if (quang) {
      const x0 = s.x, d = this.#doBuoc(Math.abs(quang), true, true);
      const at = this.#di(t, 0.1, d.buoc, 0.3, { kA: d.kA, chieu, x: (b) => x0 + chieu * d.x(b) });
      this.#khep(t, 0.4, at, { x: x0 + quang });
    } else {
      const at = this.#di(t, 0.1, buoc, 0.3, { kA: 1.2 });
      this.#khep(t, 0.4, at);
    }
    return t;
  }
  thumbsDown(hand = 'auto') {
    const t = this.tl(), s = this.s, N = this.NGHI;
    if (this.#handsFull(hand)) return this.shake();
    const k = this.#chestHand(hand);
    this.#ovPose(t, { [k]: [40, -112] }, { ['handZoom' + k]: 1.45, cuoi: -0.6, mayL: 0.95, mayR: 0.95, mieng: 0.1, chum: 0.3, duration: 0.35, ease: 'back.out(1.5)' });
    t.set(s, { ['tay' + k]: 'xuong' }, 0.05);
    for (let n = 0; n < 4; n++) t.to(s, { dau: N.dau + (n % 2 ? -5 : 5), duration: 0.16, ease: 'sine.inOut' }, 0.45 + n * 0.16);
    t.to(s, { ['ovCang' + k]: -104, duration: 0.15, ease: 'power2.out', yoyo: true, repeat: 1 }, 0.5);
    this.#khep(t, 0.45, 1.3);
    return t;
  }
  stopSign(hold = 1.2, { hand = 'auto' } = {}) {
    const t = this.tl(), s = this.s, k = this.#gestureHand(hand);
    if (!k) return this.shake();
    this.#faceFront(t);
    this.#ovPose(t, { [k]: STOP_POSE }, { ['handZoom' + k]: 1.45, cuoi: -0.3, mayL: 0.15, mayR: 0.15, chum: 0.2, dauY: -2, duration: 0.25, ease: 'back.out(1.8)' });
    t.set(s, { ['tay' + k]: 'xoe' }, 0.05);
    t.to(s, { ['handZoom' + k]: 1.6, dauY: 2, duration: 0.12, ease: 'power2.out', yoyo: true, repeat: 1 }, 0.35);
    this.#khep(t, 0.4, 0.35 + hold);
    return t;
  }
  fingerWag(times = 3, { hand = 'auto' } = {}) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand(hand);
    if (!k) return this.shake();
    this.#ovPose(t, { [k]: WAG_POSE }, { ['handZoom' + k]: 1.5, cuoi: -0.1, chum: 0.5, mayL: 0.3, mayR: 0.3, duration: 0.3 });
    t.set(s, { ['tay' + k]: 'mot' }, 0.05);
    for (let n = 0; n < times * 2; n++) t.to(s, { ['ovCang' + k]: WAG_POSE[1] + (n % 2 ? -14 : 14), dau: N.dau + (n % 2 ? -4 : 4), duration: 0.15, ease: 'sine.inOut' }, 0.35 + n * 0.15);
    this.#khep(t, 0.4, 0.4 + times * 0.3);
    return t;
  }
  beckon(times = 3, { hand = 'auto' } = {}) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand(hand), m = k === 'L' ? -1 : 1;
    if (!k) return this.nod();
    this.#ovPose(t, { [k]: BECKON_POSE }, { cuoi: 1, mayL: 0.6, mayR: 0.6, dau: N.dau + m * 5, duration: 0.3 });
    t.set(s, { ['tay' + k]: 'xoe' }, 0.05);
    for (let n = 0; n < times; n++) {
      const a = 0.35 + n * 0.36;
      t.set(s, { ['tay' + k]: 'mo' }, a + 0.12).set(s, { ['tay' + k]: 'xoe' }, a + 0.3);
      t.to(s, { ['ovCang' + k]: BECKON_POSE[1] + 28, duration: 0.15, ease: 'power2.in' }, a).to(s, { ['ovCang' + k]: BECKON_POSE[1], duration: 0.2, ease: 'power2.out' }, a + 0.15);
    }
    this.#khep(t, 0.4, 0.4 + times * 0.36);
    return t;
  }
  fingerHeart(hold = 1.4, { hand = 'auto' } = {}) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand(hand), m = k === 'L' ? -1 : 1;
    if (!k) return this.express('happy', hold);
    this.#faceFront(t);
    this.#ovPose(t, { [k]: HEART_POSE }, { ['handZoom' + k]: 1.6, cuoi: 1, mieng: 0.25, mayL: 0.6, mayR: 0.6, dau: N.dau - m * 6, duration: 0.3, ease: 'back.out(1.6)' });
    t.set(s, { ['tay' + k]: 'tim' }, 0.05);
    t.to(s, { ['heart' + k]: 1, duration: 0.3, ease: 'back.out(3)' }, 0.3);
    t.to(s, { matY: 0.75, duration: 0.12, ease: 'power2.out', yoyo: true, repeat: 1 }, 0.5);         // nháy mắt
    for (let n = 0; n < 2; n++) t.to(s, { ['heart' + k]: 1.25, duration: 0.14, ease: 'power2.out', yoyo: true, repeat: 1 }, 0.75 + n * 0.4);
    t.to(s, { ['heart' + k]: 0, duration: 0.2, ease: 'power2.in' }, 0.3 + hold);
    t.set(s, { ['tay' + k]: 'mo' }, 0.55 + hold);                 // hạ tay thì buông dáng tay: hình bắn tim xuống tới hông trông lạc lõng
    this.#khep(t, 0.4, 0.45 + hold);
    return t;
  }
  vSign(hold = 1.4, { hand = 'auto' } = {}) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand(hand), m = k === 'L' ? -1 : 1;
    if (!k) return this.express('happy', hold);
    this.#faceFront(t);
    this.#ovPose(t, { [k]: VSIGN_POSE }, { ['handZoom' + k]: 1.6, cuoi: 1, mieng: 0.35, mayL: 0.6, mayR: 0.6, dau: N.dau + m * 8, dauX: m * 2, duration: 0.3, ease: 'back.out(1.6)' });
    t.set(s, { ['tay' + k]: 'hai' }, 0.05);
    t.to(s, { matY: 0.75, duration: 0.12, ease: 'power2.out', yoyo: true, repeat: 1 }, 0.5);
    t.to(s, { ['ovCang' + k]: VSIGN_POSE[1] - 8, duration: 0.18, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.75);
    t.set(s, { ['tay' + k]: 'mo' }, 0.45 + hold);
    this.#khep(t, 0.4, 0.35 + hold);
    return t;
  }
  #at39(el, x = null, y = null) {
    const q = el && el.getScreenCTM ? el.getScreenCTM() : null, r = this.svg && this.svg.getScreenCTM ? this.svg.getScreenCTM() : null;
    if (!q || !r || !Math.hypot(r.a, r.b)) return null;
    let px = x, py = y;
    if (px === null) {
      let b; try { b = el.getBBox(); } catch (error) { return null; }
      if (!b || (!b.width && !b.height)) return null;
      px = b.x + b.width / 2; py = b.y + b.height / 2;
    }
    const p = new DOMPoint(px, py).matrixTransform(r.inverse().multiply(q));
    return Number.isFinite(p.x) && Number.isFinite(p.y) ? { x: p.x - this.s.x, y: p.y - this.s.y - DOI_Y } : null;
  }
  #face39() {
    const e = this.el, f = this.#faceCentre(0), r = f.r;
    const guess = { eyeL: { x: f.x - r * 0.3, y: f.y + r * 0.08 }, eyeR: { x: f.x + r * 0.3, y: f.y + r * 0.08 }, browL: { x: f.x - r * 0.3, y: f.y - r * 0.12 },
                    browR: { x: f.x + r * 0.3, y: f.y - r * 0.12 }, mouth: { x: f.x, y: f.y + r * 0.42 }, centre: { x: f.x, y: f.y }, half: r * 0.62, measured: false };
    const pts = { eyeL: this.#at39(e.matL), eyeR: this.#at39(e.matR), browL: this.#at39(e.mayL), browR: this.#at39(e.mayR), mouth: this.#at39(e.momG), centre: this.#at39(e.khuon) };
    if (Object.values(pts).some((p) => !p)) return guess;
    let half = guess.half;
    try {
      const b = e.khuon.getBBox(), p0 = this.#at39(e.khuon, b.x, b.y + b.height / 2), p1 = this.#at39(e.khuon, b.x + b.width, b.y + b.height / 2);
      if (p0 && p1) half = Math.abs(p1.x - p0.x) / 2;
    } catch (error) { /* ước */ }
    return { ...pts, half, measured: true };
  }
  #fit39(k, pose, ref, goal, guess) {
    const s = this.s, keys = [...new Set([...Object.keys(pose), 'ov' + k, 'ovBat' + k, 'ovCang' + k, 'carry' + k])];
    const was = Object.fromEntries(keys.map((key) => [key, s[key]]));
    let best = { bat: guess[0], cang: guess[1], miss: null };
    try {
      Object.assign(s, pose, { ['ov' + k]: 1, ['carry' + k]: 0 });
      const err = (b, c) => { s['ovBat' + k] = b; s['ovCang' + k] = c; this.apDung(); const r = ref(), g = goal(this.#face39()); return r && g ? [g.x - r.x, g.y - r.y] : null; };
      let [b, c] = guess;
      for (let n = 0; n < 14; n++) {
        const e0 = err(b, c);
        if (!e0) break;
        const miss = Math.hypot(e0[0], e0[1]);
        if (best.miss === null || miss < best.miss) best = { bat: b, cang: c, miss };
        (globalThis.__fit39 || (globalThis.__fit39 = [])).push({ k, n, a: [+b.toFixed(1), +c.toFixed(1)], miss: +miss.toFixed(1) });   // DEBUG39
        if (miss < 0.6) break;
        const eb = err(b + 2, c), ec = err(b, c + 2);
        if (!eb || !ec) break;
        const J = [[(e0[0] - eb[0]) / 2, (e0[0] - ec[0]) / 2], [(e0[1] - eb[1]) / 2, (e0[1] - ec[1]) / 2]];
        const lam = 0.5, A = [[J[0][0] ** 2 + J[1][0] ** 2 + lam, J[0][0] * J[0][1] + J[1][0] * J[1][1]], [0, J[0][1] ** 2 + J[1][1] ** 2 + lam]];
        A[1][0] = A[0][1];
        const v = [J[0][0] * e0[0] + J[1][0] * e0[1], J[0][1] * e0[0] + J[1][1] * e0[1]], det = A[0][0] * A[1][1] - A[0][1] * A[1][0];
        if (!det) break;
        let db = (A[1][1] * v[0] - A[0][1] * v[1]) / det, dc = (A[0][0] * v[1] - A[1][0] * v[0]) / det;
        const big = Math.max(Math.abs(db), Math.abs(dc));
        if (big > 25) { db *= 25 / big; dc *= 25 / big; }
        b = clamp(b + db, -80, 175); c = clamp(c + dc, -235, 235);          // cẳng tay gập quá 180° (chéo trước bắp tay) vẫn vẽ được
      }
    } finally { Object.assign(s, was); this.apDung(); }
    return best;
  }
  #tip39(k, shape) {
    const el = this.el.tay[k] && this.el.tay[k][shape] && this.el.tay[k][shape].querySelector('[data-tip39]');
    return () => this.#at39(el);
  }
  #palm39(k, y = 10) { return () => this.#at39(this.el['coTay' + k], 0, y); }
  #ov39(t, k, a, at, d, ease = 'power2.out', fresh = true) {
    if (!a) { t.to(this.s, { ['ov' + k]: 0, duration: d, ease }, at); return; }
    if (fresh) t.to(this.s, { ['ovBat' + k]: a.bat, ['ovCang' + k]: a.cang, duration: 0.02 }, at);
    else t.to(this.s, { ['ovBat' + k]: a.bat, ['ovCang' + k]: a.cang, duration: d, ease }, at);
    t.to(this.s, { ['ov' + k]: 1, ['carry' + k]: 0, duration: d, ease }, at);
  }
  laugh(hold = 1.6) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand('auto'), m = k === 'L' ? -1 : 1;
    hold = clamp(+hold || 1.6, 0.8, 6);
    const T0 = 0.3, mid = T0 + hold * 0.5, end = T0 + hold, standing = s.seat < 0.5 && !(s.ride > 0.5);
    this.#faceFront(t);
    t.to(s, { cuoi: 1, mieng: 1, chum: 0, matY: 0.92, mayL: 0.85, mayR: 0.85, doMa: 0.7, tho: 1, headPitch: -0.6, dauY: -5, dau: N.dau - m * 7, vai: N.vai - 5,
              duration: 0.3, ease: 'back.out(1.6)' }, 0);
    if (k) { this.#ovPose(t, { [k]: LAUGH_BELLY }, {}, 0.35); t.set(s, { ['tay' + k]: 'xoe' }, 0.05); }
    for (let a = T0, n = 0; a < end - 0.05; a += 0.2, n++) {
      const base = a < mid ? N.vai - 5 : N.vai + 2;
      t.to(s, { vai: base + (n % 2 ? 5 : -2), mieng: n % 2 ? 0.7 : 1, duration: 0.2, ease: 'sine.inOut' }, a);
      if (standing) t.to(s, { y: n % 2 ? 0 : -5, duration: 0.2, ease: 'sine.inOut' }, a);
    }
    t.to(s, { headPitch: 0.8, dauY: 13, dau: N.dau + m * 6, tho: 0, duration: 0.4, ease: 'power2.inOut' }, mid);
    if (k) t.to(s, { ['ovCang' + k]: LAUGH_BELLY[1] + 8, duration: 0.4, ease: 'power2.inOut' }, mid);
    t.to(s, { headPitch: 0, dauY: 0, dau: N.dau, mieng: 0.4, matY: 0.35, vai: N.vai, y: 0, duration: 0.3, ease: 'power2.out' }, end);
    if (k) t.set(s, { ['tay' + k]: N['tay' + k] }, end + 0.6);
    this.#khep(t, 0.45, end + 0.4);
    return t;
  }
  wipeTears(hand = 'auto') {
    const t = this.tl(), s = this.s, N = this.NGHI, cry = RigSVG.EXPRESSIONS.crying;
    const busy = (side) => this.holds[side] && s['item' + side] > 0.5;
    const free = ['L', 'R'].filter((side) => !busy(side)), auto = this.#freeHand('auto');
    const first = (hand === 'L' || hand === 'R') && !busy(hand) ? hand : free.includes(auto) ? auto : free[0];
    this.#faceFront(t);
    t.to(s, { ...cry, duration: 0.35, ease: 'power2.out' }, 0);
    t.fromTo(s, { khocY: 0 }, { khocY: 1, duration: 0.9, ease: 'power1.in', immediateRender: false }, 0.2);
    for (const a of [0.4, 0.8]) t.to(s, { vai: cry.vai - 5, dauY: cry.dauY - 3, duration: 0.13, ease: 'power2.out' }, a).to(s, { vai: cry.vai, dauY: cry.dauY, duration: 0.25, ease: 'sine.inOut' }, a + 0.13);
    let at = 1.15;
    if (first) {
      const other = first === 'L' ? 'R' : 'L', hands = free.length === 2 ? [first, other] : [first, first], eyes = [first, other];
      const pose = { ...cry, matY: 0.9, headPitch: 0.4, dauY: cry.dauY + 7, huong: 0 };
      const fits = hands.map((k, n) => this.#fit39(k, { ...pose, ['tay' + k]: 'nam' }, this.#palm39(k, 8),
        (f) => { const eye = f['eye' + eyes[n]], g = eyes[n] === 'L' ? -1 : 1; return { x: eye.x + g * f.half * 0.12, y: eye.y + f.half * 0.18 }; }, eyes[n] === k ? [118, -226] : [105, -212]));
      t.to(s, { headPitch: 0.4, dauY: cry.dauY + 7, matY: 0.9, duration: 0.3, ease: 'sine.inOut' }, at - 0.1);
      hands.forEach((k, n) => {
        const a = fits[n], start = at + n * 1.25, prev = n ? hands[n - 1] : null, g = k === 'L' ? 1 : -1;
        if (prev && prev !== k) { this.#ov39(t, prev, null, start, 0.3, 'power2.inOut'); t.set(s, { ['tay' + prev]: N['tay' + prev] }, start + 0.3); }
        t.set(s, { ['tay' + k]: 'nam' }, start + 0.02);
        this.#ov39(t, k, a, start, 0.3, 'power2.out', prev !== k);
        for (let r = 0; r < 3; r++) t.to(s, { ['ovCang' + k]: a.cang + (r % 2 ? -7 : 7) * g, ['ovBat' + k]: a.bat + (r % 2 ? 2 : -2), dau: N.dau + (eyes[n] === 'L' ? -1 : 1) * (r % 2 ? 3 : 6),
                                          duration: 0.24, ease: 'sine.inOut' }, start + 0.32 + r * 0.24);
        t.to(s, { ['ovCang' + k]: a.cang, ['ovBat' + k]: a.bat, duration: 0.15 }, start + 1.04);
        t.to(s, { khoc: n ? 0 : 0.5, duration: 0.5 }, start + 0.5);
      });
      at += hands.length * 1.25;
      const last = hands[hands.length - 1];
      this.#ov39(t, last, null, at, 0.35, 'power2.inOut');
      t.set(s, { ['tay' + last]: N['tay' + last] }, at + 0.3);
    } else t.to(s, { khoc: 0, duration: 0.6 }, at);
    t.to(s, { tho: 1, vai: N.vai - 4, dauY: -2, headPitch: 0, matY: 0.55, mieng: 0, chum: 0.6, duration: 0.16, ease: 'power2.out' }, at)
     .to(s, { tho: 0, vai: N.vai, duration: 0.3, ease: 'sine.inOut' }, at + 0.16);
    t.to(s, { cuoi: 0.5, mieng: 0.05, chum: 0, matY: 0.12, mayL: 0.65, mayR: 0.65, dau: N.dau + 4, dauY: 0, khoc: 0, duration: 0.35, ease: 'power2.out' }, at + 0.35);
    this.#khep(t, 0.45, at + 1.45);
    return t;
  }
  facepalm(hold = 1.2) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand('auto');
    hold = clamp(+hold || 1.2, 0.6, 6);
    const T0 = 0.5, end = T0 + hold + 0.3;
    this.#faceFront(t);
    const face = { matY: 1, cuoi: -0.45, mieng: 0, chum: 0.2, mayL: 0.85, mayR: 0.85 };
    if (k) {
      const pose = { ['tay' + k]: 'chao', ['handZoom' + k]: 1.3, headPitch: 0.6, dauY: 13, huong: 0, ...face };
      const a = this.#fit39(k, pose, this.#palm39(k, 14), (f) => ({ x: (f.eyeL.x + f.eyeR.x) / 2, y: (f.eyeL.y + f.eyeR.y) / 2 - f.half * 0.12 }), [105, -218]);
      t.set(s, { ['tay' + k]: 'chao' }, 0.05);
      this.#ov39(t, k, a, 0, 0.45, 'power2.inOut');
      t.to(s, { ['handZoom' + k]: 1.3, duration: 0.3 }, 0.1);
    }
    t.to(s, { ...face, headPitch: 0.6, dauY: 13, vai: N.vai + 2, duration: 0.45, ease: 'power2.inOut' }, 0.1);
    const beats = Math.max(2, Math.round(hold / 0.5));
    for (let n = 0; n < beats; n++) t.to(s, { dau: N.dau + (n % 2 ? -5 : 5), duration: hold / beats, ease: 'sine.inOut' }, T0 + n * hold / beats);
    t.to(s, { dau: N.dau, duration: 0.2 }, T0 + hold);
    t.to(s, { tho: 1, duration: 0.3, ease: 'sine.inOut' }, T0 + hold * 0.3)
     .to(s, { tho: 0, vai: N.vai + 6, mieng: 0.22, chum: 0.6, duration: 0.6, ease: 'sine.inOut' }, T0 + hold * 0.3 + 0.3);
    if (k) t.set(s, { ['tay' + k]: N['tay' + k] }, end + 0.3);
    this.#khep(t, 0.5, end);
    return t;
  }
  shush(hold = 1.2) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand('auto'), m = k === 'L' ? -1 : 1;
    hold = clamp(+hold || 1.2, 0.6, 6);
    const face = { matY: -0.18, mayL: 0.9, mayR: 0.9, chum: 1, mieng: 0.2, cuoi: 0 };
    this.#faceFront(t);
    t.to(s, { ...face, headPitch: 0.22, dauY: 4, dau: N.dau - m * 4, vai: N.vai - 2, duration: 0.35, ease: 'power2.out' }, 0);
    if (k) {
      const pose = { ['tay' + k]: 'suyt', ['handZoom' + k]: 1.4, headPitch: 0.22, dauY: 4, dau: N.dau - m * 4, huong: 0, ...face };
      const a = this.#fit39(k, pose, this.#tip39(k, 'suyt'), (f) => ({ x: f.mouth.x, y: f.mouth.y }), [16, -176]);
      t.set(s, { ['tay' + k]: 'suyt' }, 0.05);
      this.#ov39(t, k, a, 0, 0.35, 'back.out(1.4)');
      t.to(s, { ['handZoom' + k]: 1.4, duration: 0.25 }, 0.05);
    }
    for (let n = 0; n < 2; n++) t.to(s, { mieng: 0.28, duration: 0.2, ease: 'sine.out', yoyo: true, repeat: 1 }, 0.45 + n * hold * 0.45);
    t.to(s, { nhinX: m * 1.8, duration: 0.2 }, 0.4 + hold * 0.3).to(s, { nhinX: 0, duration: 0.2 }, 0.4 + hold * 0.65);
    if (k) t.set(s, { ['tay' + k]: N['tay' + k] }, 0.55 + hold);
    this.#khep(t, 0.4, 0.4 + hold);
    return t;
  }
  okSign(hold = 1.2, { hand = 'auto' } = {}) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#gestureHand(hand), m = k === 'L' ? -1 : 1;
    hold = clamp(+hold || 1.2, 0.6, 6);
    if (!k) return this.express('happy', hold);
    this.#faceFront(t);
    const face = { cuoi: 1, mieng: 0.3, mayL: 0.55, mayR: 0.55 };
    const pose = { ['tay' + k]: 'ok', ['handZoom' + k]: 1.6, dau: N.dau + m * 6, huong: 0, ...face };
    const a = this.#fit39(k, pose, this.#tip39(k, 'ok'), (f) => ({ x: f.centre.x + m * f.half * 1.45, y: f['eye' + k].y }), [40, 130]);
    t.to(s, { ...face, dau: N.dau + m * 6, duration: 0.3, ease: 'back.out(1.6)' }, 0);
    t.set(s, { ['tay' + k]: 'ok' }, 0.05);
    this.#ov39(t, k, a, 0, 0.3, 'back.out(1.6)');
    t.to(s, { ['handZoom' + k]: 1.6, duration: 0.25 }, 0.05);
    t.to(s, { ['nhay' + k]: 1, duration: 0.1, ease: 'power2.out' }, 0.4).to(s, { ['nhay' + k]: 0, duration: 0.15, ease: 'power2.in' }, 0.95);
    for (let n = 0; n < 2; n++) t.to(s, { dauY: 6, duration: 0.15, ease: 'power2.out' }, 0.45 + n * 0.4).to(s, { dauY: 0, duration: 0.22, ease: 'power2.inOut' }, 0.6 + n * 0.4);
    t.set(s, { ['tay' + k]: N['tay' + k] }, 0.5 + hold);
    this.#khep(t, 0.4, 0.35 + hold);
    return t;
  }
  salute(hold = 1.2) {
    const t = this.tl(), s = this.s, N = this.NGHI;
    hold = clamp(+hold || 1.2, 0.6, 6);
    const busy = (side) => this.holds[side] && s['item' + side] > 0.5;
    const k = !busy('L') ? 'L' : !busy('R') ? 'R' : null, m = k === 'L' ? -1 : 1;
    if (!k) return this.#headGesture(t, 2, -3);
    this.#faceFront(t);
    const face = { cuoi: 0.15, mieng: 0, chum: 0.1, mayL: -0.15, mayR: -0.15, matY: 0 };
    const pose = { ['tay' + k]: 'chao', ['handZoom' + k]: 1.25, headPitch: -0.3, dauY: -3, huong: 0, ...face };
    const a = this.#fit39(k, pose, this.#tip39(k, 'chao'), (f) => { const b = f['brow' + k]; return { x: b.x + m * f.half * 0.5, y: b.y - f.half * 0.2 }; }, [85, 125]);
    t.to(s, { ...face, headPitch: -0.3, dauY: -3, vai: N.vai - 3, tho: 1, duration: 0.25, ease: 'power2.out' }, 0);
    t.set(s, { ['tay' + k]: 'chao' }, 0.05);
    this.#ov39(t, k, a, 0, 0.24, 'power3.out');
    t.to(s, { ['handZoom' + k]: 1.25, duration: 0.2 }, 0.05);
    this.#chop(t, 0.3 + hold * 0.6);
    const down = 0.3 + hold;
    t.to(s, { ['ovBat' + k]: 6, ['ovCang' + k]: 0, duration: 0.18, ease: 'power3.in' }, down);
    t.set(s, { ['tay' + k]: N['tay' + k] }, down + 0.1);
    t.to(s, { headPitch: 0, dauY: 0, tho: 0, cuoi: 0.6, duration: 0.25 }, down);
    this.#khep(t, 0.35, down + 0.2);
    return t;
  }
  gesture39Probe() {
    const e = this.el, s = this.s, out = {};
    for (const k of ['L', 'R']) {
      const shape = s['tay' + k], g = HANDS_39.includes(shape) ? e.tay[k][shape] : null;
      out['tip' + k] = g ? g.querySelector('[data-tip39]') : null;
      out['chao' + k] = shape === 'chao' ? 1 : 0;
      out['ov' + k] = +clamp(s['ov' + k] || 0, 0, 1).toFixed(3);
      out['wink' + k] = +clamp(s['nhay' + k] || 0, 0, 1).toFixed(3);
      out['hand' + k] = e.tay[k] && e.tay[k][shape] ? e.tay[k][shape] : null;          // cả bàn tay đang hiện (nắm tay lau mắt, bàn tay ôm bụng)
    }
    Object.assign(out, { eyeL: e.matL, eyeR: e.matR, browL: e.mayL, browR: e.mayR, mouth: e.momG, face: e.khuon,
                         pitch: +(s.headPitch || 0).toFixed(3), drop: +((s.dauY || 0) - (this.NGHI.dauY || 0)).toFixed(2), tilt: +((s.dau || 0) - (this.NGHI.dau || 0)).toFixed(2),
                         shoulders: +(s.vai || 0).toFixed(2), mouthOpen: +(s.mieng || 0).toFixed(3), eyesShut: +(s.matY || 0).toFixed(3), tears: +(s.khoc || 0).toFixed(3) });
    return out;
  }
  scratchHead(hand = 'auto') {
    const t = this.tl(), s = this.s, k = this.#freeHand(hand), m = k === 'L' ? -1 : 1;
    this.#faceFront(t);
    t.to(s, { ['ovBat' + k]: NAPE_POSE[0], ['ovCang' + k]: NAPE_POSE[1], ['sauDau' + k]: 1, duration: 0.02 }, 0);      // tween ngắn, không `set` ở mốc 0 (xem checkWatch)
    t.set(s, { ['tay' + k]: 'nam' }, 0.05);
    t.to(s, { ['ov' + k]: 1, dau: this.NGHI.dau - m * 8, dauX: -m * 3, nhinY: -1.6, nhinX: m, cuoi: 0.6, matY: 0.3, mayL: 0.7, mayR: 0.7, doMa: 0.5,
              duration: 0.4, ease: 'power2.out' }, 0);
    for (let n = 0; n < 4; n++) t.to(s, { ['ovCang' + k]: NAPE_POSE[1] + (n % 2 ? 10 : -10), duration: 0.14, ease: 'sine.inOut' }, 0.45 + n * 0.14);
    t.to(s, { ['ovBat' + k]: 50, ['ovCang' + k]: 160, duration: 0.25, ease: 'sine.inOut' }, 1.2);
    t.set(s, { ['tay' + k]: 'mo' }, 1.3);                 // buông tay: bàn tay thả lỏng, không còn nắm (nắm tay ngang vai đọc thành giơ nắm đấm)
    this.#khep(t, 0.3, 1.45, { ['sauDau' + k]: 1 });
    t.set(s, { ['sauDau' + k]: 0 }, 1.76);
    return t;
  }
  headInHands(hold = 1.4) {
    const t = this.tl(), s = this.s;
    this.#faceFront(t);
    t.to(s, { ovBatL: FACE_HANDS_POSE[0], ovBatR: FACE_HANDS_POSE[0], ovCangL: FACE_HANDS_POSE[1], ovCangR: FACE_HANDS_POSE[1], duration: 0.02 }, 0);   // tween ngắn (xem checkWatch)
    t.set(s, { tayL: 'xoe', tayR: 'xoe' }, 0.05);
    t.to(s, { ovL: 1, ovR: 1, carryL: 0, carryR: 0, dauY: 18, matY: 0.85, cuoi: -0.7, mieng: 0.2, mayL: 1, mayR: 1, vai: this.NGHI.vai - 4, duration: 0.4, ease: 'power2.out' }, 0);
    for (let n = 0; n < 3; n++) t.to(s, { dau: (n % 2 ? -1 : 1) * 6, duration: 0.22, ease: 'sine.inOut' }, 0.45 + n * 0.22);
    t.to(s, { dau: this.NGHI.dau, duration: 0.2 }, 0.45 + 3 * 0.22);
    t.to(s, { mieng: 0.05, duration: 0.3 }, 0.45 + hold * 0.6);
    this.#khep(t, 0.5, 0.45 + hold);
    return t;
  }
  bow(depth = 1) {
    const t = this.tl(), s = this.s, d = clamp(depth, 0.3, 1.5);
    this.#openUp(t);
    this.#faceFront(t);
    t.to(s, { dauY: 24 * d, vai: this.NGHI.vai + 6 * d, seat: s.seat > 0.5 ? s.seat : 0.12 * d, matY: 0.8, cuoi: 0.6, duration: 0.45, ease: 'power2.inOut' }, 0);
    t.to(s, { dauY: 0, vai: this.NGHI.vai, seat: s.seat, matY: 0, cuoi: 1, duration: 0.4, ease: 'power2.out' }, 1.05);
    this.#khep(t, 0.35, 1.45);
    return t;
  }
  wai() {
    const t = this.tl(), s = this.s;
    this.#faceFront(t);
    t.set(s, { tayL: 'xoe', tayR: 'xoe' }, 0.05);
    t.to(s, { batL: WAI_POSE[0], batR: WAI_POSE[0], cangL: WAI_POSE[1], cangR: WAI_POSE[1], carryL: 0, carryR: 0, cuoi: 0.8, duration: 0.4, ease: 'power2.out' }, 0);
    t.to(s, { dauY: 10, matY: 0.6, duration: 0.35, ease: 'power2.inOut' }, 0.45)
     .to(s, { dauY: 0, matY: 0, cuoi: 1, duration: 0.35, ease: 'power2.out' }, 1.15);
    this.#khep(t, 0.45, 1.6);
    return t;
  }
  handshake(target = null) {
    const t = this.tl(), s = this.s, N = this.NGHI;
    const dir = this.#towards(target, 'R'), k = this.#holdsFree(dir > 0 ? 'R' : 'L');
    const pose = this.#meetAngles(target, k, 0.55) || { bat: SHAKE_POSE[0], cang: SHAKE_POSE[1] };
    this.#stage(t, [k]);
    t.set(s, { ['tay' + k]: 'xoe' }, 0.05);
    t.to(s, { ['bat' + k]: pose.bat, ['cang' + k]: pose.cang, ['carry' + k]: 0, than: N.than - dir * 3, dau: N.dau + dir * 3, nhinX: dir * 1.6, cuoi: 1, mayL: 0.5, mayR: 0.5,
              duration: 0.45, ease: 'power2.out' }, 0);
    for (let n = 0; n < 3; n++) {
      t.to(s, { ['bat' + k]: pose.bat + 4, ['cang' + k]: pose.cang - 6, duration: 0.13, ease: 'sine.inOut' }, 0.5 + n * 0.26)
       .to(s, { ['bat' + k]: pose.bat - 3, ['cang' + k]: pose.cang + 4, duration: 0.13, ease: 'sine.inOut' }, 0.63 + n * 0.26);
    }
    this.#khep(t, 0.45, 1.35);
    return t;
  }
  #meetAngles(anchor, k, drop) {
    const target = anchor && anchor.live ? anchor.live : anchor;
    if (!(target && target.el && target.svg && this.svg.getScreenCTM && target.svg.getScreenCTM)) return null;
    const other = this.#towards(anchor, k) > 0 ? 'L' : 'R';
    const sv = this.svg.getBoundingClientRect(), unit = Math.min(sv.width / KHUNG.w, sv.height / KHUNG.h) || 1;
    const ox = sv.left + (sv.width - KHUNG.w * unit) / 2, oy = sv.top + (sv.height - KHUNG.h * unit) / 2, s = this.s;
    let mine = new DOMPoint(0, 0).matrixTransform(this.el['bat' + k].getScreenCTM()), theirs = new DOMPoint(0, 0).matrixTransform(target.el['bat' + other].getScreenCTM());
    if (target !== anchor && #shoulderX in target) {
      const ts = target.svg.getBoundingClientRect(), tu = Math.min(ts.width / KHUNG.w, ts.height / KHUNG.h) || unit;
      const toy = ts.top + (ts.height - KHUNG.h * tu) / 2;
      mine = { x: this.centerX() + (this.#shoulderX(k) - KHUNG.w / 2) * unit, y: oy + (this.#shoulderY() + (s.y || 0) + DOI_Y) * unit };
      theirs = { x: anchor.centerX() + (target.#shoulderX(other) - KHUNG.w / 2) * tu, y: toy + (target.#shoulderY() + (target.s.y || 0) + DOI_Y) * tu };
    }
    const upper = DAI.canhTay * this.nv.daiCanhTay, fore = DAI.cangTay * this.nv.daiCangTay, reach = upper + fore;
    const ts = target.svg.getBoundingClientRect(), theirUnit = Math.min(ts.width / KHUNG.w, ts.height / KHUNG.h) || unit;
    const theirReach = target.nv ? DAI.canhTay * (target.nv.daiCanhTay || 1) + DAI.cangTay * (target.nv.daiCangTay || 1) : reach;
    const meetY = (mine.y + theirs.y) / 2 + drop * (reach * unit + theirReach * theirUnit) / 2;
    const meetX = (mine.x + theirs.x) / 2 + Math.sign(theirs.x - mine.x) * 6 * unit;
    const sx = this.#shoulderX(k), sy = this.#shoulderY();
    const mx = (meetX - ox) / unit - s.x, my = (meetY - oy) / unit - s.y - DOI_Y;
    const dx = mx - sx, dy = my - sy, d = Math.max(1, Math.hypot(dx, dy));
    const phi = Math.atan2(dy, dx) * 180 / Math.PI, toward = k === 'L' ? phi - 90 : 90 - phi;      // 0 = thõng xuống, dương = đưa ra phía tay ấy
    if (d >= reach * 0.98) return { bat: clamp(chuanHoaGoc(toward), -15, 172), cang: 6 };
    const alpha = Math.acos(clamp((upper * upper + d * d - fore * fore) / (2 * upper * d), -1, 1)) * 180 / Math.PI;
    const beta = Math.acos(clamp((upper * upper + fore * fore - d * d) / (2 * upper * fore), -1, 1)) * 180 / Math.PI;
    return { bat: clamp(chuanHoaGoc(toward - alpha), -15, 172), cang: 180 - beta };
  }
  #faceFront(t, d = 0.3) {
    if (Math.abs(this.s.huong) > 0.02) t.to(this.s, { huong: 0, duration: d, ease: 'sine.inOut' }, 0);
  }
  #holdsFree(preferred) {
    const busy = (side) => this.holds[side] && this.s['item' + side] > 0.5;
    return busy(preferred) && !busy(preferred === 'L' ? 'R' : 'L') ? (preferred === 'L' ? 'R' : 'L') : preferred;
  }
  examine(target = null, part = 'ears', hold = 1.4) {
    const spot = { ears: 'head', eyes: 'eyes', teeth: 'mouth' }[part];
    if (!spot) throw new Error(`[character] examine: part must be 'ears', 'eyes' or 'teeth', got ${JSON.stringify(part)}`);
    const t = this.tl(), s = this.s, N = this.NGHI, reach = this.#reachLow(target, null, spot), { k, upper, fore } = reach, m = k === 'L' ? -1 : 1;
    this.#leanTo(t, reach, 'nam');
    t.set(s, { ['gadget' + k]: 1 }, 0.1);
    t.to(s, { dau: N.dau + m * 6 + reach.lean * 0.8, dauY: 9, mayL: 0.2, mayR: 0.2, cuoi: 0.45, chum: 0.25, duration: 0.35, ease: 'sine.inOut' }, 0.45);
    this.#lookTo(t, { x: reach.tx, y: reach.ty }, 0.4, { d: 0.4 });
    t.to(s, { ['bat' + k]: upper + 3, ['cang' + k]: fore - 5, duration: 0.25, ease: 'sine.inOut' }, 0.5 + hold * 0.45);
    t.to(s, { ['bat' + k]: upper, ['cang' + k]: fore, duration: 0.25, ease: 'sine.inOut' }, 0.5 + hold * 0.8);
    t.to(s, { dauY: 12, cuoi: 0.9, chum: 0, mayL: 0.5, mayR: 0.5, duration: 0.18, ease: 'sine.out', yoyo: true, repeat: 1 }, 0.5 + hold);
    this.#khep(t, 0.5, 0.9 + hold);
    return t;
  }
  giveTreat(target = null, { kind = 'treat' } = {}) {
    if (kind !== 'treat' && kind !== 'pill') throw new Error(`[character] giveTreat: kind must be 'treat' or 'pill', got ${JSON.stringify(kind)}`);
    const t = this.tl(), s = this.s, N = this.NGHI, reach = this.#reachLow(target, null, 'mouth'), { k, upper, fore } = reach;
    this.#leanTo(t, reach, 'nam');
    t.set(s, { ['gadget' + k]: kind === 'pill' ? 3 : 2 }, 0.05);
    t.to(s, { cuoi: 1, mieng: 0.25, mayL: 0.6, mayR: 0.6, duration: 0.3 }, 0.4);
    t.to(s, { ['bat' + k]: upper + 3, ['cang' + k]: fore - 4, duration: 0.25, ease: 'sine.out' }, 0.6);
    t.set(s, { ['gadget' + k]: 0 }, 1.05);
    t.to(s, { ['bat' + k]: upper - 4, ['cang' + k]: fore + 6, dauY: N.dauY + 3, duration: 0.18, ease: 'power2.out' }, 1.05);
    this.#khep(t, 0.5, 1.4);
    return t;
  }
  offerHand(target = null, hold = 1.6) {
    const t = this.tl(), s = this.s, reach = this.#reachLow(target, null, 'tongue', 0.5), { k, upper, fore } = reach;
    this.#leanTo(t, reach, 'xoe');
    t.to(s, { cuoi: 1, mieng: 0.3, mayL: 0.6, mayR: 0.6, duration: 0.3 }, 0.4);
    for (let a = 0.6, i = 0; a + 0.3 <= 0.6 + hold; a += 0.3, i++) t.to(s, { ['bat' + k]: upper + (i % 2 ? -0.5 : 0.5), ['cang' + k]: fore + (i % 2 ? 0.7 : -0.7), duration: 0.3, ease: 'sine.inOut' }, a);      // nhột khẽ — nhích nhiều thì tay rời đầu lưỡi
    this.#khep(t, 0.5, 0.6 + hold);
    return t;
  }
  offerCheek(hold = 1.8) {
    const t = this.tl(), s = this.s, N = this.NGHI;
    t.to(s, { dauY: N.dauY + 9, dau: N.dau + 12, dauX: N.dauX + 3, matY: 0.7, nhinY: 1.5, cuoi: 1, mieng: 0.35, duration: 0.35, ease: 'power2.out' }, 0);
    for (let a = 0.4, i = 0; a + 0.4 <= 0.35 + hold; a += 0.4, i++) t.to(s, { dau: N.dau + (i % 2 ? 12 : 9), duration: 0.4, ease: 'sine.inOut' }, a);
    this.#khep(t, 0.45, 0.35 + hold);
    return t;
  }
  brush(target = null, strokes = 4) {
    const t = this.tl(), s = this.s, reach = this.#reachLow(target, null, 'body'), { k, upper, fore } = reach;
    this.#leanTo(t, reach, 'nam');
    t.set(s, { ['gadget' + k]: 4 }, 0.1);
    for (let n = 0; n < strokes; n++) {
      t.to(s, { ['bat' + k]: upper + 7, ['cang' + k]: fore - 6, duration: 0.24, ease: 'sine.inOut' }, 0.48 + n * 0.42)
       .to(s, { ['bat' + k]: upper - 4, ['cang' + k]: fore + 8, duration: 0.18, ease: 'sine.inOut' }, 0.72 + n * 0.42);
    }
    this.#chop(t, 1.0);
    this.#khep(t, 0.5, 0.5 + strokes * 0.42);
    return t;
  }
  leash(pet) {
    if (!pet || !pet.el || !pet.el.vong || pet instanceof RigSVG) throw new Error('[character] leash(pet): pet must be a pet rig (createPet(...).rig)');
    const s = this.s, k = ['R', 'L'].find((side) => this.holds[side] && s['item' + side] > 0.5 && this.el['item' + side].querySelector('[data-leash]'));
    if (!k) throw new Error('[character] leash: the character is not holding a leash — give it one: createCharacter(host, { id, items: { R: "leash" } })');
    if (this.leashed && this.leashed !== pet && s.leash >= 0.5) throw new Error('[character] leash: already walking another pet — unleash() first');
    this.leashed = pet; this.leashHand = k;
    pet.onDraw = () => this.#drawLeash();
    const t = this.tl();
    t.to(s, { dauY: 6, nhinY: 2.2, cuoi: 0.9, duration: 0.3, ease: 'sine.out' }, 0);
    t.set(s, { leash: 1 }, 0.35);
    this.#khep(t, 0.4, 0.55, { leash: 1 });
    return t;
  }
  unleash() {
    if (!this.leashed || this.s.leash < 0.5) throw new Error('[character] unleash: the character is not walking a pet — leash(pet) first');
    const t = this.tl(), s = this.s;
    t.to(s, { dauY: 6, nhinY: 2.2, duration: 0.3, ease: 'sine.out' }, 0);
    t.set(s, { leash: 0 }, 0.35);
    this.#khep(t, 0.4, 0.55, { leash: 0 });
    return t;
  }
  listen(target = null, hold = 1.6) {
    const t = this.tl(), s = this.s, N = this.NGHI, reach = this.#reachLow(target, null, 'body'), { k, upper, fore } = reach, m = k === 'L' ? -1 : 1;
    this.#leanTo(t, reach, 'nam');
    t.set(s, { ['tool' + k]: 1 }, 0.1);
    t.to(s, { ['cang' + k]: fore - 4, ['bat' + k]: upper + 2, duration: 0.2, ease: 'sine.out' }, 0.45);
    t.to(s, { dau: N.dau + m * 8 + reach.lean * 0.8, nhinX: -m * 1.6, nhinY: -1.6, mayL: 0.15, mayR: 0.15, cuoi: 0.4, duration: 0.35, ease: 'sine.inOut' }, 0.6);
    t.to(s, { ['bat' + k]: upper - 3, ['cang' + k]: fore + 4, duration: 0.25, ease: 'sine.inOut' }, 0.6 + hold * 0.5);
    t.to(s, { dauY: 10, cuoi: 0.9, mayL: 0.5, mayR: 0.5, duration: 0.18, ease: 'sine.out', yoyo: true, repeat: 1 }, 0.6 + hold);
    this.#khep(t, 0.5, 1.0 + hold);
    return t;
  }
  inject(target = null) {
    const t = this.tl(), s = this.s, N = this.NGHI;
    const k = ['R', 'L'].find((side) => this.holds[side] && this.el['item' + side].querySelector('[data-syringe]'));
    if (!k) throw new Error('[character] inject: the character is not holding a syringe — give it one: createCharacter(host, { id, items: { R: "syringe" } })');
    const stowed = s['item' + k] < 0.5;
    if (stowed) t.to(s, { ['item' + k]: 1, duration: 0.15 }, 0);
    const reach = this.#reachLow(target, k, 'body'), { upper, fore } = reach;
    if (reach.across) throw new Error(`[character] inject: the pet is on the ${k === 'R' ? 'left' : 'right'} but the syringe is in the ${k === 'R' ? 'right' : 'left'} hand — stand the pet on the ${k === 'R' ? 'right' : 'left'} of the character, or give the syringe to the other hand (items: { ${k === 'R' ? 'L' : 'R'}: "syringe" })`);
    t.to(s, { ['carry' + k]: 0, duration: 0.15 }, 0);
    this.#leanTo(t, reach, 'nam');
    t.to(s, { ['itemTilt' + k]: 35, duration: 0.4, ease: 'power2.out' }, 0.05);
    t.to(s, { mayL: 0.1, mayR: 0.1, cuoi: 0.2, chum: 0.3, duration: 0.25 }, 0.4);                 // tập trung
    t.to(s, { ['bat' + k]: upper + 3, ['cang' + k]: fore - 3, duration: 0.18, ease: 'power2.out' }, 0.55);
    t.to(s, { ['plunger' + k]: 1, duration: 0.7, ease: 'sine.inOut' }, 0.8);
    t.to(s, { ['bat' + k]: upper, ['cang' + k]: fore, duration: 0.2, ease: 'power2.in' }, 1.55);
    t.to(s, { cuoi: 0.95, chum: 0, mayL: 0.5, mayR: 0.5, duration: 0.25 }, 1.6);                 // xong rồi
    this.#khep(t, 0.5, 1.85, { ['plunger' + k]: 0, ...(stowed ? { ['item' + k]: 0 } : {}) });
    return t;
  }
  static TEMP_POSE = [40, 145];            // giơ nhiệt kế lên SÁT MẶT, ngang cằm (khuỷu hạ sát sườn, cẳng tay gập dựng): đầu đo chĩa lên, thẻ số bên đầu
  static TEMP_SIDE = 0.6;                  // lúc đọc: tâm nhiệt kế cách tâm mặt bấy nhiêu bề ngang đầu, về phía con vật (lượt bốn)
  static TEMP_ZOOM = 2.0;                  // nhiệt kế phóng to lúc đọc
  static TEMP_TIP = 34;                    // đầu đo cách cổ tay (đơn vị khung) theo hướng bàn tay
  static TEMP_READ = 1.6;                  // giữ dáng đọc nhiệt kế bấy nhiêu giây (đợt 35, lượt ba: ≥ 1,2 s)
  static TEMP_TURN = 0.3;                  // lúc đọc: QUAY người / mặt 3/4 về phía nhiệt kế (chỉ liếc mắt thì ở góc trung không đọc ra)
  static WEIGH_READING = '4.2 kg';         // số cân khi không ai cho (`reading`), và cân không ghi số
  static zeroReading(text) { return String(text).replace(/\d+(?:([.,])\d+)?/, (all, mark) => (mark ? '0' + mark + '0' : '0')); }
  #drawScales() {
    if (!this.scaleShows) return;
    const s = this.s;
    for (const item of this.scaleShows) {
      const c = this.#carriedNow(), on = c && c.pet === item.pet && s.om >= 0.5 && s.omScale >= 0.5 && s.omRise < 0.5;
      const want = on ? item.text : item.zero;
      if (item.el.textContent !== want) item.el.textContent = want;
    }
  }
  #reading(entry) {
    this.readings = this.readings || [];
    const key = JSON.stringify(entry), found = this.readings.findIndex((item) => JSON.stringify(item) === key);
    if (found >= 0) return found + 1;
    this.readings.push(entry);
    return this.readings.length;
  }
  #scaleSpot(scale, petSide) {
    if (scale === null || scale === undefined) return { x: HONG.x - petSide * 125 + this.s.x, y: KHUNG.h - 12 - 17, text: null };
    if (typeof scale.x === 'number' && typeof scale.y === 'number' && !scale.nodeType) return { x: scale.x, y: scale.y, text: null };
    const svg = scale.svg || (scale.querySelector ? (scale.matches && scale.matches('svg[data-prop]') ? scale : scale.querySelector('svg[data-prop]')) : null);
    if (!svg || svg.getAttribute('data-prop') !== 'scale') throw new Error('[character] weigh(pet, scale): scale must be a "scale" prop (createProp(host, "scale")), the element holding it, or a point { x, y } in the 400 × 470 frame (the top of its platform)');
    const r = svg.getBoundingClientRect(), inv = this.svg.getScreenCTM().inverse();
    const top = new DOMPoint(r.left + r.width / 2, r.top + r.height * (458 - 17) / 470).matrixTransform(inv);
    const label = svg.querySelector('text');
    return { x: top.x, y: top.y, text: label ? label.getAttribute('data-reading') || label.textContent : null };
  }
  weigh(pet, scale = null, { reading = null, hold = 1.6, display = null } = {}) {
    if (!pet || !pet.svg || typeof pet.apDung !== 'function' || !pet.el || !pet.el.dau || pet instanceof RigSVG) throw new Error('[character] weigh(pet, scale): pet must be a pet rig (createPet(...).rig)');
    if (this.s.om >= 0.5) throw new Error('[character] weigh: already carrying a pet — putDown() first, or weigh it before picking it up');
    if (reading !== null && typeof reading !== 'string') throw new Error(`[character] weigh: reading must be a string such as '4.2 kg', got ${JSON.stringify(reading)}`);
    if (!(typeof hold === 'number' && hold > 0)) throw new Error(`[character] weigh: hold must be a number of seconds > 0, got ${JSON.stringify(hold)}`);
    const t = this.carry(pet), s = this.s, N = this.NGHI, home = this.carried.reach;
    let c = this.carried;
    const inv = this.svg.getScreenCTM().inverse(), root = (x, y) => new DOMPoint(x, y).matrixTransform(inv);
    const paws = ['tnBan', 'txBan', 'snBan', 'sxBan'].map((key) => pet.el[key]).filter(Boolean).map((el) => el.getBoundingClientRect()).filter((r) => r.height > 0);
    const frame = pet.svg.getBoundingClientRect(), bodyR = (pet.el.than || pet.svg).getBoundingClientRect(), headR = pet.el.dau.getBoundingClientRect();
    const feetY = root(0, paws.length ? Math.max(...paws.map((r) => r.bottom)) : frame.bottom).y, crown = root(0, Math.min(headR.top, bodyR.top)).y;
    const middle = paws.length ? (root(Math.min(...paws.map((r) => r.left)), 0).x + root(Math.max(...paws.map((r) => r.right)), 0).x) / 2 : root(bodyR.left + bodyR.width / 2, 0).x;
    const vb = pet.svg.viewBox && pet.svg.viewBox.baseVal;
    const offX = vb && vb.width ? ((pet.s.x || 0) + (typeof pet.dropX === 'function' ? pet.dropX() : 0)) * c.from.w / vb.width : 0, offY = vb && vb.height ? (pet.s.y || 0) * c.from.h / vb.height : 0;
    const side = home.tx >= HONG.x ? 1 : -1, spot = this.#scaleSpot(scale, side);
    const onScale0 = { x: spot.x - (middle - offX - c.from.x), y: spot.y - (feetY - offY - c.from.y) };
    if (c.scale && (Math.abs(c.scale.x - onScale0.x) > 1e-6 || Math.abs(c.scale.y - onScale0.y) > 1e-6)) {
      const copy = { ...c };
      this.carriedList.push(copy); this.carried = copy; s.omSlot = this.carriedList.length - 1;
      t.set(s, { omSlot: s.omSlot }, 0);
      c = copy;
    }
    c.scale = onScale0;
    const n = this.#reading({ text: reading || spot.text || RigSVG.WEIGH_READING, x: spot.x, y: c.scale.y + (crown - offY - c.from.y) - 8 });
    const shown = display || (scale && (scale.svg || scale.querySelector) ? scale : null);
    const screen = shown && (shown.svg || shown).querySelector && (shown.svg || shown).querySelector('svg[data-prop="scale"] text, text');
    if (shown && !screen) throw new Error('[character] weigh: display must be a "scale" prop made with a reading (createProp(host, "scale", { reading: "0.0 kg" }))');
    if (screen) {
      if (!screen.hasAttribute('data-reading')) screen.setAttribute('data-reading', screen.textContent);
      const text = reading || spot.text || RigSVG.WEIGH_READING, zero = RigSVG.zeroReading(text);
      this.scaleShows = (this.scaleShows || []).filter((item) => item.el !== screen).concat([{ el: screen, pet, text, zero }]);
      if (screen.textContent !== zero) screen.textContent = zero;
    }
    const was = { seat: s.seat, kneel: s.kneel };
    s.seat = 1; s.kneel = 1;
    const onScale = this.#reachLow({ x: spot.x, y: spot.y - (feetY - crown) * 0.45 }, null, 'body');
    s.seat = was.seat; s.kneel = was.kneel;
    const other = onScale.k === 'L' ? 'R' : 'L', otherArm = onScale.bend ? -onScale.bend * 0.5 : onScale.upper * 0.6;
    const down = { seat: 1, kneel: 1, than: N.than - onScale.lean, dau: N.dau + onScale.lean * 0.8, dauY: 7, nhinY: 2.4, nhinX: clamp((onScale.tx - HONG.x) * 0.02, -3, 3) };
    const T1 = 1.6;
    t.to(s, { ['bat' + onScale.k]: onScale.upper, ['cang' + onScale.k]: onScale.fore, ['bat' + other]: otherArm, ['cang' + other]: -40, ['aim' + onScale.k]: 1, omScale: 1, duration: 0.02 }, T1);
    t.set(s, { tayL: 'xoe', tayR: 'xoe' }, T1 + 0.02);
    s.seat = 1; s.kneel = 1;
    const kneelLook = this.#lookAngles({ x: onScale.tx, y: onScale.ty });
    s.seat = was.seat; s.kneel = was.kneel;
    t.to(s, { ...kneelLook, duration: 0.6, ease: 'power2.inOut' }, T1);
    t.to(s, { ...down, duration: 0.6, ease: 'power2.inOut' }, T1);
    t.to(s, { omRise: 0, duration: 0.65, ease: 'power2.inOut' }, T1);
    const R = T1 + 0.7;
    this.#lookTo(t, { x: spot.x - s.x, y: c.scale.y + (crown - offY - c.from.y) - 30 - (s.y || 0) - DOI_Y }, R, { d: 0.55 });
    t.to(s, { ['bat' + onScale.k]: N['bat' + onScale.k], ['cang' + onScale.k]: N['cang' + onScale.k], ['bat' + other]: N['bat' + other], ['cang' + other]: N['cang' + other],
              seat: N.seat, kneel: 0, than: N.than, dau: N.dau + (spot.x > HONG.x + s.x ? 4 : -4), dauY: 8, nhinX: clamp((spot.x - s.x - HONG.x) * 0.02, -3, 3), nhinY: LOOK_DOWN.eyes, matY: LOOK_DOWN.lids, cuoi: 0.7,
              duration: 0.55, ease: 'power2.inOut' }, R);
    t.set(s, { tayL: N.tayL, tayR: N.tayR }, R + 0.25);
    t.to(s, { readoutN: n, duration: 0.02 }, R + 0.3);
    t.to(s, { readout: 1, mayL: 0.7, mayR: 0.7, duration: 0.35, ease: 'back.out(1.8)' }, R + 0.32);
    t.to(s, { dauY: 11, cuoi: 1, duration: 0.18, ease: 'sine.out', yoyo: true, repeat: 1 }, R + 0.45 + hold * 0.6);
    const B = R + 0.55 + hold;
    t.to(s, { readout: 0, duration: 0.25, ease: 'power2.in' }, B - 0.1);
    t.to(s, { ...kneelLook, duration: 0.6, ease: 'power2.inOut' }, B);
    t.to(s, { ['bat' + onScale.k]: onScale.upper, ['cang' + onScale.k]: onScale.fore, ['bat' + other]: otherArm, ['cang' + other]: -40, ...down, matY: 0, duration: 0.6, ease: 'power2.inOut' }, B);
    this.#lookTo(t, null, B + 0.65, { d: 0.6 });
    t.set(s, { tayL: 'xoe', tayR: 'xoe' }, B + 0.3);
    t.to(s, { omRise: 1, seat: N.seat, kneel: 0, than: N.than, dau: N.dau, dauY: 3, nhinY: 1.8, nhinX: 0, cuoi: 1, duration: 0.7, ease: 'power2.inOut' }, B + 0.65);
    const D = B + 1.4, back = home.k === 'L' ? 'R' : 'L';
    t.to(s, { omScale: 0, ['bat' + home.k]: home.upper, ['cang' + home.k]: home.fore, ['bat' + back]: home.bend ? -home.bend : home.upper * 0.6, ['cang' + back]: -40, duration: 0.02 }, D);
    if (home.crouch) t.to(s, { seat: home.crouch, duration: 0.5, ease: 'power2.inOut' }, D);
    this.#lookTo(t, { x: home.tx, y: home.ty }, D, { d: 0.55, huong: c.facing });
    t.to(s, { omRise: 0, dauY: 7, nhinY: 2.4, duration: 0.55, ease: 'power2.inOut' }, D);
    t.to(s, { huong: c.facing, duration: 0.5, ease: 'sine.inOut' }, D);
    t.set(s, { om: 0 }, D + 0.6);
    this.#khep(t, 0.45, D + 0.65, { om: 0, omRise: 0, omScale: 0, huong: c.facing, kneel: 0, seat: was.seat });
    return t;
  }
  #petOf(target) {
    const rig = target && (target.el ? target : target.rig || (target.live && target.live.el ? target.live : null));
    return rig && typeof rig.careLevel === 'function' && rig.careBy ? rig : null;
  }
  #careHand(t, target, part) {
    const s = this.s, k = this.#reachLow(target, null, part).tx < HONG.x ? 'L' : 'R', keep = {};
    for (const side of ['L', 'R']) if (this.holds[side] && s['item' + side] > 0.5) { t.to(s, { ['item' + side]: 0, ['carry' + side]: 0, duration: 0.15 }, 0); keep['item' + side] = 1; }
    return { reach: this.#reachLow(target, k, part), keep };
  }
  #careFor(pet, key, name) {
    if (!pet) return;
    const other = [...(this.caring || [])].find((rig) => rig !== pet && rig.careBy && rig.careBy.has(this) && this.s[key] > 0.5);
    if (other) throw new Error(`[character] ${name}: this person already put one on another pet — one pet per person (use another person for the second pet)`);
    (this.caring || (this.caring = new Set())).add(pet);
    pet.careBy.add(this);
  }
  #armTo(k, x, y, sx = this.#shoulderX(k), sy = this.#shoulderY()) {
    const a = DAI.canhTay * this.nv.daiCanhTay, b = DAI.cangTay * this.nv.daiCangTay, deg = 180 / Math.PI;
    const d = clamp(Math.hypot(x - sx, y - sy), Math.abs(a - b) + 1, a + b - 0.5), phi = Math.atan2(y - sy, x - sx) * deg;
    const alpha = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)) * deg;
    const [u1, u2] = [phi + alpha, phi - alpha], low = (u) => sy + a * Math.sin(u / deg);
    const phiU = low(u1) >= low(u2) ? u1 : u2, ex = sx + a * Math.cos(phiU / deg), ey = sy + a * Math.sin(phiU / deg);
    const phiF = Math.hypot(x - sx, y - sy) > a + b - 0.5 ? phiU : Math.atan2(y - ey, x - ex) * deg;
    const bat = k === 'R' ? 90 - phiU : phiU - 90, cang = k === 'R' ? phiU - phiF : phiF - phiU;
    return { bat: clamp(chuanHoaGoc(bat), -60, 172), cang: chuanHoaGoc(cang), dir: phiF };
  }
  #stoopFor(t, reach, min) {
    const s = this.s, low = s.seat > 0.5 || s.kneel > 0.5, crouch = low ? 0 : Math.max(reach.crouch || 0, min);
    const drop = DAI.dui * this.nv.daiDui * this.nv.coChan * 0.72 * crouch, sy = this.#shoulderY() + drop;
    if (crouch) t.to(s, { seat: crouch, duration: 0.45, ease: 'power2.inOut' }, 0);
    t.to(s, { aimL: 1, aimR: 1, duration: 0.3, ease: 'sine.inOut' }, 0);
    return (k, x, y) => this.#armTo(k, x, y, this.#shoulderX(k), sy);
  }
  bandage(target = null, wraps = 3) {
    const pet = this.#petOf(target);
    if (target && typeof target === 'object' && (target.el || target.rig) && !pet) throw new Error('[character] bandage(pet): the target must be a pet rig (createPet(...).rig)');
    if (!(Number.isFinite(wraps) && wraps >= 1)) throw new Error(`[character] bandage: wraps must be a number ≥ 1, got ${JSON.stringify(wraps)}`);
    this.#careFor(pet, 'petWrap', 'bandage');
    const t = this.tl(), s = this.s, N = this.NGHI, { reach, keep } = this.#careHand(t, target, 'leg'), { k, tx, ty } = reach;
    const o = k === 'L' ? 'R' : 'L', side = tx >= HONG.x ? 1 : -1, arm = this.#stoopFor(t, reach, 0.4);
    const facing = s.huong, turn = clamp(facing + side * RigSVG.BANDAGE_TURN, -1, 1);
    t.to(s, { huong: turn, duration: 0.45, ease: 'sine.inOut' }, 0);
    s.huong = turn;
    const holdLeg = arm(o, tx - side * 2, ty + 7), R = BANDAGE_LOOP, loop = 0.55, start = 0.55, n = Math.round(wraps);
    const wrapAt = (w, q) => { const a = -Math.PI / 2 + q * Math.PI / 2; return arm(k, tx + Math.cos(a) * R, ty + 2 + ((w + q / 4) / n) * 9 - 3 + Math.sin(a) * R * 0.75); };
    const first = wrapAt(0, 0);
    t.set(s, { ['tay' + k]: 'nam', ['tay' + o]: 'nam' }, 0.02);
    t.to(s, { ['bat' + k]: first.bat, ['cang' + k]: first.cang, ['bat' + o]: holdLeg.bat, ['cang' + o]: holdLeg.cang, than: N.than - side * 3, dau: N.dau + side * 4,
              dauY: 11, nhinY: 3, nhinX: side * 1.4, matY: 0.25, cuoi: 0.5, chum: 0.25, mayL: 0.2, mayR: 0.2, duration: 0.5, ease: 'power2.out' }, 0);
    t.set(s, { ['gadget' + k]: 8 }, 0.15);
    this.#lookTo(t, { x: tx, y: ty }, 0.05, { d: 0.45 });          // đợt 36: đầu cúi / quay về chỗ quấn
    for (let w = 0; w < n; w++) for (let q = 1; q <= 4; q++) {
      const p = wrapAt(w, q);
      t.to(s, { ['bat' + k]: p.bat, ['cang' + k]: p.cang, duration: loop / 4, ease: 'sine.inOut' }, start + w * loop + (q - 1) * loop / 4);
    }
    t.to(s, { ['cang' + o]: holdLeg.cang + side * 3, duration: loop / 2, ease: 'sine.inOut', yoyo: true, repeat: n * 2 - 1 }, start);
    t.to(s, { petWrap: 1, duration: n * loop, ease: 'none' }, start);
    const done = start + n * loop, pat = arm(k, tx, ty + 3), patUp = arm(k, tx, ty - 3);
    t.set(s, { ['gadget' + k]: 0, ['tay' + k]: 'mo' }, done);
    t.to(s, { ['bat' + k]: patUp.bat, ['cang' + k]: patUp.cang, duration: 0.14, ease: 'sine.out' }, done)
     .to(s, { ['bat' + k]: pat.bat, ['cang' + k]: pat.cang, duration: 0.14, ease: 'sine.in' }, done + 0.14)
     .to(s, { ['bat' + k]: patUp.bat, ['cang' + k]: patUp.cang, duration: 0.14, ease: 'sine.out' }, done + 0.28)
     .to(s, { ['bat' + k]: pat.bat, ['cang' + k]: pat.cang, duration: 0.14, ease: 'sine.in' }, done + 0.42);
    t.to(s, { cuoi: 1, chum: 0, mayL: 0.55, mayR: 0.55, matY: 0, dauY: 6, duration: 0.25 }, done + 0.1);
    s.huong = facing;
    this.#khep(t, 0.5, done + 0.62, { ...keep, ...(pet ? { petWrap: 1 } : {}) });
    return t;
  }
  takeTemp(target = null, hold = 1.5, { reading = '38.5°C' } = {}) {
    if (typeof reading !== 'string') throw new Error(`[character] takeTemp: reading must be a string such as '38.5°C', got ${JSON.stringify(reading)}`);
    if (!(typeof hold === 'number' && hold > 0)) throw new Error(`[character] takeTemp: hold must be a number of seconds > 0, got ${JSON.stringify(hold)}`);
    const t = this.tl(), s = this.s, N = this.NGHI, reach = this.#reachLow(target, null, 'rear'), m = reach.k === 'L' ? -1 : 1, k = reach.k;
    let tipPose = reach.solve(reach.tx, reach.ty);
    for (let n = 0; n < 5; n++) { const a = tipPose.dir * Math.PI / 180; tipPose = reach.solve(reach.tx - Math.cos(a) * RigSVG.TEMP_TIP, reach.ty - Math.sin(a) * RigSVG.TEMP_TIP); }
    const upper = tipPose.upper, fore = tipPose.fore;
    this.#leanTo(t, { ...reach, upper, fore }, 'nam');
    t.set(s, { ['gadget' + k]: 6 }, 0.1);
    t.to(s, { ['bat' + k]: upper + 2, ['cang' + k]: fore - 3, duration: 0.2, ease: 'sine.out' }, 0.45);
    this.#lookTo(t, { x: reach.tx, y: reach.ty }, 0.5);
    t.to(s, { dau: N.dau + m * 5 + reach.lean * 0.8, dauY: 9, nhinY: 2.6, mayL: 0.25, mayR: 0.25, cuoi: 0.35, chum: 0.25, duration: 0.35, ease: 'sine.inOut' }, 0.5);
    const up = 0.6 + hold;
    const facingTo = clamp(s.huong + m * RigSVG.TEMP_TURN, -1, 1);
    const box = (el) => { const b = el.getBBox(), q = this.svg.getScreenCTM().inverse().multiply(el.getScreenCTM()); const a = new DOMPoint(b.x, b.y).matrixTransform(q), c = new DOMPoint(b.x + b.width, b.y + b.height).matrixTransform(q); return { x: (a.x + c.x) / 2, y: (a.y + c.y) / 2, w: Math.abs(c.x - a.x), h: Math.abs(c.y - a.y) }; };
    let readPose = RigSVG.TEMP_POSE, toolAt = null;
    try {
      const head = box(this.el.dau), eyes = [box(this.el.matL), box(this.el.matR)], eyeY = (eyes[0].y + eyes[1].y) / 2;
      for (let side = RigSVG.TEMP_SIDE; side >= 0.55 - 1e-6; side -= 0.05) {
        const tx = head.x + m * side * head.w, ty = eyeY - 0.06 * head.h + 17 * RigSVG.TEMP_ZOOM;      // cổ tay (hệ gốc); mô hình đặt nhiệt kế thấp hơn hình vẽ ~12 % đầu — bù 6 %
        const pose = this.#armToTurned(k, tx - s.x, ty - (s.y || 0) - DOI_Y, facingTo, 0);
        if (Number.isFinite(pose.bat) && Number.isFinite(pose.cang)) { readPose = [pose.bat, pose.cang]; toolAt = { x: tx - s.x, y: ty - 17 * RigSVG.TEMP_ZOOM - (s.y || 0) - DOI_Y }; }
        if (!(pose.short > 0)) break;
      }
    } catch (error) { /* chưa vẽ: dáng mặc định */ }
    t.to(s, { ['ovBat' + k]: readPose[0], ['ovCang' + k]: readPose[1], duration: 0.02 }, up);
    const R = RigSVG.TEMP_READ, facing = clamp(s.huong + m * RigSVG.TEMP_TURN, -1, 1);
    const face = this.#faceCentre(facing);
    this.#lookTo(t, toolAt || { x: face.x + m * face.r * 1.3, y: face.y }, up, { d: 0.45, huong: facing });
    t.to(s, { ['ov' + k]: 1, ['handZoom' + k]: RigSVG.TEMP_ZOOM, huong: facing, seat: reach.crouch ? N.seat : s.seat, than: N.than - m * 4, dau: N.dau + m * 3, dauY: 4, nhinX: m * 4.2, nhinY: 0.4, matY: 0.15,
              cuoi: 0.5, chum: 0, mayL: 0.55, mayR: 0.55, duration: 0.45, ease: 'power2.inOut' }, up);
    t.to(s, { readoutN: this.#reading({ text: reading, side: k }), duration: 0.02 }, up + 0.3);
    t.to(s, { readout: 1, duration: 0.35, ease: 'back.out(1.8)' }, up + 0.32);
    t.to(s, { dauY: 13, cuoi: 0.95, duration: 0.18, ease: 'sine.out', yoyo: true, repeat: 1 }, up + 0.45 + R * 0.75);
    t.to(s, { readout: 0, duration: 0.25, ease: 'power2.in' }, up + 0.45 + R);
    this.#khep(t, 0.45, up + 0.65 + R);
    return t;
  }
  #armToTurned(k, x, y, huong, drop = 0) {
    const was = this.s.huong;
    this.s.huong = huong;
    const sx = this.#shoulderX(k), sy = this.#shoulderY() + drop;
    this.s.huong = was;
    const upper = DAI.canhTay * this.nv.daiCanhTay, fore = DAI.cangTay * this.nv.daiCangTay;
    const dx = x - sx, dy = y - sy, d = Math.max(1, Math.hypot(dx, dy)), phi = Math.atan2(dy, dx) * 180 / Math.PI, toward = k === 'L' ? phi - 90 : 90 - phi;
    if (d >= (upper + fore) * 0.98) return { bat: chuanHoaGoc(toward), cang: 4, short: d - (upper + fore) };
    const alpha = Math.acos(clamp((upper * upper + d * d - fore * fore) / (2 * upper * d), -1, 1)) * 180 / Math.PI;
    const beta = Math.acos(clamp((upper * upper + fore * fore - d * d) / (2 * upper * fore), -1, 1)) * 180 / Math.PI;
    if (toward < 0) return { bat: chuanHoaGoc(toward + alpha), cang: -(180 - beta), short: 0 };
    return { bat: chuanHoaGoc(toward - alpha), cang: 180 - beta, short: 0 };
  }
  static BANDAGE_TURN = 0.8;               // đợt 36: quấn băng — quay gần nghiêng hẳn về con vật, hai tay cùng ra trước tới ống chân
  static PILL_TURN = 0.85;                 // quay gần nghiêng hẳn về phía con vật lúc cho thuốc (lượt bốn; lượt ba 0,35)
  static PILL_CHIN = 0.31;                 // tay đỡ dưới môi bao nhiêu bề ngang đầu con vật LÚC NÓ HÁ LỚN (đích là một điểm — bối cảnh 3D; đợt 36)
  static PILL_CHIN_UP = 0.18;              // … và lúc miệng đã khép (cằm thật) — hai nhịp vuốt cằm ở đây
  static PILL_SHUT = 1.6;                  // giây (của bước này) con vật khép miệng (`openMouth` giữ 1,1 s — tools/scene.py); tay đỡ nâng theo cằm
  static PILL_IN = 1.0;                    // giây viên thuốc vào tới môi (biến mất ở PILL_IN + 0,15)
  givePill(target = null) {
    const t = this.tl(), s = this.s, N = this.NGHI;
    for (const side of ['L', 'R']) if (this.holds[side] && s['item' + side] > 0.5) throw new Error(`[character] givePill: needs both hands free (one holds the head, the other gives the pill) — the ${side === 'L' ? 'left' : 'right'} hand is holding something; put it away first (hideItem)`);
    const lips = this.#reachLow(target, null, 'lips'), k = lips.k, other = k === 'L' ? 'R' : 'L', dir = k === 'R' ? 1 : -1;
    const point = !(target && (target.el || target.getBoundingClientRect)) && !(target && target.live && target.live.el);
    const chinUpAt = point ? { tx: lips.tx - dir * lips.span * 0.05, ty: lips.ty + lips.span * RigSVG.PILL_CHIN_UP } : this.#reachLow(target, k, 'chin');
    const chinAt = { tx: chinUpAt.tx, ty: chinUpAt.ty + lips.span * (RigSVG.PILL_CHIN - RigSVG.PILL_CHIN_UP) };
    const drop = DAI.dui * this.nv.daiDui * this.nv.coChan * 0.72 * lips.crouch;
    const turn = clamp(s.huong + dir * RigSVG.PILL_TURN, -1, 1);
    const tipAt = (side, x, y, reachIn) => {
      const was = s.huong; s.huong = turn;
      const shoulder = { x: this.#shoulderX(side), y: this.#shoulderY() + drop };
      s.huong = was;
      const upperLen = DAI.canhTay * this.nv.daiCanhTay, foreLen = DAI.cangTay * this.nv.daiCangTay;
      let wx = x, wy = y;
      for (let n = 0; n < 6; n++) {
        const dx = wx - shoulder.x, dy = wy - shoulder.y, d = Math.min(Math.hypot(dx, dy), (upperLen + foreLen) * 0.98) || 1, base = Math.atan2(dy, dx);
        const alpha = Math.acos(clamp((upperLen * upperLen + d * d - foreLen * foreLen) / (2 * upperLen * d), -1, 1));
        const e = [base + alpha, base - alpha].map((ang) => ({ x: shoulder.x + upperLen * Math.cos(ang), y: shoulder.y + upperLen * Math.sin(ang) })).sort((p, q) => q.y - p.y)[0];
        const ux = wx - e.x, uy = wy - e.y, ul = Math.hypot(ux, uy) || 1;
        wx = x - ux / ul * reachIn; wy = y - uy / ul * reachIn;
      }
      return this.#armToTurned(side, wx, wy, turn, drop);
    };
    const chin = tipAt(other, chinAt.tx, chinAt.ty + 4, 16), chinUp = tipAt(other, chinUpAt.tx, chinUpAt.ty + 4, 16);
    const readyP = tipAt(k, lips.tx - dir * 18, lips.ty + 4, 24), insideP = tipAt(k, lips.tx - dir * 4, lips.ty, 24);
    const ready = { upper: readyP.bat, fore: readyP.cang }, inside = { upper: insideP.bat, fore: insideP.cang };
    this.pillReach = Math.max(readyP.short, insideP.short, chin.short, chinUp.short);
    this.#leanTo(t, { ...lips, upper: ready.upper, fore: ready.fore }, 'nam');
    const pet = target && (target.pet || (target.el && target.svg ? target : null) || (target.live && target.live.el ? target.live : null));
    if (pet) {
      this.onTopPet = pet;
      t.to(s, { ['onTop' + k]: 1, ['onTop' + other]: 1, duration: 0.02 }, 0.45).to(s, { ['onTop' + k]: 0, duration: 0.02 }, RigSVG.PILL_IN + 0.4)
       .to(s, { ['onTop' + other]: 0, duration: 0.02 }, RigSVG.PILL_SHUT + 0.95);               // tay đỡ cằm: vẽ trên con vật tới hết hai nhịp vuốt cằm (vẽ sau đầu thì khuất hẳn)
    }
    t.to(s, { ['aim' + other]: 1, ['carry' + other]: 0, huong: turn, than: N.than, dau: N.dau + dir * 4, duration: 0.45, ease: 'sine.inOut' }, 0);
    this.#lookTo(t, { x: lips.tx, y: lips.ty }, 0.1, { d: 0.45, huong: turn });
    t.set(s, { ['tay' + other]: 'xoe' }, 0.02);
    t.set(s, { ['gadget' + k]: 7 }, 0.05);
    t.to(s, { ['bat' + other]: chin.bat, ['cang' + other]: chin.cang, duration: 0.5, ease: 'power2.out' }, 0.05);
    t.to(s, { ['bat' + k]: inside.upper, ['cang' + k]: inside.fore, mieng: 0.2, duration: 0.3, ease: 'sine.inOut' }, RigSVG.PILL_IN - 0.3);
    t.set(s, { ['gadget' + k]: 0 }, RigSVG.PILL_IN + 0.15);
    t.to(s, { ['bat' + k]: ready.upper - 4, ['cang' + k]: ready.fore + 6, mieng: 0, cuoi: 1, mayL: 0.6, mayR: 0.6, duration: 0.25, ease: 'power2.out' }, RigSVG.PILL_IN + 0.2);
    const up = RigSVG.PILL_SHUT;
    t.to(s, { ['bat' + other]: chinUp.bat, ['cang' + other]: chinUp.cang, duration: 0.3, ease: 'sine.inOut' }, up);
    for (let i = 0; i < 2; i++) {
      t.to(s, { ['bat' + other]: chinUp.bat + 3, ['cang' + other]: chinUp.cang - 5, duration: 0.18, ease: 'sine.inOut' }, up + 0.3 + i * 0.36)
       .to(s, { ['bat' + other]: chinUp.bat, ['cang' + other]: chinUp.cang, duration: 0.18, ease: 'sine.inOut' }, up + 0.48 + i * 0.36);
    }
    this.#khep(t, 0.5, up + 1.05);
    return t;
  }
  static CARE38_TURN = 0.8;        // quay về phía con vật (như PILL_TURN 0,85): hai vai dồn một chỗ, hai tay cùng ra trước
  static CLIP_TIP = 39;            // đầu kìm cách cổ tay bấy nhiêu đơn vị khung theo bàn tay (gadget 10)
  static DROP_TIP = 30;            // đầu vòi lọ nhỏ mắt (gadget 11) …
  static PAD_AT = 25;              // tâm miếng bông (gadget 12) …
  static SCAN_AT = 30;             // tâm đầu đọc máy quét (gadget 13) …
  static DROP_GAP = 20;            // đầu vòi lọ thuốc ở trên mắt con vật bấy nhiêu đơn vị — giọt thuốc rơi thẳng xuống quãng ấy
  static SNIP_OPEN = 24;           // kìm mở: má trên xoay ra bấy nhiêu độ
  static CLIP_EVERY = 0.62;        // giây mỗi lần cắt (kìm tới móng, khép 0,22 s, mở) — người chấm xem thưa ~1 khung / giây
  static CHIP_ID = '900 123 456 789';
  #drawTools38() {
    const e = this.el, s = this.s;
    for (const side of ['L', 'R']) {
      const box = e['gadget' + side], kind = Math.round(s['gadget' + side]);
      if (!box || kind < 10 || kind > 13) continue;
      if (kind === 10) { const jaw = box.querySelector('[data-snip]'); if (jaw) jaw.setAttribute('transform', `rotate(${(-(1 - clamp(s['snip' + side] || 0, 0, 1)) * RigSVG.SNIP_OPEN).toFixed(2)} 0 21)`); }
      if (kind === 11) {
        const drop = box.querySelector('[data-drop]'), f = s['drop' + side] || 0;
        if (drop) {
          drop.style.display = f > 0.001 && f < 0.995 ? '' : 'none';
          const fall = clamp((f - 0.1) / 0.9, 0, 1);
          drop.setAttribute('transform', `translate(0 ${(RigSVG.DROP_TIP + 4 + fall * (RigSVG.DROP_GAP - 4)).toFixed(2)}) scale(${(0.75 + 0.5 * Math.min(1, f * 10)).toFixed(3)})`);
        }
      }
      if (kind === 13) { const beep = box.querySelector('[data-beep]'); if (beep) beep.style.display = s.readout > 0.3 ? '' : 'none'; }
    }
    for (const pet of this.held38 || []) if (pet.el && !(this.caring && this.caring.has(pet))) pet.apDung();
  }
  care38Probe() {
    const e = this.el, s = this.s, side = ['L', 'R'].find((k) => Math.round(s['gadget' + k]) >= 10 && Math.round(s['gadget' + k]) <= 13) || null;
    const kind = side ? Math.round(s['gadget' + side]) : 0, tool = side ? [...e['gadget' + side].children].find((child) => +child.getAttribute('data-gadget') === kind) : null;
    const drop = tool && kind === 11 ? tool.querySelector('[data-drop]') : null, shown = e.readout && e.readout.style.display !== 'none';
    return { kind, side, tool, snip: side ? +clamp(s['snip' + side] || 0, 0, 1).toFixed(3) : 0, drop: drop && drop.style.display !== 'none' ? drop : null,
             card: shown ? e.readout.querySelector('rect') : null, text: shown ? e.readout.querySelector('[data-readout]').textContent : null, cardText: shown ? e.readout.querySelector('[data-readout]') : null };
  }
  #holdPet(target, name) {
    const pet = this.#petOf(target);
    if (!pet && target && typeof target === 'object' && (target.el || target.rig)) throw new Error(`[character] ${name}(pet): the target must be a pet rig (createPet(...).rig) or set.target(person, pet)`);
    if (pet) { (this.held38 || (this.held38 = new Set())).add(pet); (pet.heldBy38 || (pet.heldBy38 = new Set())).add(this); }
    return pet;
  }
  #petSpot(target, pet, which, base, key = null, level = 1) {
    const s = this.s, side = base.tx >= HONG.x ? -1 : 1;
    if (!pet) {
      const w = base.span || 56, off = { paw: [0.05, 0.95], eye: [0.16 * side, -0.04], ear: [0.3 * side, -0.36], chin: [0, 0.42], crown: [0, -0.46], scruff: [-0.6 * side, 0.18], back: [-1.15 * side, 0.32] }[which] || [0, 0];
      return { x: base.tx + off[0] * w, y: base.ty + off[1] * w - (key === 'petChin' ? 3 * level : 0) - (key === 'petPaw' && which === 'paw' ? 22 * level : 0) };
    }
    const was = key ? s[key] : null;
    if (key) { s[key] = level; }
    try {
      const q = pet.carePoint(which, side);
      if (target && !target.el && typeof target.x === 'number' && typeof target.span === 'number' && typeof pet.shotBox === 'function') {
        const box = pet.shotBox('face'), r = target.span / (box.width || 1);
        return { x: base.tx + (q.x - (box.x + box.width / 2)) * r, y: base.ty + (q.y - (box.y + box.height * 0.5)) * r };
      }
      const p = new DOMPoint(q.x, q.y).matrixTransform(pet.svg.getScreenCTM()), sv = this.svg.getBoundingClientRect();
      const unit = Math.min(sv.width / KHUNG.w, sv.height / KHUNG.h) || 1, ox = sv.left + (sv.width - KHUNG.w * unit) / 2, oy = sv.top + (sv.height - KHUNG.h * unit) / 2;
      return { x: (p.x - ox) / unit - s.x, y: (p.y - oy) / unit - s.y - DOI_Y };
    } finally {
      if (key) { s[key] = was; pet.apDung(); }
    }
  }
  #care38(t, target, name, minCrouch = 0) {
    const s = this.s, N = this.NGHI, keep = {};
    for (const side of ['L', 'R']) if (this.holds[side] && s['item' + side] > 0.5) { t.to(s, { ['item' + side]: 0, ['carry' + side]: 0, duration: 0.15 }, 0); keep['item' + side] = 1; }
    const pet = this.#holdPet(target, name), base = this.#reachLow(target, null, 'head');
    const k = base.tx < HONG.x ? 'L' : 'R', o = k === 'L' ? 'R' : 'L', dir = k === 'R' ? 1 : -1;
    const crouch = s.seat > 0.5 || s.kneel > 0.5 ? 0 : Math.max(base.crouch || 0, minCrouch);
    const turn = dir * RigSVG.CARE38_TURN, drop = DAI.dui * this.nv.daiDui * this.nv.coChan * 0.72 * crouch;
    const upperLen = DAI.canhTay * this.nv.daiCanhTay, foreLen = DAI.cangTay * this.nv.daiCangTay;
    const cB = this.nv.coBanTay || 1;
    const shoulderOf = (side) => { const was = s.huong; s.huong = turn; const q = { x: this.#shoulderX(side), y: this.#shoulderY() + drop }; s.huong = was; return q; };
    const solve = (side, x, y, reachIn) => {
      const shoulder = shoulderOf(side);
      let wx = x, wy = y, u = { x: 0, y: 1 };
      for (let n = 0; n < 6; n++) {
        const dx = wx - shoulder.x, dy = wy - shoulder.y, d = Math.min(Math.hypot(dx, dy), (upperLen + foreLen) * 0.98) || 1, angle = Math.atan2(dy, dx);
        const alpha = Math.acos(clamp((upperLen * upperLen + d * d - foreLen * foreLen) / (2 * upperLen * d), -1, 1));
        const e = [angle + alpha, angle - alpha].map((a) => ({ x: shoulder.x + upperLen * Math.cos(a), y: shoulder.y + upperLen * Math.sin(a) })).sort((p, q) => q.y - p.y)[0];
        const ux = wx - e.x, uy = wy - e.y, ul = Math.hypot(ux, uy) || 1;
        u = { x: ux / ul, y: uy / ul };
        wx = x - u.x * reachIn; wy = y - u.y * reachIn;
      }
      const pose = this.#armToTurned(side, wx, wy, turn, drop);
      return { bat: pose.bat, cang: pose.cang, short: pose.short, u, wx, wy };
    };
    const keys = ['bat' + 'L', 'bat' + 'R', 'cang' + 'L', 'cang' + 'R', 'aimL', 'aimR', 'huong', 'seat', 'than', 'vai', 'carryL', 'carryR'];
    const measure = (side, pose, hx, hy) => {
      const el = this.el && this.el['coTay' + side];
      if (!el || !el.getScreenCTM || !this.svg.getScreenCTM()) return null;
      const was = Object.fromEntries(keys.map((key) => [key, s[key]]));
      Object.assign(s, { ['bat' + side]: pose.bat, ['cang' + side]: pose.cang, ['aim' + side]: 1, ['carry' + side]: 0, huong: turn, than: N.than - dir * 2, vai: N.vai + 3 }, crouch ? { seat: crouch } : {});
      try {
        this.apDung();
        const m = this.svg.getScreenCTM().inverse().multiply(el.getScreenCTM()), q = new DOMPoint(hx, hy).matrixTransform(m);
        return Number.isFinite(q.x) && Number.isFinite(q.y) ? { x: q.x - s.x, y: q.y - (s.y || 0) - DOI_Y } : null;
      } catch (error) { return null; } finally { Object.assign(s, was); this.apDung(); }
    };
    const fit = (side, x, y, make, at) => {
      let tx = x, ty = y, p = make(tx, ty), best = null;
      for (let n = 0; n < 3; n++) {
        const q = measure(side, p, ...at(p));
        if (!q) return best ? best.p : p;
        const miss = Math.hypot(x - q.x, y - q.y);
        if (!best || miss < best.miss) best = { p, miss };
        if (miss < 0.5 || n === 2) break;
        tx += x - q.x; ty += y - q.y; p = make(tx, ty);
      }
      return best.p;                                     // lời giải trúng nhất (bù quá tay có thể đổi hướng khuỷu — giữ lần tốt nhất)
    };
    const arm = (side, x, y, reachIn) => fit(side, x, y, (a, b) => solve(side, a, b, reachIn * cB), () => [0, reachIn]);
    const down = (side, a, b, along) => { const p = solve(side, a, b - (along - 10) * cB, 10 * cB); return { ...p, spin: chuanHoaGoc(90 - Math.atan2(p.u.y, p.u.x) * 180 / Math.PI) }; };
    const armDown = (side, x, y, along) => fit(side, x, y, (a, b) => down(side, a, b, along), (p) => {
      const r = (side === 'L' ? -p.spin : p.spin) * Math.PI / 180;
      return [-Math.sin(r) * (along - 10), 10 + Math.cos(r) * (along - 10)];
    });
    const spot = (which, key = null, level = 1) => this.#petSpot(target, pet, which, base, key, level);
    this.#openUp(t);
    if (crouch) t.to(s, { seat: crouch, duration: 0.45, ease: 'power2.inOut' }, 0);
    t.to(s, { aimL: 1, aimR: 1, ['carry' + o]: 0, ['carry' + k]: 0, huong: turn, than: N.than - dir * 2, dau: N.dau + dir * 4, vai: N.vai + 3, duration: 0.45, ease: 'sine.inOut' }, 0);
    t.set(s, { ['tay' + k]: 'nam', ['tay' + o]: 'xoe' }, 0.02);
    const look = (point, at, options = {}) => { const was = s.seat; if (crouch) s.seat = crouch; this.#lookTo(t, point, at, { huong: turn, ...options }); s.seat = was; };
    return { pet, base, k, o, dir, turn, keep, spot, arm, armDown, look, crouch, hand: cB };
  }
  clipNails(target = null, { paw = 'front', hold = 1.8 } = {}) {
    if (paw !== 'front') throw new Error(`[character] clipNails: paw must be 'front' (the near front paw), got ${JSON.stringify(paw)}`);
    if (!(Number.isFinite(hold) && hold >= 0.6 && hold <= 6)) throw new Error(`[character] clipNails: hold must be 0.6…6 seconds of clipping, got ${JSON.stringify(hold)}`);
    const t = this.tl(), s = this.s, N = this.NGHI, c = this.#care38(t, target, 'clipNails', 0.3), { k, o, dir, turn } = c;
    const P0 = c.spot('paw'), P1 = c.spot('paw', 'petPaw', 1), S = c.spot('back'), E = c.spot('eye');
    const hold0 = c.arm(o, P0.x + dir * 6, P0.y + 9, 15), hold1 = c.arm(o, P1.x + dir * 6, P1.y + 9, 15);      // lòng bàn tay dưới–sau bàn chân: bàn chân lộ ra giữa tay và kìm
    const ready0 = c.arm(k, P0.x - dir * 20, P0.y - 12, RigSVG.CLIP_TIP), ready1 = c.arm(k, P1.x - dir * 18, P1.y - 8, RigSVG.CLIP_TIP);
    const at = (i) => c.arm(k, P1.x - dir * 2, P1.y + (i % 2 ? 2.5 : -1.5), RigSVG.CLIP_TIP);
    t.to(s, { ['bat' + k]: ready0.bat, ['cang' + k]: ready0.cang, ['bat' + o]: hold0.bat, ['cang' + o]: hold0.cang, dauY: 8, cuoi: 0.6, chum: 0.15, mayL: 0.3, mayR: 0.3, duration: 0.5, ease: 'power2.out' }, 0.05);
    t.set(s, { ['gadget' + k]: 10, ['snip' + k]: 0 }, 0.1);
    c.look(P0, 0.05, { d: 0.45 });
    t.to(s, { petPaw: 1, ['bat' + o]: hold1.bat, ['cang' + o]: hold1.cang, ['bat' + k]: ready1.bat, ['cang' + k]: ready1.cang, duration: 0.45, ease: 'sine.inOut' }, 0.6);
    c.look(P1, 0.6, { d: 0.45 });
    const c0 = 1.1, n = Math.max(2, Math.round(hold / RigSVG.CLIP_EVERY)), per = Math.max(RigSVG.CLIP_EVERY, hold / n);
    for (let i = 0; i < n; i++) {
      const a = c0 + i * per, p = at(i);
      t.to(s, { ['bat' + k]: p.bat, ['cang' + k]: p.cang, duration: 0.16, ease: 'sine.out' }, a);
      t.to(s, { ['snip' + k]: 1, mieng: 0.1, chum: 0.35, duration: 0.09, ease: 'power2.in' }, a + 0.2);
      t.to(s, { ['snip' + k]: 0, chum: 0.15, duration: 0.12, ease: 'power2.out' }, a + 0.2 + 0.09 + 0.22);
      t.to(s, { ['cang' + o]: hold1.cang + dir * 2, duration: 0.15, ease: 'sine.inOut', yoyo: true, repeat: 1 }, a + 0.18);
    }
    const e = c0 + n * per, stroke0 = c.arm(k, S.x + dir * 8, S.y - 1, 15), stroke1 = c.arm(k, S.x - dir * 8, S.y + 1, 15);
    t.to(s, { ['bat' + k]: ready1.bat, ['cang' + k]: ready1.cang, mieng: 0, chum: 0, duration: 0.22, ease: 'power2.out' }, e);
    t.set(s, { ['gadget' + k]: 0, ['tay' + k]: 'xoe' }, e + 0.25);
    t.to(s, { petPaw: 0, ['bat' + o]: hold0.bat, ['cang' + o]: hold0.cang, duration: 0.45, ease: 'sine.inOut' }, e + 0.2);
    t.to(s, { ['bat' + k]: stroke0.bat, ['cang' + k]: stroke0.cang, duration: 0.3, ease: 'power2.out' }, e + 0.3);
    for (let i = 0; i < 2; i++) {
      t.to(s, { ['bat' + k]: stroke1.bat, ['cang' + k]: stroke1.cang, duration: 0.22, ease: 'sine.inOut' }, e + 0.62 + i * 0.44)
       .to(s, { ['bat' + k]: stroke0.bat, ['cang' + k]: stroke0.cang, duration: 0.22, ease: 'sine.inOut' }, e + 0.84 + i * 0.44);
    }
    c.look(E, e + 0.3, { d: 0.4 });
    t.to(s, { cuoi: 1, mayL: 0.6, mayR: 0.6, duration: 0.25 }, e + 0.35);
    t.to(s, { dauY: 13, duration: 0.2, ease: 'sine.out', yoyo: true, repeat: 1 }, e + 1.0);
    this.#khep(t, 0.5, e + 1.55, c.keep);
    return t;
  }
  eyeDrops(target = null, { hold = 1.2 } = {}) {
    if (!(Number.isFinite(hold) && hold >= 0.5 && hold <= 5)) throw new Error(`[character] eyeDrops: hold must be 0.5…5 seconds, got ${JSON.stringify(hold)}`);
    const t = this.tl(), s = this.s, c = this.#care38(t, target, 'eyeDrops'), { k, o, dir, turn } = c;
    const C0 = c.spot('chin'), C1 = c.spot('chin', 'petChin', 1), E1 = c.spot('eye', 'petChin', 1);
    const hold0 = c.arm(o, C0.x, C0.y + 4, 16), hold1 = c.arm(o, C1.x, C1.y + 4, 16);
    const aim = c.armDown(k, E1.x, E1.y - RigSVG.DROP_GAP, RigSVG.DROP_TIP), ready = c.armDown(k, E1.x - dir * 3, E1.y - RigSVG.DROP_GAP - 7, RigSVG.DROP_TIP);
    t.to(s, { ['bat' + k]: ready.bat, ['cang' + k]: ready.cang, ['gadgetTurn' + k]: ready.spin, ['bat' + o]: hold0.bat, ['cang' + o]: hold0.cang, dauY: 8, cuoi: 0.55, chum: 0.2, mayL: 0.3, mayR: 0.3, duration: 0.5, ease: 'power2.out' }, 0.05);
    t.set(s, { ['gadget' + k]: 11, ['drop' + k]: 0 }, 0.1);
    c.look(E1, 0.05, { d: 0.45 });
    t.to(s, { petChin: 1, ['bat' + o]: hold1.bat, ['cang' + o]: hold1.cang, ['bat' + k]: aim.bat, ['cang' + k]: aim.cang, ['gadgetTurn' + k]: aim.spin, duration: 0.45, ease: 'sine.inOut' }, 0.55);
    const d0 = 1.0 + hold * 0.5, hit = d0 + 0.6 + 0.3;
    t.to(s, { ['drop' + k]: 0.1, duration: 0.25, ease: 'sine.out' }, d0);
    t.to(s, { ['drop' + k]: 1, duration: 0.3, ease: 'power2.in' }, d0 + 0.6);
    t.set(s, { ['drop' + k]: 0 }, hit + 0.01);
    t.to(s, { petBlink: 1, duration: 0.07, ease: 'power1.in' }, hit);
    t.to(s, { petBlink: 0.35, duration: 0.15 }, hit + 0.75).to(s, { petBlink: 1, duration: 0.07 }, hit + 1.15).to(s, { petBlink: 0, duration: 0.12 }, hit + 1.3);
    t.to(s, { cuoi: 0.9, mayL: 0.55, mayR: 0.55, chum: 0, duration: 0.25 }, hit + 0.1);
    t.to(s, { ['bat' + k]: ready.bat, ['cang' + k]: ready.cang, duration: 0.2, ease: 'power2.out' }, hit + 0.35);
    t.set(s, { ['gadget' + k]: 0, ['gadgetTurn' + k]: 0, ['tay' + k]: 'mo' }, hit + 0.58);
    t.to(s, { ['bat' + k]: this.NGHI['bat' + k], ['cang' + k]: this.NGHI['cang' + k], ['aim' + k]: 0, duration: 0.4, ease: 'power2.inOut' }, hit + 0.6);
    t.to(s, { petChin: 0, ['bat' + o]: hold0.bat, ['cang' + o]: hold0.cang, duration: 0.4, ease: 'sine.inOut' }, hit + 0.5);
    for (let i = 0; i < 2; i++) {
      t.to(s, { ['bat' + o]: hold0.bat + 3, ['cang' + o]: hold0.cang - 5, duration: 0.18, ease: 'sine.inOut' }, hit + 0.95 + i * 0.36)
       .to(s, { ['bat' + o]: hold0.bat, ['cang' + o]: hold0.cang, duration: 0.18, ease: 'sine.inOut' }, hit + 1.13 + i * 0.36);
    }
    t.to(s, { dauY: 12, cuoi: 1, duration: 0.2, ease: 'sine.out', yoyo: true, repeat: 1 }, hit + 1.1);
    this.#khep(t, 0.5, hit + 1.75, c.keep);
    return t;
  }
  cleanEars(target = null, { hold = 1.8 } = {}) {
    if (!(Number.isFinite(hold) && hold >= 0.8 && hold <= 6)) throw new Error(`[character] cleanEars: hold must be 0.8…6 seconds of wiping, got ${JSON.stringify(hold)}`);
    const t = this.tl(), s = this.s, N = this.NGHI, c = this.#care38(t, target, 'cleanEars'), { k, o, dir, turn } = c;
    const A = c.spot('ear'), C = c.spot('chin'), E = c.spot('eye');
    const hold0 = c.arm(o, C.x, C.y + 10, 16);       // dưới cằm, thấp: không che miệng, mắt (mèo nhỏ: đầu thấy 59 % với +7)
    const wipe = (q) => { const a = q * Math.PI / 2; return c.arm(k, A.x + Math.cos(a) * 4, A.y + Math.sin(a) * 3.2, RigSVG.PAD_AT); };
    const ready = c.arm(k, A.x - dir * 14, A.y - 8, RigSVG.PAD_AT), first = wipe(0);
    t.to(s, { ['bat' + k]: ready.bat, ['cang' + k]: ready.cang, ['bat' + o]: hold0.bat, ['cang' + o]: hold0.cang, dauY: 8, cuoi: 0.55, chum: 0.2, mayL: 0.3, mayR: 0.3, duration: 0.45, ease: 'power2.out' }, 0.05);
    t.set(s, { ['gadget' + k]: 12 }, 0.1);
    t.to(s, { ['bat' + k]: first.bat, ['cang' + k]: first.cang, duration: 0.2, ease: 'sine.out' }, 0.45);
    c.look(A, 0.05, { d: 0.45 });
    const loops = Math.max(2, Math.round(hold / 0.44)), step = hold / loops / 4;
    for (let w = 0, at = 0.65; w < loops; w++) for (let q = 1; q <= 4; q++, at += step) { const p = wipe(q); t.to(s, { ['bat' + k]: p.bat, ['cang' + k]: p.cang, duration: step, ease: 'sine.inOut' }, at); }
    const e = 0.65 + hold;
    t.to(s, { ['bat' + k]: N['bat' + k], ['cang' + k]: N['cang' + k], ['bat' + o]: N['bat' + o], ['cang' + o]: N['cang' + o], aimL: 0, aimR: 0, than: N.than + dir * 3, duration: 0.35, ease: 'power2.out' }, e);
    t.set(s, { ['gadget' + k]: 0, ['tay' + k]: 'mo', ['tay' + o]: 'mo' }, e + 0.25);
    const shake = e + 0.35;
    for (let i = 0; i < 8; i++) t.to(s, { petShake: (i % 2 ? -1 : 1) * (1 - i / 10), duration: 0.11, ease: 'sine.inOut' }, shake + i * 0.11);
    t.to(s, { petShake: 0, duration: 0.12, ease: 'sine.out' }, shake + 0.88);
    t.to(s, { than: N.than + dir * 2, dau: N.dau - dir * 4, dauY: 2, cuoi: 1, mieng: 0.35, mayL: 0.75, mayR: 0.75, chum: 0, duration: 0.3, ease: 'power2.out' }, shake);
    c.look(E, shake, { d: 0.35 });
    this.#khep(t, 0.5, shake + 1.05, c.keep);
    return t;
  }
  scanChip(target = null, { id = RigSVG.CHIP_ID, hold = 1.6 } = {}) {
    if (typeof id !== 'string' || !id.trim() || id.length > 24) throw new Error(`[character] scanChip: id must be the chip number as a string of up to 24 characters, such as '900 123 456 789', got ${JSON.stringify(id)}`);
    if (!(Number.isFinite(hold) && hold >= 0.8 && hold <= 6)) throw new Error(`[character] scanChip: hold must be 0.8…6 seconds, got ${JSON.stringify(hold)}`);
    const t = this.tl(), s = this.s, c = this.#care38(t, target, 'scanChip'), { k, o, dir, turn } = c;
    const S = c.spot('scruff'), B = c.spot('back'), H = c.spot('crown'), fwd = H.x >= S.x ? 1 : -1;
    const lift = 13, pass = [c.armDown(k, S.x + fwd * 2, S.y - lift, RigSVG.SCAN_AT), c.armDown(k, S.x - fwd * 32, S.y - lift + 3, RigSVG.SCAN_AT)];
    const mid = c.armDown(k, S.x - fwd * 14, S.y - lift + 1, RigSVG.SCAN_AT), ready = c.armDown(k, S.x - fwd * 8, S.y - lift - 16, RigSVG.SCAN_AT);
    const rest = c.arm(o, B.x - fwd * 18, B.y + 24, 15);       // lòng bàn tay úp bên sườn — dưới đường máy quét đi (lượt ba: trên lưng thì máy che mất bàn tay)
    t.to(s, { ['bat' + k]: ready.bat, ['cang' + k]: ready.cang, ['gadgetTurn' + k]: ready.spin, ['bat' + o]: rest.bat, ['cang' + o]: rest.cang, dauY: 8, cuoi: 0.5, chum: 0.15, mayL: 0.3, mayR: 0.3, duration: 0.5, ease: 'power2.out' }, 0.05);
    t.set(s, { ['gadget' + k]: 13, ['tay' + o]: 'xoe' }, 0.1);
    if (c.pet) { (this.caring || (this.caring = new Set())).add(c.pet); t.to(s, { onTopL: 1, onTopR: 1, careFront: 1, duration: 0.02 }, 0.12); }
    const go = (p, at, d) => t.to(s, { ['bat' + k]: p.bat, ['cang' + k]: p.cang, ['gadgetTurn' + k]: p.spin, duration: d, ease: 'sine.inOut' }, at);
    go(pass[0], 0.55, 0.35); go(pass[1], 0.9, 0.8); go(pass[0], 1.7, 0.8); go(mid, 2.5, 0.3);
    const tool = (p) => ({ x: p.wx + p.u.x * 10 * c.hand, y: p.wy + (p.u.y * 10 + RigSVG.SCAN_AT - 10) * c.hand });
    c.look(tool(pass[0]), 0.05, { d: 0.45 });
    c.look(tool(pass[1]), 0.95, { d: 0.75 });
    c.look(tool(pass[0]), 1.75, { d: 0.75 });
    const beep = 2.85, w = Math.max(116, Math.round(id.length * 12.6 + 26));
    const card = { x: B.x - fwd * 50, y: Math.min(B.y - 30, S.y - lift - RigSVG.SCAN_AT - 12) };
    t.to(s, { readoutN: this.#reading({ text: id, x: card.x + s.x, y: card.y + (s.y || 0) + DOI_Y, w }), duration: 0.02 }, beep - 0.05);
    t.to(s, { readout: 1, duration: 0.35, ease: 'back.out(1.8)' }, beep);
    const look = { x: card.x, y: card.y - 26 }, angles = this.#lookAngles(look, { huong: turn });
    c.look(look, beep + 0.1, { d: 0.4 });
    t.to(s, { cuoi: 1, mayL: 0.7, mayR: 0.7, chum: 0, duration: 0.3 }, beep + 0.2);
    t.to(s, { headPitch: angles.headPitch + 0.4, duration: 0.22, ease: 'sine.out', yoyo: true, repeat: 1 }, beep + 0.45 + hold * 0.55);
    t.to(s, { readout: 0, duration: 0.25, ease: 'power2.in' }, beep + 0.45 + hold);
    t.to(s, { ['bat' + k]: ready.bat, ['cang' + k]: ready.cang, duration: 0.25, ease: 'power2.out' }, beep + 0.55 + hold);
    t.set(s, { ['gadget' + k]: 0, ['gadgetTurn' + k]: 0, ['tay' + o]: 'mo' }, beep + 0.8 + hold);
    if (c.pet) t.to(s, { onTopL: 0, onTopR: 0, careFront: 0, duration: 0.02 }, beep + 0.8 + hold);
    this.#khep(t, 0.5, beep + 0.8 + hold, c.keep);
    return t;
  }
  putCone(target = null) {
    const pet = this.#petOf(target);
    if (target && typeof target === 'object' && (target.el || target.rig) && !pet) throw new Error('[character] putCone(pet): the target must be a pet rig (createPet(...).rig)');
    this.#careFor(pet, 'petCone', 'putCone');
    if (pet) pet.coneAsked = true;                                  // đợt 40 C: con vật sẽ có loa (lúc dựng bước, mức `petCone` của người còn 0) — `pawAtCone` của nó cho phép
    const t = this.tl(), s = this.s, N = this.NGHI, { reach: head, keep } = this.#careHand(t, target, 'eyes'), { k, tx, ty } = head;
    const o = k === 'L' ? 'R' : 'L', side = tx >= HONG.x ? 1 : -1, arm = this.#stoopFor(t, head, 0.15), deg = Math.PI / 180;
    const R = Math.max(CONE_GRIP, (head.span || 0) * 70 / 132 + 4);
    const rimK = side > 0 ? 150 : 30, rimO = side > 0 ? 205 : -25;
    const pose = (cx, cy, angK = rimK, angO = rimO, r = R) => {
      const a = arm(k, cx + Math.cos(angK * deg) * r, cy + Math.sin(angK * deg) * r), b = arm(o, cx + Math.cos(angO * deg) * r, cy + Math.sin(angO * deg) * r);
      return { ['bat' + k]: a.bat, ['cang' + k]: a.cang, ['bat' + o]: b.bat, ['cang' + o]: b.cang, ringX: cx, ringY: cy };
    };
    const chestX = HONG.x + side * 42, chestY = this.#shoulderY() + 44;      // trước ngực, lệch về phía con vật: vành không che mặt
    t.set(s, { ringR: R, ringX: chestX, ringY: chestY }, 0);                 // chỗ của vòng đặt TRƯỚC tween dưới (không trượt vào từ toạ độ 0)
    t.set(s, { ['tay' + k]: 'nam', ['tay' + o]: 'nam', ring: 1, ringFront: 1 }, 0.02);
    t.to(s, { ...pose(chestX, chestY), cuoi: 0.8, mayL: 0.5, mayR: 0.5, nhinX: side * 1.2, nhinY: 1.5, duration: 0.5, ease: 'power2.out' }, 0);
    t.to(s, { dauY: 4, duration: 0.2, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.5);
    t.to(s, { ...pose(tx, ty), than: N.than - side * 3, dau: N.dau + side * 4, dauY: 9, nhinY: 2.6, cuoi: 0.5, chum: 0.25, duration: 0.55, ease: 'power2.inOut' }, 0.85);
    if (pet) t.to(s, { onTopL: 1, onTopR: 1, careFront: 1, duration: 0.02 }, 0.85);
    t.set(s, { ringFront: 0 }, 0.85);                                          // rời ngực: vòng về sau người (con vật vẽ trước, vòng quanh cổ nó)
    t.to(s, { ...pose(tx, ty + R * 0.12), duration: 0.25, ease: 'sine.inOut' }, 1.45);
    t.set(s, { petCone: 1, ring: 0 }, 1.72);
    const lock = pose(tx, ty, side > 0 ? 158 : 22, side > 0 ? 196 : -16, R * 0.88);      // ngay trong mép vành: ấn khoá không nhấc tay khỏi loa
    t.to(s, { ['bat' + k]: lock['bat' + k], ['cang' + k]: lock['cang' + k], ['bat' + o]: lock['bat' + o], ['cang' + o]: lock['cang' + o], duration: 0.3, ease: 'sine.inOut' }, 1.75);
    t.to(s, { ['cang' + k]: lock['cang' + k] + 4, ['cang' + o]: lock['cang' + o] + 4, duration: 0.12, ease: 'sine.inOut', yoyo: true, repeat: 3 }, 2.08);
    t.to(s, { cuoi: 1, chum: 0, mayL: 0.55, mayR: 0.55, duration: 0.25 }, 2.4);
    if (pet) t.to(s, { onTopL: 0, onTopR: 0, careFront: 0, duration: 0.02 }, 2.7);
    t.to(s, { dauY: 14, duration: 0.15, ease: 'sine.out', yoyo: true, repeat: 1 }, 2.3);          // gật: "xong rồi"
    this.#khep(t, 0.5, 2.62, { ...keep, ...(pet ? { petCone: 1 } : {}) });
    return t;
  }
  static RESTRAIN_TURN = 0.8;              // giữ con vật: quay gần nghiêng hẳn về nó (như `bandage`) — hai tay cùng vươn ra trước, ôm lấy nó
  static RESTRAIN_STROKE = 0.85;
  static RESTRAIN_DOWN = 1.2;
  static RESTRAIN_CROUCH = 0.3;           // … khuỵu gối ít nhất bấy nhiêu (`seat`) khi cúi vào con vật trên bàn              // … bàn tay úp XUỐNG lưng / hông: dưới tâm khung thân (khung có cả tai) bấy nhiêu × `lift`           // … hai nhịp vuốt lưng dỗ dành sau lúc giữ (giây)
  restrain(target = null, hold = 3, { head = null, headSide = 0 } = {}) {
    if (!(Number.isFinite(hold) && hold > 0)) throw new Error(`[character] restrain: hold must be a number of seconds > 0, got ${JSON.stringify(hold)}`);
    const pet = this.#petOf(target);
    if (target && typeof target === 'object' && (target.el || target.rig) && !pet) throw new Error('[character] restrain(pet): the target must be a pet rig (createPet(...).rig)');
    const t = this.tl(), s = this.s, N = this.NGHI, { reach: body, keep } = this.#careHand(t, target, 'body');
    const C = { x: body.tx, y: body.ty }, side = C.x >= HONG.x ? 1 : -1;
    const headAt = head ? this.#reachLow(head, body.k, 'head') : pet || (target && target.el) ? this.#reachLow(target, body.k, 'eyes') : null;
    const H = headAt ? { x: headAt.tx, y: headAt.ty } : { x: C.x - side * 42, y: C.y - 22 };
    const dir = Math.sign(headSide) || Math.sign(H.x - C.x) || -side;      // phía ĐẦU con vật (theo chiều ngang; `headSide` của tools/scene.py)
    const headNear = dir === -side;                           // đầu con vật quay VỀ PHÍA người giữ
    const full = pet && typeof pet.shotBox === 'function' ? pet.shotBox('full') : null, face = pet && typeof pet.shotBox === 'function' ? pet.shotBox('face') : null;
    const L = !head && body.span ? body.span / 2 : headAt && headAt.span && full && face && face.width ? headAt.span * full.width / face.width / 2 : 50;
    const lift = Math.max(6, L * 0.12), down = RigSVG.RESTRAIN_DOWN;
    const hw = Math.max(12, (headAt && headAt.span) || L * 0.6);       // bề ngang đầu con vật
    const near = headNear ? { x: H.x - dir * hw * 0.2, y: Math.max(C.y + lift * (down + 2), H.y + hw * 1.2) } : { x: C.x - dir * L * 0.7, y: C.y + lift * (down + 2) };
    const over = headNear ? { x: H.x - dir * hw * 1.05, y: Math.max(C.y + lift * (down + 0.6), H.y + hw * 1.05) } : { x: C.x - dir * L * 0.2, y: C.y + lift * (down - 0.6) };
    const D = dir * L;
    this.#stoopFor(t, body, RigSVG.RESTRAIN_CROUCH);
    const crouch = s.seat > 0.5 || s.kneel > 0.5 ? 0 : Math.max(body.crouch || 0, RigSVG.RESTRAIN_CROUCH);
    const drop = DAI.dui * this.nv.daiDui * this.nv.coChan * 0.72 * crouch;
    const facing = s.huong, turn = clamp(facing + side * RigSVG.RESTRAIN_TURN, -1, 1);
    t.to(s, { huong: turn, duration: 0.45, ease: 'sine.inOut' }, 0);
    s.huong = turn;
    const fore = Math.abs(this.#shoulderX('L') - C.x) < Math.abs(this.#shoulderX('R') - C.x) ? 'L' : 'R', aft = fore === 'L' ? 'R' : 'L';
    const [farP, nearP] = Math.abs(near.x - HONG.x) > Math.abs(over.x - HONG.x) ? [near, over] : [over, near];
    const hand = { [fore]: farP, [aft]: nearP }, back = hand.L === over ? 'L' : 'R';
    const pose = (k, p, dx = 0, dy = 0) => this.#armTo(k, p.x + dx, p.y + dy, this.#shoulderX(k), this.#shoulderY() + drop);
    const a = { L: pose('L', hand.L), R: pose('R', hand.R) };
    t.set(s, { ['tay' + back]: 'xoe', ['tay' + (back === 'L' ? 'R' : 'L')]: 'nam' }, 0.02);
    t.to(s, { batL: a.L.bat, cangL: a.L.cang, batR: a.R.bat, cangR: a.R.cang, carryL: 0, carryR: 0, than: N.than - side * 4, dau: N.dau + side * 3, dauY: 7,
              cuoi: 0.6, chum: 0, mayL: 0.45, mayR: 0.45, matY: 0.15, duration: 0.5, ease: 'power2.out' }, 0);
    this.#lookTo(t, { x: H.x, y: H.y }, 0.1, { d: 0.45 });
    const hug = 0.5, S = hug + hold;
    for (let at = hug + 0.35; at + 0.7 <= S; at += 1.1) {
      const inL = pose('L', hand.L, -side * 1.5, 1.5), inR = pose('R', hand.R, -side * 1.5, 1.5);
      t.to(s, { batL: inL.bat, cangL: inL.cang, batR: inR.bat, cangR: inR.cang, duration: 0.35, ease: 'sine.inOut' }, at)
       .to(s, { batL: a.L.bat, cangL: a.L.cang, batR: a.R.bat, cangR: a.R.cang, duration: 0.35, ease: 'sine.inOut' }, at + 0.35);
    }
    if (hold > 1.4) this.#chop(t, hug + hold * 0.45);
    const from = hand[back], to = { x: from.x - dir * L * 0.3, y: from.y + 1.5 };
    const p0 = pose(back, from), p1 = pose(back, to), pUp = pose(back, from, 0, -2);
    const half = RigSVG.RESTRAIN_STROKE / 4;
    for (let n = 0; n < 2; n++) {
      t.to(s, { ['bat' + back]: p1.bat, ['cang' + back]: p1.cang, duration: half, ease: 'sine.inOut' }, S + n * 2 * half)
       .to(s, { ['bat' + back]: pUp.bat, ['cang' + back]: pUp.cang, duration: half * 0.6, ease: 'sine.inOut' }, S + (2 * n + 1) * half)
       .to(s, { ['bat' + back]: p0.bat, ['cang' + back]: p0.cang, duration: half * 0.4, ease: 'sine.in' }, S + (2 * n + 1.6) * half);
    }
    t.to(s, { cuoi: 0.95, mayL: 0.6, mayR: 0.6, matY: 0.3, duration: 0.3 }, S);
    s.huong = facing;
    this.#khep(t, 0.5, S + RigSVG.RESTRAIN_STROKE, keep);
    return t;
  }
  #armToHigh(k, x, y, sx, sy) {
    const a = DAI.canhTay * this.nv.daiCanhTay, b = DAI.cangTay * this.nv.daiCangTay, deg = 180 / Math.PI;
    const d = clamp(Math.hypot(x - sx, y - sy), Math.abs(a - b) + 1, a + b - 0.5), phi = Math.atan2(y - sy, x - sx) * deg;
    const alpha = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)) * deg;
    const [u1, u2] = [phi + alpha, phi - alpha], high = (u) => sy + a * Math.sin(u / deg);
    const phiU = high(u1) <= high(u2) ? u1 : u2, ex = sx + a * Math.cos(phiU / deg), ey = sy + a * Math.sin(phiU / deg);
    const phiF = Math.hypot(x - sx, y - sy) > a + b - 0.5 ? phiU : Math.atan2(y - ey, x - ex) * deg;
    const bat = k === 'R' ? 90 - phiU : phiU - 90, cang = k === 'R' ? phiU - phiF : phiF - phiU;
    return { bat: clamp(chuanHoaGoc(bat), -60, 172), cang: chuanHoaGoc(cang), dir: phiF };
  }
  #stowBoth(t) {
    const s = this.s, keep = {};
    for (const side of ['L', 'R']) if (this.holds[side] && s['item' + side] > 0.5) { t.to(s, { ['item' + side]: 0, ['carry' + side]: 0, duration: 0.15 }, 0); keep['item' + side] = 1; }
    return keep;
  }
  #handsAt(dy = 1.9) {
    const face = this.#faceCentre(0);
    return { x: face.x, y: face.y + face.r * dy };
  }
  washHands(hold = 2) {
    if (!(Number.isFinite(hold) && hold > 0)) throw new Error(`[character] washHands: hold must be a number of seconds > 0, got ${JSON.stringify(hold)}`);
    const t = this.tl(), s = this.s, N = this.NGHI, keep = this.#stowBoth(t), W = WASH_POSE;
    this.#faceFront(t);
    t.set(s, { tayL: 'xoe', tayR: 'xoe' }, 0.02);
    t.to(s, { batL: W.rub[0], batR: W.rub[0], cangL: W.rub[1], cangR: W.rub[1], carryL: 0, carryR: 0, aimL: 0, aimR: 0, cuoi: 0.55, mayL: 0.3, mayR: 0.3,
              duration: 0.35, ease: 'power2.out' }, 0);
    this.#lookTo(t, this.#handsAt(), 0.05, { d: 0.35, huong: 0 });
    const A = 0.35, rub = hold * 0.4, lace = hold * 0.3, backs = hold - rub - lace;
    t.set(s, { gadgetL: 14, gadgetR: 14, foam: 0.45 }, A);
    t.to(s, { foam: 1, duration: Math.min(0.5, rub), ease: 'sine.out' }, A);
    const beat = 0.3;
    for (let at = A; at + beat <= A + rub + 1e-6; at += beat) {
      const up = Math.round((at - A) / beat) % 2 === 0;
      t.to(s, { batL: (up ? W.high : W.low)[0], cangL: (up ? W.high : W.low)[1], batR: (up ? W.low : W.high)[0], cangR: (up ? W.low : W.high)[1], duration: beat, ease: 'sine.inOut' }, at);
    }
    const B = A + rub;
    t.to(s, { batL: W.rub[0] + 4, batR: W.rub[0] + 4, cangL: W.rub[1] - 16, cangR: W.rub[1] - 16, duration: 0.22, ease: 'sine.inOut' }, B);
    for (let at = B + 0.22; at + 0.26 <= B + lace + 1e-6; at += 0.26) t.to(s, { cangL: W.rub[1] - (Math.round((at - B) / 0.26) % 2 ? 16 : 10), cangR: W.rub[1] - (Math.round((at - B) / 0.26) % 2 ? 10 : 16), duration: 0.26, ease: 'sine.inOut' }, at);
    const Cc = B + lace, sw = backs / 2;
    for (const [n, top] of [[0, 'L'], [1, 'R']]) {
      const low = top === 'L' ? 'R' : 'L', at = Cc + n * sw;
      t.to(s, { ['bat' + top]: W.high[0] + 2, ['cang' + top]: W.high[1] - 8, ['bat' + low]: W.low[0], ['cang' + low]: W.low[1], duration: Math.min(0.25, sw / 3), ease: 'sine.inOut' }, at);
      t.to(s, { ['bat' + top]: W.high[0] + 7, duration: Math.max(0.12, sw / 4), ease: 'sine.inOut', yoyo: true, repeat: 1 }, at + Math.min(0.25, sw / 3));
    }
    const D = A + hold;
    t.set(s, { tayL: 'mo', tayR: 'mo' }, D);
    t.to(s, { batL: 18, batR: 18, cangL: -58, cangR: -58, duration: 0.2, ease: 'power2.out' }, D);
    t.to(s, { foam: 0.05, duration: 0.3, ease: 'power2.in' }, D);
    t.set(s, { gadgetL: 0, gadgetR: 0, foam: 0 }, D + 0.3);
    for (let n = 0; n < 4; n++) t.to(s, { cangL: -58 + (n % 2 ? 14 : -14), cangR: -58 + (n % 2 ? -14 : 14), duration: 0.1, ease: 'sine.inOut' }, D + 0.2 + n * 0.1);
    t.to(s, { cangL: -58, cangR: -58, duration: 0.1, ease: 'sine.inOut' }, D + 0.6);
    this.#lookTo(t, null, D + 0.45, { d: 0.35 });
    t.to(s, { cuoi: 1, mayL: 0.55, mayR: 0.55, duration: 0.3 }, D + 0.45);
    this.#khep(t, 0.45, D + 0.75, keep);
    return t;
  }
  #gloveOne(t, at, k, p, on) {
    const s = this.s, G = GLOVE_POSE;
    const hold = { ['bat' + k]: G.hold[0], ['cang' + k]: G.hold[1] }, meet = { ['bat' + p]: G.hold[0] + 2, ['cang' + p]: G.hold[1] + 18 };
    const wrist = { ['bat' + p]: G.pull[0], ['cang' + p]: G.pull[1] };
    if (on) {
      t.set(s, { ['tay' + p]: 'nam' }, at);
      t.to(s, { ['bat' + p]: 8, ['cang' + p]: -14, duration: 0.3, ease: 'power2.inOut' }, at);                    // xuống hông lấy găng
      t.set(s, { ['gadget' + p]: 15, ['gadgetTurn' + p]: 180 }, at + 0.3);
      t.to(s, { ...meet, duration: 0.4, ease: 'power2.out' }, at + 0.32);                                             // đưa găng lên, miệng găng về phía tay kia
      t.set(s, { ['tay' + k]: 'xoe' }, at + 0.3);
      t.to(s, { ['bat' + k]: G.hold[0] - 4, ['cang' + k]: G.hold[1] + 14, duration: 0.4, ease: 'power2.out' }, at + 0.32);
      t.to(s, { ...hold, duration: 0.3, ease: 'sine.inOut' }, at + 0.75);                                               // chìa ngón vào miệng găng
      t.set(s, { ['gadget' + p]: 0, ['gadgetTurn' + p]: 0, ['glove' + k]: 0.3 }, at + 1.05);                          // găng sang tay ấy
      t.to(s, { ...wrist, ['glove' + k]: 1, duration: 0.55, ease: 'sine.inOut' }, at + 1.08);                         // kéo mép găng lên cổ tay
      t.to(s, { ['glove' + k]: 1.22, duration: 0.07, ease: 'power2.out' }, at + 1.66)                                 // búng
       .to(s, { ['glove' + k]: 1, duration: 0.1, ease: 'power2.in' }, at + 1.73);
      t.set(s, { ['tay' + p]: 'xoe' }, at + 1.66);
      t.to(s, { ['bat' + p]: G.hold[0] - 6, ['cang' + p]: G.hold[1] + 30, duration: 0.15, ease: 'power2.out' }, at + 1.66);
      t.to(s, { ['bat' + k]: G.hold[0] + 3, duration: 0.12, ease: 'sine.inOut', yoyo: true, repeat: 1 }, at + 1.7);           // bàn tay vừa đeo rung theo cái búng
      return at + 2.0;
    }
    t.set(s, { ['tay' + p]: 'nam' }, at);
    t.to(s, { ...hold, ...wrist, duration: 0.4, ease: 'power2.out' }, at);
    t.to(s, { ...meet, ['glove' + k]: 0.32, duration: 0.55, ease: 'sine.inOut' }, at + 0.45);
    t.set(s, { ['glove' + k]: 0, ['gadget' + p]: 15, ['gadgetTurn' + p]: 0 }, at + 1.0);                               // găng rời tay, rũ xuống trong tay kéo
    t.to(s, { ['bat' + p]: G.hold[0] - 6, ['cang' + p]: G.hold[1] + 40, duration: 0.3, ease: 'power2.out' }, at + 1.02);
    t.to(s, { ['bat' + p]: 10, ['cang' + p]: -20, duration: 0.35, ease: 'power2.inOut' }, at + 1.35);                 // bỏ vào thùng ở hông
    t.set(s, { ['gadget' + p]: 0 }, at + 1.7);
    return at + 1.75;
  }
  putOnGloves() {
    const s = this.s;
    if (s.gloveL >= 0.3 && s.gloveR >= 0.3) throw new Error('[character] putOnGloves: already wearing gloves — takeOffGloves() first');
    const t = this.tl(), keep = this.#stowBoth(t), F = GLOVE_POSE.flex;
    this.#faceFront(t);
    t.to(s, { aimL: 0, aimR: 0, carryL: 0, carryR: 0, cuoi: 0.5, mayL: 0.3, mayR: 0.3, duration: 0.3 }, 0);
    this.#lookTo(t, this.#handsAt(), 0.05, { d: 0.35, huong: 0 });
    let at = 0.05;
    for (const k of ['L', 'R']) if (!(s['glove' + k] >= 0.3)) at = this.#gloveOne(t, at, k, k === 'L' ? 'R' : 'L', true) + 0.15;
    t.set(s, { tayL: 'xoe', tayR: 'xoe' }, at);
    t.to(s, { batL: F[0], batR: F[0], cangL: F[1], cangR: F[1], duration: 0.35, ease: 'power2.out' }, at);
    this.#lookTo(t, this.#handsAt(1.3), at, { d: 0.3, huong: 0 });
    for (let n = 0; n < 4; n++) t.set(s, { tayL: n % 2 ? 'xoe' : 'nam', tayR: n % 2 ? 'xoe' : 'nam' }, at + 0.45 + n * 0.25);
    t.set(s, { tayL: 'xoe', tayR: 'xoe' }, at + 1.45);
    t.to(s, { cuoi: 1, mayL: 0.55, mayR: 0.55, dauY: 6, duration: 0.18, ease: 'sine.out', yoyo: true, repeat: 1 }, at + 1.2);
    this.#lookTo(t, null, at + 1.35, { d: 0.3 });
    this.#khep(t, 0.45, at + 1.6, { ...keep, gloveL: 1, gloveR: 1 });
    return t;
  }
  takeOffGloves() {
    const s = this.s;
    if (!(s.gloveL >= 0.3 || s.gloveR >= 0.3)) throw new Error("[character] takeOffGloves: not wearing gloves — putOnGloves() or wear('gloves') first");
    const t = this.tl(), keep = this.#stowBoth(t);
    this.#faceFront(t);
    t.to(s, { aimL: 0, aimR: 0, carryL: 0, carryR: 0, cuoi: 0.45, mayL: 0.3, mayR: 0.3, duration: 0.3 }, 0);
    this.#lookTo(t, this.#handsAt(), 0.05, { d: 0.35, huong: 0 });
    let at = 0.05;
    for (const k of ['R', 'L']) if (s['glove' + k] >= 0.3) { t.set(s, { ['tay' + k]: 'xoe' }, at); at = this.#gloveOne(t, at, k, k === 'L' ? 'R' : 'L', false) + 0.1; }
    this.#lookTo(t, null, at, { d: 0.3 });
    t.to(s, { cuoi: 0.9, mayL: 0.5, mayR: 0.5, duration: 0.25 }, at);
    this.#khep(t, 0.45, at + 0.1, { ...keep, gloveL: 0, gloveR: 0 });
    return t;
  }
  readChart(hold = 2, { side = 'auto', to = null, gaze = to } = {}) {
    const s = this.s, N = this.NGHI, board = (k) => this.holds[k] && this.el['item' + k] && this.el['item' + k].querySelector('[data-clipboard]');
    const k = side === 'L' || side === 'R' ? side : ['R', 'L'].find(board);
    if (!k || !board(k)) throw new Error('[character] readChart: the character is not holding a clipboard' + (side === 'L' || side === 'R' ? ` in hand ${side}` : '') + ' — give it one: createCharacter(host, { id, items: { R: "clipboard" } })');
    if (!(Number.isFinite(hold) && hold > 0)) throw new Error(`[character] readChart: hold must be a number of seconds > 0, got ${JSON.stringify(hold)}`);
    const t = this.tl(), pen = k === 'L' ? 'R' : 'L', m = k === 'L' ? -1 : 1, stowed = s['item' + k] < 0.5;
    this.#openUp(t);
    if (stowed) t.to(s, { ['item' + k]: 1, duration: 0.15 }, 0);
    t.to(s, { ['carry' + k]: 0, duration: 0.15 }, 0);
    const read = { dauY: CHART_DOWN, dau: N.dau + m * CHART_TILT, nhinY: LOOK_DOWN.eyes, matY: LOOK_DOWN.lids };
    const face = this.#faceCentre(), boardAt = { x: face.x + m * face.r * 0.35, y: face.y + face.r * 2 };
    this.#lookTo(t, boardAt, 0, { d: 0.5 });
    if (Math.abs(s.huong) > 0.15) t.to(s, { headTurn: clamp(-s.huong * CHART_FRONT, -RigSVG.LOOK_TURN_MAX, RigSVG.LOOK_TURN_MAX), duration: 0.5, ease: 'power2.inOut' }, 0);
    t.to(s, { ['bat' + k]: CHART_POSE.hold[0], ['cang' + k]: CHART_POSE.hold[1], ['itemZoom' + k]: CHART_POSE.zoom, ...read, cuoi: 0.25, mayL: 0.25, mayR: 0.25, duration: 0.5, ease: 'power2.out' }, 0);
    const scan = (from, to) => { for (let a = from; a + 0.5 <= to; a += 0.5) t.to(s, { nhinX: -1.2, dau: read.dau - m * 1.5, duration: 0.08, ease: 'sine.out' }, a).to(s, { nhinX: 1.2, dau: read.dau + m * 1.5, duration: 0.38, ease: 'sine.inOut' }, a + 0.1); };
    const flip = 0.5 + Math.max(1.3, hold * 0.6);                 // đọc tờ đầu ≥ 1,3 s rồi mới lật
    scan(0.55, flip - 0.45);
    t.set(s, { ['tay' + pen]: 'nam' }, flip - 0.45);
    t.to(s, { ['bat' + pen]: CHART_POSE.flip[0], ['cang' + pen]: CHART_POSE.flip[1], nhinX: 0, duration: 0.4, ease: 'power2.out' }, flip - 0.45);
    t.to(s, { ['itemZoom' + k]: CHART_FLIP_ZOOM, duration: 0.35, ease: 'power2.out' }, flip - 0.45);
    t.to(s, { ['page' + k]: 0.55, ['bat' + pen]: CHART_POSE.flip[0] + 9, ['cang' + pen]: CHART_POSE.flip[1] - 11, duration: 0.45, ease: 'sine.out' }, flip);
    t.to(s, { ['page' + k]: 1, ['bat' + pen]: CHART_POSE.flip[0] + 14, ['cang' + pen]: CHART_POSE.flip[1] - 18, duration: 0.3, ease: 'sine.in' }, flip + 0.8);
    t.to(s, { ['bat' + pen]: N['bat' + pen], ['cang' + pen]: N['cang' + pen], duration: 0.4, ease: 'power2.inOut' }, flip + 1.1);
    t.to(s, { ['itemZoom' + k]: CHART_POSE.zoom, duration: 0.35, ease: 'power2.inOut' }, flip + 1.15);
    t.set(s, { ['tay' + pen]: N['tay' + pen] }, flip + 1.5);
    const up = flip + 0.85 + Math.max(1.2, hold * 0.4);
    scan(flip + 0.9, up - 0.05);
    t.to(s, { dauY: 0, dau: N.dau, nhinY: 0, matY: 0, nhinX: 0, cuoi: 0.85, mayL: 0.55, mayR: 0.55, duration: 0.35, ease: 'power2.out' }, up);
    const listen = this.#lookAngles(this.#lookPoint(gaze));
    t.to(s, { headTurn: listen.headTurn, headPitch: listen.headPitch, headTilt: listen.headTilt, duration: 0.4, ease: 'power2.inOut' }, up);
    for (let i = 0; i < 2; i++) {
      const a = up + 0.75 + i * 1.25;       // đợt 36: mỗi lần gật 1,25 s, giữ ở đáy 0,55 s
      t.to(s, { dauY: CHART_NOD, nhinY: 2, vai: N.vai + 3, matY: 0.3, duration: 0.3, ease: 'sine.inOut' }, a)
       .to(s, { dauY: 0, nhinY: 0, vai: N.vai, matY: 0, duration: 0.3, ease: 'sine.inOut' }, a + 0.85);
      t.to(s, { headPitch: Math.min(1, Math.max(0, listen.headPitch) + CHART_NOD_PITCH), duration: 0.3, ease: 'sine.inOut' }, a)
       .to(s, { headPitch: listen.headPitch, duration: 0.3, ease: 'sine.inOut' }, a + 0.85);
    }
    const end = up + 3.25;
    this.#khep(t, 0.5, end, { ['page' + k]: 1, ...(stowed ? { ['item' + k]: 0 } : {}), headTurn: listen.headTurn, headPitch: listen.headPitch, headTilt: listen.headTilt });
    t.set(s, { ['page' + k]: 0 }, end + 0.5);
    return t;
  }
  showXray(target = null, hold = 1.6, { to = null, gaze = to } = {}) {
    if (!(Number.isFinite(hold) && hold > 0)) throw new Error(`[character] showXray: hold must be a number of seconds > 0, got ${JSON.stringify(hold)}`);
    const t = this.tl(), s = this.s;
    let before = s.huong;
    if (to && typeof to === 'object') {
      const box = to.getBoundingClientRect ? to.getBoundingClientRect() : null;
      const dx = (typeof to.centerX === 'function' ? to.centerX() : box ? box.left + box.width / 2 : this.centerX()) - this.centerX();
      if (Math.abs(dx) >= 1) before = (dx < 0 ? -1 : 1) * XRAY_LISTEN;
    } else if (to === 'left' || to === 'right') before = (to === 'left' ? -1 : 1) * XRAY_LISTEN;
    else if (to !== null && to !== 'front') throw new Error(`[character] showXray: { to } is the listener — a rig, an element, 'left', 'right' or 'front', got ${JSON.stringify(to)}`);
    else if (to === 'front') before = 0;
    const side = this.#aimOf(target).ben, turn = (side === 'L' ? -1 : 1) * XRAY_TURN;
    s.huong = turn; const { ben, bat, dau, nhinX, nhinY } = this.#aimOf(target); s.huong = before;
    t.to(s, { huong: turn, nhinX, duration: 0.4, ease: 'sine.inOut' }, 0);
    t.set(s, { ['tay' + ben]: 'nam' }, 0.1);
    t.to(s, { ['aim' + ben]: 1, duration: 0.3, ease: 'sine.inOut' }, 0.1);
    const film = this.#lookPoint(target);
    if (film) this.#lookTo(t, film, 0.1, { d: 0.45, huong: turn });
    t.to(s, { ['bat' + ben]: bat, ['cang' + ben]: 0, dau, nhinY, cuoi: 0.4, chum: 0.2, mayL: 0.45, mayR: 0.45, duration: 0.45, ease: 'back.out(1.2)' }, 0.15);
    t.set(s, { ['tay' + ben]: 'chi' }, 0.35);
    for (const at of [0.75, 0.75 + hold * 0.5]) t.to(s, { ['cang' + ben]: 5, ['bat' + ben]: bat + 1.5, dauY: 2.5, duration: 0.14, ease: 'power2.out', yoyo: true, repeat: 1 }, at);
    const back = 0.6 + hold, look = Math.sign(before) * 1.6;
    t.to(s, { nhinX: look, nhinY: 0, dau: 0, chum: 0, mayL: 0.65, mayR: 0.65, cuoi: 0.8, mieng: 0.25, duration: 0.35, ease: 'sine.inOut' }, back);
    const was = s.huong; s.huong = before;
    const listen = gaze && gaze !== 'front' && typeof gaze === 'object' ? this.#lookAngles(this.#lookPoint(gaze), { huong: before }) : { headTurn: 0, headPitch: 0, headTilt: 0 };
    s.huong = was;
    this.#khep(t, 0.55, back + 0.1, { huong: before, nhinX: look, headTurn: listen.headTurn, headPitch: listen.headPitch, headTilt: listen.headTilt });
    if (to && to !== 'front') t.to(s, { cuoi: 0.9, duration: XRAY_FACE_HOLD, ease: 'none' }, back + 0.65);
    return t;
  }
  static LOOK_YAW = 0.75;         // tổng hướng đầu khi đích ở hẳn một bên (đơn vị `huong`: 1 = nghiêng hẳn) — ≈ 3/4, đọc ra ở cảnh trung
  static LOOK_TURN_MAX = 0.9;     // đầu quay thêm tối đa bấy nhiêu so với thân
  static LOOK_PITCH_DEG = 32;     // đích thấp hơn mặt chừng ấy độ (so với phương ngang) → cúi hẳn (`headPitch` 1)
  static LOOK_UP = 0.6;           // ngẩng tối đa (`headPitch` −0,6)
  static PITCH_SHIFT = 12;        // `headPitch` 1: cụm nét mặt trượt xuống bấy nhiêu đơn vị đầu (đầu cũng hạ 3)
  static LOOK_TILT = 7;           // nhìn chếch xuống sang bên: nghiêng đầu thêm tối đa bấy nhiêu độ
  static LOOK_DUR = 0.35;
  #faceCentre(huong = this.s.huong) {
    const nv = this.nv, s = this.s;
    return { x: HONG.x + (s.dauX + huong * 2.5) * nv.coThan,
             y: HONG.y + this.hangChan() + this.#lowered() + (nv.coDau * -62 + (-103 + nv.dauLech) + s.dauY) * nv.coThan,
             r: 64 * nv.coDau * nv.coThan };
  }
  #lookPoint(target) {
    const s = this.s;
    if (target === null || target === undefined || target === 'front') return null;
    if (target === 'L' || target === 'R') {
      const el = this.el['coTay' + target];
      const q = el && el.getScreenCTM && this.svg.getScreenCTM ? this.svg.getScreenCTM() : null;
      if (!q) return null;
      const p = new DOMPoint(0, 10).matrixTransform(q.inverse().multiply(el.getScreenCTM()));
      return { x: p.x - s.x, y: p.y - s.y - DOI_Y };
    }
    let muc = target;
    if (muc && muc.svg && muc.el) muc = muc.el.dau || muc.svg;
    if (muc && typeof muc.x === 'number' && typeof muc.y === 'number' && !(typeof Element !== 'undefined' && muc instanceof Element)) {
      const x = muc.x, y = muc.y;
      return Number.isFinite(x) && Number.isFinite(y) ? { x: x - s.x, y: y - s.y - DOI_Y } : null;
    }
    if (muc && (muc instanceof Element || typeof muc.left === 'number')) {
      const r = muc instanceof Element ? muc.getBoundingClientRect() : muc, sv = this.svg.getBoundingClientRect();
      const k = Math.min(sv.width / KHUNG.w, sv.height / KHUNG.h) || 1, ox = sv.left + (sv.width - KHUNG.w * k) / 2, oy = sv.top + (sv.height - KHUNG.h * k) / 2;
      const x = (r.left + r.width / 2 - ox) / k - s.x, y = (r.top + r.height / 2 - oy) / k - s.y - DOI_Y;
      return Number.isFinite(x) && Number.isFinite(y) ? { x, y } : null;
    }
    throw new Error(`[character] lookAt(target): target must be a rig, { x, y } in the 400 × 470 frame, 'L' / 'R' (own hand), an element, a DOMRect, 'front' or null — got ${JSON.stringify(target)}`);
  }
  #lookAngles(point, { head = 1, eyes = 1, huong = this.s.huong, up = RigSVG.LOOK_UP } = {}) {
    const N = this.NGHI;
    if (!point) return { headTurn: 0, headPitch: 0, headTilt: 0, matY: N.matY, nhinX: N.nhinX, nhinY: N.nhinY };
    const f = this.#faceCentre(huong), dx = point.x - f.x, dy = point.y - f.y, side = dx < 0 ? -1 : 1;
    const w = clamp((Math.abs(dx) - f.r * 0.25) / (f.r * 1.1), 0, 1);       // đích lệch sang bên bao nhiêu (0: trước mặt, 1: hẳn một bên)
    const full = side * Math.max(RigSVG.LOOK_YAW, side * huong > 0 ? Math.abs(huong) : 0);
    const total = huong * (1 - w) + full * w;
    const headTurn = clamp(total - huong, -RigSVG.LOOK_TURN_MAX, RigSVG.LOOK_TURN_MAX) * head;
    const angle = Math.atan2(dy, Math.max(Math.abs(dx), f.r * 0.8)) * 180 / Math.PI;
    const headPitch = clamp(angle / RigSVG.LOOK_PITCH_DEG, -up, 1) * head;
    const headTilt = -side * RigSVG.LOOK_TILT * Math.max(0, headPitch) * w * head;
    return { headTurn, headPitch, headTilt, matY: N.matY + Math.max(0, headPitch) * LOOK_DOWN.lids * eyes,
             nhinX: N.nhinX + clamp(dx * 0.035, -3, 3) * eyes, nhinY: N.nhinY + clamp(dy * 0.03, -1.5, 2.6) * eyes };
  }
  lookAngles(target, options = {}) { return this.#lookAngles(this.#lookPoint(target), options); }
  #lookTo(t, point, at, { d = RigSVG.LOOK_DUR, huong = this.s.huong, head = 1, eyes = 1, ease = 'power2.inOut', up = RigSVG.LOOK_UP } = {}) {
    t.to(this.s, { ...this.#lookAngles(point, { head, eyes, huong, up }), duration: d, ease }, at);
  }
  lookAt(target = null, { head = 1, eyes = 1, dur = RigSVG.LOOK_DUR, hold = null, up = RigSVG.LOOK_UP } = {}) {
    if (!(Number.isFinite(head) && Number.isFinite(eyes))) throw new Error('[character] lookAt: head and eyes must be numbers 0…1');
    if (!(Number.isFinite(dur) && dur > 0)) throw new Error(`[character] lookAt: dur must be a number of seconds > 0, got ${JSON.stringify(dur)}`);
    if (hold !== null && !(Number.isFinite(hold) && hold >= 0)) throw new Error(`[character] lookAt: hold must be a number of seconds ≥ 0 or null (keep looking), got ${JSON.stringify(hold)}`);
    const t = this.tl(), point = this.#lookPoint(target);
    this.#lookTo(t, point, 0, { d: dur, head: clamp(head, 0, 1), eyes: clamp(eyes, 0, 1), up: clamp(+up || 0, 0, 1.5) });
    if (hold === null) return t;
    if (hold > 1) this.#chop(t, dur + hold * 0.5);
    this.#lookTo(t, null, dur + hold, { d: dur });
    return t;
  }
  static LOOK_KEYS = ['headTurn', 'headPitch', 'headTilt'];
  #holdEntry(t, entry) {
    const list = this.carriedList || (this.carriedList = []);
    const key = (item) => JSON.stringify({ from: item.from, reach: item.reach, at: item.at, middle: item.middle, facing: item.facing });
    let n = list.findIndex((item) => item.pet === entry.pet && item.host === entry.host && item.giver === entry.giver && key(item) === key(entry));
    if (n < 0) { list.push(entry); n = list.length - 1; }
    this.carried = list[n];
    this.s.omSlot = n;
    t.set(this.s, { omSlot: this.s.omSlot }, 0);
  }
  #carriedNow() {
    const list = this.carriedList;
    if (!list || !list.length) return this.carried;
    return list[clamp(Math.round(this.s.omSlot || 0), 0, list.length - 1)] || this.carried;
  }
  #placeCarried() {
    const c = this.#carriedNow(), e = this.el, s = this.s;
    if (!c || !e.om) return;
    for (const node of [...e.om.children]) {
      if (node === c.pet.svg) continue;
      const owner = (this.carriedList || []).find((item) => item.pet.svg === node);
      if (owner) { owner.host.appendChild(node); for (const [name, value] of owner.attrs) value === null ? node.removeAttribute(name) : node.setAttribute(name, value); owner.pet.apDung(); }
    }
    const pet = c.pet, inside = pet.svg.parentNode === e.om;
    if (s.om < 0.5) {
      pet.carrier = null;                                          // đợt 40 C
      if (inside) { c.host.appendChild(pet.svg); for (const [name, value] of c.attrs) value === null ? pet.svg.removeAttribute(name) : pet.svg.setAttribute(name, value); pet.apDung(); }
      return;
    }
    if (!inside) { e.om.appendChild(pet.svg); }
    pet.carrier = this;                                            // đợt 40 C: con vật biết ai đang bế nó (vẽ lại người bế khi nó vùng vẫy — rig-thu.js)
    const toRoot = this.svg.getScreenCTM && e.tren.getScreenCTM ? this.svg.getScreenCTM().inverse().multiply(e.tren.getScreenCTM()) : null;
    if (!toRoot) return;
    const m = toRoot.inverse();
    e.om.setAttribute('transform', `matrix(${[m.a, m.b, m.c, m.d, m.e, m.f].map((v) => v.toFixed(4)).join(' ')})`);
    const lift = e.tren.transform.baseVal.consolidate(), fromThan = toRoot.multiply(lift ? lift.matrix.inverse() : new DOMMatrix());
    const belly = new DOMPoint(0, -62).matrixTransform(fromThan);
    let from = c.from;
    const hostBox = c.host && c.host.getBoundingClientRect ? c.host.getBoundingClientRect() : null;
    if (hostBox && hostBox.width > 0 && hostBox.height > 0 && this.svg.getScreenCTM && !c.giver) {
      const inv = this.svg.getScreenCTM().inverse(), p0 = new DOMPoint(hostBox.left, hostBox.top).matrixTransform(inv), p1 = new DOMPoint(hostBox.right, hostBox.bottom).matrixTransform(inv);
      from = { x: p0.x, y: p0.y, w: p1.x - p0.x, h: p1.y - p0.y };
    }
    const down = (s.omHome || 0) > 0.5, rise = clamp(s.omRise, 0, 1), grow = c.giver && !down ? CARRY_ZOOM : pha(1, CARRY_ZOOM, rise), w = from.w * grow, h = from.h * grow;
    let fromX = from.x, fromY = from.y;
    const box = pet.svg.viewBox && pet.svg.viewBox.baseVal, offX = box && box.width ? ((pet.s.x || 0) + (typeof pet.dropX === 'function' ? pet.dropX() : 0)) * w / box.width : 0, offY = box && box.height ? (pet.s.y || 0) * h / box.height : 0;
    fromX += offX; fromY += offY;
    if (c.scale && (s.omScale || 0) >= 0.5) { fromX = c.scale.x; fromY = c.scale.y; }
    const toMine = (p) => p && new DOMPoint(p.x, p.y).matrixTransform(this.svg.getScreenCTM().inverse());
    if (c.giver && !down) {
      const q = toMine(RigSVG.#meetPoint(c.giver, this));
      if (q) { fromX = q.x - w * c.middle; fromY = q.y - h * 0.66; }
    }
    let x = pha(fromX, belly.x - w * c.middle, rise), y = pha(fromY, belly.y - h * 0.66, rise);
    const give = clamp(s.omGive || 0, 0, 1);
    if (give && c.receiver) {
      const q = toMine(RigSVG.#meetPoint(this, c.receiver));
      if (q) { x = pha(x, q.x - w * c.middle, give); y = pha(y, q.y - h * 0.66, give); }
    }
    for (const [name, value] of [['x', x], ['y', y], ['width', w], ['height', h]]) pet.svg.setAttribute(name, value.toFixed(2));
    pet.svg.style.overflow = 'visible';
    const blend = c.giver && !down ? 1 : rise;
    if (pet.heldBlend !== blend) { pet.heldBlend = blend; pet.apDung(); }
    else if (!inside) pet.apDung();
  }
  static #homePet(pet) {
    if (!pet.svg.ownerSVGElement || !pet.host) return;
    pet.host.appendChild(pet.svg);
    for (const [name, value] of pet.homeAttrs || []) value === null ? pet.svg.removeAttribute(name) : pet.svg.setAttribute(name, value);
    pet.apDung();
  }
  #veKhauTrang(p) {
    const nv = this.nv, top = Math.max(nv.muiY - 2, nv.matY + 14 * (nv.matCo || 1)), bottom = nv.miengY + 13, half = nv.maX + 1;
    const folds = [0.3, 0.55, 0.8].map((k) => { const y = top + (bottom - top) * k; return `M ${-half + 5} ${y.toFixed(1)} Q 0 ${(y + 3).toFixed(1)} ${half - 5} ${y.toFixed(1)}`; }).join(' ');
    return `<g id="${p}-khauTrang" style="display:none">
              <path d="M ${-half} ${top + 4} Q 0 ${top - 6} ${half} ${top + 4} L ${half - 3} ${bottom - 6} Q 0 ${bottom + 4} ${-half + 3} ${bottom - 6} Z" fill="#cfe6f5" stroke="#8fb6cf" stroke-width="1.4" stroke-linejoin="round"/>
              <path d="${folds}" stroke="#9fc3d9" stroke-width="1.1" fill="none" stroke-linecap="round"/>
              <path d="M ${-half} ${top + 6} L ${-nv.taiX + 4} ${top - 2} M ${-half + 2} ${bottom - 8} L ${-nv.taiX + 4} ${top + 6} M ${half} ${top + 6} L ${nv.taiX - 4} ${top - 2} M ${half - 2} ${bottom - 8} L ${nv.taiX - 4} ${top + 6}" stroke="#e8f2f8" stroke-width="1.6" stroke-linecap="round"/>
            </g>`;
  }
  #veMuMo(p) {
    const w = this.nv.taiX + 6;
    return `<g id="${p}-muMo" style="display:none">
              <path d="M ${-w} -22 Q ${-w - 8} -88 -10 -104 Q 0 -110 10 -104 Q ${w + 8} -88 ${w} -22 Q 0 -40 ${-w} -22 Z" fill="#5fb3a5" stroke="#3d8578" stroke-width="1.6" stroke-linejoin="round"/>
              <path d="M ${-w + 2} -26 Q 0 -44 ${w - 2} -26" stroke="#3d8578" stroke-width="3" fill="none" stroke-linecap="round"/>
              <path d="M -24 -80 q 8 6 16 0 M 6 -88 q 8 6 16 0 M -14 -60 q 8 6 16 0" stroke="#7cc6b9" stroke-width="2" fill="none" stroke-linecap="round" opacity=".8"/>
            </g>`;
  }
  wear(kind, on = true) {
    if (!RigSVG.WEARABLES.includes(kind)) throw new Error(`[character] wear: no accessory "${kind}" (available: ${RigSVG.WEARABLES.join(', ')})`);
    if (on) this.wearing.add(kind); else this.wearing.delete(kind);
    if (kind === 'gloves') { const v = on ? 1 : 0; this.NGHI = Object.freeze({ ...this.NGHI, gloveL: v, gloveR: v }); Object.assign(this.s, { gloveL: v, gloveR: v }); }
    this.#applyWear();
    return this;
  }
  static WEARABLES = ['mask', 'gloves', 'cap'];
  #applyWear() {
    const e = this.el;
    if (!e) return;
    if (e.khauTrang) e.khauTrang.style.display = this.wearing.has('mask') ? '' : 'none';
    if (e.muMo) e.muMo.style.display = this.wearing.has('cap') ? '' : 'none';
    this.#veGang(e, this.s);
  }
  #veGang(e, s) {
    if (!e || !this.svg) return;
    let any = false;
    for (const side of ['L', 'R']) {
      const g = +(s['glove' + side] || 0), on = g >= 0.3;
      any = any || on;
      this.svg.classList.toggle(this.id + '-glove' + side, on);
      const cuff = e.tayG && e.tayG[side] && (e['cuff' + side] || (e['cuff' + side] = e.tayG[side].querySelector('[data-cuff]')));
      if (!cuff) continue;
      const grip = this.holds[side] && s['item' + side] > 0.5, upright = !grip && UPRIGHT_HANDS.includes(s['tay' + side]);
      cuff.style.display = on && !upright ? '' : 'none';
      if (on) cuff.setAttribute('transform', `translate(0 ${(16 - 19 * (g - 0.3) / 0.7).toFixed(2)})`);
      const foam = e['gadget' + side] && Math.round(s['gadget' + side]) === 14 ? e['gadget' + side].querySelector('[data-foam]') : null;
      if (foam) { const k = Math.max(0.05, +(s.foam || 0)) * 1.25; foam.setAttribute('transform', `translate(0 10) scale(${k.toFixed(3)}) translate(0 -10)`); }
    }
    this.svg.classList.toggle(this.id + '-gloved', any);
  }
  #bellyScreen() {
    const e = this.el, ctm = e.tren && e.tren.getScreenCTM && e.tren.getScreenCTM();
    if (!ctm) return null;
    const lift = e.tren.transform.baseVal.consolidate();
    return new DOMPoint(0, -62).matrixTransform(ctm.multiply(lift ? lift.matrix.inverse() : new DOMMatrix()));
  }
  static #meetPoint(giver, receiver) {
    const a = giver.#bellyScreen(), b = receiver.#bellyScreen();
    return a && b ? { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 } : a || b;
  }
  #offerArms(t, other, at = 0) {
    const s = this.s;
    for (const k of ['L', 'R']) {
      const pose = this.#meetAngles(other, k, 0.42);
      if (!pose) continue;
      t.to(s, { ['aim' + k]: 1, ['bat' + k]: pose.bat, ['cang' + k]: pose.cang, duration: 0.45, ease: 'power2.inOut' }, at);
    }
  }
  handOverPet(target) {
    const s = this.s, c = this.carried, other = target && target.live ? target.live : target;
    if (!c || s.om < 0.5) throw new Error('[character] handOverPet: the character is not carrying a pet — carry(pet) first');
    if (!other || !(other instanceof RigSVG) || other === this) throw new Error('[character] handOverPet(other): other must be another person rig (createCharacter(...).rig)');
    const t = this.tl(), dir = this.#towards(target, 'R');
    c.receiver = other;
    this.#offerArms(t, target, 0);
    t.to(s, { omGive: 1, than: this.NGHI.than - dir * 5, dau: this.NGHI.dau - dir * 4, nhinX: dir * 2, cuoi: 1, duration: 0.5, ease: 'power2.inOut' }, 0);
    t.set(s, { om: 0 }, HANDOVER_AT);                                         // người kia đã đỡ: con vật sang tay họ
    this.#khep(t, 0.45, HANDOVER_AT + 0.1, { om: 0, omRise: 0, omGive: 0 });
    return t;
  }
  takePet(source, { petAt = null } = {}) {
    const giver = source && source.live ? source.live : source, from = giver && giver.carried;
    if (!(giver instanceof RigSVG) || !from) throw new Error('[character] takePet(giver): the giver is not carrying a pet — run giver.carry(pet) first, then takePet together with giver.handOverPet');
    const t = this.tl(), s = this.s, dir = this.#towards(source, 'R');
    const scale = (giver.svg.getScreenCTM().a || 1) / (this.svg.getScreenCTM().a || 1);       // đơn vị khung của người trao → của người nhận
    RigSVG.#homePet(from.pet);
    const inv = this.svg.getScreenCTM().inverse(), home = from.pet.svg.getBoundingClientRect();
    const a = new DOMPoint(home.left, home.top).matrixTransform(inv), b = new DOMPoint(home.right, home.bottom).matrixTransform(inv);
    const spot = home.width ? { x: a.x, y: a.y, w: b.x - a.x, h: b.y - a.y } : { x: 0, y: 0, w: from.from.w * scale, h: from.from.h * scale };
    const pet = from.pet, petWide = (pet.constructor && pet.constructor.KHUNG && pet.constructor.KHUNG.w) || 400;
    let drop = null;
    if (home.width && spot.w > 0) {
      const side = -dir, now = spot.x + spot.w / 2 + ((typeof petAt === 'number' ? petAt : pet.s.x || 0) + (typeof pet.dropX === 'function' ? pet.dropX() : 0)) * spot.w / petWide, want = KHUNG.w / 2 + (s.x || 0) + side * (60 + spot.w * 0.25);
      if (!pet.drops) pet.drops = new Map();
      pet.drops.set(this, (pet.drops.get(this) || 0) * (s.petDrop || 0) + (want - now) * petWide / spot.w);
      t.set(s, { petDrop: 1 }, HANDOVER_AT);
      drop = { x: want, y: spot.y + spot.h * 0.6 };
    }
    this.#holdEntry(t, { pet: from.pet, host: from.host, attrs: from.attrs, from: spot,
                     reach: this.#reachLow(drop), at: s.x, middle: from.middle, facing: s.huong, giver });
    this.#offerArms(t, source, 0);
    t.to(s, { than: this.NGHI.than - dir * 3, nhinX: dir * 2, cuoi: 1, duration: 0.45, ease: 'power2.inOut' }, 0);
    t.set(s, { om: 1, omRise: 0 }, HANDOVER_AT);
    t.to(s, { omRise: 1, huong: 0, than: this.NGHI.than, nhinX: 0, nhinY: 1.8, dauY: 3, duration: 0.55, ease: 'power2.inOut' }, HANDOVER_AT + 0.02);
    this.#khep(t, 0.4, HANDOVER_AT + 0.6, { om: 1, omRise: 1, huong: 0, ...(drop ? { petDrop: 1 } : {}) });
    return t;
  }
  static FIVE_TURN = 0.2;          // đập tay: thân chỉ quay nhẹ về nhau — quay 3/4 thì tay phía người kia là tay XA, giơ lên đi ngang qua mặt
  static FIVE_AT = 0.55;           // giây hai lòng bàn tay chạm nhau; giữ áp tay tới FIVE_AT + FIVE_HOLD
  static FIVE_HOLD = 1.05;
  static FIVE_HAIR = 1.2;          // mép đầu tính cả tóc (bán kính mặt × chừng ấy): hai bàn tay đập nhau ngoài mép ấy, không khuất sau đầu ai
  static FIVE_UP = 0.3;            // điểm đập tay cao hơn tâm hai khuôn mặt chừng ấy bán kính đầu — trên đuôi tóc, mép tóc hai bên
  static HUG_TURN = 0.45;          // ôm: thân quay 3/4 về nhau, ĐẦU quay ngược lại phần lớn — hai khuôn mặt áp má, vẫn hướng ra người xem
  static HUG_HEAD = 0.75;
  static HUG_LEAN = 5;            // độ ngả người vào nhau
  static HUG_CLOSE = 0.75;        // ôm: hai tâm người cách nhau chừng ấy tổng bán kính hai đầu — hai đầu kề nhau, không đầu nào che mặt người kia
  static HUG_ABOVE = 80;          // người cao hơn hạ tới khi vai còn cao hơn vai người kia chừng ấy đơn vị — đầu người lớn trên đầu đứa bé
  static HUG_BODY = 1.5;          // … và hai thân cách nhau ít nhất chừng ấy tổng nửa bề ngang thân
  static HUG_HOLD = 1.9;           // giây ôm (lắc nhẹ hai nhịp)
  static PAT_TURN = 0.4;
  static PAT_OUT = 8; static PAT_DOWN = 17;   // vỗ vai: lòng bàn tay ở mép ngoài đầu vai người kia (đơn vị khung của họ)
  static WHISPER_TURN = 0.5;
  static WHISPER_GAP = 0.12;      // miệng dừng trước tai người nghe chừng ấy bán kính đầu — bàn tay khum nằm trong khoảng ấy, không khuất sau đầu họ
  static WHISPER_TALK = 2.0;       // giây thì thầm (miệng mấp máy)
  static BAG_TURN = 0.3;
  static CROUCH_MAX = 0.32;        // hạ người: khuỵu gối tới chừng ấy `seat` — sâu hơn thì đọc thành ngồi ghế vô hình, nên quỳ một gối
  static PAIR_UP = 1.5;             // nhìn người kia: được ngẩng hẳn (trẻ con nhìn lên người lớn đứng sát — `LOOK_UP` 0,6 chỉ tới ~19°, 1,5 tới ~48°)
  static BAG_ZOOM = 1.5;           // túi thuốc phóng to lúc trao — đọc được dấu cộng ở cảnh trung hai người
  static BAG_AT = 1.25;            // giây túi thuốc sang tay người nhận (`handOverBag` / `takeBag` cùng nhịp)
  #pair(anchor, name) {
    const other = anchor && anchor.live ? anchor.live : anchor;
    if (!(other instanceof RigSVG) || other === this) throw new Error(`[character] ${name}(other): other must be another person rig (createCharacter(...).rig), not ${other === this ? 'the same character' : JSON.stringify(typeof other)}`);
    const frame = (rig) => { const r = rig.svg.getBoundingClientRect(), u = Math.min(r.width / KHUNG.w, r.height / KHUNG.h) || 1; return { u, top: r.top + (r.height - KHUNG.h * u) / 2 }; };
    const a = frame(this), b = frame(other), s = this.s, os = other.s;
    const myX = this.centerX(), theirX = typeof anchor.centerX === 'function' ? anchor.centerX() : other.centerX();
    return {
      other, dir: theirX < myX ? -1 : 1, u: a.u, tu: b.u, myX, theirX,
      me: (p) => ({ X: myX + (p.x - KHUNG.w / 2) * a.u, Y: a.top + (p.y + (s.y || 0) + DOI_Y) * a.u }),
      them: (p) => ({ X: theirX + (p.x - KHUNG.w / 2) * b.u, Y: b.top + (p.y + (os.y || 0) + DOI_Y) * b.u }),
      back: (P) => ({ x: KHUNG.w / 2 + (P.X - myX) / a.u, y: (P.Y - a.top) / a.u - (s.y || 0) - DOI_Y }),
      backThem: (P) => ({ x: KHUNG.w / 2 + (P.X - theirX) / b.u, y: (P.Y - b.top) / b.u - (os.y || 0) - DOI_Y }),
    };
  }
  #pairSlot(other) {
    const list = this.pairList || (this.pairList = []);
    let n = list.indexOf(other);
    if (n < 0) { list.push(other); n = list.length - 1; }
    return n;
  }
  #poseGeo({ huong = this.s.huong, seat = 0, kneel = 0, lean = 0, step = 0, pitch = 0 } = {}) {
    const s = this.s, was = [s.huong, s.seat, s.kneel];
    s.huong = huong; s.seat = seat; s.kneel = kneel;
    let sh, face, hip;
    try {
      sh = { L: { x: this.#shoulderX('L'), y: this.#shoulderY() }, R: { x: this.#shoulderX('R'), y: this.#shoulderY() } };
      face = this.#faceCentre(huong); hip = { x: HONG.x, y: HONG.y + this.hangChan() + this.#lowered() };
    } finally { s.huong = was[0]; s.seat = was[1]; s.kneel = was[2]; }
    const c = Math.cos(lean * RAD), n = Math.sin(lean * RAD);
    const turn = (p) => { const dx = p.x - hip.x, dy = p.y - hip.y; return { ...p, x: hip.x + dx * c - dy * n + step, y: hip.y + dx * n + dy * c }; };
    const r = face.r, side = Math.sign(huong) || 0;
    const mouth = turn({ x: face.x + side * Math.min(1, Math.abs(huong)) * r * 0.42, y: face.y + r * 0.42 + (RigSVG.PITCH_SHIFT * this.nv.coDau + 3) * this.nv.coThan * pitch });
    return { L: turn(sh.L), R: turn(sh.R), face: { ...turn(face), r }, mouth, hip: { x: hip.x + step, y: hip.y }, lean, step,
             waist: turn({ x: HONG.x, y: hip.y - 22 * this.nv.coThan }), torso: (hip.y - sh.L.y), half: 27 * this.nv.coThan * (1 - 0.35 * Math.min(1, Math.abs(huong))) };
  }
  #lowerBy(units) {
    const nv = this.nv, perSeat = DAI.dui * nv.daiDui * nv.coChan * 0.72, kneelAll = perSeat + DAI.ong * nv.daiOng * nv.coChan * KNEEL_SHIN;
    if (units <= 2) return { seat: 0, kneel: 0, drop: 0 };
    if (units <= perSeat * RigSVG.CROUCH_MAX) { const seat = units / perSeat; return { seat, kneel: 0, drop: seat * perSeat }; }
    return { seat: 1, kneel: 1, drop: kneelAll };
  }
  #palmTo(k, p, geo) {
    const m = this.el['coTay' + k] && this.el['coTay' + k].getScreenCTM && this.el['coTay' + k].getScreenCTM(), r = this.svg.getScreenCTM && this.svg.getScreenCTM();
    const ratio = m && r && Math.hypot(r.a, r.b) ? Math.hypot(m.a, m.b) / Math.hypot(r.a, r.b) / (this.s['handZoom' + k] || 1) : this.nv.coThan;
    const sh = geo[k], hand = 10 * (Number.isFinite(ratio) && ratio > 0 ? ratio : this.nv.coThan);
    let a = this.#armTo(k, p.x, p.y, sh.x, sh.y);
    for (let n = 0; n < 2; n++) a = this.#armTo(k, p.x - Math.cos(a.dir * RAD) * hand, p.y - Math.sin(a.dir * RAD) * hand, sh.x, sh.y);
    return { bat: a.bat + (k === 'R' ? 1 : -1) * geo.lean, cang: a.cang };
  }
  static #screenGeo(rig, toScreen, geo) {
    const P = (p) => toScreen(p);
    return { L: P(geo.L), R: P(geo.R), face: { ...P(geo.face), r: geo.face.r }, mouth: P(geo.mouth), hip: P(geo.hip), waist: P(geo.waist), torso: geo.torso, half: geo.half };
  }
  highFive(other) {
    const pair = this.#pair(other, 'highFive'), o = pair.other, dir = pair.dir, t = this.tl(), s = this.s, N = this.NGHI;
    const k = this.#holdsFree(dir > 0 ? 'R' : 'L');
    let mine = this.#poseGeo({ huong: dir * RigSVG.FIVE_TURN });
    const theirs = RigSVG.#screenGeo(o, pair.them, o.#poseGeo({ huong: -dir * RigSVG.FIVE_TURN }));
    const me = RigSVG.#screenGeo(this, pair.me, mine);
    const [left, right] = dir > 0 ? [me, theirs] : [theirs, me], [lu, ru] = dir > 0 ? [pair.u, pair.tu] : [pair.tu, pair.u];
    const [lRig, rRig] = dir > 0 ? [this, o] : [o, this];
    const reachOf = (rig, unit) => (DAI.canhTay * rig.nv.daiCanhTay + DAI.cangTay * rig.nv.daiCangTay) * unit * 0.92;
    const Rl = reachOf(lRig, lu), Rr = reachOf(rRig, ru), eL = left.face.X + RigSVG.FIVE_HAIR * left.face.r * lu, eR = right.face.X - RigSVG.FIVE_HAIR * right.face.r * ru;
    const raised = (S, R, side) => ({ X: S.X + side * 0.5 * R, Y: S.Y - 0.78 * R });
    const pl = raised(left.R, Rl, 1), pr = raised(right.L, Rr, -1), wl = 1 / (Rl * Rl), wr = 1 / (Rr * Rr);
    const spot = { X: (pl.X * wl + pr.X * wr) / (wl + wr), Y: Math.max((pl.Y * wl + pr.Y * wr) / (wl + wr), (left.face.Y + right.face.Y) / 2 - RigSVG.FIVE_UP * (left.face.r * lu + right.face.r * ru) / 2) };
    if (eL < eR) spot.X = clamp(spot.X, eL, eR);
    else {
      const shortLeft = left.face.Y > right.face.Y;
      spot.X = shortLeft ? eL : eR;
    }
    for (const [S, R] of [[left.R, Rl], [right.L, Rr]]) { const dx = Math.abs(spot.X - S.X); spot.Y = Math.max(spot.Y, S.Y - Math.sqrt(Math.max(0, R * R - dx * dx))); }
    const meet = pair.back(spot), wind = pair.back({ X: spot.X - dir * 26 * pair.u, Y: spot.Y - 22 * pair.u });
    const R = (DAI.canhTay * this.nv.daiCanhTay + DAI.cangTay * this.nv.daiCangTay) * 0.9, sh0 = mine[k], dx0 = meet.x - sh0.x;
    const lowFor = (rig, geo, side, p) => {
      const reach = (DAI.canhTay * rig.nv.daiCanhTay + DAI.cangTay * rig.nv.daiCangTay) * 0.9, q = geo[side], dx = p.x - q.x;
      return p.y > q.y && Math.hypot(dx, p.y - q.y) > reach ? rig.#lowerBy(p.y - q.y - Math.sqrt(Math.max(0, reach * reach - dx * dx)) + 4) : { seat: 0, kneel: 0 };
    };
    const low = lowFor(this, mine, k, meet);
    if (low.seat) mine = this.#poseGeo({ huong: dir * RigSVG.FIVE_TURN, seat: low.seat, kneel: low.kneel });
    const hit = this.#palmTo(k, { x: meet.x + dir * 3, y: meet.y }, mine), up = this.#palmTo(k, wind, mine);
    const their0 = o.#poseGeo({ huong: -dir * RigSVG.FIVE_TURN }), theirLow = lowFor(o, their0, o.#holdsFree(dir > 0 ? 'L' : 'R'), pair.backThem(spot));
    const theirFace = theirLow.seat ? pair.them(o.#poseGeo({ huong: -dir * RigSVG.FIVE_TURN, seat: theirLow.seat, kneel: theirLow.kneel }).face) : theirs.face;
    const was = [s.seat, s.kneel];
    s.seat = low.seat; s.kneel = low.kneel;
    let head;
    try { head = this.#lookAngles(pair.back(theirFace), { huong: dir * RigSVG.FIVE_TURN, up: RigSVG.PAIR_UP }); } finally { s.seat = was[0]; s.kneel = was[1]; }
    t.set(s, { ['tay' + k]: 'xoe' }, 0.05);
    const taller = me.face.Y < theirs.face.Y - 0.3 * theirs.face.r * pair.tu, slot = taller ? this.#pairSlot(o) : 0;
    if (taller) t.to(s, { pairFront: 1, pairSlot: slot, duration: 0.02 }, 0);
    t.to(s, { huong: dir * RigSVG.FIVE_TURN, seat: low.seat, kneel: low.kneel, ['aim' + k]: 1, ['carry' + k]: 0, ['handZoom' + k]: 1.3, ['bat' + k]: up.bat, ['cang' + k]: up.cang, ...head, cuoi: 1, mieng: 0.35, mayL: 0.55, mayR: 0.55,
              duration: 0.38, ease: 'power2.out' }, 0);
    t.to(s, { ['bat' + k]: hit.bat, ['cang' + k]: hit.cang, than: N.than + dir * 3, duration: RigSVG.FIVE_AT - 0.4, ease: 'power3.in' }, 0.4);
    t.to(s, { y: -7, mieng: 0.55, duration: 0.14, ease: 'power2.out' }, RigSVG.FIVE_AT)
     .to(s, { y: 0, duration: 0.2, ease: 'power2.in' }, RigSVG.FIVE_AT + 0.14)
     .to(s, { y: -4, duration: 0.12, ease: 'power2.out' }, RigSVG.FIVE_AT + 0.42)
     .to(s, { y: 0, duration: 0.16, ease: 'power2.in' }, RigSVG.FIVE_AT + 0.54);
    t.to(s, { mieng: 0.3, than: N.than + dir * 1.5, duration: 0.4, ease: 'sine.inOut' }, RigSVG.FIVE_AT + 0.45);
    this.#khep(t, 0.5, RigSVG.FIVE_AT + RigSVG.FIVE_HOLD, taller ? { pairSlot: slot } : {});
    return t;
  }
  hug(other) {
    const pair = this.#pair(other, 'hug'), o = pair.other, dir = pair.dir, t = this.tl(), s = this.s, N = this.NGHI;
    const huong = dir * RigSVG.HUG_TURN, lean = dir * RigSVG.HUG_LEAN;
    const lowered = (rig, mine0, other0, toMine, toOther, u) => rig.#lowerBy((toOther(other0[dir > 0 ? 'L' : 'R']).Y - toMine(mine0[dir > 0 ? 'R' : 'L']).Y) / u - RigSVG.HUG_ABOVE);
    const a0 = this.#poseGeo({ huong, lean, seat: 0, kneel: 0 }), b0 = o.#poseGeo({ huong: -huong, lean: -lean, seat: 0, kneel: 0 });
    const down = lowered(this, a0, b0, pair.me, pair.them, pair.u);
    const flip = (g) => ({ L: g.R, R: g.L });            // nhìn từ phía người kia: vai phía mình là vai bên kia
    const theirDown = lowered(o, flip(b0), flip(a0), pair.them, pair.me, pair.tu);
    const seat = down.seat, kneel = down.kneel;
    const g0 = this.#poseGeo({ huong, lean, seat, kneel }), h0 = o.#poseGeo({ huong: -huong, lean: -lean, seat: theirDown.seat, kneel: theirDown.kneel });
    const f0 = pair.me(g0.face), f1 = pair.them(h0.face), rMe = g0.face.r * pair.u, rThem = h0.face.r * pair.tu;
    const close = RigSVG.HUG_CLOSE * (rMe + rThem), dyF = Math.abs(f1.Y - f0.Y);
    const bodies = RigSVG.HUG_BODY * (g0.half * pair.u + h0.half * pair.tu);
    const faceGap = Math.abs(f1.X - f0.X), centreGap = Math.abs(pair.theirX - pair.myX);
    const stepPx = clamp(Math.min((faceGap - Math.sqrt(Math.max(0, close * close - dyF * dyF))) / 2, (centreGap - bodies) / 2), -40 * Math.min(pair.u, pair.tu), 80 * Math.min(pair.u, pair.tu));
    const step = dir * stepPx / pair.u, theirStep = -dir * stepPx / pair.tu;
    const mine = this.#poseGeo({ huong, lean, step, seat, kneel });
    const theirs = RigSVG.#screenGeo(o, pair.them, o.#poseGeo({ huong: -huong, lean: -lean, step: theirStep, seat: theirDown.seat, kneel: theirDown.kneel }));
    const top = theirs.L.Y + theirs.torso * pair.tu * 0.12, low = theirs.hip.Y - theirs.torso * pair.tu * 0.18;
    const myLevel = pair.me(mine[dir > 0 ? 'R' : 'L']).Y + 10 * pair.u;
    const highY = clamp(myLevel, top, low - 20 * pair.tu), lowY = clamp(highY + theirs.torso * pair.tu * 0.38, top, low);
    const backX = theirs.hip.X + dir * theirs.half * pair.tu * 0.6;
    const far = dir > 0 ? 'R' : 'L', near = far === 'R' ? 'L' : 'R';
    const farArm = this.#palmTo(far, pair.back({ X: backX, Y: highY }), mine);
    const nearArm = this.#palmTo(near, pair.back({ X: backX - dir * theirs.half * pair.tu * 0.9, Y: lowY }), mine);
    const keep = {};
    for (const side of ['L', 'R']) if (this.holds[side] && s['item' + side] > 0.5) { t.to(s, { ['item' + side]: 0, ['carry' + side]: 0, duration: 0.15 }, 0); keep['item' + side] = 1; }
    t.to(s, { x: s.x + step, huong, seat, kneel, duration: 0.5, ease: 'power2.inOut' }, 0);
    t.to(s, { than: N.than + lean, headTurn: -dir * RigSVG.HUG_HEAD, dau: N.dau + dir * 9, dauX: dir * 3, cuoi: 0.9, mayL: 0.55, mayR: 0.55, duration: 0.45, ease: 'sine.inOut' }, 0.3);
    t.set(s, { tayL: 'mo', tayR: 'mo' }, 0.3);
    t.to(s, { aimL: 1, aimR: 1, carryL: 0, carryR: 0, ['bat' + far]: farArm.bat, ['cang' + far]: farArm.cang, ['bat' + near]: nearArm.bat, ['cang' + near]: nearArm.cang,
              duration: 0.45, ease: 'power2.out' }, 0.35);
    t.to(s, { matY: 1, cuoi: 1, duration: 0.25, ease: 'sine.inOut' }, 0.75);
    const T0 = 0.85, sway = RigSVG.HUG_HOLD / 4;
    for (let n = 0; n < 4; n++) t.to(s, { than: N.than + lean + (n % 2 ? -1 : 1) * 2.5, x: s.x + step + (n % 2 ? -1 : 1) * 2, duration: sway, ease: 'sine.inOut' }, T0 + n * sway);
    const end = T0 + RigSVG.HUG_HOLD;
    t.to(s, { matY: 0, than: N.than + lean, x: s.x + step, duration: 0.2, ease: 'sine.inOut' }, end);
    t.to(s, { x: s.x, duration: 0.5, ease: 'power2.inOut' }, end + 0.35);
    this.#khep(t, 0.5, end + 0.25, keep);
    return t;
  }
  patShoulder(other) {
    const pair = this.#pair(other, 'patShoulder'), o = pair.other, dir = pair.dir, t = this.tl(), s = this.s, N = this.NGHI;
    const huong = dir * RigSVG.PAT_TURN, k = this.#holdsFree(dir > 0 ? 'R' : 'L');
    const slot = this.#pairSlot(o);
    t.to(s, { pairFront: 1, pairSlot: slot, duration: 0.02 }, 0);
    const theirs = RigSVG.#screenGeo(o, pair.them, o.#poseGeo({ huong: 0 }));
    const shoulder = theirs[dir > 0 ? 'L' : 'R'];
    const rest = pair.back({ X: shoulder.X - dir * RigSVG.PAT_OUT * pair.tu, Y: shoulder.Y + RigSVG.PAT_DOWN * pair.tu });
    const R = (DAI.canhTay * this.nv.daiCanhTay + DAI.cangTay * this.nv.daiCangTay) * 0.9;
    const reachX = Math.abs(rest.x - this.#poseGeo({ huong, lean: dir * 3 })[k].x), step = dir * clamp(reachX - 0.75 * R, 0, 60);
    let mine = this.#poseGeo({ huong, lean: dir * 3, step }), sh = mine[k], dx = rest.x - sh.x, low = { seat: 0, kneel: 0 };
    if (rest.y > sh.y && Math.hypot(dx, rest.y - sh.y) > 0.9 * R) {
      low = this.#lowerBy(rest.y - sh.y - Math.sqrt(Math.max(0, 0.81 * R * R - dx * dx)) + 6);
      mine = this.#poseGeo({ huong, lean: dir * 3, step, seat: low.seat, kneel: low.kneel }); sh = mine[k]; dx = rest.x - sh.x;
    }
    if (rest.y < sh.y && Math.hypot(dx, rest.y - sh.y) > R && Math.abs(dx) < R) rest.y = Math.min(sh.y - Math.sqrt(R * R - dx * dx), rest.y + 55 * pair.tu / pair.u);
    if (rest.y < mine.face.y) rest.y = sh.y + 0.1 * R;
    const lift = { x: rest.x, y: rest.y - 12 };
    const on = this.#palmTo(k, rest, mine), up = this.#palmTo(k, lift, mine);
    const head = this.#lookAngles(pair.back(theirs.face), { huong, up: RigSVG.PAIR_UP });
    const keep = this.holds[k] && s['item' + k] > 0.5 ? { ['item' + k]: 1 } : {};
    if (keep['item' + k]) t.to(s, { ['item' + k]: 0, ['carry' + k]: 0, duration: 0.15 }, 0);
    t.set(s, { ['tay' + k]: 'mo' }, 0.1);
    t.to(s, { x: s.x + step, seat: low.seat, kneel: low.kneel, huong, than: N.than + dir * 3, ['aim' + k]: 1, ['carry' + k]: 0, ['bat' + k]: up.bat, ['cang' + k]: up.cang, ...head,
              cuoi: 0.25, mayL: 0.8, mayR: 0.8, dau: N.dau + dir * 6, duration: 0.5, ease: 'power2.inOut' }, 0);
    t.to(s, { ['bat' + k]: on.bat, ['cang' + k]: on.cang, duration: 0.3, ease: 'power2.inOut' }, 0.5);
    for (let n = 0; n < 2; n++) {
      const at = 1.15 + n * 0.85;
      t.to(s, { ['bat' + k]: up.bat, ['cang' + k]: up.cang, duration: 0.25, ease: 'sine.out' }, at)
       .to(s, { ['bat' + k]: on.bat, ['cang' + k]: on.cang, duration: 0.25, ease: 'sine.in' }, at + 0.25);
    }
    t.to(s, { cuoi: 0.45, mieng: 0.08, duration: 0.4, ease: 'sine.inOut' }, 2.0);
    this.blinkTo = 0; this.#chop(t, 1.6);
    this.#khep(t, 0.5, 3.0, { ...keep, pairSlot: slot });
    if (step) t.to(s, { x: s.x, duration: 0.5, ease: 'power2.inOut' }, 3.0);
    return t;
  }
  whisper(other) {
    const pair = this.#pair(other, 'whisper'), o = pair.other, dir = pair.dir, t = this.tl(), s = this.s, N = this.NGHI;
    const plan = RigSVG.#whisperPlan(this, o, pair, true), k = this.#holdsFree(dir > 0 ? 'R' : 'L');
    const slot = this.#pairSlot(o);
    t.to(s, { pairFront: 1, pairSlot: slot, duration: 0.02 }, 0);
    const mine = this.#poseGeo({ huong: plan.huong, lean: plan.lean, step: plan.step, seat: plan.seat, kneel: plan.kneel, pitch: plan.pitch });
    const mouth = mine.mouth, cup = this.#palmTo(k, { x: mouth.x + dir * mine.face.r * 0.3, y: mouth.y + mine.face.r * 0.1 }, mine);
    const keep = this.holds[k] && s['item' + k] > 0.5 ? { ['item' + k]: 1 } : {};
    if (keep['item' + k]) t.to(s, { ['item' + k]: 0, ['carry' + k]: 0, duration: 0.15 }, 0);
    t.set(s, { ['tay' + k]: 'xoe' }, 0.15);
    t.to(s, { x: s.x + plan.step, huong: plan.huong, seat: plan.seat, kneel: plan.kneel, than: N.than + plan.lean, y: plan.rise, headPitch: plan.pitch, dau: N.dau + dir * 4,
              nhinX: dir * 2.4, nhinY: 0.6, mayL: 0.7, mayR: 0.7, cuoi: 0.2, duration: 0.55, ease: 'power2.inOut' }, 0);
    t.to(s, { ['aim' + k]: 1, ['carry' + k]: 0, ['bat' + k]: cup.bat, ['cang' + k]: cup.cang, duration: 0.45, ease: 'power2.out' }, 0.15);
    const T0 = 0.6, talk = RigSVG.WHISPER_TALK;
    t.to(s, { chum: 0.35, duration: 0.15 }, T0);
    for (let n = 0, at = T0; at < T0 + talk - 0.15; n++, at += 0.17) t.to(s, { mieng: n % 2 ? 0.06 : 0.22 + 0.06 * ((n * 7) % 3) / 2, duration: 0.17, ease: 'sine.inOut' }, at);
    t.to(s, { mieng: 0, chum: 0, duration: 0.15 }, T0 + talk - 0.1);
    t.to(s, { nhinX: -dir * 2, duration: 0.2 }, T0 + 0.9).to(s, { nhinX: dir * 2.4, duration: 0.2 }, T0 + 1.3);
    const end = T0 + talk, theirFace = RigSVG.#screenGeo(o, pair.them, o.#poseGeo({ huong: -dir * 0.3 })).face;
    const look = this.#lookAngles(pair.back(theirFace), { huong: dir * 0.45, up: RigSVG.PAIR_UP });
    t.to(s, { x: s.x, seat: s.seat, kneel: s.kneel, than: N.than, y: 0, huong: dir * 0.45, ...look, dau: N.dau, cuoi: 0.9, mayL: 0.55, mayR: 0.55, ['aim' + k]: 0,
              ['bat' + k]: this.#restArm(k)[0], ['cang' + k]: this.#restArm(k)[1], duration: 0.5, ease: 'power2.inOut' }, end);
    t.to(s, { dauY: 6, duration: 0.2, ease: 'power2.out' }, end + 0.6).to(s, { dauY: 0, duration: 0.25, ease: 'power2.inOut' }, end + 0.8);
    this.#khep(t, 0.45, end + 1.25, { ...keep, pairSlot: slot });
    return t;
  }
  hearWhisper(source) {
    const pair = this.#pair(source, 'hearWhisper'), o = pair.other, dir = pair.dir, t = this.tl(), s = this.s, N = this.NGHI;
    const plan = RigSVG.#whisperPlan(o, this, pair, false);
    t.to(s, { huong: plan.listenHuong, seat: plan.listenSeat, kneel: plan.listenKneel, than: N.than + plan.listenLean, dau: N.dau - dir * 7, headTurn: 0, nhinX: dir * 2.6, nhinY: 0.4,
              mayL: 0.75, mayR: 0.75, cuoi: 0.1, mieng: 0, duration: 0.55, ease: 'power2.inOut' }, 0);
    const T0 = 0.6, end = T0 + RigSVG.WHISPER_TALK;
    this.#chop(t, T0 + 1.0);
    const theirFace = RigSVG.#screenGeo(o, pair.them, o.#poseGeo({ huong: -dir * 0.45 })).face;
    const look = this.#lookAngles(pair.back(theirFace), { huong: dir * 0.3, up: RigSVG.PAIR_UP });
    t.to(s, { huong: dir * 0.3, seat: s.seat, kneel: s.kneel, than: N.than, dau: N.dau, ...look, matY: -0.15, mayL: 1, mayR: 1, mieng: 0.5, chum: 0.5, cuoi: 0.3, duration: 0.4, ease: 'back.out(1.6)' }, end);
    t.to(s, { mieng: 0.2, chum: 0, cuoi: 1, matY: 0.1, mayL: 0.55, mayR: 0.55, duration: 0.35, ease: 'sine.inOut' }, end + 0.45);
    for (let n = 0; n < 2; n++) t.to(s, { dauY: 7, duration: 0.17, ease: 'power2.out' }, end + 0.55 + n * 0.38).to(s, { dauY: 0, duration: 0.2, ease: 'power2.inOut' }, end + 0.72 + n * 0.38);
    this.#khep(t, 0.45, end + 1.25);
    return t;
  }
  static #whisperPlan(talker, listener, pair, fromTalker) {
    const dir = fromTalker ? pair.dir : -pair.dir;                 // người nghe ở bên nào của người nói
    const uT = fromTalker ? pair.u : pair.tu, uL = fromTalker ? pair.tu : pair.u;
    const toScreenT = fromTalker ? pair.me : pair.them, toScreenL = fromTalker ? pair.them : pair.me;
    const huong = dir * RigSVG.WHISPER_TURN, listenHuong = -dir * 0.12, lean = dir * 10, listenLean = -dir * 3;
    const earOf = (g) => toScreenL({ x: g.face.x - dir * g.face.r * 0.88, y: g.face.y + g.face.r * 0.12 });
    const mouth = toScreenT(talker.#poseGeo({ huong, lean }).mouth), ear = earOf(listener.#poseGeo({ huong: listenHuong, lean: listenLean }));
    const dy = ear.Y - mouth.Y;                                    // > 0: tai thấp hơn miệng (người nói cao hơn)
    let low = { seat: 0, kneel: 0, drop: 0 }, listenLow = { seat: 0, kneel: 0, drop: 0 }, rise = 0;
    if (dy > 0) low = talker.#lowerBy(dy / uT - 4);
    else if (dy < 0) { listenLow = listener.#lowerBy(-dy / uL - 4); rise = -clamp((-dy - listenLow.drop * uL) / uT, 0, 6); }
    const left = (dy - low.drop * uT + listenLow.drop * uL) / uT + rise;
    const pitch = clamp(left / 30, -0.4, 0.8);
    const tall2 = talker.#poseGeo({ huong, lean, seat: low.seat, kneel: low.kneel, pitch });
    const heard2 = listener.#poseGeo({ huong: listenHuong, lean: listenLean, seat: listenLow.seat, kneel: listenLow.kneel });
    const mouth2 = toScreenT(tall2.mouth), ear2 = earOf(heard2);
    const want = ear2.X - dir * tall2.face.r * RigSVG.WHISPER_GAP * uT, step = dir * clamp(dir * (want - mouth2.X) / uT, -40, 60);
    return { huong, lean, seat: low.seat, kneel: low.kneel, rise, pitch, step, listenHuong, listenLean, listenSeat: listenLow.seat, listenKneel: listenLow.kneel };
  }
  handOverBag(other) {
    const s = this.s, k = ['R', 'L'].find((side) => this.holds[side] && s['item' + side] > 0.5 && this.#isBag(side));
    if (!k) throw new Error('[character] handOverBag: this character is not holding a medicine bag — createCharacter(host, { id, items: { R: "bag" } })');
    const pair = this.#pair(other, 'handOverBag'), dir = pair.dir, t = this.tl(), N = this.NGHI, o = k === 'R' ? 'L' : 'R';
    const spot = RigSVG.#bagSpot(this, pair.other, pair, true), mine = this.#poseGeo({ huong: dir * RigSVG.BAG_TURN, lean: dir * 3 });
    const hold = this.#palmTo(k, spot.handle, mine), out = this.#palmTo(k, { x: spot.handle.x - dir * 14, y: spot.handle.y + 6 }, mine), under = this.#palmTo(o, spot.giverBase, mine);
    const head = this.#lookAngles(spot.otherFace, { huong: dir * RigSVG.BAG_TURN, up: RigSVG.PAIR_UP });
    t.set(s, { ['tay' + o]: 'xoe' }, 0.2);
    t.to(s, { huong: dir * RigSVG.BAG_TURN, than: N.than + dir * 3, aimL: 1, aimR: 1, carryL: 0, carryR: 0, ['bat' + k]: out.bat, ['cang' + k]: out.cang, ['bat' + o]: under.bat, ['cang' + o]: under.cang,
              ['itemZoom' + k]: RigSVG.BAG_ZOOM, ...head, cuoi: 0.8, mayL: 0.5, mayR: 0.5, duration: 0.5, ease: 'power2.inOut' }, 0);
    t.to(s, { ['bat' + k]: hold.bat, ['cang' + k]: hold.cang, duration: 0.35, ease: 'power2.out' }, 0.5);
    t.to(s, { ['item' + k]: 0, duration: 0.06 }, RigSVG.BAG_AT);                  // túi sang tay người kia (cùng chỗ trên màn hình)
    t.set(s, { ['tay' + k]: 'mo' }, RigSVG.BAG_AT + 0.05);
    t.to(s, { dauY: 6, cuoi: 1, duration: 0.2, ease: 'power2.out' }, RigSVG.BAG_AT + 0.45).to(s, { dauY: 0, duration: 0.25, ease: 'power2.inOut' }, RigSVG.BAG_AT + 0.65);
    this.#khep(t, 0.5, RigSVG.BAG_AT + 0.35, { ['item' + k]: 0, itemZoomL: 1, itemZoomR: 1 });
    return t;
  }
  takeBag(giver) {
    const s = this.s, k = ['R', 'L'].find((side) => this.holds[side] && s['item' + side] <= 0.5 && this.#isBag(side));
    if (!k) throw new Error('[character] takeBag: this character has no put-away medicine bag to receive — createCharacter(host, { id, items: { R: "bag" }, itemsHidden: true })');
    const pair = this.#pair(giver, 'takeBag'), dir = pair.dir, t = this.tl(), N = this.NGHI, o = k === 'R' ? 'L' : 'R';
    const spot = RigSVG.#bagSpot(pair.other, this, pair, false), mine = this.#poseGeo({ huong: dir * RigSVG.BAG_TURN, lean: dir * 2 });
    const reach = this.#palmTo(k, { x: spot.handle.x - dir * 16, y: spot.handle.y + 4 }, mine), hold = this.#palmTo(k, spot.handle, mine), under = this.#palmTo(o, spot.takerBase, mine);
    const head = this.#lookAngles(spot.otherFace, { huong: dir * RigSVG.BAG_TURN, up: RigSVG.PAIR_UP });
    t.set(s, { ['tay' + k]: 'mo', ['tay' + o]: 'xoe', ['carry' + k]: 0 }, 0);
    t.to(s, { huong: dir * RigSVG.BAG_TURN, than: N.than + dir * 2, aimL: 1, aimR: 1, carryL: 0, carryR: 0, ['bat' + k]: reach.bat, ['cang' + k]: reach.cang, ...head,
              cuoi: 0.7, mayL: 0.55, mayR: 0.55, duration: 0.5, ease: 'power2.inOut' }, 0.25);
    t.to(s, { ['bat' + k]: hold.bat, ['cang' + k]: hold.cang, ['bat' + o]: under.bat, ['cang' + o]: under.cang, duration: 0.35, ease: 'power2.out' }, 0.75);
    const handScale = (rig, side) => { const m = rig.el['coTay' + side].getScreenCTM(); return m ? Math.hypot(m.a, m.b) : 1; };
    const giverSide = ['R', 'L'].find((side) => pair.other.holds[side] && pair.other.#isBag(side)) || 'R';
    t.set(s, { ['tay' + k]: 'nam', ['itemZoom' + k]: RigSVG.BAG_ZOOM * handScale(pair.other, giverSide) / (handScale(this, k) || 1) }, RigSVG.BAG_AT);
    t.to(s, { ['item' + k]: 1, duration: 0.06 }, RigSVG.BAG_AT);
    t.to(s, { dauY: 7, cuoi: 1, mieng: 0.15, duration: 0.2, ease: 'power2.out' }, RigSVG.BAG_AT + 0.85).to(s, { dauY: 0, mieng: 0, duration: 0.25, ease: 'power2.inOut' }, RigSVG.BAG_AT + 1.05);
    this.#khep(t, 0.6, RigSVG.BAG_AT + 0.35, { ['item' + k]: 1, itemZoomL: 1, itemZoomR: 1 });
    return t;
  }
  #isBag(side) {
    const item = this.el && this.el['item' + side];
    return !!(item && item.querySelector && item.querySelector('[data-bag]'));
  }
  static #bagSpot(giver, taker, pair, fromGiver) {
    const dirGT = fromGiver ? pair.dir : -pair.dir;                // người nhận ở bên nào của người đưa
    const uG = fromGiver ? pair.u : pair.tu, uT = fromGiver ? pair.tu : pair.u;
    const G = RigSVG.#screenGeo(giver, fromGiver ? pair.me : pair.them, giver.#poseGeo({ huong: dirGT * RigSVG.BAG_TURN, lean: dirGT * 3 }));
    const T = RigSVG.#screenGeo(taker, fromGiver ? pair.them : pair.me, taker.#poseGeo({ huong: -dirGT * RigSVG.BAG_TURN, lean: -dirGT * 2 }));
    const reachG = (DAI.canhTay * giver.nv.daiCanhTay + DAI.cangTay * giver.nv.daiCangTay) * uG, reachT = (DAI.canhTay * taker.nv.daiCanhTay + DAI.cangTay * taker.nv.daiCangTay) * uT;
    const sg = G[dirGT > 0 ? 'R' : 'L'], st = T[dirGT > 0 ? 'L' : 'R'];
    let X = sg.X + (st.X - sg.X) * reachG / (reachG + reachT), Y = Math.max(sg.Y, st.Y) + 0.18 * Math.min(reachG, reachT);
    for (const [q, R] of [[st, reachT * 0.65], [sg, reachG * 0.85], [st, reachT * 0.65]]) {
      const dx = X - q.X, dy = Y - q.Y, d = Math.hypot(dx, dy);
      if (d > R) { X = q.X + dx * R / d; Y = q.Y + dy * R / d; }
    }
    const bottom = Y + 38 * RigSVG.BAG_ZOOM * Math.min(uG, uT);
    const back = pair.back;
    return { handle: back({ X, Y }), giverBase: back({ X: X - dirGT * 7 * uG, Y: bottom }), takerBase: back({ X: X + dirGT * 7 * uT, Y: bottom }),
             otherFace: back(fromGiver ? T.face : G.face) };
  }
  notify(text = 'Thông báo mới', hold = 1.8, { side = 'auto' } = {}) {
    const t = this.tl(), s = this.s, N = this.NGHI, k = this.#phoneHand(side);
    if (!(this.holds[k] && s['item' + k] > 0.5 && this.el['item' + k].querySelector('[data-back]'))) throw new Error('[character] notify: the character is not holding a phone — give it one: createCharacter(host, { id, items: { R: "phone" } })');
    const lines = Array.isArray(text) ? text.map(String) : RigSVG.#noteLines(String(text));
    this.noted = { side: k };
    const [first, second] = [...this.el.note.querySelectorAll('text')];
    first.textContent = (lines[0] || '').slice(0, 30); second.textContent = (lines[1] || '').slice(0, 30);
    for (let n = 0; n < 6; n++) t.to(s, { ['itemTilt' + k]: n % 2 ? -7 : 7, duration: 0.05, ease: 'none' }, n * 0.05);
    t.to(s, { ['itemTilt' + k]: 0, duration: 0.05 }, 0.3);
    t.to(s, { note: 1, duration: 0.3, ease: 'back.out(1.8)' }, 0.25);
    t.to(s, { nhinY: 2.2, nhinX: k === 'L' ? -1.2 : 1.2, dauY: 4, mayL: 0.8, mayR: 0.8, cuoi: 0.9, duration: 0.3, ease: 'power2.out' }, 0.3);
    t.to(s, { nhinY: 0, nhinX: 0, dauY: 0, duration: 0.3, ease: 'sine.inOut' }, 0.6 + hold * 0.6);
    t.to(s, { note: 0, duration: 0.25, ease: 'power2.in' }, 0.55 + hold);
    this.#khep(t, 0.4, 0.8 + hold);
    return t;
  }
  static #noteLines(text) {
    if (text.length <= 24) return [text, ''];
    const mark = text.search(/[:\-–] /);
    if (mark > 6 && mark < 30) return [text.slice(0, mark + 1).trim(), text.slice(mark + 1).trim()];
    const cut = text.lastIndexOf(' ', 24);
    return cut > 8 ? [text.slice(0, cut), text.slice(cut + 1)] : [text.slice(0, 24), text.slice(24)];
  }
  throwBall(direction = 'right', distance = 420) {
    const t = this.tl(), s = this.s, N = this.NGHI, dir = direction === 'left' ? -1 : 1, m = dir;
    const k = this.#holdsFree(dir > 0 ? 'R' : 'L');
    if (this.holds[k] && s['item' + k] > 0.5) return this.#headGesture(t, 2, -5);
    this.thrown = { dir, distance, x0: s.x + VAI[k].x + dir * 10, y0: VAI[k].y - 40, apex: 110 };
    this.#stage(t, [k]);
    t.set(s, { ['tay' + k]: 'nam' }, 0.05);
    t.to(s, { ['bat' + k]: -40, ['cang' + k]: -70, than: N.than + m * 4, dau: N.dau + m * 4, nhinX: m * 2, cuoi: 0.8, duration: 0.35, ease: 'power2.out' }, 0);
    t.to(s, { ['bat' + k]: 150, ['cang' + k]: 10, than: N.than - m * 5, duration: 0.18, ease: 'power3.in' }, 0.4);
    t.set(s, { ['tay' + k]: 'xoe' }, 0.55);
    t.fromTo(s, { ball: 0.001 }, { ball: 1, duration: 1.1, ease: 'none', immediateRender: false }, 0.55);
    t.to(s, { ['bat' + k]: 95, ['cang' + k]: 0, nhinX: m * 3, nhinY: -0.6, cuoi: 1, duration: 0.3, ease: 'power2.out' }, 0.6);
    this.#khep(t, 0.45, 1.7);
    return t;
  }
  #drawRope40() {
    const g = this.el && this.el.rope, pet = this.tugPet40;
    if (!g) return;
    const off = () => { g.style.display = 'none'; };
    if (!pet || this.s.rope < 0.5 || !pet.el || !pet.el.dau || typeof pet.ropeEnd !== 'function' || !this.svg.getScreenCTM) return off();
    const hand = this.el['coTay' + this.tugHand40], toRoot = this.svg.getScreenCTM(), handCTM = hand && hand.getScreenCTM(), end = pet.ropeEnd();
    if (!toRoot || !handCTM || !end) return off();
    const inverse = toRoot.inverse(), a = new DOMPoint(0, 14).matrixTransform(handCTM).matrixTransform(inverse), b = new DOMPoint(end.x, end.y).matrixTransform(inverse);
    const petCTM = pet.svg.getScreenCTM(), w = clamp(7 * (petCTM && toRoot.a ? petCTM.a / toRoot.a : 1), 3.2, 8), len = Math.hypot(b.x - a.x, b.y - a.y) || 1;
    const ux = (b.x - a.x) / len, uy = (b.y - a.y) / len, tail = { x: a.x - ux * 9, y: a.y - uy * 9 };        // đuôi dây thò ra sau bàn tay
    const d = `M ${tail.x.toFixed(1)} ${tail.y.toFixed(1)} L ${b.x.toFixed(1)} ${b.y.toFixed(1)}`, [base, top, twist, knot] = g.children;
    base.setAttribute('d', d); base.setAttribute('stroke-width', w.toFixed(1));
    top.setAttribute('d', d); top.setAttribute('stroke-width', (w * 0.68).toFixed(1));
    twist.setAttribute('d', d); twist.setAttribute('stroke-width', (w * 0.7).toFixed(1)); twist.setAttribute('stroke-dasharray', `${(w * 0.25).toFixed(1)} ${(w * 1.1).toFixed(1)}`);
    knot.setAttribute('cx', tail.x.toFixed(1)); knot.setAttribute('cy', tail.y.toFixed(1)); knot.setAttribute('r', (w * 0.7).toFixed(1));
    g.style.display = '';
  }
  pull40Probe() {
    const e = this.el, pet = this.tugPet40, on = !!(e && e.rope && e.rope.style.display !== 'none' && pet && pet.ropeEnd);
    const path = on ? e.rope.firstElementChild : null, d = path ? (path.getAttribute('d') || '').match(/-?[\d.]+/g) : null;
    const toScreen = (x, y) => { const m = this.svg.getScreenCTM(), q = new DOMPoint(x, y).matrixTransform(m); return { x: q.x, y: q.y }; };
    const hand = on ? e['coTay' + this.tugHand40] : null, m = hand && hand.getScreenCTM(), grip = m ? new DOMPoint(0, 14).matrixTransform(m) : null;
    return { rope: on ? path : null, from: d && d.length >= 4 ? toScreen(+d[0], +d[1]) : null, to: d && d.length >= 4 ? toScreen(+d[2], +d[3]) : null,
             hand: grip ? { x: grip.x, y: grip.y } : null, mouth: on ? pet.ropeEnd() : null };
  }
  pullToy(pet, hold = 2.4) {
    if (!pet || pet instanceof RigSVG || typeof pet.tugPlan !== 'function' || !pet.el || !pet.el.dau) throw new Error('[character] pullToy(pet): pet must be a dog rig (createPet(...).rig) — it does tugOfWar(person) at the same time');
    const t = this.tl(), s = this.s, N = this.NGHI, h = clamp(+hold || 2.4, 1, 8), plan = pet.tugPlan(this, h);
    const Pet = pet.constructor, R = Pet.TUG_ROPE, half = Pet.TUG_HALF, side = plan.side;
    const sv = this.svg.getBoundingClientRect(), unit = Math.min(sv.width / KHUNG.w, sv.height / KHUNG.h) || 1;
    const A = { x: s.x + HONG.x - side * R.reach * KHUNG.h * 0.96, y: s.y + DOI_Y + HONG.y + 95 };
    const reach = this.#reachLow(A, null, 'body', 0.5), { k, crouch } = reach, dxB = plan.swing.dx / unit, dyB = plan.swing.dy / unit;
    const arms = { A: reach, B: reach.solve(reach.tx + dxB, reach.ty + dyB) };
    this.tugPet40 = pet; this.tugHand40 = k;
    pet.ropeHolders40 = pet.ropeHolders40 || new Set(); pet.ropeHolders40.add(this);
    if (!pet.onDraw || !pet.onDraw.rope40) {
      const before = pet.onDraw, draw = () => { if (before) before(); for (const who of pet.ropeHolders40) who.#drawRope40(); };
      draw.rope40 = true; pet.onDraw = draw;
    }
    const at0 = Math.max(0, plan.lead - 0.7), end = plan.lead + Math.max(2, Math.round(h / half)) * half, away = (phase) => (phase === 'A' ? side * 3.5 : -side * 4.5);
    t.to(s, { ['aim' + k]: 1, duration: 0.3, ease: 'sine.inOut' }, at0);
    t.set(s, { ['tay' + k]: 'nam' }, at0 + 0.02);
    if (crouch) t.to(s, { seat: crouch, duration: 0.45, ease: 'power2.inOut' }, at0);
    t.to(s, { ['bat' + k]: arms.A.upper, ['cang' + k]: arms.A.fore, than: N.than + away('A'), dau: N.dau + away('A') * 0.6, dauY: 6, nhinX: -side * 2.4, nhinY: 2.2, cuoi: 0.9, mieng: 0.2, mayL: 0.5, mayR: 0.5, duration: 0.5, ease: 'power2.out' }, at0);
    t.set(s, { rope: 1 }, plan.lead);
    for (let i = 0, n = Math.max(2, Math.round(h / half)); i < n; i++) {
      const ph = i % 2 ? 'B' : 'A';
      t.to(s, { ['bat' + k]: arms[ph].upper, ['cang' + k]: arms[ph].fore, than: N.than + away(ph), dau: N.dau + away(ph) * 0.6, duration: half, ease: 'sine.inOut' }, plan.lead + i * half);
    }
    t.set(s, { rope: 0 }, end);
    this.#khep(t, 0.5, end);
    return t;
  }
  kneel() {
    const t = this.tl(), s = this.s;
    t.to(s, { dauY: 4, nhinY: 1.6, cuoi: 0.9, duration: 0.3, ease: 'power2.in' }, 0);
    this.#khep(t, 0.6, 0.05, { seat: 1, kneel: 1 });
    return t;
  }
  carry(pet) {
    if (!pet || !pet.svg || typeof pet.apDung !== 'function' || !pet.el || !pet.el.dau || pet instanceof RigSVG) throw new Error('[character] carry(pet): pet must be a pet rig (createPet(...).rig)');
    if (this.carried && this.carried.pet !== pet && this.s.om >= 0.5) throw new Error('[character] carry: already carrying another pet — putDown() first');
    const t = this.tl(), s = this.s, N = this.NGHI;
    RigSVG.#homePet(pet);
    const inv = this.svg.getScreenCTM().inverse(), r = pet.svg.getBoundingClientRect();
    const a = new DOMPoint(r.left, r.top).matrixTransform(inv), b = new DOMPoint(r.right, r.bottom).matrixTransform(inv);
    const reach = this.#reachLow(pet, null, 'body');
    const vb = pet.svg.viewBox && pet.svg.viewBox.baseVal, walked = vb && vb.width ? (pet.s.x || 0) / vb.width : 0;
    const head = pet.el.dau ? pet.el.dau.getBoundingClientRect() : r, middle = r.width ? clamp((head.left + head.width / 2 - r.left) / r.width - walked, 0.1, 0.9) : 0.5;
    this.#holdEntry(t, { pet, host: pet.host || pet.svg.parentNode, attrs: pet.homeAttrs || ['x', 'y', 'width', 'height'].map((name) => [name, pet.svg.getAttribute(name)]),
                     from: { x: a.x, y: a.y, w: b.x - a.x, h: b.y - a.y }, reach, at: s.x, middle, facing: s.huong });
    const other = reach.k === 'L' ? 'R' : 'L';
    this.#leanTo(t, reach, 'xoe');
    t.to(s, { ['bat' + other]: reach.bend ? -reach.bend : reach.upper * 0.6, ['cang' + other]: -40, ['tay' + other]: 'xoe', duration: 0.45, ease: 'power2.out' }, 0);
    t.set(s, { om: 1 }, 0.5);                                                              // hai tay đã chạm: con vật vào tay
    const turnKeep = s.seat >= 0.5 && Math.abs(s.huong) > 0.02 ? Math.sign(s.huong) * 0.22 : 0;
    t.to(s, { omRise: 1, huong: turnKeep, seat: s.seat >= 0.5 ? s.seat : N.seat, than: N.than, dau: N.dau, dauY: 3, nhinX: 0, nhinY: 1.8, cuoi: 1, duration: 0.6, ease: 'sine.inOut' }, 0.55);
    this.#khep(t, 0.4, 1.15, { om: 1, omRise: 1, huong: turnKeep });
    return t;
  }
  putDown() {
    const t = this.tl(), s = this.s, c = this.carried;
    if (!c || s.om < 0.5) throw new Error('[character] putDown: the character is not carrying a pet — carry(pet) first');
    if (Math.abs(s.x - c.at) > 20) throw new Error('[character] putDown: the character walked away from where it picked the pet up — walk back first (the pet goes back to its own spot)');
    const { reach } = c, other = reach.k === 'L' ? 'R' : 'L';
    t.to(s, { ['bat' + reach.k]: reach.upper, ['cang' + reach.k]: reach.fore, ['bat' + other]: reach.bend ? -reach.bend : reach.upper * 0.6, ['cang' + other]: -40, duration: 0.02 }, 0);
    t.set(s, { tayL: 'xoe', tayR: 'xoe' }, 0.02);
    t.to(s, { omHome: 1, duration: 0.02 }, 0);                                             // hạ về chỗ nhà (xem `#placeCarried`)
    if (reach.crouch) t.to(s, { seat: reach.crouch, duration: 0.5, ease: 'power2.inOut' }, 0);
    t.to(s, { omRise: 0, dauY: 7, nhinY: 2.4, duration: 0.55, ease: 'sine.inOut' }, 0);
    t.to(s, { huong: c.facing, duration: 0.5, ease: 'sine.inOut' }, 0);                    // quay lại hướng lúc bế lên
    t.set(s, { om: 0 }, 0.6);                                                              // con vật về chỗ của nó
    this.#khep(t, 0.45, 0.65, { om: 0, omRise: 0, omHome: 0, huong: c.facing });
    return t;
  }
  ride() {
    const t = this.tl(), s = this.s, side = s.huong < -0.1 ? -1 : 1;
    t.to(s, { dauY: 2, cuoi: 0.6, duration: 0.25, ease: 'power2.in' }, 0);
    this.#khep(t, 0.55, 0.05, { ride: 1, seat: 0, kneel: 0, huong: side });
    return t;
  }
  getOff() {
    const t = this.tl(), s = this.s;
    t.to(s, { dauY: 2.5, duration: 0.2, ease: 'power2.in' }, 0);
    this.#khep(t, 0.55, 0.05, { ride: 0 });
    return t;
  }
  rideSeatY() {
    const nv = this.nv;
    return HONG.y + DOI_Y + this.hangChan() + DAI.dui * nv.daiDui * nv.coChan + 13 * nv.dayChan * nv.coChan;
  }
  sitDown() {
    const t = this.tl(), s = this.s;
    t.to(s, { dauY: 2.5, than: 0, duration: 0.25, ease: 'power2.in' }, 0);
    this.#khep(t, 0.5, 0.05, { seat: 1 });
    return t;
  }
  standUp() {
    const t = this.tl(), s = this.s;
    t.to(s, { dauY: 2.5, duration: 0.2, ease: 'power2.in' }, 0);
    this.#khep(t, s.kneel > 0.5 ? 0.65 : 0.5, 0.05, { seat: 0, kneel: 0 });
    return t;
  }
  sit(hold = 2) {
    const t = this.tl(), s = this.s;
    t.to(s, { seat: 1, than: 0, dauY: 1.5, duration: 0.45, ease: 'power2.inOut' }, 0);
    t.to(s, { batL: 14, batR: 14, cangL: -38, cangR: -38, cuoi: 0.6, duration: 0.4, ease: 'power2.out' }, 0.15);   // hai tay đặt lên đùi
    for (let a = 0.6; a < 0.45 + hold - 0.3; a += 2.4) this.#chop(t, a + 0.5);
    this.#khep(t, 0.5, 0.45 + hold);
    return t;
  }
  walk(buoc = 4, quang = 0) {
    const t = this.tl(), s = this.s, chieu = quang < 0 ? -1 : 1;
    if (quang && Math.abs(quang) <= RigSVG.SIDESTEP) {
      const x0 = s.x, steps = 2, h = 0.36;
      let at = 0;
      for (let i = 0; i < steps; i++) at = this.#dam(t, at, h, (i % 2 ? 'L' : 'R') , 0, 0.6);
      t.to(s, { x: x0 + quang, duration: at, ease: 'sine.inOut' }, 0);
      this.#khep(t, 0.3, at, { x: x0 + quang });
      return t;
    }
    t.to(s, { huong: chieu, cuoi: 0.5, duration: 0.4, ease: 'power2.inOut' }, 0);   // xoay người rồi mới bước
    if (quang) {
      const x0 = s.x, d = this.#doBuoc(Math.abs(quang), true, true);
      const at = this.#di(t, 0.14, d.buoc, 0.46, { kA: d.kA, chieu, x: (b) => x0 + chieu * d.x(b) });
      this.#khep(t, 0.45, at, { x: x0 + quang });
    } else {
      const at = this.#di(t, 0.14, buoc, 0.46);
      this.#khep(t, 0.45, at);
    }
    return t;
  }
  #offstage(dir) {
    const frame = this.svg.getBoundingClientRect();
    const scale = Math.min(frame.width / KHUNG.w, frame.height / KHUNG.h);
    if (!(scale > 0)) return 300;                                   // chưa có kích thước (chưa gắn vào trang)
    const stage = (this.svg.closest('[data-composition-id]') || this.svg.ownerDocument.documentElement).getBoundingClientRect();
    const centre = frame.left + frame.width / 2;
    return clamp((dir > 0 ? stage.right - centre : centre - stage.left) / scale + 80, 270, 700);
  }
  enter(from = 'left', distance = null) {
    const t = this.tl(), s = this.s, chieu = from === 'right' ? -1 : 1;
    const far = distance > 0 ? distance : this.#offstage(-chieu), x0 = -far * chieu;
    const d = this.#doBuoc(far, false, true);              // vào khung khi đang đi, dừng lại ở giữa
    t.set(s, { x: x0, mo: 1, cuoi: 0.5, huong: chieu }, 0);
    const at = this.#di(t, 0, d.buoc, 0.42, { vao: false, kA: d.kA, chieu, x: (b) => x0 + chieu * d.x(b) });
    const shown = { get v() { return 0; }, set v(v) { s.mo = Math.min(1, v * at / 0.2); s.huong = chieu; s.seat = 0; } };    // hiện dần trong 0,2 s đầu
    t.to(shown, { v: 1, duration: at, ease: 'none' }, 0);
    this.#khep(t, 0.45, at, { x: 0, huong: 0, seat: 0, itemL: this.NGHI.itemL, itemR: this.NGHI.itemR });
    return t;
  }
  exit(to = 'right', distance = null) {
    const t = this.tl(), s = this.s, chieu = to === 'left' ? -1 : 1, x0 = s.x;
    const end = chieu * (distance > 0 ? distance : this.#offstage(chieu)), far = Math.max(60, (end - x0) * chieu);
    const d = this.#doBuoc(far, true, false);              // nhấc chân bước đi, ra khỏi khung khi vẫn đang đi
    t.to(s, { huong: chieu, cuoi: 0.6, duration: 0.35, ease: 'power2.inOut' }, 0);
    const at = this.#di(t, 0.1, d.buoc, 0.42, { ra: false, kA: d.kA, chieu, x: (b) => x0 + chieu * d.x(b) });
    t.to(s, { mo: 0, duration: 0.25 }, at - 0.25);
    this.#khep(t, 0.25, at, { x: x0 + chieu * far, mo: 0, huong: chieu });   // khép tư thế nhưng vẫn ở ngoài khung và ẩn
    return t;
  }
  #soAm(text, dur) {
    if (!text) return Math.max(4, Math.round(dur / 0.14));
    let n = 0;
    for (const tieng of text.trim().split(/\s+/)) {
      const tron = tieng.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/gi, 'd').toLowerCase();
      if (/[a-z0-9]/.test(tron)) n += Math.max(1, (tron.match(/[aeiouy]+/g) || []).length);
    }
    return Math.max(4, n);
  }
  #tone(mood, brows = 0.5, smile = 0.5) {
    if (!mood) return { start: { mayL: brows, mayR: brows, cuoi: smile }, corner: (value) => value, eyes: 0 };
    const face = RigSVG.EXPRESSIONS[mood];
    if (!face) throw new Error(`[character] no mood "${mood}" (available: ${Object.keys(RigSVG.EXPRESSIONS).join(', ')})`);
    const corner = (value) => face.cuoi * 0.9 + (value - 0.45) * 0.22;
    const eyes = (face.matY || 0) * 0.35;
    return { start: { mayL: face.mayL ?? 0, mayR: face.mayR ?? 0, cuoi: corner(smile), matY: eyes }, corner, eyes };
  }
  #khauHinh(t, soAm, nhip, corner = (value) => value) {
    const s = this.s;
    let truoc = -1;
    for (let i = 0; i < soAm; i++) {
      let k;
      do { k = Math.floor(ngau() * KHAU.length); } while (k === truoc && KHAU.length > 1);
      truoc = k;
      const h = KHAU[k], a = i * nhip, giam = i % 5 === 4 ? 0.35 : 1;   // cuối nhịp thì hụt hơi
      t.to(s, { mieng: h.mieng * giam * nhieu(0.82, 1.08), chum: h.chum, cuoi: corner(h.cuoi),
                duration: nhip * 0.45, ease: 'power1.out' }, a)
       .to(s, { mieng: h.mieng * giam * 0.16, chum: h.chum * 0.5,
                duration: nhip * 0.55, ease: 'power1.in' }, a + nhip * 0.45);
    }
    return t;
  }
  speak(text = null, dur = 2, { mood = null } = {}) {
    const t = this.tl(), s = this.s, tone = this.#tone(mood);
    const listener = s.huong > 0.1 ? 'R' : s.huong < -0.1 ? 'L' : null;
    const toListener = RigSVG.SCREEN_AIM && listener && this.#freeHand() === listener;
    const arm = toListener ? listener : this.#chestHand();    // tay phải; đang quay mặt sang phải thì tay trái (tay gần người xem)
    if (toListener) this.#stage(t, [arm], 0.1); else this.#openUp(t);
    const soAm = this.#soAm(text, dur), nhip = dur / soAm;
    t.set(s, { ['tay' + arm]: 'mo' }, 0);
    t.to(s, { ...tone.start, nhinX: 0.8, duration: 0.2 }, 0);
    this.blinkTo = tone.eyes;
    this.#khauHinh(t, soAm, nhip, tone.corner);
    t.to(s, { dau: -3, dauY: 2, duration: dur * 0.35, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.1);
    const beat = toListener ? [[36, 12], [40, 22]] : [[26, 48], [30, 60]];      // tay phía người nghe: chéo xuống về phía họ, như cử chỉ một tay của `explain`
    const reach = Math.abs(beat[0][1] - this.#restArm(arm)[1]) > 90 ? 0.5 : 0.35;
    t.to(s, { ['bat' + arm]: beat[0][0], ['cang' + arm]: beat[0][1], than: -1.5, duration: reach, ease: 'power2.out' }, 0.2)
     .to(s, { ['bat' + arm]: beat[1][0], ['cang' + arm]: beat[1][1], duration: 0.35, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.2 + reach);
    if (dur > 1.2) this.#chop(t, dur * 0.55);
    this.blinkTo = 0;
    t.to(s, { mieng: 0, duration: 0.15 }, dur);
    this.#khep(t, 0.5, dur + 0.05);
    return t;
  }
  #troi(t, khoa, min, max, D, nganNhat = 0.7, daiNhat = 2.0) {
    let at = 0;
    while (at < D) {
      const d = Math.min(nhieu(nganNhat, daiNhat), D - at);
      if (d < 0.05) break;
      t.to(this.s, { [khoa]: nhieu(min, max), duration: d, ease: 'sine.inOut' }, at);
      at += d;
    }
    return t;
  }
  #cuChi(t, moc, D, beats = [], hand = null) {
    const s = this.s, N = this.NGHI;
    if (!moc.length && !beats.length) return t;
    const busy = (side) => this.holds[side] && s['item' + side] > 0.5;
    const order = hand === 'L' || (hand !== 'R' && s.huong < -0.1) ? ['L', 'R'] : ['R', 'L'];
    const free = order.filter((side) => !busy(side));
    if (!free.length) return t;
    const lead = free[0], other = free[1] || null;                    // tay chủ đạo (phải, nếu rảnh) và tay phụ
    const key = (side, joint) => (joint ? 'cang' : 'bat') + side;
    const base = (side) => this.#restArm(side);
    const ALL_POSES = [
      { lead: [14, 58], other: null },             // mở một tay ngang hông
      { lead: [12, 74], other: null },             // đưa tay sang bên
      { lead: [30, 62], other: null },             // đưa bàn tay ra phía trước-bên (cẳng tay quá ~75° thì bàn tay lật nghiêng, trông như cái que)
      { lead: [22, -112], other: null },           // đặt tay lên ngực
      { lead: [16, 50], other: [16, 50] },         // mở cả hai tay
      { lead: [18, 66], other: [12, 40] },         // hai tay, tay chủ đạo cao hơn
    ];
    const farLead = Math.abs(s.huong) > 0.1 && lead === (s.huong < 0 ? 'L' : 'R');
    const POSES = ALL_POSES.filter((pose) => Math.abs(pose.lead[1] - base(lead)[1]) >= 45 && !(farLead && pose.lead[1] < 0));
    const anchors = [];
    for (const a of moc) if (!anchors.length || a - anchors[anchors.length - 1] >= 2.1) anchors.push(a);
    const pulse = (arm, around, at, size) => {
      const dip = (Math.abs(around) < 12 ? 1 : -Math.sign(around)) * size;
      t.to(s, { [key(arm, 1)]: around + dip, duration: 0.12, ease: 'power2.out' }, at)
       .to(s, { [key(arm, 1)]: around, duration: 0.22, ease: 'sine.inOut' }, at + 0.12);
    };
    const spaced = [];
    for (const b of beats) if (!spaced.length || b - spaced[spaced.length - 1] >= 0.45) spaced.push(b);
    const occupied = [];                                              // các quãng một cử chỉ lớn đang chiếm tay
    let last = -1;
    anchors.forEach((a, i) => {
      if (!POSES.length) return;
      let pick = last; while (pick === last && POSES.length > 1) pick = Math.floor(ngau() * POSES.length);
      last = pick;
      let pose = POSES[pick];
      if (RigSVG.SCREEN_AIM && Math.abs(s.huong) > 0.1 && lead === (s.huong < 0 ? 'L' : 'R') && !pose.other && pose.lead[1] > 0)
{
        const upper = Math.min(pose.lead[0] + 22, 38);
        pose = { lead: [upper, Math.min(pose.lead[1] - 30, 52 - upper)], other: null };
      }
      const next = i + 1 < anchors.length ? anchors[i + 1] : D;
      const travel = Math.max(Math.abs(pose.lead[1] - base(lead)[1]), other && pose.other ? Math.abs(pose.other[1] - base(other)[1]) : 0);
      const longest = clamp(travel / 300, 0.36, 0.62) + 0.17;                 // + nhịp trễ của tay phụ và của cẳng tay
      const hold = clamp((next - a) - 0.16 - longest - 0.85, 0.25, 1.5);
      const stroke = a + 0.16;
      let release = stroke + longest + hold, handOver = false;
      if (release + 0.8 > next) {
        if (i + 1 < anchors.length || stroke + longest + 0.25 > D) return;
        release = D; handOver = true;
      }
      occupied.push([a - 0.06, release + 0.9]);
      const inHold = spaced.filter((b) => b >= stroke + longest + 0.12 && b + 0.36 <= release - 0.05);
      const arms = [[lead, pose.lead]];
      if (other && pose.other) arms.push([other, pose.other]);
      const side = lead === 'R' ? -1 : 1;                 // thân và đầu ngả nhẹ VỀ PHÍA tay đang diễn
      t.to(s, { than: N.than + side * nhieu(1.2, 2.4), vai: N.vai - nhieu(1.5, 3), dauY: nhieu(1.2, 2.6), duration: 0.4, ease: 'sine.out' }, stroke - 0.04);
      if (!handOver) t.to(s, { than: N.than, vai: N.vai, dauY: N.dauY, duration: 0.7, ease: 'sine.inOut' }, release);
      arms.forEach(([arm, [upper, fore]], n) => {
        const [upper0, fore0] = base(arm), lag = n * 0.08;         // tay phụ đi sau tay chủ đạo một nhịp
        const jitterU = nhieu(-3, 3), jitterF = nhieu(-6, 6);      // mỗi lần diễn một dáng hơi khác đi
        const reach = clamp(Math.abs(fore - fore0) / 300, 0.36, 0.62);
        t.set(s, { ['tay' + arm]: 'mo' }, a + lag);
        if (RigSVG.SCREEN_AIM) t.to(s, { ['aim' + arm]: 1, duration: 0.16 + reach * 0.6, ease: 'sine.inOut' }, a + lag);
        t.to(s, { [key(arm, 0)]: upper0 - 2, [key(arm, 1)]: fore0 - Math.sign(fore - fore0) * 5, duration: 0.16, ease: 'sine.in' }, a + lag)
         .to(s, { [key(arm, 0)]: upper + jitterU, duration: reach, ease: 'power2.out' }, stroke + lag)
         .to(s, { [key(arm, 1)]: fore + jitterF, duration: reach + 0.06, ease: 'power2.out' }, stroke + lag + 0.03);       // cẳng tay tới sau bắp tay
        const drift = release - (stroke + lag + reach + 0.1) - 0.05;
        if (inHold.length) {
          for (const b of inHold) pulse(arm, fore + jitterF, b + lag * 0.5, nhieu(6, 9) * (n ? 0.6 : 1));
        } else if (drift > 0.3) {
          t.to(s, { [key(arm, 1)]: fore + jitterF + nhieu(4, 8) * (ngau() < 0.5 ? -1 : 1), duration: drift / 2, ease: 'sine.inOut', yoyo: true, repeat: 1 }, stroke + lag + reach + 0.1);
          t.to(s, { [key(arm, 0)]: upper + jitterU + nhieu(1.5, 3), duration: drift / 2, ease: 'sine.inOut', yoyo: true, repeat: 1 }, stroke + lag + reach + 0.04);
        }
        if (handOver) return;
        if (RigSVG.SCREEN_AIM) t.to(s, { ['aim' + arm]: 0, duration: 0.6, ease: 'sine.inOut' }, release + lag);
        t.to(s, { [key(arm, 0)]: upper0, duration: 0.6, ease: 'sine.inOut' }, release + lag)
         .to(s, { [key(arm, 1)]: fore0, duration: 0.66, ease: 'sine.inOut' }, release + lag + 0.05);
        t.set(s, { ['tay' + arm]: this.holds[arm] ? 'mo' : N['tay' + arm] }, release + lag + 0.5);
      });
      if (other && !pose.other) {
        const [upper0, fore0] = base(other);
        t.to(s, { [key(other, 1)]: fore0 + nhieu(3, 7), [key(other, 0)]: upper0 + nhieu(1, 3), duration: 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }, stroke + 0.1);
      }
    });
    for (const b of spaced) {
      if (b < 0.25 || b + 0.36 > D - 0.1 || occupied.some(([from, to]) => b + 0.36 > from && b < to)) continue;
      pulse(lead, base(lead)[1], b, nhieu(4, 7));
      if (other) pulse(other, base(other)[1], b + 0.03, nhieu(2, 4));
      t.to(s, { dauY: N.dauY + nhieu(1, 1.8), duration: 0.12, ease: 'power2.out' }, b).to(s, { dauY: N.dauY, duration: 0.24, ease: 'sine.inOut' }, b + 0.12);
    }
    return t;
  }
  explain(text = null, dur = 2.4, { mood = null, hand = null } = {}) {
    const t = this.tl(), s = this.s, tone = this.#tone(mood, 0.45, 0.5);
    this.#stageSpeech(t, hand);
    const soAm = this.#soAm(text, dur), nhip = dur / soAm;
    t.to(s, { ...tone.start, nhinX: 0.8, duration: 0.35, ease: 'power2.out' }, 0);
    this.blinkTo = tone.eyes;
    this.#khauHinh(t, soAm, nhip, tone.corner);
    const moc = [];
    for (let i = 1; i < soAm && i * nhip <= dur - 0.5; i++) moc.push(i * nhip);
    const stress = [];
    for (let i = 1; i < soAm; i += 3) stress.push(i * nhip);
    this.#cuChi(t, moc, dur, stress, hand);
    if (dur > 1.2) this.#chop(t, dur * nhieu(0.4, 0.65));
    this.blinkTo = 0;
    t.to(s, { mieng: 0, chum: 0, duration: 0.15 }, dur);
    this.#khep(t, 0.5, dur + 0.05);
    return t;
  }
  speakCues(cue, dur = null, { cuChi = true, mood = null, hand = null } = {}) {      // `{ text }` trong tham số thứ ba là LỜI cho `captions()`; rig không dùng tới
    const t = this.tl(), s = this.s, tone = this.#tone(mood, 0.4, 0.45);
    this.blinkTo = tone.eyes;
    this.#stageSpeech(t, hand);
    const ds = Array.isArray(cue) ? cue : (cue && cue.mouthCues) || [];
    const D = dur || (cue && cue.metadata && cue.metadata.duration)
                  || (ds.length ? ds[ds.length - 1].end : 2);
    if (!ds.length) return this.explain(null, D);
    t.to(s, { ...tone.start, nhinX: 0.6, duration: 0.3, ease: 'power2.out' }, 0);
    this.#troi(t, 'tho', 0, 1, D, 0.9, 2.2);
    this.#troi(t, 'dau', -3.4, 3.4, D, 1.0, 2.6);
    this.#troi(t, 'dauX', -4, 4, D, 0.9, 2.4);
    const x0 = s.x;
    let atC = nhieu(0.2, 0.9), ben = ngau() < 0.5 ? 1 : -1;
    while (atC < D) {
      const doi = nhieu(0.7, 1.3);
      if (atC + doi > D - 0.05) break;
      if (ngau() < 0.7) ben = -ben;
      const manh = nhieu(0.45, 1);
      t.to(s, { x: x0 + ben * 2.3 * manh, duiL: ben * 3.0 * manh, duiR: -ben * 3.0 * manh,
                ongL: -ben * 2.0 * manh, ongR: ben * 2.0 * manh,
                duration: doi, ease: 'sine.inOut' }, atC);
      atC += doi + nhieu(0.9, 3.2);
    }
    for (let m = nhieu(0.5, 1.0); m < D - 0.3; m += nhieu(1.1, 2.0)) {
      t.to(s, { nhinX: nhieu(-0.9, 1.4), nhinY: nhieu(-0.7, 0.5),
                duration: 0.12, ease: 'power2.out' }, m);
    }
    const VAO = 0.06, LEAD = 0.06;
    for (const c of ds) {
      const h = RHUBARB[c.value] || RHUBARB.X;
      t.to(s, { mieng: h.mieng, chum: h.chum, cuoi: tone.corner(h.cuoi),
                duration: Math.min(VAO, Math.max(0.02, (c.end - c.start) * 0.6)),
                ease: 'power1.out' }, Math.max(0, c.start - LEAD));
    }
    const moc = [];
    const opening = ds.find((c) => c.value !== 'X');
    if (opening && D > 2.4 && opening.start < 0.6) moc.push(Math.max(opening.start, 0.12));
    for (const c of ds) {
      if (c.value !== 'X' || c.end - c.start < 0.16) continue;
      if (c.end < 0.2 || c.end > D - 0.6) continue;
      if (moc.length && c.end - moc[moc.length - 1] < 2.4) continue;
      moc.push(c.end);
    }
    if (!moc.length && D > 1.6) moc.push(D * 0.35);
    const stress = [];
    ds.forEach((c, i) => { if (c.value === 'D' || (i && ds[i - 1].value === 'X' && c.value !== 'X' && c.value !== 'A')) stress.push(c.start); });
    if (cuChi) this.#cuChi(t, moc, D, stress, hand);
    for (let b = nhieu(0.6, 1.2); b < D - 0.4; b += nhieu(1.8, 3.4)) this.#chop(t, b);
    this.blinkTo = 0;
    t.to(s, { mieng: 0, chum: 0, duration: 0.18 }, D);
    this.#khep(t, 0.5, D + 0.05, { x: x0 });       // `#khep` không đụng `x`; trả về đúng chỗ đứng lúc bắt đầu
    return t;
  }
  worry() {
    const t = this.tl(), s = this.s;
    this.#openUp(t);
    const chest = this.#chestHand(), low = chest === 'L' ? 'R' : 'L';
    t.set(s, { tayL: 'mo', tayR: 'mo' }, 0);
    t.to(s, { ['bat' + chest]: 28, ['cang' + chest]: -122, ['bat' + low]: 10, ['cang' + low]: -58,
              than: 2, vai: -2, dau: 5, dauY: 2.5, nhinY: 0.8, nhinX: -0.4,
              mayL: 0.7, mayR: 0.7, cuoi: -0.5, mieng: 0.08,
              duration: 0.55, ease: 'power2.out' }, 0);
    t.to(s, { nhinY: -0.3, nhinX: 0, dau: 3, dauY: 1.6, ['cang' + chest]: -128, cuoi: -0.42,
              duration: 0.4, ease: 'sine.inOut' }, 0.6)
     .to(s, { ['cang' + chest]: -122, dauY: 2, duration: 0.45, ease: 'sine.inOut' }, 1.0);
    this.#chop(t, 0.85);
    this.#khep(t, 0.6, 1.55);
    return t;
  }
}
return { veKhuonMat, beRongTaiY, veChanMay, RigSVG };
})();
__m['runtime/rig-thu.js'] = (function () {
const { MARKS, freshMark, attachMark, drawMark, markTweens, markOff } = __m['runtime/marks.js'];
const { attachShade, outlinePoints } = __m['runtime/shading.js'];
const KHUNG = { w: 400, h: 330 };
const LIE = { truocY: 48, sauY: 44, tnX: 46, txX: 46, snX: -8, sxX: -8 };
const HELD = { truocY: 30, sauY: 38, tnX: -4, txX: 2, snX: -10, sxX: -10, dauY: -4 };
const DAT = 292;                                   // cao độ mặt nền
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const RAD = Math.PI / 180;
const mem = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const pha = (a, b, k) => a + (b - a) * k;
let ngau = Math.random;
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
  toy: 0, toyF: 0, toyFA: 0, toyFX: 0, howl: 0, howlT: 0, dirtA: 0, dirt: 0,
  tnX: 0, tnY: 0, tnNhac: 0, tnGoc: 0, txX: 0, txY: 0, txNhac: 0, txGoc: 0,
  snX: 0, snY: 0, sxX: 0, sxY: 0,
  lan: 0,                  // 0…1 LĂN NGỬA (`rollOver`): thân, chân, đuôi lật úp lên trời, lưng chạm sàn — đầu vẫn ngửa mặt ra người xem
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
  vung: 0,                 // −1…1 cú giật khi vùng vẫy (`struggle`): người đang BẾ đọc nó mỗi lần vẽ để hai tay lắc theo (rig-svg.js, `đợt 40 C`)
  crumb: 0,                // 0…1 VỤN cà rốt rơi từ miệng sau mỗi miếng gặm (`eatCarrot`) — pha rơi; 0 = không có
  liem: 0, liemGoc: 0,     // LIẾM (đợt 35, lượt hai): lưỡi dài thêm tới 120 % và xoay `liemGoc` độ về phía trước (dương) — tới tay / mặt người
  carrot: 0,               // 0…1 củ cà rốt trong miệng (`eatCarrot`) — độ dài còn lại; 0 = không có
  gape: 0,                 // 0…1 HÁ MIỆNG LỚN (đợt 36): hàm dưới hạ hẳn xuống dưới cằm, thấy lưỡi và răng nanh — đọc được ở góc trung
});
const lanhMat = (p, b, rx, ry) => `<g id="${p}-lanh${b}" opacity="0"><circle cx="${(rx * 0.3).toFixed(2)}" cy="${(-ry * 0.45).toFixed(2)}" r="${(rx * 0.3).toFixed(2)}" fill="#fff"/>
      <path d="M ${(-rx * 0.62).toFixed(2)} ${(ry * 0.5).toFixed(2)} Q 0 ${(ry * 0.86).toFixed(2)} ${(rx * 0.62).toFixed(2)} ${(ry * 0.5).toFixed(2)}" stroke="#dff4ff" stroke-width="${(rx * 0.22).toFixed(2)}" fill="none" stroke-linecap="round" opacity=".9"/></g>`;
const nhanMat = (p, b, x, y) => { const g = b === 'L' ? 1 : -1; return `
  <path id="${p}-nhan${b}" opacity="0" transform="translate(${x} ${y})" d="M ${-5 * g} -4 L ${4 * g} 0 L ${-5 * g} 4" stroke="#2a1d1a" stroke-width="2.200" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`; };
const carrotSVG = (p) => `<g id="${p}-carrot" style="display:none"><path id="${p}-carrotLeaf" stroke="#4caf50" stroke-width="3.400" fill="none" stroke-linecap="round"/>
        <path id="${p}-carrotBody" fill="#f08a24" stroke="#b85c12" stroke-width="1.300" stroke-linejoin="round"/>
        <path id="${p}-carrotRidge" stroke="#c8661a" stroke-width="1.300" fill="none" stroke-linecap="round"/>
        <path id="${p}-carrotCut" stroke="#ffd9a0" stroke-width="2.600" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>
      <g id="${p}-carrotCrumb" style="display:none">${[0, 1, 2, 3, 4].map((n) => `<rect data-crumb="${n}" x="-1.600" y="-1.200" width="3.200" height="2.400" rx="0.800" fill="#f08a24" stroke="#b85c12" stroke-width=".6"/>`).join('')}</g>`;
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
LOAI.shiba = {
  ...LOAI.dog, ten: 'Chó — shiba', ears: 'pointed', taiTam: [22, -24], taiGoc: 14,
  duoi: { ...LOAI.dog.duoi, dai: 50, cong: 1.15 },
  mau: { ...LOAI.dog.mau, long: '#e08a3c', longToi: '#b96a25', longSang: '#fff3e0', vongCo: '#2f6fd0' },
};
LOAI.orange_cat = {
  ...LOAI.cat, ten: 'Mèo — mướp cam',
  mau: { ...LOAI.cat.mau, long: '#eda24a', longToi: '#c9802e', dom: '#c9712a', longSang: '#fff6e8', mat: '#7cb342', vongCo: '#d6453d' },
};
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
  mau: { ...LOAI.cat.mau, long: '#f7f3ec', longToi: '#d9d2c6', dom: '#e08a3c', patch: '#3a3234', longSang: '#ffffff', mat: '#c9a227', vongCo: '#2f9e8f' },
};
LOAI.black_cat = {
  ...LOAI.cat, ten: 'Mèo — mun',
  mau: { ...LOAI.cat.mau, long: '#2f2d35', longToi: '#211f26', dom: '#2f2d35', longSang: '#4b4853', taiTrong: '#6b5560',
         mui: '#4a3f47', mat: '#f1c232', vongCo: '#8a5ad6' },
};
const SHAPE_RANGE = {
  headSize: [0.7, 1.4], bodyLength: [0.7, 1.5], bodyThickness: [0.7, 1.4], legLength: [0.6, 1.5],
  tailLength: [0.3, 1.8], tailCurl: [-1, 1], earSize: [0.6, 1.6],
};
const DEFAULT_SHAPE = Object.freeze({ headSize: 1, bodyLength: 1, bodyThickness: 1, legLength: 1, tailLength: 1, tailCurl: 0, earSize: 1 });
function shapedSpecies(base, shape) {
  const half = (base.S0.x - base.H0.x) / 2, mid = (base.S0.x + base.H0.x) / 2;
  const leg = (c) => ({ ...c, a: c.a * shape.legLength, b: c.b * shape.legLength, rong: c.rong * (0.5 + 0.5 * shape.bodyThickness),
                        ...(c.dui ? { dui: c.dui * shape.bodyThickness } : {}) });
  const lift = (y) => DAT - (DAT - y) * (0.35 + 0.65 * shape.legLength) - base.dayThan * (shape.bodyThickness - 1) * 0.5;
  return {
    ...base,
    H0: { x: mid - half * shape.bodyLength, y: lift(base.H0.y) },
    S0: { x: mid + half * shape.bodyLength, y: lift(base.S0.y) },
    dayThan: base.dayThan * shape.bodyThickness,
    chanT: leg(base.chanT), chanS: leg(base.chanS),
    dau: { ...base.dau, dx: base.dau.dx * (0.5 + 0.5 * shape.headSize), dy: base.dau.dy * (0.45 + 0.55 * shape.headSize) - base.dayThan * (shape.bodyThickness - 1) * 0.3 },
    duoi: { ...base.duoi, dai: base.duoi.dai * shape.tailLength, cong: base.duoi.cong + shape.tailCurl * 0.6 },
    headScale: shape.headSize, earScale: shape.earSize,
  };
}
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
  if (J.y > DAT - 4) J = j1.y < j2.y ? j1 : j2;
  return { J, T };
}
const SYMPTOMS = ['scratchItch', 'limp', 'tremble', 'eat', 'drink', 'cough', 'openMouth', 'shakeOff', 'sneeze', 'pant', 'yawn', 'rub', 'fetch', 'greet', 'play', 'chew'];
const WEARABLES = ['cone', 'bandage'];
class RigThu {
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
    RigThu.DONG_TAC.cat.push('groomFace', 'loaf', 'slowBlink', 'batToy', 'archBack', 'sitInBox');
    RigThu.DONG_TAC.rabbit.push('binky', 'flop', 'periscope', 'noseTwitch');      // `flop` là thế giữ (như lieDown) nhưng chỉ của thỏ nên nằm trong danh sách thỏ, không trong STANCE chung
  }
  static gieo(hat) { gieoHat(hat); }
  static luuNgau() { return hatHienTai; }
  static traNgau(state) { if (state !== null && hatHienTai !== null) hatHienTai = state; }
  static #dem = 0;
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
  #dungLai() {
    const khung = this.svg && this.svg.getAttribute('viewBox');
    this.host.innerHTML = this.#dungSVG();
    this.svg = this.host.querySelector('svg');
    if (khung) this.svg.setAttribute('viewBox', khung);
    this.homeAttrs = ['x', 'y', 'width', 'height'].map((name) => [name, this.svg.getAttribute(name)]);
    const q = (n) => this.svg.querySelector('#' + this.id + '-' + n);
    this.el = Object.fromEntries(['goc', 'bong', 'chanXa', 'chanGan', 'duoi', 'duoiDau', 'than', 'thanE', 'mong', 'nguc', 'gu', 'bung', 'ucSang', 'van', 'co', 'vong', 'the',
      'dau', 'taiL', 'taiR', 'matL', 'matR', 'nguoiL', 'nguoiR', 'dongTuL', 'dongTuR', 'ham', 'luoi', 'luoiNet', 'moi', 'nanh', 'lanhL', 'lanhR', 'nhanL', 'nhanR',
      'duiN', 'duiX', 'nuoc', 'ballM', 'cone', 'bang', 'bangP', 'bangNet', 'lan', 'carrot', 'carrotBody', 'carrotRidge', 'carrotLeaf', 'trail', 'sua', 'jaw', 'toyM', 'toyMRope', 'toyMBone', 'toyEnd', 'howlG', 'dirtG', 'toyFG', ...['tn', 'tx', 'sn', 'sx'].flatMap((k) => [k, k + 'Ban'])].map((n) => [n, q(n)]));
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
  khungMat(nua = 70) {
    const { S } = this.#khung(), d = this.nv.dau, k = this.s.huong < 0 ? -1 : 1;
    const cx = 200 + (S.x + d.dx - 200) * k, cy = S.y + d.dy;
    return `${cx - nua} ${cy - nua + 2} ${nua * 2} ${nua * 2}`;
  }
  #view() {
    if (!(this.svg && this.svg.ownerSVGElement)) return this.#careView(this.s);       // đợt 38 A: cộng phần người đang giữ nó làm
    const s = this.s;
    const k = typeof this.heldBlend === 'number' ? clamp(this.heldBlend, 0, 1) : 1;
    return new Proxy(s, { get: (o, key) => (key === 'ngoi' ? o.ngoi * (1 - k) : key === 'dauY' ? o[key] + HELD.dauY * k : key in HELD ? pha(o[key], HELD[key], k) : o[key]) });
  }
  #khung() {
    const s = this.#view(), nv = this.nv, ng = mem(s.ngoi);
    const H = { x: nv.H0.x + 22 * ng + s.sauX, y: pha(nv.H0.y, DAT - nv.dayThan + 3, ng) + s.sauY };
    const T = nv.chanT, vaiNgoi = Math.min(nv.S0.y, DAT - T.rong * 0.36 - 4 - 0.96 * (T.a + T.b));
    const S = { x: nv.S0.x - 9 * ng + s.truocX, y: pha(nv.S0.y, vaiNgoi, ng) + s.truocY };
    return { H, S, ng };
  }
  apDung() {
    const s = this.#view(), e = this.el, nv = this.nv, { H, S, ng } = this.#khung();
    const held = !!(this.svg && this.svg.ownerSVGElement);       // (đợt 38 A: `#view` còn trả Proxy khi người giữ con vật làm — bế là khi SVG nằm trong SVG người)
    const fx = (v) => v.toFixed(2);
    const flip = (s.huong < 0 ? -1 : 1) * (RigThu.FLIP_MIN + (1 - RigThu.FLIP_MIN) * Math.min(1, Math.abs(s.huong)));
    const away = this.isCarried();
    e.goc.setAttribute('transform', `translate(${fx(away ? 0 : s.x + this.dropX())} ${fx(away ? 0 : s.y - (s.rise || 0))}) translate(200 ${DAT}) scale(${fx(s.co * flip)} ${fx(s.co)})${s.nghieng ? ` rotate(${fx(-s.nghieng)})` : ''} translate(-200 ${-DAT})`);
    e.goc.setAttribute('opacity', s.mo);
    const cao = clamp(-s.y / 50, 0, 1);
    e.bong.setAttribute('cx', fx((H.x + S.x) / 2 + 6));
    e.bong.setAttribute('rx', fx(((S.x - H.x) / 2 + nv.dayThan + 14) * (1 - cao * 0.3)));
    e.bong.setAttribute('transform', `translate(0 ${fx(-s.y / (s.co || 1))})`);   // bóng ở lại mặt nền khi nhảy
    e.bong.setAttribute('opacity', held ? 0 : 0.26 - cao * 0.12);       // đang được bế: không có bóng dưới chân
    const mx = (H.x + S.x) / 2, my = (H.y + S.y) / 2, goc = Math.atan2(S.y - H.y, S.x - H.x) / RAD;
    const nua = Math.hypot(S.x - H.x, S.y - H.y) / 2, day = nv.dayThan * (1 + s.tho * 0.035);
    const xoay = `translate(${fx(mx)} ${fx(my)}) rotate(${fx(goc)})`;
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
    if (e.nuoc) {
      const w = clamp(s.nuoc, 0, 1);
      e.nuoc.style.display = w > 0.02 && w < 0.98 ? '' : 'none';
      if (w > 0.02) [...e.nuoc.children].forEach((drop, n) => {
        const a = (n / 8) * Math.PI * 2 + 0.3, r = nv.dayThan * 1.3 + w * 46;
        drop.setAttribute('transform', `translate(${fx(mx + Math.cos(a) * r * 1.4)} ${fx(my - 6 + Math.sin(a) * r)}) rotate(${fx(a / RAD + 90)})`);
        drop.style.opacity = Math.sin(Math.PI * w).toFixed(2);
      });
    }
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
    const dd = nv.dau;
    let tam = { x: S.x + dd.dx + s.dauX, y: S.y + dd.dy + s.dauY - ng * 2 };
    let goi = { x: S.x + 4, y: S.y - 8 }, coTam = tam;
    const goi0 = goi;
    if (roll) {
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
    if (held && this.carrier && !this.#dongBo && (+s.vung || 0) !== this.#vungCu) {
      this.#vungCu = +s.vung || 0; this.#dongBo = true;
      try { this.carrier.apDung(); } finally { this.#dongBo = false; }
    } else if (!held) this.#vungCu = 0;
    if (this.onDraw) this.onDraw();
  }
  #veDo40(H, S) {
    const s = this.s, e = this.el, nv = this.nv, f = (v) => v.toFixed(2), show = (el, on) => { el.style.display = on ? '' : 'none'; };
    const kind = s.toy >= 1.5 ? 2 : s.toy >= 0.5 ? 1 : 0;
    show(e.toyM, kind > 0); show(e.toyMRope, kind === 1); show(e.toyMBone, kind === 2);
    const fk = s.toyF >= 1.5 ? 2 : s.toyF >= 0.5 ? 1 : 0, fa = clamp(s.toyFA, 0, 1);
    show(e.toyFG, fk > 0 && fa > 0.02);
    if (fk > 0 && fa > 0.02) {
      [...e.toyFG.children].forEach((g, n) => show(g, n + 1 === fk));
      e.toyFG.setAttribute('opacity', f(fa));
      e.toyFG.setAttribute('transform', `translate(${f(s.toyFX)} ${f(DAT - 5)})`);
    }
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
  ropeEnd(pose = null) {
    if (!this.el || !this.el.dau || !this.svg || !this.svg.getScreenCTM) return null;
    const keep = pose ? Object.fromEntries(Object.keys(pose).map((k) => [k, this.s[k]])) : null;
    if (pose) { Object.assign(this.s, pose); this.apDung(); }
    const ctm = this.el.dau.getScreenCTM();
    const q = ctm ? new DOMPoint(30, this.nv.mom.y + 6).matrixTransform(ctm) : null;
    if (pose) { Object.assign(this.s, keep); this.apDung(); }
    return q ? { x: q.x, y: q.y } : null;
  }
  #veMom() {
    const s = this.s, e = this.el, k = this.nv.mom.co, y0 = this.nv.mom.y;
    const mo = clamp(s.mieng, 0, 1), cu = s.cuoi * 2.6 * k, w = 9.5 * k, f = (v) => v.toFixed(2);
    const bow = 5 * k * (s.cuoi >= 0 ? 1 : Math.max(-0.6, 1 + s.cuoi * 1.6));
    e.moi.setAttribute('d', `M 0 ${f(y0 - 3.4 * k)} V ${f(y0)} M ${f(-w)} ${f(y0 - cu)} Q ${f(-w / 2)} ${f(y0 + bow)} 0 ${f(y0)} Q ${f(w / 2)} ${f(y0 + bow)} ${f(w)} ${f(y0 - cu)}`);
    const fang = clamp(s.nanh, 0, 1);
    if (e.nanh) e.nanh.setAttribute('d', fang < 0.03 ? '' : [-1, 1].map((g) => { const x = g * w * 0.5, top = y0 + 1.2 * k, len = (2.2 + 4.2 * fang) * k;
      return `M ${f(x - 2 * k)} ${f(top)} L ${f(x + 2 * k)} ${f(top)} L ${f(x + g * 0.4 * k)} ${f(top + len)} Z`; }).join(' '));
    if (e.jaw) e.jaw.setAttribute('d', '');
    if (clamp(s.gape || 0, 0, 1) > 0.02 && e.jaw) { this.#veGape(mo, fang); return; }
    const sau = mo * 21 * k;
    e.ham.setAttribute('d', mo < 0.02 ? '' : `M ${f(-w * 0.82)} ${f(y0 + 2.4 * k)} Q 0 ${f(y0 + 2.4 * k + sau * 1.5)} ${f(w * 0.82)} ${f(y0 + 2.4 * k)} Q 0 ${f(y0 + 5.5 * k)} ${f(-w * 0.82)} ${f(y0 + 2.4 * k)} Z`);
    const lk = clamp(s.liem || 0, 0, 1), dai = Math.max(clamp(s.luoi, 0, 1) * 17 * k * (1 + RigThu.LICK_REACH * lk), mo * 9 * k), r = 4.6 * k;
    if (dai < 1.2) { e.luoi.setAttribute('d', ''); e.luoiNet.setAttribute('d', ''); return; }
    const ty = y0 + 3.6 * k, day = ty + Math.max(dai - r, 0.1);
    const turn = lk > 0.01 ? `rotate(${f(-(s.liemGoc || 0) * lk)} 0 ${f(ty)})` : '';
    e.luoi.setAttribute('transform', turn); e.luoiNet.setAttribute('transform', turn);
    e.luoi.setAttribute('d', `M ${f(-r)} ${f(ty)} L ${f(-r)} ${f(day)} A ${f(r)} ${f(r)} 0 0 0 ${f(r)} ${f(day)} L ${f(r)} ${f(ty)} Z`);
    e.luoiNet.setAttribute('d', dai > r * 1.6 ? `M 0 ${f(ty + 1.5)} V ${f(day + r * 0.3)}` : '');
  }
  static GAPE_DEPTH = 0.32;     // khoang miệng sâu tối đa = 32 % chiều cao bầu đầu (yêu cầu đợt 36: ≥ 25 % ở lúc được hỏi)
  static GAPE_WIDTH = 0.17;     // nửa bề ngang khoang lúc há hết = 17 % chiều cao bầu đầu
  skullHeight() { return this.nv.dau.r * 1.8; }
  #veGape(mo, fang) {
    const s = this.s, e = this.el, k = this.nv.mom.co, y0 = this.nv.mom.y, f = (v) => v.toFixed(2);
    const g = clamp(s.gape || 0, 0, 1), hh = this.skullHeight(), w = 9.5 * k;
    const yt = y0 + 1.2 * k;
    const D = Math.max(g * RigThu.GAPE_DEPTH * hh, mo * 0.75 * 21 * k);
    const hw = w * 0.82 + (RigThu.GAPE_WIDTH * hh - w * 0.82) * Math.min(1, g * 1.6);
    const cave = (x, top, d, lift) => `M ${f(-x)} ${f(top)} Q 0 ${f(top - lift)} ${f(x)} ${f(top)} C ${f(x * 1.05)} ${f(top + d * 0.55)} ${f(x * 0.72)} ${f(top + d)} 0 ${f(top + d)} C ${f(-x * 0.72)} ${f(top + d)} ${f(-x * 1.05)} ${f(top + d * 0.55)} ${f(-x)} ${f(top)} Z`;
    e.ham.setAttribute('d', cave(hw, yt, D, 1.5 * k));
    const rim = 3.2 + 0.04 * hh;
    e.jaw.setAttribute('d', cave(hw + rim * 0.8, yt + 1, D + rim, 0));
    const lk = clamp(s.liem || 0, 0, 1), r = Math.max(4.6 * k, hw * 0.58), ty = yt + D * 0.42;
    const day = Math.max(yt + D - r * 0.85, ty + 0.1) + clamp(s.luoi, 0, 1) * 17 * k * (1 + RigThu.LICK_REACH * lk);
    const turn = lk > 0.01 ? `rotate(${f(-(s.liemGoc || 0) * lk)} 0 ${f(ty)})` : '';
    e.luoi.setAttribute('transform', turn); e.luoiNet.setAttribute('transform', turn);
    e.luoi.setAttribute('d', `M ${f(-r)} ${f(ty)} L ${f(-r)} ${f(day)} A ${f(r)} ${f(r)} 0 0 0 ${f(r)} ${f(day)} L ${f(r)} ${f(ty)} Z`);
    e.luoiNet.setAttribute('d', `M 0 ${f(ty + 1.5)} V ${f(day + r * 0.3)}`);
    if (!e.nanh) return;
    const big = Math.max(fang, 0), len = (0.035 + 0.025 * g) * hh + 4 * big * k, tw = Math.max(1.6, 0.022 * hh);
    if (this.nv.loai === 'rabbit' && big < 0.03) { e.nanh.setAttribute('d', ''); return; }
    const teeth = [-1, 1].map((side) => { const x = side * hw * 0.62, top = yt - 0.3, bottom = yt + D * 0.92;
      return `M ${f(x - tw)} ${f(top)} L ${f(x + tw)} ${f(top)} L ${f(x + side * 0.3)} ${f(top + len)} Z`
        + (g > 0.3 ? ` M ${f(x * 0.92 - tw * 0.8)} ${f(bottom)} L ${f(x * 0.92 + tw * 0.8)} ${f(bottom)} L ${f(x * 0.92)} ${f(bottom - len * 0.7)} Z` : ''); });
    e.nanh.setAttribute('d', teeth.join(' '));
  }
  #roll(s, H, S) {
    const lan = clamp(s.lan || 0, 0, 1);
    if (lan < 0.001 || s !== this.s) return null;               // đang được bế: không lăn
    const m = RigThu.FLIP_MIN, sy = lan < 0.5 ? 1 - (1 - m) * lan / 0.5 : -(m + (1 - m) * (lan - 0.5) / 0.5);
    const axis = (H.y + S.y) / 2, top = Math.min(H.y, S.y) - this.nv.dayThan - 1, k = mem(lan);
    return { sy, axis, k, shift: k * (DAT - 2 - (axis + (axis - top))) };
  }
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
  static CARROT_LONG = 92;       // độ dài củ nguyên (đơn vị cỡ miệng `k`)
  static CARROT_WIDE = 13;       // nửa bề ngang đầu to
  #veCarrot() {
    const e = this.el, c = clamp(this.s.carrot || 0, 0, 1), f = (v) => v.toFixed(2);
    const k = this.nv.mom.co / 0.6, a = 62 * RAD, d = { x: Math.cos(a), y: Math.sin(a) }, n = { x: -d.y, y: d.x };
    const M = { x: 2 * k, y: this.nv.mom.y + 1.5 * k };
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
      const scallops = [0, 1, 2].map((i) => { const x1 = -wM + (2 * wM / 3) * (i + 1), mid = -wM + (2 * wM / 3) * (i + 0.5), dep = Math.min(wM * 0.55, 5 * k) * (i === 1 ? 1.25 : 0.85);
        return `Q ${P(M, dep * 2, mid)} ${P(M, 0, x1)}`; }).join(' ');
      e.carrotBody.setAttribute('d', `M ${P(M, 0, wM)} L ${P(B, 0, wB)} Q ${P(B, wB * 1.1, 0)} ${P(B, 0, -wB)} L ${P(M, 0, -wM)} ${scallops} Z`);
      if (cut) cut.setAttribute('d', `M ${P(M, 0, -wM)} ${scallops}`);
    }
    if (eaten < 0.02 && cut) cut.setAttribute('d', '');
    e.carrotRidge.setAttribute('d', [0.35, 0.62].map((t) => `M ${P(M, L * t, wB * t * 0.8)} L ${P(M, L * t + 2 * k, -wB * t * 0.5)}`).join(' '));
    e.carrotLeaf.setAttribute('d', [-28, 0, 26].map((g) => { const r = (62 + g) * RAD; return `M ${P(B, wB * 0.6, 0)} l ${f(Math.cos(r) * 20 * k)} ${f(Math.sin(r) * 20 * k)}`; }).join(' '));
  }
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
  wear(kind, on = true) {
    if (!WEARABLES.includes(kind)) throw new Error(`[character] wear: no accessory "${kind}" (available: ${WEARABLES.join(', ')})`);
    if (on) this.wearing.add(kind); else this.wearing.delete(kind);
    this.apDung();
    return this;
  }
  static WEARABLES = WEARABLES;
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
  static WITH_WEAR = ['pawAtCone'];
  static { for (const kind of Object.keys(this.DONG_TAC)) this.DONG_TAC[kind].push('shiverAtVet', 'struggle', 'groggy', 'pawAtCone'); Object.assign(this.TEN_DONG_TAC, { shiverAtVet: 'Sợ run ở phòng khám', struggle: 'Vùng vẫy', groggy: 'Lừ đừ sau thuốc mê', pawAtCone: 'Cào loa' }); }
  tl() { return gsap.timeline({ paused: true, defaults: { lazy: false }, onUpdate: () => this.apDung(), onComplete: () => this.apDung() }); }
  #khep(t, d = 0.4, at = '>', giu = {}) {
    const { x, ...so } = this.NGHI;
    so.ngoi = this.s.ngoi; so.huong = this.s.huong; so.nam = this.s.nam;
    const lying = (giu.nam ?? so.nam) > 0.5;
    if (lying) Object.assign(so, LIE, { ngoi: 0 });
    so.flop = this.s.flop;
    if ((giu.flop ?? so.flop) > 0.5) Object.assign(so, RigThu.FLOP);       // đợt 40 B: thỏ nằm vật ra — khép về dáng ấy chứ không về dáng nằm thường
    t.to(this.s, { ...so, ...giu, duration: d, ease: 'power2.inOut' }, at);
    return t;
  }
  #chop(t, at) {
    t.to(this.s, { matY: 1, duration: 0.07, ease: 'power1.in' }, at).to(this.s, { matY: this.NGHI.matY, duration: 0.11, ease: 'power1.out' }, at + 0.07);
  }
  #dung(t, at = 0) {
    if (!this.s.ngoi) return at;
    t.to(this.s, { ngoi: 0, duration: 0.32, ease: 'power2.inOut' }, at);
    return at + 0.32;
  }
  #vay(t, at, n, bien, h, tam = 0) {
    for (let i = 0; i < n; i++) t.to(this.s, { duoi: tam + (i % 2 ? -bien : bien), duration: h, ease: 'sine.inOut' }, at + i * h);
    return at + n * h;
  }
  #buoc(f, a, A, cao) {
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
  #di(t, at, chuKy, h, { vao = true, ra = true, quang = 0, x0 = 0, A = 13, cao = 9, bob = 1 } = {}) {
    const s = this.s;
    const bao = (c) => (vao ? mem(c / 0.5) : 1) * (ra ? mem((chuKy - c) / 0.5) : 1);
    const M = 60, n = Math.round(chuKy * M), X = [0];
    for (let i = 1; i <= n; i++) X.push(X[i - 1] + (2 * A / 0.6) * bao(i / M) / M);
    const tiLe = quang ? Math.abs(quang) / X[n] : 0, dau = quang < 0 ? -1 : 1;
    const dat = (c) => {
      const a = bao(c);
      const step = this.#buoc(c, a, A * (tiLe ? Math.min(1.35, Math.max(0.5, tiLe)) : 1), cao);
      if (bob !== 1) { step.truocY *= bob; step.dauY *= bob; }
      Object.assign(s, step);
      if (quang) { const v = clamp(c, 0, chuKy) * M, i = Math.min(n - 1, Math.floor(v)); s.x = x0 + dau * tiLe * (X[i] + (X[i + 1] - X[i]) * (v - i)); }
    };
    const pr = { _c: 0, get c() { return this._c; }, set c(v) { this._c = v; dat(v); } };
    t.to(pr, { c: chuKy, duration: chuKy * h, ease: 'none' }, at);
    return at + chuKy * h;
  }
  walk(buoc = 4, quang = 0) {
    const t = this.tl(), s = this.s, x0 = s.x;
    let at = this.#dung(t, 0);
    const held = s.huong < 0 ? -1 : 1, dir = quang < 0 ? -1 : quang > 0 ? 1 : held;
    if (dir !== held) { t.to(s, { huong: dir, duration: 0.22, ease: 'power1.inOut' }, at); at += 0.22; }
    t.to(s, { taiL: 0.5, taiR: 0.5, cuoi: 0.7, duration: 0.2 }, 0);
    const far = Math.abs(quang) > 160;
    const chuKy = quang ? Math.max(2, Math.round(Math.abs(quang) / (far ? 62 : 40))) : buoc / 2;
    at = this.#di(t, at, chuKy, far ? 0.4 : 0.5, far ? { quang, x0, A: 16, cao: 11 } : { quang, x0 });
    this.#khep(t, 0.4, at, quang ? { x: x0 + quang, huong: dir } : {});
    if (dir !== held) t.to(s, { huong: held, duration: 0.22, ease: 'power1.inOut' }, '>');
    return t;
  }
  #pace(far) {
    if (far <= 380) return { cycles: Math.max(6, Math.round(far / 52)), beat: 0.36, A: 16, lift: 11 };
    return { cycles: Math.max(6, Math.round(far / 86)), beat: 0.3, A: 22, lift: 15 };
  }
  #offstage(dir) {
    const frame = this.svg.getBoundingClientRect();
    const scale = Math.min(frame.width / KHUNG.w, frame.height / KHUNG.h);
    if (!(scale > 0)) return 300;
    const stage = (this.svg.closest('[data-composition-id]') || this.svg.ownerDocument.documentElement).getBoundingClientRect();
    const centre = frame.left + frame.width / 2;
    return clamp((dir > 0 ? stage.right - centre : centre - stage.left) / scale + 110, 300, 700);
  }
  enter(from = 'left', distance = null) {
    const t = this.tl(), s = this.s, dir = from === 'right' ? -1 : 1, far = distance > 0 ? distance : this.#offstage(-dir);
    t.set(s, { x: -far * dir, mo: 1, ngoi: 0, huong: dir, cuoi: 0.8, taiL: 0.6, taiR: 0.6 }, 0);
    const run = this.#pace(far), at = this.#di(t, 0, run.cycles, run.beat, { vao: false, quang: far * dir, x0: -far * dir, A: run.A, cao: run.lift });
    const shown = { get v() { return 0; }, set v(v) { s.mo = Math.min(1, v * at / 0.2); s.ngoi = 0; s.huong = dir; } };       // hiện, ĐỨNG và quay đúng hướng suốt quãng chạy — `set` ở trên không được ghi khi chạy trong `sequence()` (xem `enter` trong rig-svg.js): mèo từng trượt vào trong dáng ngồi
    t.to(shown, { v: 1, duration: at, ease: 'none' }, 0);
    this.#khep(t, 0.4, at, { x: 0, ngoi: this.NGHI.ngoi, huong: dir });    // vào xong: về dáng nghỉ của giống, đầu vẫn quay về hướng vừa chạy
    return t;
  }
  static STANCE = ['sitDown', 'standUp', 'face', 'lieDown', 'sleep', 'goIn', 'comeOut'];
  static FLIP_MIN = 0.3;                 // bề ngang nhỏ nhất của con vật giữa một cú lật hướng
  centerX() {
    const frame = this.svg.getBoundingClientRect();
    const scale = Math.min(frame.width / KHUNG.w, frame.height / KHUNG.h) || 1;
    return frame.left + frame.width / 2 + (this.s.x + this.dropX()) * scale;
  }
  dropX() {
    let x = 0;
    if (this.drops) for (const [rig, amount] of this.drops) x += (rig.s.petDrop || 0) * amount;
    return x;
  }
  headPose() {
    const s = this.#view(), { S, ng } = this.#khung(), d = this.nv.dau;
    return { x: S.x + d.dx + (s.dauX || 0), y: S.y + d.dy + (s.dauY || 0) - ng * 2, turn: s.dau || 0 };
  }
  follow(x, y, from = null) {
    const s = this.#view(), k = s.huong < 0 ? -1 : 1, away = this.isCarried(), ref = from || this.headPose(), now = this.headPose();
    const ox = away ? 0 : s.x + this.dropX(), oy = away ? 0 : s.y;
    const turn = (now.turn - ref.turn) * Math.PI / 180, vx = 200 + (x - ox - 200) * k - ref.x, vy = y - oy - ref.y;
    const nx = now.x + vx * Math.cos(turn) - vy * Math.sin(turn), ny = now.y + vx * Math.sin(turn) + vy * Math.cos(turn);
    return { x: 200 + (nx - 200) * k + ox, y: ny + oy };
  }
  crownPoints() {
    const head = this.el && this.el.dau;
    if (!head) return [];
    return outlinePoints(this.svg, head, (el) => !!(this.markEl && this.markEl.contains(el))).map((q) => ({ x: q.x, y: q.y - q.edge }));
  }
  careLevel(key) {
    let level = 0;
    for (const rig of this.careBy || []) level = Math.max(level, clamp(+(rig.s && rig.s[key]) || 0, 0, 1));
    return level;
  }
  static PAW_LIFT = 100;       // góc treo chân trước lúc được nhấc lên (độ; chìa ra trước, cao ngang vai — thấy rõ trên mép bàn)
  static CHIN_UP = 17;         // đầu ngửa lên bấy nhiêu độ khi được nâng cằm (nhỏ mắt)
  static SHAKE_TURN = 22;      // lắc đầu: biên độ xoay đầu (độ)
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
  care38Probe() {
    const e = this.el, v = this.#careView(this.s), level = (key) => Math.max(0, ...[...(this.heldBy38 || [])].map((rig) => clamp(+(rig.s && rig.s[key]) || 0, 0, 1)));
    return { eyes: [e.matL, e.matR], paw: e.tnBan, head: e.dau, blink: +clamp(v.matY, 0, 1).toFixed(3), lift: +level('petPaw').toFixed(3), chin: +level('petChin').toFixed(3),
             shake: +(v.dau - this.s.dau + RigThu.CHIN_UP * level('petChin')).toFixed(2) };
  }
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
  sitDown() { return this.#khep(this.tl(), 0.4, 0, { ngoi: 1 }); }
  standUp() { return this.#khep(this.tl(), this.s.nam > 0.5 ? 0.55 : 0.35, 0, { ngoi: 0, nam: 0, flop: 0 }); }
  lieDown() { return this.#khep(this.tl(), 0.6, 0, { nam: 1, ngoi: 0, flop: 0 }); }
  sleep(dur = 3) {
    const t = this.tl(), s = this.s;
    t.to(s, { ...LIE, nam: 1, ngoi: 0, duration: s.nam > 0.5 ? 0.2 : 0.6, ease: 'power2.inOut' }, 0);
    t.to(s, { dauY: 16, dauX: 6, dau: -4, matY: 1, taiL: -0.5, taiR: -0.5, duoi: -20, duoiCong: 0.6, cuoi: 0.5, duration: 0.6, ease: 'sine.inOut' }, 0.3);
    for (let a = 0.9; a + 1.6 <= 0.9 + dur; a += 1.6) {
      t.to(s, { tho: 1, dauY: 17.5, duration: 0.8, ease: 'sine.inOut' }, a).to(s, { tho: 0, dauY: 16, duration: 0.8, ease: 'sine.inOut' }, a + 0.8);
    }
    this.#khep(t, 0.5, 0.9 + dur, { nam: 1, flop: 0 });
    return t;
  }
  unwell(hold = 2.5) {
    const t = this.tl(), s = this.s;
    t.to(s, { dauY: 10, dau: -3, matY: 0.55, nhinY: 1.2, taiL: -1, taiR: -1, duoi: -65, duoiCong: -0.2, cuoi: -0.3, duration: 0.6, ease: 'sine.inOut' }, 0);
    t.to(s, { tho: 1, dauY: 13, duration: 0.7, ease: 'sine.inOut' }, 0.7).to(s, { tho: 0, dauY: 10, duration: 0.9, ease: 'sine.inOut' }, 1.4);
    if (hold > 2) this.#chop(t, 0.6 + hold * 0.6);
    this.#khep(t, 0.6, 0.6 + hold);
    return t;
  }
  face(target = 'right') {
    let side = target === 'left' ? -1 : 1;
    if (target && typeof target === 'object') {
      const box = target.getBoundingClientRect ? target.getBoundingClientRect() : null;
      const dx = (typeof target.centerX === 'function' ? target.centerX() : box.left + box.width / 2) - this.centerX();
      side = dx < 0 ? -1 : 1;
    }
    return this.#khep(this.tl(), 0.3, 0, { huong: side });
  }
  exit(to = 'right', distance = null) {
    const t = this.tl(), s = this.s, dir = to === 'left' ? -1 : 1, x0 = s.x;
    let at = this.#dung(t, 0);
    if ((s.huong < 0 ? -1 : 1) !== dir) { t.to(s, { huong: dir, duration: 0.22, ease: 'power1.inOut' }, at); at += 0.22; }
    const far = Math.max(60, (dir * (distance > 0 ? distance : this.#offstage(dir)) - x0) * dir);
    const run = this.#pace(far);
    at = this.#di(t, at, run.cycles, run.beat, { ra: false, quang: dir * far, x0, A: run.A, cao: run.lift });
    t.to(s, { mo: 0, duration: 0.2 }, at - 0.2);
    this.#khep(t, 0.2, at, { x: x0 + dir * far, mo: 0, huong: dir });
    return t;
  }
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
  scratchItch(times = 8) {
    const t = this.tl(), s = this.s, nv = this.nv, C = nv.chanS;
    t.to(s, { ngoi: 1, duration: 0.3, ease: 'power2.inOut' }, 0);
    const T = nv.chanT, shoulderY = Math.min(nv.S0.y, DAT - T.rong * 0.36 - 4 - 0.96 * (T.a + T.b)), neck = { x: nv.S0.x - 9 + nv.dau.dx * 0.35, y: shoulderY + nv.dau.dy * 0.45 };
    const footX = neck.x - (nv.H0.x + 52), footY = (DAT - C.rong * 0.36) - neck.y;
    t.to(s, { snX: footX, snY: footY, dau: 22, dauX: -9, dauY: 9, matY: 0.55, cuoi: 0.6, mieng: 0.25, luoi: nv.loai === 'dog' ? 0.6 : 0, taiR: -0.4, duration: 0.3, ease: 'power2.out' }, 0.2);
    for (let i = 0; i < times * 2; i++) t.to(s, { snY: footY + (i % 2 ? 10 : -8), snX: footX + (i % 2 ? -5 : 4), dau: i % 2 ? 19 : 25, duration: 0.07, ease: 'sine.inOut' }, 0.5 + i * 0.07);
    const end = 0.5 + times * 0.14;
    this.#khep(t, 0.4, end);
    return t;
  }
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
  shiverAtVet(hold = 2) {
    const t = this.tl(), s = this.s;
    const up = this.#dung(t, 0);
    const pose = { truocY: 21, sauY: 24, truocX: -6, dauY: 15, dauX: -7, dau: 8, taiL: -1.9, taiR: -1.9, dongTu: 1.9, matY: -0.2, nhinY: -1.7, lanh: 1, cuoi: -1, mieng: 0.12, ...this.#duoiCua('scared') };
    t.to(s, { ...pose, duration: 0.35, ease: 'power2.out' }, up);
    const from = up + 0.35;
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, 'sweat', from, Math.max(0.4, hold - 0.6));
    for (let a = from, i = 0; a < from + hold - 1e-6; a += 0.05, i++) {
      const g = i % 2 ? -1 : 1;
      t.to(s, { sauX: g * 3, truocX: pose.truocX - g * 2.6, dauX: pose.dauX - g * 1.4, truocY: pose.truocY + (i % 4 < 2 ? 1 : -1), taiL: pose.taiL + g * 0.12, taiR: pose.taiR - g * 0.12, duration: 0.05, ease: 'none' }, a);
    }
    for (let a = from + 0.1, i = 0; a + 0.5 <= from + hold; a += 0.5, i++) t.to(s, { mieng: i % 2 ? 0.05 : 0.3, duration: 0.5, ease: 'sine.inOut' }, a);
    this.#khep(t, 0.45, from + hold);
    return t;
  }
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
  groggy(hold = 2.4) {
    const t = this.tl(), s = this.s, N = this.NGHI, dog = this.nv.loai === 'dog', lying = s.nam > 0.5;
    let at = 0;
    if (!lying) { t.to(s, { ngoi: 1, duration: 0.35, ease: 'power2.inOut' }, 0); at = 0.35; }
    const tail = dog ? { duoi: -70, duoiCong: -0.2 } : this.nv.loai === 'cat' ? { duoi: N.duoi - 30, duoiCong: 0.25 } : {};
    t.to(s, { dauY: 25, dau: 15, dauX: 5, taiL: -1.1, taiR: -1.1, matY: 0.62, nhinY: 1.4, dongTu: 0.75, cuoi: -0.2, mieng: dog ? 0.1 : 0, luoi: dog ? 0.25 : 0, ...tail, duration: 0.5, ease: 'sine.inOut' }, at);
    const from = at + 0.5;
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, 'dizzy', from, Math.max(0.5, hold - 0.4));
    let end = from + hold + 1.2;                                // chu kỳ gật cuối có thể dài quá `hold`: khép về nghỉ SAU nó (không thì tween chồng lên `#khep`)
    for (let a = from, i = 0; a < from + hold - 0.3; a += 1.5, i++) {
      end = Math.max(end, a + 1.5);
      t.to(s, { dauY: 34, dau: 27, dauX: 6, duration: 0.9, ease: 'sine.in' }, a)
       .to(s, { dauY: 28, dau: 8, dauX: 3, duration: 0.18, ease: 'power2.out' }, a + 0.9)
       .to(s, { dauY: 25, dau: 15, dauX: 5, duration: 0.42, ease: 'sine.inOut' }, a + 1.08);
    }
    for (let a = from + 0.2; a < from + hold - 0.4; a += 1.3) t.to(s, { matY: 0.97, duration: 0.5, ease: 'sine.in' }, a).to(s, { matY: 0.62, duration: 0.6, ease: 'sine.out' }, a + 0.55);
    const sway = lying ? 1.6 : 3.2;
    for (let a = from, i = 0; a < from + hold; a += 0.8, i++) t.to(s, { truocX: i % 2 ? -sway : sway, sauX: i % 2 ? sway * 0.4 : -sway * 0.4, duration: 0.8, ease: 'sine.inOut' }, a);
    this.#khep(t, 0.5, end);
    return t;
  }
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
  pawAtCone(times = 3) {
    if (!(this.wearing.has('cone') || this.coneAsked || this.careLevel('petCone') > 0.5)) throw new Error('[character] pawAtCone: the pet is not wearing the cone — wear("cone") or createPet({ wear: ["cone"] }), or let a person putCone(pet) first');
    const t = this.tl(), s = this.s, N = this.NGHI, n = clamp(Math.round(times), 1, 6), rabbit = this.nv.loai === 'rabbit';
    let at = this.#dung(t, 0);
    const lean = { truocY: 4, truocX: 2, dauY: 12, dauX: -4, dau: 0 }, g0 = this.#coneAngle(lean);
    t.to(s, { ...lean, tnNhac: 1, tnGoc: g0, taiL: -0.5, taiR: -0.5, matY: 0.25, cuoi: -0.5, nhinY: 0.6, duration: 0.35, ease: 'power2.out' }, at);
    at += 0.35;
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < 3; j++) t.to(s, { tnGoc: g0 + (j % 2 ? -16 : 16), dau: j % 2 ? -3 : 3, duration: 0.16, ease: 'sine.inOut' }, at + j * 0.16);
      at += 0.52;
      for (let j = 0; j < 4; j++) t.to(s, { dau: j % 2 ? -17 : 17, dauX: lean.dauX + (j % 2 ? -4 : 4), taiL: j % 2 ? -1.3 : 0.4, taiR: j % 2 ? 0.4 : -1.3, tnGoc: g0 - 6, duration: 0.11, ease: 'sine.inOut' }, at + j * 0.11);
      t.to(s, { dau: 0, dauX: lean.dauX, tnGoc: g0, taiL: -0.5, taiR: -0.5, duration: 0.14, ease: 'sine.out' }, at + 0.44);
      at += 0.6;
    }
    t.to(s, { tnNhac: 0, tnGoc: 0, truocY: 0, truocX: 0, duration: 0.35, ease: 'power2.inOut' }, at);
    t.to(s, { ngoi: 1, ...RigThu.EXPRESSIONS.sad, ...this.#duoiCua('sad'), dauY: 13, dau: 8, dauX: 0, duration: 0.5, ease: 'sine.inOut' }, at + 0.1);
    at += 0.6;
    t.to(s, { tho: 1, duration: 0.7, ease: 'sine.inOut' }, at + 0.1).to(s, { tho: 0, duration: 0.7, ease: 'sine.inOut' }, at + 0.8);
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, 'sweat', at, 0.9);
    at += 1.5;
    this.#khep(t, 0.5, at, { ngoi: s.ngoi });
    return t;
  }
  tremble(hold = 2) {
    const t = this.tl(), s = this.s, N = this.NGHI, dog = this.nv.loai === 'dog';
    const up = this.#dung(t, 0);
    t.to(s, { truocY: 9, sauY: 12, dauY: 9, dauX: -4, dau: 6, taiL: -1.6, taiR: -1.6, duoi: dog ? -112 : -84, duoiCong: dog ? -1.1 : 0.45, dongTu: 1.7, nhinY: -0.8, cuoi: -0.6, mieng: 0,
              duration: 0.3, ease: 'power2.out' }, up);
    for (let a = up + 0.3, i = 0; a < up + 0.3 + hold; a += 0.045, i++) t.to(s, { sauX: i % 2 ? -1.3 : 1.3, truocX: i % 2 ? 1 : -1, dauX: -4 + (i % 2 ? 1 : -1), duration: 0.045, ease: 'none' }, a);
    this.#chop(t, up + 0.3 + hold * 0.55);
    this.#khep(t, 0.45, up + 0.3 + hold, { dongTu: N.dongTu });
    return t;
  }
  #toBowl(t) {
    const s = this.s, nv = this.nv, at = this.#dung(t, 0);
    this.bowlDip = DAT - 30 - (nv.S0.y + 20 + nv.dau.dy + nv.mom.y * (nv.headScale || 1));
    t.to(s, { truocY: 20, dauX: nv.dau.dx + 4, dauY: this.bowlDip, dau: 18, taiL: 0.2, taiR: 0.2, nhinY: 1.6, matY: 0.3, cuoi: 0.5, duration: 0.4, ease: 'power2.inOut' }, at);
    return at + 0.4;
  }
  eat(dur = 2) {
    const t = this.tl(), s = this.s, at = this.#toBowl(t);
    for (let a = at, i = 0; a + 0.35 <= at + dur + 1e-6; a += 0.35, i++) t.to(s, { mieng: i % 2 ? 0.05 : 0.4, gape: i % 2 ? 0 : 0.6, dauY: this.bowlDip + (i % 2 ? 0 : 3), duration: 0.35, ease: 'sine.inOut' }, a);
    if (this.nv.loai === 'dog') this.#vay(t, at, Math.max(2, Math.floor(dur / 0.3)), 18, 0.3, 10);
    this.#khep(t, 0.4, at + dur);
    return t;
  }
  drink(dur = 2) {
    const t = this.tl(), s = this.s, at = this.#toBowl(t);
    for (let a = at, i = 0; a + 0.16 <= at + dur; a += 0.16, i++) t.to(s, { luoi: i % 2 ? 0.1 : 0.9, mieng: i % 2 ? 0.1 : 0.3, dauY: this.bowlDip + (i % 2 ? 0 : 2), duration: 0.16, ease: 'sine.inOut' }, a);
    this.#khep(t, 0.4, at + dur);
    return t;
  }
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
  openMouth(hold = 1.2) {
    const t = this.tl(), s = this.s;
    t.to(s, { dau: -10, dauY: -3, mieng: 0.95, gape: 1, luoi: 0.25, matY: 0.3, taiL: 0.3, taiR: 0.3, duration: 0.3, ease: 'power2.out' }, 0);
    t.to(s, { mieng: 0.85, gape: 0.9, duration: hold * 0.5, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.3);
    this.#khep(t, 0.35, 0.3 + hold);
    return t;
  }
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
  fetch(distance = 260, { delay = 0.7 } = {}) {
    const t = this.tl(), s = this.s, x0 = s.x, dir = s.huong < 0 ? -1 : 1, d = Math.max(60, distance);
    let at = this.#dung(t, 0);
    t.to(s, { taiL: 0.9, taiR: 0.9, cuoi: 1, mieng: 0.4, luoi: 0.6, nhinX: dir * 2, duration: 0.25 }, at);
    at = Math.max(at, delay);
    const run = this.#pace(d);
    at = this.#di(t, at, run.cycles, run.beat, { ra: false, quang: dir * d, x0, A: run.A, cao: run.lift });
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
  static TOY_KINDS = { rope: 1, bone: 2, squeaky: 2 };   // tên → loại đồ chơi (1 dây thừng, 2 khúc xương)
  static TUG_STANCE = { tnX: 12, txX: 8, snX: -12, sxX: -6, toy: 1, mieng: 0, matY: 0.45, cuoi: 0.2, taiL: -0.3, taiR: -0.3, duoi: 20, nhinY: 0 };
  static TUG_A = { truocX: -13, sauX: -9, truocY: 9, sauY: 5, dauY: 21, dauX: 9 };
  static TUG_B = { truocX: 2, sauX: 1, truocY: 5, sauY: 3, dauY: 21, dauX: 15 };
  static TUG_HALF = 0.45;      // giây mỗi nhịp kéo (một lần giật hay một lần bị lôi) — người chấm xem thưa (~1 khung / giây) thấy được cả hai thế
  static TUG_ROPE = { along: 0.15, reach: 0.14 };   // × chiều cao người: dây dài ngang chừng ấy từ tay tới mõm; tay người cầm dây ở trước người chừng ấy — mõm cách giữa người `along + reach`
  static LEAN_EDGE = 0.085;    // dựa chân: ngực con chó nằm cách giữa người chừng ấy × chiều cao người (mép ngoài ống chân ~0,09 — ép sát chân)
  #personMetrics(person, name) {
    const frame = this.svg.getBoundingClientRect(), scale = Math.min(frame.width / KHUNG.w, frame.height / KHUNG.h) || 1;
    const real = person && person.live ? person.live : person;        // mỏ neo của `conversation()` ({ centerX, live }) — cỡ lấy từ người thật
    const node = real && real.svg ? real.svg : real, box = node && node.getBoundingClientRect ? node.getBoundingClientRect() : null;
    const cx = person && typeof person.centerX === 'function' ? person.centerX() : box ? box.left + box.width / 2 : null;
    if (cx === null || !box) throw new Error(`[character] ${name}(person): needs a person rig (createCharacter(...).rig) or an element`);
    const unit = Math.min(box.width / 400, box.height / 470);        // khung người 400 × 470 (rig-svg.js)
    return { cx, H: unit * 470 * 0.96, scale };
  }
  #quayVe(t, at, side) {
    if ((this.s.huong < 0 ? -1 : 1) === side) return at;
    t.to(this.s, { huong: side, duration: 0.22, ease: 'power1.inOut' }, at);
    return at + 0.22;
  }
  #buocToi(t, at, dx, x0) {
    if (Math.abs(dx) < 3) return at;
    return this.#di(t, at, Math.max(2, Math.round(Math.abs(dx) / 40)), 0.5, { quang: dx, x0 });
  }
  #buocThoiGian(dx) { return Math.abs(dx) < 3 ? 0 : Math.max(2, Math.round(Math.abs(dx) / 40)) * 0.5; }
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
      const snout = this.centerX() + (this.nv.S0.x + this.nv.dau.dx + 30 - 200) * side * scale;
      dx = ((cx - side * 0.13 * H) - snout) / scale;
      if (dx * side < 0) dx = 0;
    } else dx = +distance > 0 ? held * Math.max(60, +distance) : 0;          // không đích, không quãng: kiệu tại chỗ
    const dir = dx < 0 ? -1 : dx > 0 ? 1 : side;
    let at = this.#dung(t, 0);
    at = this.#quayVe(t, at, target ? side : dir);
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
  leanOnLeg(person = null, hold = 2) {
    this.#only('leanOnLeg', ['dog']);
    if (person !== null && typeof person !== 'object') throw new Error('[character] leanOnLeg(person): needs the standing person to lean on (a person rig)');
    const t = this.tl(), s = this.s, x0 = s.x, held = s.huong < 0 ? -1 : 1, h = clamp(+hold || 2, 0.8, 8);
    const { cx, H, scale } = person ? this.#personMetrics(person, 'leanOnLeg') : { cx: this.centerX() + held, H: 1, scale: 1 };       // không có người: dựa vào khoảng không, tại chỗ
    const side = cx - this.centerX() < 0 ? -1 : 1, lean = { truocX: 14, sauX: 10 };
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
  tugOfWar(person = null, hold = 2.4) {
    this.#only('tugOfWar', ['dog']);
    if (person !== null && typeof person !== 'object') throw new Error('[character] tugOfWar(person): needs the person holding the other end (a person rig — they pullToy(pet) at the same time)');
    const t = this.tl(), s = this.s, h = clamp(+hold || 2.4, 1, 8), plan = this.tugPlan(person, h);
    const { A, B } = { A: RigThu.TUG_A, B: RigThu.TUG_B }, half = RigThu.TUG_HALF;
    let at = this.#dung(t, 0);
    at = this.#quayVe(t, at, plan.side);
    t.to(s, { truocY: 10, dauY: 26, dauX: 14, dau: 12, mieng: 0.5, duration: 0.25, ease: 'power2.in' }, at);
    t.set(s, { toy: 1 }, at + 0.25);
    const stance = { ...RigThu.TUG_STANCE };
    delete stance.toy;
    t.to(s, { ...stance, ...A, duration: 0.3, ease: 'power2.out' }, at + 0.28);
    at += 0.6;
    const n = Math.max(2, Math.round(h / half));
    for (let i = 0; i < n; i++) t.to(s, { ...(i % 2 ? B : A), duration: half, ease: 'sine.inOut' }, at + i * half);        // giật ngược / bị lôi
    for (let a = at, j = 0; a < at + n * half; a += 0.13, j++) t.to(s, { dau: 12 + (j % 2 ? 11 : -11), dauX: 12 + (j % 2 ? 3 : -3), duration: 0.13, ease: 'sine.inOut' }, a);
    this.#vay(t, at, Math.max(4, Math.round(n * half / 0.12)), 30, 0.12, 22);
    at += n * half;
    t.set(s, { toy: 0 }, at);                    // nhả dây
    this.#khep(t, 0.45, at, { huong: plan.side });
    return t;
  }
  pet40Probe() {
    const e = this.el, s = this.s, on = (el) => (el && el.style.display !== 'none' ? el : null), keys = ['toy', 'toyF', 'truocX', 'truocY', 'sauY', 'dauY', 'dau', 'gape', 'mieng', 'matY', 'ngoi', 'howl', 'dirtA'];
    return { s: Object.fromEntries(keys.map((k) => [k, +(+s[k] || 0).toFixed(3)])), toy: on(e.toyM), floor: on(e.toyFG), howl: on(e.howlG),
             dirt: on(e.dirtG) ? [...e.dirtG.children].slice(1).filter((c) => +c.getAttribute('opacity') > 0.3) : [], end: s.toy >= 0.5 ? this.ropeEnd() : null };
  }
  tugPlan(person, hold = 2.4) {
    const held = this.s.huong < 0 ? -1 : 1, side = person ? (this.#personMetrics(person, 'tugOfWar').cx - this.centerX() < 0 ? -1 : 1) : held;        // không có người: giằng co với sợi dây trong không khí, theo hướng đang quay
    const a = this.ropeEnd({ huong: side, ...RigThu.TUG_STANCE, ...RigThu.TUG_A }), b = this.ropeEnd({ huong: side, ...RigThu.TUG_STANCE, ...RigThu.TUG_B });
    return { side, lead: (this.s.ngoi ? 0.32 : 0) + (held !== side ? 0.22 : 0) + 0.6, swing: a && b ? { dx: b.x - a.x, dy: b.y - a.y } : { dx: 0, dy: 0 } };
  }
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
  goIn(distance = 90) {
    const t = this.tl(), s = this.s, x0 = s.x, dir = s.huong < 0 ? -1 : 1;
    let at = this.#dung(t, 0);
    at = this.#di(t, at, Math.max(2, Math.round(Math.abs(distance) / 40)), 0.5, { quang: dir * distance, x0 });
    this.#khep(t, 0.5, at, { x: x0 + dir * distance, nam: 1, ngoi: 0 });
    return t;
  }
  comeOut(distance = 120) {
    const t = this.tl(), s = this.s, x0 = s.x, held = s.huong < 0 ? -1 : 1, out = -held;
    let at = 0;
    if (s.nam > 0.5) { t.to(s, { nam: 0, ...Object.fromEntries(Object.keys(LIE).map((k) => [k, this.NGHI[k]])), duration: 0.5, ease: 'power2.inOut' }, 0); at = 0.5; }
    t.to(s, { huong: out, duration: 0.22, ease: 'power1.inOut' }, at); at += 0.22;
    at = this.#di(t, at, Math.max(2, Math.round(Math.abs(distance) / 40)), 0.5, { quang: out * distance, x0 });
    this.#khep(t, 0.4, at, { x: x0 + out * distance, huong: out, nam: 0 });
    return t;
  }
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
  sneeze() {
    const t = this.tl(), s = this.s;
    t.to(s, { dau: -14, dauY: -5, matY: 0.6, mieng: 0.35, taiL: 0.4, taiR: 0.4, duration: 0.35, ease: 'sine.in' }, 0);
    t.to(s, { dau: 24, dauY: 13, dauX: 6, matY: 1, mieng: 0.8, truocY: 6, sauY: -2, taiL: -0.9, taiR: -0.9, duration: 0.1, ease: 'power3.out' }, 0.45);
    t.to(s, { dau: 4, dauY: 3, dauX: 0, mieng: 0.05, matY: 0.3, truocY: 0, sauY: 0, duration: 0.3, ease: 'sine.inOut' }, 0.8);
    this.#chop(t, 1.25);
    this.#khep(t, 0.35, 1.45);
    return t;
  }
  pant(dur = 2) {
    const t = this.tl(), s = this.s;
    t.to(s, { mieng: 0.75, luoi: 1, matY: 0.35, taiL: -0.3, taiR: -0.3, cuoi: 0.3, duration: 0.25 }, 0);
    for (let a = 0.25, i = 0; a + 0.13 <= 0.25 + dur; a += 0.13, i++) t.to(s, { tho: i % 2 ? 0 : 1, dauY: i % 2 ? 0 : 2, mieng: i % 2 ? 0.7 : 0.82, duration: 0.13, ease: 'sine.inOut' }, a);
    this.#khep(t, 0.4, 0.25 + dur);
    return t;
  }
  yawn() {
    const t = this.tl(), s = this.s;
    t.to(s, { dau: -12, dauY: -4, mieng: 1, gape: 1, luoi: 0.3, matY: 1, taiL: -0.5, taiR: -0.5, duration: 0.5, ease: 'sine.inOut' }, 0);
    t.to(s, { mieng: 0.05, gape: 0, luoi: 0, dau: 0, dauY: 0, matY: 0.4, duration: 0.35, ease: 'sine.inOut' }, 1.15);
    t.to(s, { mieng: 0.15, duration: 0.1, yoyo: true, repeat: 1 }, 1.55);
    this.#khep(t, 0.35, 1.8);
    return t;
  }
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
      t.to(s, { dauY: 3, truocY: 2, duration: 0.07, ease: 'sine.in' }, at - 0.07)
       .to(s, { mieng: 0.95, gape: 0.85, dau: -18, dauY: -10, dauX: 5, truocY: -8, duoi: 24, taiL: 0.2, taiR: 0.2, sua: 1, duration: 0.12, ease: 'power2.out' }, at)
       .to(s, { mieng: 0.1, gape: 0, dau: 0, dauY: 0, dauX: 0, truocY: 0, duoi: 14, taiL: 1, taiR: 1, sua: 0, duration: 0.22, ease: 'power2.in' }, at + 0.42);
      at += 0.75;
    }
    this.#khep(t, 0.35, at);
    return t;
  }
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
  givePaw() {
    const t = this.tl(), s = this.s;
    t.to(s, { ngoi: 1, duoi: -22, duration: 0.3, ease: 'power2.inOut' }, 0);
    t.to(s, { tnNhac: 1, tnGoc: 84, dau: 6, cuoi: 0.9, taiL: 0.6, taiR: 0.6, duration: 0.3, ease: 'back.out(1.6)' }, 0.3);
    for (let i = 0; i < 4; i++) t.to(s, { tnGoc: i % 2 ? 84 : 70, duration: 0.17, ease: 'sine.inOut' }, 0.65 + i * 0.17);
    this.#chop(t, 0.9);
    this.#khep(t, 0.45, 1.45);
    return t;
  }
  sniff() {
    const t = this.tl(), s = this.s;
    t.to(s, { truocY: 13, dauX: 20, dauY: 40, dau: 16, taiL: -0.4, taiR: -0.4, duoi: -30, nhinY: 1.5, cuoi: 0, duration: 0.4, ease: 'power2.inOut' }, 0);
    for (let i = 0; i < 6; i++) t.to(s, { dauX: i % 2 ? 16 : 25, dauY: i % 2 ? 41 : 38, duration: 0.16, ease: 'sine.inOut' }, 0.4 + i * 0.16);
    this.#vay(t, 0.4, 6, 8, 0.16, -30);
    this.#khep(t, 0.4, 1.4);
    return t;
  }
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
  purr() {
    const t = this.tl(), s = this.s;
    t.to(s, { matY: 0.92, cuoi: 1, taiL: 0.3, taiR: 0.3, dau: 7, dauY: 2, duration: 0.3, ease: 'power2.out' }, 0);
    for (let i = 0; i < 14; i++) t.to(s, { tho: i % 2 ? 0 : 1, duration: 0.09, ease: 'sine.inOut' }, 0.3 + i * 0.09);      // rung
    t.to(s, { dau: -7, dauX: -3, duration: 0.5, ease: 'sine.inOut' }, 0.5).to(s, { dau: 6, dauX: 3, duration: 0.5, ease: 'sine.inOut' }, 1.0);
    t.to(s, { duoiCong: 0.35, duration: 0.6, ease: 'sine.inOut', yoyo: true, repeat: 1 }, 0.3);
    this.#khep(t, 0.4, 1.6);
    return t;
  }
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
  static GROOM_BEAT = 0.9;       // giây mỗi lần quệt chân lên mặt (lên + xuống), chậm cho người xem thưa
  static GROOM_REACH = 176;      // góc treo của chân trước lúc quệt tới tai (độ; liếm chân là 112)
  static LOAF = { truocY: 30, sauY: 30, tnX: -10, txX: -6, snX: 4, sxX: -2, dauY: 14, dauX: -9, dau: -3, matY: 0.55, cuoi: 1, taiL: -0.2, taiR: -0.2, duoi: -30, duoiCong: 0.9, dongTu: 1.15 };
  static BLINK_BEAT = 2.6;       // giây mỗi lần chớp chậm: nhắm 0,8 — giữ 1,0 — mở 0,8
  static TOY_X = 74;             // cuộn len nằm cách tâm thân chừng ấy (đơn vị khung, về phía đầu)
  static TOY_HOP = 15;           // mỗi cú vờn cuộn len nảy xa thêm chừng ấy
  static BOX_X = 112;            // hộp cách tâm thân chừng ấy lúc hiện ra
  static FLOP = { truocY: 44, sauY: 40, tnX: 62, txX: 52, snX: -34, sxX: -42, dauY: 22, dauX: 6, dau: 62, matY: 0.72, taiL: -1.2, taiR: -1.2, cuoi: 0.9, duoi: -62, dongTu: 1.1 };
  #veDot40(s, H, S, ng) {
    const e = this.el, nv = this.nv, f = (v) => v.toFixed(2);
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
  groomFace(times = 3) {
    this.#only('groomFace', ['cat']);
    const t = this.tl(), s = this.s, n = clamp(Math.round(times), 1, 6), beat = RigThu.GROOM_BEAT, N = this.NGHI;
    t.to(s, { ngoi: 1, duration: 0.25, ease: 'power2.inOut' }, 0);
    t.to(s, { tnNhac: 1, tnGoc: 112, gp: 1, dau: 13, dauX: -3, dauY: 9, matY: 0.6, nhinY: 1.5, taiL: -0.2, taiR: -0.2, duration: 0.4, ease: 'power2.out' }, 0.15);
    for (let i = 0; i < 2; i++) {
      const a = 0.6 + i * 0.45;
      t.to(s, { luoi: 0.8, mieng: 0.3, dauY: 11, duration: 0.15, ease: 'power1.out' }, a).to(s, { luoi: 0, mieng: 0.05, dauY: 8, duration: 0.2, ease: 'power1.in' }, a + 0.2);
    }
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
  loaf(hold = 2) {
    this.#only('loaf', ['cat']);
    const t = this.tl(), s = this.s, h = Math.max(0.8, hold);
    t.to(s, { ngoi: 0, ...RigThu.LOAF, duration: 0.7, ease: 'power2.inOut' }, 0);
    for (let a = 0.8, i = 0; a < 0.7 + h; a += 0.7, i++) t.to(s, { tho: i % 2 ? 0 : 1, duration: 0.7, ease: 'sine.inOut' }, a);      // thở chậm
    this.#khep(t, 0.55, 0.7 + h);
    return t;
  }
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
  archBack(hold = 1.4) {
    this.#only('archBack', ['cat']);
    const t = this.tl(), s = this.s, h = Math.max(0.8, hold);
    let at = this.#dung(t, 0);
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
  sitInBox(hold = 2) {
    this.#only('sitInBox', ['cat']);
    const t = this.tl(), s = this.s, h = Math.max(0.8, hold), x0 = s.x, dir = s.huong < 0 ? -1 : 1, bx = x0 + dir * RigThu.BOX_X, N = this.NGHI;
    t.set(s, { boxX: bx }, 0);
    t.fromTo(s, { box: 0 }, { box: 1, duration: 0.4, ease: 'back.out(2.2)', immediateRender: false }, 0);
    let at = this.#dung(t, 0.1);
    t.to(s, { truocY: 14, sauY: 6, dauY: 5, dauX: 8, nhinX: 2, taiL: 0.8, taiR: 0.8, dongTu: 1.7, duoi: -30, duration: 0.3, ease: 'power2.out' }, at);
    for (let k = 0; k < 4; k++) t.to(s, { sauX: k % 2 ? -3 : 3, duoi: k % 2 ? -38 : -26, duration: 0.1, ease: 'sine.inOut' }, at + 0.3 + k * 0.1);
    at += 0.8;
    t.to(s, { x: bx, duration: 0.5, ease: 'sine.inOut' }, at);
    t.to(s, { y: -62, truocY: -6, sauY: -2, tnX: 12, txX: 12, snX: -8, duration: 0.25, ease: 'power2.out' }, at).to(s, { y: 6, truocY: 0, sauY: 0, tnX: 0, txX: 0, snX: 0, duration: 0.25, ease: 'power2.in' }, at + 0.25);
    t.to(s, { ngoi: 1, duoi: 0, dongTu: 1, nhinX: 0, dauX: 0, dauY: -3, dau: 0, duration: 0.3 }, at + 0.3);
    at += 0.6;
    t.to(s, { matY: 0.85, cuoi: 1, taiL: 0.2, taiR: 0.2, duration: 0.35, ease: 'power2.out' }, at);
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, 'heart', at + 0.3, Math.max(0.4, h - 0.5));
    for (let a = at + 0.2, i = 0; a < at + h; a += 0.1, i++) t.to(s, { tho: i % 2 ? 0 : 1, duration: 0.1, ease: 'sine.inOut' }, a);
    t.to(s, { dau: 4, dauX: 2, duration: 0.7, ease: 'sine.inOut', yoyo: true, repeat: 1 }, at + 0.3);
    at += h;
    t.to(s, { matY: N.matY, duration: 0.15 }, at);
    t.to(s, { x: x0, duration: 0.5, ease: 'sine.inOut' }, at + 0.1);
    t.to(s, { y: -58, truocY: -6, tnX: 12, txX: 12, duration: 0.25, ease: 'power2.out' }, at + 0.1).to(s, { y: 0, truocY: 3, tnX: 0, txX: 0, duration: 0.25, ease: 'power2.in' }, at + 0.35);
    t.to(s, { box: 0, duration: 0.35, ease: 'back.in(2)' }, at + 0.75);
    this.#khep(t, 0.4, at + 0.65, { x: x0 });
    return t;
  }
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
  flop() {
    this.#only('flop', ['rabbit']);
    const t = this.tl(), s = this.s;
    let at = this.#dung(t, 0);
    t.to(s, { nghieng: -7, truocY: -3, taiL: -0.3, taiR: -0.3, duration: 0.2, ease: 'power2.out' }, at);       // chao đảo trước khi đổ
    t.set(s, { nam: 1, flop: 1 }, at + 0.2);
    t.to(s, { y: -5, duration: 0.1, ease: 'power2.out' }, at + 0.2).to(s, { y: 0, duration: 0.15, ease: 'bounce.out' }, at + 0.3);
    this.#khep(t, 0.4, at + 0.2, { nam: 1, flop: 1, ngoi: 0 });
    t.to(s, { nghieng: 0, duration: 0.3, ease: 'power2.out' }, at + 0.35);
    for (let a = at + 0.7, i = 0; i < 2; a += 0.8, i++) t.to(s, { tho: 1 - i % 2, duration: 0.8, ease: 'sine.inOut' }, a);
    t.to(s, { taiR: -0.8, duration: 0.15, yoyo: true, repeat: 1 }, at + 1.5).to(s, { tho: 0, duration: 0.2 }, at + 2.3);
    return t;
  }
  periscope(hold = 1.6) {
    this.#only('periscope', ['rabbit']);
    const t = this.tl(), s = this.s, h = Math.max(0.8, hold);
    let at = this.#dung(t, 0);
    t.to(s, { truocY: -34, truocX: -22, sauY: -9, sauX: -4, snX: 6, sxX: 6, tnNhac: 1, txNhac: 1, tnGoc: 38, txGoc: 28, dauY: -4, dau: 0, taiL: -0.3, taiR: -0.3, matY: -0.1, nhinY: -0.6, dongTu: 1.2,
              duration: 0.45, ease: 'power2.out' }, at);
    at += 0.55;
    const look = [[-7, -1.4], [7, 1.4], [-5, -1], [5, 1]];
    const k = Math.max(2, Math.floor(h / 0.6));
    for (let i = 0; i < k; i++) { const [d, nx] = look[i % 4]; t.to(s, { dau: d, nhinX: nx, dauX: d * 0.6, duration: 0.3, ease: 'sine.inOut' }, at + i * (h / k)); }
    at += h;
    t.to(s, { dau: 0, nhinX: 0, dauX: 0, duration: 0.2 }, at);
    this.#khep(t, 0.5, at + 0.1);
    return t;
  }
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
    t.to(s, { taiL: -0.3, taiR: 0.45, duration: 0.4, ease: 'sine.inOut' }, at + h * 0.45);
    t.to(s, { dau: -3, dauX: -2, duration: 0.5, ease: 'sine.inOut' }, at + h * 0.3);
    at += h;
    t.to(s, { nose: 0, ria: 0, twitch: 0, mieng: 0, duration: 0.2 }, at);
    this.#khep(t, 0.4, at + 0.1);
    return t;
  }
  chew(times = 4) {
    const t = this.tl(), s = this.s, N = this.NGHI;
    t.to(s, { dau: N.dau - 4, dauY: N.dauY - 2, matY: 0.4, cuoi: 0.8, taiL: 0.5, taiR: 0.5, duration: 0.15, ease: 'power2.out' }, 0);
    const beat = RigThu.CHEW_BEAT;
    for (let i = 0; i < times; i++) {
      const a = 0.15 + i * beat;
      t.to(s, { mieng: 0.5, gape: 0.8, dauY: N.dauY + 1.5, dau: N.dau - 1, duration: beat * 0.35, ease: 'sine.out' }, a)
       .to(s, { mieng: 0.04, gape: 0, dauY: N.dauY - 2.5, dau: N.dau - 5, duration: beat * 0.35, ease: 'sine.in' }, a + beat * 0.5);
    }
    const end = 0.15 + times * beat;
    for (let i = 0; i < 2; i++) t.to(s, { luoi: 0.55, mieng: 0.22, duration: 0.1, ease: 'power2.out' }, end + i * 0.3).to(s, { luoi: 0, mieng: 0, duration: 0.14, ease: 'power2.in' }, end + i * 0.3 + 0.12);
    this.#khep(t, 0.35, end + 0.65);
    return t;
  }
  static CHEW_BEAT = 0.45;      // giây mỗi nhịp nhai (đợt 36: 0,24 → 0,45)
  #only(name, kinds) {
    if (kinds.includes(this.nv.loai)) return;
    const say = { dog: 'dogs', cat: 'cats', rabbit: 'the rabbit' };
    throw new Error(`[character] ${name}: not for ${this.nv.loai === 'rabbit' ? 'a rabbit' : `a ${this.nv.loai}`} — ${name} is for ${kinds.map((k) => say[k]).join(' and ')}`);
  }
  rollOver(hold = 2.4) {
    this.#only('rollOver', ['dog', 'cat']);
    const t = this.tl(), s = this.s, dog = this.nv.loai === 'dog';
    let at = this.#dung(t, 0);
    t.to(s, { truocY: 12, sauY: 12, nam: 0, dau: 6, dauY: 6, taiL: 0.3, taiR: 0.3, cuoi: 0.8, duration: 0.35, ease: 'power2.in' }, at);
    at += 0.35;
    const up = { tnNhac: 1, txNhac: 1, tnGoc: -24, txGoc: -8, snX: 10, sxX: 18, snY: -12, sxY: -6 };
    t.to(s, { lan: 1, ...up, dau: -24, dauX: 0, dauY: 0, mieng: 0.5, luoi: dog ? 0.9 : 0.3, matY: 0.4, taiL: -0.5, taiR: -0.5, duoi: dog ? -96 : -70, duoiCong: dog ? -0.6 : 0.3,
              duration: 0.5, ease: 'power2.inOut' }, at);
    at += 0.5;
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
  chaseTail(turns = 3) {
    this.#only('chaseTail', ['dog']);
    const t = this.tl(), s = this.s, x0 = s.x, y0 = s.y, co0 = s.co, held = s.huong < 0 ? -1 : 1, n = clamp(Math.round(turns), 1, 5);
    const R = RigThu.SPIN_RADIUS, per = RigThu.SPIN_TURN;
    let at = this.#dung(t, 0);
    t.to(s, { taiL: 0.9, taiR: 0.9, cuoi: 1, mieng: 0.5, luoi: 0.5, dongTu: 1.4, nhinX: -2.8, dauX: -28, dauY: -4, dau: 30, truocY: 8, sauY: -4, duoi: 70, duoiCong: 1.5,
              duration: 0.3, ease: 'power2.out' }, at);
    t.set(s, { spinX: x0, spinR: held * R }, at);
    t.to(s, { spin: 1, duration: 0.3 }, at);
    at += 0.25;
    const go = (c) => {
      const th = 2 * Math.PI * c, cos = Math.cos(th), sin = Math.sin(th), a = Math.min(1, c * 3, (n - c) * 3);
      Object.assign(s, this.#buoc(c * 3.2, a, 14, 10));
      s.huong = held * (Math.abs(cos) < 0.02 ? (cos < 0 ? -0.02 : 0.02) : cos);
      s.x = x0 + held * R * sin;
      s.co = co0 * (1 - 0.16 * (1 - cos) / 2 * a);
      s.spinA = th; s.duoi = 70 + 14 * Math.sin(th * 3); s.mieng = 0.3 + 0.4 * Math.max(0, Math.sin(th * 4));
    };
    const pr = { _c: 0, get c() { return this._c; }, set c(v) { this._c = v; go(v); } };
    t.to(pr, { c: n, duration: n * per, ease: 'none' }, at);
    at += n * per;
    t.set(s, { huong: held, x: x0, y: y0, co: co0, rise: 0 }, at);
    t.to(s, { spin: 0, duration: 0.6 }, at);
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
  static KNEAD_BEAT = 0.6;     // giây mỗi lần ấn (đợt 35, lượt ba: 0,36 — người chấm xem thưa chỉ thấy một chân nhấc nhẹ)
  static SPIN_RADIUS = 82;     // đường kính vòng ≥ một thân chó (vai–hông + hai bề dày thân ≈ 142)
  static SPIN_TURN = 1.3;      // giây mỗi vòng — người chấm xem thưa (~1 khung / giây)
  static SPIN_DEPTH = 14;      // vệt bụi: phía xa vòng cao hơn phía gần chừng ấy (đơn vị khung) — con chó KHÔNG nâng lên (bối cảnh 3D đổ bóng
  knead(times = 6) {
    this.#only('knead', ['cat']);
    const t = this.tl(), s = this.s;
    let at = this.#dung(t, 0);
    t.to(s, { truocY: 16, sauY: 6, tnX: 10, txX: 10, dau: -6, dauX: RigThu.KNEAD_HEAD.x, dauY: RigThu.KNEAD_HEAD.y, matY: 0.95, cuoi: 1, taiL: 0.3, taiR: 0.3, duoi: 30, duoiCong: 0.6, duration: 0.35, ease: 'power2.out' }, at);
    at += 0.3;
    const beat = RigThu.KNEAD_BEAT, end = at + times * beat;
    for (let i = 0; i < times; i++) {
      const a = at + i * beat, k = i % 2 ? 'tx' : 'tn', o = i % 2 ? 'tn' : 'tx';
      t.to(s, { [k + 'Nhac']: 1, [k + 'Goc']: RigThu.KNEAD_ANGLE, [k + 'Y']: 0, [k + 'X']: 12, [o + 'Nhac']: 0, [o + 'Y']: 0, [o + 'X']: 10, truocY: 6, duration: 0.18, ease: 'power2.out' }, a)
       .to(s, { [k + 'Nhac']: 0, truocY: 20, duration: 0.18, ease: 'power2.in' }, a + beat * 0.65);
    }
    for (let a = at, i = 0; a < end; a += 0.09, i++) t.to(s, { tho: i % 2 ? 0 : 1, duration: 0.09, ease: 'sine.inOut' }, a);      // gừ gừ
    t.to(s, { dau: -2, dauX: RigThu.KNEAD_HEAD.x - 2, duration: 0.6, ease: 'sine.inOut', yoyo: true, repeat: 1 }, at + 0.4);
    if (RigThu.AUTO_MARKS) markTweens(t, this.m, 'heart', at + 0.2, Math.max(0.4, times * beat - 0.6));      // làm nũng, khoái chí
    this.#khep(t, 0.4, end);
    return t;
  }
  static LICK_BEAT = 1.0;      // giây mỗi cái liếm (đợt 35, lượt ba: 0,4; đợt 40 C: 0,8 → 1,0 — cái liếm có đoạn giữ trên đích)
  static LICK_REACH = 1.9;     // lưỡi thè tối đa dài thêm bấy nhiêu lần (đợt 40 C: 1,2 → 1,9) — tools/scene.py dùng cùng số này cho bàn tay chìa ra
  static LICK_FLOOR = { dau: 8, dauX: 12, dauY: 0, liem: 1, liemGoc: 66 };
  static LICK_HELD = { dau: -18, dauX: 10, dauY: -62, liem: 1, liemGoc: 150 };
  static LICK_REAR = { truocY: -36, truocX: 10, sauY: 2, tnNhac: 1, txNhac: 1, tnGoc: 112, txGoc: 102, dau: -12, dauX: 12, dauY: -12, liem: 1, liemGoc: 108 };
  static standing(who) { return !!(who && who.s && typeof who.seatY === 'function' && !(who.s.seat > 0.5)); }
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
  lick(target = null, times = 5, { face = null } = {}) {
    this.#only('lick', ['dog', 'cat']);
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
    const pose = carried ? RigThu.LICK_HELD : RigThu.LICK_FLOOR;
    t.to(s, { ...pose, luoi: 0.5, matY: 0.6, cuoi: 1, taiL: 0.6, taiR: 0.6, mieng: 0.45, duration: 0.3, ease: 'power2.out' }, at);
    at += 0.3;
    const beat = RigThu.LICK_BEAT;
    for (let i = 0; i < times; i++) {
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
  #behind(target) {
    const mid = (this.nv.H0.x + this.nv.S0.x) / 2;
    if (target && typeof target.x === 'number' && typeof target.centerX !== 'function' && !target.getBoundingClientRect) return target.x - mid;
    const frame = this.svg.getBoundingClientRect(), scale = Math.min(frame.width / KHUNG.w, frame.height / KHUNG.h) || 1;
    const box = target && target.getBoundingClientRect ? target.getBoundingClientRect() : null;
    const there = target && typeof target.centerX === 'function' ? target.centerX() : box ? box.left + box.width / 2 : null;
    if (there === null) throw new Error('[character] hide(target): target must be a rig, an element or { x, y } in the pet frame');
    return this.s.x + (there - this.centerX()) / scale + (200 - mid);
  }
  hide(target = null, { peeks = 2 } = {}) {
    const t = this.tl(), s = this.s, x0 = s.x, held = s.huong < 0 ? -1 : 1, dog = this.nv.loai === 'dog', rabbit = this.nv.loai === 'rabbit';
    const mid = target ? this.#behind(target) : x0, way = Math.abs(mid - x0) < 1 ? held : mid < x0 ? -1 : 1;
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
  eatCarrot(bites = 4) {
    this.#only('eatCarrot', ['rabbit']);
    const t = this.tl(), s = this.s, n = clamp(Math.round(bites), 2, 8), bite = RigThu.BITE;
    t.to(s, { ngoi: 1, duration: 0.25, ease: 'power2.inOut' }, 0);
    t.to(s, { tnNhac: 1, txNhac: 1, tnGoc: 132, txGoc: 122, truocY: -5, dau: 5, dauY: 3, nhinY: 1, matY: 0.25, cuoi: 0.6, taiL: 0.15, taiR: 0.15, duration: 0.35, ease: 'power2.out' }, 0.1);
    t.fromTo(s, { carrot: 0 }, { carrot: 1, duration: 0.12, ease: 'none', immediateRender: false }, 0.3);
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
  static EXPRESSIONS = {
    happy:   { taiL: 0.8, taiR: 0.8, matY: 0.45, cuoi: 1, mieng: 0.45, luoi: 0.7, dau: -4, dongTu: 1.1 },
    excited: { taiL: 1, taiR: 1, matY: 0.1, cuoi: 1, mieng: 0.6, luoi: 0.9, dau: -8, dauY: -3, dongTu: 1.35 },
    sad:     { taiL: -1.1, taiR: -1.1, matY: 0.12, nhinY: -1.3, dongTu: 1.45, lanh: 1, cuoi: -1, mieng: 0, dau: 7, dauY: 9 },
    scared:  { taiL: -1.6, taiR: -1.6, matY: -0.1, dongTu: 1.8, nhinY: -0.6, cuoi: -0.6, mieng: 0, dau: 6, dauY: 8, dauX: -4 },
    angry:   { taiL: -0.5, taiR: -0.5, matY: 0.35, dongTu: 0.5, cuoi: -0.9, mieng: 0.32, nanh: 1, dau: -4, dauY: 4 },
    curious: { taiL: 1, taiR: 0.25, matY: -0.08, dongTu: 1.55, nhinY: -0.5, cuoi: 0.25, mieng: 0, dau: 18, dauX: 4 },
    guilty:  { taiL: -1.3, taiR: -1.3, matY: 0.1, nhinY: -1.9, nhinX: 1.4, dongTu: 1.4, lanh: 0.7, cuoi: -0.6, mieng: 0, dau: 9, dauY: 12 },
    pain:    { taiL: -1.3, taiR: -1.3, matY: 1, nhan: 1, cuoi: -0.8, mieng: 0.18, dau: 5, dauY: 7 },
    sleepy:  { taiL: -0.5, taiR: -0.5, matY: 0.78, nhinY: 1, cuoi: 0, mieng: 0, dau: 5, dauY: 9 },
  };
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
  express(name = 'happy', hold = 1.4, { mark = null } = {}) {
    const face = RigThu.EXPRESSIONS[name];
    if (!face) throw new Error(`[character] no pet expression "${name}" (available: ${Object.keys(RigThu.EXPRESSIONS).join(', ')})`);
    const t = this.tl(), s = this.s, N = this.NGHI, loai = this.nv.loai, dog = loai === 'dog', cat = loai === 'cat';
    const into = name === 'scared' ? 0.18 : 0.32, end = into + hold;
    let at = 0;
    if (['scared', 'excited'].includes(name) || (name === 'angry' && cat)) at = this.#dung(t, 0);
    t.to(s, { ...face, ...this.#duoiCua(name), duration: into, ease: name === 'scared' ? 'back.out(2)' : 'power2.out' }, at);
    const stop = at + end;
    if (name === 'happy') {
      if (dog) this.#vay(t, at + 0.1, Math.max(2, Math.floor(hold / 0.13)), 40, hold / Math.max(2, Math.floor(hold / 0.13)));
      else if (cat) t.to(s, { duoi: N.duoi + 18, duoiCong: N.duoiCong + 0.4, duration: 0.5, ease: 'sine.inOut' }, at);                 // mèo vui: đuôi dựng, chóp cong
      this.#chop(t, at + hold * 0.6);
    } else if (name === 'excited') {
      for (let a = at + 0.1; a < stop - 0.35; a += 0.36) t.to(s, { y: -14, duration: 0.16, ease: 'power2.out' }, a).to(s, { y: 0, duration: 0.16, ease: 'power2.in' }, a + 0.16);
      if (dog) this.#vay(t, at + 0.1, Math.max(2, Math.floor(hold / 0.09)), 46, hold / Math.max(2, Math.floor(hold / 0.09)));
      else if (cat) for (let a = at + 0.1, i = 0; a < stop - 0.2; a += 0.1, i++) t.to(s, { duoiCong: N.duoiCong + (i % 2 ? 0.5 : 0.3), duration: 0.1, ease: 'sine.inOut' }, a);
    } else if (name === 'sad') {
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
      if (hold > 1.2) t.to(s, { dau: -14, dauX: -3, taiL: 0.3, taiR: 1, duration: 0.35, ease: 'power2.inOut' }, at + hold * 0.55);
      this.#chop(t, at + hold * 0.35);
    } else if (name === 'guilty') {
      t.to(s, { nhinY: 1.2, duration: 0.3, ease: 'sine.inOut' }, at + hold * 0.45).to(s, { nhinY: face.nhinY, duration: 0.3, ease: 'sine.inOut' }, at + hold * 0.75);
      if (dog) this.#vay(t, at + 0.2, Math.max(2, Math.floor((hold - 0.2) / 0.22)), 10, (hold - 0.2) / Math.max(2, Math.floor((hold - 0.2) / 0.22)), -50);
    } else if (name === 'pain') {
      for (let a = at + into + 0.1, i = 0; a < stop - 0.2; a += 0.32, i++) t.to(s, { mieng: i % 2 ? 0.18 : 0.3, truocY: i % 2 ? 2 : 4, duration: 0.16, ease: 'sine.inOut' }, a);
    } else if (name === 'sleepy') {
      t.to(s, { dauY: face.dauY + 6, matY: 0.95, duration: Math.min(1.2, hold * 0.5), ease: 'sine.in' }, at + into)
       .to(s, { dauY: face.dauY - 1, matY: 0.6, duration: 0.18, ease: 'power2.out' }, at + into + Math.min(1.2, hold * 0.5));
      if (hold > 2) t.to(s, { mieng: 0.9, luoi: 0.3, matY: 1, duration: 0.35, ease: 'power2.out' }, at + hold * 0.7).to(s, { mieng: 0, luoi: 0, matY: face.matY, duration: 0.3, ease: 'power2.in' }, at + hold * 0.7 + 0.5);
    }
    const autoMark = { scared: '!', curious: '?', sleepy: 'zzz', happy: 'heart', excited: 'heart', angry: 'anger', guilty: 'sweat', pain: 'sweat' }[name];
    if (mark !== false && (mark || (RigThu.AUTO_MARKS && autoMark))) markTweens(t, this.m, mark || autoMark, at + 0.1, Math.max(0.3, end - 0.35));
    this.#khep(t, 0.45, stop);
    return t;
  }
  mark(kind = null) {
    if (kind !== null && !MARKS.includes(kind)) throw new Error(`[character] no mark "${kind}" (available: ${MARKS.join(', ')})`);
    const t = this.tl();
    if (kind) markTweens(t, this.m, kind, 0, null); else markOff(t, this.m, 0);
    t.to({}, { duration: 0.3 }, 0);
    return t;
  }
  static MARKS = MARKS;
  lightShade(dx, dy, amount, rgb, glow, dark, fill, fillAmount) { if (this.shadeEl) this.shadeEl.set(dx, dy, amount, rgb, glow, dark, fill, fillAmount); }
  lightBounce(rgb, amount) { if (this.shadeEl && this.shadeEl.bounce) this.shadeEl.bounce(rgb, amount); }
  static AUTO_MARKS = true;
  mood(name = null, { mark = null } = {}) {
    if (name !== null && !RigThu.EXPRESSIONS[name]) throw new Error(`[character] no pet mood "${name}" (available: ${Object.keys(RigThu.EXPRESSIONS).join(', ')})`);
    if (!this.baseRest) this.baseRest = this.NGHI;
    const face = name ? { ...RigThu.EXPRESSIONS[name], ...this.#duoiCua(name) } : {};
    const keep = Object.fromEntries(Object.entries(face).filter(([key]) => !['dauX'].includes(key)).map(([key, value]) => [key, ['dau', 'dauY'].includes(key) ? value * 0.6 : value]));
    this.NGHI = Object.freeze({ ...this.baseRest, ...keep });
    this.moodName = name;
    const t = this.#khep(this.tl(), 0.4, 0);
    if (name && mark) markTweens(t, this.m, mark, 0, null);
    else if (!name) markOff(t, this.m, 0);
    return t;
  }
}
return { RigThu };
})();
__m['runtime/rig-anthro.js'] = (function () {
const ANTHROPOMORPHIC_RUNTIME = 'm5-8-anthro/1';
const ANTHRO_PROFILES = {
  capybara: {
    id: 'capybara',
    name: 'Capybara (QA biped)',
    rigFamily: 'humanoid_compatible',
    geometryClass: 'B_geometry_extension',
    version: 1,
    actions: ['idle', 'march', 'wave', 'speak', 'sitDown', 'standUp'],
    expressions: ['neutral', 'happy', 'sad', 'angry', 'surprised'],
    speech: true,
    props: ['cup', 'clipboard', 'phone'],
    wear: ['mask', 'gloves', 'cap'],
    limits: ['no long tail', 'no phoneme-level lip-sync', 'no quadruped actions', 'not visually approved'],
  },
};
function anthroTemplate(profile) {
  const p = ANTHRO_PROFILES[profile];
  if (!p) throw new Error(`[anthro] unsupported geometryProfile "${profile}" (available: ${Object.keys(ANTHRO_PROFILES).join(', ')})`);
  return { ...p, actions: [...p.actions], expressions: [...p.expressions], wear: [...p.wear], props: [...p.props],
           configGroups: ['proportions', 'arms', 'legs', 'faceShape', 'features', 'colors'] };
}
function anthroDefinition(profile, outfit, definitionToInternal) {
  const p = anthroTemplate(profile);
  const fur = '#876442', furDark = '#63472e', furLight = '#a98258';
  const publicDefinition = {
    ...(outfit || {}),
    name: p.name,
    backHair: 'none',
    mauSoSau: 'skin',
    colors: { skin: fur, skinShadow: furDark, hair: furDark, hairHighlight: furLight,
              top: '#4a6b78', topShadow: '#39515c', trousers: '#4b4438', shoes: '#3d352b',
              accent: '#b98452', lips: '#70483c', iris: '#241a12', brows: furDark,
              fur: fur, furLight: furLight, furDark: furDark, nose: '#39291f', earInner: '#c08e79' },
    proportions: undefined,
    coDau: 1.24, coThan: 0.94, coChan: 0.92, dauLech: 10, torsoWidth: 1.12,
    daiCanhTay: 1.02, daiCangTay: 0.82, dayTay: 0.88, coBanTay: 1.05,
    daiDui: 1.18, daiOng: 1.08, dayChan: 1.12, cachChan: 15, coBanChan: 1.08,
    tayDai: false, skirt: null,
    khuon: { rong: 50, cao: 40, cam: 40, yRong: -8, tranVuong: 0.42, hamVuong: 0.34, rongTran: 0.98, rongCam: 0.9 },
    matX: 22, matY: -2, mayY: -24, maY: 20, maX: 33, miengY: 35, moiRong: 2,
    taiX: 43, maRong: 9, miengRong: 1.65, netLech: 20,
    muiY: 12, muiCo: 1,
    may: { dai: 8, day: 3, cong: 1.4, thon: 0.2, xech: 0 },
    nghi: { cuoi: 0.2, mieng: 0.12, batL: 8, batR: 8, cangL: -18, cangR: -18 },
    dau: () => 'M -48 -40 Q -48 -54 -32 -57 Q 0 -63 32 -57 Q 48 -54 48 -40 '
             + 'L 47 6 Q 46 26 30 36 Q 0 46 -30 36 Q -46 26 -47 6 Z',
    toc: (p, m) => `<g id="${p}-tocTruoc" fill="${m.toc}">
      <path d="M -30 -52 Q -16 -62 0 -55 Q 16 -62 30 -52 Q 12 -57 0 -51 Q -12 -57 -30 -52 Z"/>
      <path d="M -42 -45 Q -46 -58 -34 -61" fill="none" stroke="${m.tocSang}" stroke-width="2" opacity=".5"/>
    </g>`,
    mat: (p, ben, m) => `<g id="${p}-mat${ben}">
      <ellipse rx="8" ry="7" fill="#f7ead8"/>
      <g id="${p}-nguoi${ben}"><ellipse rx="6.4" ry="6" fill="${m.mat}"/>
        <circle cx="1.6" cy="-1.8" r="1.8" fill="#fff"/><circle cx="-2" cy="2" r=".7" fill="#fff" opacity=".7"/></g>
    </g>`,
    mui: (m) => `<ellipse cx="0" cy="2" rx="9" ry="5.5" fill="${m.nose || '#39291f'}"/>
      <path d="M -2.5 6 Q 0 9 2.5 6" stroke="#1f1712" stroke-width="1.1" fill="none" stroke-linecap="round"/>`,
    net: (p, m) => `<g>
      <ellipse cx="0" cy="24" rx="25" ry="16" fill="${m.furLight || m.da}" opacity=".9"/>
      <path d="M -21 18 Q -10 12 0 14 Q 10 12 21 18" fill="none" stroke="${m.furDark || m.daToi}" stroke-width="1.3" opacity=".6"/>
      <ellipse cx="-43" cy="-39" rx="6.5" ry="7.5" fill="${m.earInner || '#c08e79'}"/>
      <ellipse cx="43" cy="-39" rx="6.5" ry="7.5" fill="${m.earInner || '#c08e79'}"/>
    </g>`,
    anthropomorphicProfile: profile,
    runtimeRequirements: { runtime: '0.81.0', rig: 'humanoid', geometryClass: p.geometryClass, contract: ANTHROPOMORPHIC_RUNTIME },
  };
  return definitionToInternal(publicDefinition);
}
return { ANTHROPOMORPHIC_RUNTIME, ANTHRO_PROFILES, anthroTemplate, anthroDefinition };
})();
__m['runtime/characters.js'] = (function () {
const suonTu = (diem) => ['L', 'R'].map((b) => { const g = b === 'L' ? -1 : 1;
  const ngoai = diem.map(([x, y]) => `${g * x} ${y}`), trong = diem.map(([x, y]) => `${g * (x - 5)} ${y}`).reverse();
  return `M ${ngoai.join(' L ')} L ${trong.join(' L ')} Z`; }).join(' ');
const vaiCo = (m) => `
        <path d="M -28.5 -96 Q -22 -102.5 -12.2 -103.5 L -8.5 -96 Z" fill="${m.ao}"/>
        <path d="M 28.5 -96 Q 22 -102.5 12.2 -103.5 L 8.5 -96 Z" fill="${m.ao}"/>`;
const giayKin = (soc) => (p, ben, m, ong) => `
          <g id="${p}-ban${ben}">
            <path d="M -12 ${ong - 6} h 24 v 11 q 0 7 -7 7 h -10 q -7 0 -7 -7 z" fill="${m.giay}"/>
            ${soc ? `<path d="M -12 ${ong + 1} h 24" stroke="${soc}" stroke-width="2.2"/>` : ''}
          </g>`;
const theTen = (x, y, mauDai, vien) => `
        <rect x="${x}" y="${y}" width="13" height="16" rx="1.6" fill="#fdfdfd" stroke="${vien}" stroke-width="1"/>
        <rect x="${x}" y="${y}" width="13" height="4.4" rx="1.6" fill="${mauDai}"/>
        <circle cx="${x + 4}" cy="${y + 9}" r="2.1" fill="#c8ced6"/>
        <path d="M ${x + 7.4} ${y + 8} h 3.6 M ${x + 7.4} ${y + 10.6} h 2.6 M ${x + 2.4} ${y + 13.4} h 8.4" stroke="#aab2bd" stroke-width="0.9" stroke-linecap="round"/>`;
const dauChan = (x, y, k, xoay = 0) => `<g transform="translate(${x} ${y}) rotate(${xoay}) scale(${k})">
          <ellipse cx="0" cy="1.6" rx="3.2" ry="2.6"/><circle cx="-3.6" cy="-2" r="1.3"/><circle cx="-1.2" cy="-3.7" r="1.3"/><circle cx="1.2" cy="-3.7" r="1.3"/><circle cx="3.6" cy="-2" r="1.3"/></g>`;
const ongNgheVatCo = (ong, vien) => `
        <g fill="none" stroke-linecap="round">
          ${['M -13.5 -103 Q -29 -90 -21.500 -63', 'M 13.5 -103 Q 29 -90 21.500 -66']
            .map((d) => `<path d="${d}" stroke="${vien}" stroke-width="5"/><path d="${d}" stroke="${ong}" stroke-width="3"/>`).join('')}
          <path d="M 21.500 -66 q -3.200 4 -2.600 9 M 21.500 -66 q 3.200 4 2.600 9" stroke="#b9c0c9" stroke-width="2.2"/>
          <circle cx="18.900" cy="-56.500" r="1.7" fill="#e6eaef" stroke="${vien}" stroke-width="0.8"/>
          <circle cx="24.100" cy="-56.500" r="1.7" fill="#e6eaef" stroke="${vien}" stroke-width="0.8"/>
          <circle cx="-21.500" cy="-59" r="5.4" fill="#c3c9d1" stroke="${vien}" stroke-width="1.5"/>
          <circle cx="-21.500" cy="-59" r="2.9" fill="#eef0f4" stroke="#8d949f" stroke-width="1.2"/>
        </g>`;
const AO_MO = 'M -31 20 Q 0 26 31 20 L 29 -40 Q 29.5 -70 35 -88 Q 30 -97 20 -101 Q 10 -105 0 -105'
            + ' Q -10 -105 -20 -101 Q -30 -97 -35 -88 Q -29.5 -70 -29 -40 Z';
const DO_MO = {
  ao: () => AO_MO,
  suon: suonTu([[35, -88], [29.5, -70], [29, -40], [31, 20]]),
  damSuon: 0.3,
  coAo: (p, m) => `${vaiCo(m)}
        <path d="M -11 -102 L 11 -102 L 0 -82 Z" fill="${m.da}"/>
        <path d="M -12.6 -103.5 L 0 -80.500 L 12.6 -103.5" stroke="${m.aoToi}" stroke-width="3.4" fill="none" stroke-linejoin="round" stroke-linecap="round"/>
        <path d="M -14 -111 Q 0 -99 14 -111 L 12.500 -101.500 Q 0 -93.500 -12.500 -101.500 Z" fill="#cfe8f1" stroke="${m.vienNet}" stroke-width="1"/>
        <path d="M -9.500 -103.500 Q 0 -97.500 9.500 -103.500" stroke="#9fc6d4" stroke-width="0.9" fill="none"/>`,
  phuKien: (p, m) => `
      <g id="${p}-phuKien">
        <path d="M -22 -60 h 14 v 13 q 0 3 -3 3 h -8 q -3 0 -3 -3 z" fill="${m.aoToi}" opacity=".55"/>
        <path d="M -22 -60 h 14 v 13 q 0 3 -3 3 h -8 q -3 0 -3 -3 z" fill="none" stroke="${m.vienNet}" stroke-width="1.2" stroke-linejoin="round"/>
        <path d="M -18.500 -66 v 9" stroke="#f1c232" stroke-width="2" stroke-linecap="round"/>
        <path d="M -14.500 -65 v 8" stroke="#2f6fd0" stroke-width="2" stroke-linecap="round"/>
        ${theTen(8.5, -66, m.phuKien, m.vienNet)}
        <path d="M 15 -66 v -3" stroke="${m.vienNet}" stroke-width="1.6" stroke-linecap="round"/>
        <path d="M -29.500 13 Q 0 19 29.500 13" stroke="${m.aoToi}" stroke-width="1.3" fill="none"/>
      </g>`,
  phuKienTren: () => '',
  giay: giayKin('#c9d0d8'),
  daiTayAo: 1.1, xeoTayAo: 4, rongTayAo: 1.22, vienGau: 0, mauGau: null, netGau: null, lechGau: 0, boGocTayAo: 4,
  tayDai: false, huyHieu: '', mauSoSau: 'mu',
};
const AO_DD = 'M -32 18 Q 0 28 32 18 Q 29 -10 26 -42 Q 27 -70 35 -88 Q 30 -97 20 -101 Q 10 -105 0 -105'
            + ' Q -10 -105 -20 -101 Q -30 -97 -35 -88 Q -27 -70 -26 -42 Q -29 -10 -32 18 Z';
const DO_DD = {
  ao: () => AO_DD,
  suon: suonTu([[35, -88], [27, -70], [26, -42], [29, -10], [32, 18]]),
  damSuon: 0.28,
  coAo: (p, m) => `${vaiCo(m)}
        <path d="M -13 -104 L 13 -104 L 13 -100 Q 0 -84 -13 -100 Z" fill="${m.da}"/>
        <path d="M -13.6 -102.500 Q 0 -83 13.6 -102.500" stroke="#ffffff" stroke-width="2.8" fill="none" stroke-linecap="round"/>`,
  phuKien: (p, m) => `
      <g id="${p}-phuKien">
        <clipPath id="${p}-aoCat"><path d="${AO_DD}"/></clipPath>
        <g clip-path="url(#${p}-aoCat)" fill="#ffffff" opacity=".5">
          ${[[-17, -72, 0.95, -12], [3, -62, 0.8, 10], [-8, -44, 0.9, 16], [19, -40, 0.85, -8], [-21, -24, 0.8, 8],
             [6, -22, 0.9, -14], [24, -12, 0.8, 12], [-28, -50, 0.75, 20], [-2, 16, 0.85, 6], [29, -66, 0.7, -18]]
            .map((d) => dauChan(...d)).join('')}
        </g>
        ${['L', 'R'].map((b) => { const g = b === 'L' ? -1 : 1; return `
        <path d="M ${g * 8} -6 H ${g * 25} L ${g * 26.500} 12 Q ${g * 17} 15.500 ${g * 8} 14.500 Z" fill="${m.ao}" stroke="${m.vienNet}" stroke-width="1.3" stroke-linejoin="round"/>
        <path d="M ${g * 8} -2.500 H ${g * 25.300}" stroke="#ffffff" stroke-width="1.6"/>`; }).join('')}
        <rect x="-23" y="-66" width="14" height="6.500" rx="1.5" fill="#fdfdfd" stroke="${m.vienNet}" stroke-width="0.9"/>
        <path d="M -20.500 -62.700 h 9" stroke="${m.phuKien}" stroke-width="1.3" stroke-linecap="round"/>
        <path d="M 15 -70 v 7" stroke="${m.phuKien}" stroke-width="3" stroke-linecap="round"/>
        <circle cx="15" cy="-58.500" r="5" fill="#fdfdfd" stroke="${m.vienNet}" stroke-width="1.3"/>
        <path d="M 15 -58.500 v -2.800 M 15 -58.500 l 2 1.200" stroke="${m.vienNet}" stroke-width="1" stroke-linecap="round"/>
      </g>`,
  phuKienTren: () => '',
  giay: giayKin('#ef9db0'),
  daiTayAo: 0.85, xeoTayAo: 9, rongTayAo: 1.4, vienGau: 1.8, mauGau: '#ffffff', netGau: null, lechGau: 1.5, boGocTayAo: 6,
  tayDai: false, huyHieu: '',
};
const AO_BL = 'M -34 38 Q 0 42 34 38 Q 31 0 27 -42 Q 28 -70 35 -88 Q 30 -97 20 -101 Q 10 -105 0 -105'
            + ' Q -10 -105 -20 -101 Q -30 -97 -35 -88 Q -28 -70 -27 -42 Q -31 0 -34 38 Z';
const innerShirtColor = (m) => m.aoTrong || m.aoToi;
const stethoscopeColor = (m) => m.ongNghe || m.phuKien;
const DO_BL = {
  ao: () => AO_BL,
  suon: suonTu([[35, -88], [28, -70], [27, -42], [31, 0], [34, 38]]),
  damSuon: 0.6,
  coAo: (p, m) => `${vaiCo(m)}
        <path d="M -11.500 -104 L 11.500 -104 L 0 -68 Z" fill="${innerShirtColor(m)}"/>
        <path d="M -12.500 -104 L 0 -67 L -9 -74 L -15.500 -84 L -9.500 -87.500 Z" fill="${m.ao}" stroke="${m.vienNet}" stroke-width="1.2" stroke-linejoin="round"/>
        <path d="M 12.500 -104 L 0 -67 L 9 -74 L 15.500 -84 L 9.500 -87.500 Z" fill="${m.ao}" stroke="${m.vienNet}" stroke-width="1.2" stroke-linejoin="round"/>`,
  phuKien: (p, m) => `
      <g id="${p}-phuKien">
        <path d="M 0 -67 V 40" stroke="${m.vienNet}" stroke-width="1.2"/>
        ${[-50, -28, -6].map((y) => `<circle cx="3.6" cy="${y}" r="1.9" fill="#dfe3e8" stroke="${m.vienNet}" stroke-width="0.8"/>`).join('')}
        <!-- túi ngực đặt THẤP hơn chạc tai nghe (chạc dừng ở y −55), không thì bút đâm vào ống nghe -->
        <path d="M 9 -47 h 13.500 v 14 h -13.500 z" fill="none" stroke="${m.vienNet}" stroke-width="1.2" stroke-linejoin="round"/>
        <path d="M 12.500 -52.500 v 8" stroke="#2f6fd0" stroke-width="2.1" stroke-linecap="round"/>
        <path d="M 16.500 -51.500 v 7" stroke="#d6453d" stroke-width="2.1" stroke-linecap="round"/>
        ${['L', 'R'].map((b) => { const g = b === 'L' ? -1 : 1; return `
        <path d="M ${g * 9} 6 H ${g * 27.500} L ${g * 29} 28 H ${g * 9} Z" fill="none" stroke="${m.vienNet}" stroke-width="1.2" stroke-linejoin="round"/>`; }).join('')}
        ${theTen(-22.500, -47, innerShirtColor(m), m.vienNet)}
        <path d="M -16 -47 v -2.500" stroke="${m.vienNet}" stroke-width="1.6" stroke-linecap="round"/>
        ${STETHOSCOPE_MARK}${ongNgheVatCo(stethoscopeColor(m), m.vienNet)}
      </g>`,
  phuKienTren: (p, m) => ongNgheVatCo(stethoscopeColor(m), m.vienNet),
  giay: giayKin(null),
  daiTayAo: 1, xeoTayAo: 3, rongTayAo: 1.12, vienGau: 0, mauGau: null, netGau: null, lechGau: 0, boGocTayAo: 3,
  tayDai: true, huyHieu: '',
};
const STETHOSCOPE_MARK = '<!--stethoscope-->';
const DO_BL_PLAIN = {
  ...DO_BL,
  phuKien: (p, m) => DO_BL.phuKien(p, m).split(STETHOSCOPE_MARK)[0] + '\n      </g>',
  phuKienTren: () => '',
};
const { mauSoSau: _capColor, ...PLAIN_BASE } = DO_MO;
const OUTFIT_TEE = {
  ...PLAIN_BASE,
  coAo: (p, m) => `${vaiCo(m)}
        <path d="M -12 -103 Q 0 -90 12 -103 Z" fill="${m.da}"/>
        <path d="M -13.500 -104 Q 0 -89 13.500 -104" stroke="${m.aoToi}" stroke-width="3" fill="none" stroke-linecap="round"/>`,
  phuKien: (p, m) => `
      <g id="${p}-phuKien">
        <path d="M -29.500 13 Q 0 19 29.500 13" stroke="${m.aoToi}" stroke-width="1.3" fill="none"/>
      </g>`,
  phuKienTren: () => '',
};
const OUTFIT_SHIRT = {
  ...PLAIN_BASE,
  tayDai: true,
  coAo: (p, m) => `${vaiCo(m)}
        <path d="M -9 -103 L 9 -103 L 0 -91 Z" fill="${m.da}"/>
        <path d="M -14 -106 L 0 -91 L -9.500 -84 Z M 14 -106 L 0 -91 L 9.500 -84 Z" fill="${m.ao}" stroke="${m.vienNet}" stroke-width="1.1" stroke-linejoin="round"/>`,
  phuKien: (p, m) => `
      <g id="${p}-phuKien">
        <path d="M 0 -90 V 15" stroke="${m.aoToi}" stroke-width="1.3"/>
        ${[-76, -58, -40, -22, -4].map((y) => `<circle cx="0" cy="${y}" r="1.700" fill="${m.cuc || '#f4f6f8'}" stroke="${m.vienNet}" stroke-width="0.700"/>`).join('')}
        <path d="M 11 -66 h 13 v 12 q 0 2.500 -2.500 2.500 h -8 q -2.500 0 -2.500 -2.500 z" fill="none" stroke="${m.aoToi}" stroke-width="1.200" stroke-linejoin="round"/>
        <path d="M -29.500 13 Q 0 19 29.500 13" stroke="${m.aoToi}" stroke-width="1.3" fill="none"/>
      </g>`,
  phuKienTren: () => '',
};
const AO_DRESS = 'M -29 3 Q 0 8 29 3 L 29 -40 Q 29.5 -70 35 -88 Q 30 -97 20 -101 Q 10 -105 0 -105'
               + ' Q -10 -105 -20 -101 Q -30 -97 -35 -88 Q -29.5 -70 -29 -40 Z';
const OUTFIT_DRESS = {
  ...OUTFIT_TEE,
  ao: () => AO_DRESS,
  suon: suonTu([[35, -88], [29.5, -70], [29, -40], [29, 3]]),
  skirt: { kind: 'skirt', length: 1.05, flare: 9 },
  daiTayAo: 0.75, rongTayAo: 1.3,
  phuKien: (p) => `
      <g id="${p}-phuKien"></g>`,
};
const OUTFIT_HOODIE = {
  ...PLAIN_BASE,
  tayDai: true,
  coAo: (p, m) => `
        <path d="M -27 -93 Q -30 -112 0 -113 Q 30 -112 27 -93 Q 14 -84 0 -84 Q -14 -84 -27 -93 Z" fill="${m.aoToi}" stroke="${m.vienNet}" stroke-width="1.100" stroke-linejoin="round"/>
        ${vaiCo(m)}
        <path d="M -11 -103 Q 0 -86 11 -103 Z" fill="${m.da}"/>
        <path d="M -13 -104 Q 0 -84 13 -104" stroke="${m.ao}" stroke-width="4" fill="none" stroke-linecap="round"/>`,
  phuKien: (p, m) => `
      <g id="${p}-phuKien">
        <path d="M -5 -88 V -64 M 5 -88 V -66" stroke="${m.day || '#f4f6f8'}" stroke-width="1.800" stroke-linecap="round"/>
        <path d="M -19 -22 H 19 L 24 6 H -24 Z" fill="none" stroke="${m.aoToi}" stroke-width="1.500" stroke-linejoin="round"/>
        <path d="M -30 11 Q 0 17 30 11" stroke="${m.aoToi}" stroke-width="2.600" fill="none"/>
      </g>`,
  phuKienTren: () => '',
};
const AO_SUIT = 'M -32 27 Q 0 32 32 27 Q 30 0 27 -42 Q 28 -70 35 -88 Q 30 -97 20 -101 Q 10 -105 0 -105'
              + ' Q -10 -105 -20 -101 Q -30 -97 -35 -88 Q -28 -70 -27 -42 Q -30 0 -32 27 Z';
const OUTFIT_SUIT = {
  ...DO_BL,
  ao: () => AO_SUIT,
  suon: suonTu([[35, -88], [28, -70], [27, -42], [30, 0], [32, 27]]),
  damSuon: 0.45,
  coAo: (p, m) => `${DO_BL.coAo(p, m)}
        <path d="M -3 -99 H 3 L 4.500 -92 L 0 -72 L -4.500 -92 Z" fill="${m.caVat || m.phuKien || m.aoToi}" stroke="${m.vienNet}" stroke-width="0.800" stroke-linejoin="round"/>
        <path d="M -3.500 -103 H 3.500 L 3 -98 H -3 Z" fill="${m.caVat || m.phuKien || m.aoToi}" stroke="${m.vienNet}" stroke-width="0.800" stroke-linejoin="round"/>`,
  phuKien: (p, m) => `
      <g id="${p}-phuKien">
        <path d="M 0 -67 V 29" stroke="${m.vienNet}" stroke-width="1.200"/>
        ${[-44, -24].map((y) => `<circle cx="3.600" cy="${y}" r="2" fill="${m.cuc || m.aoToi}" stroke="${m.vienNet}" stroke-width="0.800"/>`).join('')}
        <path d="M 10 -62 h 12" stroke="${m.vienNet}" stroke-width="1.300" stroke-linecap="round"/>
        ${['L', 'R'].map((b) => { const g = b === 'L' ? -1 : 1; return `
        <path d="M ${g * 10} 2 H ${g * 26}" stroke="${m.vienNet}" stroke-width="1.300" stroke-linecap="round"/>`; }).join('')}
      </g>`,
  phuKienTren: () => '',
};
const KIT = {
  boDo: { doMo: DO_MO, aoDauChan: DO_DD, aoBlouse: DO_BL, plainCoat: DO_BL_PLAIN, tee: OUTFIT_TEE, shirt: OUTFIT_SHIRT,
          dress: OUTFIT_DRESS, hoodie: OUTFIT_HOODIE, suit: OUTFIT_SUIT },
  AO: { doMo: AO_MO, aoDauChan: AO_DD, aoBlouse: AO_BL },
  suonTu, vaiCo, giayKin, theTen, dauChan, ongNgheVatCo,
};
function dungDau(goc) {
  const m0 = goc.mau;
  const surgeon = {
    ...goc, ...DO_MO,
    ten: 'Bác sĩ nam — đồ mổ',
    coDau: 1.3, dauLech: 10, coThan: 0.97, coChan: 0.76,
    daiCanhTay: 1.05, daiCangTay: 0.8, dayTay: 0.85, coBanTay: 1.05,
    daiDui: 1.25, daiOng: 1.2, dayChan: 1.05, cachChan: 15, coBanChan: 1.05,
    may: { dai: 11.5, day: 4.4, cong: 1.2, thon: 0.3, xech: 2 },
    nghi: { batL: 10, batR: 10, cangL: -13, cangR: -13, cuoi: 0.8, mieng: 0.1, mayL: 0.1, mayR: 0.1 },
    khuon: { rong: 50, cao: 54, cam: 52, yRong: -8, tranVuong: 0.08, hamVuong: 0.08, rongTran: 1.09, rongCam: 1.07 },
    matX: 20, matY: 3, mayY: -15, maX: 32, maY: 26, miengY: 29,
    moiRong: 1.3, taiX: 51, maRong: 8, miengRong: 1.35, tocLech: 4, netLech: 13,
    mau: { ...m0, da: '#eabf9c', daToi: '#cf9b78', toc: '#241f1b', tocSang: '#4b4139',
           ma: '#e0968a', mat: '#33210f',
           ao: '#2f9e8f', aoToi: '#237a6e', quan: '#2f9e8f', giay: '#f1f3f5', phuKien: '#1f5f8f', vienNet: '#12403a',
           mu: '#237a6e', muSang: '#4fb8a9' },
    toc: (p, m) => `
              <g id="${p}-tocSau" fill="${m.toc}">
                <path d="M -44 6 Q -50 -30 -28 -50 Q -4 -60 14 -54 L 14 -32 Q -8 -38 -22 -24 Q -33 -12 -33 6 Z"/>
              </g>
              <g id="${p}-tocTruoc" fill="${m.toc}">
                <path d="M -51 2 Q -55 -40 -20 -56 Q 16 -68 42 -46 Q 54 -34 51 2 Q 45 -24 22 -33 Q 2 -39 -16 -31 Q -36 -22 -51 2 Z"/>
                <path d="M -50 0 Q -52 12 -47 22 Q -42 10 -43 -6 Z"/>
                <path d="M 50 0 Q 52 12 47 22 Q 42 10 43 -6 Z"/>
                <path d="M -30 -46 Q -6 -56 16 -50" stroke="${m.tocSang}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".75"/>
                <path d="M 24 -42 Q 38 -36 45 -26" stroke="${m.tocSang}" stroke-width="2.2" fill="none" stroke-linecap="round" opacity=".6"/>
              </g>`,
    mu: (p, m) => `
                <path d="M -53 -14 Q -58 -64 0 -66 Q 58 -64 53 -14 Q 30 -30 0 -30 Q -30 -30 -53 -14 Z" fill="${m.mu}"/>
                <path d="M -53 -14 Q -30 -30 0 -30 Q 30 -30 53 -14 L 52 -21 Q 30 -37 0 -37 Q -30 -37 -52.500 -21 Z" fill="${m.muSang}"/>
                <path d="M -30 -56 Q -6 -63 14 -58" stroke="${m.muSang}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".7"/>`,
    mat: (p, ben, m) => `
            <g id="${p}-mat${ben}">
              <ellipse rx="9.5" ry="10.5" fill="#fff"/>
              <g id="${p}-nguoi${ben}">
                <circle r="7.2" cy="0.4" fill="${m.mat}"/>
                <circle r="4" cy="1.6" fill="#17110c"/>
                <circle cx="-2.6" cy="-3.2" r="2.6" fill="#fff"/>
              </g>
              <path d="M -9.5 -4 Q 0 -12.5 9.5 -4" stroke="#17110c" stroke-width="2.8" fill="none" stroke-linecap="round"/>
            </g>`,
    mui: (m) => `<path d="M -2 6 q -4 5 2 6" stroke="${m.daToi}" stroke-width="1.8" stroke-linecap="round" fill="none"/>`,
  };
  const nurse = {
    ...goc, ...DO_DD,
    ten: 'Điều dưỡng — áo dấu chân',
    coDau: 1.42, dauLech: 9, coThan: 0.92, coChan: 0.68,
    daiCanhTay: 1, daiCangTay: 0.7, dayTay: 0.75, coBanTay: 1,
    daiDui: 1.3, daiOng: 1.2, dayChan: 1, cachChan: 14, coBanChan: 1,
    may: { dai: 10, day: 2.8, cong: 3.2, thon: 0.5, xech: -1 },
    nghi: { batL: 15, batR: 15, cangL: -9, cangR: -9, cuoi: 1, mieng: 0.45, mayL: 0.25, mayR: 0.25 },
    khuon: { rong: 48, cao: 56, cam: 57, yRong: -10, tranVuong: 0.06, hamVuong: -0.04, rongTran: 1.09, rongCam: 1.07 },
    matX: 20, matY: 2, mayY: -18, maX: 31, maY: 24, miengY: 30,
    moiRong: 1.2, taiX: 49, maRong: 11, miengRong: 1.4, tocLech: 5, netLech: 13,
    mau: { ...m0, toc: '#4d3122', tocSang: '#8a5c3a', ma: '#f3a2a2', mat: '#4a2e18',
           ao: '#ef9db0', aoToi: '#d97f95', quan: '#3d5a80', giay: '#f5f5f5', phuKien: '#d9506e', vienNet: '#7a3346' },
    toc: (p, m) => `
              <g id="${p}-tocSau" fill="${m.toc}">
                <path d="M -34 48 Q -62 -4 -44 -50 Q -10 -76 26 -60 L 30 -30 Q 2 -44 -14 -20 Q -26 2 -22 48 Z"/>
              </g>
              <g id="${p}-tocTruoc" fill="${m.toc}">
                <path d="M -34 -40 Q -68 -26 -76 6 Q -82 40 -64 58 Q -52 42 -58 16 Q -60 -8 -30 -20 Z"/>
                <path d="M -46 -26 Q -60 -18 -63 0" stroke="${m.tocSang}" stroke-width="2.6" fill="none" stroke-linecap="round" opacity=".5"/>
                <path d="M -50 22 Q -60 -30 -26 -58 Q 0 -74 26 -58 Q 60 -30 50 22 Q 47 -6 41 -18 Q 22 -38 2 -32 Q -20 -38 -41 -18 Q -47 -6 -50 22 Z"/>
                <path d="M -30 -50 Q -6 -62 18 -52" stroke="${m.tocSang}" stroke-width="3.2" fill="none" stroke-linecap="round" opacity=".8"/>
                <path d="M -46 -14 Q -44 -32 -32 -44" stroke="${m.tocSang}" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".6"/>
                <path d="M 40 -20 Q 46 -34 34 -46" stroke="${m.tocSang}" stroke-width="2.2" fill="none" stroke-linecap="round" opacity=".55"/>
                <circle cx="-40" cy="-32" r="5" fill="${m.phuKien}"/>
              </g>`,
    mui: (m) => `<path d="M -1 8 q -3 4 1 5" stroke="${m.daToi}" stroke-width="1.6" stroke-linecap="round" fill="none"/>`,
  };
  const doctor = {
    ...goc, ...DO_BL,
    ten: 'Bác sĩ đeo kính — áo blouse',
    coDau: 1.38, dauLech: 9, coThan: 0.94, coChan: 0.7,
    daiCanhTay: 1.05, daiCangTay: 0.72, dayTay: 0.72, coBanTay: 0.95,
    daiDui: 1.35, daiOng: 1.25, dayChan: 0.95, cachChan: 13.5, coBanChan: 1,
    may: { dai: 11, day: 3.2, cong: 1.2, thon: 0.5, xech: 3 },
    nghi: { batL: 17, batR: 17, cangL: -92, cangR: -92, cuoi: 0.9, mieng: 0.35, mayL: 0.1, mayR: 0.1 },
    khuon: { rong: 49, cao: 55, cam: 55, yRong: -8, tranVuong: 0.08, hamVuong: 0.02, rongTran: 1.08, rongCam: 1.07 },
    matX: 20, matY: 2, mayY: -19, maX: 32, maY: 25, miengY: 30,
    moiRong: 1.2, taiX: 50, maRong: 9, miengRong: 1.4, tocLech: 5, netLech: 13,
    mau: { ...m0, da: '#f2cdb0', daToi: '#d8a888', toc: '#33261e', tocSang: '#6b5140',
           ma: '#eda6a0', mat: '#2e1f14',
           ao: '#f6f7f9', aoToi: '#c9d0d9', quan: '#2b3f63', giay: '#22262e', phuKien: '#2b3f63', vienNet: '#5b6470',
           aoTrong: '#3f6ea8', ongNghe: '#8d3f4a' },
    toc: (p, m) => `
              <g id="${p}-tocSau" fill="${m.toc}">
                <path d="M -32 44 Q -58 -6 -42 -50 Q -8 -74 28 -60 L 32 -30 Q 4 -44 -12 -20 Q -24 2 -20 44 Z"/>
                <ellipse cx="-42" cy="30" rx="17" ry="14"/>
              </g>
              <g id="${p}-tocTruoc" fill="${m.toc}">
                <path d="M -50 18 Q -58 -32 -24 -58 Q 4 -72 30 -56 Q 58 -34 50 18 Q 48 -10 43 -22 Q 30 -40 4 -36 Q -22 -30 -40 -14 Q -47 -2 -50 18 Z"/>
                <path d="M -22 -52 Q 4 -60 24 -50" stroke="${m.tocSang}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".7"/>
                <path d="M -44 -8 Q -40 -26 -26 -38" stroke="${m.tocSang}" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".55"/>
              </g>`,
    mui: (m) => `<path d="M -1 9 q -3 4 2 5" stroke="${m.daToi}" stroke-width="1.6" stroke-linecap="round" fill="none"/>`,
    net: (p, m) => `
            <g id="${p}-kinh" fill="none" stroke="${m.phuKien}" stroke-width="2.4" stroke-linejoin="round">
              <rect x="-34" y="-11" width="28" height="26" rx="10" fill="#ffffff" fill-opacity=".16"/>
              <rect x="6" y="-11" width="28" height="26" rx="10" fill="#ffffff" fill-opacity=".16"/>
              <path d="M -6 -2 Q 0 -7 6 -2"/>
              <path d="M -34 -4 L -48 -7" stroke-linecap="round"/>
              <path d="M 34 -4 L 48 -7" stroke-linecap="round"/>
            </g>`,
  };
  return { surgeon, nurse, doctor };
}
function dangKyDau(RigSVG, gocTen = 'vet') {
  const goc = RigSVG.NHAN_VAT[gocTen];
  if (!goc) throw new Error(`[characters] không có nhân vật gốc "${gocTen}"`);
  const ds = dungDau(goc);
  for (const [k, v] of Object.entries(ds)) RigSVG.dangKy(k, v);
  return Object.keys(ds);
}
return { KIT, dungDau, dangKyDau };
})();
__m['runtime/props.js'] = (function () {
const PROP_FRAME = { w: 400, h: 470, floor: 458, centre: 200 };
const SEAT_DEFAULT = 372;                      // cao độ mặt ghế khớp nhân vật có sẵn khi không đưa `for`
const shade = (hex, amount) => {               // tối đi (amount < 0) hoặc sáng lên một màu #rrggbb
  const n = parseInt(hex.slice(1), 16), mix = (v) => Math.max(0, Math.min(255, Math.round(v + (amount < 0 ? v : 255 - v) * amount)));
  return '#' + [n >> 16, (n >> 8) & 255, n & 255].map((v) => mix(v).toString(16).padStart(2, '0')).join('');
};
const DRAW = {
  stool: ({ seat, w = 84, color, dark, line }) => {
    const F = PROP_FRAME.floor, x0 = 200 - w / 2, x1 = 200 + w / 2;
    return `
    <path d="M ${x0 + 12} ${seat + 8} L ${x0 + 2} ${F} M ${x1 - 12} ${seat + 8} L ${x1 - 2} ${F}" stroke="${dark}" stroke-width="7" stroke-linecap="round"/>
    <path d="M ${x0 + 9} ${seat + (F - seat) * 0.6} H ${x1 - 9}" stroke="${dark}" stroke-width="4.500" stroke-linecap="round"/>
    <rect x="${x0}" y="${seat}" width="${w}" height="13" rx="6.500" fill="${color}" stroke="${line}" stroke-width="1.400"/>`;
  },
  chair: ({ seat, w = 108, back = 92, color, dark, line }) => {
    const F = PROP_FRAME.floor, x0 = 200 - w / 2, x1 = 200 + w / 2;
    return `
    <rect x="${x0 + 4}" y="${seat - back}" width="${w - 8}" height="${back + 6}" rx="12" fill="${dark}" stroke="${line}" stroke-width="1.400"/>
    <path d="M ${x0 + 9} ${seat + 10} V ${F} M ${x1 - 9} ${seat + 10} V ${F}" stroke="${dark}" stroke-width="8" stroke-linecap="round"/>
    <rect x="${x0}" y="${seat}" width="${w}" height="15" rx="6" fill="${color}" stroke="${line}" stroke-width="1.400"/>`;
  },
  table: ({ w = 230, height = 150, color, dark, line }) => {
    const F = PROP_FRAME.floor, top = F - height, x0 = 200 - w / 2, x1 = 200 + w / 2;
    return `
    <path d="M ${x0 + 18} ${top + 10} V ${F} M ${x1 - 18} ${top + 10} V ${F}" stroke="${dark}" stroke-width="10" stroke-linecap="round"/>
    <rect x="${x0}" y="${top}" width="${w}" height="14" rx="5" fill="${color}" stroke="${line}" stroke-width="1.400"/>`;
  },
  counter: ({ w = 300, height = 150, color, dark, line }) => {
    const F = PROP_FRAME.floor, top = F - height, x0 = 200 - w / 2;
    return `
    <rect x="${x0 + 6}" y="${top + 8}" width="${w - 12}" height="${height - 8}" fill="${dark}" stroke="${line}" stroke-width="1.400"/>
    <path d="M ${x0 + 6 + (w - 12) / 3} ${top + 16} V ${F - 6} M ${x0 + 6 + (w - 12) * 2 / 3} ${top + 16} V ${F - 6}" stroke="${line}" stroke-width="1.200" opacity=".45"/>
    <rect x="${x0}" y="${top}" width="${w}" height="13" rx="4" fill="${color}" stroke="${line}" stroke-width="1.400"/>`;
  },
  plant: ({ w = 120, color, dark, line }) => {
    const F = PROP_FRAME.floor, x0 = 200 - w / 2, x1 = 200 + w / 2, rim = F - 92;
    const leaf = (angle, length, tone) => `<path d="M 200 ${rim + 4} q ${Math.sin(angle) * length * 0.55 - 14} ${-Math.cos(angle) * length * 0.5} ${Math.sin(angle) * length} ${-Math.cos(angle) * length} q ${-Math.sin(angle) * length * 0.25 + 16} ${Math.cos(angle) * length * 0.55} ${-Math.sin(angle) * length} ${Math.cos(angle) * length} z" fill="${tone}" stroke="#2f5a3a" stroke-width="1.400" stroke-linejoin="round"/>`;
    return `
    ${leaf(-1.05, 170, '#5f9a68')}${leaf(1.0, 180, '#5f9a68')}${leaf(-0.45, 250, '#4f8a5b')}${leaf(0.5, 240, '#4f8a5b')}${leaf(0.02, 290, '#6aa873')}
    <path d="M ${x0} ${rim} H ${x1} L ${x1 - 14} ${F} H ${x0 + 14} Z" fill="${color}" stroke="${line}" stroke-width="1.400" stroke-linejoin="round"/>
    <rect x="${x0 - 6}" y="${rim - 6}" width="${w + 12}" height="18" rx="6" fill="${dark}" stroke="${line}" stroke-width="1.400"/>`;
  },
  laptop: ({ w = 96, on = 150, facing = 'away', image, color, dark, line }) => {
    const top = PROP_FRAME.floor - on, x0 = 200 - w / 2, h = w * 0.58;       // nắp thấp vừa đủ che bàn tay, để lộ vai và đầu đang cúi
    const base = `<rect x="${x0 - 6}" y="${top - 5}" width="${w + 12}" height="6" rx="2.500" fill="${dark}" stroke="${line}" stroke-width="1.200"/>`;
    if (facing === 'viewer') return `
    <rect x="${x0}" y="${top - 5 - h}" width="${w}" height="${h}" rx="5" fill="#22262e" stroke="${line}" stroke-width="1.400"/>
    ${screen(x0 + 5, top - h, w - 10, h - 10, image)}${noteCard(x0 + 5, top - h, w - 10, h - 10)}${base}`;
    return `
    <rect x="${x0}" y="${top - 5 - h}" width="${w}" height="${h}" rx="5" fill="${color}" stroke="${line}" stroke-width="1.400"/>
    <circle cx="200" cy="${top - 5 - h / 2}" r="${w * 0.07}" fill="${shade(color, 0.45)}"/>${base}`;
  },
  monitor: ({ w = 150, on = 150, image, color, dark, line }) => {
    const top = PROP_FRAME.floor - on, x0 = 200 - w / 2, h = w * 0.62, y0 = top - 26 - h;
    return `
    <path d="M 192 ${top - 28} h 16 l 5 24 h -26 z" fill="${dark}" stroke="${line}" stroke-width="1.200" stroke-linejoin="round"/>
    <rect x="172" y="${top - 6}" width="56" height="6" rx="3" fill="${dark}" stroke="${line}" stroke-width="1.200"/>
    <rect x="${x0}" y="${y0}" width="${w}" height="${h}" rx="6" fill="${color}" stroke="${line}" stroke-width="1.400"/>
    ${screen(x0 + 6, y0 + 6, w - 12, h - 12, image)}${noteCard(x0 + 6, y0 + 6, w - 12, h - 12)}`;
  },
  bowl: ({ w = 46, fill = 'food', color, dark, line }) => {
    const F = PROP_FRAME.floor, x0 = 200 - w / 2, x1 = 200 + w / 2, h = w * 0.36;
    const inside = fill === 'water' ? `<ellipse cx="200" cy="${F - h + 2}" rx="${w * 0.4}" ry="${w * 0.09}" fill="#8fd0f0"/>`
      : fill === 'food' ? [-12, -5, 2, 9, -8, 5].map((dx, n) => `<circle cx="${200 + dx * w / 46}" cy="${F - h + (n > 3 ? -1 : 1)}" r="${w * 0.07}" fill="#a0612f" stroke="#6e3e1b" stroke-width=".6"/>`).join('') : '';
    return `
    <path d="M ${x0} ${F - h} L ${x0 + w * 0.12} ${F} H ${x1 - w * 0.12} L ${x1} ${F - h} Z" fill="${color}" stroke="${line}" stroke-width="1.400" stroke-linejoin="round"/>
    <ellipse cx="200" cy="${F - h}" rx="${w / 2}" ry="${w * 0.12}" fill="${dark}" stroke="${line}" stroke-width="1.200"/>${inside}`;
  },
  scale: ({ w = 210, reading = '', color, dark, line }) => {
    const F = PROP_FRAME.floor, x0 = 200 - w / 2, top = F - 14;
    const text = String(reading).replace(/[<&"]/g, '');
    return `
    <rect x="${x0}" y="${top}" width="${w}" height="14" rx="5" fill="${color}" stroke="${line}" stroke-width="1.400"/>
    <rect x="${x0 + 8}" y="${top - 3}" width="${w - 16}" height="5" rx="2.500" fill="${dark}" stroke="${line}" stroke-width="1"/>
    <rect x="${200 - 30}" y="${top + 2}" width="60" height="10" rx="2" fill="#18222b"/>
    ${text ? `<text x="200" y="${top + 10.5}" font-family="Arial, sans-serif" font-size="9" font-weight="700" fill="#7dffb0" text-anchor="middle" data-layout-ignore="">${text}</text>` : ''}`;
  },
  tree: ({ w = 300, color, dark, line }) => {
    const F = PROP_FRAME.floor, r = w * 0.36;
    return `
    <path d="M ${200 - w * 0.06} ${F} L ${200 - w * 0.045} ${F - 260} L ${200 + w * 0.045} ${F - 260} L ${200 + w * 0.06} ${F} Z" fill="#8a6245" stroke="#5e4130" stroke-width="1.6"/>
    <circle cx="${200 - r * 0.7}" cy="${F - 330}" r="${r}" fill="${dark}" stroke="${line}" stroke-width="1.6"/>
    <circle cx="${200 + r * 0.7}" cy="${F - 340}" r="${r * 0.95}" fill="${dark}" stroke="${line}" stroke-width="1.6"/>
    <circle cx="200" cy="${F - 430}" r="${r * 1.05}" fill="${color}" stroke="${line}" stroke-width="1.6"/>
    <circle cx="${200 - r * 0.35}" cy="${F - 455}" r="${r * 0.3}" fill="#ffffff" opacity=".18"/>`;
  },
  floorlamp: ({ color, dark, line }) => {
    const F = PROP_FRAME.floor, top = F - 400;
    return `
    <ellipse cx="200" cy="${F - 6}" rx="34" ry="8" fill="${dark}" stroke="${line}" stroke-width="1.4"/>
    <rect x="197" y="${top + 60}" width="6" height="${400 - 66}" fill="${dark}" stroke="${line}" stroke-width="1"/>
    <path d="M 168 ${top} H 232 L 252 ${top + 66} H 148 Z" fill="${color}" stroke="${line}" stroke-width="1.6" stroke-linejoin="round"/>
    <path d="M 172 ${top + 14} H 228" stroke="${line}" stroke-width="1" opacity=".25"/>
    <ellipse cx="200" cy="${top + 64}" rx="46" ry="6" fill="#fff3c4" opacity=".9"/>`;
  },
  tv: ({ color, dark, line }) => {
    const F = PROP_FRAME.floor, cab = F - 54, y0 = cab - 12 - 96;
    return `
    <rect x="118" y="${cab}" width="164" height="50" rx="4" fill="#a47551" stroke="#6e4a30" stroke-width="1.4"/>
    <path d="M 200 ${cab} V ${cab + 50}" stroke="${line}" stroke-width="1" opacity=".35"/>
    <rect x="124" y="${F - 6}" width="10" height="6" fill="${dark}"/><rect x="266" y="${F - 6}" width="10" height="6" fill="${dark}"/>
    <rect x="186" y="${cab - 12}" width="28" height="12" fill="${dark}" stroke="${line}" stroke-width="1"/>
    <rect x="112" y="${y0}" width="176" height="100" rx="5" fill="${color}" stroke="${line}" stroke-width="1.4"/>
    <defs><linearGradient id="tvglow" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d8f0ff"/><stop offset=".55" stop-color="#8cc4ee"/><stop offset="1" stop-color="#5a8fc4"/></linearGradient></defs>
    <rect x="118" y="${y0 + 6}" width="164" height="88" rx="2" fill="url(#tvglow)"/>
    <path d="M 118 ${y0 + 70} L 160 ${y0 + 46} L 190 ${y0 + 64} L 226 ${y0 + 36} L 282 ${y0 + 72} V ${y0 + 94} H 118 Z" fill="#ffffff" opacity=".22"/>`;
  },
  lamp: ({ color, dark, line }) => {
    const F = PROP_FRAME.floor;
    return `
    <path d="M 192 ${F} L 196 ${F - 560} L 204 ${F - 560} L 208 ${F} Z" fill="${color}" stroke="${line}" stroke-width="1.4"/>
    <rect x="182" y="${F - 22}" width="36" height="22" rx="4" fill="${dark}" stroke="${line}" stroke-width="1.4"/>
    <path d="M 176 ${F - 560} H 224 L 214 ${F - 600} H 186 Z" fill="${dark}" stroke="${line}" stroke-width="1.4"/>
    <rect x="188" y="${F - 562}" width="24" height="16" rx="3" fill="#fff3b0" stroke="${line}" stroke-width="1"/>`;
  },
  carrier: ({ w = 150, door = 'right', color, dark, line }) => {
    const F = PROP_FRAME.floor, h = w * 0.66, x0 = 200 - w / 2, top = F - h, d = door === 'left' ? -1 : 1;
    const dx = d > 0 ? 200 + w / 2 - 6 : x0 + 6, gate = Array.from({ length: 6 }, (_, n) => `M ${dx - d * (n + 1) * 1.6} ${top + 14 + n * 0} L ${dx - d * (n + 1) * 1.6} ${F - 10}`).join(' ');
    const doorX = d > 0 ? 200 + w / 2 - w * 0.34 : x0;
    return `
    <path d="M ${x0 + 10} ${top} H ${x0 + w - 10} Q ${x0 + w} ${top} ${x0 + w} ${top + 10} V ${F - 6} Q ${x0 + w} ${F} ${x0 + w - 6} ${F} H ${x0 + 6} Q ${x0} ${F} ${x0} ${F - 6} V ${top + 10} Q ${x0} ${top} ${x0 + 10} ${top} Z
             M ${doorX + 8} ${top + 12} V ${F - 10} H ${doorX + w * 0.34 - 8} V ${top + 12} Z" fill="${color}" fill-rule="evenodd" stroke="${line}" stroke-width="1.6"/>
    <path d="${Array.from({ length: 5 }, (_, n) => `M ${doorX + 8 + (n + 1) * (w * 0.34 - 16) / 6} ${top + 12} V ${F - 10}`).join(' ')} M ${doorX + 8} ${top + 12 + (h - 22) / 2} H ${doorX + w * 0.34 - 8}" stroke="${dark}" stroke-width="2.2"/>
    <path d="M ${x0 + 6} ${top + h * 0.55} H ${doorX + (d > 0 ? 0 : w * 0.34)}" stroke="${dark}" stroke-width="2" opacity=".6"/>
    <path d="M ${200 - w * 0.22} ${top} Q ${200} ${top - 30} ${200 + w * 0.22} ${top}" fill="none" stroke="${dark}" stroke-width="7" stroke-linecap="round"/>`;
  },
  scooter: ({ facing = 'right', color, dark, line }) => {
    const k = SCOOTER_K, d = facing === 'left' ? -1 : 1, w = (v) => (v / k).toFixed(2), tyre = '#2b2f36', rim = '#c9d1d9';
    const wheel = ([cx, cy]) => `<g data-wheel="1" data-cx="${cx}" data-cy="${cy}" transform="rotate(0 ${cx} ${cy})">
      <circle cx="${cx}" cy="${cy}" r="40" fill="${tyre}" stroke="#16191e" stroke-width="${w(1.6)}"/>
      <circle cx="${cx}" cy="${cy}" r="24.8" fill="${rim}" stroke="#16191e" stroke-width="${w(1.2)}"/>
      <path d="${[0, 72, 144, 216, 288].map((a) => `M ${cx} ${cy} L ${(cx + Math.sin(a * Math.PI / 180) * 24).toFixed(1)} ${(cy - Math.cos(a * Math.PI / 180) * 24).toFixed(1)}`).join(' ')}" stroke="#8a95a3" stroke-width="3.2" stroke-linecap="round"/>
      <circle cx="${cx}" cy="${cy}" r="7" fill="${tyre}"/></g>`;
    return `
    <g transform="translate(200 ${PROP_FRAME.floor}) scale(${(d * k).toFixed(4)} ${k.toFixed(4)}) translate(-150 -270)">
      ${SCOOTER_WHEELS.map(wheel).join('')}
      <path d="M 50 210 Q 40 156 100 152 H 206 L 222 200 L 258 124 L 272 124 L 246 210 Z" fill="${color}" stroke="${line}" stroke-width="${w(1.6)}" stroke-linejoin="round"/>
      <path d="M 52 194 Q 56 204 64 210 H 246 L 251 194 Z" fill="${dark}" opacity=".55"/>
      <path d="M 90 152 Q 96 ${SCOOTER_SEAT_TOP} 130 ${SCOOTER_SEAT_TOP} H 196 Q 214 ${SCOOTER_SEAT_TOP + 2} 210 152 Z" fill="#3b4450" stroke="#1f242b" stroke-width="${w(1.4)}" stroke-linejoin="round"/>
      <rect x="110" y="168" width="60" height="9" rx="4" fill="${rim}" stroke="${line}" stroke-width="${w(1)}"/>
      <path d="M 262 124 L 246 78" stroke="#3b4450" stroke-width="7" stroke-linecap="round"/>
      <path d="M 230 76 H 272" stroke="#2b2f36" stroke-width="7" stroke-linecap="round"/>
      <circle cx="272" cy="106" r="10" fill="#fff3b0" stroke="${line}" stroke-width="${w(1.2)}"/>
    </g>`;
  },
  paystand: ({ on = 150, color, dark, line }) => {
    const top = PROP_FRAME.floor - on, q = PAY_QR(top), cell = 30 / 9;
    const bits = [];
    for (let r = 0; r < 9; r++) for (let c = 0; c < 9; c++) {
      const finder = (r < 3 && c < 3) || (r < 3 && c > 5) || (r > 5 && c < 3);
      if (!finder && ((r * 7 + c * 3 + r * c) % 3 === 0)) bits.push(`<rect x="${(q.x - 15 + c * cell).toFixed(2)}" y="${(q.y - 15 + r * cell).toFixed(2)}" width="${cell.toFixed(2)}" height="${cell.toFixed(2)}"/>`);
    }
    const finder = (x, y) => `<rect x="${x}" y="${y}" width="${cell * 3}" height="${cell * 3}" fill="none" stroke="#16232b" stroke-width="${cell * 0.8}"/><rect x="${x + cell}" y="${y + cell}" width="${cell}" height="${cell}"/>`;
    const r = PAY_READER(top);
    return `
    <rect x="148" y="${top - 6}" width="54" height="6" rx="2" fill="${dark}" stroke="${line}" stroke-width="1.200"/>
    <rect x="152" y="${top - 72}" width="46" height="66" rx="4" fill="#ffffff" stroke="${line}" stroke-width="1.400"/>
    <rect x="152" y="${top - 72}" width="46" height="12" rx="4" fill="${color}"/><path d="M 160 ${top - 66} h 22" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>
    <g fill="#16232b">${bits.join('')}${finder(q.x - 15, q.y - 15)}${finder(q.x + 15 - cell * 3, q.y - 15)}${finder(q.x - 15, q.y + 15 - cell * 3)}</g>
    <circle data-pay-qr="1" cx="${q.x}" cy="${q.y}" r="0.6" fill="none"/>
    <path d="M ${r.x - 17} ${top} L ${r.x - 15} ${top - 58} Q ${r.x - 15} ${top - 62} ${r.x - 11} ${top - 62} H ${r.x + 11} Q ${r.x + 15} ${top - 62} ${r.x + 15} ${top - 58} L ${r.x + 17} ${top} Z" fill="#2f3440" stroke="#15181e" stroke-width="1.300"/>
    <rect x="${r.x - 11}" y="${top - 57}" width="22" height="20" rx="2" fill="#bfe8d0"/>
    <path d="M ${r.x - 3} ${top - 51} q 3 3 0 7 M ${r.x + 1} ${top - 53} q 5 5 0 11 M ${r.x + 5} ${top - 55} q 7 7 0 15" stroke="#1f7a4d" stroke-width="1.4" fill="none" stroke-linecap="round"/>
    ${[0, 1, 2].map((row) => [-6, 0, 6].map((dx) => `<circle cx="${r.x + dx}" cy="${top - 29 + row * 7}" r="2" fill="#8a929e"/>`).join('')).join('')}
    <circle data-pay-reader="1" cx="${r.x}" cy="${r.y}" r="0.6" fill="none"/>`;
  },
  xray: ({ w = XRAY_W, image, spot = XRAY_SPOT, color, dark, line }) => {
    const F = PROP_FRAME.floor, g = xrayFrame(w), { x0, y0, h, fx, fy, fw, fh } = g, px = (u) => (fx + u * fw).toFixed(1), py = (v) => (fy + v * fh).toFixed(1);
    const bone = (d, wide = 3.4) => `<path d="${d}" stroke="#9fb6cc" stroke-width="${(wide * 2.2).toFixed(1)}" fill="none" stroke-linecap="round" opacity=".28"/><path d="${d}" stroke="#e9f2fa" stroke-width="${wide}" fill="none" stroke-linecap="round"/>`;
    const sx = fx + spot[0] * fw, sy = fy + spot[1] * fh;
    const film = image ? `<clipPath id="vgXray${xrayCount}"><rect x="${fx}" y="${fy}" width="${fw}" height="${fh}"/></clipPath>
      <image href="${String(image).replace(/"/g, '&quot;')}" x="${fx}" y="${fy}" width="${fw}" height="${fh}" preserveAspectRatio="xMidYMid slice" clip-path="url(#vgXray${xrayCount++})"/>` : `
      <rect x="${fx}" y="${fy}" width="${fw}" height="${fh}" fill="#0d1f33"/>
      <ellipse cx="${px(0.45)}" cy="${py(0.5)}" rx="${(fw * 0.46).toFixed(1)}" ry="${(fh * 0.38).toFixed(1)}" fill="#1d3854" opacity=".75"/>
      ${bone(`M ${px(0.1)} ${py(0.34)} Q ${px(0.42)} ${py(0.22)} ${px(0.74)} ${py(0.3)}`, 4)}
      ${[0.16, 0.24, 0.32, 0.4, 0.48, 0.56, 0.64].map((u) => `<rect x="${(fx + u * fw - 3).toFixed(1)}" y="${(fy + (0.27 - 0.06 * Math.sin(u * 4)) * fh - 4).toFixed(1)}" width="6" height="8" rx="2" fill="#f4f8fc"/>`).join('')}
      <ellipse cx="${px(0.85)}" cy="${py(0.3)}" rx="${(fw * 0.1).toFixed(1)}" ry="${(fh * 0.12).toFixed(1)}" fill="none" stroke="#e9f2fa" stroke-width="3"/>
      ${bone(`M ${px(0.79)} ${py(0.4)} L ${px(0.95)} ${py(0.42)}`, 2.6)}
      ${[0.36, 0.42, 0.48, 0.54, 0.6].map((u) => bone(`M ${px(u)} ${py(0.3)} Q ${px(u + 0.05)} ${py(0.48)} ${px(u - 0.01)} ${py(0.62)}`, 2)).join('')}
      <ellipse cx="${px(0.13)}" cy="${py(0.4)}" rx="${(fw * 0.07).toFixed(1)}" ry="${(fh * 0.08).toFixed(1)}" fill="none" stroke="#e9f2fa" stroke-width="3"/>
      ${bone(`M ${px(0.14)} ${py(0.46)} L ${px(0.2)} ${py(0.66)} L ${px(0.14)} ${py(0.9)}`)}
      ${bone(`M ${px(0.66)} ${py(0.38)} L ${px(0.67)} ${py(0.64)}`)}${bone(`M ${px(0.67)} ${py(0.66)} L ${px(0.69)} ${py(0.92)}`)}
      <path d="M ${(sx - 5).toFixed(1)} ${(sy - 2).toFixed(1)} l 3 2.5 l 2.5 -2 l 2.5 2.5 l 2.5 -2" stroke="#0d1f33" stroke-width="1.8" fill="none" stroke-linejoin="round"/>`;
    return `
    <path d="M 200 ${y0 + h} V ${F - 12} M 160 ${F - 10} H 240" stroke="${dark}" stroke-width="7" stroke-linecap="round"/>
    <circle cx="164" cy="${F - 5}" r="5" fill="#3b4450"/><circle cx="236" cy="${F - 5}" r="5" fill="#3b4450"/>
    <rect x="${x0}" y="${y0}" width="${w}" height="${h}" rx="6" fill="${color}" stroke="${line}" stroke-width="1.400"/>
    <rect x="${fx - 3}" y="${fy - 3}" width="${fw + 6}" height="${fh + 6}" rx="2" fill="#f4fbff"/>
    ${film}
    <rect x="${fx}" y="${fy}" width="${fw}" height="${fh}" fill="none" stroke="#f4fbff" stroke-width="1.2" opacity=".6"/>
    <rect x="${fx + 6}" y="${fy - 6}" width="18" height="5" rx="1.5" fill="#aeb6c0"/><rect x="${fx + fw - 24}" y="${fy - 6}" width="18" height="5" rx="1.5" fill="#aeb6c0"/>
    <circle data-xray-spot="1" cx="${sx.toFixed(1)}" cy="${sy.toFixed(1)}" r="0.6" fill="none"/>`;
  },
};
const XRAY_W = 176, XRAY_SPOT = [0.675, 0.74];
const PAY_QR = (top) => ({ x: 175, y: top - 33 }), PAY_READER = (top) => ({ x: 226, y: top - 47 });
let xrayCount = 0;
function xrayFrame(w) {
  const h = Math.round(w * 0.7), x0 = 200 - w / 2, y0 = 118;
  return { x0, y0, h, fx: x0 + 9, fy: y0 + 9, fw: w - 18, fh: h - 18 };
}
const SCOOTER_WHEELS = [[76, 228], [276, 228]];
const SCOOTER_SEAT_TOP = 130, SCOOTER_K = 1.22, SCOOTER_WHEEL_R = 40;
const SCOOTER_SEAT = PROP_FRAME.floor - (270 - SCOOTER_SEAT_TOP) * SCOOTER_K;   // y khung của mặt yên
function noteCard(x, y, w, h) {
  const cw = w * 0.9, ch = Math.min(h * 0.46, cw * 0.32), cx = x + (w - cw) / 2, cy = y + h - ch - h * 0.06, f = ch * 0.3, icon = ch * 0.56;
  const room = cw - ch * 0.55 - icon, fitTitle = Math.floor(room / (f * 0.58)), fitText = Math.floor(room / (f * 0.88 * 0.52));
  return `<g data-note="1" style="display:none" data-ox="${(cx + cw / 2).toFixed(1)}" data-oy="${(cy + ch / 2).toFixed(1)}" data-fit="${fitTitle},${fitText}">
      <rect x="${cx}" y="${cy}" width="${cw}" height="${ch}" rx="${(ch * 0.18).toFixed(1)}" fill="#ffffff" stroke="#c8d3da" stroke-width="1"/>
      <rect x="${cx + ch * 0.2}" y="${cy + (ch - icon) / 2}" width="${icon}" height="${icon}" rx="${(icon * 0.25).toFixed(1)}" fill="#2f9e8f"/>
      <circle cx="${cx + ch * 0.2 + icon / 2}" cy="${cy + ch / 2}" r="${(icon * 0.22).toFixed(1)}" fill="none" stroke="#ffffff" stroke-width="${(icon * 0.09).toFixed(2)}"/>
      <text data-note-title="1" x="${cx + ch * 0.35 + icon}" y="${cy + ch * 0.44}" font-family="Arial, sans-serif" font-size="${f.toFixed(1)}" font-weight="700" fill="#16303a" data-layout-ignore=""></text>
      <text data-note-text="1" x="${cx + ch * 0.35 + icon}" y="${cy + ch * 0.8}" font-family="Arial, sans-serif" font-size="${(f * 0.88).toFixed(1)}" fill="#3b5560" data-layout-ignore=""></text>
    </g>`;
}
let screenCount = 0;
function screen(x, y, w, h, image) {
  if (!image) return `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="2" fill="#8fd3ff"/><path d="M ${x + 8} ${y + 10} h ${w * 0.5} M ${x + 8} ${y + 20} h ${w * 0.35}" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".7"/>`;
  const id = 'vgScreen' + (screenCount++);
  return `<clipPath id="${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="2"/></clipPath><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="2" fill="#fff"/>
    <image href="${String(image).replace(/"/g, '&quot;')}" x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="xMidYMid slice" clip-path="url(#${id})"/>`;
}
const DEFAULT_COLOR = { paystand: '#2f9e8f', xray: '#e9eef1', scooter: '#2f9e8f', laptop: '#b8bfc8', monitor: '#2b2f36', bowl: '#d9534f', scale: '#c9d1d9', carrier: '#4fa3c7', tree: '#6aa873', lamp: '#3b4450', floorlamp: '#f1dfbd', tv: '#23262d' };
const PROP_KINDS = Object.keys(DRAW);
function createProp(host, kind, options = {}) {
  if (!DRAW[kind]) throw new Error(`[character] no prop "${kind}" (available: ${PROP_KINDS.join(', ')})`);
  const { color = DEFAULT_COLOR[kind] || '#8a6245', width, height, back, on, image, facing, fill, reading, door, spot } = options;
  if (spot !== undefined && !(kind === 'xray' && Array.isArray(spot) && spot.length === 2 && spot.every((v) => typeof v === 'number' && v >= 0 && v <= 1)))
    throw new Error(`[character] prop "${kind}": spot is for the "xray" viewer, [x, y] with both between 0 and 1 (a point on the film), got ${JSON.stringify(spot)}`);
  if (door !== undefined && door !== 'left' && door !== 'right') throw new Error(`[character] prop "${kind}": door must be 'left' or 'right', got ${JSON.stringify(door)}`);
  if (fill !== undefined && !['food', 'water', 'empty'].includes(fill)) throw new Error(`[character] prop "${kind}": fill must be 'food', 'water' or 'empty', got ${JSON.stringify(fill)}`);
  if (reading !== undefined && typeof reading !== 'string') throw new Error(`[character] prop "${kind}": reading must be a string such as '4.2 kg'`);
  if (!/^#[0-9a-f]{6}$/i.test(color)) throw new Error(`[character] prop "${kind}": color must be #rrggbb, got ${JSON.stringify(color)}`);
  if (kind === 'scooter') {
    if (facing !== undefined && facing !== 'right' && facing !== 'left') throw new Error(`[character] prop "scooter": facing must be 'right' or 'left', got ${JSON.stringify(facing)}`);
  } else if (facing !== undefined && facing !== 'away' && facing !== 'viewer') throw new Error(`[character] prop "${kind}": facing must be 'away' or 'viewer', got ${JSON.stringify(facing)}`);
  if (image !== undefined && typeof image !== 'string') throw new Error(`[character] prop "${kind}": image must be a path or URL string`);
  if (on !== undefined && !(typeof on === 'number' && on >= 0)) throw new Error(`[character] prop "${kind}": on must be a number ≥ 0 (frame units above the floor), got ${JSON.stringify(on)}`);
  for (const [name, value] of Object.entries({ width, height, back }))
    if (value !== undefined && !(typeof value === 'number' && value > 0)) throw new Error(`[character] prop "${kind}": ${name} must be a positive number (frame units), got ${JSON.stringify(value)}`);
  const sitter = options.for;
  if (sitter !== undefined && typeof (sitter && sitter.seatY) !== 'function') throw new Error(`[character] prop "${kind}": \`for\` must be a person rig (createCharacter(...).rig)`);
  const seat = kind === 'scooter' ? SCOOTER_SEAT : sitter ? sitter.seatY() : SEAT_DEFAULT;
  const o = { seat, color, dark: shade(color, -0.28), line: shade(color, -0.55) };
  if (width !== undefined) o.w = width;
  if (height !== undefined) o.height = height;
  if (back !== undefined) o.back = back;
  if (on !== undefined) o.on = on;
  if (image !== undefined) o.image = image;
  if (facing !== undefined) o.facing = facing;
  if (fill !== undefined) o.fill = fill;
  if (reading !== undefined) o.reading = reading;
  if (door !== undefined) o.door = door;
  if (spot !== undefined) o.spot = spot;
  host.style.aspectRatio = `${PROP_FRAME.w}/${PROP_FRAME.h}`;
  host.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${PROP_FRAME.w} ${PROP_FRAME.h}" width="100%" height="100%" style="display:block;overflow:visible" data-prop="${kind}">${DRAW[kind](o)}
  </svg>`;
  const svg = host.firstElementChild;
  const prop = { svg, kind, seatY: seat, notify: (message, opts) => notifyOn(svg, kind, message, opts) };
  if (kind === 'xray') {
    const g = xrayFrame(o.w || XRAY_W), at = o.spot || XRAY_SPOT;
    prop.spot = { x: +(g.fx + at[0] * g.fw).toFixed(1), y: +(g.fy + at[1] * g.fh).toFixed(1) };
  }
  if (kind === 'paystand') {
    const top = PROP_FRAME.floor - (o.on === undefined ? 150 : o.on);
    prop.qr = PAY_QR(top); prop.reader = PAY_READER(top);
  }
  if (kind === 'scooter') {
    prop.rideLift = (rig) => {
      if (typeof (rig && rig.rideSeatY) !== 'function') throw new Error('[character] prop "scooter": rideLift(rig) needs a person rig');
      return Math.max(0, rig.rideSeatY() - SCOOTER_SEAT);
    };
    prop.roll = (distance, duration, ease = 'power2.out') => {
      const turn = distance / (SCOOTER_WHEEL_R * SCOOTER_K) * 180 / Math.PI, t = gsap.timeline();
      svg.querySelectorAll('[data-wheel]').forEach((g) => {
        const c = `${g.dataset.cx} ${g.dataset.cy}`;
        t.fromTo(g, { attr: { transform: `rotate(0 ${c})` } }, { attr: { transform: `rotate(${turn.toFixed(2)} ${c})` }, duration, ease }, 0);
      });
      return t;
    };
  }
  return prop;
}
function notifyOn(svg, kind, message, { hold = 2.5 } = {}) {
  const card = svg.querySelector('[data-note]');
  if (!card) throw new Error(`[character] notify: the "${kind}" prop has no screen showing — a monitor, or a laptop with facing: 'viewer'`);
  const note = typeof message === 'string' ? { title: message, text: '' } : (message || {});
  const [fitTitle, fitText] = card.getAttribute('data-fit').split(',').map(Number);
  const fit = (text, n) => (text.length <= n ? text : text.slice(0, Math.max(1, n - 1)).trimEnd() + '…');
  card.querySelector('[data-note-title]').textContent = fit(String(note.title || ''), fitTitle);
  card.querySelector('[data-note-text]').textContent = fit(String(note.text || ''), fitText);
  const ox = card.getAttribute('data-ox'), oy = card.getAttribute('data-oy');
  const show = (k) => {
    card.style.display = k > 0.01 ? '' : 'none';
    card.setAttribute('transform', `translate(${ox} ${oy}) scale(${(0.6 + 0.4 * k).toFixed(3)}) translate(${-ox} ${-oy})`);      // k vượt 1 một chút (back.out): thẻ nảy lên
    card.style.opacity = Math.min(1, k).toFixed(3);
  };
  const state = { _k: 0, get k() { return this._k; }, set k(v) { this._k = v; show(v); } };
  const tl = gsap.timeline({ paused: true });
  tl.to(state, { k: 1, duration: 0.35, ease: 'back.out(1.8)' }, 0).to(state, { k: 0, duration: 0.3, ease: 'power2.in' }, 0.35 + hold);
  return tl;
}
return { PROP_FRAME, PROP_KINDS, createProp };
})();
__m['runtime/bodies.js'] = (function () {
const child = {
  headSize: 1.62, neckDrop: 15, torsoScale: 0.8, legScale: 0.5,
  upperArmLength: 0.8, forearmLength: 0.62, armThickness: 0.9, handSize: 0.92,
  thighLength: 1.15, shinLength: 1.1, legThickness: 1.1, legGap: 12, footSize: 0.95,
  hostScale: 0.75,
};
const teen = {
  headSize: 1.46, neckDrop: 10, torsoScale: 0.88, legScale: 0.64,
  upperArmLength: 0.98, forearmLength: 0.7, armThickness: 0.7, handSize: 0.95,
  thighLength: 1.3, shinLength: 1.22, legThickness: 0.92, legGap: 13, footSize: 1,
  hostScale: 0.84,
};
const adult = {
  headSize: 1.37, neckDrop: 9, torsoScale: 0.94, legScale: 0.68,
  upperArmLength: 1.09, forearmLength: 0.7, armThickness: 0.68, handSize: 0.95,
  thighLength: 1.4, shinLength: 1.25, legThickness: 1, legGap: 14, footSize: 1,
  hostScale: 1,
};
const tall = {
  headSize: 1.2, neckDrop: 5, torsoScale: 0.96, legScale: 0.86,
  upperArmLength: 1.08, forearmLength: 0.84, armThickness: 0.72, handSize: 0.95,
  thighLength: 1.3, shinLength: 1.25, legThickness: 0.95, legGap: 14, footSize: 1,
  hostScale: 1.08,
};
const stocky = {
  headSize: 1.34, neckDrop: 15, torsoScale: 1.08, torsoWidth: 1.28, legScale: 0.64,
  upperArmLength: 1.0, forearmLength: 0.7, armThickness: 1.05, handSize: 1.08,
  thighLength: 1.3, shinLength: 1.2, legThickness: 1.4, legGap: 17, footSize: 1.1,
  hostScale: 1,
};
return { child, teen, adult, tall, stocky };
})();
__m['runtime/hair.js'] = (function () {
const shine = (c, d, width = 3, opacity = 0.7) =>
  (c.hairHighlight ? `<path d="${d}" stroke="${c.hairHighlight}" stroke-width="${width}" fill="none" stroke-linecap="round" opacity="${opacity}"/>` : '');
const group = (p, c, body, mirror = false) => `
              <g id="${p}-hair-front" fill="${c.hair}"${mirror ? ' transform="scale(-1 1)"' : ''}>${body}
              </g>`;
const tieColor = (c, tie) => tie || c.accent || c.hairHighlight || c.hair;
const crop = () => (p, c) => group(p, c, `
                <path d="M -51 2 Q -55 -40 -20 -56 Q 16 -68 42 -46 Q 54 -34 51 2 Q 45 -24 22 -33 Q 2 -39 -16 -31 Q -36 -22 -51 2 Z"/>
                <path d="M -50 0 Q -52 12 -47 22 Q -42 10 -43 -6 Z"/>
                <path d="M 50 0 Q 52 12 47 22 Q 42 10 43 -6 Z"/>
                ${shine(c, 'M -30 -46 Q -6 -56 16 -50')}${shine(c, 'M 24 -42 Q 38 -36 45 -26', 2.2, 0.6)}`);
const sidePart = ({ side = 'left' } = {}) => (p, c) => group(p, c, `
                <path d="M -50 18 Q -58 -32 -24 -58 Q 4 -72 30 -56 Q 58 -34 50 18 Q 48 -10 43 -22 Q 30 -40 4 -36 Q -22 -30 -40 -14 Q -47 -2 -50 18 Z"/>
                ${shine(c, 'M -22 -52 Q 4 -60 24 -50')}${shine(c, 'M -44 -8 Q -40 -26 -26 -38', 2.4, 0.55)}`, side === 'right');
const bob = () => (p, c) => group(p, c, `
                <path d="M -53 31 Q -64 -34 -28 -61 Q 0 -75 28 -61 Q 64 -34 53 31 Q 45 36 40 27 Q 46 -8 31 -25 Q 12 -39 -4 -33 Q -29 -30 -40 -14 Q -45 6 -40 27 Q -45 36 -53 31 Z"/>
                ${shine(c, 'M -28 -52 Q -4 -63 20 -54', 3.2, 0.8)}${shine(c, 'M -48 4 Q -50 -18 -38 -36', 2.4, 0.6)}`);
const long = ({ length = 0.5 } = {}) => (p, c) => {
  const end = 62 + Math.max(0, Math.min(1, length)) * 44;
  return group(p, c, `
                <path d="M -55 ${end} Q -72 -30 -30 -62 Q 0 -77 30 -62 Q 72 -30 55 ${end} Q 45 ${end + 5} 37 ${end - 6} Q 47 20 43 -6 Q 36 -26 14 -34 Q -6 -38 -20 -30 Q -40 -22 -43 -4 Q -47 22 -37 ${end - 6} Q -45 ${end + 5} -55 ${end} Z"/>
                ${shine(c, 'M -28 -53 Q -2 -65 22 -55', 3.2, 0.8)}${shine(c, 'M -52 30 Q -58 -6 -44 -34', 2.4, 0.55)}${shine(c, 'M 52 34 Q 56 6 48 -18', 2.2, 0.45)}`);
};
const ponytail = ({ side = 'left', tie = null } = {}) => (p, c) => group(p, c, `
                <g id="${p}-hair-bun">
                  <path d="M -34 -40 Q -68 -26 -76 6 Q -82 40 -64 58 Q -52 42 -58 16 Q -60 -8 -30 -20 Z"/>
                  ${shine(c, 'M -46 -26 Q -60 -18 -63 0', 2.6, 0.5)}
                </g>
                <path d="M -50 22 Q -60 -30 -26 -58 Q 0 -74 26 -58 Q 60 -30 50 22 Q 47 -6 41 -18 Q 22 -38 2 -32 Q -20 -38 -41 -18 Q -47 -6 -50 22 Z"/>
                ${shine(c, 'M -30 -50 Q -6 -62 18 -52', 3.2, 0.8)}${shine(c, 'M -46 -14 Q -44 -32 -32 -44', 2.4, 0.6)}
                <circle cx="-40" cy="-32" r="5" fill="${tieColor(c, tie)}"/>`, side === 'right');
const bun = ({ size = 1 } = {}) => (p, c) => group(p, c, `
                <g id="${p}-hair-bun">
                  <ellipse cx="2" cy="${-58 - 18 * size}" rx="${26 * size}" ry="${19 * size}"/>
                  ${shine(c, `M ${-14 * size} ${-58 - 30 * size} Q -2 ${-58 - 38 * size} ${14 * size} ${-58 - 32 * size}`, 3.4, 0.9)}
                </g>
                <path d="M -50 34 Q -66 -28 -32 -68 Q 0 -84 32 -68 Q 66 -28 50 34 Q 50 22 47 8 Q 48 -34 0 -42 Q -48 -34 -47 8 Q -50 22 -50 34 Z"/>
                ${shine(c, 'M -42 -44 Q -28 -60 -8 -62', 3.6, 0.9)}${shine(c, 'M 16 -62 Q 34 -56 42 -44', 2.8, 0.7)}`);
const pigtails = ({ tie = null } = {}) => (p, c) => group(p, c, `
                <path d="M -50 -8 Q -74 -4 -72 26 Q -70 46 -58 52 Q -50 34 -52 14 Z"/>
                <path d="M 50 -8 Q 74 -4 72 26 Q 70 46 58 52 Q 50 34 52 14 Z"/>
                <path d="M -50 20 Q -60 -30 -26 -58 Q 0 -74 26 -58 Q 60 -30 50 20 Q 47 -8 40 -20 Q 22 -34 0 -44 Q -22 -34 -40 -20 Q -47 -8 -50 20 Z"/>
                ${shine(c, 'M -30 -50 Q -14 -60 -2 -60', 3, 0.8)}${shine(c, 'M 8 -60 Q 24 -56 34 -46', 2.6, 0.6)}
                <circle cx="-52" cy="-4" r="4.500" fill="${tieColor(c, tie)}"/><circle cx="52" cy="-4" r="4.500" fill="${tieColor(c, tie)}"/>`);
const curly = ({ volume = 1 } = {}) => (p, c) => {
  volume = Math.max(0.7, Math.min(1.4, volume));
  const r = 15 * volume, curls = [];
  const reach = (46 + r) / 61;
  for (let i = 0; i <= 8; i++) {
    const a = Math.PI * (1.08 - i * 0.145);
    curls.push(`<circle cx="${(52 * Math.cos(a)).toFixed(1)}" cy="${(-12 - 46 * Math.sin(a)).toFixed(1)}" r="${(r + (i % 2) * 1.5).toFixed(1)}"/>`);
  }
  for (let i = 0; i < 5; i++) curls.push(`<circle cx="${-32 + i * 16}" cy="${-34 - (i % 2) * 3}" r="${(10 * volume).toFixed(1)}"/>`);
  return group(p, c, `
                <path d="M -50 -4 Q -56 -54 0 -62 Q 56 -54 50 -4 Q 32 -32 0 -32 Q -32 -32 -50 -4 Z"/>
                ${curls.join('')}
                <g transform="translate(0 -12) scale(${reach.toFixed(3)}) translate(0 12)">${shine(c, 'M -30 -62 Q -22 -70 -12 -66', 2.6, 0.6)}${shine(c, 'M 6 -68 Q 16 -74 26 -66', 2.6, 0.6)}${shine(c, 'M -52 -28 Q -50 -38 -42 -42', 2.4, 0.5)}</g>`);
};
const spiky = () => (p, c) => group(p, c, `
                <path d="M -50 0 Q -55 -28 -45 -44 L -43 -62 L -30 -54 L -22 -73 L -9 -59 L 2 -78 L 12 -59 L 25 -71 L 31 -54 L 44 -61 L 45 -43 Q 55 -28 50 0 Q 45 -22 28 -30 Q 8 -36 -12 -30 Q -34 -24 -50 0 Z"/>
                ${shine(c, 'M -20 -62 L -14 -50', 2.6, 0.6)}${shine(c, 'M 4 -66 L 8 -52', 2.6, 0.6)}${shine(c, 'M 26 -60 L 28 -48', 2.4, 0.5)}`);
const tufts = () => (p, c) => group(p, c, `
                <path d="M -50 -22 Q -60 -12 -58 6 Q -57 18 -50 22 Q -46 6 -47 -8 Q -46 -18 -50 -22 Z"/>
                <path d="M 50 -22 Q 60 -12 58 6 Q 57 18 50 22 Q 46 6 47 -8 Q 46 -18 50 -22 Z"/>`);
const bald = () => (p, c) => group(p, c, '');
return { crop, sidePart, bob, long, ponytail, bun, pigtails, curly, spiky, tufts, bald };
})();
__m['runtime/parts.js'] = (function () {
function roundGlasses(c, { x = 20, y = 2, r = 12, color = null, width = 2.4 } = {}) {
  const stroke = color || c.accent || c.lineStroke;
  return `
            <g fill="none" stroke="${stroke}" stroke-width="${width}" stroke-linecap="round">
              <circle cx="${-x}" cy="${y}" r="${r}" fill="#ffffff" fill-opacity=".14"/>
              <circle cx="${x}" cy="${y}" r="${r}" fill="#ffffff" fill-opacity=".14"/>
              <path d="M ${-x + r} ${y - 2} Q 0 ${y - 7} ${x - r} ${y - 2}"/>
              <path d="M ${-x - r} ${y - 2} L -47 ${y - 6} M ${x + r} ${y - 2} L 47 ${y - 6}"/>
            </g>`;
}
function shortBeard(c, { color = null, chin = 54, mouthY = 30, width = 43 } = {}) {
  const fill = color || c.hair;
  return `
            <path fill="${fill}" d="M ${-width} 10 Q ${-width - 2} ${chin - 12} ${-width * 0.55} ${chin - 1} Q 0 ${chin + 6} ${width * 0.55} ${chin - 1}
              Q ${width + 2} ${chin - 12} ${width} 10 Q ${width - 5} ${mouthY - 8} ${width * 0.42} ${mouthY - 9}
              Q 0 ${mouthY - 13} ${-width * 0.42} ${mouthY - 9} Q ${-width + 5} ${mouthY - 8} ${-width} 10 Z"/>
            <path fill="${c.skin}" d="M -13 ${mouthY - 5} Q 0 ${mouthY - 9} 13 ${mouthY - 5} Q 14 ${mouthY + 7} 0 ${mouthY + 9} Q -14 ${mouthY + 7} -13 ${mouthY - 5} Z"/>`;
}
function moustache(c, { color = null, mouthY = 30, width = 17 } = {}) {
  const fill = color || c.hair;
  return `
            <path fill="${fill}" d="M 0 ${mouthY - 9} Q ${-width * 0.5} ${mouthY - 13} ${-width} ${mouthY - 5} Q ${-width * 0.55} ${mouthY - 3.5} 0 ${mouthY - 5.5}
              Q ${width * 0.55} ${mouthY - 3.5} ${width} ${mouthY - 5} Q ${width * 0.5} ${mouthY - 13} 0 ${mouthY - 9} Z"/>`;
}
const lineOf = (c) => c.lineStroke || c.topShadow || '#3a3f4a';
function wrinkles(c, { color = null, eyeX = 20, eyeY = 2, mouthY = 30, forehead = true } = {}) {
  const stroke = color || c.skinShadow || '#c9987a';
  return `
            <g fill="none" stroke="${stroke}" stroke-width="1.3" stroke-linecap="round" opacity=".8">
              ${[-1, 1].map((g) => `
              <path d="M ${g * (eyeX + 15)} ${eyeY - 3} l ${g * 5} -3 M ${g * (eyeX + 16)} ${eyeY + 2} l ${g * 5.500} 1"/>
              <path d="M ${g * 15} ${mouthY - 14} Q ${g * 21} ${mouthY - 5} ${g * 18} ${mouthY + 3}"/>`).join('')}
              ${forehead ? `<path d="M -15 ${eyeY - 31} Q 0 ${eyeY - 34} 15 ${eyeY - 31} M -11 ${eyeY - 25} Q 0 ${eyeY - 27.500} 11 ${eyeY - 25}"/>` : ''}
            </g>`;
}
function apronBib(c, { color = null, top = -70, width = 16, waist = 14 } = {}) {
  const fill = color || c.skirt || c.accent || c.topShadow, line = lineOf(c);
  return `
        <path d="M ${-width + 2} ${top} Q ${-(width + 11) / 2} ${(top - 103) / 2 + 2} -9 -103 M ${width - 2} ${top} Q ${(width + 11) / 2} ${(top - 103) / 2 + 2} 9 -103" stroke="${fill}" stroke-width="3" fill="none" stroke-linecap="round"/>
        <path d="M ${-width} ${top} H ${width} L ${width + 9} ${waist - 18} V ${waist} H ${-width - 9} V ${waist - 18} Z" fill="${fill}" stroke="${line}" stroke-width="1.1" stroke-linejoin="round"/>
        <path d="M -9 ${top + 22} h 18 v 12 q 0 3 -3 3 h -12 q -3 0 -3 -3 z" fill="none" stroke="${line}" stroke-width="1.100" stroke-linejoin="round" opacity=".7"/>`;
}
const gripFingers = (c, { reach = 23, from = -5 } = {}) => {
  const line = lineOf(c), band = (x, len) =>
    `<rect x="${x - 2.3}" y="${from}" width="4.6" height="${len}" rx="2.3" fill="${c.skin}" stroke="${line}" stroke-width=".9"/>`;
  return `
        <g data-grip="1"><rect x="8" y="${from + 0.4}" width="13" height="5.4" rx="2.7" fill="${c.skin}" stroke="${line}" stroke-width=".9" transform="rotate(24 8 ${from + 3})"/>${band(-6.9, reach - 2)}${band(-2.3, reach)}${band(2.3, reach - 0.5)}${band(6.9, reach - 3)}</g>`;
};
const gripThumb = (c, { reach = 13, from = -5, x = 0, far = null } = {}) => {
  const line = lineOf(c);
  const tips = far == null ? '' : [-4.6, 0, 4.6].map((dx) => `<circle cx="${x + dx}" cy="${far}" r="2.3" fill="${c.skin}" stroke="${line}" stroke-width=".9"/>`).join('');
  return `
        <g data-grip="1">${tips}<rect x="${x - 2.9}" y="${from}" width="5.8" height="${reach}" rx="2.9" fill="${c.skin}" stroke="${line}" stroke-width=".9" transform="rotate(-14 ${x} ${from})"/></g>`;
};
function cup(c, { color = '#f4efe6', lid = '#4a3b33', sleeve = '#b9834f', size = 1.3, grip = true, open = false, full = false } = {}) {
  const line = lineOf(c);
  return `
        <g data-cup="${open || full ? 'open' : 'lid'}"${full ? ' data-full="1"' : ''} transform="translate(0 12) rotate(90) scale(${size})">
          <path data-cupbody="${color}" d="M -8.500 -17 L -6.500 13 Q 0 15 6.500 13 L 8.500 -17 Z" fill="${open || full ? '#e3f1f7' : color}" fill-opacity="${open || full ? 0.6 : 1}" stroke="${line}" stroke-width="1.100" stroke-linejoin="round"/>
          <path data-level="1" d="${open || full ? 'M -8.3 -15 L 8.3 -15 L 6.5 13 Q 0 15 -6.5 13 Z' : ''}" fill="#8a5432" style="${open || full ? '' : 'display:none'}"/>
          <path data-sleeve="1" d="M -8 -7 L -7.200 5 Q 0 7 7.200 5 L 8 -7 Q 0 -5 -8 -7 Z" fill="${sleeve}" style="${open || full ? 'display:none' : ''}"/>
          <path data-lid="1" d="M -10 -21 h 20 v 4 h -20 z" fill="${lid}" stroke="${line}" stroke-width="1" stroke-linejoin="round" style="${open || full ? 'display:none' : ''}"/>
          <circle data-mouth="1" cx="0" cy="-17" r="0.6" fill="none"/>
        </g>${grip ? gripFingers(c) : ''}`;
}
function clipboard(c, { color = '#b9834f', paper = '#ffffff', grip = true } = {}) {
  const line = lineOf(c);
  return `
        <g transform="translate(2 10) rotate(90)" data-clipboard="1">
          <rect x="-15" y="-34" width="30" height="40" rx="2.500" fill="${color}" stroke="${line}" stroke-width="1.100"/>
          <rect x="-12" y="-29" width="24" height="32" fill="${paper}"/>
          <path d="M -8 -23 h 9 M -8 -17 h 16 M -8 -11 h 13 M -8 -5 h 7" stroke="${line}" stroke-width="1.200" stroke-linecap="round" opacity=".45"/>
          <!-- TỜ TRÊN CÙNG (\`data-page\`: mép trên ở y −29) — \`readChart\` lật nó lên quanh mép kẹp; tờ dưới có dòng chữ khác. -->
          <g data-page="-29"><path data-sheet="1" data-paper="${paper}" d="M -12 -29 H 12 V 3 H -12 Z" fill="${paper}" stroke="${line}" stroke-width=".5" stroke-opacity=".35"/>
            <path data-ink="1" d="M -8 -21 h 16 M -8 -15 h 16 M -8 -9 h 11" stroke="${line}" stroke-width="1.200" stroke-linecap="round" opacity=".45"/></g>
          <rect x="-6" y="-37" width="12" height="6" rx="2" fill="#aeb6c0" stroke="${line}" stroke-width="1"/>
        </g>${grip ? gripThumb(c, { x: 1 }) : ''}`;
}
const tingBadge = (x = 27) => `
        <g data-ting="1" style="display:none"><g transform="translate(${x} 10)"><circle r="8.6" fill="#2fbf71" stroke="#16794a" stroke-width="1.2"/>
          <path d="M 4 -3 L -1.2 3.8 L -4.6 0" transform="rotate(90)" stroke="#ffffff" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M 0 -12.5 q 8 -2 14 0 M 0 12.5 q 8 2 14 0" stroke="#2fbf71" stroke-width="1.6" fill="none" stroke-linecap="round" opacity=".85"/></g></g>`;
function phone(c, { color = '#22262e', screen = '#8fd3ff', image = null, grip = true } = {}) {
  const line = lineOf(c);
  const clip = 'vgPhoneClip' + (phoneClipCount++);
  const shot = image ? `<clipPath id="${clip}"><rect x="-5.800" y="-16.500" width="11.600" height="21" rx="1.500"/></clipPath>
          <image href="${String(image).replace(/"/g, '&quot;')}" x="-5.800" y="-16.500" width="11.600" height="21" preserveAspectRatio="xMidYMid slice" clip-path="url(#${clip})"/>` : '';
  return `
        <g transform="translate(0 10) rotate(90)">
          <rect x="-7.500" y="-19" width="15" height="28" rx="3" fill="${color}" stroke="${line}" stroke-width=".8"/>
          <g data-front="1"><rect x="-5.800" y="-16.500" width="11.600" height="21" rx="1.500" fill="${screen}"/>${shot}</g>
          <g data-back="1" style="display:none"><circle cx="-3.6" cy="-15" r="1.6" fill="#0d0f13"/><circle cx="-3.6" cy="-11" r="1.6" fill="#0d0f13"/></g>
        </g>${grip ? `<g data-front="1">${gripThumb(c, { reach: 11, far: 18 })}</g><g data-back="1" style="display:none">${gripFingers(c, { reach: 15 })}</g>` : ''}${tingBadge()}`;
}
let phoneClipCount = 0;
function syringe(c, { liquid = '#8fd0e8', grip = true } = {}) {
  const line = lineOf(c);
  return `
        <g data-syringe="1" transform="translate(0 10) rotate(90) translate(0 -4)">
          <g data-plunger="9"><rect x="-1.4" y="-26" width="2.8" height="14" fill="#c9ced6" stroke="${line}" stroke-width=".7"/><rect x="-5" y="-28" width="10" height="3" rx="1.2" fill="#e8ebef" stroke="${line}" stroke-width=".8"/></g>
          <rect x="-4" y="-14" width="8" height="24" rx="1.5" fill="#f4f8fb" fill-opacity=".85" stroke="${line}" stroke-width=".9"/>
          <rect x="-3.2" y="-3" width="6.4" height="12.4" fill="${liquid}" opacity=".85"/>
          <path d="M -4 -6 h 3 M -4 -1 h 3 M -4 4 h 3" stroke="${line}" stroke-width=".6" opacity=".6"/>
          <rect x="-6" y="-15.5" width="12" height="2.4" rx="1" fill="#e8ebef" stroke="${line}" stroke-width=".7"/>
          <path d="M -1.6 10 h 3.2 l -1 3 h -1.2 z" fill="#c9ced6" stroke="${line}" stroke-width=".5"/>
          <path d="M 0 13 V 25" stroke="#9aa3ad" stroke-width="1" stroke-linecap="round"/>
        </g>${grip ? gripThumb(c, { reach: 10, from: -2 }) : ''}`;
}
function leash(c, { color = '#c0392b', grip = true } = {}) {
  const line = lineOf(c);
  return `
        <g data-leash="1" transform="translate(0 12)">
          <path d="M -6 -2 Q -9 -14 0 -15 Q 9 -14 6 -2" fill="none" stroke="${color}" stroke-width="3.4" stroke-linecap="round"/>
          <path d="M -6 -2 Q -9 -14 0 -15 Q 9 -14 6 -2" fill="none" stroke="${line}" stroke-width=".7" opacity=".5"/>
          <rect x="-7.5" y="-3" width="15" height="6" rx="2.5" fill="${color}" stroke="${line}" stroke-width=".9"/>
        </g>${grip ? gripFingers(c, { reach: 15 }) : ''}`;
}
function pills(c, { color = '#f2f4f7', cap = '#e46d5c', label = '#ffffff', grip = true } = {}) {
  const line = lineOf(c);
  return `
        <g transform="translate(0 12) rotate(90)">
          <rect x="-9" y="-13" width="18" height="24" rx="3" fill="${color}" stroke="${line}" stroke-width="1"/>
          <rect x="-10" y="-19" width="20" height="7" rx="2" fill="${cap}" stroke="${line}" stroke-width="1"/>
          <rect x="-7" y="-7" width="14" height="10" rx="1.2" fill="${label}" stroke="${line}" stroke-width=".6"/>
          <path d="M -3.5 -2 h 7 M 0 -5.5 v 7" stroke="${cap}" stroke-width="2" stroke-linecap="round"/>
        </g>${grip ? gripFingers(c, { reach: 21 }) : ''}`;
}
function bag(c, { color = '#fbfaf7', band = '#1f8a70', cross = '#ffffff', grip = true } = {}) {
  const line = lineOf(c);
  return `
        <g data-bag="1" transform="translate(0 10) rotate(90)">
          <path d="M -6 3 Q -6 -8 0 -8 Q 6 -8 6 3" fill="none" stroke="#c9b48f" stroke-width="2.4" stroke-linecap="round"/>
          <path d="M -15 3 L 15 3 L 16.5 40 Q 0 42 -16.5 40 Z" fill="${color}" stroke="${line}" stroke-width="1.1" stroke-linejoin="round"/>
          <path d="M -15 3 L 15 3 L 15.2 8 L -15.2 8 Z" fill="#e8e3d8" stroke="${line}" stroke-width=".7"/>
          <path d="M -15.6 30 L 15.6 30 L 16.1 36 L -16.1 36 Z" fill="${band}"/>
          <circle cx="0" cy="19" r="7.5" fill="${band}"/>
          <path d="M -4.2 19 h 8.4 M 0 14.8 v 8.4" stroke="${cross}" stroke-width="2.6" stroke-linecap="round"/>
        </g>${grip ? gripFingers(c, { reach: 13, from: -9 }) : ''}`;
}
function card(c, { color = '#2f6fd0', grip = true } = {}) {
  const line = lineOf(c);
  return `
        <g data-card="1" transform="translate(0 10) rotate(90)">
          <rect x="-15" y="-21" width="30" height="20" rx="2.6" fill="${color}" stroke="${line}" stroke-width=".9"/>
          <path d="M -15 -9 H 15" stroke="#ffffff" stroke-width="1.6" opacity=".35"/>
          <rect x="-11" y="-18" width="7" height="5.4" rx="1.2" fill="#f2c94c" stroke="#a88424" stroke-width=".6"/>
          <path d="M -11 -5 h 9 M 3 -5 h 7" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round" opacity=".85"/>
          <path d="M 7 -17 q 2 2 0 4 M 9.5 -18.5 q 3.4 3.5 0 7" stroke="#ffffff" stroke-width="1" fill="none" stroke-linecap="round"/>
        </g>${grip ? gripThumb(c, { reach: 10, x: 1 }) : ''}${tingBadge(26)}`;
}
function stampcard(c, { color = '#ffffff', band = '#2f9e8f', stamped = false, grip = true } = {}) {
  const line = lineOf(c);
  const ring = (x, y, done) => `<circle cx="${x}" cy="${y}" r="3.6" fill="none" stroke="${band}" stroke-width=".8" opacity=".8"/>${done ? `<circle cx="${x}" cy="${y}" r="2" fill="${band}" opacity=".7"/>` : ''}`;
  return `
        <g data-stampcard="1" transform="translate(0 10) rotate(90)"><circle data-stampspot="1" cx="13.5" cy="-16" r="0.6" fill="none"/>
          <rect x="-20" y="-28" width="40" height="27" rx="2.4" fill="${color}" stroke="${line}" stroke-width=".9"/>
          <rect x="-20" y="-28" width="40" height="7" rx="2.4" fill="${band}"/><path d="M -15 -24.5 h 12" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round"/>
          ${[-13.5, -4.5, 4.5, 13.5].map((x, n) => ring(x, -16, n < 3)).join('')}${[-13.5, -4.5, 4.5, 13.5].map((x) => ring(x, -7, false)).join('')}
          <g data-stampink="${stamped ? 'always' : '1'}" style="${stamped ? '' : 'display:none'}" transform="translate(13.5 -16)">
            <circle r="5.6" fill="#e8f0f0" fill-opacity=".2" stroke="#d1263b" stroke-width="1.6"/><circle r="3.4" fill="none" stroke="#d1263b" stroke-width=".9"/>
            <path d="M -2 1.4 h 4 M -1.2 -0.6 l 1.2 -1.6 l 1.2 1.6" stroke="#d1263b" stroke-width="1" fill="none" stroke-linecap="round"/></g>
        </g>${grip ? gripThumb(c, { reach: 10, x: 1 }) : ''}`;
}
const banknote = (fill = '#bfe3c6', edge = '#2f7a4f', mark = '#2f7a4f') => `
          <rect x="-15" y="-7" width="30" height="14" rx="1.6" fill="${fill}" stroke="${edge}" stroke-width="1"/>
          <rect x="-12.6" y="-4.8" width="25.2" height="9.6" rx="1" fill="none" stroke="${mark}" stroke-width=".6" opacity=".7"/>
          <circle cx="-5" cy="0" r="3.3" fill="${mark}" opacity=".55"/><path d="M 1.5 -2.4 h 8 M 1.5 0.4 h 6 M 1.5 3 h 8" stroke="${mark}" stroke-width="1.1" stroke-linecap="round" opacity=".8"/>`;
function cash(c, { grip = true } = {}) {
  return `
        <g data-cash="1" transform="translate(0 10) rotate(90)">
          <g transform="translate(-2 -22) rotate(-5)">${banknote('#cfe8d4')}</g><g transform="translate(0 -21) rotate(2)">${banknote('#bfe3c6')}</g><g transform="translate(2 -20) rotate(7)">${banknote('#d8e7c4', '#6b7f2e', '#6b7f2e')}</g>
        </g>${grip ? gripThumb(c, { reach: 11, x: 1 }) : ''}`;
}
return { roundGlasses, shortBeard, moustache, wrinkles, apronBib, cup, clipboard, phone, syringe, leash, pills, bag, card, stampcard, banknote, cash };
})();
__m['runtime/schema.js'] = (function () {
const DEFINITION_KEYS = {
  name: 'ten', colors: 'mau', restPose: 'nghi',
  hair: 'toc', hat: 'mu', eye: 'mat', nose: 'mui', faceExtras: 'net', beard: 'beard',
  top: 'ao', sideShading: 'suon', sideShadingOpacity: 'damSuon', collar: 'coAo',
  accessories: 'phuKien', shoulderAccessories: 'phuKienTren', shoes: 'giay',
  longSleeves: 'tayDai', backSkullColor: 'mauSoSau', backHair: 'backHair', stoop: 'stoop', skirt: 'skirt',
  heldItemL: 'heldItemL', heldItemR: 'heldItemR', badgeText: 'huyHieu', extrasFollowEyes: 'netTheoMat',
  outlineWidth: 'vienRong',
  headSize: 'coDau', neckDrop: 'dauLech', torsoScale: 'coThan', legScale: 'coChan', torsoWidth: 'torsoWidth',
  upperArmLength: 'daiCanhTay', forearmLength: 'daiCangTay', armThickness: 'dayTay', handSize: 'coBanTay',
  thighLength: 'daiDui', shinLength: 'daiOng', legThickness: 'dayChan', legGap: 'cachChan', footSize: 'coBanChan',
  sleeveLength: 'daiTayAo', sleeveSlant: 'xeoTayAo', sleeveFlare: 'rongTayAo', sleeveHemWidth: 'vienGau',
  sleeveCornerRadius: 'boGocTayAo', sleeveHemColor: 'mauGau', sleeveHemDash: 'netGau', sleeveHemInset: 'lechGau',
  faceShape: 'khuon', brows: 'may', browSpacing: 'mayX', browY: 'mayY',
  eyeSpacing: 'matX', eyeY: 'matY', eyeSize: 'matCo', noseOffsetY: 'muiY', noseSize: 'muiCo',
  mouthY: 'miengY', mouthWidth: 'miengRong', lipWidth: 'moiRong',
  cheekX: 'maX', cheekY: 'maY', cheekRadius: 'maRong', earX: 'taiX',
  featureTurnShift: 'netLech', hairTurnShift: 'tocLech', bunTurnShift: 'buiLech',
};
const FACE_SHAPE_KEYS = {
  halfWidth: 'rong', crownHeight: 'cao', chinLength: 'cam', widestY: 'yRong',
  foreheadSquareness: 'tranVuong', jawSquareness: 'hamVuong', foreheadWidth: 'rongTran', chinWidth: 'rongCam',
};
const BROW_KEYS = { halfLength: 'dai', thickness: 'day', arch: 'cong', taper: 'thon', slant: 'xech' };
const COLOR_KEYS = {
  skin: 'da', skinShadow: 'daToi', hair: 'toc', hairHighlight: 'tocSang',
  top: 'ao', topShadow: 'aoToi', trousers: 'quan', shoes: 'giay',
  iris: 'mat', lips: 'mieng', cheeks: 'ma', accent: 'phuKien',
  outline: 'vien', lineStroke: 'vienNet', brows: 'may', mouthInside: 'miengToi', tongue: 'luoi', teeth: 'rang',
  hat: 'mu', hatHighlight: 'muSang', innerShirt: 'aoTrong', stethoscope: 'ongNghe',
  buttons: 'cuc', tie: 'caVat', drawstrings: 'day',          // `skirt` (màu váy / tạp dề) đi qua nguyên vẹn
  fur: 'long', furLight: 'longSang', furDark: 'longToi', stripes: 'dom', nose: 'mui',
  collar: 'vongCo', tag: 'the', earInner: 'taiTrong', patches: 'patch',
};
const PERSON_STATE_KEYS = {
  x: 'x', y: 'y', opacity: 'mo', scale: 'co', facing: 'huong',
  lean: 'than', breath: 'tho', shoulders: 'vai',
  headTilt: 'dau', headX: 'dauX', headY: 'dauY',
  upperArmL: 'batL', upperArmR: 'batR', forearmL: 'cangL', forearmR: 'cangR', armSwingL: 'vungL', armSwingR: 'vungR',
  thighL: 'duiL', thighR: 'duiR', shinL: 'ongL', shinR: 'ongR', kneeLiftL: 'nhacL', kneeLiftR: 'nhacR', seat: 'seat',
  eyesClosed: 'matY', lookX: 'nhinX', lookY: 'nhinY', browL: 'mayL', browR: 'mayR',
  mouthOpen: 'mieng', pucker: 'chum', smile: 'cuoi', handL: 'tayL', handR: 'tayR', itemL: 'itemL', itemR: 'itemR',
};
const PET_STATE_KEYS = {
  x: 'x', y: 'y', opacity: 'mo', scale: 'co', facing: 'huong',
  sit: 'ngoi', breath: 'tho', chestX: 'truocX', chestY: 'truocY', hipX: 'sauX', hipY: 'sauY',
  arch: 'cong', puff: 'xu', headTilt: 'dau', headX: 'dauX', headY: 'dauY', earL: 'taiL', earR: 'taiR',
  eyesClosed: 'matY', lookX: 'nhinX', lookY: 'nhinY', pupil: 'dongTu',
  mouthOpen: 'mieng', tongue: 'luoi', smile: 'cuoi', tail: 'duoi', tailCurl: 'duoiCong',
};
const HAND_SHAPES = { relaxed: 'mo', fist: 'nam', thumb: 'cai', point: 'chi' };
const pick = (table, names) => Object.fromEntries(names.map((n) => [n, table[n]]));
const CONFIG_GROUPS = {
  proportions: ['than', pick(DEFINITION_KEYS, ['neckDrop', 'headSize', 'torsoScale', 'legScale'])],
  arms: ['tay', { ...pick(DEFINITION_KEYS, ['upperArmLength', 'forearmLength', 'armThickness', 'handSize']), restUpperArm: 'batNghi', restForearm: 'cangNghi' }],
  sleeves: ['tayAo', pick(DEFINITION_KEYS, ['sleeveLength', 'sleeveSlant', 'sleeveFlare', 'sleeveHemWidth', 'sleeveCornerRadius'])],
  legs: ['chan', pick(DEFINITION_KEYS, ['thighLength', 'shinLength', 'legThickness', 'legGap', 'footSize'])],
  faceShape: ['khuon', FACE_SHAPE_KEYS],
  brows: ['may', BROW_KEYS],
  browPosition: ['viTriMay', pick(DEFINITION_KEYS, ['browSpacing', 'browY'])],
  posture: ['dang', { stoop: 'stoop', skirtLength: 'skirtLength', skirtFlare: 'skirtFlare' }],
  features: ['net', pick(DEFINITION_KEYS, ['eyeSpacing', 'eyeY', 'eyeSize', 'noseOffsetY', 'noseSize', 'mouthY', 'mouthWidth'])],
};
const PET_SHAPE_KEYS = ['headSize', 'bodyLength', 'bodyThickness', 'legLength', 'tailLength', 'tailCurl', 'earSize'];
const REQUIRED_IDS = [
  ['hair-front', 'tocTruoc'], ['hair-bun', 'tocBui'],
  ['eye-L', 'matL'], ['eye-R', 'matR'], ['pupil-L', 'nguoiL'], ['pupil-R', 'nguoiR'],
  ['accessories', 'phuKien'], ['shoe-L', 'banL'], ['shoe-R', 'banR'],
];
const invert = (table) => Object.fromEntries(Object.entries(table).map(([pub, internal]) => [internal, pub]));
const INTERNAL = {
  definition: invert(DEFINITION_KEYS), faceShape: invert(FACE_SHAPE_KEYS), brows: invert(BROW_KEYS),
  colors: invert(COLOR_KEYS), personState: invert(PERSON_STATE_KEYS), petState: invert(PET_STATE_KEYS),
  hands: invert(HAND_SHAPES),
};
const renameKeys = (object, table) => (object && typeof object === 'object' && !Array.isArray(object)
  ? Object.fromEntries(Object.entries(object).map(([k, v]) => [table[k] || k, v])) : object);
const colorsToInternal = (colors) => renameKeys(colors, COLOR_KEYS);
const colorsToPublic = (colors) => renameKeys(colors, INTERNAL.colors);
const handToInternal = (v) => HAND_SHAPES[v] || v;
const handToPublic = (v) => INTERNAL.hands[v] || v;
function stateToInternal(state, pet = false) {
  const out = renameKeys(state, pet ? PET_STATE_KEYS : PERSON_STATE_KEYS);
  if (out && !pet) for (const k of ['tayL', 'tayR']) if (k in out) out[k] = handToInternal(out[k]);
  return out;
}
function stateToPublic(state, pet = false) {
  const out = renameKeys(state, pet ? INTERNAL.petState : INTERNAL.personState);
  if (out && !pet) for (const k of ['handL', 'handR']) if (k in out) out[k] = handToPublic(out[k]);
  return out;
}
const WRAPPED = Symbol('character.wrappedSlot');
function wrapDrawing(fn) {
  if (typeof fn !== 'function' || fn[WRAPPED]) return fn;
  const wrapped = (...args) => {
    let svg = fn(...args);
    if (typeof svg !== 'string') return svg;
    for (const [pub, internal] of REQUIRED_IDS) svg = svg.split(`-${pub}"`).join(`-${internal}"`).split(`-${pub}'`).join(`-${internal}'`);
    return svg;
  };
  wrapped[WRAPPED] = true;
  return wrapped;
}
const DRAWING_SLOTS = ['toc', 'mu', 'mat', 'mui', 'net', 'beard', 'coAo', 'phuKien', 'phuKienTren', 'giay', 'heldItemL', 'heldItemR'];
function definitionToInternal(definition) {
  const out = {};
  for (const [key, value] of Object.entries(definition)) {
    const k = DEFINITION_KEYS[key] || key;
    if (k === 'mau') out[k] = colorsToInternal(value);
    else if (k === 'nghi') out[k] = stateToInternal(value);
    else if (k === 'khuon') out[k] = renameKeys(value, FACE_SHAPE_KEYS);
    else if (k === 'may') out[k] = renameKeys(value, BROW_KEYS);
    else out[k] = value;
  }
  for (const slot of DRAWING_SLOTS) if (slot in out) out[slot] = wrapDrawing(out[slot]);
  return out;
}
function definitionToPublic(definition) {
  const out = {};
  for (const [key, value] of Object.entries(definition)) {
    const k = INTERNAL.definition[key] || key;
    if (key === 'mau') out[k] = colorsToPublic(value);
    else if (key === 'nghi') out[k] = stateToPublic(value);
    else if (key === 'khuon') out[k] = renameKeys(value, INTERNAL.faceShape);
    else if (key === 'may') out[k] = renameKeys(value, INTERNAL.brows);
    else if (key === 'mauSoSau') out[k] = INTERNAL.colors[value] || value;      // tên màu cũng đổi sang tên công khai
    else out[k] = value;
  }
  return out;
}
function configToInternal(config, pet = false) {
  if (!config) return config;
  const out = {};
  for (const [group, value] of Object.entries(config)) {
    if (group === 'colors') out.mau = colorsToInternal(value);
    else if (group === 'restPose') out.nghi = stateToInternal(value, pet);
    else if (pet && group === 'shape') out.shape = { ...value };
    else if (CONFIG_GROUPS[group]) out[CONFIG_GROUPS[group][0]] = renameKeys(value, CONFIG_GROUPS[group][1]);
    else out[group] = value;
  }
  return out;
}
function configToPublic(config, pet = false) {
  if (!config) return config;
  const groups = Object.fromEntries(Object.entries(CONFIG_GROUPS).map(([pub, [internal, table]]) => [internal, [pub, invert(table)]]));
  const out = {};
  for (const [group, value] of Object.entries(config)) {
    if (group === 'mau') out.colors = colorsToPublic(value);
    else if (group === 'nghi') out.restPose = stateToPublic(value, pet);
    else if (groups[group]) out[groups[group][0]] = renameKeys(value, groups[group][1]);
    else out[group] = value;
  }
  return out;
}
return { DEFINITION_KEYS, FACE_SHAPE_KEYS, BROW_KEYS, COLOR_KEYS, PERSON_STATE_KEYS, PET_STATE_KEYS, HAND_SHAPES, CONFIG_GROUPS, PET_SHAPE_KEYS, REQUIRED_IDS, colorsToInternal, colorsToPublic, stateToInternal, stateToPublic, DRAWING_SLOTS, definitionToInternal, definitionToPublic, configToInternal, configToPublic };
})();
__m['runtime/lighting.js'] = (function () {
const clamp = (value, low, high) => Math.max(low, Math.min(high, value));
function createLighting(S) {
  const { actors, backdrop, props, layers, surfaces, view, layer } = S;
  const MOODS = {
    day:     { name: 'day', dark: 0.06, keyShade: 0.16, key: [0.35, -0.8, -0.5],  shade: '20,28,40', tint: null,                       sun: [0.2, -0.6, 0.78],   sunColor: '255,244,214', sunAlpha: 0.62, lampsOn: false, warm: 0 },
    evening: { name: 'evening', dark: 0.3,  keyShade: 0.22, key: [0.8, -0.35, -0.45], shade: '45,26,48', tint: 'rgba(255,140,60,0.2)',     fog: 'rgba(255,176,128,0.1)', sun: [0.55, -0.36, 0.76], sunColor: '255,184,112', sunAlpha: 0.62, lampsOn: true,  warm: 0.26 },
    night:   { name: 'night', dark: 0.62, keyShade: 0.12, key: [0.2, -0.9, -0.3],   shade: '8,14,36',  tint: 'rgba(60,80,170,0.10)',     fog: 'rgba(46,62,120,0.12)', sun: null,                                         lampsOn: true,  warm: 0 },
  };
  const LENS = { day: { grade: [255, 248, 235, 0.06], vignette: 0.2, grain: 0.035 }, evening: { grade: [255, 146, 70, 0.2], vignette: 0.3, grain: 0.045 }, night: { grade: [46, 74, 170, 0.26], vignette: 0.42, grain: 0.06 } };
  for (const name of Object.keys(MOODS)) Object.assign(MOODS[name], LENS[name]);
  const lerp = (a, b, t) => a + (b - a) * t;
  const rgbaOf = (text, other) => { if (text) return text.match(/[\d.]+/g).map(Number); const o = rgbaOf(other || 'rgba(0,0,0,0)'); return [o[0], o[1], o[2], 0]; };
  const mixMood = (a, b, t) => {
    if (t <= 0) return a; if (t >= 1) return b;
    const rgb = (x, y) => x.split(',').map((v, i) => Math.round(lerp(+v, +y.split(',')[i], t))).join(',');
    const rgba = (x, y) => { const p = rgbaOf(x, y), q = rgbaOf(y, x); return `rgba(${p.slice(0, 3).map((v, i) => Math.round(lerp(v, q[i], t))).join(',')},${lerp(p[3], q[3], t).toFixed(3)})`; };
    const sun = a.sun || b.sun;
    return { name: t < 0.5 ? a.name : b.name, dark: lerp(a.dark, b.dark, t), keyShade: lerp(a.keyShade, b.keyShade, t), key: a.key.map((v, i) => lerp(v, b.key[i], t)),
      shade: rgb(a.shade, b.shade), tint: rgba(a.tint, b.tint), fog: rgba(a.fog, b.fog), sun, sunColor: rgb(a.sunColor || b.sunColor, b.sunColor || a.sunColor),
      sunAlpha: lerp(a.sun ? a.sunAlpha : 0, b.sun ? b.sunAlpha : 0, t), lampsOn: b.lampsOn, warm: lerp(a.warm, b.warm, t),
      grade: a.grade.map((v, i) => lerp(v, b.grade[i], t)), vignette: lerp(a.vignette, b.vignette, t), grain: lerp(a.grain, b.grain, t) };
  };
  const sunFade = () => (S.lighting && S.lighting.mood.sun ? clamp(S.lighting.mood.sunAlpha / 0.62, 0, 1) : 0);
  const norm = (v) => { const l = Math.hypot(...v) || 1; return v.map((c) => c / l); };
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const rgbOf = (hex) => { const h = hex.replace('#', ''), full = h.length === 3 ? h.split('').map((c) => c + c).join('') : h; return [0, 2, 4].map((i) => parseInt(full.slice(i, i + 2), 16)).join(','); };
  const lightSurface = (f) => {
    const mood = S.lighting.mood;
    if (!f.shadeEl) {
      f.shadeEl = document.createElement('div'); f.glowEl = document.createElement('div');
      const edge = f.edge = parseFloat(getComputedStyle(f.element).borderTopWidth) || 0;
      for (const el of [f.shadeEl, f.glowEl]) { el.style.cssText = `position:absolute;inset:${-edge}px;pointer-events:none`; f.element.appendChild(el); }
      if (f.kind === 'wall') f.glowEl.dataset.ao = 'linear-gradient(to top, rgba(0,0,0,.2), rgba(0,0,0,0) 24%), linear-gradient(to right, rgba(0,0,0,.1), rgba(0,0,0,0) 7%, rgba(0,0,0,0) 93%, rgba(0,0,0,.1))';
      if (f.kind === 'floor' && f.back) f.glowEl.dataset.ao = 'linear-gradient(to bottom, rgba(0,0,0,.16), rgba(0,0,0,0) 80px)';
    }
    const facing = Math.max(0, dot(f.n, S.lighting.key.map((c) => -c)));
    const darkness = 1 - (1 - mood.dark) * (1 - mood.keyShade * (1 - facing));
    const glow = [], mask = [];
    for (const lamp of S.lighting.lamps) {
      if (lamp.level <= 0.001) continue;
      const p = [lamp.x - f.origin[0], lamp.y - f.origin[1], lamp.z - f.origin[2]], d = dot(p, f.n);
      if (d < -20 || Math.abs(d) >= lamp.range) continue;                                        // đèn ở sau mặt này, hay quá xa
      const strength = lamp.power * lamp.level * (lamp.pulse ?? 1) * Math.pow(1 - Math.abs(d) / lamp.range, 0.8), R = Math.sqrt(lamp.range * lamp.range - d * d);
      const u = dot(p, f.u).toFixed(1), v = dot(p, f.v).toFixed(1), c = lamp.rgb;
      glow.push(`radial-gradient(circle ${R.toFixed(1)}px at ${u}px ${v}px, rgba(${c},${Math.min(0.66, 0.7 * strength).toFixed(3)}) 0, rgba(${c},${Math.min(0.34, 0.3 * strength).toFixed(3)}) ${(R * 0.4).toFixed(1)}px, rgba(${c},0) ${R.toFixed(1)}px)`);
      mask.push(`radial-gradient(circle ${R.toFixed(1)}px at ${u}px ${v}px, rgba(0,0,0,${Math.max(0, 1 - 1.9 * strength).toFixed(3)}) 0, rgba(0,0,0,${Math.max(0, 1 - 0.7 * strength).toFixed(3)}) ${(R * 0.45).toFixed(1)}px, rgba(0,0,0,1) ${R.toFixed(1)}px)`);
    }
    const night = f.window && mood.name === 'night';
    f.shadeEl.style.background = night ? 'linear-gradient(rgba(6,12,38,.9), rgba(18,30,70,.82))' : darkness > 0.004 ? `rgba(${mood.shade},${darkness.toFixed(3)})` : 'none';
    f.shadeEl.style.boxShadow = night && f.edge ? `inset 0 0 0 ${f.edge}px rgba(${mood.shade},${Math.min(0.85, darkness + 0.15).toFixed(3)})` : 'none';
    const masks = mask.length && !night ? mask.join(', ') : 'none';
    if (f.window) { const fade = sunFade(); f.element.style.boxShadow = fade > 0.05 ? `0 0 70px 14px rgba(${mood.name === 'evening' ? mood.sunColor : '255,252,240'},${(0.5 * fade).toFixed(3)})` : 'none'; }                       // kính đêm: đèn trong phòng không làm trời sáng ra
    f.shadeEl.style.maskImage = masks; f.shadeEl.style.webkitMaskImage = masks;
    f.shadeEl.style.maskComposite = 'intersect'; f.shadeEl.style.webkitMaskComposite = 'source-in';
    if (f.kind === 'floor' && S.lighting.gloss) {
      for (const lamp of S.lighting.lamps) {
        if (lamp.level <= 0.001 || lamp.kind === 'screen') continue;
        const u = lamp.x - f.origin[0], v = lamp.z + 160 - f.origin[2];
        glow.push(`radial-gradient(ellipse 46px 240px at ${u.toFixed(1)}px ${v.toFixed(1)}px, rgba(${lamp.rgb},${(0.26 * lamp.level).toFixed(3)}), rgba(${lamp.rgb},0))`);
      }
      for (const win of S.lighting.windows) {
        if (!mood.sun) continue;
        const u = win.x + win.width / 2 - f.origin[0], v = win.z + 220 - f.origin[2];
        glow.push(`radial-gradient(ellipse ${(win.width * 0.42).toFixed(1)}px 260px at ${u.toFixed(1)}px ${v.toFixed(1)}px, rgba(255,255,255,0.22), rgba(255,255,255,0))`);
      }
    }
    const fog = f.kind === 'wall' && mood.fog ? [`linear-gradient(${mood.fog}, ${mood.fog})`] : [];
    if (f.kind === 'wall' && S.lighting.skyline && mood.dark > 0.1) {
      const a = clamp((mood.dark - 0.06) * 1.65, 0, 0.92), line = (S.lighting.skyline * 100).toFixed(1);
      fog.push(`linear-gradient(to bottom, rgba(${mood.shade},${a.toFixed(3)}), rgba(${mood.shade},${(a * 0.8).toFixed(3)}) ${line}%, rgba(${mood.shade},0) ${line}%)`);
    }
    if (f.kind === 'wall' && mood.name !== 'night') fog.push(`linear-gradient(to bottom, rgba(${mood.shade},.16), rgba(${mood.shade},.05) 40%, rgba(${mood.shade},0) 70%)`);
    const layers = [...glow, ...fog, ...(mood.tint ? [`linear-gradient(${mood.tint}, ${mood.tint})`] : []), ...(f.glowEl.dataset.ao ? [f.glowEl.dataset.ao] : [])];
    f.glowEl.style.background = layers.length ? layers.join(', ') : 'none';
  };
  const inside = (poly, x, z) => { let hit = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [xi, zi] = poly[i], [xj, zj] = poly[j]; if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) hit = !hit; } return hit; };
  const sunAt = (x, z) => {
    if (!S.lighting || !S.lighting.patches.length) return 0;
    const hits = [-45, 0, 45].filter((dx) => S.lighting.patches.some((poly) => inside(poly, x + dx, z))).length;
    return hits / 3 * S.lighting.cloud * sunFade();
  };
  const lightAt = (x, y, z, self = null) => {
    const mood = S.lighting.mood;
    let level = 1 - (mood.dark > 0.1 ? mood.dark * 0.85 : 0), warm = mood.warm;
    const sources = [];
    for (const lamp of S.lighting.lamps) {
      if (lamp.level <= 0.001) continue;
      const d = Math.hypot(lamp.x - x, lamp.y - y, lamp.z - z);
      if (d >= lamp.range * 1.15) continue;
      const k = lamp.power * lamp.level * (lamp.pulse ?? 1) * Math.pow(1 - d / (lamp.range * 1.15), 1.5);
      const front = clamp(0.55 + 0.45 * (lamp.z - z) / Math.max(1, Math.hypot(lamp.x - x, lamp.z - z)), 0.15, 1);
      const night = mood.dark > 0.3 && lamp.kind !== 'screen' ? 1.7 : 1;
      level += k * 0.6 * night * (0.35 + 0.65 * front); warm += k * lamp.warmth * (0.4 + 0.6 * front);
      sources.push({ k, x: lamp.x, y: lamp.y, z: lamp.z, rgb: lamp.rgb, front, screen: lamp.kind === 'screen' });
    }
    for (const torch of S.lighting.torches) {
      if (torch.owner === self) continue;
      const d = beamGap(torch, x, y, z);
      if (d >= torch.range) continue;
      const k = torch.power * Math.pow(1 - d / torch.range, 1.2);
      level += k * 0.35 * (mood.dark > 0.3 ? 1.6 : 1); warm += k * 0.03;
      sources.push({ k, x: torch.x, y: torch.y, z: torch.z + 30, rgb: torch.rgb, front: 0.9, torch: true });
    }
    if (mood.sun) for (const win of S.lighting.windows) {
      const wx = win.x + win.width / 2, wy = win.y - win.height / 2, d = Math.hypot(wx - x, wy - y, win.z - z);
      if (d >= 1500) continue;
      sources.push({ k: 0.42 * S.lighting.cloud * sunFade() * (1 - d / 1500), x: wx, y: wy, z: win.z + 40, rgb: mood.name === 'evening' ? mood.sunColor : '206,226,255', window: true });
    }
    const sunlit = sunAt(x, z);
    if (sunlit > 0) {
      const sun = norm(mood.sun);
      level += 0.16 * sunlit; warm += (mood.name === 'evening' ? 0.16 : 0.06) * sunlit;
      sources.push({ k: 0.75 * sunlit, x: x - sun[0] * 1000, y: y - sun[1] * 1000, z: z - sun[2] * 1000, rgb: mood.sunColor, front: 0.6, sun: true });
    }
    if (mood.dark > 0.5) { const lit = S.lighting.lamps.reduce((sum, lamp) => sum + (lamp.kind === 'screen' ? 0.4 : 1) * lamp.level, 0); level -= 0.2 * clamp(1 - lit, 0, 1); }
    sources.sort((a, b) => b.k - a.k);
    let rim = sources[0] || null;
    if (mood.name === 'evening' && sunFade() > 0.2 && (!rim || rim.k < 0.35)) { rim = { k: 0.55 * sunFade(), x: x - mood.sun[0] * 1000, y: y - mood.sun[1] * 1000, z: z - mood.sun[2] * 1000, rgb: mood.sunColor }; sources.unshift(rim); }
    return { level: clamp(level, 0.22, 1.06), warm: clamp(warm, 0, 0.42), rim, sources };
  };
  let floorTone = null;
  const floorRgb = () => {
    if (floorTone) return floorTone;
    const strip = backdrop.find((el) => el.dataset.floor !== undefined);
    if (!strip) return (floorTone = '200,200,200');
    const style = getComputedStyle(strip), solid = style.backgroundColor.match(/[\d.]+/g);
    if (solid && (solid.length < 4 || +solid[3] > 0.1)) return (floorTone = solid.slice(0, 3).join(','));
    const hex = style.backgroundImage.match(/#([0-9a-f]{3,6})\b/i), rgb = style.backgroundImage.match(/rgba?\(([^)]+)\)/);
    return (floorTone = rgb ? rgb[1].split(',').slice(0, 3).map((v) => Math.round(+v)).join(',') : hex ? rgbOf(hex[0]) : '200,200,200');
  };
  const bounceAt = (actor, L) => {
    const mood = S.lighting.mood, sunlit = sunAt(actor.where, actor.spot.z);
    let amount = mood.name === 'day' ? 0.1 : mood.name === 'evening' ? 0.08 : 0.03;
    amount += 0.32 * sunlit;
    for (const src of L.sources) if (!src.window && !src.sun) amount += 0.1 * src.k;
    if (actor.spot.y > 0) amount *= 0.6;                                              // trên mặt bàn: mặt bàn nhỏ, hắt ít hơn sàn
    const floor = floorRgb().split(',').map(Number), sun = (mood.sunColor || '255,255,255').split(',').map(Number), mix = clamp(sunlit * 0.6, 0, 0.6);
    return { rgb: floor.map((v, i) => Math.round(lerp(v, sun[i], mix))).join(','), amount: clamp(amount, 0, 0.42) };
  };
  const wallHit = (x, z, angle, length) => {
    const dx = Math.cos(angle), dz = Math.sin(angle);
    let best = null;
    for (const f of surfaces) {
      if (f.kind !== 'wall' || dx * f.n[0] + dz * f.n[2] >= -0.05) continue;
      const ux = f.u[0], uz = f.u[2], ox = f.origin[0], oz = f.origin[2], det = dx * -uz - dz * -ux;
      if (Math.abs(det) < 1e-6) continue;
      const rx = ox - x, rz = oz - z, t = (rx * -uz - rz * -ux) / det, along = (dx * rz - dz * rx) / det;
      if (t <= 4 || t >= length - 4 || along < 0 || along > f.width) continue;
      if (!best || t < best.t) best = { t, wall: f, at: [x + dx * t, z + dz * t] };
    }
    return best;
  };
  const ramp = (stops, length, offset = 0) => stops.map(([alpha, at]) => `rgba(${alpha}) ${(at * length - offset).toFixed(1)}px`).join(', ');
  const climbOn = (el, hit, across, rise, background, opacity) => {
    const f = hit.wall, turn = -Math.atan2(f.u[2], f.u[0]) * 180 / Math.PI;
    Object.assign(el.style, { width: across.toFixed(1) + 'px', height: rise.toFixed(1) + 'px', opacity, background, borderRadius: '50% 50% 12% 12% / 34% 34% 6% 6%',
      transform: `translate3d(${hit.at[0].toFixed(1)}px, ${(-rise).toFixed(1)}px, ${hit.at[1].toFixed(1)}px) rotateY(${turn.toFixed(2)}deg) translate3d(${(-across / 2).toFixed(1)}px, 0px, 1.6px)` });
  };
  const climbEl = (blur) => {
    const el = document.createElement('div');
    el.style.cssText = `position:absolute;left:0;top:0;transform-origin:0 0;pointer-events:none;filter:blur(${blur}px);opacity:0`;
    layer(0).appendChild(el);
    return el;
  };
  const castShadows = (actor, rank, seen) => {
    const casts = [];
    if (S.lighting && seen > 0.05 && !actor.lamp) {
      const tall = actor.height * 0.85, x = actor.where, z = actor.spot.z, y = actor.spot.y;
      for (const lamp of S.lighting.lamps) {
        if (lamp.level <= 0.001 || lamp.kind === 'screen' || lamp.y <= tall + y + 20) continue;
        const dx = x - lamp.x, dz = z - lamp.z, flat = Math.hypot(dx, dz), d = Math.hypot(flat, lamp.y - y);
        if (d >= lamp.range * 1.3 || flat < 1) continue;
        const strength = lamp.power * lamp.level * (1 - d / (lamp.range * 1.3));
        const nightLamp = S.lighting.mood.dark > 0.3;
        casts.push({ angle: Math.atan2(dz, dx), length: clamp(flat * tall / (lamp.y - y - tall), tall * (nightLamp ? 0.9 : 0.25), tall * 2.2), alpha: (S.lighting.mood.name === 'evening' ? 0.3 : 1.8) * strength * seen });       // đêm: bóng theo đèn đường đậm hơn (đợt 23: "bóng nằm ngay dưới chân")
      }
      for (const torch of S.lighting.torches) {
        if (torch.kind !== 5 || torch.owner === actor) continue;
        const gap = beamGap(torch, x, y + tall * 0.5, z), near = clamp(1 - gap / torch.range, 0, 1);
        if (near <= 0.05) continue;
        const dx = x - torch.hx, dz = (z - torch.z) || 1, flat = Math.hypot(dx, dz), lift = Math.max(30, torch.hy - y - tall * 0.6);
        const dark = clamp((S.lighting.mood.dark - 0.1) / 0.5, 0.25, 1);
        const along = Math.sign(torch.x - torch.hx) || Math.sign(dx) || 1;
        casts.push({ angle: Math.atan2(0.18, along), length: clamp(flat * tall / lift, tall * 0.8, tall * 2.2), alpha: 0.95 * near * dark * seen });
      }
      if (S.lighting.mood.sun) for (const win of S.lighting.windows) {
        const wx = win.x + win.width / 2, dx = x - wx, dz = z - win.z, flat = Math.hypot(dx, dz);
        if (flat > 1400 || flat < 1) continue;
        casts.push({ angle: Math.atan2(dz, dx), length: tall * 0.9, alpha: 0.3 * (1 - flat / 1400) * S.lighting.cloud * sunFade() * seen, soft: true });
      }
      const sun = S.lighting.mood.sun, sunlit = sunAt(x, z);
      if (sun && (S.lighting.mood.name === 'evening' || sunlit > 0)) casts.push({ angle: Math.atan2(sun[2], sun[0]), length: tall * (S.lighting.mood.name === 'evening' ? 1.7 : 1.3), alpha: Math.max(S.lighting.mood.name === 'evening' ? 0.34 * sunFade() : 0, 0.55 * sunlit) * seen });
    }
    actor.casts = actor.casts || [];
    while (actor.casts.length < casts.length) {
      const el = document.createElement('div');
      el.style.cssText = 'position:absolute;left:0;top:0;transform-origin:0 0;border-radius:50%;pointer-events:none;filter:blur(3px)';
      actor.casts.push(el);
    }
    actor.climbs = actor.climbs || [];
    while (actor.climbs.length < actor.casts.length) actor.climbs.push(null);
    actor.casts.forEach((el, n) => {
      const cast = casts[n], up = actor.climbs[n];
      if (!cast) { el.style.opacity = '0'; if (up) up.style.opacity = '0'; return; }
      if (el.parentNode !== layers[rank]) layers[rank].appendChild(el);
      const across = actor.width * 0.26, opacity = Math.min(1, cast.alpha).toFixed(3);
      const stops = [['0,0,0,.7', 0], ['0,0,0,.42', 0.18], ['0,0,0,.2', 0.45], ['0,0,0,.05', 0.82], ['0,0,0,0', 1]];
      el.style.filter = `blur(${(2 + cast.length * 0.011).toFixed(1)}px)`;
      const hit = !cast.soft && actor.spot.y <= 0 ? wallHit(actor.where, actor.spot.z, cast.angle, cast.length) : null;
      if (hit) {
        const rise = Math.min((cast.length - hit.t) * 0.85, actor.height * 0.95), upEl = up || (actor.climbs[n] = climbEl(7));
        climbOn(upEl, hit, across * 1.1, rise, `linear-gradient(to top, ${ramp(stops, cast.length, hit.t)})`, opacity);
      } else if (up && up.style.opacity !== '0') up.style.opacity = '0';
      Object.assign(el.style, { width: (hit ? hit.t + across * 0.1 : cast.length).toFixed(1) + 'px', height: across.toFixed(1) + 'px', opacity,
        borderRadius: hit ? '50% 0 0 50%' : '50%',
        background: cast.soft ? 'radial-gradient(ellipse at 0% 50%, rgba(0,0,0,.4), rgba(0,0,0,0) 70%)' : `linear-gradient(to right, ${ramp(stops, cast.length)})`,
        transform: `translate3d(${actor.where.toFixed(1)}px, ${(-actor.spot.y - 0.7).toFixed(1)}px, ${actor.spot.z.toFixed(1)}px) rotateY(${(-cast.angle * 180 / Math.PI).toFixed(2)}deg) rotateX(90deg) translate(0px, ${(-across / 2).toFixed(1)}px)` });
    });
  };
  const boxShadows = () => {
    for (const prop of props) {
      const b = prop.spec;
      if (!b || b.y > 0) continue;
      const cx = b.x + b.width / 2, cz = b.z - b.depth / 2, casts = [], across = Math.max(b.width, b.depth) * 0.9;
      for (const lamp of S.lighting.lamps) {
        if (lamp.level <= 0.001 || lamp.kind === 'screen' || lamp.y <= b.height + 20) continue;
        const dx = cx - lamp.x, dz = cz - lamp.z, flat = Math.hypot(dx, dz), d = Math.hypot(flat, lamp.y);
        if (d >= lamp.range * 1.3 || flat < 1) continue;
        const strength = lamp.power * lamp.level * (1 - d / (lamp.range * 1.3));
        casts.push({ angle: Math.atan2(dz, dx), length: clamp(flat * b.height / (lamp.y - b.height), b.height * 0.6, b.height * 2.5) + across / 2, alpha: (S.lighting.mood.name === 'evening' ? 0.6 : 1.8) * strength });
      }
      const sun = S.lighting.mood.sun, sunlit = sunAt(cx, cz);
      if (sun && (S.lighting.mood.name === 'evening' || sunlit > 0)) casts.push({ angle: Math.atan2(sun[2], sun[0]), length: b.height * (S.lighting.mood.name === 'evening' ? 1.8 : 1.3) + across / 2, alpha: Math.max(S.lighting.mood.name === 'evening' ? 0.6 * sunFade() : 0, 0.75 * sunlit) });
      prop.casts = prop.casts || [];
      while (prop.casts.length < casts.length) {
        const el = document.createElement('div');
        el.style.cssText = 'position:absolute;left:0;top:0;transform-origin:0 0;pointer-events:none;filter:blur(5px)';
        layer(0).appendChild(el); prop.casts.push(el);
      }
      prop.climbs = prop.climbs || [];
      prop.casts.forEach((el, n) => {
        const cast = casts[n], up = prop.climbs[n];
        if (!cast || cast.alpha < 0.01) { if (el.style.opacity !== '0') el.style.opacity = '0'; if (up && up.style.opacity !== '0') up.style.opacity = '0'; return; }
        const shade = S.lighting.mood.shade, edge = Math.min(0.75, (Math.max(b.width, b.depth) / 2) / cast.length);
        const stops = [[`${shade},.75`, 0], [`${shade},.7`, edge], [`${shade},.32`, edge + (1 - edge) * 0.5], [`${shade},0`, 1]], opacity = Math.min(1, cast.alpha).toFixed(3);
        const hit = wallHit(cx, cz, cast.angle, cast.length);
        if (hit) {
          const upEl = up || (prop.climbs[n] = climbEl(8));
          climbOn(upEl, hit, across, Math.min(b.height * 1.6, (cast.length - hit.t) * 0.85), `linear-gradient(to top, ${ramp(stops, cast.length, hit.t)})`, opacity);
        } else if (up && up.style.opacity !== '0') up.style.opacity = '0';
        el.style.filter = `blur(${(3 + cast.length * 0.012).toFixed(1)}px)`;
        Object.assign(el.style, { width: (hit ? hit.t : cast.length).toFixed(1) + 'px', height: across.toFixed(1) + 'px', opacity,
          background: `linear-gradient(to right, ${ramp(stops, cast.length)})`,
          transform: `translate3d(${cx.toFixed(1)}px, -2.2px, ${cz.toFixed(1)}px) rotateY(${(-cast.angle * 180 / Math.PI).toFixed(2)}deg) rotateX(90deg) translate(0px, ${(-across / 2).toFixed(1)}px)` });
      });
    }
  };
  const wallShadow = (actor, seen) => {
    const wall = surfaces.find((f) => f.kind === 'wall' && f.n[2] > 0.9);
    const gap = wall ? actor.spot.z - wall.origin[2] : Infinity, reach = 420;
    const strength = S.lighting && wall && actor.width && !actor.lamp ? clamp(1 - gap / reach, 0, 1) * seen : 0;
    if (!actor.wallShade) {
      if (strength <= 0) return;
      actor.wallShade = document.createElement('div');
      actor.wallShade.style.cssText = 'position:absolute;left:0;top:0;transform-origin:0 0;pointer-events:none;border-radius:50%;filter:blur(14px)';
      layer(0).appendChild(actor.wallShade);
    }
    const el = actor.wallShade;
    if (strength <= 0) { if (el.style.opacity !== '0') el.style.opacity = '0'; return; }
    const L = lightAt(actor.where, actor.spot.y + actor.height * 0.45, actor.spot.z, actor), src = L.rim;
    const shift = src ? clamp((actor.where - src.x) * gap / Math.max(200, Math.abs(src.z - wall.origin[2])), -160, 160) : 0;
    const w = actor.width * (0.55 + gap / 900), h = actor.height * 0.8;
    Object.assign(el.style, { width: w.toFixed(1) + 'px', height: h.toFixed(1) + 'px', opacity: (strength * (S.lighting.mood.dark > 0.2 ? 0.5 : 0.34)).toFixed(3),
      background: `radial-gradient(closest-side, rgba(${S.lighting.mood.shade},.55), rgba(${S.lighting.mood.shade},0))`,
      transform: `translate3d(${(actor.where + shift - w / 2).toFixed(1)}px, ${(-actor.spot.y - h * 0.95).toFixed(1)}px, ${(wall.origin[2] + 1.5).toFixed(1)}px)` });
  };
  const toSet = (actor, ux, uy) => {
    const size = (actor.rig.constructor && actor.rig.constructor.KHUNG) || { w: 400, h: 470 }, unit = actor.height / size.h;
    return [actor.spot.x + (ux - size.w / 2) * unit, actor.spot.y + ((actor.ground || 1) * size.h - uy) * unit];
  };
  const svgPoint = (rig, element) => {
    const ctm = element && element.getScreenCTM && element.getScreenCTM(), root = rig.svg.getScreenCTM();
    if (!ctm || !root) return null;
    const p = new DOMPoint(+(element.getAttribute('cx') || 0), +(element.getAttribute('cy') || 0)).matrixTransform(ctm).matrixTransform(root.inverse());
    return [p.x, p.y];
  };
  const beamGap = (torch, x, y, z) => {
    const ext = torch.kind === 5 ? 1.4 : 0.5, ax = torch.hx, ay = torch.hy, bx = torch.x + (torch.x - torch.hx) * ext, by = torch.y + (torch.y - torch.hy) * ext;
    const vx = bx - ax, vy = by - ay, t = clamp(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy || 1), 0, 1);
    return Math.hypot(ax + vx * t - x, ay + vy * t - y, (torch.z - z) * 0.15);
  };
  const gadgetOf = (box, kind) => [...box.children].find((child) => +child.getAttribute('data-gadget') === kind);
  const findTorches = () => {
    const torches = [];
    for (const actor of actors) {
      const rig = actor.rig;
      if (!rig || !rig.el || !rig.s || !actor.height || actor.host.style.display === 'none' || !actor.host.contains(rig.svg)) continue;
      for (const side of ['L', 'R']) {
        const kind = Math.round(rig.s['gadget' + side] || 0), box = rig.el['gadget' + side];
        if ((kind !== 1 && kind !== 5) || !box) continue;
        const tip = svgPoint(rig, gadgetOf(box, kind).querySelector('[data-tip]')), hand = svgPoint(rig, rig.el['coTay' + side]);
        if (!tip || !hand) continue;
        const [x, y] = toSet(actor, ...tip), [hx, hy] = toSet(actor, ...hand);
        torches.push({ owner: actor, kind, side, x, y, z: actor.spot.z, hx, hy, power: kind === 5 ? 1 : 0.75, range: kind === 5 ? 320 : 200, rgb: '255,250,230' });
      }
    }
    S.lighting.torches = torches;
  };
  const aimTorch = (torch) => {
    const rig = torch.owner.rig, aim = rig.shineAim, to = aim && aim.target && aim.target.aimTo;
    if (torch.kind !== 5 || !to || !rig.el || aim.side !== torch.side) return;
    const pet = actors.find((actor) => actor.rig === to);
    if (!pet || !pet.width || typeof to.shotBox !== 'function') return;
    const group = gadgetOf(rig.el['gadget' + torch.side], 5), lensEl = group && group.querySelector('[data-lens]'), tipEl = group && group.querySelector('[data-tip]');
    const screenOf = (element, x, y) => { const ctm = element && element.getScreenCTM && element.getScreenCTM(); return ctm ? new DOMPoint(x, y).matrixTransform(ctm) : null; };
    const l = lensEl && screenOf(lensEl, +lensEl.getAttribute('cx'), +lensEl.getAttribute('cy')), t = tipEl && screenOf(tipEl, +tipEl.getAttribute('cx'), +tipEl.getAttribute('cy'));
    const box = to.shotBox('face');
    let f = pet.host.style.display !== 'none' ? screenOf(to.svg, box.x + box.width / 2, box.y + box.height / 2) : null;
    if (!f && S.set) {
      const [hx, hy] = toSet(pet, box.x + box.width / 2, box.y + box.height / 2), p = S.set.project(hx, hy, pet.spot.z), r = view.getBoundingClientRect();
      if (p.scale > 0) f = { x: r.left + p.x * r.width / (view.clientWidth || 1), y: r.top + p.y * r.height / (view.clientHeight || 1) };
    }
    if (!l || !t || !f) return;
    const now = Math.atan2(t.y - l.y, t.x - l.x), want = Math.atan2(f.y - l.y, f.x - l.x);
    let delta = (want - now) * 180 / Math.PI;
    delta = ((delta + 540) % 360) - 180;
    const key = 'bat' + torch.side;
    const next = clamp(rig.s[key] + clamp(torch.side === 'R' ? -delta : delta, -60, 60), -15, 172);
    if (Math.abs(rig.s[key] - next) > 0.05) { rig.s[key] = next; rig.render(); }
  };
  const squint = (actor) => {
    const rig = actor.rig;
    if (!rig || typeof rig.seatY === 'function' || !rig.s || typeof rig.s.matY !== 'number' || typeof rig.shotBox !== 'function') return;
    let glare = 0;
    if (S.lighting.torches.length && actor.height) {
      const box = rig.shotBox('face'), [fx, fy] = toSet(actor, box.x + box.width / 2, box.y + box.height / 2), reach = Math.max(90, 1.4 * box.width * actor.height / 470);
      const face = S.set.project(fx, fy, actor.spot.z), r = Math.max(12, reach * face.scale);
      for (const torch of S.lighting.torches) {
        if (torch.owner === actor) continue;
        const a = S.set.project(torch.hx, torch.hy, torch.z), tip = S.set.project(torch.x, torch.y, torch.z), ext = torch.kind === 5 ? 1.4 : 0.5;
        const bx = tip.x + (tip.x - a.x) * ext, by = tip.y + (tip.y - a.y) * ext, vx = bx - a.x, vy = by - a.y;
        const t = clamp(((face.x - a.x) * vx + (face.y - a.y) * vy) / (vx * vx + vy * vy || 1), 0, 1), gap = Math.hypot(a.x + vx * t - face.x, a.y + vy * t - face.y);
        glare = Math.max(glare, clamp(1.4 - gap / r, 0, 1) * (torch.kind === 5 ? 1 : 0.85));
      }
    }
    const eye = actor.eye || (actor.eye = { wrote: null, base: null });
    const own = eye.wrote && rig.s.matY === eye.wrote[0] && rig.s.dongTu === eye.wrote[1] ? eye.base : [rig.s.matY, rig.s.dongTu];
    eye.base = own;
    const next = glare > 0.02 ? [Math.max(own[0], Math.min(0.8, 0.85 * glare)), Math.min(own[1], 1 - 0.5 * glare)] : own;
    eye.wrote = next;
    if (rig.s.matY !== next[0] || rig.s.dongTu !== next[1]) { rig.s.matY = next[0]; rig.s.dongTu = next[1]; rig.render(); }
  };
  const torchPools = () => {
    const dark = clamp((S.lighting.mood.dark - 0.15) / 0.4, 0, 1), wall = surfaces.find((f) => f.kind === 'wall' && f.n[2] > 0.9);
    const beams = S.lighting.torches.filter((torch) => torch.kind === 5);
    while (S.lighting.pools.length < beams.length) {
      const el = document.createElement('div');
      el.style.cssText = 'position:absolute;left:0;top:0;transform-origin:0 0;pointer-events:none;border-radius:50%;filter:blur(8px)';
      layer(0).appendChild(el); S.lighting.pools.push(el);
    }
    S.lighting.pools.forEach((el, n) => {
      const torch = beams[n];
      if (!torch || dark < 0.02) { if (el.style.opacity !== '0') el.style.opacity = '0'; return; }
      const dx = torch.x - torch.hx, dy = torch.y - torch.hy, len = Math.hypot(dx, dy) || 1;
      const glow = `radial-gradient(closest-side, rgba(${torch.rgb},.85), rgba(${torch.rgb},.4) 55%, rgba(${torch.rgb},0))`;
      if (dy / len < -0.25 && torch.hy > 0) {
        const fx = torch.hx + dx * (torch.hy / -dy), w = 300, d = 150;
        Object.assign(el.style, { width: w + 'px', height: d + 'px', background: glow, opacity: (0.75 * dark).toFixed(3),
          transform: `translate3d(${(fx - w / 2).toFixed(1)}px, -1.2px, ${(torch.z - d / 2).toFixed(1)}px) rotateX(90deg)` });
      } else if (wall) {
        const wx = torch.x + dx / len * 260, wy = clamp(torch.y + dy / len * 260, 60, 900), r = 120 + (torch.z - wall.origin[2]) * 0.18;
        Object.assign(el.style, { width: (2 * r).toFixed(1) + 'px', height: (2 * r).toFixed(1) + 'px', background: glow, opacity: (0.6 * dark).toFixed(3),
          transform: `translate3d(${(wx - r).toFixed(1)}px, ${(-wy - r).toFixed(1)}px, ${(wall.origin[2] + 2).toFixed(1)}px)` });
      }
    });
  };
  const beamOverlays = () => {
    S.lighting.beams = S.lighting.beams || [];
    const box = view.getBoundingClientRect(), sx = view.clientWidth / (box.width || 1), sy = view.clientHeight / (box.height || 1);
    const live = [];
    for (const torch of S.lighting.torches) {
      const rig = torch.owner.rig, group = gadgetOf(rig.el['gadget' + torch.side], torch.kind);
      for (const el of group.querySelectorAll('[data-beam]')) if (el.style.display !== 'none') el.style.display = 'none';
      const centreOf = (el) => { const r = el.getBoundingClientRect(); return [(r.left + r.width / 2 - box.left) * sx, (r.top + r.height / 2 - box.top) * sy]; };
      const tip = centreOf(group.querySelector('[data-tip]')), from = centreOf(group.querySelector('[data-lens]'));
      const dx = tip[0] - from[0], dy = tip[1] - from[1], len = Math.hypot(dx, dy);
      if (len < 4) continue;
      const reach = len * (torch.kind === 5 ? 1.9 : 1.5), wide = reach * (torch.kind === 5 ? 0.5 : 0.8);
      const night = clamp((S.lighting.mood.dark - 0.1) / 0.5, 0, 1), strength = (torch.kind === 5 ? 0.55 : 1) + 0.4 * night;
      live.push({ from, angle: Math.atan2(dy, dx), reach, wide, strength, night, kind: torch.kind, hidden: torch.owner.host.style.display === 'none', z: +(torch.owner.host.style.zIndex || 1) });
    }
    while (S.lighting.beams.length < live.length) {
      const el = document.createElement('div'), spot = document.createElement('div');
      el.style.cssText = 'position:absolute;left:0;top:0;transform-origin:0 50%;pointer-events:none;mix-blend-mode:screen';
      spot.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;mix-blend-mode:screen;border-radius:50%;filter:blur(4px)';
      const flare = spot.cloneNode();
      view.appendChild(el); view.appendChild(spot); view.appendChild(flare); S.lighting.beams.push({ el, spot, flare });
    }
    S.lighting.beams.forEach(({ el, spot, flare }, n) => {
      const b = live[n];
      if (!b || b.hidden) { el.style.display = 'none'; spot.style.display = 'none'; flare.style.display = 'none'; return; }
      const day = 1 - b.night, f = Math.max(10, b.wide * 0.32) * (1 + 0.4 * day);
      flare.style.mixBlendMode = day > 0.5 ? 'normal' : 'screen'; spot.style.mixBlendMode = day > 0.5 ? 'normal' : 'screen';
      Object.assign(flare.style, { display: '', zIndex: 8992, width: (2 * f).toFixed(1) + 'px', height: (2 * f).toFixed(1) + 'px',
        background: `radial-gradient(closest-side, rgba(255,255,252,${(0.95 * b.strength).toFixed(3)}), rgba(255,250,225,${(0.55 * b.strength).toFixed(3)}) 30%, rgba(255,246,210,${(0.2 * b.strength).toFixed(3)}) 55%, rgba(110,110,100,${(0.14 * day).toFixed(3)}) 72%, rgba(110,110,100,0))`,
        transform: `translate(${(b.from[0] - f).toFixed(1)}px, ${(b.from[1] - f).toFixed(1)}px)` });
      const a = b.strength;
      Object.assign(el.style, { display: '', zIndex: 8990, width: b.reach.toFixed(1) + 'px', height: b.wide.toFixed(1) + 'px', filter: `blur(${Math.max(2, b.wide * 0.07).toFixed(1)}px)`,
        boxShadow: 'none',
        clipPath: 'polygon(0 45%, 100% 0, 100% 100%, 0 55%)',
        background: `linear-gradient(to right, rgba(255,251,228,${(0.8 * a).toFixed(3)}), rgba(255,246,206,${(0.34 * a).toFixed(3)}) 45%, rgba(255,242,180,0))`,
        transform: `translate(${b.from[0].toFixed(1)}px, ${(b.from[1] - b.wide / 2).toFixed(1)}px) rotate(${(b.angle * 180 / Math.PI).toFixed(2)}deg)` });
      const r = b.wide * 0.42, at = b.kind === 5 ? 0.62 : 0.87, cx = b.from[0] + Math.cos(b.angle) * b.reach * at, cy = b.from[1] + Math.sin(b.angle) * b.reach * at;
      Object.assign(spot.style, { display: '', zIndex: 8991, width: (2 * r).toFixed(1) + 'px', height: (2 * r).toFixed(1) + 'px',
        background: `radial-gradient(closest-side, rgba(255,255,245,${((b.night > 0.5 ? 0.75 : 0.55) * a).toFixed(3)}), rgba(255,248,214,${(0.3 * a).toFixed(3)}) 55%, rgba(255,244,190,0))`,
        transform: `translate(${(cx - r).toFixed(1)}px, ${(cy - r).toFixed(1)}px)` });
    });
  };
  return { MOODS, LENS, lerp, rgbaOf, mixMood, sunFade, norm, dot, rgbOf, lightSurface, inside, sunAt, lightAt, floorRgb, bounceAt, wallHit, ramp, climbOn, climbEl, castShadows, boxShadows, wallShadow, toSet, svgPoint, beamGap, gadgetOf, findTorches, aimTorch, squint, torchPools, beamOverlays };
}
return { createLighting };
})();
__m['runtime/set3d.js'] = (function () {
const { PROP_FRAME } = __m['runtime/props.js'];
const { createLighting } = __m['runtime/lighting.js'];
const { localMatrix } = __m['runtime/shading.js'];
const clamp = (value, low, high) => Math.max(low, Math.min(high, value));
const CAMERA_KEYS = ['yaw', 'pitch', 'distance', 'lens', 'x', 'y', 'z', 'zoom', 'blur'];
const FURNITURE = ['tv', 'table', 'counter', 'chair', 'stool', 'monitor', 'carrier', 'scale'];
const MEDIUM_WIDE = 0.85;
const CAMERA_LIMITS = Object.freeze({ pitch: [-8, 15], yaw: 60 });
const OVERVIEW = Object.freeze({ pitch: 14, lens: 5000, distance: 5000 });
function checkCamera(values, where) {
  for (const key of Object.keys(values)) {
    if (key === 'iso') throw new Error(`[character] ${where}: there is no isometric camera any more — a view from above shows the characters are flat cards. Use OVERVIEW (a long lens at a low angle)`);
    if (!CAMERA_KEYS.includes(key)) throw new Error(`[character] ${where}: unknown camera key "${key}" (${CAMERA_KEYS.join(', ')})`);
    if (typeof values[key] !== 'number' || !Number.isFinite(values[key])) throw new Error(`[character] ${where}: camera "${key}" must be a number`);
  }
  if ('pitch' in values && (values.pitch < CAMERA_LIMITS.pitch[0] || values.pitch > CAMERA_LIMITS.pitch[1]))
    throw new Error(`[character] ${where}: pitch ${values.pitch}° is outside ${CAMERA_LIMITS.pitch[0]}…${CAMERA_LIMITS.pitch[1]}° — from higher up the characters read as cards standing on the floor`);
  if ('yaw' in values && Math.abs(values.yaw) > CAMERA_LIMITS.yaw)
    throw new Error(`[character] ${where}: yaw ${values.yaw}° is beyond ±${CAMERA_LIMITS.yaw}° — the characters have no back to show. Cut to another angle instead`);
  if ('lens' in values && values.lens < 400) throw new Error(`[character] ${where}: lens ${values.lens} is too short (at least 400)`);
  if ('distance' in values && values.distance <= 50) throw new Error(`[character] ${where}: distance must be more than 50`);
  if ('blur' in values && (values.blur < 0 || values.blur > 30)) throw new Error(`[character] ${where}: blur ${values.blur} must be within 0…30`);
}
function createSet(view, { origin = null, camera: initial = {} } = {}) {
  if (!view || !view.appendChild) throw new Error('[character] createSet(view): view must be an element');
  if (getComputedStyle(view).position === 'static') view.style.position = 'relative';
  view.style.overflow = 'hidden';
  const base = { yaw: 0, pitch: 6, distance: 1700, lens: 1700, x: 0, y: 300, z: -350, zoom: 1, blur: 0 };
  const camera = { ...base }, marks = [];
  const backdrop = [], props = [], actors = [], layers = [], focused = [], surfaces = [];
  let ghostCount = 0;                                    // bàn tay vuốt chép lên trên con vật (đợt 32)
  let frame = null, room = null;                     // room: bề ngang sàn [xMin, xMax] — ra ngoài là ra khỏi phòng
  let trial = null;                                  // máy THỬ (đợt 32): `direct` đo đồ đạc ở mép một góc chưa đặt — đè lên máy của timeline
  const centre = () => origin || [view.clientWidth / 2, view.clientHeight * 0.57];
  const layer = (index) => {
    while (layers.length <= index) {
      const element = document.createElement('div');
      element.style.cssText = 'position:absolute;width:0;height:0;transform-style:preserve-3d';
      element.style.zIndex = 2 * layers.length;
      element.setAttribute('data-layout-ignore', '');
      view.appendChild(element); layers.push(element);
    }
    return layers[index];
  };
  const face = (parent, width, height, transform, style, centre = null, geom = null) => {
    const element = document.createElement('div');
    element.style.cssText = `position:absolute;left:0;top:0;transform-origin:0 0;width:${width}px;height:${height}px;transform:${transform};${style || ''}`;
    parent.appendChild(element);
    if (centre) focused.push({ element, centre, filter: element.style.filter || '', blur: 0 });
    if (geom) surfaces.push({ element, width, height, ...geom });
    return element;
  };
  const paint = (style, fallback) => (typeof style === 'string' && style.trim() ? (/[:;]/.test(style) ? style : `background:${style}`) : `background:${fallback}`);
  let lighting = null, litKey = '', driven = null;
  const { MOODS, LENS, lerp, rgbaOf, mixMood, sunFade, norm, dot, rgbOf, lightSurface, inside, sunAt, lightAt, floorRgb, bounceAt, wallHit, ramp, climbOn, climbEl, castShadows, boxShadows, wallShadow, toSet, svgPoint, beamGap, gadgetOf, findTorches, aimTorch, squint, torchPools, beamOverlays } = createLighting({ actors, backdrop, props, layers, surfaces, view, layer, get set() { return set; }, get lighting() { return lighting; } });
  const set = {
    camera,
    view,
    light({ mood = 'day', lamps = [], windows = [], gloss = false, shading = true, clouds = true, lens = true, grain = true, skyline = 0 } = {}) {
      if (!MOODS[mood]) throw new Error(`[character] set.light: mood must be ${Object.keys(MOODS).join(', ')} — got ${JSON.stringify(mood)}`);
      const preset = MOODS[mood];
      lighting = { mood: preset, key: norm(preset.key), lamps: [], torches: [], pools: [], skyline, windows, gloss, dust: [], shading, clouds: clouds && !!preset.sun, cloud: 1, sunFaces: [], patches: [], base: preset, shift: null, lens: null, bloom: [] };
      lighting.sky = document.createElement('div');
      lighting.sky.setAttribute('data-sky-shade', '');
      lighting.sky.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:0';
      view.insertBefore(lighting.sky, view.firstChild);
      lighting.skyKey = '';
      if (lens) {
        const grainImage = `url("data:image/svg+xml,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="220" height="220"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 1.6 -0.3"/></filter><rect width="220" height="220" filter="url(#n)"/></svg>')}")`;
        const make = (css) => { const el = document.createElement('div'); el.setAttribute('data-lens', ''); el.style.cssText = `position:absolute;inset:0;pointer-events:none;z-index:9000;${css}`; view.appendChild(el); return el; };
        lighting.lens = { grade: make('mix-blend-mode:soft-light'), vignette: make(''), grain: grain ? make(`background-image:${grainImage};background-size:220px 220px;mix-blend-mode:overlay`) : null, last: '' };
      }
      lamps.forEach((spec, n) => {
        const color = spec.color || '#ffd59a', lamp = { name: spec.name || `lamp${n + 1}`, x: spec.x || 0, y: spec.y ?? 600, z: spec.z ?? -500, rgb: rgbOf(color),
          power: spec.power ?? 1, range: spec.range ?? Math.max(760, (spec.y ?? 600) * 1.7), kind: spec.kind || 'point', level: (spec.on ?? preset.lampsOn) ? 1 : 0 };      // tầm sáng: đủ xuống tới sàn từ bóng đèn trên cao
        const [r, g, b] = lamp.rgb.split(',').map(Number);
        lamp.warmth = clamp((r - b) / 255, 0, 1) * 0.35;
        lamp.sprites = [];
        if (lamp.kind === 'screen') {
          if (lamp.range >= 900) {
            const halo = document.createElement('div'), wide = 680 * Math.sqrt(lamp.power);
            halo.style.cssText = `width:${wide}px;height:${wide * 0.8}px;aspect-ratio:1.25;border-radius:50%;pointer-events:none;filter:blur(6px)`;
            stand(halo, null, { x: lamp.x, z: lamp.z - 120, y: Math.max(0, lamp.y - wide * 0.4), height: wide * 0.8, turn: false, ground: 1, shadow: false });
            actors[actors.length - 1].lamp = lamp; lamp.halo = halo; lamp.sprites = [halo];
          }
          lighting.lamps.push(lamp); return;
        }
        const glow = document.createElement('div'), size = 150 * Math.sqrt(lamp.power);
        glow.style.cssText = `width:${size}px;height:${size}px;aspect-ratio:1;border-radius:50%;pointer-events:none;background:radial-gradient(closest-side, rgba(255,255,255,.95), rgba(${lamp.rgb},.75) 18%, rgba(${lamp.rgb},.22) 48%, rgba(${lamp.rgb},0))`;
        stand(glow, null, { x: lamp.x, z: lamp.z + 2, y: lamp.y - size / 2, height: size, turn: false, ground: 1, shadow: false });
        actors[actors.length - 1].lamp = lamp; lamp.sprites = [glow];
        const bloom = document.createElement('div'), wide = size * 2.8;
        bloom.style.cssText = `width:${wide}px;height:${wide}px;aspect-ratio:1;border-radius:50%;pointer-events:none;background:radial-gradient(closest-side, rgba(${lamp.rgb},.3), rgba(${lamp.rgb},.1) 45%, rgba(${lamp.rgb},0))`;
        stand(bloom, null, { x: lamp.x, z: lamp.z + 3, y: lamp.y - wide / 2, height: wide, turn: false, ground: 1, shadow: false });
        actors[actors.length - 1].lamp = lamp; lamp.sprites.push(bloom);
        if (lamp.kind === 'ceiling') {
          const cone = document.createElement('div'), wide = 520 * Math.sqrt(lamp.power);
          cone.style.cssText = `width:${wide}px;height:${lamp.y}px;aspect-ratio:${(wide / lamp.y).toFixed(4)};pointer-events:none;clip-path:polygon(44% 0, 56% 0, 100% 100%, 0 100%);background:linear-gradient(rgba(${lamp.rgb},.26), rgba(${lamp.rgb},.08) 70%, rgba(${lamp.rgb},0))`;
          stand(cone, null, { x: lamp.x, z: lamp.z + 1, y: 0, height: lamp.y, turn: false, ground: 1, shadow: false });
          actors[actors.length - 1].lamp = lamp; lamp.sprites.push(cone);
        }
        if (lamp.kind === 'point' && lamp.y > 300) {
          const r = Math.min(lamp.range * 0.42, 360);
          lamp.pool = face(layer(0), 2 * r, 2 * r, `translate3d(${lamp.x - r}px, -1.4px, ${lamp.z + 40 - r}px) rotateX(90deg)`,
            `pointer-events:none;border-radius:50%;opacity:0;background:radial-gradient(closest-side, rgba(${lamp.rgb},.55), rgba(${lamp.rgb},.22) 55%, rgba(${lamp.rgb},0))`);
        }
        lighting.lamps.push(lamp);
      });
      if (preset.sun) for (const win of windows) {
        const sun = norm(preset.sun), corners = [[win.x, win.y], [win.x + win.width, win.y], [win.x + win.width, win.y - win.height], [win.x, win.y - win.height]]
          .map(([x, y]) => { const t = -y / sun[1]; return [x + t * sun[0], win.z + t * sun[2]]; });
        lighting.patches.push(corners);
        const xs = corners.map((c) => c[0]), zs = corners.map((c) => c[1]), x0 = Math.min(...xs), z0 = Math.min(...zs), w = Math.max(...xs) - x0, h = Math.max(...zs) - z0;
        const shape = corners.map(([x, z]) => `${((x - x0) / w * 100).toFixed(2)}% ${((z - z0) / h * 100).toFixed(2)}%`).join(', ');
        const reach = win.y / -sun[1], vx = sun[0], vy = -sun[1], vz = sun[2], nx = 0 * vz - 0 * vy, ny = 0 * vx - 1 * vz, nz = 1 * vy - 0 * vx;
        const shaft = face(layer(0), win.width, reach, `matrix3d(1,0,0,0, ${vx.toFixed(4)},${vy.toFixed(4)},${vz.toFixed(4)},0, ${nx.toFixed(4)},${ny.toFixed(4)},${nz.toFixed(4)},0, ${win.x},${-win.y},${win.z + 2},1)`,
          `pointer-events:none;filter:blur(10px);background:linear-gradient(to bottom, rgba(${preset.sunColor},${(preset.sunAlpha * 0.32).toFixed(2)}), rgba(${preset.sunColor},${(preset.sunAlpha * 0.12).toFixed(2)}) 70%, rgba(${preset.sunColor},0))`);
        const motes = face(layer(0), win.width, reach, `matrix3d(1,0,0,0, ${vx.toFixed(4)},${vy.toFixed(4)},${vz.toFixed(4)},0, ${nx.toFixed(4)},${ny.toFixed(4)},${nz.toFixed(4)},0, ${win.x},${-win.y},${win.z + 3},1)`, 'pointer-events:none;overflow:hidden');
        for (let n = 0; n < 26; n++) {
          const dot = document.createElement('div'), r = 1.6 + ((n * 7) % 5) * 0.5;
          dot.style.cssText = `position:absolute;left:0;top:0;width:${r * 2}px;height:${r * 2}px;border-radius:50%;background:rgba(255,252,236,.85);box-shadow:0 0 ${r * 2}px rgba(255,248,220,.7)`;
          motes.appendChild(dot);
          lighting.dust.push({ dot, bx: ((n * 37) % 100) / 100 * win.width, by: ((n * 61) % 100) / 100 * reach, phase: n * 1.7, w: win.width, h: reach });
        }
        const patch = face(layer(0), w, h, `translate3d(${x0}px, -1px, ${z0}px) rotateX(90deg)`,
          `pointer-events:none;clip-path:polygon(${shape});filter:blur(6px);background:linear-gradient(to bottom, rgba(${preset.sunColor},${(preset.sunAlpha * 0.55).toFixed(2)}), rgba(${preset.sunColor},${preset.sunAlpha}))`);
        lighting.sunFaces.push(shaft, motes, patch);
      }
      for (const f of surfaces) f.window = f.kind === 'panel' && windows.some((win) => Math.abs(f.origin[0] - win.x) < 30 && Math.abs(f.origin[1] - win.y) < 30);
      litKey = '';
      set.update();
      return set;
    },
    lampPoint(which = null) {
      if (!lighting || !lighting.lamps.length) throw new Error('[character] set.lampPoint: the set has no lamps');
      const lamp = which === null ? lighting.lamps[0] : typeof which === 'number' ? lighting.lamps[which] : lighting.lamps.find((item) => item.name === which);
      if (!lamp) throw new Error(`[character] set.lampPoint: no lamp ${JSON.stringify(which)}`);
      return [lamp.x, Math.min(lamp.y * 0.62, 330), lamp.z];
    },
    lamp(which, on = true, duration = 0.6, { flicker = true } = {}) {
      if (!lighting) throw new Error('[character] set.lamp: call set.light({ lamps: […] }) first');
      const lamp = typeof which === 'number' ? lighting.lamps[which] : lighting.lamps.find((item) => item.name === which);
      if (!lamp) throw new Error(`[character] set.lamp: no lamp ${JSON.stringify(which)} (lamps: ${lighting.lamps.map((item) => item.name).join(', ')})`);
      if (!on || !flicker) return gsap.fromTo(lamp, { level: on ? 0 : 1 }, { level: on ? 1 : 0, duration, ease: 'power2.inOut', immediateRender: false, onUpdate: () => set.update() });
      const total = Math.max(duration, 0.9), steps = [[0.7, 0.1], [0.04, 0.12], [0.9, 0.1], [0.2, 0.1], [1, 0.58]], tl = gsap.timeline({ onUpdate: () => set.update() });
      tl.fromTo(lamp, { level: 0 }, { level: steps[0][0], duration: total * steps[0][1], ease: 'none', immediateRender: false });
      for (const [level, part] of steps.slice(1)) tl.to(lamp, { level, duration: total * part, ease: level === 1 ? 'power2.out' : 'none' });
      return tl;
    },
    shift(mood, duration = 5, { lamps = true } = {}) {
      if (!lighting) throw new Error('[character] set.shift: call set.light({ mood }) first');
      if (!MOODS[mood]) throw new Error(`[character] set.shift: mood must be ${Object.keys(MOODS).join(', ')} — got ${JSON.stringify(mood)}`);
      const state = { t: 0 }, from = lighting.base, to = MOODS[mood];
      lighting.shift = { from, to, state };
      const tl = gsap.timeline();
      tl.fromTo(state, { t: 0 }, { t: 1, duration, ease: 'sine.inOut', immediateRender: false, onUpdate: () => set.update() });
      if (lamps && to.lampsOn && (!from.lampsOn || to.dark > from.dark)) lighting.lamps.filter((lamp) => lamp.kind !== 'screen' && lamp.level < 0.5)
        .forEach((lamp, n) => tl.add(set.lamp(lamp.name, true, 0.9), duration * 0.55 + n * 0.35));
      return tl;
    },
    floor({ x = [-900, 900], z = [-1100, 200], y = 0, style = null } = {}) {
      const depth = z[1] - z[0], strips = clamp(Math.round(depth / 150), 1, 12), each = depth / strips;
      room = room ? [Math.min(room[0], x[0]), Math.max(room[1], x[1])] : [x[0], x[1]];
      for (let k = 0; k < strips; k++) {
        const strip = face(layer(0), x[1] - x[0], each + 0.5, `translate3d(${x[0]}px, ${-y}px, ${z[0] + k * each}px) rotateX(90deg)`,
          paint(style, '#a9c4cb') + `;background-position-y:${(-k * each).toFixed(2)}px`, [(x[0] + x[1]) / 2, y, z[0] + (k + 0.5) * each],
          { origin: [x[0], y, z[0] + k * each], u: [1, 0, 0], v: [0, 0, 1], n: [0, 1, 0], kind: 'floor', back: k === 0 });
        strip.dataset.floor = k;
        backdrop.push(strip);
      }
      return set;
    },
    wall({ from, to, height = 700, y = 0, style = null } = {}) {
      if (!Array.isArray(from) || !Array.isArray(to)) throw new Error('[character] set.wall({ from: [x, z], to: [x, z] }) needs both ends');
      const length = Math.hypot(to[0] - from[0], to[1] - from[1]), turn = -Math.atan2(to[1] - from[1], to[0] - from[0]) * 180 / Math.PI;
      const u = [(to[0] - from[0]) / length, 0, (to[1] - from[1]) / length];
      backdrop.push(face(layer(0), length, height, `translate3d(${from[0]}px, ${-y - height}px, ${from[1]}px) rotateY(${turn}deg)`, paint(style, '#c9dce1') + ';backface-visibility:hidden',
        [(from[0] + to[0]) / 2, y + height / 2, (from[1] + to[1]) / 2], { origin: [from[0], y + height, from[1]], u, v: [0, -1, 0], n: [-u[2], 0, u[0]], kind: 'wall' }));
      return set;
    },
    panel({ at, size, turn = 0, style = null } = {}) {
      const across = turn * Math.PI / 180;
      backdrop.push(face(layer(0), size[0], size[1], `translate3d(${at[0]}px, ${-at[1]}px, ${at[2]}px) rotateY(${turn}deg)`, paint(style, '#f4f7f8'),
        [at[0] + Math.cos(across) * size[0] / 2, at[1] - size[1] / 2, at[2] - Math.sin(across) * size[0] / 2],
        { origin: [at[0], at[1], at[2]], u: [Math.cos(across), 0, -Math.sin(across)], v: [0, -1, 0], n: [Math.sin(across), 0, Math.cos(across)], kind: 'panel' }));
      return set;
    },
    box({ x, z, width, depth, height, y = 0, colors = '#8fb3bf', name = null } = {}) {
      for (const [name, value] of Object.entries({ x, z, width, depth, height })) if (typeof value !== 'number') throw new Error(`[character] set.box: ${name} must be a number`);
      const tone = typeof colors === 'string' ? { top: colors, front: colors, side: colors } : colors;
      const group = document.createElement('div');
      group.style.cssText = 'position:absolute;left:0;top:0;width:0;height:0;transform-style:preserve-3d';
      layer(0).appendChild(group);
      const top = -y - height, middle = [x + width / 2, y + height / 2, z - depth / 2];
      face(layer(0), width + 80, depth + 60, `translate3d(${x - 40}px, ${-y - 2}px, ${z - depth - 18}px) rotateX(90deg)`,
        `background:rgba(0,0,0,.3);border-radius:24px;filter:blur(10px);opacity:${y > 0 ? 0 : 1}`);
      const geomTop = { origin: [x, y + height, z - depth], u: [1, 0, 0], v: [0, 0, 1], n: [0, 1, 0], kind: 'box' };
      face(group, width, depth, `translate3d(${x}px, ${top}px, ${z - depth}px) rotateX(90deg)`, paint(tone.top, '#f1f4f5'), middle, geomTop);
      face(group, depth, height, `translate3d(${x}px, ${top}px, ${z}px) rotateY(90deg)`, paint(tone.side, '#7da3b0') + ';filter:brightness(.94)', middle,
        { origin: [x, y + height, z], u: [0, 0, -1], v: [0, -1, 0], n: [-1, 0, 0], kind: 'box' });
      face(group, depth, height, `translate3d(${x + width}px, ${top}px, ${z}px) rotateY(90deg)`, paint(tone.side, '#7da3b0') + ';filter:brightness(.94)', middle,
        { origin: [x + width, y + height, z], u: [0, 0, -1], v: [0, -1, 0], n: [1, 0, 0], kind: 'box' });
      face(group, width, height, `translate3d(${x}px, ${top}px, ${z}px)`, paint(tone.front, '#8fb3bf'), middle,
        { origin: [x, y + height, z], u: [1, 0, 0], v: [0, -1, 0], n: [0, 0, 1], kind: 'box' });
      for (const item of focused.slice(-4)) item.solid = true;
      const prop = { group, centre: middle, top: y + height, front: z, span: [x, x + width], spec: { x, z, width, depth, height, y }, name };
      props.push(prop);
      return prop;
    },
    place(rig, { x = 0, z = 0, y = 0, height = null, turn = true, over = null } = {}) {
      const host = rig && (rig.host || (rig.svg && rig.svg.parentNode));
      if (!host || !rig.svg) throw new Error('[character] set.place(rig, …): pass a rig made by createCharacter / createPet — for a picture or a prop use set.stand(element, …)');
      const spot = stand(host, rig, { x, z, y, height, turn, ground: null, shadow: true });
      if (over) { actors.find((actor) => actor.rig === rig).over = over; set.update(); }
      return spot;
    },
    depth(rig, z, duration = 0.45, ease = 'sine.inOut', { between = null } = {}) {
      const actor = actors.find((item) => item.rig === rig);
      if (!actor) throw new Error('[character] set.depth(rig, z): rig must be placed with set.place()');
      if (typeof z !== 'number' || !isFinite(z)) throw new Error(`[character] set.depth(rig, z): z must be a number — got ${z}`);
      const tween = gsap.to(actor.spot, { z, duration: Math.max(0, duration), ease, immediateRender: false });
      set.depthLog.push({ rig, name: actor.host.dataset.name || actor.host.id || '', z, tween, between, how: 'tween' });
      return tween;
    },
    settleDepths(cuts = [], walks = null) {
      set.cutLog = cuts.slice();
      for (const move of set.depthLog) {
        if (!move.between) continue;
        const [from, to] = move.between, eps = 1e-3;
        const cut = cuts.filter((time) => time >= from - eps && time <= to + eps).sort((a, b) => b - a)[0];
        if (cut !== undefined) { move.tween.duration(0); move.tween.startTime(cut); move.how = 'cut'; move.at = cut; continue; }
        const walk = (walks ? walks(move.rig) : []).filter(([a, b]) => b > from && a < to).sort((x, y) => y[0] - x[0])[0];
        if (walk) {
          const a = Math.max(walk[0], from), b = Math.min(walk[1], to);
          move.tween.duration(Math.max(0.05, b - a)); move.tween.startTime(a); move.how = 'walk'; move.at = a;
          const tl = move.tween.parent, actor = actors.find((item) => item.rig === move.rig);
          if (tl && actor && typeof tl.seek === 'function') {
            const n = Math.max(2, Math.ceil((b - a) * 30)), xs = [], back = tl.time();
            for (let i = 0; i <= n; i++) { tl.seek(a + (b - a) * i / n, false); xs.push(move.rig.s.x || 0); }
            tl.seek(back, false);
            const x0 = xs[0], x1 = xs[n];
            if (Math.abs(x1 - x0) > 1e-3) {
              const ease = (p) => { const f = Math.min(n, Math.max(0, p * n)), k = Math.min(n - 1, Math.floor(f)), x = xs[k] + (xs[k + 1] - xs[k]) * (f - k);
                return Math.min(1, Math.max(0, (x - x0) / (x1 - x0))); };
              const tween = gsap.to(actor.spot, { z: move.z, duration: Math.max(0.05, b - a), ease, immediateRender: false });
              tl.remove(move.tween); tl.add(tween, a); move.tween = tween;
            }
          }
          continue;
        }
        move.how = 'slide'; move.at = move.tween.startTime();
      }
      return set;
    },
    stand(element, { x = 0, z = 0, y = 0, height = null, ground = null, shadow = true } = {}) {
      if (!element || !element.style) throw new Error('[character] set.stand(element, …): pass an element');
      const prop = element.querySelector && element.querySelector('svg[data-prop]');
      return stand(element, null, { x, z, y, height, turn: false, shadow, ground: ground != null ? ground : prop ? PROP_FRAME.floor / PROP_FRAME.h : 1 });
    },
    target(from, to, part = 'head', { at = null } = {}) {
      const of = (rig) => actors.find((actor) => actor.rig === rig);
      if (!of(from) || !of(to)) throw new Error('[character] set.target(from, to): both must be rigs placed with set.place()');
      const frameOf = (rig) => (rig.constructor && rig.constructor.KHUNG) || { w: 400, h: 470 };
      const facts = (actor) => {
        if (!actor.width) { actor.width = actor.host.offsetWidth; actor.height = actor.host.offsetHeight; }
        if (actor.ground === null) actor.ground = groundOf(actor.rig);
        const size = frameOf(actor.rig), unit = actor.height / size.h, ground = (actor.ground || 1) * size.h;
        return { size, unit, ground, x: actor.spot.x + ((actor.rig === to && typeof at === 'number' ? at : actor.rig.s.x || 0) + (typeof actor.rig.dropX === 'function' ? actor.rig.dropX() : 0)) * unit };
      };
      const head = () => {
        const actor = of(to), f = facts(actor), box = typeof to.shotBox === 'function' ? to.shotBox(part === 'body' || part === 'rear' ? 'full' : 'face') : null;
        const down = part === 'crown' ? -0.04 : part === 'top' ? 0.15 : part === 'chin' ? 0.8 : 0.5;          // 'chin' (đợt 35): dưới cằm — tay chìa cho liếm
        let hx = box ? box.x + box.width / 2 : f.size.w / 2, hy = box ? box.y + box.height * down : f.ground * (part === 'body' ? 0.4 : 0.6);
        if (part === 'chin' && box) hy = box.y + box.height * 0.92;
        if (part === 'rear' && box) hy = box.y + box.height * 0.52;                     // hông (mèo ngồi: giữa khung là ngực — lượt ba)
        const lips = part === 'lips' && to.el && to.el.moi ? lipsOf(to) : null;
        if (lips) { hx = lips.x; hy = lips.y; }
        if (part === 'rear' && box) hx += Math.sign(of(from).spot.x - (f.x + (hx - f.size.w / 2 - (to.s.x || 0)) * f.unit) || 1) * box.width * 0.25;
        if (part === 'leg' && typeof to.legPoint === 'function') { const q = to.legPoint(); hx = q.x; hy = q.y; }
        if (part === 'tongue' && typeof to.lickPoint === 'function') { const q = to.lickPoint(of(from).spot.x < f.x ? -1 : 1); hx = q.x; hy = q.y + 7; }
        return { x: f.x + (hx - f.size.w / 2 - (to.s.x || 0) - (typeof to.dropX === 'function' ? to.dropX() : 0)) * f.unit, y: actor.spot.y + (f.ground - hy) * f.unit };
      };
      let pose = null, seen = null;
      const mark = () => { if (typeof to.headPose === 'function') pose = to.headPose(); };
      return {
        rig: to,                                            // con vật / người được nhắm (đợt 35: `bandage`, `putCone` đeo đồ cho nó)
        get x() { mark(); const actor = of(from), f = facts(actor); return f.size.w / 2 + (head().x - actor.spot.x) / f.unit; },
        get y() { mark(); const actor = of(from), f = facts(actor); return f.ground - (head().y - actor.spot.y) / f.unit; },
        get span() { const box = typeof to.shotBox === 'function' ? to.shotBox('face') : null; return box ? box.width * facts(of(to)).unit / facts(of(from)).unit : 0; },
        pet: to,                                          // rig được nhắm tới (đợt 35: `givePill` vẽ bàn tay trên nó)
        follow(xp, yp, time = null) {
          if (typeof to.follow !== 'function') return { x: xp, y: yp };
          const reel = typeof time === 'number' && to.lastSequence ? to.lastSequence : null, before = reel ? reel.totalTime() : 0;
          if (reel) reel.totalTime(Math.min(time, reel.duration()), false);
          try { return followNow(xp, yp); } finally { if (reel) reel.totalTime(before, false); }
        },
        crown(x0, x1, time = null, bins = 1) {
          if (part !== 'crown' || typeof to.crownPoints !== 'function') return null;
          if (typeof time !== 'number' || !seen || seen.time !== time) {
            const reel = typeof time === 'number' && to.lastSequence ? to.lastSequence : null, before = reel ? reel.totalTime() : 0;
            if (reel) reel.totalTime(Math.min(time, reel.duration()), false);
            try { seen = { time, points: to.crownPoints().map((q) => toFrom(q.x, q.y)) }; } finally { if (reel) reel.totalTime(before, false); }
          }
          if (bins === 0) {                                   // bề ngang của đầu: { x0, x1 }
            const xs = seen.points.map((q) => q.x);
            return xs.length ? { x0: Math.min(...xs), x1: Math.max(...xs) } : null;
          }
          const tops = new Array(bins).fill(null), width = (x1 - x0) / bins || 1;
          for (const q of seen.points) {
            if (q.x < x0 || q.x > x1) continue;
            const i = Math.min(bins - 1, Math.floor((q.x - x0) / width));
            if (tops[i] === null || q.y < tops[i]) tops[i] = q.y;
          }
          return tops;
        },
      };
      function toPet(xp, yp) {
        const a = of(from), fa = facts(a), b = of(to), fb = facts(b), shift = (to.s.x || 0) + (typeof to.dropX === 'function' ? to.dropX() : 0);
        const X = a.spot.x + (xp - fa.size.w / 2) * fa.unit, Y = a.spot.y + (fa.ground - yp) * fa.unit;
        return { x: (X - fb.x) / fb.unit + fb.size.w / 2 + shift, y: fb.ground - (Y - b.spot.y) / fb.unit };
      }
      function toFrom(px, py) {
        const a = of(from), fa = facts(a), b = of(to), fb = facts(b), shift = (to.s.x || 0) + (typeof to.dropX === 'function' ? to.dropX() : 0);
        const X = fb.x + (px - fb.size.w / 2 - shift) * fb.unit, Y = b.spot.y + (fb.ground - py) * fb.unit;
        return { x: fa.size.w / 2 + (X - a.spot.x) / fa.unit, y: fa.ground - (Y - a.spot.y) / fa.unit };
      }
      function followNow(xp, yp) { const p = toPet(xp, yp), q = to.follow(p.x, p.y, pose); return toFrom(q.x, q.y); }
    },
    aimAt(from, to) {
      const of = (rig) => actors.find((actor) => actor.rig === rig);
      if (!of(from) || !of(to)) throw new Error('[character] set.aimAt(from, to): both must be rigs placed with set.place()');
      const inner = set.target(from, to);
      const screen = () => {
        const a = of(from), b = of(to);
        if (!a.frame || !b.width) return null;
        const size = (from.constructor && from.constructor.KHUNG) || { w: 400, h: 470 }, tsize = (to.constructor && to.constructor.KHUNG) || { w: 400, h: 470 };
        const box = typeof to.shotBox === 'function' ? to.shotBox('face') : { x: tsize.w / 2 - 40, y: tsize.h * 0.3, width: 80, height: 80 };
        const [hx, hy] = toSet(b, box.x + box.width / 2, box.y + box.height / 2), p = set.project(hx, hy, b.spot.z);
        return { x: (p.x - a.frame.left) / a.frame.w * size.w, y: (p.y - a.frame.top) / a.frame.h * size.h };
      };
      return { aimFrom: from, aimTo: to, get x() { const s = screen(); return s ? s.x : inner.x; }, get y() { const s = screen(); return s ? s.y : inner.y; } };
    },
    targetPoint(from, point) {
      const actor = actors.find((item) => item.rig === from);
      if (!actor) throw new Error('[character] set.targetPoint(from, [x, y, z]): from must be a rig placed in the set');
      const size = (from.constructor && from.constructor.KHUNG) || { w: 400, h: 470 };
      const facts = () => {
        if (!actor.width) { actor.width = actor.host.offsetWidth; actor.height = actor.host.offsetHeight; }
        if (actor.ground === null) actor.ground = groundOf(actor.rig);
        const unit = actor.height / size.h; return { unit, ground: (actor.ground || 1) * size.h, x: actor.spot.x + (from.s.x || 0) * unit };
      };
      return {
        get x() { const f = facts(); return size.w / 2 + (from.s.x || 0) + (point[0] - f.x) / f.unit; },
        get y() { const f = facts(); return f.ground - (point[1] - actor.spot.y) / f.unit; },
      };
    },
    project(x, y, z) {
      const lens = frame || set.update(), point = lens.matrix.transformPoint(new DOMPoint(x, -y, z));
      const scale = camera.lens / Math.max(1, camera.lens - point.z) * camera.zoom;
      return { x: lens.cx + point.x * scale, y: lens.cy + point.y * scale, scale, depth: point.z };
    },
    look(values = {}) {
      checkCamera(values, 'set.look');
      Object.assign(base, values);
      set.update();
      return set;
    },
    move(values, duration = 1, ease = 'sine.inOut') {
      checkCamera(values, 'set.move');
      return mark(values, Math.max(0, duration), ease);
    },
    cut(values) {
      checkCamera(values, 'set.cut');
      return mark(values, 0, 'none');
    },
    drive(tl) {
      driven = tl;                                       // thời gian của cảnh — cho những thứ trôi theo thời gian (bụi trong nắng)
      let queued = false;
      const driver = { _t: 0, get t() { return this._t; }, set t(value) {
        this._t = value;
        if (!queued) { queued = true; queueMicrotask(() => { queued = false; set.update(); }); }
      } };
      tl.to(driver, { t: 1, duration: Math.max(tl.duration(), 0.001), ease: 'none' }, 0);
      return set;
    },
    update() {
      Object.assign(camera, base);
      const placed = marks.filter((entry) => entry.tween.parent && entry.tween.parent !== gsap.globalTimeline)
        .sort((a, b) => a.tween.startTime() - b.tween.startTime() || a.order - b.order);
      for (const entry of placed) {
        const local = entry.tween.parent.time() - entry.tween.startTime();
        if (local < 0) continue;
        const done = entry.duration ? clamp(local / entry.duration, 0, 1) : 1, k = entry.curve(done);
        for (const [key, value] of Object.entries(entry.values)) camera[key] += (value - camera[key]) * k;
      }
      if (trial) Object.assign(camera, trial);
      if (lighting) {
        const time = driven ? driven.time() : 0;
        if (lighting.shift) lighting.mood = mixMood(lighting.shift.from, lighting.shift.to, lighting.shift.state.t);
        if (lighting.clouds) {
          const pass = Math.max(0, Math.sin(time * 0.57 + 0.6)) ** 2;                   // một đám mây qua mỗi ~11 giây
          lighting.cloud = 1 - 0.62 * pass;                                              // nhẹ hơn thì mắt không nhận ra (Gemini, đợt 19)
        }
        const opacity = (lighting.cloud * sunFade()).toFixed(3);
        for (const el of lighting.sunFaces) if (el.style.opacity !== opacity) el.style.opacity = opacity;
        {
          const mood = lighting.mood, a = clamp((mood.dark - 0.06) * 1.45, 0, 0.84), key = `${mood.shade}|${a.toFixed(3)}|${(mood.sunAlpha || 0).toFixed(2)}`;
          if (key !== lighting.skyKey) {
            lighting.skyKey = key;
            const sun = mood.sun && mood.sunColor ? clamp(mood.sunAlpha / 0.62, 0, 1) * (mood.warm > 0.1 ? 0.45 : 0) : 0;
            lighting.sky.style.background = a < 0.01 ? 'none' : `linear-gradient(rgba(${mood.shade},${Math.min(0.92, a * 1.1).toFixed(3)}), rgba(${mood.shade},${(a * 0.8).toFixed(3)}) 55%, ${sun > 0.01 ? `rgba(${mood.sunColor},${sun.toFixed(3)})` : `rgba(${mood.shade},${(a * 0.7).toFixed(3)})`})`;
          }
        }
        if (lighting.lens) {
          const mood = lighting.mood, g = mood.grade, lens = lighting.lens, key = `${g.map((v) => v.toFixed(2))}|${mood.vignette.toFixed(3)}`;
          if (key !== lens.last) {
            lens.last = key;
            lens.grade.style.background = `rgba(${g.slice(0, 3).map(Math.round).join(',')},${g[3].toFixed(3)})`;
            lens.vignette.style.background = `radial-gradient(ellipse 75% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,${mood.vignette.toFixed(3)}) 100%)`;
            if (lens.grain) lens.grain.style.opacity = (mood.grain * 4.4).toFixed(3);                     // nhẹ hơn thì nén video xoá mất (Gemini đợt 20)
          }
          const frame = Math.floor(time * 24);
          if (lens.grain) lens.grain.style.backgroundPosition = `${(frame * 73) % 220}px ${(frame * 131) % 220}px`;
        }
        for (const lamp of lighting.lamps) {
          if (lamp.kind !== 'screen') continue;
          lamp.baseRgb = lamp.baseRgb || lamp.rgb;
          const shot = Math.floor((time + lamp.x * 0.001) / 2.3), tones = [lamp.baseRgb, '255,196,160', '168,214,255', '214,255,220'];
          lamp.rgb = tones[(shot * 7 + 3) % tones.length];
          lamp.pulse = 0.78 + 0.12 * Math.sin(time * 9.1) * Math.sin(time * 3.7 + 1) + 0.1 * Math.sin(time * 23);
        }
      }
      const pull = camera.lens - camera.distance, [cx, cy] = centre();
      const moves = `rotateX(${-camera.pitch}deg) rotateY(${-camera.yaw}deg) translate3d(${-camera.x}px, ${camera.y}px, ${-camera.z}px)`;
      view.style.perspective = camera.lens + 'px';
      view.style.perspectiveOrigin = `${cx}px ${cy}px`;
      frame = { cx, cy, matrix: new DOMMatrix(`translateZ(${pull}px) ${moves}`) };
      for (const actor of actors) {
        if (!actor.width) { actor.width = actor.host.offsetWidth; actor.height = actor.host.offsetHeight; }
        const size = actor.rig && actor.rig.constructor && actor.rig.constructor.KHUNG;
        actor.step = size && actor.height && actor.rig.s && typeof actor.rig.s.x === 'number' ? actor.rig.s.x + (typeof actor.rig.dropX === 'function' ? actor.rig.dropX() : 0) : 0;
        actor.unit = size && actor.height ? actor.height / size.h : 0;
        actor.where = actor.spot.x + actor.step * actor.unit;
      }
      const isPerson = (actor) => !!(actor.rig && typeof actor.rig.seatY === 'function');
      const together = (a, b) => Math.abs(a.spot.z - b.spot.z) < 30 && Math.abs(a.where - b.where) < 220;
      const shown = actors.map((actor) => ({ actor, at: set.project(actor.where, actor.spot.y, actor.spot.z) })).sort((a, b) => {
        if (isPerson(a.actor) !== isPerson(b.actor) && together(a.actor, b.actor)) return isPerson(a.actor) ? 1 : -1;
        return a.at.depth - b.at.depth;
      });
      for (const item of shown.filter((entry) => entry.actor.over)) {
        const from = shown.indexOf(item), to = shown.findIndex((entry) => entry.actor.rig === item.actor.over);
        if (to > from && together(item.actor, shown[to].actor)) { shown.splice(from, 1); shown.splice(to, 0, item); }
      }
      for (const item of shown.filter((entry) => isPerson(entry.actor) && entry.actor.rig && entry.actor.rig.caring && entry.actor.rig.s && entry.actor.rig.s.careFront > 0.5)) {
        for (const pet of shown.filter((entry) => entry.actor.rig && item.actor.rig.caring.has(entry.actor.rig))) {
          const from = shown.indexOf(pet), to = shown.indexOf(item);
          if (from < to && together(item.actor, pet.actor)) { shown.splice(from, 1); shown.splice(shown.indexOf(item) + 1, 0, pet); }
        }
      }
      const partnerOf = (rig) => rig.pairList && rig.pairList[Math.round(rig.s.pairSlot || 0)];
      for (const item of shown.filter((entry) => isPerson(entry.actor) && entry.actor.rig.s && entry.actor.rig.s.pairFront > 0.5 && partnerOf(entry.actor.rig))) {
        const from = shown.indexOf(item), to = shown.findIndex((entry) => entry.actor.rig === partnerOf(item.actor.rig));
        if (to > from && together(item.actor, shown[to].actor)) { shown.splice(from, 1); shown.splice(to, 0, item); }
      }
      if (lighting) { findTorches(); for (const torch of lighting.torches) aimTorch(torch); if (lighting.torches.some((t) => t.kind === 5)) findTorches(); torchPools(); for (const actor of actors) squint(actor); }
      for (let index = 0; index <= shown.length; index++) {
        const element = layer(index);
        element.style.left = cx + 'px'; element.style.top = cy + 'px';
        element.style.transform = `scale(${camera.zoom}) translateZ(${pull}px) ${moves}`;
      }
      shown.forEach(({ actor, at }, rank) => {
        const { host, rig } = actor;
        if (!actor.width) { actor.width = host.offsetWidth; actor.height = host.offsetHeight; }        // host đang ẩn thì chưa đo được: đo lại ở khung sau
        if (actor.ground === null && actor.width) actor.ground = groundOf(rig);
        let lit = '';
        if (lighting && !actor.lamp) {
          const L = lightAt(actor.where, actor.spot.y + (actor.height || 0) * 0.45, actor.spot.z, actor);
          const sideOf = (src) => (set.project(src.x, src.y, src.z).x < at.x ? -1 : 1);
          const fill = L.rim && L.sources.find((src) => src !== L.rim && src.k > 0.1 && src.rgb !== L.rim.rgb && sideOf(src) !== sideOf(L.rim)) || null;
          let back = 0, backRgb = '255,250,236', dim = 0, backLamp = 0;
          if (actor.width) {
            const w = actor.width * at.scale, h = actor.height * at.scale, top = at.y - h * (actor.ground || 1);
            for (const win of lighting.mood.sun ? lighting.windows : []) {
              if (win.z > actor.spot.z - 80) continue;
              const a = set.project(win.x, win.y, win.z), b = set.project(win.x + win.width, win.y - win.height, win.z);
              const across = Math.max(0, Math.min(b.x, at.x + w * 0.2) - Math.max(a.x, at.x - w * 0.2)) / (w * 0.4);
              const up = Math.max(0, Math.min(b.y, top + h * 0.6) - Math.max(a.y, top)) / (h * 0.6);
              const k = across * up * lighting.cloud * sunFade() * (lighting.mood.name === 'day' ? 1 : 0.8);
              if (k > back) { back = k; backRgb = lighting.mood.name === 'evening' ? lighting.mood.sunColor : '255,250,236'; }
              dim = Math.max(dim, k);
            }
            for (const lamp of lighting.lamps) {
              if (lamp.kind === 'screen' || lamp.level < 0.3 || lamp.z > actor.spot.z - 80) continue;
              const p = set.project(lamp.x, lamp.y, lamp.z), near = Math.hypot((p.x - at.x) / (w * 0.5), (p.y - (top + h * 0.35)) / (h * 0.5));
              const k = clamp(1.2 - near, 0, 1) * lamp.level * 0.9;
              if (k > back) { back = k; backRgb = lamp.rgb; }
              backLamp = Math.max(backLamp, k);
              dim = Math.max(dim, k * 0.4);                                              // đèn sau lưng: mặt trước tối nhẹ (ngược sáng)
            }
          }
          const level = L.level * (1 - 0.38 * dim);
          if (Math.abs(level - 1) > 0.004 || L.warm > 0.004) lit = `brightness(${level.toFixed(3)}) sepia(${(L.warm * 0.7).toFixed(3)}) saturate(${(1 + L.warm * 0.9).toFixed(3)})`;
          if (actor.rig && typeof actor.rig.lightShade === 'function' && lighting.shading) {
            const mood = lighting.mood, centre = [actor.where, actor.spot.y + (actor.height || 0) * 0.45, actor.spot.z];
            let from, amount, glow = 0, rgb = '255,255,255';
            const key = L.sources.find((src) => src.k > 0.12 && (src.front ?? 1) >= 0.5);
            if (key) { from = [key.x, key.y, key.z]; amount = clamp(0.26 + key.k * 0.5, 0, 0.6); glow = clamp(key.k * 0.35, 0, 0.34) * (key.front ?? 1); rgb = key.rgb; }
            else { const key = mood.sun && mood.name === 'evening' ? norm(mood.sun) : lighting.key; from = [centre[0] - key[0] * 800, centre[1] - key[1] * 800, centre[2] - key[2] * 800]; amount = mood.name === 'night' ? 0.12 : mood.name === 'evening' ? 0.4 : 0.24; glow = mood.name === 'evening' ? 0.18 : 0; rgb = mood.name === 'evening' ? mood.sunColor : rgb; }
            const a = set.project(...from), b = set.project(...centre);
            if (mood.name === 'day' && isPerson(actor)) { amount = Math.max(amount, 0.34); glow = Math.max(glow, 0.32); if (!key) rgb = mood.sunColor || '255,244,214'; }
            if (!isPerson(actor)) { amount = Math.min(0.68, amount * 1.45); glow = Math.min(0.4, glow * 1.3); }
            if (dim > 0) glow *= 1 - dim * (0.3 + 0.7 * clamp((dim - 0.15) / 0.25, 0, 1));
            const tallPx = (actor.height || 0) * at.scale, small = clamp((700 - tallPx) / 400, 0, 1);
            amount = Math.min(0.75, amount * (1 + 0.5 * small)); glow = Math.min(0.5, glow * (1 + 0.6 * small) + (mood.name === 'night' ? 0 : 0.06 * small));
            const carried = !!(actor.rig.svg && !host.contains(actor.rig.svg));
            if (!isPerson(actor)) { amount = Math.min(carried ? 0.2 : 0.45, amount); if (carried) glow = Math.min(glow, 0.1); }
            const darkSide = !isPerson(actor) ? (mood.name === 'night' ? mood.shade : '46,36,30') : mood.name === 'day' ? '52,82,140' : mood.shade;
            actor.rig.lightShade(b.x - a.x, b.y - a.y, amount, rgb, glow, darkSide, fill ? fill.rgb : null, fill ? clamp(fill.k * 1.1, 0, 0.5) : 0);
            actor.keySide = Math.sign(a.x - b.x) || 1;                                     // phía nguồn sáng chính trên màn hình (viền mảnh bên dưới)
            actor.lightInfo = { mood: mood.name, key: !!key, back: +dim.toFixed(3), amount: +amount.toFixed(3), glow: +glow.toFixed(3) };
            if (typeof actor.rig.lightBounce === 'function') { const up = bounceAt(actor, L); actor.rig.lightBounce(up.rgb, carried ? 0 : up.amount); }      // trong vòng tay: không còn ánh sàn hắt lên
          }
          const scale = Math.max(0.3, at.scale), wide = lighting.mood.dark > 0.2 ? 3.4 : 2.2;
          if (actor.rig && lighting.mood.dark > 0.3) {
            const near = L.sources.find((src) => !src.window && !src.sun && !src.torch && !src.screen && src.k > 0.15);
            if (near) lit += ` drop-shadow(0 0 ${(9 / scale).toFixed(2)}px rgba(${near.rgb},${Math.min(0.45, near.k * 0.6).toFixed(3)}))`;
          }
          if ((!L.rim || L.rim.k <= 0.08) && actor.rig && actor.keySide && lighting.mood.name !== 'night') {
            const px = (1.6 / scale).toFixed(2), tone = lighting.mood.name === 'evening' ? lighting.mood.sunColor : '255,252,240';
            lit += ` drop-shadow(${actor.keySide * px}px ${(-px * 0.3).toFixed(2)}px 0 rgba(${tone},0.5))`;
          }
          if (L.rim && L.rim.k > 0.08) {                                                  // cả đạo cụ phẳng (cây, TV): viền sáng phía nguồn sáng
            const px = ((L.rim.window ? 3 : wide) * Math.min(1, L.rim.k * (L.rim.window ? 2.4 : 1.6)) / scale).toFixed(2);
            lit += ` drop-shadow(${sideOf(L.rim) * px}px ${(-px * 0.4).toFixed(2)}px 0 rgba(${L.rim.rgb},${Math.min(0.75, L.rim.k * 1.1).toFixed(3)}))`;
          }
          if (fill && actor.rig) {
            const px = (1.6 * Math.min(1, fill.k * 1.8) / scale).toFixed(2);
            lit += ` drop-shadow(${sideOf(fill) * px}px 0px 0 rgba(${fill.rgb},${Math.min(0.55, fill.k * 1.1).toFixed(3)}))`;
          }
          if (back > 0.08 && actor.rig) {
            const lampOnly = backLamp >= back - 0.001, px = ((lampOnly ? 3.2 : 5) * Math.min(1, back * 1.3) / scale).toFixed(2), alpha = Math.min(lampOnly ? 0.8 : 0.9, back * 1.1).toFixed(3);
            lit += ` drop-shadow(${px}px ${(-px * 0.3).toFixed(2)}px 0 rgba(${backRgb},${alpha})) drop-shadow(-${px}px ${(-px * 0.3).toFixed(2)}px 0 rgba(${backRgb},${alpha}))`;
            lit += lampOnly ? ` drop-shadow(0 0 ${(4 / scale).toFixed(2)}px rgba(${backRgb},${(0.4 * back).toFixed(3)}))` : ` drop-shadow(0 0 ${(14 / scale).toFixed(2)}px rgba(${backRgb},${(0.55 * back).toFixed(3)}))`;
          }
        }
        soften(actor, host, lit, blurAt(at.depth));
        host.style.zIndex = 2 * rank + 1;
        if (!actor.content) actor.content = contentOf(host);
        const [cx0, cy0, cx1, cy1] = actor.content, w = actor.width * at.scale, h = actor.height * at.scale;
        const left = at.x - w / 2, top = at.y - h * (actor.ground || 1);
        const away = camera.lens - at.depth < 60 || left + cx0 * w > view.clientWidth || left + cx1 * w < 0 || top + cy0 * h > view.clientHeight || top + cy1 * h < 0;
        actor.frame = away ? null : { left, top, w, h };                                                // khung host trên màn hình (cho `framing()`)
        if ((host.style.display === 'none') !== away) host.style.display = away ? 'none' : '';          // `display`, không `visibility`: `check` vẫn đo phần tử bị ẩn bằng visibility
        if (!away && actor.rig && typeof actor.rig.redrawSign === 'function') actor.rig.redrawSign();      // đợt 39 C: bảng chữ / chớp sáng đặt theo bàn tay — host vừa hiện lại thì vẽ lại
        const margin = actor.width * 0.25, inside = room ? Math.min(actor.where - room[0], room[1] - actor.where) : Infinity;
        const present = room ? clamp((inside + margin) / (2 * margin), 0, 1) : 1;
        if (actor.lamp) { if (host.style.opacity !== actor.lamp.level.toFixed(3)) host.style.opacity = actor.lamp.level.toFixed(3); }
        else if (+(host.style.opacity || 1) !== +present.toFixed(3)) host.style.opacity = present < 1 ? present.toFixed(3) : '';
        host.style.transform = `translate(${(at.x - (actor.width / 2 + actor.step * actor.unit) * at.scale).toFixed(2)}px, ${(at.y - actor.height * (actor.ground || 1) * at.scale).toFixed(2)}px) scale(${at.scale.toFixed(5)})`;
        const markEl = rig && rig.markEl;
        if (markEl) {
          const lit = !away && markEl.dataset.kind && +(markEl.getAttribute('opacity') || 0) > 0.01;
          if (lit) {
            if (!actor.markLayer) {
              actor.markLayer = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
              actor.markLayer.setAttribute('data-mark-layer', '');
              actor.markLayer.style.cssText = 'position:absolute;left:0;top:0;overflow:visible;pointer-events:none;z-index:9999';
              view.appendChild(actor.markLayer);
            }
            markEl.style.visibility = '';
            const box = view.getBoundingClientRect(), r = markEl.getBoundingClientRect(), local = markEl.getBBox();
            const sx = view.clientWidth / (box.width || 1), sy = view.clientHeight / (box.height || 1), layer = actor.markLayer;
            layer.setAttribute('viewBox', `${local.x} ${local.y} ${Math.max(1, local.width)} ${Math.max(1, local.height)}`);
            layer.setAttribute('width', (r.width * sx).toFixed(2)); layer.setAttribute('height', (r.height * sy).toFixed(2));
            layer.style.transform = `translate(${((r.left - box.left) * sx).toFixed(2)}px, ${((r.top - box.top) * sy).toFixed(2)}px)`;
            layer.style.opacity = markEl.getAttribute('opacity');
            layer.style.display = '';
            layer.innerHTML = markEl.innerHTML;
            markEl.style.visibility = 'hidden';
          } else {
            markEl.style.visibility = '';
            if (actor.markLayer) actor.markLayer.style.display = 'none';
          }
        }
        if (rig && rig.el && rig.el.bong && rig.el.bong.style.display !== 'none') rig.el.bong.style.display = 'none';      // dựng lại rig (đổi màu, cầm đồ) thì phần tử mới: ẩn lại
        if (actor.shadow) {
          if (actor.shadow.parentNode !== layers[rank]) layers[rank].appendChild(actor.shadow);
          const across = actor.width * 0.32, deep = across * 0.55, lifted = rig && rig.s && typeof rig.s.y === 'number' && rig.s.y < 0 ? clamp(1 + rig.s.y / 300, 0.4, 1) : 1;
          const carried = rig && rig.svg && !host.contains(rig.svg);
          const seen = lifted * present * (rig && rig.s && typeof rig.s.mo === 'number' ? clamp(rig.s.mo, 0, 1) : 1) * (away || carried ? 0 : 1);
          castShadows(actor, rank, seen);
          wallShadow(actor, seen);
          Object.assign(actor.shadow.style, { width: across + 'px', height: deep + 'px', opacity: seen.toFixed(3),
            transform: `translate3d(${(actor.where - across / 2).toFixed(2)}px, ${(-actor.spot.y - (actor.spot.y > 0 ? 2.5 : 0.5)).toFixed(2)}px, ${(actor.spot.z - deep / 2).toFixed(2)}px) rotateX(90deg)` });
        }
        if (!actor.turn) return;
        const own = rig.s.huong === actor.wrote ? actor.base : rig.s.huong;
        actor.base = own; actor.wrote = clamp(own - camera.yaw / 90, -1, 1);
        if (rig.s.huong !== actor.wrote) { rig.s.huong = actor.wrote; rig.render(); }
      });
      for (const prop of props) {
        const depth = set.project(...prop.centre).depth;
        const near = (actor) => prop.span && actor.where > prop.span[0] - 200 && actor.where < prop.span[1] + 200;
        const onTop = (actor) => actor.spot.y >= prop.top - 1;
        const tending = (actor) => isPerson(actor) && shown.some(({ actor: other }) => other !== actor && onTop(other) && near(other) && together(actor, other));
        const behind = ({ actor, at }) => (onTop(actor) || tending(actor) ? false : near(actor) ? actor.spot.z <= prop.front + 0.5 : at.depth < depth);
        const first = shown.findIndex((entry) => !behind(entry)), index = first < 0 ? shown.length : first;
        if (prop.group.parentNode !== layers[index]) layers[index].appendChild(prop.group);
      }
      const frameBox = view.getBoundingClientRect(), margin = 2;
      for (const item of focused) {
        let px = blurAt(set.project(...item.centre).depth);
        if (px && item.solid) {
          const r = item.element.getBoundingClientRect();
          if (r.left < frameBox.left - margin || r.top < frameBox.top - margin || r.right > frameBox.right + margin || r.bottom > frameBox.bottom + margin) px = 0;
        }
        soften(item, item.element, item.filter, px);
      }
      if (lighting) { boxShadows(); beamOverlays(); }
      if (lighting && lighting.dust.length) {
        const time = driven ? driven.time() : 0;
        for (const mote of lighting.dust) {
          const y = (mote.by + time * 14) % mote.h, x = mote.bx + Math.sin(time * 0.45 + mote.phase) * 18;
          mote.dot.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
          mote.dot.style.opacity = (0.35 + 0.65 * Math.abs(Math.sin(time * 1.3 + mote.phase))).toFixed(2);
        }
      }
      if (lighting) {
        const key = lighting.lamps.map((lamp) => (lamp.kind === 'screen' ? `${(lamp.level * (lamp.pulse ?? 1)).toFixed(2)}${lamp.rgb}` : lamp.level.toFixed(3))).join(',')
          + (lighting.shift ? `|${lighting.shift.state.t.toFixed(3)}` : '');
        if (key !== litKey) {
          litKey = key;
          surfaces.forEach(lightSurface);
          for (const lamp of lighting.lamps) for (const sprite of lamp.sprites) sprite.style.opacity = lamp.level.toFixed(3);
          const dusk = clamp((lighting.mood.dark - 0.1) / 0.45, 0, 1);
          for (const lamp of lighting.lamps) {
            if (lamp.pool) lamp.pool.style.opacity = (lamp.level * dusk).toFixed(3);
            if (lamp.halo) {
              const k = lamp.level * (lamp.pulse ?? 1) * dusk;
              lamp.halo.style.background = `radial-gradient(closest-side, rgba(${lamp.rgb},${(0.8 * k).toFixed(3)}), rgba(${lamp.rgb},${(0.36 * k).toFixed(3)}) 50%, rgba(${lamp.rgb},0))`;
              lamp.halo.style.opacity = '1';
            }
          }
        }
      }
      for (const pet of actors) {
        if (!pet.rig) continue;
        const caring = !pet.over && actors.find((item) => item.rig && item.rig !== pet.rig && ((item.rig.caring && item.rig.caring.has(pet.rig)) || item.rig.onTopPet === pet.rig) && item.rig.s && (item.rig.s.onTopL > 0.5 || item.rig.s.onTopR > 0.5));
        const ghosts = pet.ghosts || (pet.ghosts = []);
        const hide = (from) => { for (let n = from; n < ghosts.length; n++) if (ghosts[n]) ghosts[n].style.display = 'none'; };
        if (!pet.over && !caring) { hide(0); continue; }
        const person = caring || actors.find((item) => item.rig === pet.over), s = person && person.rig.s;
        const sides = !s ? [] : caring ? ['L', 'R'].filter((side) => s['onTop' + side] > 0.5) : [s.onTopR > 0.5 ? 'R' : s.onTopL > 0.5 ? 'L' : null].filter(Boolean);
        let slot = 0;
        for (const k of sides) {
          const hand = person.rig.el && person.rig.el['coTay' + k];
          const usable = hand && hand.id && person.host.style.display !== 'none' && pet.host.style.display !== 'none' && person.host.parentNode;
          if (!usable) continue;
          let ghost = ghosts[slot];
          if (!ghost) {
            ghost = ghosts[slot] = document.createElement('div');
            ghost.dataset.ghost = '1';
            const mask = `ghost${++ghostCount}`;
            ghost.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" style="display:block;overflow:visible"><g><use data-outline="1"/><use/></g>
              <defs><filter id="${mask}-white" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1 0"/></filter>
                <mask id="${mask}" maskUnits="userSpaceOnUse" x="-2000" y="-2000" width="4400" height="4400"><g><use filter="url(#${mask}-white)"/></g></mask></defs>
              <g mask="url(#${mask})"><use data-layer="up"/><use data-layer="cover"/></g></svg>`;
          }
          slot++;
          if (ghost.parentNode !== person.host.parentNode) person.host.parentNode.appendChild(ghost);
          ghost.className = person.host.className;
          ghost.style.cssText = person.host.style.cssText;
          ghost.style.zIndex = +(pet.host.style.zIndex || 0) + 1;
          ghost.style.pointerEvents = 'none';
          const svg = ghost.firstChild, outline = svg.firstChild.firstChild, use = outline.nextSibling;
          const ring = person.rig.svg.querySelector('#' + person.rig.id + '-vienTay');
          if (outline.getAttribute('href') !== '#' + hand.id) outline.setAttribute('href', '#' + hand.id);
          if (ring) outline.setAttribute('filter', `url(#${ring.id})`); else outline.removeAttribute('filter');
          const box = person.rig.svg.getAttribute('viewBox');
          if (box && svg.getAttribute('viewBox') !== box) svg.setAttribute('viewBox', box);
          const clip = svg.querySelector('mask > g'), clipUse = clip.firstChild;
          for (const item of [use, clipUse]) if (item.getAttribute('href') !== '#' + hand.id) item.setAttribute('href', '#' + hand.id);
          for (const [key, selector] of [['up', '[data-bounce]'], ['cover', '[data-shade]']]) {
            const layerEl = person.rig.svg.querySelector(':scope > ' + selector), item = svg.querySelector('use[data-layer="' + key + '"]');
            if (layerEl && layerEl.id && item.getAttribute('href') !== '#' + layerEl.id) item.setAttribute('href', '#' + layerEl.id);
          }
          let chain = new DOMMatrix();
          for (let node = hand.parentNode; node && node !== person.rig.svg; node = node.parentNode) {
            chain = localMatrix(node).multiply(chain);
          }
          const placed = `matrix(${[chain.a, chain.b, chain.c, chain.d, chain.e, chain.f].map((v) => +v.toFixed(4)).join(' ')})`;
          svg.firstChild.setAttribute('transform', placed); clip.setAttribute('transform', placed);
          ghost.style.display = '';
        }
        hide(slot);
      }
      return frame;
    },
    frameOn(subjects, size = 'medium', { avoid = null, lens = 1700, zoom = 1, at = null, seek = null, lamps = false, tight = false, limit = Infinity, roomy = false, core = false, hands = null, fill: share = null } = {}) {
      set.update();
      const W = view.clientWidth, H = view.clientHeight, list = Array.isArray(subjects) ? subjects : [subjects];
      const wanted = list.map((rig) => actors.find((actor) => actor.rig === rig)).filter(Boolean);
      if (!wanted.length) throw new Error('[character] set.frameOn: none of the subjects stands in this set');
      const measure = (actor) => {
        const host = actor.host, hidden = host.style.display === 'none', part = (actor.rig.el && actor.rig.el.goc) || actor.rig.svg;
        if (!part || !host.contains(part)) return null;                                   // đang được bế: trong tay người khác
        if (hidden) host.style.display = '';
        const mark = actor.rig.markEl, shown = mark && mark.style.display;
        if (mark) mark.style.display = 'none';
        const at = set.project(actor.where, actor.spot.y, actor.spot.z), box = view.getBoundingClientRect(), r = drawnRect(part);
        if (mark) mark.style.display = shown || '';
        if (hidden) host.style.display = 'none';
        if (!r.width || !at.scale) return null;
        const sx = W / box.width, sy = H / box.height, toX = (px) => actor.where + ((px - box.left) * sx - at.x) / at.scale, toY = (py) => actor.spot.y + (at.y - (py - box.top) * sy) / at.scale;
        const headEl = actor.rig.el && actor.rig.el.dau, h = headEl ? headEl.getBoundingClientRect() : null;
        const head = h && h.width ? { x0: toX(h.left), x1: toX(h.right), top: toY(h.top), base: toY(h.bottom) } : null;
        const upperEl = actor.rig.el && actor.rig.el.than, u = upperEl && upperEl !== part ? drawnRect(upperEl) : null;
        const upper = u && u.width ? { x0: toX(u.left), x1: toX(u.right) } : null;
        const coreEls = [actor.rig.el && actor.rig.el.dau, actor.rig.el && actor.rig.el.ao].filter(Boolean).map(drawnRect).filter((r) => r.width > 0);
        const core = coreEls.length && typeof actor.rig.seatY === 'function' ? { x0: toX(Math.min(...coreEls.map((r) => r.left))), x1: toX(Math.max(...coreEls.map((r) => r.right))) } : null;
        return { x0: toX(r.left), x1: toX(r.right), top: toY(r.top), base: toY(r.bottom), z: actor.spot.z, person: !!(actor.rig && typeof actor.rig.seatY === 'function'), head, upper, core, rig: actor.rig };
      };
      const FILL = { person: { close: 0.55, medium: 0.86, full: 0.84 }, pet: { close: 0.45, medium: 0.32, full: 0.22 } };
      const mixedClose = wanted.some((actor) => actor.rig && typeof actor.rig.seatY === 'function') && wanted.some((actor) => actor.rig && typeof actor.rig.seatY !== 'function');
      const regionOf = (m) => {
        const h = m.top - m.base;
        if (!m.person && size === 'close' && mixedClose && m.head) { const w = m.head.x1 - m.head.x0, hh = m.head.top - m.head.base; return { x0: m.head.x0 - 0.35 * w, x1: m.head.x1 + 0.35 * w, y0: m.head.base - 0.45 * hh, y1: m.head.top + 0.3 * hh }; }
        if (!m.person) { const w = m.x1 - m.x0, h = m.top - m.base; return { x0: m.x0 - 0.1 * w, x1: m.x1 + 0.1 * w, y0: m.base, y1: m.top + 0.35 * h }; }
        const across = size !== 'full' && core && m.core ? m.core : size !== 'full' && m.upper ? m.upper : m;     // góc trung / cận: bề ngang phần trên thân (đợt 32); `core`: lõi
        if (size === 'close' && mixedClose && m.head) {
          const hw = m.head.x1 - m.head.x0, pets = shots.filter((q) => !q.person), side = pets.length && (pets[0].x0 + pets[0].x1) / 2 > (m.head.x0 + m.head.x1) / 2 ? 1 : -1;
          return { x0: side < 0 ? Math.min(across.x0, m.head.x0 - 1.0 * hw) : across.x0, x1: side > 0 ? Math.max(across.x1, m.head.x1 + 1.0 * hw) : across.x1, y0: m.base + 0.62 * h, y1: m.head.top - 0.22 * (m.head.top - m.head.base) };
        }
        return { x0: across.x0, x1: across.x1, y0: size === 'close' ? m.base + 0.62 * h : size === 'medium' ? m.base + 0.45 * h : m.base, y1: m.top + (size === 'close' ? 0.08 * h : 0) };
      };
      const spread = (a, b) => (a && b ? { x0: Math.min(a.x0, b.x0), x1: Math.max(a.x1, b.x1) } : a || b);
      const merge = (a, b) => (a && b ? { ...a, x0: Math.min(a.x0, b.x0), x1: Math.max(a.x1, b.x1), top: Math.max(a.top, b.top), base: Math.min(a.base, b.base), upper: spread(a.upper, b.upper), core: spread(a.core, b.core) } : a || b);
      const otherActors = (avoid || actors.filter((actor) => !wanted.includes(actor) && actor.rig).map((actor) => actor.rig)).map((rig) => actors.find((actor) => actor.rig === rig)).filter(Boolean);
      const mergeHead = (a, b) => (a && b ? merge(a, b) : a || b);
      const mergeOther = (a, b) => (a && b ? { ...merge(a, b), head: mergeHead(a.head, b.head) } : a || b);
      const timed = Array.isArray(at) && at.length && seek;
      let shots = timed ? wanted.map(() => null) : wanted.map(measure), seen = timed ? otherActors.map(() => null) : otherActors.map(measure);
      if (timed) {
        for (const time of at) { seek(time); shots = shots.map((m, n) => merge(m, measure(wanted[n]))); seen = seen.map((m, n) => mergeOther(m, measure(otherActors[n]))); }
        seek(at[0]);
      }
      shots = shots.filter(Boolean);
      if (!shots.length) throw new Error('[character] set.frameOn: the subjects are not visible');
      const tall = H > W * 1.2, PORTRAIT = { close: 0.38, medium: 0.62, full: roomy ? 0.66 : 0.8 };
      const fill = share || (size === 'close' && mixedClose && !tall ? 0.86 : tall && shots.some((m) => m.person) ? PORTRAIT[size] : FILL[shots.some((m) => m.person) ? 'person' : 'pet'][size]) || 0.5;
      const k = lens * zoom;
      const solve = (region, share = fill, wide = null) => {
        const across = wide || (H > W * 1.2 ? 0.9 : 0.75);
        const distance = Math.max(250, k * Math.max((region.y1 - region.y0) / (share * H), (region.x1 - region.x0) / (across * W)));
        const middle = H > W * 1.2 ? 0.55 : 0.5;
        return { x: (region.x0 + region.x1) / 2, y: (region.y0 + region.y1) / 2 - (0.57 - middle) * H * distance / k, distance };
      };
      const zMean = shots.reduce((sum, m) => sum + m.z, 0) / shots.length;
      const deeper = (m) => { const r = regionOf(m), nearer = Math.max(0, m.z - zMean); return nearer > 40 ? { ...r, y0: r.y0 - nearer * 0.35 } : r; };
      let region = shots.map(deeper).reduce((a, b) => ({ x0: Math.min(a.x0, b.x0), x1: Math.max(a.x1, b.x1), y0: Math.min(a.y0, b.y0), y1: Math.max(a.y1, b.y1) }));
      let reach = null;
      if (Array.isArray(hands) && hands.length && seek) {
        const people = wanted.filter((actor) => actor.rig && typeof actor.rig.seatY === 'function' && actor.rig.el);
        for (const time of hands) {
          seek(time);
          for (const actor of people) {
            const host = actor.host, hidden = host.style.display === 'none';
            if (!host.contains(actor.rig.svg)) continue;
            if (hidden) host.style.display = '';
            const at = set.project(actor.where, actor.spot.y, actor.spot.z), box = view.getBoundingClientRect();
            if (!at.scale) { if (hidden) host.style.display = 'none'; continue; }
            const sx = W / box.width, sy = H / box.height, toX = (px) => actor.where + ((px - box.left) * sx - at.x) / at.scale, toY = (py) => actor.spot.y + (at.y - (py - box.top) * sy) / at.scale;
            for (const key of ['coTayL', 'coTayR']) {
              const el = actor.rig.el[key];
              if (!el) continue;
              const r = drawnRect(el);
              if (!r.width) continue;
              const x0 = toX(r.left), x1 = toX(r.right), top = toY(r.top), pad = (x1 - x0) * 0.15;
              if (toY(r.bottom) < region.y0) continue;                                       // dưới đáy khung (tay buông dưới hông)
              reach = { ...(reach || region), x0: Math.min((reach || region).x0, x0 - pad), x1: Math.max((reach || region).x1, x1 + pad), y1: Math.max((reach || region).y1, top + pad) };
            }
            if (hidden) host.style.display = 'none';
          }
        }
        if (timed) seek(at[0]);
      }
      let cam = solve(region);
      if (reach && (reach.x0 < region.x0 || reach.x1 > region.x1 || reach.y1 > region.y1)) {
        const loose = solve(reach, 0.92, 0.94), middle = H > W * 1.2 ? 0.55 : 0.5;
        const distance = Math.max(cam.distance, Math.min(loose.distance, limit)), half = (W / 2) * distance / k * 0.97;
        const x = Math.min(Math.max((reach.x0 + reach.x1) / 2, region.x1 - half), region.x0 + half);
        const fits = distance >= loose.distance;
        cam = { x: region.x1 - region.x0 <= 2 * half ? x : (region.x0 + region.x1) / 2, y: (reach.y0 + reach.y1) / 2 - (0.57 - middle) * H * distance / k, distance };
        cam.y = Math.max(cam.y, region.y1 - 0.55 * H * distance / k);
        if (fits) region = reach;
      }
      if (lighting && size !== 'close') for (const lamp of lighting.lamps) {
        const reach = size === 'full' ? 900 : 500;
        if ((lamp.level < 0.5 && !lamps) || (lamp.kind === 'screen' && !(lamps && lighting.mood.name !== 'day')) || lamp.x < region.x0 - reach || lamp.x > region.x1 + reach) continue;      // `lamps`: lượt bật / tắt đèn — lấy cả đèn đang tắt
        const wider = { x0: Math.min(region.x0, lamp.x - 40), x1: Math.max(region.x1, lamp.x + 40), y0: region.y0, y1: Math.max(region.y1, lamp.y + 50) }, test = solve(wider);
        if (test.distance <= cam.distance * (size === 'full' ? 1.6 : 1.3) && test.distance <= limit) { region = wider; cam = test; }
      }
      let stillCut = 0;                                                                   // đồ đạc quan trọng còn lẹm mép (`direct`, đợt 31)
      {
        const zMeanProps = shots.reduce((sum, m) => sum + m.z, 0) / shots.length;
        const spans = props.filter((prop) => prop.spec).map((prop) => ({ a: prop.spec.x, b: prop.spec.x + prop.spec.width, z: prop.spec.z - prop.spec.depth / 2, near: prop.spec.z, far: prop.spec.z - prop.spec.depth, name: prop.name }))
          .concat(actors.filter((actor) => !actor.rig && !actor.lamp && actor.content && actor.width).map((actor) => {
            const left = actor.where - actor.width / 2; return { a: left + actor.content[0] * actor.width, b: left + actor.content[2] * actor.width, z: actor.spot.z, near: actor.spot.z, far: actor.spot.z, kind: propKind(actor) };
          }));
        for (const span of spans) {
          const front = span.z > zMeanProps + 150;
          const half = (W / 2) * cam.distance / k, plane = (x) => cam.x + (x - cam.x) * cam.distance / (cam.distance + (zMeanProps - span.z));
          const a = plane(span.a), b = plane(span.b);
          if (b - a > 2 * half) continue;                                   // rộng hơn cả khung: không lấy trọn được
          const shown = (Math.min(b, cam.x + half) - Math.max(a, cam.x - half)) / (b - a);
          const clear = a >= cam.x - half * 0.97 && b <= cam.x + half * 0.97;
          if (front ? shown <= 0.01 || shown >= 0.35 : shown <= 0.02 || clear) continue;
          const margin = half * 0.04, left = (a + b) / 2 < cam.x;
          const fits = (x) => region.x0 >= x - half && region.x1 <= x + half && Math.abs(x - cam.x) <= half * (H > W * 1.2 ? 0.7 : 0.35);      // khung dọc hẹp: dời xa hơn
          const out = left ? b + half + margin : a - half - margin, into = left ? a + half - margin : b - half + margin;
          if (fits(out)) cam = { ...cam, x: out }; else if (!front && fits(into)) cam = { ...cam, x: into };
          else if (!front && size === 'full') {
            const wider = { ...region, x0: Math.min(region.x0, a - margin), x1: Math.max(region.x1, b + margin) }, test = solve(wider);
            if (test.distance <= cam.distance * (H > W * 1.2 ? 1.6 : 1.35)) { region = wider; cam = test; }      // khung dọc hẹp: lùi xa hơn (đợt 25: TV cắt đôi lúc mất điện)
          }
        }
        if (size === 'full') {
          const start = cam.distance, still = () => {
            const half = (W / 2) * cam.distance / k, plane = (x, z) => cam.x + (x - cam.x) * cam.distance / (cam.distance + (zMeanProps - z));
            return spans.filter((span) => span.z <= zMeanProps + 150).map((span) => ({ a: plane(span.a, span.z), b: plane(span.b, span.z) }))
              .filter(({ a, b }) => b - a <= 2 * half && (Math.min(b, cam.x + half) - Math.max(a, cam.x - half)) / (b - a) > 0.02 && !(a >= cam.x - half * 0.97 && b <= cam.x + half * 0.97));
          };
          for (let pass = 0; pass < 4; pass++) {
            const cut = still();
            if (!cut.length) break;
            const margin = (W / 2) * cam.distance / k * 0.04;
            const wider = { ...region, x0: Math.min(region.x0, ...cut.map((c) => c.a - margin)), x1: Math.max(region.x1, ...cut.map((c) => c.b + margin)) }, test = solve(wider);
            if (test.distance > start * (H > W * 1.2 ? 1.6 : 1.35)) break;
            region = wider; cam = test;
          }
        }
        if (size !== 'close' || mixedClose) {
          const portrait = H > W * 1.2, c0 = (0.57 - (portrait ? 0.55 : 0.5)) * H / k, base = cam;
          const backed = spans.filter((span) => span.z <= zMeanProps + 150).map((span) => ({ ...span, weight: limit === Infinity || importantProp(span) ? 1 : 0.25 }));
          let vital = 0;
          const badness = (c) => {
            const half = (W / 2) * c.distance / k;
            let bad = 0;
            vital = 0;
            for (const span of backed) {
              const xs = [span.near, span.far].flatMap((z) => { const f = c.distance / Math.max(50, c.distance + (zMeanProps - z)); return [c.x + (span.a - c.x) * f, c.x + (span.b - c.x) * f]; });
              const a = Math.min(...xs), b = Math.max(...xs);
              if (b - a > 2 * half) continue;
              const shown = (Math.min(b, c.x + half * 1.03) - Math.max(a, c.x - half * 1.03)) / (b - a);
              if (shown <= 0 || (a >= c.x - half * 0.95 && b <= c.x + half * 0.95)) continue;
              const cost = shown >= 0.97 ? 0.1 : 0.3 + Math.min(shown, 1 - shown);
              bad += cost * span.weight;
              if (span.weight === 1) vital += cost;
            }
            return bad;
          };
          let best = { cam: base, bad: badness(base), cost: 0, vital };
          if (best.bad > 0) {
            const top = Math.min(size === 'full' ? (portrait ? 1.6 : 1.35) : (portrait ? 1.6 : 1.45), limit / base.distance);
            for (let factor = 1; factor <= top + 1e-6 && best.bad > 0; factor += 0.05) {
              const distance = Math.max(base.distance, base.distance * factor), half = (W / 2) * distance / k;
              const shift = size === 'full' ? Infinity : half * (portrait ? 0.7 : 0.35);
              const lo = Math.max(region.x1 - half, base.x - shift), hi = Math.min(region.x0 + half, base.x + shift);
              if (lo > hi) continue;
              for (let n = 0; n <= 24; n++) {
                const c = { ...base, x: lo + (hi - lo) * n / 24, y: base.y - c0 * (distance - base.distance), distance };
                const bad = badness(c), cost = (factor - 1) + Math.abs(c.x - base.x) / (W * distance / k);
                if (bad < best.bad - 1e-6 || (Math.abs(bad - best.bad) < 1e-6 && cost < best.cost)) best = { cam: c, bad, cost, vital };
              }
            }
            cam = best.cam;
          }
          stillCut = best.vital;
        }
      }
      const others = seen.filter(Boolean)
        .map((m) => (size === 'close' && m.person && m.head ? { ...m, ...m.head } : m));
      const zSubject = shots.reduce((sum, m) => sum + m.z, 0) / shots.length;
      const depthF = (m) => cam.distance / Math.max(50, cam.distance + (zSubject - m.z));
      const inPlane = (m) => { const f = depthF(m); return { ...m, raw: m, x0: cam.x + (m.x0 - cam.x) * f, x1: cam.x + (m.x1 - cam.x) * f, top: cam.y + (m.top - cam.y) * f, base: cam.y + (m.base - cam.y) * f }; };
      const inHeight = (m) => { const span = H * cam.distance / k; return m.top > cam.y - 0.43 * span && m.base < cam.y + 0.57 * span; };
      const outside = (m, half, margin, leftOf) => { const raw = m.raw || m, f = depthF(raw); return leftOf ? raw.x1 + (half + margin) / f : raw.x0 - (half + margin) / f; };
      for (let pass = 0; pass < 3; pass++) {
        const half = (W / 2) * cam.distance / k;
        const edge = half * 0.06;
        const cut = others.map(inPlane).filter(inHeight).find((m) => { const seen = Math.max(0, Math.min(m.x1, cam.x + half + edge) - Math.max(m.x0, cam.x - half - edge)); return seen > 0 && seen < (m.x1 - m.x0) * 0.98; });
        if (!cut) break;
        const margin = half * 0.06;                                                       // tóc, tay đung đưa: chừa một khoảng
        const x = outside(cut, half, margin, (cut.x0 + cut.x1) / 2 < cam.x);
        if (region.x0 >= x - half && region.x1 <= x + half) cam = { ...cam, x };
        else if (size === 'close' && cut.person) {
          const rig = (cut.raw || cut).rig;
          if (rig && !list.includes(rig)) { try { return set.frameOn([...list, rig], 'medium', { avoid, lens, zoom, at, seek, lamps, tight, limit }); } catch (error) { /* giữ cách cũ */ } }
          region = { x0: Math.min(region.x0, cut.x0), x1: Math.max(region.x1, cut.x1), y0: region.y0, y1: Math.max(region.y1, cut.top) }; cam = solve(region);
        }
        else if (tight && cut.person) {
          const wider = { x0: Math.min(region.x0, cut.x0), x1: Math.max(region.x1, cut.x1), y0: region.y0, y1: Math.max(region.y1, cut.top) }, test = solve(wider);
          if (test.distance > cam.distance * 1.3) break;
          region = wider; cam = test;
        }
        else if (size === 'close' || tight) break;                                       // `tight`: giữ cỡ cảnh, người khác lẹm mép
        else { region = { x0: Math.min(region.x0, cut.x0), x1: Math.max(region.x1, cut.x1), y0: Math.min(region.y0, cut.base), y1: Math.max(region.y1, cut.top) }; cam = solve(region); }
      }
      {
        const half = (W / 2) * cam.distance / k, above = 0.57 * H * cam.distance / k, below = 0.43 * H * cam.distance / k;
        for (const m of others.map(inPlane)) {
          if (Math.min(m.x1, cam.x + half) <= Math.max(m.x0, cam.x - half)) continue;                 // ngoài khung theo chiều ngang
          const bottom = cam.y - below, slack = (above + below) * 0.05;
          if (m.top > bottom - slack && m.top < region.y0 && m.base < bottom) {
            const lift = m.top - bottom + slack;
            if (region.y1 <= cam.y + above + lift - (above + below) * 0.02) { cam = { ...cam, y: cam.y + lift }; continue; }
            const margin = half * 0.06, x = outside(m, half, margin, (m.x0 + m.x1) / 2 < cam.x);
            if (region.x0 >= x - half && region.x1 <= x + half) { cam = { ...cam, x }; continue; }
            const pad = (region.y1 - region.y0) * 0.04, frame = region.y1 + pad - (m.top + slack);
            if (frame >= (region.y1 - region.y0) * 1.05) {
              const distance = frame * k / H, top = region.y1 + pad;
              cam = { ...cam, distance, y: top - 0.57 * H * distance / k };
            }
          }
          {
            const bottom = cam.y - below, shown = (m.top - bottom) / ((m.top - m.base) || 1);
            if (!m.person && m.base < bottom && shown > 0.05 && shown < 0.95) {
              const pad = (m.top - m.base) * 0.08;
              const wider = { x0: Math.min(region.x0, m.x0), x1: Math.max(region.x1, m.x1), y0: Math.min(region.y0, m.base - pad), y1: region.y1 }, test = solve(wider, Math.max(fill, 0.8));
              const noted = (how) => set.ruleLog.push({ rule: 'petBottom', how, size, shown: +shown.toFixed(3) });
              if (test.distance <= cam.distance * 1.8 && test.distance <= limit) { region = wider; cam = test; noted('widen'); continue; }
              const margin = half * 0.06, x = outside(m, half, margin, (m.x0 + m.x1) / 2 < cam.x);
              if (region.x0 >= x - half && region.x1 <= x + half) { cam = { ...cam, x }; noted('shift'); continue; }
            }
          }
          const ceiling = cam.y + above;
          if (m.person && m.top > ceiling && m.base < ceiling - (above + below) * 0.02 && m.base > region.y0 - (above + below) * 0.5) {
            const margin = half * 0.06, x = outside(m, half, margin, (m.x0 + m.x1) / 2 < cam.x);
            if (region.x0 >= x - half && region.x1 <= x + half) cam = { ...cam, x };
            else {
              const wider = { ...region, y1: Math.max(region.y1, m.top + (m.top - m.base) * 0.12) }, test = solve(wider, Math.max(fill, 0.8));      // chừa 12 %: đổi độ sâu chỉ gần đúng
              if (test.distance <= cam.distance * 2.5 && size === 'close' && m.rig && !list.includes(m.rig)) {
                try { return set.frameOn([...list, m.rig], 'medium', { avoid, lens, zoom, at, seek, lamps, tight, limit }); } catch (error) { /* giữ cách cũ */ }
              }
              if (test.distance <= cam.distance * 2.5) { region = wider; cam = { ...test, x: cam.x }; }
            }
          }
        }
      }
      if (size !== 'close') for (const m of shots) {
        if (!m.person) continue;
        const span = (H * cam.distance) / k, h = m.top - m.base, bottom = cam.y - 0.43 * span, rel = (bottom - m.base) / (h || 1);
        if (rel <= 0 || rel >= 0.2) continue;
        const down = bottom - m.base + 0.03 * span;
        if (region.y1 <= cam.y - down + 0.57 * span - 0.02 * span) cam = { ...cam, y: cam.y - down };
        else {
          const raised = cam.y + (0.3 - rel) * h, newBottom = raised - 0.43 * span;
          if (!shots.some((pet) => !pet.person && pet.base < newBottom)) cam = { ...cam, y: raised };
        }
        break;
      }
      const z = shots.reduce((sum, m) => sum + m.z, 0) / shots.length;
      const span = (H * cam.distance) / k, half = (W / 2) * cam.distance / k;
      const whole = shots.filter((m) => !m.person).every((m) => m.base >= cam.y - 0.43 * span - span * 0.01 && m.top <= cam.y + 0.57 * span && m.x0 >= cam.x - half && m.x1 <= cam.x + half);
      set.lastFrame = { region, cam, others, shots, stillCut, whole };                                    // để soát: số đo của lần gọi gần nhất
      return { x: +cam.x.toFixed(1), y: +cam.y.toFixed(1), z: +z.toFixed(1), distance: +cam.distance.toFixed(1), lens, zoom };
    },
    shotLog: [],
    depthLog: [],                                                                          // các lần dời chiều sâu (`depth`, đợt 33)
    ruleLog: [],                                                                           // luật khung hình đã chạy (đợt 32: con vật ở mép dưới)
    direct(tl, beats, { minShot = 2.5, pan = 1.2 } = {}) {
      const cuts = [], same = (a, b) => a.length === b.length && a.every((rig) => b.includes(rig));
      const edgeCut = (v) => {
        const kept = { ...camera };
        trial = { ...v }; set.update();
        const cut = set.propFraming().filter((p) => !p.minor && !p.front);
        trial = null; Object.assign(camera, kept); set.update();
        return cut;
      };
      const tallView = view.clientHeight > view.clientWidth * 1.2;
      const nameOfRig = (rig) => { const actor = actors.find((item) => item.rig === rig); return actor ? actor.host.id || actor.host.dataset.name || '' : ''; };
      const nudge = (v, subjects) => {
        const cut = edgeCut(v);
        if (!cut.length) return v;
        const names = subjects.map(nameOfRig), toward = cut[0].edge === 'right' ? 1 : -1;
        for (const sign of [toward, -toward]) for (const grow of [1, 1.04, 1.08, 1.12, 1.2, 1.3, 1.45]) for (const d of [0, 8, 16, 24, 32, 48, 64, 80]) {
          if (grow === 1 && !d) continue;
          const test = { ...v, x: +(v.x + sign * d).toFixed(1), distance: +(v.distance * grow).toFixed(1) }, kept = { ...camera };
          trial = { ...test }; set.update();
          const props = set.propFraming().filter((p) => !p.minor && !p.front), people = set.framing().filter((c) => names.includes(c.name));
          trial = null; Object.assign(camera, kept); set.update();
          if (props.length < cut.length && !people.length) { set.ruleLog.push({ rule: 'nudge', from: cut.map((p) => `${p.name} ${Math.round(p.shown * 100)} %`), by: sign * d, grow }); return test; }
        }
        return v;
      };
      const handsInside = (v, subjects, times) => {
        const kept = { ...camera }, W = view.clientWidth, H = view.clientHeight, box = view.getBoundingClientRect();
        let inside = true;
        trial = { ...v };
        for (const time of times) {
          tl.seek(time, false); set.update();
          for (const rig of subjects) {
            if (typeof rig.seatY !== 'function' || !rig.el) continue;
            for (const key of ['coTayL', 'coTayR']) {
              const el = rig.el[key], r = el && drawnRect(el);
              if (!r || !r.width) continue;
              const x0 = (r.left - box.left) * W / box.width, x1 = (r.right - box.left) * W / box.width, y0 = (r.top - box.top) * H / box.height;
              if (y0 >= H) continue;
              const room = 0.06 * (x1 - x0);
              if (x0 < room || x1 > W - room || y0 < room) inside = false;
            }
          }
        }
        trial = null; Object.assign(camera, kept); set.update();
        return inside;
      };
      let shot = null;
      for (const [index, beat] of beats.entries()) {
        if (beat.fixed) { shot = { fixed: true, at: beat.time }; continue; }
        if (shot && shot.insert && shot.until && beat.time < shot.until - 0.05 && beat.subjects.every((rig) => shot.subjects.includes(rig))) continue;
        const gesture = beat.size !== 'full' && Array.isArray(beat.hands) && beat.hands.length ? beat.hands : null;
        if (shot && !shot.fixed && shot.size === beat.size && same(shot.subjects, beat.subjects) && (!gesture || !shot.values || handsInside(shot.values, beat.subjects, gesture))) continue;
        let at = beat.time;
        const hold = beat.speech || beat.move || (shot && shot.insert) ? Math.min(minShot, 1.0) : minShot;
        if (shot && at - shot.at < hold) at = shot.at + hold;
        const next = beats.slice(index + 1).find((later) => later.fixed);
        if (at > beat.end - 0.8 || (next && at > next.time - 0.8)) continue;              // không kịp: giữ góc đang có
        let values;
        const times = beat.mid ? [(at + beat.end) / 2] : [at, (at + beat.end) / 2, Math.max(at, beat.end - 0.05)];
        try { values = set.frameOn(beat.subjects, beat.size, { lamps: !!beat.lamp, tight: !!beat.mid, at: times, seek: (time) => { tl.seek(time, false); set.update(); }, hands: gesture }); } catch (error) { continue; }      // chủ thể đang không thấy (được bế…)
        if (beat.size === 'full' && tallView && beat.subjects.some((rig) => typeof rig.seatY === 'function')) {
          const cut = edgeCut(values);
          if (cut.length) {
            let roomy = null;
            try { roomy = set.frameOn(beat.subjects, 'full', { lamps: !!beat.lamp, tight: !!beat.mid, at: times, seek: (time) => { tl.seek(time, false); set.update(); }, roomy: true }); } catch (error) { roomy = null; }
            const after = roomy ? edgeCut(roomy) : null, used = !!(after && after.length < cut.length);
            set.ruleLog.push({ rule: 'roomyFull', t: +at.toFixed(2), cut: cut.map((p) => `${p.name} ${Math.round(p.shown * 100)} %`), roomy: after ? after.map((p) => `${p.name} ${Math.round(p.shown * 100)} %`) : null, used });
            if (used) values = roomy;
          }
        }
        let size = beat.size, reaction = null;
        if (beat.size === 'medium') {
          const seek = (time) => { tl.seek(time, false); set.update(); };
          let full = null, how = 'medium';
          const tries = {};                                                                  // các lần dựng lại (để soát: vì sao giữ góc toàn)
          const ratio = values.distance;
          const cap = gesture ? 0.83 : 0.8;
          try { full = set.frameOn(beat.subjects, 'full', { lamps: !!beat.lamp, at: times, seek }); } catch (error) { full = null; }
          if (full && values.distance >= MEDIUM_WIDE * full.distance) {
            let loose = null;
            try { loose = set.frameOn(beat.subjects, 'medium', { lamps: !!beat.lamp, tight: !!beat.mid, at: times, seek, limit: full.distance * cap, hands: gesture }); } catch (error) { loose = null; }
            const usable = (v, sliver = false) => {
              if (!v) return false;
              const frame = set.lastFrame, cut = edgeCut(v).filter((p) => !(sliver && p.shown < 0.35)), ok = v.distance < MEDIUM_WIDE * full.distance && !cut.length && frame.whole;
              return { ok, ratio: +(v.distance / full.distance).toFixed(3), cut: cut.map((p) => `${p.name} ${Math.round(p.shown * 100)} %`), whole: frame.whole };
            };
            const judged = (name, v) => {
              if (!v) return null;
              const w = nudge(v, beat.subjects), r = usable(w, name === 'core');
              tries[name] = { ratio: r.ratio, cut: r.cut, whole: r.whole, ...(w !== v ? { nudged: true } : {}) };
              return r.ok ? w : null;
            };
            let got = null;
            if ((got = judged('loose', loose))) { values = got; how = 'loose'; }
            else {
              let moment = null;
              try { moment = set.frameOn(beat.subjects, 'medium', { lamps: !!beat.lamp, tight: true, at: [(at + beat.end) / 2], seek, limit: full.distance * cap, hands: gesture }); } catch (error) { moment = null; }
              if ((got = judged('moment', moment))) { values = got; how = 'moment'; }
              else if (tallView && (got = judged('core', (() => { try { return set.frameOn(beat.subjects, 'medium', { lamps: !!beat.lamp, tight: !!beat.mid, at: times, seek, limit: full.distance * cap, core: true, hands: gesture }); } catch (error) { return null; } })()))) {
                values = got; how = 'core';
                const roomier = { ...got, distance: +Math.max(got.distance, full.distance * 0.75).toFixed(1) };
                if (roomier.distance > got.distance) { const r = usable(roomier, true); if (r && r.ok) { values = roomier; tries.core.widened = r.ratio; } }
              }
              else {
                let single = null;
                const actor = beat.subjects[0], person = actor && typeof actor.seatY === 'function';
                if (person && beat.subjects.length > 1) {
                  try { single = set.frameOn([actor], 'full', { lamps: !!beat.lamp, tight: true, at: [(at + beat.end) / 2], seek, limit: full.distance * 0.8 }); } catch (error) { single = null; }
                }
                if ((got = judged('single', single))) {
                  values = got; how = 'single';
                  const others = beat.subjects.filter((rig) => rig !== actor), cutAt = Math.max(at + 1.2, (at + beat.end) / 2);
                  if (others.length && cutAt <= beat.end - 1.2 && !(next && cutAt > next.time - 0.8)) {
                    const after = beats[index + 1], through = after && !after.fixed && after.subjects.length && after.subjects.every((rig) => others.includes(rig)) && !(next && after.time >= next.time) ? after : null;
                    const when = [(cutAt + beat.end) / 2].concat(through ? [(through.time + through.end) / 2] : []);
                    let pet = null;
                    try { pet = set.frameOn(others, 'medium', { lamps: !!beat.lamp, tight: true, at: when, seek }); } catch (error) { pet = null; }
                    if (pet) { seek(when[when.length - 1]); reaction = { values: nudge(pet, others), at: cutAt, subjects: others, until: through ? through.end : beat.end }; }
                  }
                }
                else { values = full; size = 'full'; how = 'full'; }      // (4) vẫn không được: giữ góc toàn
              }
            }
          }
          if (gesture && tallView && full && !handsInside(values, beat.subjects, gesture)) {
            let wide = null;
            try { wide = set.frameOn(beat.subjects, 'full', { lamps: !!beat.lamp, at: times, seek, hands: gesture }); } catch (error) { wide = null; }
            if (wide) {
              const w = nudge(wide, beat.subjects);
              if (handsInside(w, beat.subjects, gesture)) { values = w; size = 'full'; how = 'gesture'; reaction = null; }
            }
          }
          const nameOf = (rig) => { const actor = actors.find((item) => item.rig === rig); return actor ? actor.host.dataset.name || actor.host.id || '' : ''; };
          set.shotLog.push({ t: +at.toFixed(2), end: +beat.end.toFixed(2), size: beat.size, subjects: beat.subjects.map(nameOf), how,
                             first: full ? +(ratio / full.distance).toFixed(3) : null, ratio: full ? +(values.distance / full.distance).toFixed(3) : null, tries, ...(gesture ? { hands: handsInside(values, beat.subjects, gesture) } : {}),
                             ...(reaction ? { then: { t: +reaction.at.toFixed(2), until: +reaction.until.toFixed(2), subjects: reaction.subjects.map(nameOf) } } : {}) });
          if (size === 'full' && shot && !shot.fixed && shot.size === 'full' && same(shot.subjects, beat.subjects)) continue;
        }
        values = nudge(values, size === 'full' || !reaction ? beat.subjects : beat.subjects.slice(0, 1));
        const glide = shot && !shot.fixed && same(shot.subjects, beat.subjects);
        tl.add(glide ? set.move(values, pan, 'sine.inOut') : set.cut(values), at);
        if (!glide) cuts.push(at);
        if (beat.drift) tl.add(set.move({ distance: +(values.distance * 1.14).toFixed(1) }, Math.max(0.5, Math.min(beat.drift, beat.end - at)), 'sine.inOut'), at + 0.05);
        shot = { subjects: beat.subjects, size, at, values };
        if (reaction) { tl.add(set.cut(reaction.values), reaction.at); cuts.push(reaction.at); shot = { subjects: reaction.subjects, size: 'medium', at: reaction.at, insert: true, until: reaction.until, values: reaction.values }; }
      }
      tl.seek(0, false); set.update();
      return cuts;
    },
    spotProbe() {
      set.update();
      const box = view.getBoundingClientRect(), sx = view.clientWidth / (box.width || 1), sy = view.clientHeight / (box.height || 1);
      return [...view.querySelectorAll('[data-xray-spot]')].map((el) => { const r = el.getBoundingClientRect(); return { x: (r.left + r.width / 2 - box.left) * sx, y: (r.top + r.height / 2 - box.top) * sy }; });
    },
    actingProbe() {
      set.update();
      const box = view.getBoundingClientRect(), sx = view.clientWidth / (box.width || 1), sy = view.clientHeight / (box.height || 1);
      const rect = (r) => ({ x0: (r.left - box.left) * sx, y0: (r.top - box.top) * sy, x1: (r.right - box.left) * sx, y1: (r.bottom - box.top) * sy });
      const point = (element, x, y) => { const ctm = element && element.getScreenCTM && element.getScreenCTM(); if (!ctm) return null; const p = new DOMPoint(x, y).matrixTransform(ctm); return { x: (p.x - box.left) * sx, y: (p.y - box.top) * sy }; };
      const frameBox = (rig, b) => { const a = point(rig.svg, b.x, b.y), c = point(rig.svg, b.x + b.width, b.y + b.height); return a && c ? { x0: Math.min(a.x, c.x), y0: Math.min(a.y, c.y), x1: Math.max(a.x, c.x), y1: Math.max(a.y, c.y) } : null; };
      return actors.filter((actor) => actor.rig && actor.rig.svg && actor.host.style.display !== 'none' && (actor.host.contains(actor.rig.svg) || (actor.rig.svg.isConnected && view.contains(actor.rig.svg)))).map((actor) => {
        const rig = actor.rig, e = rig.el || {}, person = typeof rig.seatY === 'function', at = set.project(actor.where, actor.spot.y, actor.spot.z), carried = !actor.host.contains(rig.svg);
        const feet = ['banL', 'banR', 'banNgL', 'banNgR'].map((key) => e[key]).filter(Boolean).map((el) => el.getBoundingClientRect()).filter((r) => r.height > 0).map(rect);
        const hands = person ? ['L', 'R'].map((side) => e['coTay' + side] && { side, ...point(e['coTay' + side], 0, 10), box: rect(drawnRect(e['coTay' + side])) }).filter((h) => h && Number.isFinite(h.x)) : [];
        const sitting = person && rig.s && rig.s.seat > 0.5 && !(rig.s.kneel > 0.5);
        const under = sitting ? props.find((prop) => prop.spec && actor.where >= prop.span[0] && actor.where <= prop.span[1] && actor.spot.z >= prop.front - prop.spec.depth - 40 && actor.spot.z <= prop.front + 60) : null;
        const seatLine = sitting && typeof rig.seatY === 'function' ? point(rig.svg, 200, rig.seatY()) : null;
        const seat = seatLine ? { y: seatLine.y, top: under ? set.project(actor.where, under.top, Math.min(actor.spot.z, under.front)).y : null } : null;
        const face = typeof rig.shotBox === 'function' ? frameBox(rig, rig.shotBox('face')) : null;
        const body = typeof rig.shotBox === 'function' ? frameBox(rig, rig.shotBox('full')) : null;
        const legs = person ? ['L', 'R'].flatMap((side) => {
          const leg = e['chan' + side], shin = e['ong' + side];
          if (!leg || !shin) return [];
          const hip = point(leg, 0, 0), knee = point(shin, 0, 0), edge = point(shin, 12, 0);
          let length = 0;
          try { const b = rig.svg.querySelector('#' + rig.id + '-ongHinh' + side).getBBox(); length = b.y + b.height - 10; } catch (error) { length = 0; }
          const ankle = point(shin, 0, length);
          if (!hip || !knee || !ankle || !edge) return [];
          const r = Math.hypot(edge.x - knee.x, edge.y - knee.y);
          return [{ side, part: 'thigh', a: hip, b: knee, r }, { side, part: 'shin', a: knee, b: ankle, r }];
        }) : [];
        const parts = !person && e.dau ? Object.fromEntries([['head', e.dau], ['back', e.than]].filter(([, el]) => el).map(([key, el]) => [key, rect(drawnRect(el))])
          .filter(([, r]) => r.x1 > r.x0 && r.y1 > r.y0)) : null;
        return { name: actor.host.dataset.name || actor.host.id || '', person, carried, seated: !!(rig.s && rig.s.seat > 0.5 && !(rig.s.kneel > 0.5)), ground: at.y, feet: feet.length && !carried ? Math.max(...feet.map((r) => r.y1)) : null,
          tall: (actor.height || 0) * at.scale, hands, face, body, x: at.x, seat, keySide: actor.keySide || 0, light: actor.lightInfo || null,
          lean: person && rig.NGHI && typeof rig.s.than === 'number' ? +Math.abs(rig.s.than - (rig.NGHI.than || 0)).toFixed(1) : 0,
          paws: !person && !carried ? ['tnBan', 'txBan', 'snBan', 'sxBan'].map((key) => e[key]).filter(Boolean).map((el) => rect(drawnRect(el))).filter((r) => r.y1 > r.y0) : [],
          front: !person && !carried ? Object.fromEntries(['tnBan', 'txBan'].filter((key) => e[key]).map((key) => [key, rect(drawnRect(e[key]))])) : null,
          facing: rig.s ? +(rig.s.huong || 0).toFixed(3) : null,                       // người và con vật (đếm vòng đuổi đuôi)
          tongue: !person && e.luoi && e.luoi.getAttribute('d') ? rect(drawnRect(e.luoi)) : null,
          carrot: !person && e.carrot && e.carrot.style.display !== 'none' && e.carrotBody ? rect(drawnRect(e.carrotBody)) : null,
          toy: !person && e.toy && e.toy.style.display !== 'none' ? rect(drawnRect(e.toyBall)) : null, box: !person && e.boxF && e.boxF.style.display !== 'none' ? rect(drawnRect(e.boxF)) : null,
          eye: !person && e.matL ? rect(drawnRect(e.matL)) : null, nose: !person && e.nose ? rect(drawnRect(e.nose)) : null,
          gpaw: !person && e.gPaw && e.gPaw.style.display !== 'none' ? rect(drawnRect(e.gBan)) : null,
          headBox: person && e.dau ? rect(drawnRect(e.dau)) : null,                    // khung đầu người (mặt người bế — liếm mặt)
          gaze: person && rig.s && e.khuon ? (() => { const r = rect(drawnRect(e.khuon)); return { yaw: +Math.max(-1, Math.min(1, (rig.s.huong || 0) + (rig.s.headTurn || 0))).toFixed(3), pitch: +(rig.s.headPitch || 0).toFixed(3),
            tilt: +(rig.s.headTilt || 0).toFixed(2), x: (r.x0 + r.x1) / 2, y: (r.y0 + r.y1) / 2, h: r.y1 - r.y0, pitchDeg: (rig.constructor && rig.constructor.LOOK_PITCH_DEG) || 32 }; })() : null,
          readout: person && e.readout && e.readout.style.display !== 'none' ? rect(drawnRect(e.readout)) : null,          // thẻ số đo đang hiện (số cân, nhiệt độ)
          kneel: !!(person && rig.s && rig.s.kneel > 0.5),
          legs, parts, layer: +(actor.host.style.zIndex || 0), shoulders: person ? ['L', 'R'].map((side) => e['vai' + side] && { side, ...point(e['vai' + side], 0, 0) }).filter((p) => p && Number.isFinite(p.x)) : [],
          head: person && rig.s && rig.NGHI ? { tilt: +((rig.s.dau || 0) - (rig.NGHI.dau || 0)).toFixed(2), down: +((rig.s.dauY || 0) - (rig.NGHI.dauY || 0)).toFixed(2), pitch: +(rig.s.headPitch || 0).toFixed(3) } : null,
          gadgets: person ? ['L', 'R'].map((side) => { const el = e['gadget' + side]; if (!el || el.style.display === 'none') return null; const r = drawnRect(el);
            return r.width > 0 ? { side, kind: Math.round(rig.s['gadget' + side] || 0), box: rect(r) } : null; }).filter(Boolean)
            .concat([e.ring, e.ringFront].filter((el) => el && el.style.display !== 'none').map((el) => ({ side: 'ring', kind: 9, box: rect(drawnRect(el)) })))
            .concat([['sign', 28], ['flash', 29]].map(([key, kind]) => ({ el: rig.svg.querySelector('#' + rig.id + '-' + key), kind })).filter((g) => g.el && g.el.style.display !== 'none')
              .map((g) => { const line = g.el.querySelector('[data-sign-line]'), card = g.el.firstElementChild && g.kind === 28 ? g.el.firstElementChild : g.el;
                return { side: g.kind === 28 ? 'sign' : 'flash', kind: g.kind, box: rect(drawnRect(card)), ...(line ? { textH: line.getBoundingClientRect().height * sy } : {}) }; })) : [],
          items: person ? ['L', 'R'].map((side) => { const el = e['item' + side]; if (!el || !rig.holds || !rig.holds[side] || !(rig.s['item' + side] > 0.5)) return null;
            const r = drawnRect(el); return r.width > 0 ? { side, kind: el.querySelector('[data-clipboard]') ? 'clipboard' : 'item', box: rect(r) } : null; }).filter(Boolean) : [],
          worn: !person ? Object.fromEntries([['bandage', e.bang], ['cone', e.cone]].map(([key, el]) => { if (!el || el.style.display === 'none') return [key, null];
            const r = drawnRect(el); return [key, r.width > 0 ? rect(r) : null]; })) : null,
          gloves: person && rig.s ? ['L', 'R'].filter((side) => +(rig.s['glove' + side] || 0) >= 0.3) : [] };
      });
    },
    careProbe() {
      set.update();
      const box = view.getBoundingClientRect(), sx = view.clientWidth / (box.width || 1), sy = view.clientHeight / (box.height || 1);
      const centre = (el) => { const r = el && el.getBoundingClientRect(); return r && (r.width || r.height) ? { x: (r.left + r.width / 2 - box.left) * sx, y: (r.top + r.height / 2 - box.top) * sy, w: r.width * sx, h: r.height * sy } : null; };
      const out = {};
      for (const actor of actors) {
        const rig = actor.rig, e = rig && rig.el;
        if (!e || actor.host.style.display === 'none') continue;
        const name = actor.host.dataset.name || actor.host.id || '';
        if (typeof rig.seatY === 'function') {
          const eyes = ['L', 'R'].map((side) => { const eye = e['mat' + side], pupil = e['nguoi' + side];               // tròng mắt, con ngươi (rig-svg: `mat`, `nguoi`)
            const a = centre(eye), b = centre(pupil); return a && b ? { side, eye: a, pupil: b } : null; }).filter(Boolean);
          const gadgets = ['L', 'R'].map((side) => { const kind = Math.round(rig.s['gadget' + side] || 0), g = e['gadget' + side];
            const shown = kind && g ? [...g.children].find((child) => +child.getAttribute('data-gadget') === kind) : null; const c = shown && centre(shown);
            const r = shown && shown.getBoundingClientRect(); return c ? { side, kind, ...c, h: r.height * sy } : null; }).filter(Boolean);
          const head = centre(e.dau), mouthP = centre(e.mieng);
          out[name] = { person: true, eyes, gadgets, head, mouthP, turn: rig.s.huong || 0, tilt: (rig.s.dau || 0) - ((rig.NGHI && rig.NGHI.dau) || 0), drop: (rig.s.dauY || 0) - ((rig.NGHI && rig.NGHI.dauY) || 0), tall: (actor.height || 0) * set.project(actor.where, actor.spot.y, actor.spot.z).scale };
          if (typeof rig.pull40Probe === 'function') { const q = rig.pull40Probe(), pt = (p) => p && { x: (p.x - box.left) * sx, y: (p.y - box.top) * sy }; out[name].p40 = { from: pt(q.from), to: pt(q.to), hand: pt(q.hand), mouth: pt(q.mouth), rope: !!q.rope }; }
        } else {
          const f = e.dau && e.dau.getBoundingClientRect(), j = e.ham && e.ham.getBoundingClientRect(), l = e.moi && e.moi.getBoundingClientRect();
          out[name] = { person: false, mouth: Math.max(rig.s.mieng || 0, rig.s.gape || 0), lips: centre(e.moi), face: f ? f.height * sy : 0, faceW: f ? f.width * sx : 0, lipsW: l ? l.width * sx : 0, jaw: j ? j.height * sy : 0 };
          if (e.ham && typeof rig.skullHeight === 'function') { let h = 0; try { h = e.ham.getBBox().height; } catch (err) { h = 0; } out[name].jawRatio = h / rig.skullHeight(); }
          if (typeof rig.pet40Probe === 'function') { const q = rig.pet40Probe(); out[name].p40 = { s: q.s, toy: centre(q.toy), floor: centre(q.floor), howl: centre(q.howl), dirt: q.dirt.map(centre).filter(Boolean), end: q.end && { x: (q.end.x - box.left) * sx, y: (q.end.y - box.top) * sy } }; }
        }
      }
      for (const actor of actors) {
        const rig = actor.rig, name = actor.host.dataset.name || actor.host.id || '';
        if (!rig || !rig.el || actor.host.style.display === 'none' || typeof rig.care38Probe !== 'function' || !out[name]) continue;
        const one = (v) => (v && v.getBoundingClientRect ? (v.style && v.style.display === 'none' ? null : centre(v)) : v);
        out[name].c38 = Object.fromEntries(Object.entries(rig.care38Probe()).map(([key, v]) => [key, Array.isArray(v) ? v.map(one) : one(v)]));
      }
      for (const actor of actors) {
        const rig = actor.rig, name = actor.host.dataset.name || actor.host.id || '';
        if (!rig || !rig.el || actor.host.style.display === 'none' || typeof rig.desk39Probe !== 'function' || !out[name]) continue;
        out[name].d39 = Object.fromEntries(Object.entries(rig.desk39Probe()).map(([key, v]) => [key, v && v.getBoundingClientRect ? (v.style && v.style.display === 'none' ? null : centre(v)) : v]));
      }
      out['@pay39'] = { qr: [...view.querySelectorAll('[data-pay-qr]')].map(centre).filter(Boolean), reader: [...view.querySelectorAll('[data-pay-reader]')].map(centre).filter(Boolean) };
      for (const actor of actors) {
        const rig = actor.rig, name = actor.host.dataset.name || actor.host.id || '';
        if (!rig || !rig.el || actor.host.style.display === 'none' || typeof rig.gesture39Probe !== 'function' || !out[name]) continue;
        const one = (v) => (v && v.getBoundingClientRect ? centre(v) : v);
        out[name].g39 = Object.fromEntries(Object.entries(rig.gesture39Probe()).map(([key, v]) => [key, one(v)]));
      }
      out['@scales'] = [...view.querySelectorAll('svg[data-prop="scale"] text')].map((text) => text.textContent);
      out['@H'] = view.clientHeight;
      return out;
    },
    paws() {
      set.update();
      const box = view.getBoundingClientRect(), sy = view.clientHeight / (box.height || 1), out = {};
      for (const actor of actors) {
        const rig = actor.rig, e = rig && rig.el;
        if (!e || typeof rig.seatY === 'function' || !rig.svg.isConnected) continue;
        const feet = ['tnBan', 'txBan', 'snBan', 'sxBan'].map((key) => e[key]).filter(Boolean).map((el) => el.getBoundingClientRect()).filter((r) => r.height > 0);
        if (feet.length) out[actor.host.dataset.name || actor.host.id || ''] = (Math.max(...feet.map((r) => r.bottom)) - box.top) * sy;
      }
      return out;
    },
    propFraming() {
      set.update();
      const W = view.clientWidth, margin = W / 2 * 0.03, out = [];
      const near = Math.max(-Infinity, ...actors.filter((actor) => actor.rig && actor.host.style.display !== 'none').map((actor) => actor.spot.z)) + 150;
      const judge = (item) => {
        const { x0, x1 } = item;
        if (!(x1 > x0) || x1 - x0 > W) return;
        const shown = (Math.min(x1, W) - Math.max(x0, 0)) / (x1 - x0);
        if (shown <= 0.02 || (x0 >= margin && x1 <= W - margin)) return;
        out.push({ ...item, shown: +shown.toFixed(3), edge: (x0 + x1) / 2 < W / 2 ? 'left' : 'right', front: item.z > near, x0: Math.round(x0), x1: Math.round(x1) });
      };
      for (const prop of props) {
        if (!prop.spec) continue;
        const { x, z, width, depth, height, y } = prop.spec, xs = [];
        for (const px of [x, x + width]) for (const pz of [z, z - depth]) for (const py of [y, y + height]) { const at = set.project(px, py, pz); if (at.depth < camera.lens - 60) xs.push(at.x); }
        if (xs.length === 8) judge({ name: prop.name || 'box', kind: 'box', z, x0: Math.min(...xs), x1: Math.max(...xs), minor: !importantProp({ a: x, b: x + width, near: z, far: z - depth, name: prop.name }) });
      }
      for (const actor of actors) {
        if (actor.rig || actor.lamp || !actor.frame || actor.host.style.display === 'none') continue;
        const kind = propKind(actor);
        if (!FURNITURE.includes(kind)) continue;
        const [cx0, , cx1] = actor.content || [0, 0, 1, 1], f = actor.frame;
        const left = actor.where - (actor.width || 0) / 2;
        judge({ name: kind, kind, z: actor.spot.z, x0: f.left + cx0 * f.w, x1: f.left + cx1 * f.w,
                minor: !importantProp({ a: left + cx0 * (actor.width || 0), b: left + cx1 * (actor.width || 0), near: actor.spot.z, far: actor.spot.z, kind }) });
      }
      return out;
    },
    framing() {
      const W = view.clientWidth, H = view.clientHeight, cut = [];
      for (const actor of actors) {
        if (!actor.rig || !actor.frame || actor.host.style.display === 'none' || +(actor.host.style.opacity || 1) < 0.5) continue;
        const rig = actor.rig, parts = rig.el ? [rig.el.dau, rig.el.than].filter(Boolean) : [];
        if (!parts.length || !rig.svg || !actor.host.contains(rig.svg)) continue;          // đang được bế: nằm trong tay người khác
        const origin = view.getBoundingClientRect(), scale = origin.width / (W || 1) || 1;
        const rects = parts.map(drawnRect).filter((r) => r.width > 0);
        if (!rects.length) continue;
        const x0 = (Math.min(...rects.map((r) => r.left)) - origin.left) / scale, x1 = (Math.max(...rects.map((r) => r.right)) - origin.left) / scale;
        const y0 = (Math.min(...rects.map((r) => r.top)) - origin.top) / scale, y1 = (Math.max(...rects.map((r) => r.bottom)) - origin.top) / scale;
        const area = (x1 - x0) * (y1 - y0);
        if (area <= 0) continue;
        const inside = Math.max(0, Math.min(x1, W) - Math.max(x0, 0)) * Math.max(0, Math.min(y1, H) - Math.max(y0, 0));
        const over = { left: -x0, right: x1 - W, top: -y0, bottom: y1 - H };
        const edge = Object.keys(over).reduce((a, b) => (over[a] >= over[b] ? a : b));
        if (over[edge] > 0) cut.push({ name: actor.host.id || actor.host.dataset.name || '?', shown: +(inside / area).toFixed(3), edge, pet: typeof rig.seatY !== 'function' });
      }
      return cut;
    },
  };
  function propKind(actor) { return ((actor.host.querySelector && actor.host.querySelector('svg[data-prop]')) || { dataset: {} }).dataset.prop || ''; }
  function importantProp({ a, b, near, far, kind = '', name = '' }) {
    if (kind === 'tv' || name === 'tv') return true;
    return actors.some((actor) => actor.rig && actor.host.style.display !== 'none' && actor.where >= a - 30 && actor.where <= b + 30 && actor.spot.z >= far - 60 && actor.spot.z <= near + 60);
  }
  function drawnRect(element) {
    const covers = [...element.querySelectorAll('svg svg [data-shade], svg svg [data-bounce]')].map((el) => [el, el.style.display]);
    covers.forEach(([el]) => { el.style.display = 'none'; });
    const r = element.getBoundingClientRect();
    covers.forEach(([el, display]) => { el.style.display = display; });
    return r;
  }
  function stand(host, rig, { x, z, y, height, turn, ground, shadow: withShadow }) {
    if (host.parentNode !== view) view.appendChild(host);
    host.setAttribute('data-set3d', '');            // để `captions({ follow })` biết host này do máy quay 3D đặt, không theo bố cục
    Object.assign(host.style, { position: 'absolute', left: '0', top: '0', right: 'auto', bottom: 'auto', transformOrigin: '0 0' });
    if (height) { host.style.height = height + 'px'; host.style.width = 'auto'; }
    const spot = { x, y, z };
    let shadow = null;
    if (withShadow) {
      shadow = document.createElement('div');
      shadow.style.cssText = 'position:absolute;left:0;top:0;transform-origin:0 0;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.55),rgba(0,0,0,.26) 55%,rgba(0,0,0,0))';
    }
    actors.push({ rig, host, spot, ground, shadow, turn: turn && rig && rig.s && typeof rig.s.huong === 'number', blur: 0 });
    set.update();
    return spot;
  }
  function contentOf(host) {
    const svg = host.querySelector && host.querySelector('svg[data-prop]');
    const frame = svg && svg.viewBox && svg.viewBox.baseVal;
    if (!frame || !frame.width) return [0, 0, 1, 1];
    try {
      const box = svg.getBBox();
      if (!box.width) return [0, 0, 1, 1];
      return [(box.x - frame.x) / frame.width, (box.y - frame.y) / frame.height, (box.x + box.width - frame.x) / frame.width, (box.y + box.height - frame.y) / frame.height];
    } catch (error) { return [0, 0, 1, 1]; }
  }
  const blurAt = (depth) => (camera.blur > 0 ? Math.min(16, camera.blur * Math.abs(camera.lens - depth - camera.distance) / camera.distance) : 0);
  const soften = (item, element, filter, px) => {
    const rounded = Math.round(px * 10) / 10;
    if (rounded === item.blur && filter === item.applied) return;
    item.blur = rounded; item.applied = filter;
    element.style.filter = [filter, rounded ? `blur(${rounded}px)` : ''].filter(Boolean).join(' ');
  };
  function lipsOf(rig) {
    try {
      const b = rig.el.moi.getBBox();
      if (!b.width && !b.height) return null;
      let m = new DOMMatrix();
      for (let node = rig.el.moi; node && node !== rig.svg; node = node.parentNode) m = localMatrix(node).multiply(m);
      const p = new DOMPoint(b.x + b.width / 2, b.y + b.height / 2).matrixTransform(m);
      return { x: p.x, y: p.y };
    } catch (error) { return null; }
  }
  function groundOf(rig) {
    if (!rig) return 1;
    const frame = rig.svg && rig.svg.getBoundingClientRect();
    if (!frame || !frame.height) return null;
    const feet = ['banL', 'banR', 'banNgL', 'banNgR'].map((key) => rig.el && rig.el[key]).filter(Boolean)
      .map((element) => element.getBoundingClientRect()).filter((box) => box.height > 0);
    const size = rig.constructor && rig.constructor.KHUNG;
    if (feet.length) return clamp((Math.max(...feet.map((box) => box.bottom)) - frame.top) / frame.height - 2 / (size ? size.h : 470), 0.5, 1);
    const own = rig.el && rig.el.bong;
    if (own) { const box = own.getBoundingClientRect(); if (box.height) return clamp((box.top + box.height / 2 - frame.top) / frame.height, 0.5, 1); }
    return 1;
  }
  function mark(values, duration, ease) {
    const tween = gsap.to({}, { duration: Math.max(duration, 0.001), immediateRender: false, ease: 'none' });
    marks.push({ tween, values: { ...values }, duration, curve: gsap.parseEase(ease) || ((p) => p), order: marks.length });
    return tween;
  }
  set.look(initial);
  return set;
}
return { CAMERA_LIMITS, OVERVIEW, createSet };
})();
__m['runtime/combos.js'] = (function () {
const COMBOS = {
  "greetCustomer": {
    "params": [],
    "about": "welcome someone: wave, bow, then a hand on the chest — \"welcome, I am…\"",
    "steps": ["wave", "bow", "introduce"],
    "vi": ["chào khách", "đón khách", "chào đón"]
  },
  "fullCheckup": {
    "params": ["pet"],
    "about": "a whole check-up: stethoscope, ears, teeth (the pet opens its mouth), temperature, then read the chart and nod",
    "steps": [
      ["listen", "$pet"],
      ["examine", "$pet", "ears"],
      { "step": ["examine", "$pet", "teeth"], "with": { "$pet": [["openMouth", 2.2]] } },
      ["takeTemp", "$pet"],
      "readChart"
    ],
    "vi": ["khám tổng quát", "khám tổng thể", "khám toàn diện", "khám sức khoẻ", "khám sức khỏe"]
  },
  "vaccinationVisit": {
    "params": ["pet", "scale"],
    "about": "a vaccination: weigh the pet, inject (held syringe), put the syringe away, give a treat, thumbs up",
    "steps": [
      ["weigh", "$pet", "$scale"],
      ["inject", "$pet"],
      "hideItem",
      ["giveTreat", "$pet"],
      "thumbsUp"
    ],
    "vi": ["tiêm phòng", "tiêm ngừa", "chích ngừa", "tiêm vắc-xin", "tiêm vaccine"]
  },
  "goodNews": {
    "params": [],
    "about": "hearing good news: a relieved breath, thumbs up, a cheer",
    "steps": ["relief", "thumbsUp", "cheer"],
    "vi": ["tin vui", "báo tin vui", "mừng rỡ", "mừng quá"]
  },
  "badNews": {
    "params": [],
    "about": "giving or hearing bad news: worried hands, a sad face, a slow nod",
    "steps": ["worry", ["express", "sad", 1.4], "nod"],
    "vi": ["tin buồn", "báo tin buồn", "buồn bã"]
  },
  "waitingImpatient": {
    "params": [],
    "about": "waiting too long: check the watch, look around, fold the arms",
    "steps": ["checkWatch", "lookAround", ["crossArms", 1.6]],
    "vi": ["sốt ruột", "sốt ruột chờ", "chờ lâu", "đợi lâu", "nóng ruột"]
  },
  "dischargePet": {
    "params": ["pet", "owner"],
    "about": "send a pet home: pick it up, hand it to the owner, count off three instructions, wave goodbye",
    "steps": [
      ["carry", "$pet"],
      ["handOverPet", "$owner"],
      ["countFingers", 3],
      "wave"
    ],
    "vi": ["trả thú", "trả về", "giao thú", "xuất viện", "trả bé về"]
  },
  "groomingSession": {
    "params": ["pet"],
    "about": "a grooming session: trim the nails, put eye drops in, clean the ear, then a thumbs up (a final stroke leaves the pet half hidden behind the person when it stands on the exam table)",
    "steps": [
      ["clipNails", "$pet"],
      ["eyeDrops", "$pet"],
      ["cleanEars", "$pet"],
      "thumbsUp"
    ],
    "vi": ["chăm sóc tổng hợp", "spa thú cưng", "làm đẹp cho thú"]
  },
  "prepForExam": {
    "params": [],
    "about": "get ready to examine: wash the hands, put on gloves (they stay on afterwards)",
    "steps": [["washHands", 2], "putOnGloves"],
    "vi": ["chuẩn bị khám", "rửa tay đeo găng", "rửa tay mang găng"]
  },
  "assistedVaccination": {
    "params": ["pet", "nurse"],
    "about": "a vaccination with a helper: wash hands, gloves on, inject while the nurse holds the pet (restrain at the same time), gloves off, a treat",
    "steps": [
      ["washHands", 2],
      "putOnGloves",
      { "step": ["inject", "$pet"], "with": { "$nurse": [["restrain", "$pet"]] } },
      "takeOffGloves",
      ["giveTreat", "$pet"]
    ],
    "vi": ["tiêm có người giữ", "tiêm có phụ tá giữ", "tiêm có y tá giữ"]
  },
  "checkoutCounter": {
    "params": ["customer"],
    "about": "the cashier's side of paying: the customer scans the QR code while the cashier waits, change is handed back, the loyalty card is stamped, a wave",
    "steps": [
      { "step": ["idle", 2.6], "with": { "$customer": [["payByQR"]] } },
      ["giveChange", "$customer"],
      "stampCard",
      "wave"
    ],
    "vi": ["thanh toán tại quầy", "tính tiền tại quầy", "thu ngân tính tiền"]
  },
  "farewellOwner": {
    "params": ["owner"],
    "about": "see an owner off: hand over the medicine bag, a pat on the shoulder, a wave",
    "steps": [
      ["handOverBag", "$owner"],
      ["patShoulder", "$owner"],
      "wave"
    ],
    "vi": ["tiễn khách", "dặn dò ra về", "tiễn chủ về"]
  },
  "celebrateWithKid": {
    "params": ["kid"],
    "about": "celebrate with a child: a high five, a cheer, a thumbs up",
    "steps": [
      ["highFive", "$kid"],
      "cheer",
      "thumbsUp"
    ],
    "vi": ["ăn mừng cùng bé", "ăn mừng với bé", "mừng với bé"]
  },
  "happyDog": {
    "params": [],
    "about": "a happy dog: a play bow, a wag, then trots off with a toy and drops it",
    "steps": [["playBow", 1.2], "wagTail", ["carryToy", 120]],
    "vi": ["chó vui", "chó vui vẻ", "chó rủ chơi"]
  },
  "cozyCat": {
    "params": [],
    "about": "a relaxed cat: washes its face, settles into a loaf, slow-blinks",
    "steps": [["groomFace", 3], ["loaf", 2], ["slowBlink", 1]],
    "vi": ["mèo thư giãn", "mèo thảnh thơi", "mèo lim dim"]
  },
  "happyBunny": {
    "params": [],
    "about": "a happy rabbit: a binky leap, stands up to look around, twitches its nose",
    "steps": [["binky", 2], ["periscope", 1.6], ["noseTwitch", 1.6]],
    "vi": ["thỏ vui", "thỏ vui vẻ", "thỏ tung tăng"]
  }
};
const isPlaceholder = (value) => typeof value === 'string' && /^\$[A-Za-z_]\w*$/.test(value);
function fill(step, values) {
  const parts = Array.isArray(step) ? step : [step];
  const out = [];
  for (const part of parts) {
    if (isPlaceholder(part)) {
      const value = values[part.slice(1)];
      if (value === undefined || value === null) break;
      out.push(value);
    } else out.push(part);
  }
  return Array.isArray(step) ? out : out[0];
}
function bind(name, args) {
  const combo = COMBOS[name];
  const values = {};
  combo.params.forEach((param, n) => { values[param] = args[n]; });
  for (const raw of combo.steps) {
    const step = raw && !Array.isArray(raw) && typeof raw === 'object' ? raw.step : raw;
    if (Array.isArray(step) && isPlaceholder(step[1]) && (values[step[1].slice(1)] === undefined || values[step[1].slice(1)] === null)) {
      throw new Error(`[character] combo "${name}" needs ${combo.params.map((p) => `"${p}"`).join(', ')} — missing "${step[1].slice(1)}"`);
    }
  }
  return values;
}
const isCombo = (name) => typeof name === 'string' && Object.prototype.hasOwnProperty.call(COMBOS, name);
function expandCombo(name, args = []) {
  if (!isCombo(name)) throw new Error(`[character] no combo "${name}" (available: ${Object.keys(COMBOS).join(', ')})`);
  const values = bind(name, args);
  return COMBOS[name].steps.map((raw) => fill(raw && !Array.isArray(raw) && typeof raw === 'object' ? raw.step : raw, values));
}
function combo(rig, name, ...args) {
  if (!isCombo(name)) throw new Error(`[character] no combo "${name}" (available: ${Object.keys(COMBOS).join(', ')})`);
  const values = bind(name, args);
  return COMBOS[name].steps.map((raw) => {
    if (raw && !Array.isArray(raw) && typeof raw === 'object') {
      const together = [[rig, fill(raw.step, values)]];
      for (const [key, steps] of Object.entries(raw.with || {})) {
        const other = values[key.slice(1)];
        if (other) together.push([other, ...steps.map((step) => fill(step, values))]);
      }
      return together.length > 1 ? { together } : together[0];
    }
    return [rig, fill(raw, values)];
  });
}
return { COMBOS, isCombo, expandCombo, combo };
})();
__m['characters/receptionist.js'] = (function () {
const __default = {
  id: 'receptionist',
  base: 'nurse',
  define: (base, kit) => ({
    ...base,
    ...kit.outfits.coat,                       // long-sleeved top with lapels, used as a blazer
    name: 'Receptionist',
    restPose: { upperArmL: 17, upperArmR: 17, forearmL: -92, forearmR: -92, smile: 1, mouthOpen: 0.4, browL: 0.2, browR: 0.2 },
    colors: {
      ...base.colors,
      hair: '#2a2024', hairHighlight: '#55464c',
      top: '#2f4b7c', topShadow: '#223a63', lineStroke: '#16233d', innerShirt: '#f6f7f9',
      trousers: '#2f4b7c', shoes: '#22262e', accent: '#d6453d',
    },
    hair: (p, c) => `
              <g id="${p}-hair-front" fill="${c.hair}">
                <path d="M -53 31 Q -64 -34 -28 -61 Q 0 -75 28 -61 Q 64 -34 53 31 Q 45 36 40 27 Q 46 -8 31 -25 Q 12 -39 -4 -33 Q -29 -30 -40 -14 Q -45 6 -40 27 Q -45 36 -53 31 Z"/>
                <path d="M -28 -52 Q -4 -63 20 -54" stroke="${c.hairHighlight}" stroke-width="3.2" fill="none" stroke-linecap="round" opacity=".8"/>
                <path d="M -48 4 Q -50 -18 -38 -36" stroke="${c.hairHighlight}" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".6"/>
              </g>`,
    collar: (p, c) => `${kit.outfits.coat.collar(p, c)}
        <path d="M 0 -96.500 l -9.500 -4.500 v 9 z M 0 -96.500 l 9.500 -4.500 v 9 z" fill="${c.accent}" stroke="${c.lineStroke}" stroke-width="0.900" stroke-linejoin="round"/>
        <circle cx="0" cy="-96.500" r="2.300" fill="${c.accent}" stroke="${c.lineStroke}" stroke-width="0.900"/>`,
    accessories: (p, c) => `
      <g id="${p}-accessories">
        <path d="M 0 -67 V 40" stroke="${c.lineStroke}" stroke-width="1.200"/>
        ${[-44, -22].map((y) => `<circle cx="3.600" cy="${y}" r="2.200" fill="#e8c35a" stroke="${c.lineStroke}" stroke-width="0.800"/>`).join('')}
        <path d="M 9 -58 h 13 v 3 h -13 z" fill="${c.accent}"/>
        <path d="M 9 -55 h 13 v 11 h -13 z" fill="none" stroke="${c.lineStroke}" stroke-width="1.100" stroke-linejoin="round"/>
        ${kit.nameTag(-22.500, -58, c.accent, c.lineStroke)}
        ${['L', 'R'].map((side) => { const g = side === 'L' ? -1 : 1; return `
        <path d="M ${g * 10} 10 H ${g * 27.500}" stroke="${c.lineStroke}" stroke-width="1.200" stroke-linecap="round"/>`; }).join('')}
      </g>`,
    shoulderAccessories: () => '',
  }),
};
return { default: __default };
})();
__m['characters/barista.js'] = (function () {
const __default = {
  id: 'barista',
  base: 'nurse',
  define: (base, kit) => ({
    ...base,
    ...kit.outfits.tee,
    name: 'Barista',
    colors: {
      ...base.colors,
      hair: '#4a2f22', hairHighlight: '#7a5038',
      top: '#f2ede4', topShadow: '#d9d2c4', lineStroke: '#8d8474',
      trousers: '#3b3f4a', shoes: '#f4f4f2', skirt: '#5b7a4a', accent: '#c8643c',
    },
    skirt: { kind: 'apron', length: 0.9, flare: 2 },
    accessories: (p, c) => `
      <g id="${p}-accessories">${kit.parts.apronBib(c)}
      </g>`,
    heldItemR: (p, c) => kit.parts.cup(c),
    restPose: { ...base.restPose, handR: 'fist', upperArmR: 20, forearmR: -80, smile: 0.9 },
  }),
};
return { default: __default };
})();
__m['characters/granny.js'] = (function () {
const __default = {
  id: 'granny',
  base: 'nurse',
  define: (base, kit) => ({
    ...base,
    ...kit.outfits.shirt,
    name: 'Granny',
    stoop: 1,
    colors: {
      ...base.colors,
      hair: '#cfd3d8', hairHighlight: '#eef0f2', brows: '#a9adb3',
      top: '#b9a3c9', topShadow: '#9c86ad', lineStroke: '#6a557a',
      skirt: '#6d5a7d', trousers: base.colors.skin, shoes: '#f4f4f2', accent: '#d6457a',
    },
    skirt: { kind: 'skirt', length: 1.45, flare: 6 },
    faceExtras: (p, c) => kit.parts.wrinkles(c),
    restPose: { ...base.restPose, upperArmL: 8, upperArmR: 8, smile: 0.7 },
  }),
};
return { default: __default };
})();
__m['characters/grandpa.js'] = (function () {
const __default = {
  id: 'grandpa',
  base: 'surgeon',
  define: (base, kit) => ({
    ...base,
    ...kit.outfits.plainCoat,
    name: 'Grandpa',
    hat: () => '',
    backHair: 'low',
    stoop: 0.6,
    neckDrop: 14,
    restPose: { upperArmL: 10, upperArmR: 10, forearmL: -13, forearmR: -13, smile: 0.5 },
    colors: {
      ...base.colors,
      hair: '#f2f2ee', hairHighlight: '#ffffff', brows: '#d9d9d2',
      top: '#d9a521', topShadow: '#b5851a', lineStroke: '#7a5a10', innerShirt: '#fbfbf8',
      trousers: '#8a8f98', shoes: '#4a3a30', accent: '#5a4a3a',
    },
    hair: (p, c) => `
      <g id="${p}-hair-front" fill="${c.hair}" stroke="#b9bcc0" stroke-width="0.8">
        <path d="M -50 -22 Q -60 -12 -58 6 Q -57 18 -50 22 Q -46 6 -47 -8 Q -46 -18 -50 -22 Z"/>
        <path d="M 50 -22 Q 60 -12 58 6 Q 57 18 50 22 Q 46 6 47 -8 Q 46 -18 50 -22 Z"/>
      </g>`,
    faceExtras: (p, c) => `${kit.parts.wrinkles(c)}${kit.parts.roundGlasses(c, { r: 13 })}`,
    beard: (p, c) => kit.parts.moustache(c, { width: 21 }),
    accessories: (p, c) => `
      <g id="${p}-accessories">
        <path d="M 0 -62 V 40" stroke="${c.lineStroke}" stroke-width="1.2"/>
        ${[-48, -30, -12, 6, 24].map((y) => `<circle cx="4" cy="${y}" r="2.4" fill="#6b4a1e" stroke="${c.lineStroke}" stroke-width="0.8"/>`).join('')}
        ${[-24, -18, -12, -6, 0, 6, 12, 18, 24].map((x) => `<path d="M ${x} 33 V 40" stroke="${c.lineStroke}" stroke-width="0.9" opacity=".6"/>`).join('')}
        <path d="M -27 33 H 27" stroke="${c.lineStroke}" stroke-width="1" opacity=".7"/>
        <path d="M -24 4 H -9 V 18 H -24 Z M 9 4 H 24 V 18 H 9 Z" fill="none" stroke="${c.lineStroke}" stroke-width="1.1" stroke-linejoin="round"/>
      </g>`,
    shoulderAccessories: () => '',
  }),
};
return { default: __default };
})();
__m['characters/clerk.js'] = (function () {
const __default = {
  id: 'clerk',
  base: 'doctor',
  define: (base, kit) => ({
    ...base,
    ...kit.outfits.shirt,
    name: 'Office clerk',
    colors: {
      ...base.colors,
      top: '#dfe9f5', topShadow: '#c2d2e6', lineStroke: '#6f86a6', buttons: '#ffffff',
      trousers: '#39445a', shoes: '#22262e',
    },
    heldItemL: (p, c) => kit.parts.clipboard(c),
    restPose: { ...base.restPose, handL: 'fist', upperArmL: 14, forearmL: -70, upperArmR: 8, forearmR: -10 },
  }),
};
return { default: __default };
})();
__m['characters/girl.js'] = (function () {
const __default = {
  id: 'girl',
  base: 'nurse',
  define: (base, kit) => ({
    ...base,
    ...kit.outfits.dress,
    ...kit.bodies.child,
    name: 'Girl',
    hair: kit.hair.pigtails(),
    colors: {
      ...base.colors,
      hair: '#4a2f22', hairHighlight: '#7a5038',
      top: '#f2b53c', topShadow: '#d29722', lineStroke: '#8a6212',
      trousers: base.colors.skin, shoes: '#f4f4f2', accent: '#d6457a',
    },
    restPose: { ...base.restPose, smile: 1, mouthOpen: 0.3 },
  }),
};
return { default: __default };
})();
__m['characters/boy.js'] = (function () {
const __default = {
  id: 'boy',
  base: 'surgeon',
  define: (base, kit) => ({
    ...base,
    ...kit.outfits.hoodie,
    ...kit.bodies.child,
    name: 'Boy',
    hat: () => '',
    hair: kit.hair.spiky(),
    colors: {
      ...base.colors,
      hair: '#3a2a22', hairHighlight: '#6a5040',
      top: '#58a66a', topShadow: '#3f8452', lineStroke: '#2a5a38',
      trousers: '#39445a', shoes: '#f4f4f2',
    },
    restPose: { upperArmL: 9, upperArmR: 9, forearmL: -10, forearmR: -10, smile: 0.9, mouthOpen: 0.2 },
  }),
};
return { default: __default };
})();
__m['characters/manager.js'] = (function () {
const __default = {
  id: 'manager',
  base: 'doctor',
  define: (base, kit) => ({
    ...base,
    ...kit.outfits.suit,
    ...kit.bodies.tall,
    name: 'Manager',
    faceExtras: () => '',
    hair: kit.hair.sidePart(),
    colors: {
      ...base.colors,
      hair: '#2c2a33', hairHighlight: '#55505e',
      top: '#39445a', topShadow: '#2a3346', lineStroke: '#151b27',
      innerShirt: '#f4f6f8', tie: '#b23a3a', buttons: '#1d2331',
      trousers: '#39445a', shoes: '#1b2029',
    },
    restPose: { upperArmL: 10, upperArmR: 10, forearmL: -13, forearmR: -13, smile: 0.6 },
  }),
};
return { default: __default };
})();
__m['characters/v2-records.js'] = (function () {
const __default = [
  {
    "id": "elder_man",
    "base": "default",
    "name": "Người ông",
    "group": "Gia đình",
    "reviewStatus": "ready",
    "source": "V2 preset — derived from upstream default + granny/grandpa age cues",
    "license": "MIT (upstream-derived)",
    "definition": {
      "outfit": "plainCoat",
      "hair": "bald",
      "backHair": "low",
      "beard": "moustache",
      "faceExtras": [
        "wrinkles",
        "roundGlasses"
      ],
      "colors": {
        "skin": "#dfb08c",
        "skinShadow": "#c4916d",
        "hair": "#e6e6e0",
        "hairHighlight": "#ffffff",
        "brows": "#d2d2cc",
        "top": "#c8a24a",
        "topShadow": "#a07d2b",
        "innerShirt": "#f4f2ec",
        "trousers": "#7d838d",
        "shoes": "#4a3a30",
        "accent": "#6b5a3a",
        "lips": "#9b6a60",
        "iris": "#2e1f14",
        "lineStroke": "#7a5a10"
      },
      "restPose": {
        "smile": 0.45,
        "mouthOpen": 0.04,
        "upperArmL": 10,
        "upperArmR": 10,
        "forearmL": -84,
        "forearmR": -84
      }
    },
    "config": {
      "proportions": {
        "headSize": 1.34,
        "neckDrop": 16,
        "torsoScale": 0.9,
        "legScale": 0.62
      },
      "arms": {
        "upperArmLength": 1.0,
        "forearmLength": 0.78,
        "armThickness": 0.88,
        "handSize": 0.95,
        "restUpperArm": 10,
        "restForearm": -84
      },
      "legs": {
        "thighLength": 1.22,
        "shinLength": 1.12,
        "legThickness": 0.98,
        "legGap": 14,
        "footSize": 1
      },
      "posture": {
        "stoop": 0.55
      },
      "faceShape": {
        "widestY": -7,
        "jawSquareness": -0.25
      },
      "brows": {
        "halfLength": 10.5,
        "thickness": 2.6,
        "arch": 1.4,
        "taper": 0.5,
        "slant": -4
      }
    }
  },
  {
    "id": "elder_woman",
    "base": "default",
    "name": "Người bà",
    "group": "Gia đình",
    "reviewStatus": "ready",
    "source": "V2 preset — derived from upstream default + granny age cues",
    "license": "MIT (upstream-derived)",
    "definition": {
      "outfit": "shirt",
      "hair": "bun",
      "faceExtras": [
        "wrinkles"
      ],
      "skirt": {
        "kind": "skirt",
        "length": 1.4,
        "flare": 5
      },
      "colors": {
        "skin": "#e7bd9c",
        "skinShadow": "#cfa07e",
        "hair": "#cfd3d8",
        "hairHighlight": "#eef0f2",
        "brows": "#a9adb3",
        "top": "#9d86ad",
        "topShadow": "#7d688f",
        "innerShirt": "#f6f2f6",
        "skirt": "#6d5a7d",
        "trousers": "#e7bd9c",
        "shoes": "#f4f4f2",
        "accent": "#d6457a",
        "lips": "#985663",
        "iris": "#2e1f14"
      },
      "restPose": {
        "smile": 0.7,
        "mouthOpen": 0.04,
        "upperArmL": 8,
        "upperArmR": 8,
        "forearmL": -10,
        "forearmR": -10
      }
    },
    "config": {
      "proportions": {
        "headSize": 1.34,
        "neckDrop": 16,
        "torsoScale": 0.9,
        "legScale": 0.62
      },
      "arms": {
        "upperArmLength": 1.0,
        "forearmLength": 0.78,
        "armThickness": 0.88,
        "handSize": 0.95,
        "restUpperArm": 8,
        "restForearm": -10
      },
      "legs": {
        "thighLength": 1.22,
        "shinLength": 1.12,
        "legThickness": 0.98,
        "legGap": 14,
        "footSize": 1
      },
      "posture": {
        "stoop": 0.6,
        "skirtLength": 1.4,
        "skirtFlare": 5
      },
      "faceShape": {
        "widestY": -7,
        "jawSquareness": -0.25
      },
      "brows": {
        "halfLength": 10.5,
        "thickness": 2.6,
        "arch": 1.4,
        "taper": 0.5,
        "slant": -4
      }
    }
  },
  {
    "id": "father",
    "base": "default",
    "name": "Người cha",
    "group": "Gia đình",
    "reviewStatus": "ready",
    "source": "V2 preset — derived from upstream default template",
    "license": "MIT (upstream-derived)",
    "definition": {
      "outfit": "shirt",
      "hair": "sidePart",
      "beard": "shortBeard",
      "colors": {
        "skin": "#e8b991",
        "skinShadow": "#cf9a72",
        "hair": "#2b211c",
        "hairHighlight": "#554237",
        "brows": "#302620",
        "top": "#30547c",
        "topShadow": "#233e5e",
        "innerShirt": "#f2f4f5",
        "trousers": "#39414d",
        "shoes": "#28252a",
        "accent": "#2b3f63",
        "lips": "#a8695d",
        "iris": "#33251a"
      },
      "restPose": {
        "smile": 0.35,
        "mouthOpen": 0.05,
        "upperArmL": 11,
        "upperArmR": 11,
        "forearmL": -72,
        "forearmR": -72
      }
    },
    "config": {
      "proportions": {
        "headSize": 1.24,
        "neckDrop": 5,
        "torsoScale": 1.0,
        "legScale": 0.88
      },
      "arms": {
        "upperArmLength": 1.02,
        "forearmLength": 0.92,
        "armThickness": 0.92,
        "handSize": 1.0,
        "restUpperArm": 14,
        "restForearm": -72
      },
      "legs": {
        "thighLength": 1.22,
        "shinLength": 1.15,
        "legThickness": 1.0,
        "legGap": 14,
        "footSize": 1
      },
      "faceShape": {
        "halfWidth": 49,
        "crownHeight": 54,
        "chinLength": 58,
        "jawSquareness": 0.42,
        "chinWidth": 0.92
      },
      "brows": {
        "halfLength": 11.2,
        "thickness": 3.6,
        "arch": 1.3,
        "taper": 0.3,
        "slant": 2
      },
      "features": {
        "eyeSize": 0.86,
        "noseSize": 1.12,
        "mouthWidth": 1.4
      }
    }
  },
  {
    "id": "mother",
    "base": "default",
    "name": "Người mẹ",
    "group": "Gia đình",
    "reviewStatus": "ready",
    "source": "V2 preset — derived from upstream default template",
    "license": "MIT (upstream-derived)",
    "definition": {
      "outfit": "coat",
      "hair": "bob",
      "colors": {
        "skin": "#f1c9aa",
        "skinShadow": "#d9a681",
        "hair": "#3a2620",
        "hairHighlight": "#6a4936",
        "brows": "#4a3028",
        "top": "#b6576a",
        "topShadow": "#913f53",
        "innerShirt": "#f8eef0",
        "trousers": "#444b58",
        "shoes": "#5a3a32",
        "accent": "#d6788a",
        "lips": "#b85c68",
        "iris": "#3a2416",
        "cheeks": "#eda6a0"
      },
      "restPose": {
        "smile": 0.8,
        "mouthOpen": 0.08,
        "upperArmL": 9,
        "upperArmR": 9,
        "forearmL": -10,
        "forearmR": -10
      }
    },
    "config": {
      "proportions": {
        "headSize": 1.22,
        "neckDrop": 5,
        "torsoScale": 0.96,
        "legScale": 0.9
      },
      "arms": {
        "upperArmLength": 0.98,
        "forearmLength": 0.88,
        "armThickness": 0.78,
        "handSize": 0.92,
        "restUpperArm": 9,
        "restForearm": -10
      },
      "legs": {
        "thighLength": 1.2,
        "shinLength": 1.16,
        "legThickness": 0.92,
        "legGap": 13,
        "footSize": 0.95
      },
      "faceShape": {
        "halfWidth": 47,
        "crownHeight": 56,
        "chinLength": 58,
        "jawSquareness": -0.22,
        "chinWidth": 0.82
      },
      "brows": {
        "halfLength": 10.2,
        "thickness": 2.4,
        "arch": 3.4,
        "taper": 0.5,
        "slant": -1
      },
      "features": {
        "eyeSize": 1.02,
        "noseSize": 0.92,
        "mouthWidth": 1.42
      }
    }
  },
  {
    "id": "young_man",
    "base": "default",
    "name": "Nam thanh niên",
    "group": "Gia đình",
    "reviewStatus": "ready",
    "source": "V2 preset — derived from upstream default template",
    "license": "MIT (upstream-derived)",
    "definition": {
      "outfit": "tee",
      "hair": "spiky",
      "colors": {
        "skin": "#ecc19c",
        "skinShadow": "#d3a07a",
        "hair": "#1d1a20",
        "hairHighlight": "#4b424c",
        "brows": "#262129",
        "top": "#2f9e8f",
        "topShadow": "#24796e",
        "innerShirt": "#e9eef1",
        "trousers": "#263248",
        "shoes": "#f0f2f3",
        "accent": "#2f9e8f",
        "lips": "#a96156",
        "iris": "#2f4f7a"
      },
      "restPose": {
        "smile": 0.65,
        "mouthOpen": 0.12,
        "upperArmL": 8,
        "upperArmR": 8,
        "forearmL": -76,
        "forearmR": -76
      }
    },
    "config": {
      "proportions": {
        "headSize": 1.2,
        "neckDrop": 4,
        "torsoScale": 0.96,
        "legScale": 0.9
      },
      "arms": {
        "upperArmLength": 1.04,
        "forearmLength": 0.92,
        "armThickness": 0.8,
        "handSize": 0.95,
        "restUpperArm": 15,
        "restForearm": -70
      },
      "legs": {
        "thighLength": 1.22,
        "shinLength": 1.18,
        "legThickness": 0.9,
        "legGap": 14,
        "footSize": 1
      },
      "faceShape": {
        "halfWidth": 46,
        "crownHeight": 56,
        "chinLength": 60,
        "jawSquareness": 0.1,
        "chinWidth": 0.88
      },
      "brows": {
        "halfLength": 11,
        "thickness": 3.1,
        "arch": 2.1,
        "taper": 0.4,
        "slant": 3
      }
    }
  },
  {
    "id": "young_woman",
    "base": "default",
    "name": "Nữ thanh niên",
    "group": "Gia đình",
    "reviewStatus": "ready",
    "source": "V2 preset — derived from upstream default template",
    "license": "MIT (upstream-derived)",
    "definition": {
      "outfit": "dress",
      "hair": "ponytail",
      "colors": {
        "skin": "#f3cdb0",
        "skinShadow": "#dbaa86",
        "hair": "#4a3022",
        "hairHighlight": "#80563c",
        "brows": "#5a3a2c",
        "top": "#7a5ab8",
        "topShadow": "#5e4292",
        "skirt": "#7a5ab8",
        "trousers": "#f3cdb0",
        "shoes": "#5a3a52",
        "accent": "#e0a83a",
        "lips": "#c05f70",
        "iris": "#3a2416",
        "cheeks": "#f0aaa4"
      },
      "restPose": {
        "smile": 1,
        "mouthOpen": 0.1,
        "upperArmL": 8,
        "upperArmR": 8,
        "forearmL": -10,
        "forearmR": -10
      }
    },
    "config": {
      "proportions": {
        "headSize": 1.18,
        "neckDrop": 3,
        "torsoScale": 0.92,
        "legScale": 0.94
      },
      "arms": {
        "upperArmLength": 0.96,
        "forearmLength": 0.86,
        "armThickness": 0.72,
        "handSize": 0.9,
        "restUpperArm": 8,
        "restForearm": -10
      },
      "legs": {
        "thighLength": 1.26,
        "shinLength": 1.2,
        "legThickness": 0.86,
        "legGap": 13,
        "footSize": 0.92
      },
      "faceShape": {
        "halfWidth": 45,
        "crownHeight": 57,
        "chinLength": 60,
        "jawSquareness": -0.35,
        "chinWidth": 0.7
      },
      "brows": {
        "halfLength": 10,
        "thickness": 2.2,
        "arch": 4.2,
        "taper": 0.55,
        "slant": -1
      },
      "features": {
        "eyeSize": 1.08,
        "noseSize": 0.9,
        "mouthWidth": 1.36
      }
    }
  },
  {
    "id": "u_animal_m53_qa1",
    "type": "animal",
    "name": "QA chó nâu M5.3",
    "group": "Động vật",
    "baseSpecies": "dog",
    "base": "dog",
    "configVersion": 1,
    "wear": [],
    "config": {
      "colors": {
        "fur": "#7a4b2a",
        "furLight": "#f6e2c8",
        "nose": "#241a1c",
        "iris": "#3b2418"
      },
      "shape": {
        "headSize": 1.2,
        "tailLength": 1.3
      }
    },
    "source": "V2 Universal Character Builder · native pet runtime",
    "reviewStatus": "draft",
    "license": "MIT (upstream-derived)",
    "thumbnail": "/v2/data/characters/thumbs/u_animal_m53_qa1.png",
    "createdAt": "2026-11-29T03:23:46+00:00",
    "updatedAt": "2026-11-29T03:26:06+00:00",
    "version": 4
  },
  {
    "id": "u_animal_m54_qa1",
    "type": "animal",
    "name": "QA thú M5.4",
    "group": "Động vật",
    "characterType": "animal",
    "rigFamily": "quadruped",
    "baseSpecies": "cat",
    "base": "cat",
    "configVersion": 1,
    "wear": [
      "cone"
    ],
    "config": {
      "colors": {
        "fur": "#778899"
      },
      "shape": {
        "headSize": 1.1
      }
    },
    "runtimeRequirements": {
      "runtime": "0.81.0",
      "rig": "quadruped"
    },
    "source": "V2 Universal Character Builder · native pet runtime",
    "reviewStatus": "draft",
    "license": "MIT (upstream-derived)",
    "thumbnail": "/v2/data/characters/thumbs/u_animal_m54_qa1.png",
    "createdAt": "2026-11-29T03:47:24+00:00",
    "updatedAt": "2026-11-29T03:47:24+00:00",
    "version": 1
  },
  {
    "name": "Gia đình V2 · Nam trưởng thành",
    "group": "Gia đình",
    "base": "default",
    "definition": {
      "outfit": "shirt",
      "hair": "sidePart",
      "colors": {
        "skin": "#f2cdb0",
        "hair": "#33261e",
        "top": "#f6f7f9",
        "topShadow": "#c9d0d9",
        "trousers": "#2b3f63",
        "shoes": "#22262e",
        "accent": "#2b3f63",
        "lips": "#a8695d",
        "iris": "#2e1f14",
        "brows": "#33261e",
        "skinShadow": "#888888",
        "hairHighlight": "#888888"
      },
      "restPose": {
        "smile": 0.6,
        "mouthOpen": 0.1
      },
      "faceExtras": []
    },
    "config": {
      "proportions": {
        "headSize": 1.37,
        "neckDrop": 9,
        "torsoScale": 0.94,
        "legScale": 0.68
      },
      "arms": {
        "upperArmLength": 1.09,
        "forearmLength": 0.7,
        "armThickness": 0.68,
        "handSize": 0.95,
        "restUpperArm": 19,
        "restForearm": -97
      },
      "legs": {
        "thighLength": 1.4,
        "shinLength": 1.25,
        "legThickness": 1,
        "legGap": 14,
        "footSize": 1
      }
    },
    "id": "u_character_15f55ff6",
    "reviewStatus": "draft",
    "source": "V2 Character Builder",
    "license": "MIT (upstream-derived)",
    "thumbnail": "/v2/data/characters/thumbs/u_character_15f55ff6.png",
    "createdAt": "2026-11-26T12:47:46+00:00",
    "updatedAt": "2026-11-26T12:47:46+00:00",
    "version": 1
  },
  {
    "id": "u_human_m54_qa1",
    "type": "human",
    "name": "QA người M5.4",
    "group": "Người dùng",
    "definition": {
      "outfit": "tee",
      "hair": "crop",
      "colors": {
        "skin": "#f2cdb0"
      }
    },
    "config": {},
    "characterType": "human",
    "rigFamily": "humanoid",
    "runtimeRequirements": {
      "runtime": "0.81.0",
      "rig": "humanoid"
    },
    "base": "default",
    "reviewStatus": "draft",
    "source": "V2 Character Builder",
    "license": "MIT (upstream-derived)",
    "thumbnail": "/v2/data/characters/thumbs/u_human_m54_qa1.png",
    "createdAt": "2026-11-29T03:47:24+00:00",
    "updatedAt": "2026-11-29T03:47:24+00:00",
    "version": 1
  }
];
return { default: __default };
})();
__m['characters/v2-adapter.js'] = (function () {
const RECORDS = __m['characters/v2-records.js'].default;
const PART_KEYS = ['roundGlasses', 'shortBeard', 'moustache', 'wrinkles', 'apronBib', 'cup', 'clipboard', 'phone', 'syringe', 'pills', 'leash', 'bag', 'card', 'stampcard', 'cash'];
const HAIR_KEYS = ['crop', 'sidePart', 'bob', 'long', 'ponytail', 'bun', 'pigtails', 'curly', 'spiky', 'tufts', 'bald'];
const OUTFIT_KEYS = ['scrubs', 'pawTunic', 'coat', 'plainCoat', 'tee', 'shirt', 'dress', 'hoodie', 'suit'];
const BODY_KEYS = ['child', 'teen', 'adult', 'tall', 'stocky'];
const FACE_EXTRA_KEYS = ['roundGlasses', 'wrinkles', 'apronBib'];
function makeDefine(record) {
  return (base, kit) => {
    const d = record.definition || {};
    const out = { ...base };
    if (d.outfit) {
      if (!OUTFIT_KEYS.includes(d.outfit)) throw new Error(`[v2] ${record.id}: unknown outfit "${d.outfit}"`);
      Object.assign(out, kit.outfits[d.outfit]);
    }
    if (d.body) {
      if (!BODY_KEYS.includes(d.body)) throw new Error(`[v2] ${record.id}: unknown body "${d.body}"`);
      Object.assign(out, kit.bodies[d.body]);
    }
    if (d.hair) {
      if (!HAIR_KEYS.includes(d.hair)) throw new Error(`[v2] ${record.id}: unknown hair "${d.hair}"`);
      out.hair = kit.hair[d.hair]();
    }
    if (d.hat === false) out.hat = () => '';
    if (d.backHair !== undefined) {
      if (!['full', 'low', 'none'].includes(d.backHair)) throw new Error(`[v2] ${record.id}: bad backHair`);
      out.backHair = d.backHair;
    }
    if (d.stoop !== undefined) out.stoop = d.stoop;
    if (d.skirt !== undefined) out.skirt = d.skirt;
    if (d.faceShape) out.faceShape = { ...d.faceShape };
    if (d.brows) out.brows = { ...d.brows };
    if (d.restPose) out.restPose = { ...(base.restPose || {}), ...d.restPose };
    if (d.colors) out.colors = { ...(base.colors || {}), ...d.colors };
    if (d.beard) {
      if (!PART_KEYS.includes(d.beard)) throw new Error(`[v2] ${record.id}: unknown beard "${d.beard}"`);
      out.beard = (p, c) => kit.parts[d.beard](c);
    }
    if (d.faceExtras && d.faceExtras.length) {
      for (const key of d.faceExtras) if (!FACE_EXTRA_KEYS.includes(key)) throw new Error(`[v2] ${record.id}: unsupported faceExtra "${key}"`);
      out.faceExtras = (p, c) => d.faceExtras.map((key) => kit.parts[key](c)).join('');
    }
    if (d.heldItemR) {
      if (!PART_KEYS.includes(d.heldItemR)) throw new Error(`[v2] ${record.id}: unknown heldItemR "${d.heldItemR}"`);
      out.heldItemR = (p, c) => kit.parts[d.heldItemR](c);
    }
    out.name = record.name || record.id;
    return out;
  };
}
function registerV2(record, register, id = record.id) {
  if (record.type === 'animal') throw new Error(`[v2] ${record.id}: animal records use createPet(), not the human adapter`);
  register({ id, base: record.base || 'default', define: makeDefine(record) });
  return id;
}
const __default = RECORDS.filter((record) => record.type !== 'animal').map((record) => ({
  id: record.id,
  base: record.base || 'default',
  define: makeDefine(record),
}));
return { registerV2, default: __default };
})();
__m['characters/index.js'] = (function () {
const receptionist = __m['characters/receptionist.js'].default;
const barista = __m['characters/barista.js'].default;
const granny = __m['characters/granny.js'].default;
const grandpa = __m['characters/grandpa.js'].default;
const clerk = __m['characters/clerk.js'].default;
const girl = __m['characters/girl.js'].default;
const boy = __m['characters/boy.js'].default;
const manager = __m['characters/manager.js'].default;
const v2Characters = __m['characters/v2-adapter.js'].default;
const __default = [receptionist, barista, granny, grandpa, clerk, girl, boy, manager, ...v2Characters];
return { default: __default };
})();
__m['characters/v2-anthro-records.js'] = (function () {
const __default = [
  {
    "id": "u_anthro_m581_a",
    "name": "Capybara QA A · M5.8.1",
    "group": "Động vật nhân hóa",
    "type": "anthropomorphic",
    "characterType": "anthropomorphic",
    "rigFamily": "humanoid_compatible",
    "geometryProfile": "capybara",
    "version": 1,
    "configVersion": 1,
    "outfit": "tee",
    "source": "M5.8.1 QA-authored Builder record",
    "reviewStatus": "draft",
    "config": {
      "colors": {
        "skin": "#8a6643",
        "skinShadow": "#63472e",
        "hair": "#63472e",
        "hairHighlight": "#b48c60",
        "top": "#315f78",
        "topShadow": "#274c60",
        "trousers": "#4b4438",
        "shoes": "#3d352b",
        "accent": "#c99652",
        "lips": "#70483c",
        "iris": "#241a12",
        "brows": "#63472e",
        "fur": "#8a6643",
        "furLight": "#b48c60",
        "furDark": "#63472e",
        "nose": "#39291f",
        "earInner": "#c08e79"
      },
      "proportions": {
        "headSize": 1.28,
        "torsoScale": 0.92,
        "legScale": 0.9,
        "neckDrop": 12
      },
      "arms": {
        "upperArmLength": 1.02,
        "forearmLength": 0.82,
        "armThickness": 0.88,
        "handSize": 1.05
      },
      "legs": {
        "thighLength": 1.18,
        "shinLength": 1.08,
        "legThickness": 1.12,
        "legGap": 15,
        "footSize": 1.08
      },
      "features": {
        "eyeSize": 1.08,
        "mouthWidth": 1.7
      }
    }
  },
  {
    "id": "u_anthro_m581_b",
    "name": "Capybara QA B · M5.8.1",
    "group": "Động vật nhân hóa",
    "type": "anthropomorphic",
    "characterType": "anthropomorphic",
    "rigFamily": "humanoid_compatible",
    "geometryProfile": "capybara",
    "version": 1,
    "configVersion": 1,
    "outfit": "tee",
    "source": "M5.8.1 QA-authored Builder record",
    "reviewStatus": "draft",
    "config": {
      "colors": {
        "skin": "#9c7b57",
        "skinShadow": "#71543a",
        "hair": "#71543a",
        "hairHighlight": "#c7a276",
        "top": "#7b4d62",
        "topShadow": "#5f3a4a",
        "trousers": "#3f4649",
        "shoes": "#332d29",
        "accent": "#d8a66a",
        "lips": "#805547",
        "iris": "#2a1c12",
        "brows": "#71543a",
        "fur": "#9c7b57",
        "furLight": "#c7a276",
        "furDark": "#71543a",
        "nose": "#433024",
        "earInner": "#cf9a8a"
      },
      "proportions": {
        "headSize": 1.2,
        "torsoScale": 1.0,
        "legScale": 0.95,
        "neckDrop": 8
      },
      "arms": {
        "upperArmLength": 0.98,
        "forearmLength": 0.86,
        "armThickness": 0.9,
        "handSize": 1.02
      },
      "legs": {
        "thighLength": 1.14,
        "shinLength": 1.05,
        "legThickness": 1.08,
        "legGap": 14,
        "footSize": 1.05
      },
      "features": {
        "eyeSize": 1.16,
        "mouthWidth": 1.6
      }
    }
  }
];
return { default: __default };
})();
__m['runtime/index.js'] = (function () {
const { RigSVG } = __m['runtime/rig-svg.js'];
const { RigThu } = __m['runtime/rig-thu.js'];
const { ANTHRO_PROFILES, ANTHROPOMORPHIC_RUNTIME, anthroTemplate, anthroDefinition } = __m['runtime/rig-anthro.js'];
const { dangKyDau, KIT } = __m['runtime/characters.js'];
const { createProp, PROP_KINDS } = __m['runtime/props.js'];
const { child, teen, adult, tall, stocky } = __m['runtime/bodies.js'];
const { crop, sidePart, bob, long, ponytail, bun, pigtails, curly, spiky, tufts, bald } = __m['runtime/hair.js'];
const { roundGlasses, shortBeard, moustache, wrinkles, apronBib, cup, clipboard, phone, syringe, pills, leash, bag } = __m['runtime/parts.js'];
const { card, stampcard, cash } = __m['runtime/parts.js'];
const { COLOR_KEYS, PERSON_STATE_KEYS, PET_STATE_KEYS, HAND_SHAPES, CONFIG_GROUPS, PET_SHAPE_KEYS, definitionToInternal, definitionToPublic, configToInternal, stateToInternal, DRAWING_SLOTS, DEFINITION_KEYS } = __m['runtime/schema.js'];
const { createSet, OVERVIEW, CAMERA_LIMITS } = __m['runtime/set3d.js'];
const { COMBOS, isCombo, expandCombo, combo } = __m['runtime/combos.js'];
const CUSTOM_CHARACTERS = __m['characters/index.js'].default;
const V2_ANTHRO_RECORDS = __m['characters/v2-anthro-records.js'].default;
const VERSION = '0.81.0';
const GLOBAL_NAME = 'VGCharacter';
RigSVG.COLOR_ALIASES = COLOR_KEYS;
RigThu.COLOR_ALIASES = COLOR_KEYS;
function statePort(rig, table) {
  const hands = Object.fromEntries(Object.entries(HAND_SHAPES).map(([pub, internal]) => [internal, pub]));
  const isHand = (key) => key === 'handL' || key === 'handR';
  return new Proxy({}, {
    get: (_, key) => { const v = rig.s[table[key] || key]; return isHand(key) ? hands[v] || v : v; },
    set: (_, key, value) => { rig.s[table[key] || key] = isHand(key) ? HAND_SHAPES[value] || value : value; return true; },
    has: (_, key) => (table[key] || key) in rig.s,
    ownKeys: () => Object.keys(table),
    getOwnPropertyDescriptor: () => ({ enumerable: true, configurable: true }),
  });
}
for (const [Rig, table] of [[RigSVG, PERSON_STATE_KEYS], [RigThu, PET_STATE_KEYS]]) {
  Object.defineProperties(Rig.prototype, {
    state: { get() { return this.__statePort || (this.__statePort = statePort(this, table)); } },
    render: { value() { this.apDung(); } },
    reset: { value() { this.datNghi(); } },
    setColors: { value(colors) { this.doiMau(colors); return this; } },
  });
}
Object.defineProperty(RigSVG.prototype, 'actions', { get() { return [...RigSVG.DONG_TAC, ...RigSVG.DI_NGANG, ...RigSVG.STANCE, ...RigSVG.EXCHANGE, ...RigSVG.WITH_ITEM]; } });
Object.defineProperty(RigThu.prototype, 'actions', { get() { return [...this.DONG_TAC, ...RigThu.STANCE]; } });
const publicOutfit = (outfit) => definitionToPublic(outfit);
const kit = {
  outfits: { scrubs: publicOutfit(KIT.boDo.doMo), pawTunic: publicOutfit(KIT.boDo.aoDauChan), coat: publicOutfit(KIT.boDo.aoBlouse),
             plainCoat: publicOutfit(KIT.boDo.plainCoat), tee: publicOutfit(KIT.boDo.tee), shirt: publicOutfit(KIT.boDo.shirt),
             dress: publicOutfit(KIT.boDo.dress), hoodie: publicOutfit(KIT.boDo.hoodie), suit: publicOutfit(KIT.boDo.suit) },
  outlines: { scrubs: KIT.AO.doMo, pawTunic: KIT.AO.aoDauChan, coat: KIT.AO.aoBlouse },
  sideShading: KIT.suonTu, shoulderPatches: KIT.vaiCo, closedShoes: KIT.giayKin,
  nameTag: KIT.theTen, pawPrint: KIT.dauChan, stethoscope: KIT.ongNgheVatCo,
  bodies: { child, teen, adult, tall, stocky },
  hair: { crop, sidePart, bob, long, ponytail, bun, pigtails, curly, spiky, tufts, bald },
  parts: { roundGlasses, shortBeard, moustache, wrinkles, apronBib, cup, clipboard, phone, syringe, pills, leash, bag },
  partsOf(id) {
    if (!RigSVG.NHAN_VAT[id]) throw new Error(`[character] partsOf("${id}"): no such character (available: ${Object.keys(RigSVG.NHAN_VAT).join(', ')})`);
    return definitionToPublic(RigSVG.NHAN_VAT[id]);
  },
};
const HEX_COLOR = /^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/i;
function assertColors(palette, where) {
  const bad = Object.entries(palette).filter(([, v]) => v !== null && v !== undefined && !(typeof v === 'string' && HEX_COLOR.test(v)));
  if (bad.length) throw new Error(`[character] ${where}: colours must be hex (#rgb / #rrggbb) — invalid: ${bad.map(([k, v]) => `${k}: ${JSON.stringify(v)}`).join(', ')}`);
}
function validateConfig(config, kind = 'person') {
  const problems = [];
  if (config === null || config === undefined) return problems;
  if (typeof config !== 'object' || Array.isArray(config)) return ['config must be an object'];
  const pet = kind === 'pet';
  const numberGroups = pet ? { shape: PET_SHAPE_KEYS } : Object.fromEntries(Object.entries(CONFIG_GROUPS).map(([g, [, table]]) => [g, Object.keys(table)]));
  const stateKeys = pet ? PET_STATE_KEYS : PERSON_STATE_KEYS;
  const allowed = [...Object.keys(numberGroups), ...(pet ? [] : ['restPose']), 'colors'];
  for (const [group, value] of Object.entries(config)) {
    if (!allowed.includes(group)) { problems.push(`unknown group "${group}" (valid: ${allowed.join(', ')})`); continue; }
    if (!value || typeof value !== 'object' || Array.isArray(value)) { problems.push(`"${group}" must be an object`); continue; }
    for (const [key, v] of Object.entries(value)) {
      if (group === 'colors') {
        if (!(typeof v === 'string' && HEX_COLOR.test(v))) problems.push(`colors.${key}: ${JSON.stringify(v)} is not a hex colour (#rgb / #rrggbb)`);
      } else if (group === 'restPose') {
        if (!(key in stateKeys)) problems.push(`restPose.${key}: no such state key`);
        else if (key === 'handL' || key === 'handR') { if (!(v in HAND_SHAPES)) problems.push(`restPose.${key}: ${JSON.stringify(v)} must be one of ${Object.keys(HAND_SHAPES).join(', ')}`); }
        else if (!Number.isFinite(v)) problems.push(`restPose.${key}: ${JSON.stringify(v)} must be a number`);
      } else if (!numberGroups[group].includes(key)) problems.push(`${group}.${key}: unknown key (valid: ${numberGroups[group].join(', ')})`);
      else if (!Number.isFinite(v)) problems.push(`${group}.${key}: ${JSON.stringify(v)} must be a number`);
    }
  }
  return problems;
}
function assertConfig(config, kind, who) {
  const problems = validateConfig(config, kind);
  if (problems.length) throw new Error(`[character] invalid config for "${who}":\n  - ${problems.join('\n  - ')}`);
}
function registerCharacter({ id, base = 'vet', define }) {
  if (!/^[a-z][a-z0-9_]*$/.test(id || '')) throw new Error(`[character] invalid id "${id}" (use lowercase letters, digits and underscores)`);
  const baseDefinition = RigSVG.NHAN_VAT[base];
  if (!baseDefinition) throw new Error(`[character] "${id}" is based on "${base}", which is not registered (available: ${Object.keys(RigSVG.NHAN_VAT).join(', ')})`);
  if (RigSVG.NHAN_VAT[id]) throw new Error(`[character] id "${id}" is already registered — choose another id`);
  if (typeof define !== 'function') throw new Error(`[character] "${id}": missing define(base, kit) function`);
  const written = define(definitionToPublic(baseDefinition), kit);
  if (!written || typeof written !== 'object') throw new Error(`[character] "${id}": define() must return an object`);
  const definition = definitionToInternal(written);
  if (definition.mau) assertColors(definition.mau, `character "${id}" colors`);
  if (definition.backHair !== undefined && !['full', 'low', 'none'].includes(definition.backHair))
    throw new Error(`[character] "${id}": backHair must be 'full', 'low' or 'none', got ${JSON.stringify(definition.backHair)}`);
  const fail = (message) => { throw new Error(`[character] "${id}": ${message}`); };
  const { skirt, stoop } = definition;
  if (skirt !== undefined && skirt !== null) {
    if (typeof skirt !== 'object' || Array.isArray(skirt)) fail(`skirt must be an object like { kind: 'skirt', length: 1 } or null, got ${JSON.stringify(skirt)}`);
    for (const key of Object.keys(skirt)) if (!['kind', 'length', 'flare'].includes(key)) fail(`skirt has an unknown key "${key}" (allowed: kind, length, flare)`);
    if (!['skirt', 'apron'].includes(skirt.kind)) fail(`skirt.kind must be 'skirt' or 'apron', got ${JSON.stringify(skirt.kind)}`);
    if (skirt.length !== undefined && !(typeof skirt.length === 'number' && skirt.length >= 0.2 && skirt.length <= 2)) fail(`skirt.length must be a number from 0.2 to 2 (thigh lengths; 1 = knee), got ${JSON.stringify(skirt.length)}`);
    if (skirt.flare !== undefined && !(typeof skirt.flare === 'number' && skirt.flare >= 0 && skirt.flare <= 30)) fail(`skirt.flare must be a number from 0 to 30, got ${JSON.stringify(skirt.flare)}`);
  }
  if (stoop !== undefined && !(typeof stoop === 'number' && stoop >= 0 && stoop <= 1)) fail(`stoop must be a number from 0 to 1, got ${JSON.stringify(stoop)}`);
  if (definition.ao !== undefined) {
    if (typeof definition.ao !== 'function') fail(`top must be a function returning path data, e.g. top: () => kit.outlines.scrubs — got ${definition.ao === null ? 'null' : typeof definition.ao === 'string' ? 'a string (wrap it: top: () => "M …")' : JSON.stringify(definition.ao)}`);
    const outline = definition.ao();
    if (typeof outline !== 'string' || !/^\s*M/i.test(outline)) fail(`top() must return SVG path data starting with "M", got ${outline === undefined ? 'undefined (kit.outlines has: ' + Object.keys(kit.outlines).join(', ') + ')' : JSON.stringify(outline).slice(0, 60)}`);
  }
  for (const internalKey of DRAWING_SLOTS) {
    const publicKey = Object.keys(DEFINITION_KEYS).find((key) => DEFINITION_KEYS[key] === internalKey) || internalKey;
    if (definition[internalKey] === undefined) continue;
    if (typeof definition[internalKey] !== 'function') fail(`${publicKey} must be a function returning SVG${publicKey.startsWith('heldItem') ? ', e.g. (p, c) => kit.parts.cup(c)' : ''}; use () => '' for none — got ${JSON.stringify(definition[internalKey])}`);
    let drawn;
    try { drawn = internalKey === 'mat' || internalKey === 'giay' ? definition[internalKey]('check', 'L', definition.mau || {}, 0) : definition[internalKey]('check', definition.mau || {}, definition); }
    catch (error) { continue; }                 // lỗi trong hàm vẽ sẽ hiện đầy đủ khi dựng nhân vật
    if (typeof drawn !== 'string') fail(`${publicKey} must return a string of SVG, got ${drawn === undefined ? 'undefined (missing return?)' : typeof drawn}`);
  }
  if (definition.mauSoSau) {
    definition.mauSoSau = COLOR_KEYS[definition.mauSoSau] || definition.mauSoSau;
    const known = Object.values(COLOR_KEYS).includes(definition.mauSoSau);
    if (!known && definition.mau && Object.keys(definition.mau).length && !(definition.mauSoSau in definition.mau)) throw new Error(`[character] "${id}": backSkullColor names a colour that is not in colors`);
  }
  return RigSVG.dangKy(id, definition);
}
const bakedConfigs = {};
function __setBakedConfigs(configs) { Object.assign(bakedConfigs, configs); }
function applyInternalPersonConfig(rig, c) {
  if (c.mau)   rig.doiMau(c.mau);
  if (c.than)  rig.doiThan(c.than);
  if (c.tay)   rig.doiTay(c.tay);
  if (c.tayAo) rig.doiTayAo(c.tayAo);
  if (c.chan)  rig.doiChan(c.chan);
  if (c.khuon) rig.doiKhuonMat(c.khuon);
  if (c.may || c.viTriMay) rig.doiChanMay({ ...(c.may || {}), ...(c.viTriMay || {}) });
  if (c.net)   rig.doiNetMat(c.net);
  if (c.dang)  rig.doiDang(c.dang);
  if (c.nghi) {
    rig.nv.nghi = { ...(rig.nv.nghi || {}), ...c.nghi };
    rig.NGHI = Object.freeze({ ...rig.NGHI, ...c.nghi });
  }
  rig.datNghi();
}
function applyConfig(rig, config) {
  if (!config) return rig;
  const pet = rig instanceof RigThu;
  assertConfig(config, pet ? 'pet' : 'person', rig.publicId || 'character');
  const internal = configToInternal(config, pet);
  if (!pet) applyInternalPersonConfig(rig, internal);
  else {
    if (internal.mau) rig.doiMau(internal.mau);
    if (internal.shape) rig.setShape(internal.shape);
    rig.datNghi();
  }
  return rig;
}
const ITEMS = { cup, clipboard, phone, syringe, pills, leash, bag };
Object.assign(ITEMS, { card, stampcard, cash });       // đợt 39 A
Object.assign(kit.parts, { card, stampcard, cash });       // đợt 39 A: thẻ ngân hàng, thẻ tích điểm, xấp tiền (cũng là `kit.parts`)
function createCharacter(host, { id = 'vet', config, items = null, itemsHidden = false, wear = [] } = {}) {
  if (!RigSVG.NHAN_VAT[id]) throw new Error(`[character] no character "${id}" (available: ${Object.keys(RigSVG.NHAN_VAT).join(', ')})`);
  if (config === undefined) config = bakedConfigs[id] || null;
  assertConfig(config, 'person', id);
  host.style.aspectRatio = `${RigSVG.KHUNG.w}/${RigSVG.KHUNG.h}`;
  const rig = new RigSVG(host, id);
  rig.publicId = id;
  applyConfig(rig, config);
  for (const [side, item] of Object.entries(items || {})) {
    if (side !== 'L' && side !== 'R') throw new Error(`[character] createCharacter: items keys must be 'L' or 'R', got ${JSON.stringify(side)}`);
    const spec = item && typeof item === 'object' ? item : null, name = spec ? spec.kind : item;
    if (spec && !ITEMS[name]) throw new Error(`[character] createCharacter: items.${side}.kind must be one of ${Object.keys(ITEMS).join(', ')}, got ${JSON.stringify(name)}`);
    const { kind: _kind, ...itemOptions } = spec || {};
    const draw = typeof item === 'function' ? item : ITEMS[name] ? (p, colours) => ITEMS[name](colours, itemOptions) : null;
    if (!draw) throw new Error(`[character] createCharacter: no item ${JSON.stringify(item)} (available: ${Object.keys(ITEMS).join(', ')}, { kind, ...options }, or a function returning SVG)`);
    rig.setItem(side, draw, { shown: !(itemsHidden === true || (Array.isArray(itemsHidden) && itemsHidden.includes(side))) });
  }
  for (const kind of Array.isArray(wear) ? wear : [wear]) rig.wear(kind);      // phụ kiện đeo sẵn: 'mask', 'gloves', 'cap'
  return { rig, id };
}
function createPet(host, { species = 'dog', config, wear = [] } = {}) {
  if (!RigThu.LOAI[species]) throw new Error(`[character] no species "${species}" (available: ${Object.keys(RigThu.LOAI).join(', ')})`);
  if (config === undefined) config = bakedConfigs[species] || null;
  assertConfig(config, 'pet', species);
  host.style.aspectRatio = `${RigThu.KHUNG.w}/${RigThu.KHUNG.h}`;
  const rig = new RigThu(host, species);
  rig.publicId = species;
  applyConfig(rig, config);
  for (const kind of Array.isArray(wear) ? wear : [wear]) rig.wear(kind);      // phụ kiện đeo sẵn: 'cone', 'bandage'
  return { rig, id: species };
}
function createAnthropomorphic(host, { id, profile = 'capybara', config, items = null, itemsHidden = false, wear = [], outfit = 'tee' } = {}) {
  const template = anthroTemplate(profile);                  // rejects unknown profiles
  if (!/^[a-z][a-z0-9_]{0,63}$/.test(id || '')) throw new Error('[anthro] id must be a lowercase stable ID');
  const definition = anthroDefinition(profile, kit.outfits[outfit] || kit.outfits.tee, definitionToInternal);
  const existing = RigSVG.NHAN_VAT[id];
  if (existing && existing.anthropomorphicProfile && existing.anthropomorphicProfile !== profile) {
    throw new Error(`[anthro] id "${id}" is already registered as ${existing.anthropomorphicProfile}`);
  }
  if (!existing) RigSVG.dangKy(id, definition);
  const built = createCharacter(host, { id, config: config === undefined ? bakedConfigs[id] || null : config, items, itemsHidden, wear });
  built.characterType = 'anthropomorphic';
  built.rigFamily = 'humanoid_compatible';
  built.geometryProfile = profile;
  built.runtimeContract = ANTHROPOMORPHIC_RUNTIME;
  return built;
}
function assertAnthropomorphicAction(profile, action) {
  const template = anthroTemplate(profile);
  if (!template.actions.includes(action)) throw new Error(`[anthro] action "${action}" is not runtime-verified for ${profile}`);
  return action;
}
function petTemplate(species) {
  const template = RigThu.LOAI[species];
  if (!template) throw new Error(`[character] no species "${species}" (available: ${Object.keys(RigThu.LOAI).join(', ')})`);
  const colors = {};
  for (const [publicKey, internalKey] of Object.entries(COLOR_KEYS)) {
    if (template.mau && template.mau[internalKey] !== undefined) colors[publicKey] = template.mau[internalKey];
  }
  const group = template.loai || species;
  return {
    id: species,
    name: displayName(species, template),
    group,
    colors,
    shape: { ...RigThu.DEFAULT_SHAPE, ...(template.shape || {}) },
    shapeRanges: { ...RigThu.SHAPE_RANGE },
    actions: [...new Set([...(RigThu.DONG_TAC[group] || []), ...RigThu.STANCE])],
    expressions: Object.keys(RigThu.EXPRESSIONS),
    wear: ['cone', 'bandage'],
    extension: {
      class: 'A_config_based',
      scope: 'config variant of an existing native species — NOT a new species',
      geometryExtension: false,
      rigExtension: false,
      versionedBy: 'configVersion',
      snapshot: 'config',
    },
  };
}
function characterCapabilities() {
  const humanoidActions = [...RigSVG.DONG_TAC, ...RigSVG.DI_NGANG, ...RigSVG.STANCE, ...RigSVG.EXCHANGE, ...RigSVG.WITH_ITEM];
  return {
    runtime: VERSION,
    types: {
      human: {
        characterType: 'human', rigFamily: 'humanoid', supported: true, factory: 'createCharacter',
        actions: humanoidActions, expressions: Object.keys(RigSVG.EXPRESSIONS), wear: [...RigSVG.WEARABLES],
        configGroups: Object.keys(CONFIG_GROUPS), snapshot: 'config', versionedBy: 'version',
      },
      animal: {
        characterType: 'animal', rigFamily: 'quadruped', supported: true, factory: 'createPet',
        actions: petActionIds(), expressions: Object.keys(RigThu.EXPRESSIONS), wear: [...RigThu.WEARABLES],
        configGroups: ['colors', 'shape'], snapshot: 'config', versionedBy: 'configVersion',
      },
      anthropomorphic: {
        characterType: 'anthropomorphic', rigFamily: 'humanoid_compatible', supported: true,
        factory: 'createAnthropomorphic', contract: ANTHROPOMORPHIC_RUNTIME,
        profiles: Object.fromEntries(Object.keys(ANTHRO_PROFILES).map((key) => [key, anthroTemplate(key)])),
        status: 'RUNTIME_EXTENSION_INSTALLED',
        note: 'B_geometry_extension on RigSVG. Runtime mechanics are native humanoid; only head/face drawing slots are species-specific.',
      },
    },
    rigFamilies: {
      humanoid: { frame: { ...RigSVG.KHUNG }, supported: true },
      quadruped: { frame: { ...RigThu.KHUNG }, supported: true },
      humanoid_compatible: { frame: { ...RigSVG.KHUNG }, supported: true, factory: 'createAnthropomorphic' },
    },
    extensionClasses: {
      A_config_based: 'existing species + config snapshot (variant only, not a new species)',
      B_geometry_extension: 'new drawing slots on an existing rig — REQUIRES_RUNTIME_EXTENSION',
      C_rig_extension: 'new topology/animation contract — REQUIRES_RUNTIME_EXTENSION',
      D_unsupported: 'no safe extension path today',
    },
  };
}
function petActionIds() {
  return [...new Set(Object.values(RigThu.DONG_TAC).flatMap((names) => [...names, ...RigThu.STANCE]))];
}
function seed(value) { RigSVG.gieo(value); RigThu.gieo(value); }
const BUILT_IN_NAMES = {
  default: 'Default (plain adult)', vet: 'Veterinarian', surgeon: 'Surgeon', nurse: 'Nurse', doctor: 'Doctor with glasses',
  dog: 'Dog (golden puppy)', shiba: 'Dog (shiba)', cat: 'Cat (grey tabby)', orange_cat: 'Cat (orange tabby)', black_cat: 'Cat (black)',
  corgi: 'Dog (corgi)', poodle: 'Dog (poodle)', husky: 'Dog (husky)', black_dog: 'Dog (black)', white_cat: 'Cat (white)', calico: 'Cat (calico)',
  rabbit: 'Rabbit',
};
const displayName = (id, definition) => BUILT_IN_NAMES[id] || definition.ten || id;
function list() {
  return {
    people: Object.fromEntries(Object.entries(RigSVG.NHAN_VAT).map(([k, v]) => [k, displayName(k, v)])),
    pets: Object.fromEntries(Object.entries(RigThu.LOAI).map(([k, v]) => [k, displayName(k, v)])),
    personActions: [...RigSVG.DONG_TAC, ...RigSVG.DI_NGANG, ...RigSVG.STANCE, ...RigSVG.EXCHANGE, ...RigSVG.WITH_ITEM],
    anthropomorphicProfiles: Object.fromEntries(Object.keys(ANTHRO_PROFILES).map((key) => [key, anthroTemplate(key)])),
    anthropomorphicActions: [...new Set(Object.values(ANTHRO_PROFILES).flatMap((p) => p.actions))],
    petActions: Object.fromEntries(Object.entries(RigThu.DONG_TAC).map(([kind, names]) => [kind, [...names, ...RigThu.STANCE]])),
    expressions: Object.keys(RigSVG.EXPRESSIONS),
    props: [...PROP_KINDS],
    bakedConfigs: Object.keys(bakedConfigs),
    combos: Object.fromEntries(Object.entries(COMBOS).map(([name, value]) => [name, { params: value.params, about: value.about }])),
  };
}
const SPEECH_STEPS = ['speak', 'explain', 'speakCues', 'call'];
const SPEECH_SETTLE = 0.55;
const PAIR_39A = ['giveChange', 'takeChange', 'stampCard', 'takeCard'];      // đợt 39 A: đưa tiền thối / đóng dấu rồi đưa thẻ — cả nhóm `together` bắt đầu cùng lúc, đích là mỏ neo
const PAIR_SYNC = ['highFive', 'hug', 'patShoulder', 'whisper', 'hearWhisper', 'handOverBag', 'takeBag'];      // đợt 38 C: động tác hai người — cả nhóm `together` bắt đầu cùng lúc
PAIR_SYNC.push(...PAIR_39A);       // đợt 39 A
const LOOK_KEYS = ['headTurn', 'headPitch', 'headTilt'];
const LOOK_KEEP = ['lookAt', 'idle', 'mark', 'mood'];
const expandCombos = (stepList) => stepList.flatMap((step) => {
  if (typeof step === 'number') return [step];
  const [name, ...args] = Array.isArray(step) ? step : [step];
  return isCombo(name) && typeof name === 'string' ? expandCombos(expandCombo(name, args)) : [step];
});
function sequence(rig, stepList, { gap = 0.1, sampleRate = 60, breathe = true } = {}) {
  stepList = expandCombos(stepList);
  const source = gsap.timeline({ paused: true, defaults: { lazy: false } });
  const keys = Object.keys(rig.NGHI);
  const marked = !!(rig.m && typeof rig.m === 'object'), K = keys.length;
  const snapshot = () => { const values = keys.map((k) => rig.s[k]); if (marked) values.push(rig.m.kind, rig.m.a, rig.m.p); return values; };
  const restore = (values) => { keys.forEach((k, n) => { rig.s[k] = values[n]; }); if (marked && values.length > K) { rig.m.kind = values[K]; rig.m.a = values[K + 1]; rig.m.p = values[K + 2]; } };
  let at = 0, endState = snapshot(), firstFrame = null;
  const steps = [];
  for (const [stepIndex, step] of stepList.entries()) {
    if (typeof step === 'number') { at += step; continue; }
    const [name, ...args] = Array.isArray(step) ? step : [step];
    const next = stepList.slice(stepIndex + 1).find((later) => typeof later !== 'number');
    if (name === 'tapPhone' && next && (Array.isArray(next) ? next[0] : next) === 'showPhone' && !(args[1] && 'keep' in args[1])) {
      args[0] = args[0] === undefined ? 1.6 : args[0];
      args[1] = { ...(args[1] || {}), keep: true };
    }
    if (typeof rig[name] !== 'function') throw new Error(`[character] no action "${name}" (available: ${rig.actions.join(', ')})`);
    restore(endState);
    const randomState = [RigSVG.luuNgau(), RigThu.luuNgau()];
    const draft = rig[name](...args);
    draft.progress(1e-6); const startState = snapshot();
    draft.progress(1); endState = snapshot(); draft.progress(0); draft.kill();
    const releases = !LOOK_KEEP.includes(name) && LOOK_KEYS.some((key) => keys.includes(key) && Math.abs(startState[keys.indexOf(key)] || 0) > 1e-3);
    if (releases) for (const key of LOOK_KEYS) { const n = keys.indexOf(key); if (endState[n] === startState[n]) endState[n] = 0; }
    RigSVG.traNgau(randomState[0]); RigThu.traNgau(randomState[1]);
    restore(startState);
    if (!firstFrame) firstFrame = startState;
    if (releases) {
      source.to(rig.s, { headTurn: 0, headPitch: 0, headTilt: 0, nhinX: rig.NGHI.nhinX, nhinY: rig.NGHI.nhinY, matY: rig.NGHI.matY, duration: 0.35, ease: 'power2.inOut' }, at);
    }
    const child = rig[name](...args);
    child.paused(false);
    source.add(child, at);
    const entry = { name, start: +at.toFixed(3), duration: +child.duration().toFixed(3) };
    if ((name === 'mood' || name === 'mark') && (args[0] === null || args[0] === undefined)) entry.off = true;
    if (name === 'face' && args[0] && typeof args[0] === 'object') entry.target = args[0].live || args[0];
    if (SPEECH_STEPS.includes(name)) {
      const text = name === 'speakCues' ? (args[2] && args[2].text) || (args[0] && args[0].metadata && args[0].metadata.text) : args[0];
      if (typeof text === 'string' && text.trim()) entry.text = text.trim();
      entry.speech = Math.max(0, entry.duration - SPEECH_SETTLE);          // tiếng nói ngắn hơn bước đúng quãng "về chỗ"
      if (name === 'speakCues' && args[0] && args[0].metadata && args[0].metadata.soundFile) entry.sound = args[0].metadata.soundFile;
      if (name === 'speakCues') entry.cues = Array.isArray(args[0]) ? args[0] : (args[0] && args[0].mouthCues) || [];      // cho tools/peek.sh --mouth
    }
    steps.push(entry);
    at += child.duration() + gap;
  }
  const duration = Math.max(source.duration(), 1e-3), count = Math.ceil(duration * sampleRate) + 1;
  if (firstFrame) restore(firstFrame);
  const frames = [];
  const breath = keys.indexOf('tho'), sway = keys.indexOf('than'), breathing = breathe && breath >= 0 && duration > 1.5;
  const breathAt = (time) => {
    const fade = Math.min(1, time / 0.6, (duration - time) / 0.6);
    return { tho: fade * 0.7 * (0.5 - 0.5 * Math.cos(2 * Math.PI * time / 3.4)), than: sway >= 0 ? fade * 0.7 * Math.sin(2 * Math.PI * time / 5.6) : 0 };
  };
  for (let n = 0; n < count; n++) {
    rig.bakeTime = Math.min(duration, n / sampleRate); rig.bakeBreath = breathing ? breathAt(rig.bakeTime) : null;
    source.totalTime(rig.bakeTime, false); frames.push(snapshot());
  }
  delete rig.bakeTime; delete rig.bakeBreath;
  source.kill();
  if (breathing) {
    frames.forEach((frame, n) => {
      const extra = breathAt(Math.min(duration, n / sampleRate));
      frame[breath] = Math.min(1, frame[breath] + extra.tho);
      if (sway >= 0) frame[sway] += extra.than;
    });
  }
  const numeric = keys.map((k) => typeof rig.NGHI[k] === 'number');
  const lastPosition = duration * sampleRate;       // vị trí (tính bằng khung) của giây cuối cùng
  const show = (position) => {
    const p = Math.min(count - 1, Math.max(0, position)), lo = Math.min(count - 2, Math.floor(p)), hi = lo + 1;
    const span = hi === count - 1 ? Math.max(1e-9, lastPosition - lo) : 1, mix = Math.min(1, (p - lo) / span);
    const a = frames[lo], b = frames[hi];
    keys.forEach((k, n) => { rig.s[k] = numeric[n] ? a[n] + (b[n] - a[n]) * mix : a[n]; });
    if (marked) { rig.m.kind = a[K] || b[K]; rig.m.a = a[K + 1] + (b[K + 1] - a[K + 1]) * mix; rig.m.p = a[K + 2] + (b[K + 2] - a[K + 2]) * mix; }
    rig.apDung();
  };
  const playhead = { _frame: 0, get frame() { return this._frame; }, set frame(v) { this._frame = v; show(v); } };
  const timeline = gsap.timeline({ paused: true, defaults: { lazy: false } });
  timeline.to(playhead, { frame: lastPosition, duration, ease: 'none' }, 0);
  timeline.data = { type: 'character-sequence', character: rig.publicId || '', steps, rig };
  rig.lastSequence = timeline;                  // `shot(…, { time })` dùng chuỗi này để biết nhân vật đang ở đâu lúc ấy
  show(0);                                      // rig nằm sẵn ở đúng khung 0 của chuỗi
  return timeline;
}
function shot(scene, subject, kind = 'face', { duration = 0.6, ease = 'power2.inOut', fill = 0.82, centerY = 0.5, sequence: given, time, frame, avoid = null } = {}) {
  const elements = [].concat(scene || []).flatMap((item) => (typeof item === 'string' ? [...document.querySelectorAll(item)] : [item])).filter((item) => item && item.nodeType === 1);
  if (!elements.length) throw new Error('[character] shot(scene, …): scene must be a selector, an element, or an array of them — and match at least one element');
  const root = frame || elements[0].closest('[data-composition-id]') || elements[0].parentElement;
  const frameWidth = root.offsetWidth, frameHeight = root.offsetHeight;
  const place = (element) => {
    let x = 0, y = 0;
    for (let node = element; node && node !== root; node = node.offsetParent) { x += node.offsetLeft; y += node.offsetTop; }
    return { x, y };
  };
  let target = { x: 0, y: 0, scale: 1 }, subjects = [];
  if (kind !== 'wide') {
    const rigs = [].concat(subject || []);
    if (!rigs.length || rigs.some((rig) => !rig || typeof rig.shotBox !== 'function')) throw new Error(`[character] shot(scene, subject, "${kind}"): subject must be a rig (createCharacter / createPet …).rig, or an array of rigs`);
    const sequences = [].concat(given || []);
    const boxAt = (rig, index, boxKind) => {
      const actions = time === undefined ? null : sequences[index] || (sequences.length === 1 && rigs.length === 1 ? sequences[0] : null) || rig.lastSequence || null;
      const before = actions ? actions.time() : 0;
      if (actions) actions.time(Math.min(time, actions.duration()));
      const box = rig.shotBox(boxKind), shown = rig.s.mo > 0.5;
      if (actions) actions.time(before);
      const size = rig.constructor.KHUNG, host = place(rig.host), hostWidth = rig.host.offsetWidth, hostHeight = rig.host.offsetHeight;
      const unit = Math.min(hostWidth / size.w, hostHeight / size.h);
      const originX = host.x + (hostWidth - size.w * unit) / 2, originY = host.y + (hostHeight - size.h * unit) / 2;
      return { left: originX + box.x * unit, right: originX + (box.x + box.width) * unit, top: originY + box.y * unit, bottom: originY + (box.y + box.height) * unit, shown };
    };
    const frameFor = (shotKind) => {
    let left = Infinity, top = Infinity, right = -Infinity, bottom = -Infinity;
    rigs.forEach((rig, index) => {
      const box = boxAt(rig, index, shotKind);
      left = Math.min(left, box.left); right = Math.max(right, box.right); top = Math.min(top, box.top); bottom = Math.max(bottom, box.bottom);
    });
    const scale = Math.max(1, Math.min(8, fill * frameHeight / (bottom - top), (rigs.length > 1 ? 0.9 : 1.6) * frameWidth / (right - left)));
    const within = (value, size) => Math.min(0, Math.max(size - size * scale, value));
    const target = { x: within(frameWidth / 2 - (left + right) / 2 * scale, frameWidth), y: within(frameHeight * centerY - (top + bottom) / 2 * scale, frameHeight), scale };
    const crowded = [];
    for (const other of [].concat(avoid || [])) {
      if (rigs.includes(other) || typeof other.shotBox !== 'function') continue;
      const box = boxAt(other, -1, 'face');
      if (!box.shown) continue;
      { const hair = (box.right - box.left) * 0.25; box.left -= hair; box.right += hair; }
      const partly = (x) => { const a = box.left * scale + x, b = box.right * scale + x, seen = Math.min(frameWidth, b) - Math.max(0, a); return seen > 0.06 * (b - a) && seen < 0.94 * (b - a); };
      const overlapsY = box.bottom * scale + target.y > 0 && box.top * scale + target.y < frameHeight;
      const seenY = Math.min(frameHeight, box.bottom * scale + target.y) - Math.max(0, box.top * scale + target.y), tall = (box.bottom - box.top) * scale;
      const insideX = box.right * scale + target.x > 0 && box.left * scale + target.x < frameWidth;
      if (insideX && seenY > 0.06 * tall && seenY < 0.94 * tall) { crowded.push(other); continue; }
      if (!overlapsY || !partly(target.x)) continue;
      const shifted = within(target.x + ((box.left + box.right) / 2 > (left + right) / 2 ? frameWidth - (box.left * scale + target.x) + 6 : -(box.right * scale + target.x) - 6), frameWidth);
      const keepsSubject = left * scale + shifted >= 0 && right * scale + shifted <= frameWidth;
      if (keepsSubject && !partly(shifted)) target.x = shifted; else crowded.push(other);
    }
    return { target, crowded };
    };
    let framed = frameFor(kind);
    if (framed.crowded.length && kind === 'chest' && rigs.length === 1) { const tighter = frameFor('face'); if (!tighter.crowded.length) framed = tighter; }
    target = framed.target;
    const crowded = framed.crowded;
    if (crowded.length) return shot(scene, [...rigs, ...crowded], kind, { duration, ease, fill, centerY, time, frame, avoid });
    subjects = rigs;
  }
  const timeline = gsap.timeline({ paused: true, defaults: { lazy: false } });
  for (const element of elements) {
    const at = place(element);
    gsap.set(element, { transformOrigin: `${-at.x}px ${-at.y}px` });
    if (target.scale > 1) element.setAttribute('data-layout-allow-overflow', '');
    timeline.to(element, { ...target, duration: Math.max(duration, 0.001), ease: duration > 0 ? ease : 'none' }, 0);
  }
  timeline.data = { type: 'character-shot', kind, target, subjects };
  return timeline;
}
function captions(source, element, { fade = 0.15, hold = 0.3, speaker = false, follow = false, offsetY = 12, readable = true, maxChars = 0, avoid = true, cuts = [], limit = 0 } = {}) {
  if (!element || element.nodeType !== 1) throw new Error('[character] captions(source, element): element must be the DOM element that shows the text');
  const fromSteps = (steps, rig, shift = 0) => steps.filter((step) => step.text).map((step) => ({ start: step.start + shift, end: step.start + shift + (step.speech ?? step.duration), text: step.text, rig }));
  let lines;
  if (Array.isArray(source)) lines = source.map((line) => ({ ...line }));
  else if (source && Array.isArray(source.turns)) lines = source.turns.flatMap((turn) => fromSteps(turn.steps, turn.rig));
  else if (source && source.data && source.data.type === 'character-sequence') lines = fromSteps(source.data.steps, source.data.rig);
  else throw new Error('[character] captions(source, …): source must be a conversation(), a sequence(), or an array of { start, end, text }');
  lines = lines.filter((line) => line && typeof line.text === 'string' && line.end > line.start).sort((a, b) => a.start - b.start);
  if (maxChars > 0) lines = lines.flatMap((line) => {
    const parts = [];
    let rest = line.text.trim();
    while (rest.length > maxChars) {
      const head = rest.slice(0, maxChars + 1);
      let cut = -1;
      for (const marks of [/[.!?…]\s/g, /[;,]\s/g]) {
        for (const mark of head.matchAll(marks)) if (mark.index + 1 >= maxChars * 0.25) cut = mark.index + 1;
        if (cut > 0) break;
      }
      if (cut < 0) {
        const clause = rest.slice(maxChars).search(/[.!?…;,]\s/), span = clause < 0 ? rest.length : maxChars + clause + 1;
        const target = span / Math.ceil(span / maxChars);
        for (let at = head.indexOf(' '); at > 0; at = head.indexOf(' ', at + 1)) if (cut < 0 || Math.abs(at - target) < Math.abs(cut - target)) cut = at;
      }
      if (cut <= 0) cut = maxChars;
      parts.push(rest.slice(0, cut).trim()); rest = rest.slice(cut).trim();
    }
    if (rest) parts.push(rest);
    if (parts.length < 2) return [line];
    const total = parts.reduce((sum, part) => sum + part.length, 0), span = line.end - line.start;
    let at = line.start;
    return parts.map((text) => { const piece = { ...line, text, start: at, end: at + span * text.length / total }; at = piece.end; return piece; });
  });
  if (readable) lines.forEach((line, index) => {
    const words = line.text.trim().split(/\s+/).length, next = lines[index + 1], spoken = line.end;
    const wanted = line.start + Math.max(0.5 + 0.3 * words, next ? 0 : 3);
    line.end = Math.max(line.end, next ? Math.min(wanted, next.start - 2 * fade - hold) : wanted);
    const cut = cuts.filter((time) => time > spoken - 0.05 && time < line.end).sort((a, b) => a - b)[0];
    if (cut !== undefined) line.end = Math.max(spoken, cut - fade);
  });
  if (limit > 0) {
    lines = lines.filter((line) => line.start < limit).map((line) => ({ ...line, end: Math.min(line.end, limit) })).filter((line) => line.end > line.start);
  }
  if (!lines.length) throw new Error('[character] captions: no spoken text found — speak / explain take the text as their first argument; for speakCues pass { text } as the fourth item of the step');
  const label = (line) => ((speaker && line.rig ? `${list().people[line.rig.publicId] || line.rig.publicId || ''}: ` : '') + line.text).replace(/-/g, '\u2011');
  const slot = element.querySelector('[data-caption-text]') || element;
  if (follow) {
    const root = element.closest('[data-composition-id]') || element.offsetParent || element.parentElement;
    const place = (node) => { let x = 0, y = 0; for (let n = node; n && n !== root; n = n.offsetParent) { x += n.offsetLeft; y += n.offsetTop; } return { x, y }; };
    for (const line of lines) {
      if (!line.rig || typeof line.rig.shotBox !== 'function') continue;
      if (line.rig.host && line.rig.host.hasAttribute('data-set3d')) throw new Error('[character] captions({ follow: true }) is not available in a 3D set — the camera moves the speakers during a line. Use captions at a fixed place (follow: false)');
      const actions = line.rig.lastSequence, before = actions ? actions.time() : 0;
      if (actions) actions.time(Math.min((line.start + line.end) / 2, actions.duration()));
      const box = line.rig.shotBox('face');
      if (actions) actions.time(before);
      const size = line.rig.constructor.KHUNG, host = place(line.rig.host), unit = Math.min(line.rig.host.offsetWidth / size.w, line.rig.host.offsetHeight / size.h);
      line.x = host.x + (line.rig.host.offsetWidth - size.w * unit) / 2 + (box.x + box.width / 2) * unit;
      line.y = host.y + (line.rig.host.offsetHeight - size.h * unit) / 2 + box.y * unit - offsetY;
    }
  }
  if (avoid && !follow && source && Array.isArray(source.sequences)) {
    const root = element.closest('[data-composition-id]') || element.offsetParent || element.parentElement;
    const actors = source.sequences.map((item) => item && item.data && item.data.rig).filter((rig) => rig && rig.el && rig.el.dau);
    const reels = [...source.sequences, source.camera].filter(Boolean), before = reels.map((reel) => reel.time());
    const wasText = slot.textContent, wasOpacity = element.style.opacity;
    element.style.translate = 'none';
    for (const line of lines) {
      slot.textContent = label(line);
      const frame = root.getBoundingClientRect(), box = element.getBoundingClientRect(), ratio = frame.height / (root.offsetHeight || frame.height) || 1;
      const headsAt = (time) => {
        reels.forEach((reel) => reel.time(Math.max(0, Math.min(time, reel.duration()))));
        const found = [];
        for (const rig of actors) { if (rig.s.mo < 0.5) continue; const head = rig.el.dau.getBoundingClientRect(); if (head.width > 0 && head.right > frame.left && head.left < frame.right) found.push(head); }
        return found;
      };
      const pad = 6 * ratio, over = (list, shift) => list.some((head) => head.right > box.left - pad && head.left < box.right + pad && head.bottom > box.top + shift - pad && head.top < box.bottom + shift + pad);
      const settle = Math.min(line.start + 0.4, (line.start + line.end) / 2), leadTimes = [];
      for (let time = line.start - fade; time < settle; time += 0.08) leadTimes.push(time);
      const leadHeads = leadTimes.map(headsAt), lead = leadHeads.flat(), during = [settle, (line.start + line.end) / 2, line.end - 0.1].flatMap(headsAt);
      const hits = (shift) => over(lead, shift) || over(during, shift);
      if (!hits(0)) continue;
      const portrait = frame.height > frame.width, step = frame.height * 0.02;
      const low = frame.top + frame.height * (portrait ? 0.12 : 0.06), high = frame.bottom - frame.height * (portrait ? 0.22 : 0.06);
      for (let n = 1; n <= 22 && line.shift === undefined; n++) for (const shift of [n * step, -n * step]) {
        if (box.top + shift < low || box.bottom + shift > high || hits(shift)) continue;
        line.shift = shift / ratio; break;
      }
      if (line.shift === undefined && !over(during, 0)) {
        let clear = leadTimes.length;
        while (clear > 0 && !over(leadHeads[clear - 1], 0)) clear--;
        const wait = (clear < leadTimes.length ? leadTimes[clear] : settle) + fade - line.start;
        if (wait > 0 && wait <= Math.min(1, (line.end - line.start) / 2)) line.start += wait;
      }
    }
    reels.forEach((reel, index) => reel.time(before[index]));
    slot.textContent = wasText; element.style.opacity = wasOpacity;
  }
  const total = lines[lines.length - 1].end + hold + fade;
  let shown = null;
  const show = (time) => {
    const line = [...lines].reverse().find((item) => time >= item.start - fade && time <= item.end + hold + fade) || null;
    if (line !== shown) {
      shown = line;
      if (line) {
        slot.textContent = label(line);
        if (follow && line.x !== undefined) { element.style.left = `${line.x.toFixed(1)}px`; element.style.top = `${line.y.toFixed(1)}px`; element.style.transform = 'translate(-50%, -100%)'; }
        else if (!follow && avoid) element.style.translate = line.shift ? `0 ${line.shift.toFixed(1)}px` : 'none';
      }
    }
    const opacity = !line ? 0 : Math.max(0, Math.min(1, (time - (line.start - fade)) / fade, (line.end + hold + fade - time) / fade));
    element.style.opacity = opacity.toFixed(3);
  };
  const playhead = { _time: 0, get time() { return this._time; }, set time(value) { this._time = value; show(value); } };
  const timeline = gsap.timeline({ paused: true, defaults: { lazy: false } });
  timeline.to(playhead, { time: total, duration: total, ease: 'none' }, 0);
  timeline.data = { type: 'character-captions', lines: lines.map(({ start, end, text, rig, shift }) => ({ start, end, text, character: rig ? rig.publicId || '' : '', shift: shift || 0 })) };
  show(0);
  return timeline;
}
function conversation(turnList, { gap = 0.25, waiting = true, stepGap = 0.1, camera = null, leadIn = 0.6, overlap = true } = {}) {
  if (!Array.isArray(turnList) || !turnList.length) throw new Error('[character] conversation(turns): turns must be a non-empty array of [rig, ...steps]');
  const cast = new Map();                                  // rig → { steps: danh sách bước đang dựng, end: giờ kết thúc hiện tại }
  const part = (rig) => {
    if (!cast.has(rig)) { const keys = Object.keys(rig.NGHI); cast.set(rig, { steps: [], end: 0, used: false, keys, initial: keys.map((k) => rig.s[k]), centre: undefined }); }
    return cast.get(rig);
  };
  const restore = (rig) => { const mine = cast.get(rig); mine.keys.forEach((k, n) => { rig.s[k] = mine.initial[n]; }); };
  const anchor = (target) => {
    const known = cast.get(target), x = known && known.centre !== undefined ? known.centre : target.centerX();
    return { centerX: () => x, publicId: target.publicId, live: target };
  };
  const measure = (rig, steps) => {
    restore(rig);
    const draft = sequence(rig, steps, { gap: stepGap, sampleRate: 4 });
    draft.time(draft.duration());
    const data = { duration: draft.duration(), steps: draft.data.steps, centre: rig.centerX() };
    draft.kill(); restore(rig);
    return data;
  };
  const turns = [];
  const opening = (entry) => { const turn = entry && entry.turn ? entry.turn : entry; return turn && Array.isArray(turn.together) ? turn.together.map(opening).flat() : [Array.isArray(turn) ? turn[1] : null]; };
  const firstEntry = turnList[0];
  const firstAbsoluteAt = !!firstEntry && typeof firstEntry.at === 'number';
  const speaksFirst = !firstAbsoluteAt && opening(firstEntry).some((step) => SPEECH_STEPS.includes(Array.isArray(step) ? step[0] : step));
  let clock = firstAbsoluteAt ? 0 : (speaksFirst ? leadIn : 0);
  let lastLine = null;                                     // câu nói kết thúc lượt trước: { rig, start }
  turnList.forEach((entry, index) => {
    const override = entry && !Array.isArray(entry) && 'shot' in entry ? entry.shot : undefined;
    const absoluteAt = entry && !Array.isArray(entry) && typeof entry.at === 'number' ? Math.max(0, entry.at) : null;
    if (entry && !Array.isArray(entry) && Array.isArray(entry.turn)) entry = entry.turn;
    const parallel = entry && !Array.isArray(entry) && Array.isArray(entry.together) ? entry.together : [entry];
    let begin = absoluteAt !== null ? absoluteAt : clock;
    if (overlap && absoluteAt === null && lastLine && parallel.length === 1) {
      const only = parallel[0] && !Array.isArray(parallel[0]) && Array.isArray(parallel[0].turn) ? parallel[0].turn : parallel[0];
      const names = Array.isArray(only) ? only.slice(1).map((step) => (Array.isArray(step) ? step[0] : step)) : [];
      if (names[0] === 'enter' && !names.some((name) => SPEECH_STEPS.includes(name)) && only[0] !== lastLine.rig) begin = Math.max(lastLine.start + 0.5, clock - 1.2);
    }
    const synced = (turn) => { const steps = turn && !Array.isArray(turn) && Array.isArray(turn.turn) ? turn.turn : turn; return Array.isArray(steps) && steps.slice(1).some((step) => Array.isArray(step) && PAIR_SYNC.includes(step[0])); };
    if (absoluteAt === null && parallel.length > 1 && parallel.some(synced)) {
      for (const turn of parallel) {
        const rig = (turn && !Array.isArray(turn) && Array.isArray(turn.turn) ? turn.turn : turn)[0], known = rig && cast.get(rig);
        if (known && known.used) begin = Math.max(begin, known.end + stepGap);
      }
    }
    const moved = [];
    let finish = begin, spokeLast = null;
    for (let turn of parallel) {
      let own = override;
      if (turn && !Array.isArray(turn) && Array.isArray(turn.turn)) { if ('shot' in turn) own = turn.shot; turn = turn.turn; }
      if (!Array.isArray(turn) || !turn[0] || typeof turn[0].shotBox !== 'function' || turn.length < 2) throw new Error(`[character] conversation: turn ${index + 1} must be [rig, ...steps], { turn: [rig, ...steps], shot }, or { together: [ …such turns ] }`);
      const [rig, ...written] = turn, mine = part(rig);
      const steps = written.map((step) => (Array.isArray(step) && ['face', 'handOver', 'take', 'stroke', 'handshake', 'handOverPet', 'takePet', 'highFive', 'hug', 'patShoulder', 'whisper', 'hearWhisper', 'handOverBag', 'takeBag'].includes(step[0]) && step[1] && step[1] !== rig && typeof step[1].centerX === 'function' && !step[1].live
        ? [step[0], anchor(step[1]), ...step.slice(2)] : step));
      steps.forEach((step, n) => { if (Array.isArray(step) && PAIR_39A.includes(step[0]) && step[1] && step[1] !== rig && typeof step[1].centerX === 'function' && !step[1].live) steps[n] = [step[0], anchor(step[1]), ...step.slice(2)]; });
      const first = !mine.used, lead = first ? 0 : stepGap;       // sau mỗi bước `sequence` tự chèn `stepGap`
      let wait = begin - mine.end - lead;
      if (wait < 0) wait = 0;
      if (waiting && absoluteAt === null && wait > 0.8 && typeof rig.idle === 'function') {
        mine.steps.push(['idle', +(wait - 0.3).toFixed(3)]);
        mine.end = measure(rig, mine.steps).duration; mine.used = true;
        wait = begin - mine.end - stepGap;
      }
      if (wait > 1e-4) mine.steps.push(+wait.toFixed(4));
      const from = mine.steps.length;
      mine.steps.push(...steps);
      const measured = measure(rig, mine.steps), real = measured.steps.slice(measured.steps.length - steps.filter((step) => typeof step !== 'number').length);
      mine.end = measured.duration; mine.used = true;
      moved.push([mine, measured.centre]);
      const last = real[real.length - 1];
      finish = Math.max(finish, mine.end - (overlap && last && SPEECH_STEPS.includes(last.name) ? SPEECH_SETTLE : 0));
      spokeLast = last && SPEECH_STEPS.includes(last.name) ? { rig, start: last.start } : null;
      turns.push({ rig, character: rig.publicId || '', start: real.length && typeof steps[0] !== 'number' ? real[0].start : begin, end: mine.end, steps: real, shot: own });
    }
    for (const [mine, centre] of moved) mine.centre = centre;
    clock = Math.max(clock, finish + gap);                   // lượt vào sớm không được kéo đồng hồ chung lùi lại
    lastLine = parallel.length === 1 ? spokeLast : null;
  });
  const entries = [...cast.entries()], baked = new Map();
  for (const [rig, mine] of [...entries].sort((p, q) => (typeof p[0].follow === 'function' ? 0 : 1) - (typeof q[0].follow === 'function' ? 0 : 1))) {
    restore(rig); baked.set(rig, sequence(rig, mine.steps, { gap: stepGap }));
  }
  const sequences = entries.map(([rig]) => baked.get(rig));
  const rigs = [...cast.keys()];
  const duration = Math.max(...sequences.map((item) => item.duration()));
  let cameraTimeline = null;
  if (camera) {
    const setup = Array.isArray(camera) || typeof camera === 'string' || camera.nodeType ? { scene: camera } : camera;
    const { scene, kind = 'chest', duration: move = 0.6, lead = 0.25, wide = true, fill, centerY } = setup;
    const framing = { ...(fill !== undefined ? { fill } : {}), ...(centerY !== undefined ? { centerY } : {}) };
    cameraTimeline = gsap.timeline({ paused: true });
    let aimed = null, lastWords = 0;                              // đang ngắm ai / gì; lời cuối cùng kết thúc lúc nào
    let inFrame = [];                                             // các nhân vật mà cảnh quay hiện tại đang ôm
    for (const turn of turns) {
      const spoken = turn.steps.filter((step) => SPEECH_STEPS.includes(step.name));
      const from = spoken.length ? spoken[0].start : turn.start, until = spoken.length ? spoken[spoken.length - 1].start + spoken[spoken.length - 1].speech : turn.end;
      if (spoken.length) lastWords = Math.max(lastWords, until);
      const crossing = turn.steps.find((step) => ['enter', 'exit', 'walk', 'walkForward', 'walkAway'].includes(step.name));
      const goWide = (at) => { cameraTimeline.add(shot(scene, null, 'wide', { duration: move }).paused(false), Math.max(0, at - lead)); aimed = 'wide'; inFrame = []; };
      const walksFirst = crossing && (!spoken.length || crossing.start <= from);
      if (walksFirst && turn.shot === undefined && aimed && aimed !== 'wide') goWide(crossing.start);
      const reaching = turn.steps.find((step) => ['handOver', 'take', 'stroke', 'write', 'handshake', 'highFive', 'hug', 'patShoulder', 'whisper', 'hearWhisper', 'handOverBag', 'takeBag'].includes(step.name));
      if (reaching && !spoken.length && turn.shot === undefined && aimed && aimed !== 'wide') goWide(reaching.start);
      if (!spoken.length && turn.shot === undefined) {
        if (aimed && aimed !== 'wide' && !inFrame.includes(turn.rig)) {
          cameraTimeline.add(shot(scene, null, 'wide', { duration: move }).paused(false), Math.max(0, turn.start - lead));
          aimed = 'wide'; inFrame = [];
        }
        continue;
      }
      if (turn.shot === false) continue;
      const choice = turn.shot === undefined ? {} : typeof turn.shot === 'string' ? { kind: turn.shot } : Array.isArray(turn.shot) || (turn.shot && turn.shot.shotBox) ? { subject: turn.shot } : turn.shot;
      const shotKind = choice.kind || kind, subject = choice.subject || turn.rig;
      const key = shotKind === 'wide' ? 'wide' : [].concat(subject).map((rig) => rigs.indexOf(rig)).join('+') + ':' + shotKind;
      if (key !== aimed) {
        const at = Math.max(0, from - lead);
        cameraTimeline.add(shot(scene, shotKind === 'wide' ? null : subject, shotKind, { time: Math.min(from + 0.5, until), duration: move, ...framing, avoid: rigs }).paused(false), at);
        const made = cameraTimeline.getChildren(false, false, true).pop();
        aimed = key; inFrame = shotKind === 'wide' ? [] : (made && made.data && made.data.subjects) || [].concat(subject);
      }
      lastWords = Math.max(lastWords, until);
      if (crossing && !walksFirst && turn.shot === undefined && aimed !== 'wide') goWide(crossing.start);
      if (reaching && reaching.start >= until - 0.05 && turn.shot === undefined && aimed !== 'wide') goWide(reaching.start);
    }
    if (wide && aimed && aimed !== 'wide') cameraTimeline.add(shot(scene, null, 'wide', { duration: move }).paused(false), lastWords + 0.3);
  }
  return {
    sequences, turns, duration, camera: cameraTimeline, rigs,
    of: (rig) => sequences[rigs.indexOf(rig)] || null,
    addTo(timeline, at = 0) {
      for (const item of sequences) timeline.add(item.paused(false), at);
      if (cameraTimeline) timeline.add(cameraTimeline.paused(false), at);
      return timeline;
    },
  };
}
dangKyDau(RigSVG, 'vet');
const ANTHRO_BUILTIN_IDS = Object.fromEntries(Object.keys(ANTHRO_PROFILES).map((profile) => [profile, `qa_anthro_${profile}`]));
for (const [profile, id] of Object.entries(ANTHRO_BUILTIN_IDS)) {
  RigSVG.dangKy(id, anthroDefinition(profile, kit.outfits.tee, definitionToInternal));
}
for (const record of V2_ANTHRO_RECORDS) {
  if (!/^[a-z][a-z0-9_]{0,63}$/.test(record.id || '')) throw new Error(`[anthro] invalid custom id ${record.id}`);
  if (RigSVG.NHAN_VAT[record.id]) continue;                  // built-in QA IDs are already registered
  const profile = record.geometryProfile || record.profile || 'capybara';
  RigSVG.dangKy(record.id, anthroDefinition(profile, kit.outfits[record.outfit] || kit.outfits.tee, definitionToInternal));
}
for (const character of CUSTOM_CHARACTERS) registerCharacter(character);
return { VERSION, GLOBAL_NAME, kit, validateConfig, registerCharacter, __setBakedConfigs, applyConfig, createCharacter, createPet, createAnthropomorphic, assertAnthropomorphicAction, petTemplate, characterCapabilities, seed, list, sequence, shot, captions, conversation, ANTHRO_BUILTIN_IDS, RigSVG, RigThu, createProp, createSet, OVERVIEW, CAMERA_LIMITS, COMBOS, combo, expandCombo, anthroTemplate };
})();
__m['runtime/index.js'].__setBakedConfigs({"elder_man": {"proportions": {"headSize": 1.34, "neckDrop": 16, "torsoScale": 0.9, "legScale": 0.62}, "arms": {"upperArmLength": 1.0, "forearmLength": 0.78, "armThickness": 0.88, "handSize": 0.95, "restUpperArm": 10, "restForearm": -84}, "legs": {"thighLength": 1.22, "shinLength": 1.12, "legThickness": 0.98, "legGap": 14, "footSize": 1}, "posture": {"stoop": 0.55}, "faceShape": {"widestY": -7, "jawSquareness": -0.25}, "brows": {"halfLength": 10.5, "thickness": 2.6, "arch": 1.4, "taper": 0.5, "slant": -4}}, "elder_woman": {"proportions": {"headSize": 1.34, "neckDrop": 16, "torsoScale": 0.9, "legScale": 0.62}, "arms": {"upperArmLength": 1.0, "forearmLength": 0.78, "armThickness": 0.88, "handSize": 0.95, "restUpperArm": 8, "restForearm": -10}, "legs": {"thighLength": 1.22, "shinLength": 1.12, "legThickness": 0.98, "legGap": 14, "footSize": 1}, "posture": {"stoop": 0.6, "skirtLength": 1.4, "skirtFlare": 5}, "faceShape": {"widestY": -7, "jawSquareness": -0.25}, "brows": {"halfLength": 10.5, "thickness": 2.6, "arch": 1.4, "taper": 0.5, "slant": -4}}, "father": {"proportions": {"headSize": 1.24, "neckDrop": 5, "torsoScale": 1.0, "legScale": 0.88}, "arms": {"upperArmLength": 1.02, "forearmLength": 0.92, "armThickness": 0.92, "handSize": 1.0, "restUpperArm": 14, "restForearm": -72}, "legs": {"thighLength": 1.22, "shinLength": 1.15, "legThickness": 1.0, "legGap": 14, "footSize": 1}, "faceShape": {"halfWidth": 49, "crownHeight": 54, "chinLength": 58, "jawSquareness": 0.42, "chinWidth": 0.92}, "brows": {"halfLength": 11.2, "thickness": 3.6, "arch": 1.3, "taper": 0.3, "slant": 2}, "features": {"eyeSize": 0.86, "noseSize": 1.12, "mouthWidth": 1.4}}, "mother": {"proportions": {"headSize": 1.22, "neckDrop": 5, "torsoScale": 0.96, "legScale": 0.9}, "arms": {"upperArmLength": 0.98, "forearmLength": 0.88, "armThickness": 0.78, "handSize": 0.92, "restUpperArm": 9, "restForearm": -10}, "legs": {"thighLength": 1.2, "shinLength": 1.16, "legThickness": 0.92, "legGap": 13, "footSize": 0.95}, "faceShape": {"halfWidth": 47, "crownHeight": 56, "chinLength": 58, "jawSquareness": -0.22, "chinWidth": 0.82}, "brows": {"halfLength": 10.2, "thickness": 2.4, "arch": 3.4, "taper": 0.5, "slant": -1}, "features": {"eyeSize": 1.02, "noseSize": 0.92, "mouthWidth": 1.42}}, "qa_anthro_capybara": {"colors": {"skin": "#876442", "skinShadow": "#63472e", "hair": "#63472e", "hairHighlight": "#a98258", "top": "#4a6b78", "topShadow": "#39515c", "trousers": "#4b4438", "shoes": "#3d352b", "accent": "#b98452", "lips": "#70483c", "iris": "#241a12", "brows": "#63472e", "fur": "#876442", "furLight": "#a98258", "furDark": "#63472e", "nose": "#39291f", "earInner": "#c08e79"}, "proportions": {"headSize": 1.24, "torsoScale": 0.94, "legScale": 0.92, "neckDrop": 10}, "arms": {"upperArmLength": 1.02, "forearmLength": 0.82, "armThickness": 0.88, "handSize": 1.05}, "legs": {"thighLength": 1.18, "shinLength": 1.08, "legThickness": 1.12, "legGap": 15, "footSize": 1.08}, "features": {"eyeSize": 1.05, "mouthWidth": 1.65}}, "u_animal_m53_qa1": {"colors": {"fur": "#7a4b2a", "furLight": "#f6e2c8", "nose": "#241a1c", "iris": "#3b2418"}, "shape": {"headSize": 1.2, "tailLength": 1.3}}, "u_animal_m54_qa1": {"colors": {"fur": "#778899"}, "shape": {"headSize": 1.1}}, "u_anthro_m581_a": {"colors": {"skin": "#8a6643", "skinShadow": "#63472e", "hair": "#63472e", "hairHighlight": "#b48c60", "top": "#315f78", "topShadow": "#274c60", "trousers": "#4b4438", "shoes": "#3d352b", "accent": "#c99652", "lips": "#70483c", "iris": "#241a12", "brows": "#63472e", "fur": "#8a6643", "furLight": "#b48c60", "furDark": "#63472e", "nose": "#39291f", "earInner": "#c08e79"}, "proportions": {"headSize": 1.28, "torsoScale": 0.92, "legScale": 0.9, "neckDrop": 12}, "arms": {"upperArmLength": 1.02, "forearmLength": 0.82, "armThickness": 0.88, "handSize": 1.05}, "legs": {"thighLength": 1.18, "shinLength": 1.08, "legThickness": 1.12, "legGap": 15, "footSize": 1.08}, "features": {"eyeSize": 1.08, "mouthWidth": 1.7}}, "u_anthro_m581_b": {"colors": {"skin": "#9c7b57", "skinShadow": "#71543a", "hair": "#71543a", "hairHighlight": "#c7a276", "top": "#7b4d62", "topShadow": "#5f3a4a", "trousers": "#3f4649", "shoes": "#332d29", "accent": "#d8a66a", "lips": "#805547", "iris": "#2a1c12", "brows": "#71543a", "fur": "#9c7b57", "furLight": "#c7a276", "furDark": "#71543a", "nose": "#433024", "earInner": "#cf9a8a"}, "proportions": {"headSize": 1.2, "torsoScale": 1.0, "legScale": 0.95, "neckDrop": 8}, "arms": {"upperArmLength": 0.98, "forearmLength": 0.86, "armThickness": 0.9, "handSize": 1.02}, "legs": {"thighLength": 1.14, "shinLength": 1.05, "legThickness": 1.08, "legGap": 14, "footSize": 1.05}, "features": {"eyeSize": 1.16, "mouthWidth": 1.6}}, "u_character_15f55ff6": {"proportions": {"headSize": 1.37, "neckDrop": 9, "torsoScale": 0.94, "legScale": 0.68}, "arms": {"upperArmLength": 1.09, "forearmLength": 0.7, "armThickness": 0.68, "handSize": 0.95, "restUpperArm": 19, "restForearm": -97}, "legs": {"thighLength": 1.4, "shinLength": 1.25, "legThickness": 1, "legGap": 14, "footSize": 1}}, "u_human_m54_qa1": {}, "young_man": {"proportions": {"headSize": 1.2, "neckDrop": 4, "torsoScale": 0.96, "legScale": 0.9}, "arms": {"upperArmLength": 1.04, "forearmLength": 0.92, "armThickness": 0.8, "handSize": 0.95, "restUpperArm": 15, "restForearm": -70}, "legs": {"thighLength": 1.22, "shinLength": 1.18, "legThickness": 0.9, "legGap": 14, "footSize": 1}, "faceShape": {"halfWidth": 46, "crownHeight": 56, "chinLength": 60, "jawSquareness": 0.1, "chinWidth": 0.88}, "brows": {"halfLength": 11, "thickness": 3.1, "arch": 2.1, "taper": 0.4, "slant": 3}}, "young_woman": {"proportions": {"headSize": 1.18, "neckDrop": 3, "torsoScale": 0.92, "legScale": 0.94}, "arms": {"upperArmLength": 0.96, "forearmLength": 0.86, "armThickness": 0.72, "handSize": 0.9, "restUpperArm": 8, "restForearm": -10}, "legs": {"thighLength": 1.26, "shinLength": 1.2, "legThickness": 0.86, "legGap": 13, "footSize": 0.92}, "faceShape": {"halfWidth": 45, "crownHeight": 57, "chinLength": 60, "jawSquareness": -0.35, "chinWidth": 0.7}, "brows": {"halfLength": 10, "thickness": 2.2, "arch": 4.2, "taper": 0.55, "slant": -1}, "features": {"eyeSize": 1.08, "noseSize": 0.9, "mouthWidth": 1.36}}});
return __m['runtime/index.js'];
})();

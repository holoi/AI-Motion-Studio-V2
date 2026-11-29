// v2-adapter.js — MỘT adapter data-driven cho mọi nhân vật V2 (preset + user).
// Không vẽ hình, không định nghĩa animation, không có hàm riêng cho từng nhân vật.
// Mọi lựa chọn đều đi qua kit/outfits/hair/parts/bodies có sẵn của runtime 0.81.0.
// Bộ số tỉ lệ nằm ở configs/<id>.json và được tools/build.py nướng vào bundle.
import RECORDS from './v2-records.js';

const PART_KEYS = ['roundGlasses', 'shortBeard', 'moustache', 'wrinkles', 'apronBib', 'cup', 'clipboard', 'phone', 'syringe', 'pills', 'leash', 'bag', 'card', 'stampcard', 'cash'];
const HAIR_KEYS = ['crop', 'sidePart', 'bob', 'long', 'ponytail', 'bun', 'pigtails', 'curly', 'spiky', 'tufts', 'bald'];
const OUTFIT_KEYS = ['scrubs', 'pawTunic', 'coat', 'plainCoat', 'tee', 'shirt', 'dress', 'hoodie', 'suit'];
const BODY_KEYS = ['child', 'teen', 'adult', 'tall', 'stocky'];
const FACE_EXTRA_KEYS = ['roundGlasses', 'wrinkles', 'apronBib'];

function makeDefine(record) {
  return (base, kit) => {
    const d = record.definition || {};
    const out = { ...base };

    // Trang phục/dáng/tóc dựng sẵn — chỉ trải bảng có sẵn của runtime, không vẽ SVG mới.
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

    // Khoá màu công khai đã được server validate theo runtime/schema.js trước khi ghi file.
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

// Builder preview cần đăng ký một bản tạm từ dữ liệu chưa lưu — dùng chung define() này,
// không sinh hàm render riêng. `register` được truyền vào để tránh import vòng tròn.
export function registerV2(record, register, id = record.id) {
  if (record.type === 'animal') throw new Error(`[v2] ${record.id}: animal records use createPet(), not the human adapter`);
  register({ id, base: record.base || 'default', define: makeDefine(record) });
  return id;
}

// Animal records are data-only snapshots: their `baseSpecies` must be passed to
// createPet(). They intentionally have no human define() entry.
export default RECORDS.filter((record) => record.type !== 'animal').map((record) => ({
  id: record.id,
  base: record.base || 'default',
  define: makeDefine(record),
}));

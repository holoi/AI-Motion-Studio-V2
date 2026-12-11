
import { shell, api, post, put, esc, status, note, mount, mountPet, setView, play, pngOf, stopRigTimeline } from './shared.js';
import { registerV2 } from '../characters/v2-adapter.js';
import { CONFIG_GROUPS, PET_SHAPE_KEYS } from '../runtime/schema.js';
import { petTemplate, registerCharacter, createAnthropomorphic, anthroTemplate } from '../runtime/index.js';
import RECORDS from '../characters/v2-records.js';

shell('builder.html');
const $ = (id) => document.getElementById(id);
const OUTFITS = ['', 'scrubs', 'pawTunic', 'coat', 'plainCoat', 'tee', 'shirt', 'dress', 'hoodie', 'suit'];
const HAIRS = ['', 'crop', 'sidePart', 'bob', 'long', 'ponytail', 'bun', 'pigtails', 'curly', 'spiky', 'tufts', 'bald'];
const BODIES = ['', 'child', 'teen', 'adult', 'tall', 'stocky'];
const EXTRAS = [['roundGlasses', 'Kính'], ['wrinkles', 'Nếp nhăn'], ['apronBib', 'Tạp dề']];
const SLIDERS = [
  ['proportions', 'headSize', 0.9, 1.9, 0.01], ['proportions', 'neckDrop', -5, 26, 1],
  ['proportions', 'torsoScale', 0.7, 1.2, 0.01], ['proportions', 'legScale', 0.5, 1.1, 0.01],
  ['arms', 'upperArmLength', 0.6, 1.3, 0.01], ['arms', 'forearmLength', 0.55, 1.2, 0.01],
  ['arms', 'armThickness', 0.5, 1.5, 0.01], ['legs', 'legThickness', 0.6, 1.6, 0.01],
  ['posture', 'stoop', 0, 1, 0.05], ['restPose', 'smile', -1, 1, 0.05], ['restPose', 'mouthOpen', 0, 1, 0.05],
  ['faceShape', 'halfWidth', 40, 58, 1],
  ['faceShape', 'jawSquareness', -0.6, 1, 0.05], ['brows', 'arch', 0, 6, 0.1],
  ['features', 'eyeSize', 0.7, 1.3, 0.02], ['features', 'mouthWidth', 1, 2, 0.02],
];
const COLOR_KEYS = [['skin', 'Da'], ['skinShadow', 'Da tối'], ['hair', 'Tóc'], ['hairHighlight', 'Tóc sáng'],
  ['top', 'Áo'], ['topShadow', 'Áo tối'], ['trousers', 'Quần'], ['shoes', 'Giày'], ['accent', 'Nhấn'], ['lips', 'Môi'], ['iris', 'Mắt'], ['brows', 'Mày']];
const PET_COLOR_LABELS = { fur: 'Lông chính', furLight: 'Lông sáng', furDark: 'Lông tối', stripes: 'Vằn / đốm',
  nose: 'Mũi', iris: 'Mắt', collar: 'Vòng cổ', tag: 'Thẻ', earInner: 'Tai trong', patches: 'Mảng màu' };
const PET_ACTIONS = ['idle', 'walk', 'sit', 'lieDown', 'sleep', 'wagTail', 'bark', 'eat', 'drink', 'playBow', 'groomFace', 'binky'];
const ACTIONS = ['idle', 'wave', 'nod', 'speak', 'point', 'cheer'];
let profiles = [], profileById = new Map(), catalog = null, usersRes = null, record = null, rig = null;
let mode = 'human', dirty = true, view = 'body', previewNo = 0, zoom = 1, templates = new Map();
// M5.4 — animal dials come from the exported species config schema, not a hard-coded list.
let capabilities = new Map();
function schemaFor(species) {
  const cap = capabilities.get(species) || {};
  return {
    colors: cap.configSchema?.colors || Object.keys(cap.colors || {}),
    shape: cap.configSchema?.shape || Object.keys(cap.shapeRanges || {}),
    ranges: cap.shapeRanges || {},
    wear: cap.wear || [],
    actions: cap.actions || [],
    expressions: cap.expressions || [],
  };
}

function blank() {
  return { name: '', group: 'Người dùng', base: 'default',
    definition: { outfit: 'tee', hair: 'crop', colors: { skin: '#f2cdb0', hair: '#33261e', top: '#f6f7f9', topShadow: '#c9d0d9', trousers: '#2b3f63', shoes: '#22262e', accent: '#2b3f63', lips: '#a8695d', iris: '#2e1f14', brows: '#33261e' }, restPose: { smile: 0.6, mouthOpen: 0.1 } },
    config: {} };
}

function animalBlank(species = 'dog') {
  const template = templates.get(species);
  if (!template) throw new Error('Base species không hợp lệ: ' + species);
  return { type: 'animal', name: '', group: 'Động vật', base: species, baseSpecies: species, version: 1, configVersion: 1,
    wear: [], config: { colors: { ...template.colors }, shape: { ...template.shape } } };
}

const ANTHRO_COLOR_KEYS = [['fur', 'Màu lông'], ['furLight', 'Màu lông sáng'], ['furDark', 'Màu lông tối'], ['top', 'Trang phục'], ['iris', 'Màu mắt']];
const ANTHRO_SLIDERS = [['headSize', 'Kích thước đầu', 0.9, 1.6, 0.01], ['torsoScale', 'Tỷ lệ thân', 0.75, 1.2, 0.01], ['legScale', 'Tỷ lệ chân', 0.6, 1.15, 0.01], ['eyeSize', 'Kích thước mắt', 0.7, 1.4, 0.02]];

function anthroBlank(profile = 'capybara') {
  const template = anthroTemplate(profile);
  return { type: 'anthropomorphic', characterType: 'anthropomorphic', rigFamily: 'humanoid_compatible',
    geometryProfile: profile, version: 1, configVersion: 1, name: '', group: 'Động vật nhân hóa',
    outfit: 'tee', config: { colors: {}, proportions: {}, features: {} }, template };
}

function setDirty(value) {
  dirty = value;
  $('dirtyState').innerHTML = value ? '<span class="dirty-dot"></span>Chưa lưu' : '<span class="clean-dot"></span>Đã lưu';
  $('saveBtn').textContent = value ? 'Lưu vào thư viện' : 'Đã lưu · Lưu lại';
}

function options(el, values, selected) {
  el.innerHTML = values.map((v) => `<option value="${esc(v[0])}" ${v[0] === selected ? 'selected' : ''}>${esc(v[1] || v[0] || '— không đổi —')}</option>`).join('');
}

async function init() {
  let profileData;
  [catalog, profileData, usersRes] = await Promise.all([
    fetch('/v2/data/catalog.json').then((r) => r.json()),
    fetch('/v2/data/body-profiles.json').then((r) => r.json()),
    api('/characters'),
  ]);
  profiles = profileData.profiles || profileData;
  profileById = new Map(profiles.map((p) => [p.id, p]));
  for (const pet of catalog.pets || []) templates.set(pet.id, petTemplate(pet.id));
  for (const [id, cap] of Object.entries(catalog.petCapabilities || {})) capabilities.set(id, cap);
  options($('base'), [['default', 'default'], ...catalog.people.filter((p) => p.id !== 'default').map((p) => [p.id, p.name])], 'default');
  options($('species'), (catalog.pets || []).map((p) => [p.id, `${p.name} · ${templates.get(p.id).group}`]), 'dog');
  options($('outfit'), OUTFITS.map((x) => [x, x]), 'tee');
  options($('hair'), HAIRS.map((x) => [x, x]), 'crop');
  options($('bodyFit'), BODIES.map((x) => [x, x]), '');
  options($('profile'), profiles.map((p) => [p.id, `${p.name} — ${p.description}`]), 'balanced');
  const anthroProfiles = catalog.anthropomorphicProfiles || {};
  options($('anthroProfile'), Object.values(anthroProfiles).map((p) => [p.id, `${p.name} · ${p.geometryClass}`]), 'capybara');
  options($('anthroOutfit'), OUTFITS.map((x) => [x, x || '— không đổi —']), 'tee');
  $('anthroColors').innerHTML = ANTHRO_COLOR_KEYS.map(([key, label]) => `<div class="field"><label>${label} · ${key}</label><input type="color" data-acolor="${key}" value="#888888"></div>`).join('');
  $('anthroSliders').innerHTML = ANTHRO_SLIDERS.map(([key, label, min, max, step]) => `<div class="field"><label>${label}</label>
    <input type="range" min="${min}" max="${max}" step="${step}" data-aslider="${key}">
    <span class="control-value"><span class="mono">${min}</span><b class="mono" data-avalue="${key}">—</b><span class="mono">${max}</span></span></div>`).join('');
  syncAnthroInputs();

  $('sliders').innerHTML = SLIDERS.map(([group, key, min, max, step]) => `
    <div class="field"><label>${group}.${key}</label>
      <input type="range" min="${min}" max="${max}" step="${step}" data-group="${group}" data-key="${key}">
      <span class="control-value"><span class="mono">${min}</span><b class="mono" data-value="${group}.${key}">—</b><span class="mono">${max}</span></span>
    </div>`).join('');
  $('colors').innerHTML = COLOR_KEYS.map(([key, label]) => `<div class="field"><label>${label} · ${key}</label><input type="color" data-color="${key}" value="#888888"></div>`).join('');
  $('extras').innerHTML = EXTRAS.map(([key, label]) => `<label class="check"><input type="checkbox" data-extra="${key}"> ${label}</label>`).join('');
  $('actions').innerHTML = ACTIONS.map((a) => `<button class="btn small" data-action="${a}">${a}</button>`).join('');

  const id = new URLSearchParams(location.search).get('id');
  if (id) {
    const found = (usersRes.characters || []).find((r) => r.id === id)
      || catalog.v2Presets.find((r) => r.id === id)
      || (catalog.pets || []).find((r) => r.id === id);
    if (!found) note('Không tìm thấy nhân vật ' + esc(id), 'warn');
    else await loadRecord(found);
  } else {
    record = blank();
    applyProfile('balanced', false);
    syncDefinitionInputs();
    setDirty(false);
  }
  status('Sẵn sàng · ' + Object.keys(CONFIG_GROUPS).length + ' nhóm config người · ' + PET_SHAPE_KEYS.length + ' khoá shape thú');
}

async function loadRecord(source) {
  if (source.type === 'anthropomorphic') {
    record = { ...anthroBlank(source.geometryProfile || 'capybara'), ...source, config: { colors: {}, proportions: {}, features: {}, ...(source.config || {}) } };
    setMode('anthro', true);
    $('anthroProfile').value = record.geometryProfile;
    $('anthroProfile').disabled = true;
    $('anthroName').value = record.name || '';
    $('anthroGroup').value = record.group || '';
    $('anthroOutfit').value = record.outfit || 'tee';
    syncAnthroInputs();
    $('recordId').textContent = record.id;
    setDirty(false);
    await renderPreview();
    return;
  }
  const isAnimal = source.type === 'animal' || templates.has(source.id);
  if (isAnimal) {
    const species = source.baseSpecies || source.id;
    record = animalBlank(species);
    Object.assign(record, source, { type: 'animal', baseSpecies: species, base: species });
    if (!source.config || !Object.keys(source.config).length) {
      try { record.config = await fetch(`/configs/${encodeURIComponent(source.id)}.json`).then((r) => r.json()); } catch { /* native defaults */ }
    }
    record.config = { colors: { ...templates.get(species).colors, ...(record.config?.colors || {}) },
                      shape: { ...templates.get(species).shape, ...(record.config?.shape || {}) } };
    setMode('animal', true);
    $('animalName').value = record.name || '';
    $('animalGroup').value = record.group || 'Động vật';
    $('species').value = species;
    syncAnimalInputs();
    $('recordId').textContent = record.id || source.id;
    setDirty(false);
    await renderPreview();
    return;
  }
  let cfg = source.config;
  if (!cfg || !Object.keys(cfg).length) {
    try { cfg = await fetch(`/configs/${encodeURIComponent(source.id)}.json`).then((r) => r.json()); } catch { cfg = {}; }
  }
  const generated = RECORDS.find((r) => r.id === source.id);
  record = { ...source, config: cfg || {}, definition: { ...(generated?.definition || {}), ...(source.definition || {}) } };
  setMode('human', true);
  $('name').value = record.name || '';
  $('group').value = record.group || 'Người dùng';
  $('base').value = record.base || 'default';
  $('outfit').value = record.definition.outfit || '';
  $('hair').value = record.definition.hair || '';
  $('bodyFit').value = record.definition.body || '';
  syncDefinitionInputs();
  syncSliders();
  $('recordId').textContent = record.id;
  setDirty(false);
  await renderPreview();
}

function setMode(next, keepRecord = false) {
  const kind = next === 'anthropomorphic' ? 'anthro' : next;
  mode = kind;
  if (!keepRecord) record = kind === 'animal' ? animalBlank($('species').value || 'dog') : kind === 'anthro' ? anthroBlank($('anthroProfile').value || 'capybara') : blank();
  $('charType').value = next;
  $('humanPanels').hidden = kind !== 'human';
  $('animalPanels').hidden = kind !== 'animal';
  $('anthroPanels').hidden = kind !== 'anthro';
  $('viewTabs').querySelector('[data-view="face"]').disabled = kind === 'animal';
  $('typeNote').textContent = kind === 'animal'
    ? '12 mẫu native · 3 nhóm hành động · config snapshot lưu vào thư viện hiện có.'
    : kind === 'anthro'
    ? 'Chỉ profile có factory thật mới hiển thị. Kế thừa humanoid action/mouth/expression; không đổi skeleton.'
    : 'Human Builder giữ nguyên các tính năng M5.2.';
  if (kind === 'animal') {
    syncAnimalInputs();
    $('actionNote').textContent = 'Action preview lấy từ RigThu.DONG_TAC[nhóm] + STANCE; không dùng action người cho thú.';
  } else if (kind === 'anthro') {
    $('anthroProfile').disabled = false;
    syncAnthroInputs();
    $('actionNote').textContent = 'Chỉ 6 action đã runtime-probe cho profile này; action khác bị từ chối, không fallback.';
  } else {
    $('actionNote').textContent = 'Bộ động tác rút gọn đã kiểm tra trên mẫu trưởng thành, trẻ em và cao tuổi.';
  }
  if (!keepRecord) setDirty(true);
}

function syncAnthroInputs() {
  const profile = $('anthroProfile').value || 'capybara';
  const template = anthroTemplate(profile);
  const base = record?.geometryProfile === profile ? record.config : {};
  const colors = { fur: '#876442', furLight: '#a98258', furDark: '#63472e', top: '#4a6b78', iris: '#241a12', ...(base.colors || {}) };
  const numbers = { headSize: 1.24, torsoScale: 0.94, legScale: 0.92, eyeSize: 1.05, ...(base.proportions || {}), ...(base.features || {}) };
  for (const [key] of ANTHRO_COLOR_KEYS) document.querySelector(`[data-acolor="${key}"]`).value = colors[key];
  for (const [key, label, min, max] of ANTHRO_SLIDERS) {
    const input = document.querySelector(`[data-aslider="${key}"]`);
    input.value = Math.min(max, Math.max(min, numbers[key]));
    document.querySelector(`[data-avalue="${key}"]`).textContent = Number(input.value).toFixed(2);
  }
  $('anthroNote').textContent = `${template.name} · ${template.actions.length} action đã probe · ${template.expressions.length} biểu cảm · ${template.limits.join(' · ')}`;
  const actions = new Set(template.actions);
  $('actions').innerHTML = [...actions].map((a) => `<button class="btn small" data-action="${esc(a)}">${esc(a)}</button>`).join('');
  $('moods').innerHTML = template.expressions.map((m) => `<button class="btn small" data-mood="${esc(m)}">${esc(m)}</button>`).join('');
}

function currentAnthroRecord() {
  const profile = $('anthroProfile').value;
  const template = anthroTemplate(profile);
  const colors = {};
  for (const [key] of ANTHRO_COLOR_KEYS) {
    const value = document.querySelector(`[data-acolor="${key}"]`).value;
    if (!/^#[0-9a-fA-F]{6}$/.test(value)) throw new Error(`Invalid colour ${key}`);
    colors[key] = value;
  }
  const proportions = {}, features = {};
  for (const [key, label, min, max] of ANTHRO_SLIDERS) {
    const value = Number(document.querySelector(`[data-aslider="${key}"]`).value);
    if (!Number.isFinite(value) || value < min || value > max) throw new Error(`Invalid ${key}`);
    if (key === 'eyeSize') features[key] = value; else proportions[key] = value;
  }
  return { id: record?.id || 'u_anthro_preview', type: 'anthropomorphic', characterType: 'anthropomorphic',
    rigFamily: 'humanoid_compatible', geometryProfile: profile, version: Number(record?.version) || 1,
    configVersion: Number(record?.configVersion) || 1, name: $('anthroName').value.trim() || 'Động vật nhân hóa',
    group: $('anthroGroup').value.trim() || 'Động vật nhân hóa', outfit: $('anthroOutfit').value || 'tee',
    runtimeRequirements: { runtime: '0.81.0', rig: 'humanoid', geometryClass: template.geometryClass, contract: 'm5-8-anthro/1' },
    config: { colors, proportions, features } };
}

function syncDefinitionInputs() {
  for (const [key] of COLOR_KEYS) {
    const input = document.querySelector(`[data-color="${key}"]`);
    if (input && record?.definition?.colors?.[key]) input.value = record.definition.colors[key];
  }
  for (const [key] of EXTRAS) {
    const input = document.querySelector(`[data-extra="${key}"]`);
    if (input) input.checked = (record?.definition?.faceExtras || []).includes(key);
  }
}

function syncSliders() {
  for (const [group, key, min, max] of SLIDERS) {
    const input = document.querySelector(`[data-group="${group}"][data-key="${key}"]`);
    const value = record?.config?.[group]?.[key] ?? (min + max) / 2;
    input.value = value;
    document.querySelector(`[data-value="${group}.${key}"]`).textContent = Number(value).toFixed(2);
  }
}

function syncAnimalInputs() {
  const species = $('species').value || 'dog';
  const template = templates.get(species);
  if (!template) return;
  const cfg = record?.config || { colors: {}, shape: {} };
  const colors = { ...template.colors, ...(cfg.colors || {}) };
  const shape = { ...template.shape, ...(cfg.shape || {}) };
  const schema = schemaFor(species);
  $('animalColors').innerHTML = schema.colors.filter((key) => colors[key] !== undefined).map((key) =>
    `<div class="field"><label>${esc(PET_COLOR_LABELS[key] || key)} · ${esc(key)}</label><input type="color" data-pcolor="${esc(key)}" value="${esc(colors[key])}"></div>`).join('');
  $('animalShapes').innerHTML = schema.shape.filter((key) => template.shapeRanges[key]).map((key) => {
    const [min, max] = template.shapeRanges[key];
    return `<div class="field"><label>${esc(key)}</label>
      <input type="range" min="${min}" max="${max}" step="0.01" data-pshape="${esc(key)}" value="${esc(shape[key])}">
      <span class="control-value"><span class="mono">${min}</span><b class="mono" data-pvalue="${esc(key)}">${Number(shape[key]).toFixed(2)}</b><span class="mono">${max}</span></span>
    </div>`;
  }).join('');
  for (const input of document.querySelectorAll('[data-wear]')) {
    input.checked = (record?.wear || []).includes(input.dataset.wear);
    input.closest('label').hidden = !schema.wear.includes(input.dataset.wear);
  }
  const available = new Set(schema.actions.length ? schema.actions : template.actions);
  const actions = [...available].filter((a) => typeof a === 'string' && a.length);
  const restSeated = template.group === 'cat' || template.group === 'rabbit';
  const actionLock = (a) => restSeated && a === 'sitDown' ? 'Giống này nghỉ ở tư thế ngồi; sitDown không tạo thêm chuyển động.'
    : !restSeated && a === 'standUp' ? 'Giống này nghỉ ở tư thế đứng; standUp không tạo thêm chuyển động.'
    : a === 'pawAtCone' ? 'Cần đeo cone trước; bản xem trước chưa có wear cone.' : '';
  const locked = actions.filter((a) => actionLock(a));
  $('actions').innerHTML = actions.map((a) => {
    const reason = actionLock(a);
    return `<button class="btn small" data-action="${esc(a)}"${reason ? ` disabled title="${esc(reason)}"` : ''}>${esc(a)}</button>`;
  }).join('') + `<span class="tag">${template.group}</span>`;
  $('moods').innerHTML = template.expressions.map((m) => `<button class="btn small" data-mood="${esc(m)}">express ${esc(m)}</button>`).join('');
  $('speciesNote').textContent = `${template.name} · nhóm ${template.group} · ${template.actions.length} action runtime · ${template.expressions.length} cảm xúc · wear: ${template.wear.join(', ')}`
    + (locked.length ? ` · đã khoá ${locked.join(', ')} vì trùng dáng nghỉ` : '');
}

function currentRecord() {
  const d = record?.definition ? { ...record.definition } : {};
  d.colors = { ...(d.colors || {}) };
  for (const [key] of COLOR_KEYS) { const input = document.querySelector(`[data-color="${key}"]`); if (input) d.colors[key] = input.value; }
  d.faceExtras = EXTRAS.filter(([key]) => document.querySelector(`[data-extra="${key}"]`)?.checked).map(([key]) => key);
  const cfg = JSON.parse(JSON.stringify(record?.config || {}));
  return {
    id: record?.id || 'u_character_preview',
    name: $('name').value.trim() || 'Nhân vật chưa đặt tên',
    characterType: 'human',
    rigFamily: 'humanoid',
    group: $('group').value.trim() || 'Người dùng',
    base: $('base').value,
    definition: { ...d, outfit: $('outfit').value || undefined, hair: $('hair').value || undefined, body: $('bodyFit').value || undefined },
    config: cfg,
  };
}

function currentAnimalRecord() {
  const species = $('species').value;
  const template = templates.get(species);
  if (!template) throw new Error('Invalid base species: ' + species);
  const colors = {}, shape = {}, schema = schemaFor(species);
  for (const key of schema.colors) {
    const input = document.querySelector(`[data-pcolor="${key}"]`);
    if (!input) continue; // species schema does not expose this colour dial
    if (!/^#[0-9a-fA-F]{6}$/.test(input.value)) throw new Error(`Invalid colour for ${key}`);
    colors[key] = input.value;
  }
  for (const key of schema.shape) {
    const input = document.querySelector(`[data-pshape="${key}"]`);
    if (!input) continue;
    const value = Number(input.value), [min, max] = template.shapeRanges[key];
    if (!Number.isFinite(value) || value < min || value > max) throw new Error(`Invalid shape.${key}`);
    shape[key] = value;
  }
  const wear = [...document.querySelectorAll('[data-wear]')].filter((input) => input.checked).map((input) => input.dataset.wear);
  return {
    id: record?.id || 'u_animal_preview',
    type: 'animal',
    characterType: 'animal',
    rigFamily: 'quadruped',
    runtimeRequirements: { runtime: '0.81.0', rig: 'quadruped' },
    name: $('animalName').value.trim() || 'Động vật chưa đặt tên',
    group: $('animalGroup').value.trim() || 'Động vật',
    base: species,
    baseSpecies: species,
    configVersion: Number(record?.configVersion) || 1,
    wear,
    config: { colors, shape },
  };
}

async function renderPreview() {
  const id = 'preview_' + (++previewNo).toString(36);
  stopRigTimeline(rig);
  try {
    if (mode === 'animal') {
      const candidate = currentAnimalRecord();
      rig = await mountPet($('preview'), candidate.baseSpecies, candidate.config, candidate.wear);
      setView(rig, 'body');
    } else if (mode === 'anthro') {
      const candidate = currentAnthroRecord();
      const built = createAnthropomorphic($('preview'), {
        id: 'u_anthro_preview', profile: candidate.geometryProfile, config: candidate.config, outfit: candidate.outfit,
      });
      rig = built.rig;
      $('preview')._rig = rig;
      setView(rig, view);
    } else {
      const candidate = currentRecord();
      registerV2(candidate, registerCharacter, id);
      rig = await mount($('preview'), { id }, { config: candidate.config, skipRegister: true });
      setView(rig, view);
    }
    zoom = 1;
    note('');
    const deepAction = new URLSearchParams(location.search).get('action');
    if (deepAction && mode === 'animal' && templates.get($('species').value)?.actions.includes(deepAction)) {
      play(rig, deepAction);
      status('Đang diễn (deep link): ' + deepAction);
    }
    document.title = 'DONE';
  } catch (error) {
    note(esc(error.message), 'err');
    status('Lỗi dựng bản xem trước', true);
    document.title = 'ERROR';
  }
}

function applyProfile(id, markDirty = true) {
  const profile = profileById.get(id);
  if (!profile) return;
  record = record || blank();
  record.config = JSON.parse(JSON.stringify(profile.config));
  $('profileNote').textContent = profile.description;
  syncSliders();
  if (markDirty) setDirty(true);
  renderPreview();
}

function resetCamera() {
  zoom = 1;
  if (!rig) return;
  rig.svg.setAttribute('viewBox', mode === 'animal' ? '0 0 400 330' : '0 0 400 470');
}

$('charType').onchange = () => { setMode($('charType').value); renderPreview(); };
$('profile').onchange = (event) => applyProfile(event.target.value);
$('sliders').oninput = (event) => {
  const group = event.target.dataset.group, key = event.target.dataset.key;
  if (!group || !key) return;
  record = record || blank();
  record.config[group] = record.config[group] || {};
  record.config[group][key] = Number(event.target.value);
  document.querySelector(`[data-value="${group}.${key}"]`).textContent = Number(event.target.value).toFixed(2);
  setDirty(true); renderPreview();
};
for (const selectId of ['base', 'outfit', 'hair', 'bodyFit']) $(selectId).onchange = () => { setDirty(true); renderPreview(); };
$('name').oninput = () => setDirty(true);
$('group').oninput = () => setDirty(true);
$('colors').oninput = () => { setDirty(true); renderPreview(); };
$('extras').onchange = () => { setDirty(true); renderPreview(); };
$('species').onchange = () => { record = animalBlank($('species').value); syncAnimalInputs(); setDirty(true); renderPreview(); };
$('animalName').oninput = () => setDirty(true);
$('animalGroup').oninput = () => setDirty(true);
$('animalColors').oninput = (event) => {
  const key = event.target.dataset.pcolor;
  if (!key) return;
  record = record || animalBlank($('species').value);
  record.config.colors = record.config.colors || {};
  record.config.colors[key] = event.target.value;
  setDirty(true); renderPreview();
};
$('animalShapes').oninput = (event) => {
  const key = event.target.dataset.pshape;
  if (!key) return;
  record = record || animalBlank($('species').value);
  record.config.shape = record.config.shape || {};
  record.config.shape[key] = Number(event.target.value);
  document.querySelector(`[data-pvalue="${key}"]`).textContent = Number(event.target.value).toFixed(2);
  setDirty(true); renderPreview();
};
$('animalWear').onchange = () => { setDirty(true); renderPreview(); };
$('anthroProfile').onchange = () => { record = anthroBlank($('anthroProfile').value); syncAnthroInputs(); setDirty(true); renderPreview(); };
$('anthroName').oninput = () => setDirty(true);
$('anthroGroup').oninput = () => setDirty(true);
$('anthroOutfit').onchange = () => { setDirty(true); renderPreview(); };
$('anthroColors').oninput = (event) => {
  const key = event.target.dataset.acolor;
  if (!key) return;
  record = record || anthroBlank();
  record.config.colors[key] = event.target.value;
  setDirty(true); renderPreview();
};
$('anthroSliders').oninput = (event) => {
  const key = event.target.dataset.aslider;
  if (!key) return;
  record = record || anthroBlank();
  const group = key === 'eyeSize' ? 'features' : 'proportions';
  record.config[group][key] = Number(event.target.value);
  document.querySelector(`[data-avalue="${key}"]`).textContent = Number(event.target.value).toFixed(2);
  setDirty(true); renderPreview();
};
$('viewTabs').onclick = (event) => {
  const v = event.target.dataset.view;
  if (!v || mode === 'animal') return;
  view = v;
  [...$('viewTabs').children].forEach((b) => b.classList.toggle('active', b.dataset.view === v));
  setView(rig, v);
};
$('zoomIn').onclick = () => {
  if (!rig) return;
  zoom = Math.min(2.5, zoom + 0.25);
  const [w, h] = mode === 'animal' ? [400, 330] : [400, 470];
  const vw = w / zoom, vh = h / zoom;
  rig.svg.setAttribute('viewBox', `${(w - vw) / 2} ${(h - vh) / 2} ${vw} ${vh}`);
  status(`Zoom ${zoom.toFixed(2)}×`);
};
$('resetCamera').onclick = resetCamera;
$('actions').onclick = (event) => {
  const a = event.target.dataset.action;
  if (a && rig) {
    try {
      if (mode === 'animal' && !templates.get($('species').value).actions.includes(a)) throw new Error('Action không tương thích: ' + a);
      if (mode === 'anthro' && !anthroTemplate($('anthroProfile').value).actions.includes(a)) throw new Error('Action không tương thích: ' + a);
      play(rig, a);
      status('Đang diễn: ' + a);
    } catch (e) { note(esc(e.message), 'warn'); }
  }
};
$('moods').onclick = (event) => {
  const mood = event.target.dataset.mood;
  if (!mood || !rig) return;
  try { rig.express(mood, 1.6); status('Cảm xúc: ' + mood); }
  catch (e) { note(esc(e.message), 'warn'); }
};
$('newBtn').onclick = () => {
  record = mode === 'animal' ? animalBlank($('species').value || 'dog') : mode === 'anthro' ? anthroBlank($('anthroProfile').value || 'capybara') : blank();
  if (mode === 'human') { $('name').value = ''; $('group').value = 'Người dùng'; syncDefinitionInputs(); syncSliders(); }
  else if (mode === 'anthro') { $('anthroName').value = ''; $('anthroGroup').value = 'Động vật nhân hóa'; syncAnthroInputs(); }
  else { $('animalName').value = ''; $('animalGroup').value = 'Động vật'; syncAnimalInputs(); }
  $('recordId').textContent = 'chưa lưu';
  setDirty(true); renderPreview();
};

$('saveBtn').onclick = async () => {
  try {
    const animal = mode === 'animal', anthro = mode === 'anthro';
    const candidate = animal ? currentAnimalRecord() : anthro ? currentAnthroRecord() : currentRecord();
    if (!animal && !anthro && !candidate.config || (!animal && !anthro && !Object.keys(candidate.config).length)) applyProfile($('profile').value, false);
    if (!animal && !anthro) candidate.config = record.config;
    let result;
    if (record?.id && !record.id.startsWith('u_character_preview') && !record.id.startsWith('u_animal_preview') && !record.id.startsWith('u_anthro_preview') && (await api('/characters/' + record.id).catch(() => null))) {
      result = await put('/characters/' + record.id, anthro
        ? { name: candidate.name, group: candidate.group, type: 'anthropomorphic', characterType: 'anthropomorphic', rigFamily: 'humanoid_compatible', geometryProfile: candidate.geometryProfile, version: candidate.version, configVersion: candidate.configVersion, runtimeRequirements: candidate.runtimeRequirements, config: candidate.config }
        : animal
        ? { name: candidate.name, group: candidate.group, type: 'animal', characterType: 'animal', rigFamily: 'quadruped', runtimeRequirements: candidate.runtimeRequirements, baseSpecies: candidate.baseSpecies, base: candidate.baseSpecies, configVersion: candidate.configVersion, wear: candidate.wear, config: candidate.config }
        : { name: candidate.name, group: candidate.group, characterType: 'human', rigFamily: 'humanoid', definition: candidate.definition, config: candidate.config, base: candidate.base });
    } else {
      delete candidate.id;
      result = await post('/characters', candidate);
    }
    const png = await pngOf(rig, animal ? 320 : 320, animal ? 264 : 376);
    await post('/characters/' + result.id + '/thumbnail', { data: png });
    record = { ...candidate, id: result.id, version: result.version || 1 };
    $('recordId').textContent = result.id;
    setDirty(false);
    note(`Đã lưu <b>${esc(candidate.name)}</b> · <span class="mono">${esc(result.id)}</span> · <a href="library.html">Về thư viện →</a>`);
    status('Đã lưu và dựng lại bundle');
  } catch (error) { note(esc(error.message), 'err'); status('Lưu thất bại', true); }
};

window.addEventListener('beforeunload', (event) => { if (dirty) { event.preventDefault(); event.returnValue = ''; } });
init().catch((error) => { note(esc(error.message), 'err'); status('Lỗi tải Builder', true); document.title = 'ERROR'; });

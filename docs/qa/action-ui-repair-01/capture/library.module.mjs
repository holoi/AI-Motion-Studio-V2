
import { shell, api, post, put, del, esc, status, note, mount, mountAnimalRecord, mountAnthropomorphicRecord, setView, play, pngOf, downloadJson, pickJson, FULL_VIEW } from './shared.js';
import { petTemplate, anthroTemplate } from '../runtime/index.js';
import RECORDS from '../characters/v2-records.js';

shell('library.html');
const $ = (id) => document.getElementById(id);
const TESTED_ACTIONS = ['idle', 'wave', 'nod', 'speak', 'point', 'cheer'];
const PET_PREVIEW_ACTIONS = ['idle', 'walk', 'sit', 'lieDown', 'sleep', 'wagTail', 'bark', 'eat', 'drink', 'playBow', 'groomFace', 'binky'];
let records = [], selected = null, rig = null, thumbCache = new Map(), dirty = false, view = 'body';

const upstreamName = (id) => id;
function mergeRecords(catalog, users) {
  const fromRecords = new Map(RECORDS.map((r) => [r.id, r]));
  const people = catalog.people.map((p) => {
    const r = fromRecords.get(p.id);
    return { id: p.id, name: p.name || upstreamName(p.id), type: 'human', group: r?.group || 'Upstream', definition: r?.definition || {}, base: r?.base || 'default', version: 1, upstream: !r, source: r?.source || 'upstream' };
  });
  const animals = (catalog.pets || []).map((p) => {
    const template = petTemplate(p.id);
    return { id: p.id, name: p.name || p.id, type: 'animal', baseSpecies: p.id, base: p.id, species: template.group,
      group: 'Động vật', config: { colors: template.colors, shape: template.shape }, version: 1,
      upstream: true, source: 'native pet runtime', configVersion: 1,
      actionCompatibility: `${template.group} · ${template.actions.length} runtime actions` };
  });
  const out = [...people, ...animals];
  for (const user of users.characters || []) {
    const idx = out.findIndex((x) => x.id === user.id);
    const type = user.type || user.characterType || 'human';
    const group = user.group || (type === 'animal' ? 'Động vật' : type === 'anthropomorphic' ? 'Động vật nhân hóa' : 'Người dùng');
    const item = { ...(fromRecords.get(user.id) || {}), ...user, type, characterType: type, group };
    if (type === 'animal') {
      const template = petTemplate(item.baseSpecies);
      item.species = template.group;
      item.config = { colors: { ...template.colors, ...(item.config?.colors || {}) }, shape: { ...template.shape, ...(item.config?.shape || {}) } };
      item.actionCompatibility = `${template.group} · ${template.actions.length} runtime actions`;
    }
    if (type === 'anthropomorphic') {
      const template = anthroTemplate(item.geometryProfile || item.profile || 'capybara');
      item.species = template.name || item.geometryProfile || 'capybara';
      item.actionCompatibility = `${item.species} · ${template.actions.length} native humanoid actions`;
    }
    if (idx >= 0) out[idx] = item; else out.push(item);
  }
  return out;
}

async function load() {
  note('');
  try {
    const [catalog, users] = await Promise.all([fetch('/v2/data/catalog.json').then((r) => r.json()), api('/characters')]);
    records = mergeRecords(catalog, users);
    status(`${records.length} nhân vật · ${users.characters.filter((u) => u.trashed).length} trong thùng rác`);
    render();
  } catch (error) { note(esc(error.message), 'err'); status('Lỗi tải dữ liệu', true); }
}

function visible() {
  const q = $('search').value.trim().toLowerCase();
  const group = $('group').value, type = $('typeFilter').value, source = $('sourceFilter').value, species = $('speciesFilter').value;
  return records.filter((r) => {
    if (group === '__trash') return !!r.trashed;
    if (r.trashed) return false;
    if (group && r.group !== group) return false;
    if (type && (r.type || 'human') !== type) return false;
    if (source === 'system' && !r.upstream) return false;
    if (source === 'user' && r.upstream) return false;
    if (species && r.type === 'animal' && r.species !== species) return false;
    return !q || r.id.toLowerCase().includes(q) || String(r.name).toLowerCase().includes(q);
  });
}

async function thumbnail(record) {
  const key = record.id + ':' + (record.version || 1) + ':' + (record.updatedAt || '');
  if (thumbCache.has(key)) return thumbCache.get(key);
  const host = document.createElement('div');
  host.style.cssText = 'position:absolute;left:-9999px;top:0;width:400px;height:470px';
  document.body.appendChild(host);
  try {
    const r = record.type === 'animal'
      ? await mountAnimalRecord(host, record)
      : record.type === 'anthropomorphic'
        ? await mountAnthropomorphicRecord(host, record)
        : await mount(host, record);
    const url = record.type === 'animal' ? await pngOf(r, 300, 248) : await pngOf(r, 260, 306);
    thumbCache.set(key, url);
    return url;
  } finally { host.remove(); }
}

async function render() {
  const list = visible();
  $('count').textContent = `${list.length} / ${records.length}`;
  const cards = $('cards');
  cards.innerHTML = '';
  const pending = [];
  for (const record of list) {
    const card = document.createElement('button');
    card.className = 'char-card' + (selected?.id === record.id ? ' selected' : '');
    const animal = record.type === 'animal';
    const anthro = record.type === 'anthropomorphic';
    const typeLabel = anthro ? 'Động vật nhân hóa' : animal ? 'Động vật' : 'Con người';
    const baseLabel = anthro ? (record.geometryProfile || 'capybara') : animal ? record.baseSpecies : (record.base || 'default');
    card.innerHTML = `<img alt="" src="data:image/gif;base64,R0lGODlhAQABAAAAACw="><span class="name">${esc(record.name)}</span>
      <span class="meta"><span class="mono">${esc(record.id)}</span><span>${record.trashed ? '🗑' : esc(record.group)}</span></span>
      <span class="meta"><span class="tag">${typeLabel}</span><span>${esc(baseLabel)}</span></span>
      <span class="meta"><span class="tag ${record.trashed ? 'trash' : record.reviewStatus || (record.upstream ? 'ready' : 'draft')}">${record.trashed ? 'Trash' : record.reviewStatus || (record.upstream ? 'upstream' : 'draft')}</span><span>v${record.version || 1} · ${esc(record.source || '')}</span></span>
      ${animal || anthro ? `<span class="meta"><span class="muted">${esc(record.actionCompatibility || '')}</span></span>` : ''}`;
    card.onclick = () => select(record);
    cards.appendChild(card);
    pending.push(thumbnail(record).then((url) => { card.querySelector('img').src = url; }).catch((error) => {
      card.classList.add('empty'); card.title = String(error && error.message || error);
      note('Lỗi thumbnail ' + esc(record.id) + ': ' + esc(String(error && error.message || error)), 'warn');
    }));
  }
  await Promise.all(pending);
  document.title = 'DONE';
}

async function select(record) {
  selected = record; dirty = false;
  $('dirtyLabel').innerHTML = '<span class="clean-dot"></span>Đã lưu';
  $('saveBtn').disabled = true;
  $('editName').value = record.name || '';
  $('previewId').textContent = record.id;
  render();
  try {
    rig = record.type === 'animal' ? await mountAnimalRecord($('preview'), record)
      : record.type === 'anthropomorphic' ? await mountAnthropomorphicRecord($('preview'), record)
        : await mount($('preview'), record);
    if (record.type !== 'animal') setView(rig, view);
    const user = !record.upstream && !record.trashed;
    const animal = record.type === 'animal';
    const anthro = record.type === 'anthropomorphic';
    const template = animal ? petTemplate(record.baseSpecies)
      : anthro ? anthroTemplate(record.geometryProfile || record.profile || 'capybara') : null;
    const actions = animal ? PET_PREVIEW_ACTIONS.filter((a) => template.actions.includes(a))
      : anthro ? template.actions.filter((a) => TESTED_ACTIONS.includes(a) || a === 'sitDown' || a === 'standUp')
        : TESTED_ACTIONS;
    $('actions').innerHTML = actions.map((a) => `<button class="btn small" data-action="${esc(a)}">${esc(a)}</button>`).join('');
    $('viewTabs').querySelector('[data-view="face"]').disabled = animal;
    $('editBtn').href = `builder.html?id=${encodeURIComponent(record.id)}`;
    $('dupBtn').disabled = !user;
    $('exportBtn').disabled = false;
    $('trashBtn').disabled = !user;
    $('restoreBtn').disabled = !record.trashed;
    $('deleteBtn').disabled = !record.trashed;
    $('stateTag').textContent = record.trashed ? 'Trong thùng rác'
      : `${anthro ? 'Động vật nhân hóa · ' + esc(record.geometryProfile || 'capybara') : animal ? 'Động vật · ' + esc(record.baseSpecies) : 'Con người'} · ${record.upstream ? 'Hệ thống' : 'Người dùng'}`;
    status('Đã dựng ' + record.id);
  } catch (error) { note(esc(error.message), 'err'); status('Lỗi dựng nhân vật', true); }
}

$('actions').innerHTML = TESTED_ACTIONS.map((a) => `<button class="btn small" data-action="${a}">${a}</button>`).join('');
$('actions').onclick = (event) => {
  const a = event.target.dataset.action;
  if (!a || !rig) return;
  try { play(rig, a); status('Đang diễn: ' + a); } catch (error) { note(esc(error.message), 'warn'); }
};
$('viewTabs').onclick = (event) => {
  const v = event.target.dataset.view;
  if (!v) return;
  view = v;
  [...$('viewTabs').children].forEach((b) => b.classList.toggle('active', b.dataset.view === v));
  setView(rig, v);
};
$('search').oninput = render;
for (const filter of ['typeFilter', 'sourceFilter', 'speciesFilter', 'group']) $(filter).onchange = render;
$('reloadBtn').onclick = load;
$('editName').oninput = () => {
  dirty = true;
  $('dirtyLabel').innerHTML = '<span class="dirty-dot"></span>Chưa lưu';
  $('saveBtn').disabled = !selected || !!selected.upstream;
};
$('saveBtn').onclick = async () => {
  if (!selected || selected.upstream) return;
  try {
    const result = await put('/characters/' + selected.id, { name: $('editName').value.trim() });
    selected.name = $('editName').value.trim(); selected.version = result.version;
    dirty = false; $('dirtyLabel').innerHTML = '<span class="clean-dot"></span>Đã lưu'; $('saveBtn').disabled = true;
    thumbCache.clear(); await load(); status('Đã lưu tên');
  } catch (error) { note(esc(error.message), 'err'); }
};
$('dupBtn').onclick = async () => {
  if (!selected) return;
  try {
    const copy = selected.type === 'animal'
      ? { name: (selected.name || 'Động vật') + ' (bản sao)', type: 'animal', baseSpecies: selected.baseSpecies,
          base: selected.baseSpecies, configVersion: selected.configVersion || 1, wear: selected.wear || [],
          config: selected.config || {}, group: selected.group || 'Động vật' }
      : { name: (selected.name || 'Nhân vật') + ' (bản sao)', definition: selected.definition, config: selected.config || {}, group: selected.group || 'Người dùng' };
    const result = await post('/characters', copy);
    status('Đã tạo ' + result.id); await load();
    select(records.find((r) => r.id === result.id));
  } catch (error) { note(esc(error.message), 'err'); }
};
$('exportBtn').onclick = () => { if (selected) downloadJson(selected.id + '.json', selected); };
$('trashBtn').onclick = async () => { try { await post(`/characters/${selected.id}/trash`); await load(); } catch (e) { note(esc(e.message), 'err'); } };
$('restoreBtn').onclick = async () => { try { await post(`/characters/${selected.id}/restore`); await load(); } catch (e) { note(esc(e.message), 'err'); } };
$('deleteBtn').onclick = async () => { try { await del('/characters/' + selected.id); await load(); } catch (e) { note(esc(e.message), 'err'); } };
$('importBtn').onclick = async () => {
  try {
    const data = await pickJson();
    delete data.id; delete data.trashed; delete data.liveConfig; delete data.createdAt; delete data.updatedAt; delete data.version;
    const result = await post('/characters', data);
    status('Đã nhập ' + result.id); await load();
  } catch (error) { note(esc(error.message), 'err'); }
};
window.addEventListener('beforeunload', (event) => { if (dirty) { event.preventDefault(); event.returnValue = ''; } });
load();

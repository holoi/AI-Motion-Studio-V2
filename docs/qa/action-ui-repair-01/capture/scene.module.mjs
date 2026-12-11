
import { shell, api, post, status, note, esc, mount, setView, downloadJson, pickJson, FULL_VIEW } from './shared.js';
import { list, sequence, isCombo, expandCombo } from '../runtime/index.js';

const $ = (id) => document.getElementById(id);
const copy = (value) => JSON.parse(JSON.stringify(value));
const clone = copy;
const round = (value, digits = 2) => Number(Number(value).toFixed(digits));
const number = (value, fallback = 0) => {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : fallback;
};
const clamp = (value, low, high) => Math.min(high, Math.max(low, value));

const state = {
  project: null, library: null, backgrounds: [], characters: [], catalog: null,
  sceneList: [], tab: 'characters', selected: { kind: 'scene', index: -1 },
  actionQuery: '', actionGroup: '', actionKind: '', propQuery: '', charQuery: '',
  speed: 1, expression: 'happy', expressionRange: { start: 0, end: 0 },
  dirty: false, undo: [], redo: [], build: null, timings: null, validation: null, duration: 0,
  durationSource: 'estimate', rawTimelineDuration: 0, viewMode: 'fit', previewSize: null,
  playhead: 0, playing: false, ticker: null, sceneListLoaded: false,
  renderJob: null, renderTimer: null,
  actionPreviewTl: null, actionPreviewId: '',
  exprPreviewTl: null, exprPreviewId: '',
};

const SCENE_ID = /^[a-z][a-z0-9_-]{0,63}$/;
const INSTANCE_ID = /^[A-Za-z_][A-Za-z0-9_]*$/;
const SHOTS = ['wide', 'full', 'chest', 'face', ''];
const MOODS = [];

async function fetchJson(url) {
  const response = await fetch(url, { cache: 'no-store' });
  if (!response.ok) throw new Error(`${response.status} · ${url}`);
  return response.json();
}

function scene() { return state.project ? state.project.scene : null; }
function steps() { return scene() ? (scene().script || []) : []; }
function gap() { return number(scene() && scene().gap, 0.2); }
function isVertical() { const s = scene(); return !!s && number(s.height, 1080) > number(s.width, 1920) * 1.2; }

function characterOptions() {
  const seen = new Set();
  const options = [];
  for (const person of (state.catalog && state.catalog.people) || []) {
    if (seen.has(person.id)) continue;
    seen.add(person.id);
    options.push({ id: person.id, name: person.name, v2: false, group: person.v2 ? 'Preset V2' : 'Upstream' });
  }
  for (const pet of (state.catalog && state.catalog.pets) || []) {
    if (seen.has(pet.id)) continue;
    seen.add(pet.id);
    options.push({ id: pet.id, name: pet.name, v2: false, group: 'Thú' });
  }
  for (const record of state.characters) {
    if (record.trashed || seen.has(record.id)) continue;
    seen.add(record.id);
    options.push({ id: record.id, name: record.name, v2: true, group: record.group || 'Người dùng', record });
  }
  return options;
}

function optionFor(id) { return characterOptions().find((item) => item.id === id) || null; }

function snapshotFor(id) {
  const record = state.characters.find((item) => item.id === id && !item.trashed);
  const config = record && (record.liveConfig || record.config);
  return config && Object.keys(config).length ? copy(config) : null;
}

function ensureSnapshot(id) {
  if (!state.project) return;
  const config = snapshotFor(id);
  if (config && !state.project.snapshots[id]) state.project.snapshots[id] = config;
}

function activeBackground() {
  const image = String((scene() && scene().background && scene().background.image) || '');
  const file = image.split('/').pop();
  if (!file) return null;
  return state.backgrounds.find((item) =>
    item.image.split('/').pop() === file || (item.verticalImage && item.verticalImage.split('/').pop() === file)) || null;
}

function flattenTurns() {
  const output = [];
  const times = turnTimes();
  steps().forEach((entry, index) => {
    const time = times[index] || { start: 0, end: 1 };
    if (entry && Array.isArray(entry.together)) {
      entry.together.forEach((turn, sub) => output.push({ index, sub, turn, start: time.start, end: time.end }));
    } else {
      output.push({ index, sub: -1, turn: entry, start: time.start, end: time.end });
    }
  });
  return output;
}

function turnDuration(entry) {
  if (!entry) return 1.4;
  if (Array.isArray(entry.together)) return Math.max(1.2, ...entry.together.map(turnDuration));
  if (entry.dur !== undefined) return Math.max(0.5, number(entry.dur, 1.4));
  if (entry.say) return round(0.6 + 0.36 * String(entry.say).split(/\s+/).length, 1);
  const actions = Array.isArray(entry.do) ? entry.do : [];
  const hints = actions.map((step) => {
    const name = Array.isArray(step) ? step[0] : step;
    const row = state.library && state.library.actions.find((item) => item.id === name || item.action === name);
    return row ? number(row.durationHint, 1.2) : 1.2;
  });
  return round(Math.max(1.1, hints.reduce((sum, value) => sum + value, 0)), 1);
}

function turnTimes() {
  let cursor = 0;
  return steps().map((entry) => {
    const duration = turnDuration(entry);
    const item = { start: round(cursor, 2), end: round(cursor + duration, 2), duration };
    cursor += duration + gap();
    return item;
  });
}

function timelineDuration() {
  if (state.duration > 0) return state.duration;
  const times = turnTimes();
  const end = times.length ? times[times.length - 1].end : 0;
  return Math.max(1, round(end + gap() + 2.4, 1));
}

function setDuration(value, source) {
  state.duration = round(number(value, 0), 2);
  state.durationSource = source || 'estimate';
}

function durationLabel() {
  const suffix = state.durationSource === 'estimate' ? ' (ước lượng)' : '';
  return `${round(timelineDuration(), 2)}s${suffix}`;
}

function commit(mutate, message = 'Đã cập nhật scene.') {
  if (!state.project) return;
  state.undo.push(copy({ project: state.project, selected: state.selected }));
  if (state.undo.length > 40) state.undo.shift();
  state.redo.length = 0;
  mutate();
  state.dirty = true;
  renderAll();
  note(esc(message), 'warn');
}

function undo() {
  if (!state.undo.length) return;
  state.redo.push(copy({ project: state.project, selected: state.selected }));
  const restored = state.undo.pop();
  state.project = restored.project;
  state.selected = restored.selected;
  state.dirty = true;
  renderAll();
  note('Đã undo. Bấm Lưu để ghi đĩa.', 'warn');
}

function redo() {
  if (!state.redo.length) return;
  state.undo.push(copy({ project: state.project, selected: state.selected }));
  const restored = state.redo.pop();
  state.project = restored.project;
  state.selected = restored.selected;
  state.dirty = true;
  renderAll();
  note('Đã redo. Bấm Lưu để ghi đĩa.', 'warn');
}

function renderToolbar() {
  if (!$('sceneName') || !state.project) return;
  if (document.activeElement !== $('sceneName')) $('sceneName').value = state.project.name || '';
  if (document.activeElement !== $('sceneId')) $('sceneId').value = state.project.id || '';
  $('dirtyLabel').innerHTML = state.dirty
    ? '<span class="dirty-dot"></span>Chưa lưu'
    : '<span class="clean-dot"></span>Đã lưu';
  $('undoBtn').disabled = !state.undo.length;
  $('redoBtn').disabled = !state.redo.length;
  const picker = $('scenePicker');
  if (picker && document.activeElement !== picker) picker.value = state.project.id;
}

function renderLeft() {
  const lib = state.library;
  if (!lib) return;
  stopActionPreview();
  stopExprPreview();
  $('libCount').textContent = `${lib.counts.props} prop · ${lib.counts.actions} action · ${lib.counts.expressions} mood`;
  document.querySelectorAll('#leftTabs button').forEach((button) => {
    button.classList.toggle('active', button.dataset.tab === state.tab);
  });
  const body = $('leftBody');
  if (state.tab === 'characters') body.innerHTML = charactersPanel();
  else if (state.tab === 'backgrounds') body.innerHTML = backgroundsPanel();
  else if (state.tab === 'props') body.innerHTML = propsPanel();
  else if (state.tab === 'actions') body.innerHTML = actionsPanel();
  else body.innerHTML = expressionsPanel();
  bindLeft();
}

function charactersPanel() {
  const instances = (scene().characters || []).map((who, index) => {
    const option = optionFor(who.id);
    return `<button class="action-row" type="button" data-act="select-instance" data-index="${index}" style="width:100%">
      <span class="info"><strong>${esc(who.name)} · ${esc(option ? option.name : who.id)}</strong><small>ID ${esc(who.id)} · x=${esc(who.x)} · height=${esc(who.height)}</small></span>
      <span class="tag">#${index + 1}</span></button>`;
  }).join('') || '<p class="muted">Chưa có instance. Thêm nhân vật bên dưới.</p>';

  const query = state.charQuery.trim().toLowerCase();
  const options = characterOptions().filter((item) => !query || item.id.toLowerCase().includes(query) || String(item.name).toLowerCase().includes(query));
  const rows = options.map((item) => `<div class="action-row">
      <span class="info"><strong>${esc(item.name)}</strong><small>${esc(item.group)} · <span class="mono">${esc(item.id)}</span></small></span>
      <button class="btn small" type="button" data-act="add-character" data-id="${esc(item.id)}">+ Thêm</button>
    </div>`).join('');
  return `<div class="search-row"><input id="charSearch" class="input" type="search" placeholder="Tìm nhân vật..." value="${esc(state.charQuery)}"></div>
    <h3 class="prop-section" style="border:0;margin-top:0">Instance trong cảnh</h3>
    <div class="action-list">${instances}</div>
    <h3 class="prop-section">Thêm instance</h3>
    <div class="action-list">${rows || '<p class="muted">Không có nhân vật khớp.</p>'}</div>
    <p class="muted" style="margin-top:10px">Mỗi instance có <code>name</code> riêng. Snapshot config được khoá trong project — sửa/xoá nhân vật trong library không làm hỏng scene cũ.</p>`;
}

function backgroundsPanel() {
  const cards = state.backgrounds.map((item) => {
    const thumb = '/v2/data/backgrounds/' + item.image;
    const active = activeBackground();
    const selected = active && active.id === item.id;
    return `<button class="thumb-cell ${selected ? 'selected' : ''}" type="button" data-act="apply-bg" data-id="${esc(item.id)}">
      <img src="${esc(thumb)}" alt=""><span>${esc(item.name)}</span>
      <small>${esc(item.aspectRatio)} · ${esc(item.group)}</small></button>`;
  }).join('');
  const active = activeBackground();
  const meta = active ? `<div class="prop-section">
      <h3>${esc(active.name)}</h3>
      <div class="mono muted" style="font-size:11px;line-height:1.7">
        floorLine ${esc(active.floorLine)} · safe ${esc(JSON.stringify(active.safeArea))}<br>
        layers: ${esc((active.layers || []).map((layer) => layer.name).join(', '))}<br>
        source: ${esc(active.source)}<br>license: ${esc(active.license)}<br>review: ${esc(active.reviewStatus)}
      </div></div>` : '<p class="muted">Chưa có bối cảnh hợp lệ.</p>';
  return `<div class="thumb-grid">${cards}</div>${meta}
    <div class="prop-section"><h3>Nhập PNG / JPG / SVG</h3>
      <div class="inline-form">
        <div class="row"><label>Tệp</label><input id="bgFile" class="input" type="file" accept=".png,.jpg,.jpeg,.svg,image/png,image/jpeg,image/svg+xml"></div>
        <div class="row"><label>Tên</label><input id="bgName" class="input" type="text" placeholder="Bối cảnh mới"></div>
        <div class="row"><label>Nhóm</label><input id="bgGroup" class="input" type="text" value="Nhập từ máy"></div>
        <div class="row"><label>Đường sàn</label><input id="bgFloor" class="input" type="number" value="760"></div>
      </div>
      <button class="btn small" id="importBgBtn" type="button" style="margin-top:8px">Nhập vào Background Library</button>
      <p class="muted" style="margin:8px 0 0">SVG bị từ chối nếu có script, foreignObject hoặc URL ngoài. Không vẽ nhân vật vào background.</p>
    </div>`;
}

function propsPanel() {
  const query = state.propQuery.trim().toLowerCase();
  const all = [...(state.library.props || []), ...(state.library.heldProps || [])];
  const filtered = all.filter((item) => !query || item.id.toLowerCase().includes(query) || item.category.toLowerCase().includes(query));
  const cards = filtered.map((item) => `<button class="thumb-cell ${item.interactionVerified ? '' : ''}" type="button" data-act="apply-prop" data-id="${esc(item.id)}">
      <img src="${esc(item.thumbnail)}" alt=""><span>${esc(item.name)}</span>
      <small>${esc(item.category)} · ${item.interactionVerified ? 'đã test' : 'chưa test'}</small></button>`).join('');
  const selectedId = state.selected.kind === 'prop'
    ? scene().props[state.selected.index] && scene().props[state.selected.index].kind : null;
  const item = all.find((row) => row.id === selectedId) || null;
  const meta = item ? `<div class="prop-section"><h3>${esc(item.name)}</h3>
      <div class="mono muted" style="font-size:11px;line-height:1.7">
        anchors ${esc(JSON.stringify(item.anchors))}<br>
        compatible ${esc((item.compatibleActions || []).join(', ') || '—')}<br>
        sceneField ${esc(item.sceneField)} · version ${esc(item.version)}<br>
        license ${esc(item.license)}<br>review ${esc(item.reviewStatus)}
      </div></div>` : '<p class="muted">Chọn một prop để xem anchors / compatible actions / license / review status. Chưa test runtime thì không tuyên bố tương tác.</p>';
  return `<div class="search-row"><input id="propSearch" class="input" type="search" placeholder="Tìm prop..." value="${esc(state.propQuery)}"></div>
    <div class="thumb-grid">${cards || '<p class="muted">Không có prop khớp.</p>'}</div>${meta}`;
}

const TARGET_PLACEHOLDERS = new Set(['@qr', '@reader']);
const ITEM_PREVIEW = {
  payByQR: { items: { R: 'phone' } }, payByCard: { items: { R: 'card' } },
  giveChange: { items: { R: 'cash' } }, stampCard: { items: { L: 'stampcard' } },
  pourDrink: { items: { L: 'cup' } }, handOver: { items: { R: 'cup' } },
  take: { items: { R: 'cup' }, itemsHidden: true }, phoneUp: { items: { R: 'phone' } },
  phoneDown: { items: { R: 'phone' } }, tapPhone: { items: { R: 'phone' } },
  showPhone: { items: { R: 'phone' } }, takeSelfie: { items: { R: 'phone' } },
  notify: { items: { R: 'phone' } }, inject: { items: { R: 'syringe' } },
  readChart: { items: { R: 'clipboard' } }, handOverBag: { items: { R: 'bag' } },
};

function expandPreviewSteps(steps) {
  return steps.flatMap((step) => {
    if (typeof step === 'number') return [step];
    const [name, ...args] = Array.isArray(step) ? step : [step];
    return isCombo(name) ? expandPreviewSteps(expandCombo(name, args)) : [step];
  });
}

function collectContextPlaceholders(value, found) {
  if (typeof value === 'string') {
    if (value.startsWith('@') && !TARGET_PLACEHOLDERS.has(value)) found.add(value);
  } else if (Array.isArray(value)) {
    value.forEach((item) => collectContextPlaceholders(item, found));
  } else if (value && typeof value === 'object') {
    Object.values(value).forEach((item) => collectContextPlaceholders(item, found));
  }
  return found;
}

function stripTargetPlaceholders(value) {
  if (value === '@qr' || value === '@reader') return null;
  if (Array.isArray(value)) return value.map(stripTargetPlaceholders);
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, stripTargetPlaceholders(item)]));
  }
  return value;
}

function actionPreviewSupport(row) {
  const raw = Array.isArray(row.steps) ? clone(row.steps) : [];
  if (!raw.length) return { ok: false, reason: 'Action không có steps.' };
  let expanded;
  try {
    expanded = expandPreviewSteps(raw);
  } catch (error) {
    return { ok: false, reason: 'Không mở được combo: ' + error.message };
  }
  const names = expanded.filter((step) => typeof step !== 'number')
    .map((step) => Array.isArray(step) ? step[0] : step).filter((name) => typeof name === 'string');
  const context = [...collectContextPlaceholders(expanded, new Set())];
  if (context.length) {
    return { ok: false, reason: `Cần ${context.join(', ')} trong scene; preview một nhân vật không dựng được ngữ cảnh này.` };
  }
  const item = names.map((name) => ITEM_PREVIEW[name]).find(Boolean);
  return {
    ok: true, names, steps: stripTargetPlaceholders(expanded),
    items: item ? item.items : null, itemsHidden: !!(item && item.itemsHidden),
  };
}

function actionsPanel() {
  const groups = ['', ...new Set((state.library.actions || []).map((row) => row.group))];
  const kinds = ['', 'action', 'alias', 'combo', 'variant'];
  const query = state.actionQuery.trim().toLowerCase();
  const allActions = state.library.actions || [];
  const supportOf = new Map(allActions.map((row) => [row, actionPreviewSupport(row)]));
  const previewable = allActions.filter((row) => supportOf.get(row).ok).length;
  const rows = allActions.filter((row) =>
    (!state.actionGroup || row.group === state.actionGroup) &&
    (!state.actionKind || row.kind === state.actionKind) &&
    (!query || row.id.toLowerCase().includes(query) || row.action.toLowerCase().includes(query))
  ).map((row) => {
    const support = supportOf.get(row);
    const reason = support.ok ? '' : support.reason;
    return `<div class="action-row" title="${esc(reason)}">
      <span class="info"><strong>${esc(row.id)} <span class="badge m3">${esc(row.kind)}</span></strong>
        <small>${esc(row.group)} · action ${esc(row.action)} · stance ${esc(row.stance || '.runtime-default')}${row.prop ? ' · prop ' + esc(row.prop) : ''}</small></span>
      ${support.ok ? '' : '<span class="tag">Cần bối cảnh</span>'}
      <button class="btn small" type="button" data-act="preview-action" data-id="${esc(row.id)}"${support.ok ? '' : ` disabled title="${esc(reason)}"`}>Xem trước</button>
      <button class="btn small primary" type="button" data-act="add-action" data-id="${esc(row.id)}">+ Shot</button>
    </div>`;
  }).join('');
  const limits = state.library.speedLimits || { min: 0.5, max: 2 };
  return `<div class="search-row"><input id="actionSearch" class="input" type="search" placeholder="Tìm action / alias / combo..." value="${esc(state.actionQuery)}"></div>
    <div class="search-row">
      <select id="actionGroup"><option value="">Tất cả nhóm</option>${groups.map((group) => `<option value="${esc(group)}" ${state.actionGroup === group ? 'selected' : ''}>${esc(group || 'Tất cả nhóm')}</option>`).join('')}</select>
      <select id="actionKind"><option value="">Mọi loại</option>${kinds.filter(Boolean).map((kind) => `<option value="${kind}" ${state.actionKind === kind ? 'selected' : ''}>${kind}</option>`).join('')}</select>
    </div>
    <div class="inline-form" style="margin-bottom:10px">
      <div class="row"><label>Nhịp step/thoại</label><div><input id="speedRange" type="range" min="${limits.min}" max="${limits.max}" step="0.25" value="${state.speed}" style="width:100%"><small class="muted">${round(state.speed, 2)}× · ${esc(limits.note)}</small></div></div>
    </div>
    <div class="btn-row" style="margin-bottom:10px">
      <button class="btn small" type="button" data-act="quick-action" data-id="walk">Test walk</button>
      <button class="btn small" type="button" data-act="quick-action" data-id="sitDown">Test sit</button>
      <button class="btn small" type="button" data-act="quick-action" data-id="standUp">Test standUp</button>
    </div>
    <div id="actionPreview" class="preview-stage" style="aspect-ratio:400/300"><div style="inset:4px"></div></div>
    <div class="btn-row" style="margin-top:8px;gap:6px;flex-wrap:wrap">
      <button class="btn small" type="button" data-act="action-play">▶ Phát</button>
      <button class="btn small" type="button" data-act="action-pause">❚❚ Tạm dừng</button>
      <button class="btn small" type="button" data-act="action-restart">↺ Restart</button>
      <span class="muted" id="actionPreviewStatus" style="font-size:12px"></span>
    </div>
    <p class="muted" style="font-size:11px;margin:8px 0 0">${previewable}/${allActions.length} action xem trước trực tiếp; mục “Cần bối cảnh” vẫn thêm được vào scene bằng + Shot.</p>
    <div class="action-list" style="margin-top:10px">${rows || '<p class="muted">Không có action khớp.</p>'}</div>`;
}

function expressionsPanel() {
  const cards = (state.library.expressions || []).map((item) => `<div class="action-row">
      <span class="info"><strong>${esc(item.name)}</strong><small>${esc(item.id)} · ${esc(item.reviewStatus)}</small></span>
      <button class="btn small" type="button" data-act="preview-expr" data-id="${esc(item.id)}">Xem trước</button>
      <button class="btn small primary" type="button" data-act="apply-expr" data-id="${esc(item.id)}">+ Shot</button>
    </div>`).join('');
  return `<div class="inline-form">
      <div class="row"><label>Xem trước</label><div id="exprPreview" class="preview-stage" style="aspect-ratio:400/300"><div style="inset:2px"></div></div></div>
      <div class="row"><label>Từ shot</label><input id="exprStart" class="input" type="number" min="0" max="${Math.max(0, steps().length - 1)}" value="${state.expressionRange.start}"></div>
      <div class="row"><label>Đến shot</label><input id="exprEnd" class="input" type="number" min="0" max="${Math.max(0, steps().length - 1)}" value="${state.expressionRange.end}"></div>
    </div>
    <p class="muted" style="margin:10px 0">Chọn mood rồi áp dụng vào đoạn shot. Mood có thể đi cùng <code>say</code> hoặc đứng riêng trong shot.</p>
    <div class="action-list">${cards}</div>`;
}

function bindLeft() {
  if (state.tab === 'characters') {
    const search = $('charSearch');
    if (search) search.addEventListener('input', () => {
      state.charQuery = search.value;
      const caret = search.selectionStart;
      renderLeft();
      const next = $('charSearch');
      if (next) { next.focus(); next.setSelectionRange(caret, caret); }
    });
  }
  if (state.tab === 'backgrounds') {
    $('importBgBtn').addEventListener('click', importBackgroundFromForm);
  }
  if (state.tab === 'props') {
    const search = $('propSearch');
    if (search) search.addEventListener('input', () => {
      state.propQuery = search.value;
      const caret = search.selectionStart;
      renderLeft();
      const next = $('propSearch');
      if (next) { next.focus(); next.setSelectionRange(caret, caret); }
    });
  }
  if (state.tab === 'actions') {
    $('actionSearch').addEventListener('input', (event) => {
      state.actionQuery = event.target.value;
      const caret = event.target.selectionStart;
      renderLeft();
      const next = $('actionSearch');
      if (next) { next.focus(); next.setSelectionRange(caret, caret); }
    });
    $('actionGroup').addEventListener('change', (event) => { state.actionGroup = event.target.value; renderLeft(); });
    $('actionKind').addEventListener('change', (event) => { state.actionKind = event.target.value; renderLeft(); });
    const range = $('speedRange');
    range.addEventListener('input', () => {
      state.speed = clamp(number(range.value, 1), number(state.library.speedLimits.min, 0.5), number(state.library.speedLimits.max, 2));
      const small = range.parentElement.querySelector('small');
      if (small) small.textContent = `${round(state.speed, 2)}× · ${state.library.speedLimits.note}`;
    });
  }
  if (state.tab === 'expressions') {
    $('exprStart').addEventListener('change', (event) => { state.expressionRange.start = clamp(number(event.target.value), 0, Math.max(0, steps().length - 1)); });
    $('exprEnd').addEventListener('change', (event) => { state.expressionRange.end = clamp(number(event.target.value), 0, Math.max(0, steps().length - 1)); });
    previewExpression(state.expression).catch((error) => note('Preview biểu cảm lỗi: ' + esc(error.message), 'err'));
  }
}

function renderRight() {
  const body = $('rightBody');
  if (!state.project) { body.innerHTML = ''; return; }
  const selected = state.selected;
  const s = scene();
  if (selected.kind === 'character' && s.characters[selected.index]) {
    rightCharacter(selected.index, s.characters[selected.index], body);
  } else if (selected.kind === 'prop' && s.props && s.props[selected.index]) {
    rightProp(selected.index, s.props[selected.index], body);
  } else if (selected.kind === 'turn' && steps()[selected.index]) {
    rightTurn(selected.index, steps()[selected.index], body);
  } else {
    rightScene(body);
  }
  body.querySelectorAll('[data-field], [data-ui-field]').forEach((element) => element.addEventListener('change', onFieldChange));
}

function rightCharacter(index, who, body) {
  const options = characterOptions().map((item) => `<option value="${esc(item.id)}" ${item.id === who.id ? 'selected' : ''}>${esc(item.name)} · ${esc(item.id)}</option>`).join('');
  const names = (scene().characters || []).map((item) => item.name);
  const faceOptions = ['<option value="">—</option>', ...names.filter((name) => name !== who.name).map((name) => `<option value="${esc(name)}" ${who.faces === name ? 'selected' : ''}>${esc(name)}</option>`)].join('');
  const held = (state.library.heldProps || []).map((item) => item.kind);
  const holdOptions = ['<option value="">Không cầm</option>', ...held.map((kind) => `<option value="${kind}" ${who.holds === kind ? 'selected' : ''}>${kind}</option>`)].join('');
  const seat = typeof who.seated === 'string' ? who.seated : (who.seated ? 'true' : '');
  body.innerHTML = `<h3 style="margin-top:0">Instance #${index + 1}</h3>
    <div class="inline-form">
      <div class="row"><label>Name</label><input class="input mono" data-field="name" data-index="${index}" type="text" value="${esc(who.name)}"></div>
      <div class="row"><label>Asset ID</label><select data-field="id" data-index="${index}">${options}</select></div>
      <div class="row"><label>X</label><input class="input" data-field="x" data-index="${index}" type="number" step="10" value="${esc(who.x)}"></div>
      <div class="row"><label>Height</label><input class="input" data-field="height" data-index="${index}" type="number" step="10" value="${esc(who.height)}"></div>
      <div class="row"><label>Faces</label><select data-field="faces" data-index="${index}">${faceOptions}</select></div>
      <div class="row"><label>Holds</label><select data-field="holds" data-index="${index}">${holdOptions}</select></div>
      <div class="row"><label>Seated</label><select data-field="seated" data-index="${index}">
        <option value="" ${seat === '' ? 'selected' : ''}>Đứng</option>
        <option value="true" ${seat === 'true' ? 'selected' : ''}>Ngồi (không vẽ ghế)</option>
        <option value="chair" ${seat === 'chair' ? 'selected' : ''}>Ngồi ghế</option>
        <option value="stool" ${seat === 'stool' ? 'selected' : ''}>Ngồi ghế đẩu</option></select></div>
      <div class="row"><label>Enter</label><select data-field="enter" data-index="${index}">
        <option value="" ${!who.enter ? 'selected' : ''}>Có sẵn</option>
        <option value="left" ${who.enter === 'left' ? 'selected' : ''}>Từ trái</option>
        <option value="right" ${who.enter === 'right' ? 'selected' : ''}>Từ phải</option>
        <option value="true" ${who.enter === true ? 'selected' : ''}>Từ phía gần</option></select></div>
      <div class="row"><label>Ẩn đồ</label><input data-field="holdsHidden" data-index="${index}" type="checkbox" ${who.holdsHidden ? 'checked' : ''}></div>
    </div>
    <div class="btn-row" style="margin-top:12px">
      <button class="btn small" data-act="duplicate-instance" data-index="${index}" type="button">Nhân bản</button>
      <button class="btn small danger" data-act="delete-instance" data-index="${index}" type="button">Xoá instance</button>
    </div>
    <div class="prop-section"><h3>Snapshot config</h3><div class="mono muted" style="font-size:11px">
      ${state.project.snapshots[who.id] ? `Đã khoá config cho <b>${esc(who.id)}</b> — thay đổi library sau này không ảnh hưởng scene này.` : 'Asset upstream/preset: dùng runtime gốc, không cần snapshot.'}
    </div></div>`;
}

function rightProp(index, prop, body) {
  const kinds = [...(state.library.props || []), ...(state.library.heldProps || [])];
  const options = kinds.map((item) => `<option value="${esc(item.id)}" ${item.id === prop.kind ? 'selected' : ''}>${esc(item.name)} · ${esc(item.category)}</option>`).join('');
  const item = kinds.find((row) => row.id === prop.kind);
  body.innerHTML = `<h3 style="margin-top:0">Prop #${index + 1}</h3>
    <div class="inline-form">
      <div class="row"><label>Kind</label><select data-field="kind" data-index="${index}">${options}</select></div>
      <div class="row"><label>X</label><input class="input" data-field="x" data-index="${index}" type="number" step="10" value="${esc(prop.x)}"></div>
      <div class="row"><label>Height</label><input class="input" data-field="height" data-index="${index}" type="number" step="10" value="${esc(prop.height)}"></div>
      <div class="row"><label>Width</label><input class="input" data-field="width" data-index="${index}" type="number" step="10" value="${esc(prop.width)}"></div>
    </div>
    <div class="prop-section"><h3>Metadata library</h3><div class="mono muted" style="font-size:11px;line-height:1.7">
      anchors ${esc(item ? JSON.stringify(item.anchors) : '—')}<br>
      compatible ${esc(item ? (item.compatibleActions || []).join(', ') || '—' : '—')}<br>
      license ${esc(item ? item.license : '—')}<br>review ${esc(item ? item.reviewStatus : '—')}
    </div></div>
    <div class="btn-row" style="margin-top:12px"><button class="btn small danger" data-act="delete-prop" data-index="${index}" type="button">Xoá prop</button></div>`;
}

function rightTurn(index, turn, body) {
  const names = (scene().characters || []).map((who) => who.name);
  const whoOptions = names.map((name) => `<option value="${esc(name)}" ${turn.who === name ? 'selected' : ''}>${esc(name)}</option>`).join('');
  const moodOptions = ['', ...(state.library.expressions || []).map((item) => item.id)]
    .map((mood) => `<option value="${mood}" ${turn.mood === mood ? 'selected' : ''}>${mood || '—'}</option>`).join('');
  const shotOptions = SHOTS.map((shot) => `<option value="${shot}" ${String(turn.shot || '') === shot ? 'selected' : ''}>${shot || 'Mặc định'}</option>`).join('');
  const time = turnTimes()[index] || { start: 0, end: 1 };
  const doList = (Array.isArray(turn.do) ? turn.do : []).map((step, stepIndex) => `<div class="action-row">
      <span class="info"><small class="mono">${esc(JSON.stringify(step))}</small></span>
      <button class="btn small danger" type="button" data-act="remove-step" data-index="${index}" data-step="${stepIndex}">×</button></div>`).join('');
  body.innerHTML = `<h3 style="margin-top:0">Shot #${index + 1}</h3>
    <div class="inline-form">
      <div class="row"><label>Nhân vật</label><select data-field="who" data-index="${index}">${whoOptions}</select></div>
      <div class="row"><label>Lời thoại</label><textarea class="input" data-field="say" data-index="${index}" rows="3">${esc(turn.say || '')}</textarea></div>
      <div class="row"><label>Duration</label><input class="input" data-field="dur" data-index="${index}" type="number" min="0.5" max="30" step="0.1" value="${esc(turn.dur !== undefined ? turn.dur : round(time.end - time.start, 1))}"></div>
      <div class="row"><label>Start</label><input class="input" data-field="start" data-index="${index}" type="number" min="0" step="0.1" value="${time.start}"></div>
      <div class="row"><label>End</label><input class="input" data-field="end" data-index="${index}" type="number" min="0.5" step="0.1" value="${time.end}"></div>
      <div class="row"><label>Mood</label><select data-field="mood" data-index="${index}">${moodOptions}</select></div>
      <div class="row"><label>Camera</label><select data-field="shot" data-index="${index}">${shotOptions}</select></div>
      <div class="row"><label>Enter</label><select data-field="enter" data-index="${index}">
        <option value="" ${!turn.enter ? 'selected' : ''}>—</option>
        <option value="left" ${turn.enter === 'left' ? 'selected' : ''}>left</option>
        <option value="right" ${turn.enter === 'right' ? 'selected' : ''}>right</option>
        <option value="true" ${turn.enter === true ? 'selected' : ''}>true</option></select></div>
    </div>
    <div class="prop-section"><h3>Action steps</h3><div class="action-list">${doList || '<p class="muted">Chưa có action. Thêm từ tab Hành động.</p>'}</div></div>
    <div class="btn-row" style="margin-top:12px">
      <button class="btn small" data-act="move-turn" data-index="${index}" data-delta="-1" type="button">↑ Trước</button>
      <button class="btn small" data-act="move-turn" data-index="${index}" data-delta="1" type="button">↓ Sau</button>
      <button class="btn small danger" data-act="delete-turn" data-index="${index}" type="button">Xoá shot</button>
    </div>`;
}

function rightScene(body) {
  const s = scene();
  const ui = state.project.ui || {};
  const cap = ui.captionLayout || {};
  const rules = ui.storyRules || {};
  const build = state.build || {};
  const snapshots = Object.keys(state.project.snapshots || {});
  const capValue = (key, fallback) => cap[key] === undefined ? fallback : cap[key];
  const margin = (key, fallback) => (cap.safeMargins || {})[key] === undefined ? fallback : cap.safeMargins[key];
  const warnings = (build.warnings || []).length + (build.storyWarnings || []).length;
  body.innerHTML = `<h3 style="margin-top:0">Scene JSON</h3>
    <div class="mono muted" style="font-size:11px;margin-bottom:12px">v2/scenes/${esc(s.id)}.json</div>
    <div class="inline-form">
      <div class="row"><label>Kích thước</label><span class="mono">${esc(s.width)} × ${esc(s.height)}</span></div>
      <div class="row"><label>Seed</label><input class="input" data-field="scene.seed" type="number" value="${esc(s.seed || 7)}"></div>
      <div class="row"><label>Khoảng nghỉ</label><input class="input" data-field="scene.gap" type="number" min="0" max="3" step="0.05" value="${esc(s.gap !== undefined ? s.gap : 0.2)}"></div>
      <div class="row"><label>Phụ đề</label><input data-field="scene.captions" type="checkbox" ${s.captions ? 'checked' : ''}></div>
      <div class="row"><label>Camera</label><input data-field="scene.camera" type="checkbox" ${s.camera ? 'checked' : ''}></div>
    </div>
    <div class="prop-section"><h3>Bố cục phụ đề</h3><div class="inline-form">
      <div class="row"><label>Bật</label><input data-ui-field="captionLayout.enabled" type="checkbox" ${capValue('enabled', true) ? 'checked' : ''}></div>
      <div class="row"><label>Vị trí trên (%)</label><input class="input" data-ui-field="captionLayout.topPercent" type="number" min="0" max="100" value="${esc(capValue('topPercent', ''))}"></div>
      <div class="row"><label>Vị trí dưới (%)</label><input class="input" data-ui-field="captionLayout.bottomPercent" type="number" min="0" max="100" value="${esc(capValue('bottomPercent', ''))}"></div>
      <div class="row"><label>Chiều rộng (%)</label><input class="input" data-ui-field="captionLayout.widthPercent" type="number" min="30" max="98" value="${esc(capValue('widthPercent', ''))}"></div>
      <div class="row"><label>Cỡ chữ</label><input class="input" data-ui-field="captionLayout.fontSize" type="number" min="18" max="120" value="${esc(capValue('fontSize', ''))}"></div>
      <div class="row"><label>Màu chữ</label><input class="input" data-ui-field="captionLayout.color" type="color" value="${esc(capValue('color', '#f5f8fa'))}"></div>
      <div class="row"><label>Canh chữ</label><input data-ui-field="captionLayout.outline" type="checkbox" ${capValue('outline', true) ? 'checked' : ''}></div>
      <div class="row"><label>Nền phụ đề</label><input data-ui-field="captionLayout.background" type="checkbox" ${capValue('background', true) ? 'checked' : ''}></div>
      <div class="row"><label>Căn chỉnh</label><select data-ui-field="captionLayout.align">
        ${['center', 'left', 'right'].map((item) => `<option value="${item}" ${capValue('align', 'center') === item ? 'selected' : ''}>${item === 'center' ? 'Giữa' : item === 'left' ? 'Trái' : 'Phải'}</option>`).join('')}
      </select></div>
      <div class="row"><label>Tối đa ký tự</label><input class="input" data-ui-field="captionLayout.maxChars" type="number" min="8" max="200" value="${esc(capValue('maxChars', ''))}"></div>
      <div class="row"><label>Tối đa dòng</label><input class="input" data-ui-field="captionLayout.maxLines" type="number" min="1" max="4" value="${esc(capValue('maxLines', ''))}"></div>
      <div class="row"><label>Lề an toàn</label><span class="muted">trên ${esc(margin('top', ''))} · phải ${esc(margin('right', ''))} · dưới ${esc(margin('bottom', ''))} · trái ${esc(margin('left', ''))}</span></div>
    </div></div>
    <details class="advanced-panel">
      <summary>Nâng cao · cấu hình &amp; debug</summary>
      <div class="inline-form" style="margin-top:10px">
        <div class="row"><label>Lề trên</label><input class="input" data-ui-field="captionLayout.safeMargins.top" type="number" min="0" max="600" value="${esc(margin('top', ''))}"></div>
        <div class="row"><label>Lề phải</label><input class="input" data-ui-field="captionLayout.safeMargins.right" type="number" min="0" max="600" value="${esc(margin('right', ''))}"></div>
        <div class="row"><label>Lề dưới</label><input class="input" data-ui-field="captionLayout.safeMargins.bottom" type="number" min="0" max="600" value="${esc(margin('bottom', ''))}"></div>
        <div class="row"><label>Lề trái</label><input class="input" data-ui-field="captionLayout.safeMargins.left" type="number" min="0" max="600" value="${esc(margin('left', ''))}"></div>
        <div class="row"><label>Camera fill</label><input class="input" data-ui-field="captionLayout.cameraFill" type="number" min="0.2" max="1" step="0.01" value="${esc(capValue('cameraFill', ''))}"></div>
        <div class="row"><label>Camera Y</label><input class="input" data-ui-field="captionLayout.cameraCenterY" type="number" min="0" max="1" step="0.01" value="${esc(capValue('cameraCenterY', ''))}"></div>
        <div class="row"><label>Người uống</label><input class="input mono" data-ui-field="storyRules.drinker" type="text" placeholder="tên instance" value="${esc(rules.drinker || '')}"></div>
      </div>
      <div class="debug-grid mono">
        <span>Thời lượng render</span><b>${round(timelineDuration(), 2)}s</b>
        <span>Nguồn thời lượng</span><b>${esc(state.durationSource)}</b>
        <span>Timeline GSAP thô</span><b>${round(state.rawTimelineDuration, 2)}s</b>
        <span>Build duration</span><b>${esc(build.duration === undefined ? '—' : round(build.duration, 2) + 's')}</b>
        <span>Kích thước preview</span><b>${state.previewSize ? `${esc(state.previewSize.width)}×${esc(state.previewSize.height)}` : '—'}</b>
        <span>Cảnh báo</span><b>${warnings}</b>
        <span>Index SHA256</span><b>${esc((build.indexSha256 || '').slice(0, 16) || '—')}</b>
      </div>
      <div class="mono muted" style="font-size:11px;line-height:1.7;margin-top:10px">
        Snapshot: ${snapshots.length ? snapshots.map((id) => esc(id)).join('<br>') : 'Chưa có snapshot nào.'}
      </div>
    </details>`;
}

function onFieldChange(event) {
  const element = event.target;
  const field = element.dataset.field;
  const uiField = element.dataset.uiField;
  const index = number(element.dataset.index, -1);
  if (uiField) {
    const parts = uiField.split('.');
    const raw = element.type === 'checkbox' ? element.checked : (element.type === 'number' ? number(element.value, NaN) : element.value);
    commit(() => {
      const ui = state.project.ui || (state.project.ui = {});
      let target = ui;
      parts.slice(0, -1).forEach((part) => { target[part] = target[part] || {}; target = target[part]; });
      const key = parts[parts.length - 1];
      if (raw === '' || (typeof raw === 'number' && !Number.isFinite(raw))) delete target[key];
      else target[key] = raw;
    }, `Đã cập nhật ${uiField}. Bấm "Dựng composition" để áp dụng vào video.`);
    return;
  }
  if (!field) return;
  if (field === 'start' || field === 'end') {
    const target = number(element.value, 0);
    commit(() => {
      if (field === 'start') setTurnStart(index, target);
      else setTurnEnd(index, target);
    }, `Đã đổi ${field} của shot #${index + 1}. Start/end được biểu diễn bằng dur, gap và numeric pause trong Scene JSON.`);
    return;
  }
  commit(() => {
    const s = scene();
    if (field.startsWith('scene.')) {
      const key = field.slice(6);
      if (key === 'width' || key === 'height' || key === 'seed') s[key] = Math.round(number(element.value, key === 'seed' ? 7 : 1920));
      else if (key === 'gap') s.gap = clamp(number(element.value, 0.2), 0, 3);
      else s[key] = !!element.checked;
      return;
    }
    if (state.selected.kind === 'character' && index >= 0) {
      const who = s.characters[index];
      if (field === 'name') {
        const value = String(element.value || '').trim();
        if (!INSTANCE_ID.test(value) || s.characters.some((item, n) => n !== index && item.name === value)) {
          throw new Error(`Tên instance phải là định danh duy nhất: ${value}`);
        }
        const old = who.name;
        who.name = value;
        steps().forEach((entry) => {
          if (entry && entry.who === old) entry.who = value;
          if (entry && entry.faces === old) entry.faces = value;
          if (entry && Array.isArray(entry.together)) entry.together.forEach((turn) => {
            if (turn.who === old) turn.who = value;
            if (turn.faces === old) turn.faces = value;
          });
        });
      } else if (field === 'id') {
        who.id = element.value;
        ensureSnapshot(who.id);
      } else if (field === 'x' || field === 'height') who[field] = Math.round(number(element.value, 0));
      else if (field === 'faces' || field === 'holds') who[field] = element.value || undefined;
      else if (field === 'seated') who.seated = element.value === 'true' ? true : (element.value || undefined);
      else if (field === 'enter') who.enter = element.value === 'true' ? true : (element.value || undefined);
      else if (field === 'holdsHidden') who.holdsHidden = !!element.checked;
      Object.keys(who).forEach((key) => { if (who[key] === undefined) delete who[key]; });
    } else if (state.selected.kind === 'prop' && index >= 0) {
      const prop = s.props[index];
      if (field === 'kind') prop.kind = element.value;
      else prop[field] = Math.round(number(element.value, 0));
    } else if (state.selected.kind === 'turn' && index >= 0) {
      const turn = steps()[index];
      if (field === 'who') turn.who = element.value;
      else if (field === 'say') {
        const value = element.value.trim();
        if (value) turn.say = value; else delete turn.say;
      } else if (field === 'dur') turn.dur = clamp(number(element.value, 1.4), 0.5, 30);
      else if (field === 'mood') { if (element.value) turn.mood = element.value; else delete turn.mood; }
      else if (field === 'shot') {
        if (element.value) turn.shot = element.value; else delete turn.shot;
      } else if (field === 'enter') {
        if (element.value) turn.enter = element.value === 'true' ? true : element.value; else delete turn.enter;
      }
    }
  }, 'Đã cập nhật thuộc tính scene.');
}

function setTurnStart(index, target) {
  const entry = steps()[index];
  if (!entry || Array.isArray(entry.together)) return;
  const current = turnTimes()[index].start;
  const delta = round(target - current, 2);
  if (Math.abs(delta) < 0.01) return;
  entry.do = Array.isArray(entry.do) ? entry.do : [];
  if (delta > 0) {
    if (typeof entry.do[0] === 'number') entry.do[0] = round(entry.do[0] + delta, 2);
    else entry.do.unshift(round(delta, 2));
    return;
  }
  if (typeof entry.do[0] === 'number' && entry.do[0] + delta >= 0) {
    entry.do[0] = round(entry.do[0] + delta, 2);
    if (entry.do[0] === 0) entry.do.shift();
    return;
  }
  const previous = steps()[index - 1];
  if (previous) {
    const before = turnDuration(previous);
    const after = clamp(round(before + delta, 2), 0.5, 30);
    if (previous.dur !== undefined) previous.dur = after;
  }
}

function setTurnEnd(index, target) {
  const entry = steps()[index];
  if (!entry || Array.isArray(entry.together)) return;
  const start = turnTimes()[index].start;
  const duration = clamp(round(target - start, 2), 0.5, 30);
  if (entry.say) { entry.dur = duration; return; }
  entry.do = Array.isArray(entry.do) ? entry.do : [];
  const estimate = Math.max(0.8, (entry.do.filter((step) => typeof step !== 'number').length || 1) * 1.2);
  const hold = clamp(round(duration - estimate, 2), 0, 20);
  if (typeof entry.do[entry.do.length - 1] === 'number') entry.do[entry.do.length - 1] = hold;
  else entry.do.push(hold);
}

function renderTimeline() {
  const target = $('timeline');
  if (!state.project) { target.innerHTML = ''; return; }
  const duration = timelineDuration();
  const times = turnTimes();
  const rows = [];
  const background = activeBackground();
  rows.push({ label: 'Background', blocks: [{ start: 0, end: duration, label: background ? background.name : String((scene().background || {}).image || '—'), cls: '' }] });
  (scene().characters || []).forEach((who) => {
    const blocks = flattenTurns().filter((item) => item.turn && item.turn.who === who.name && (item.turn.do || item.turn.enter || item.turn.exit))
      .map((item) => ({ start: item.start, end: item.end, label: (item.turn.do || []).map((step) => Array.isArray(step) ? step[0] : step).join(' + ') || item.turn.enter || item.turn.exit || 'walk', cls: '', index: item.index }));
    rows.push({ label: `Action · ${who.name}`, blocks });
  });
  rows.push({ label: 'Biểu cảm', blocks: flattenTurns().filter((item) => item.turn && item.turn.mood)
    .map((item) => ({ start: item.start, end: item.end, label: item.turn.mood, cls: 'expr', index: item.index })) });
  const props = scene().props || [];
  const held = (scene().characters || []).filter((who) => who.holds).map((who) => `${who.name}:${who.holds}`);
  rows.push({ label: 'Đạo cụ', blocks: [
    ...props.map((prop) => ({ start: 0, end: duration, label: prop.kind, cls: 'prop' })),
    ...held.map((label) => ({ start: 0, end: duration, label, cls: 'prop' })),
  ] });
  rows.push({ label: 'Camera', blocks: flattenTurns().filter((item) => item.turn && item.turn.shot)
    .map((item) => ({ start: item.start, end: item.end, label: `shot ${item.turn.shot}`, cls: 'camera', index: item.index })) });
  const transitionBlocks = [];
  times.forEach((time, index) => {
    const next = times[index + 1];
    if (next && next.start > time.end) transitionBlocks.push({ start: time.end, end: next.start, label: `gap ${gap()}s`, cls: 'camera' });
  });
  (scene().characters || []).forEach((who) => flattenTurns().filter((item) => item.turn && item.turn.who === who.name && item.turn.enter)
    .forEach((item) => transitionBlocks.push({ start: Math.max(0, item.start - 0.6), end: item.start + 0.6, label: `enter ${who.name}`, cls: 'camera', index: item.index })));
  rows.push({ label: 'Chuyển cảnh', blocks: transitionBlocks });
  rows.push({ label: 'Text', blocks: flattenTurns().filter((item) => item.turn && item.turn.say)
    .map((item) => ({ start: item.start, end: item.end, label: item.turn.say, cls: 'text', index: item.index })) });

  const ticks = [];
  for (let t = 0; t <= duration; t += Math.max(1, Math.round(duration / 10))) {
    ticks.push(`<span style="left:${(t / duration * 100).toFixed(2)}%">${round(t, 0)}s</span>`);
  }
  const html = [`<div class="timeline-ruler">${ticks.join('')}</div>`];
  rows.forEach((row) => {
    const blocks = row.blocks.map((block) => {
      const left = clamp(block.start / duration * 100, 0, 100);
      const width = clamp((block.end - block.start) / duration * 100, 0.4, 100 - left);
      const selected = state.selected.kind === 'turn' && block.index === state.selected.index ? ' selected' : '';
      return `<div class="tl-block ${block.cls}${selected}" style="left:${left.toFixed(2)}%;width:${width.toFixed(2)}%" ${block.index !== undefined ? `data-act="select-turn" data-index="${block.index}"` : ''} title="${esc(block.label)}">${esc(block.label)}</div>`;
    }).join('');
    html.push(`<div class="tl-row"><div class="tl-label">${esc(row.label)}</div><div class="tl-lane">${blocks}<div class="tl-cursor"></div></div></div>`);
  });
  target.innerHTML = html.join('');
  $('timelineInfo').textContent = `${steps().length} shot · ${round(duration, 1)}s (${state.durationSource}) · ` +
    `GSAP thô ${round(state.rawTimelineDuration, 2)}s · ${(scene().characters || []).length} nhân vật`;
  updateTimelineCursor();
}

function updateTimelineCursor() {
  const duration = timelineDuration();
  const left = `${clamp(state.playhead / duration * 100, 0, 100).toFixed(2)}%`;
  document.querySelectorAll('.tl-cursor').forEach((cursor) => { cursor.style.left = left; });
}

function updateTransport() {
  const duration = timelineDuration();
  $('seek').max = String(round(duration, 2));
  $('seek').value = String(round(clamp(state.playhead, 0, duration), 2));
  $('timeLabel').textContent = `${round(state.playhead, 2)} / ${round(duration, 2)}s`;
  $('timeLabel').title = `Nguồn thời lượng: ${state.durationSource} · timeline GSAP thô: ${round(state.rawTimelineDuration, 2)}s`;
  updateTimelineCursor();
}

function renderAll() {
  if (!state.project) return;
  renderToolbar();
  renderLeft();
  renderRight();
  renderTimeline();
  updateTransport();
  const build = state.build;
  $('buildInfo').textContent = build && build.ok ? `Đã dựng · ${round(build.duration, 1)}s` : 'Chưa dựng';
  $('buildInfo').className = build && build.ok ? 'tag ready' : 'tag';
}

function frameDocument() {
  const frame = $('previewFrame');
  try { return frame.contentDocument || null; } catch { return null; }
}
function frameTl() {
  const doc = frameDocument();
  if (!doc || !doc.defaultView) return null;
  return (doc.defaultView.__timelines || {})[state.project.id] || null;
}

function compositionSize() {
  const s = scene();
  if (!s) return null;
  const width = number(s.width, 1920);
  const height = number(s.height, 1080);
  return width > 0 && height > 0 ? { width: Math.round(width), height: Math.round(height) } : null;
}

function applyPreviewLayout() {
  const wrap = $('previewWrap');
  const holder = $('previewHolder');
  const size = compositionSize();
  if (!wrap || !holder || !size) return;
  holder.hidden = false;
  holder.style.width = `${size.width}px`;
  holder.style.height = `${size.height}px`;
  const availWidth = Math.max(160, wrap.clientWidth - 32);
  const availHeight = Math.max(120, wrap.clientHeight - 32);
  const scale = state.viewMode === 'zoom' ? 1 : Math.min(availWidth / size.width, availHeight / size.height);
  holder.style.transform = `translate(-50%, -50%) scale(${Math.max(0.05, scale).toFixed(4)})`;
  wrap.classList.toggle('zoom', state.viewMode === 'zoom');
  $('fitBtn').classList.toggle('primary', state.viewMode === 'fit');
  $('zoomBtn').classList.toggle('primary', state.viewMode === 'zoom');
  state.previewSize = { width: size.width, height: size.height, scale: round(scale, 3), mode: state.viewMode };
  if (state.selected.kind === 'scene') renderRight();
}

function seek(time) {
  const tl = frameTl();
  state.playing = false;
  state.playhead = clamp(number(time, 0), 0, timelineDuration());
  if (tl) {
    tl.pause();
    tl.totalTime(state.playhead, false);
    const doc = frameDocument();
    try { if (doc && doc.defaultView && doc.defaultView.__set) doc.defaultView.__set.update(); } catch { /* preview only */ }
  }
  updateTransport();
  return !!tl;
}

function startTicker() {
  if (state.ticker) return;
  const tick = () => {
    if (state.playing) {
      const tl = frameTl();
      if (tl) {
        state.playhead = clamp(number(tl.time(), 0), 0, timelineDuration());
        updateTransport();
      }
    }
    state.ticker = requestAnimationFrame(tick);
  };
  state.ticker = requestAnimationFrame(tick);
}

async function loadPreview(reload = false) {
  if (!state.project) return;
  const frame = $('previewFrame');
  const base = `/v2/scenes/${encodeURIComponent(state.project.id)}/index.html`;
  const url = reload ? `${base}?t=${Date.now()}` : base;
  $('previewEmpty').hidden = true;
  $('previewHolder').hidden = false;
  applyPreviewLayout();
  if (frame.getAttribute('src') === url && !reload) return;
  frame.onload = () => {
    window.setTimeout(() => {
      const doc = frameDocument();
      const tl = frameTl();
      const stage = doc && doc.querySelector('[data-duration]');
      const fallback = number((state.timings || {}).duration, number((state.build || {}).duration, 0));
      const authoritative = number(stage && stage.dataset.duration, fallback);
      if (authoritative > 0) setDuration(authoritative, stage ? 'composition data-duration' : 'timings.json');
      state.rawTimelineDuration = tl ? round(number(tl.duration(), 0), 2) : 0;
      applyPreviewLayout();
      updateTransport();
      if (state.playhead > state.duration) seek(state.duration);
      note(`Preview đã nạp · ${durationLabel()} · timeline thô ${round(state.rawTimelineDuration, 2)}s (chỉ để debug).`, 'warn');
    }, 100);
  };
  frame.src = url;
}

async function loadScene(id) {
  const project = await api('/scenes/' + encodeURIComponent(id));
  state.project = project;
  state.build = project.build || null;
  state.selected = { kind: 'scene', index: -1 };
  state.dirty = false;
  state.undo = [];
  state.redo = [];
  state.playhead = 0;
  state.playing = false;
  setDuration(number(project.build && (project.build.timelineDuration || project.build.duration), 0), 'build.json');
  try { state.timings = await fetchJson(`/v2/scenes/${encodeURIComponent(id)}/timings.json`); }
  catch { state.timings = null; }
  renderAll();
  await loadPreview();
  status('Đã mở ' + id);
}

async function refreshSceneList() {
  const result = await api('/scenes');
  state.sceneList = result.scenes || [];
  const picker = $('scenePicker');
  picker.innerHTML = state.sceneList.map((item) => `<option value="${esc(item.id)}">${esc(item.name)} · ${esc(item.id)}</option>`).join('');
  if (state.project) picker.value = state.project.id;
}

async function save() {
  if (!state.project) return null;
  const payload = {
    id: state.project.id, name: state.project.name,
    scene: state.project.scene, snapshots: state.project.snapshots || {},
    ui: state.project.ui || {},
  };
  const result = await post('/scenes', payload);
  state.dirty = false;
  state.project.version = result.version || (number(state.project.version, 0) + 1);
  renderToolbar();
  await refreshSceneList();
  note(`Đã lưu v2/scenes/${esc(state.project.id)}.json và project meta.`, 'warn');
  status('Đã lưu scene');
  return result;
}

async function validate() {
  if (!state.project) return false;
  if (state.dirty) await save();
  const result = await api(`/scenes/${encodeURIComponent(state.project.id)}/validate`);
  state.validation = result;
  if (state.selected.kind === 'scene') renderRight();
  if (!result.ok) {
    status('Kiểm tra kỹ thuật CHƯA đạt', true);
    note('Lỗi kỹ thuật: ' + esc((result.problems || []).slice(0, 8).join(' · ')), 'err');
    return false;
  }
  const technical = result.technicalWarnings || [];
  const story = result.storyWarnings || [];
  if (technical.length || story.length) {
    status('Kiểm tra kỹ thuật PASS · có cảnh báo');
    note(`Kỹ thuật: ${technical.length} cảnh báo · câu chuyện: ${story.length} cảnh báo. ` +
      esc([...technical, ...story].slice(0, 4).join(' · ')), 'warn');
  } else {
    status('Kiểm tra kỹ thuật PASS');
    note('Kiểm tra kỹ thuật PASS: field/schema đúng; không phát hiện cảnh báo stance/prop/câu chuyện.', 'warn');
  }
  return true;
}

async function build() {
  if (!state.project) return null;
  if (state.dirty) await save();
  status('Đang compile Scene JSON…');
  const result = await post(`/scenes/${encodeURIComponent(state.project.id)}/build`, {});
  state.build = result;
  if (!result.ok) {
    status('Dựng composition lỗi', true);
    note('Dựng composition lỗi: ' + esc((result.errors || []).slice(0, 6).join(' · ')), 'err');
    return result;
  }
  setDuration(number(result.timelineDuration || result.duration, 0), 'timings.json');
  try { state.timings = await fetchJson(`/v2/scenes/${encodeURIComponent(state.project.id)}/timings.json`); }
  catch { state.timings = null; }
  renderAll();
  await loadPreview(true);
  status(`Dựng xong · ${round(result.duration, 1)}s`);
  const warnings = (result.warnings || []).length + (result.storyWarnings || []).length;
  note(`Dựng OK: ${round(result.duration, 1)}s · timeline thô ${round(result.rawTimelineDuration || 0, 2)}s · ` +
    `${esc(result.output)} · snapshot ${esc((result.snapshots || []).join(', ') || '—')} · cảnh báo ${warnings}`, 'warn');
  return result;
}

function addCharacter(id) {
  const option = optionFor(id);
  if (!option) return;
  const existing = new Set((scene().characters || []).map((who) => who.name));
  let name = 'c' + (scene().characters.length + 1);
  while (existing.has(name)) name = 'c' + (number(name.slice(1), 0) + 1);
  const count = scene().characters.length;
  commit(() => {
    const x = count === 0 ? 960 : round(420 + count * (1200 / Math.max(1, count + 1)), 0);
    scene().characters.push({ name, id, x, height: isVertical() ? 680 : 760 });
    ensureSnapshot(id);
    state.selected = { kind: 'character', index: scene().characters.length - 1 };
  }, `Đã thêm instance ${name} (${option.name}).`);
}

function addProp(id) {
  const item = [...(state.library.props || []), ...(state.library.heldProps || [])].find((row) => row.id === id);
  if (!item) return;
  if (item.category === 'held') {
    const who = state.selected.kind === 'character' && scene().characters[state.selected.index]
      ? scene().characters[state.selected.index] : scene().characters[0];
    if (!who) { note('Cần một nhân vật trong cảnh để cầm đạo cụ.', 'err'); return; }
    commit(() => { who.holds = item.kind; delete who.holdsHidden; }, `Đã cho ${who.name} cầm ${item.kind} (chưa tuyên bố tương tác runtime).`);
    return;
  }
  commit(() => {
    scene().props = scene().props || [];
    scene().props.push({ kind: item.kind, x: round(number(scene().width, 1920) / 2, 0), height: item.kind === 'table' ? 620 : 760 });
    state.selected = { kind: 'prop', index: scene().props.length - 1 };
  }, `Đã thêm prop ${item.kind}.`);
}

function applyBackground(id) {
  const item = state.backgrounds.find((row) => row.id === id);
  if (!item) return;
  commit(() => {
    const file = isVertical() && item.verticalImage ? item.verticalImage : item.image;
    const previous = scene().background || {};
    scene().background = { image: '../data/backgrounds/' + file, wallDark: previous.wallDark || '#0a1a24' };
    if (isVertical() && !item.verticalImage) {
      note(`Bối cảnh ${item.name} không có biến thể dọc; Scene B nên dùng Sân nhà hoặc ảnh nhập dọc.`, 'warn');
    }
  }, `Đã dùng bối cảnh ${item.name}.`);
}

function useVertical(value) {
  commit(() => {
    scene().width = value ? 1080 : 1920;
    scene().height = value ? 1920 : 1080;
    const active = activeBackground();
    if (active) {
      const file = value && active.verticalImage ? active.verticalImage : active.image;
      scene().background.image = '../data/backgrounds/' + file;
    }
  }, value ? 'Đã chuyển khung 1080×1920.' : 'Đã chuyển khung 1920×1080.');
}

async function importBackgroundFromForm() {
  const file = $('bgFile').files[0];
  if (!file) { note('Chọn tệp PNG/JPG/SVG trước.', 'err'); return; }
  const name = $('bgName').value.trim() || file.name.replace(/\.[^.]+$/, '');
  const id = name.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 48) || 'imported_bg';
  const dataUrl = await new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result));
    reader.onerror = () => reject(new Error('Không đọc được tệp'));
    reader.readAsDataURL(file);
  });
  try {
    const result = await post('/backgrounds', { id, name, group: $('bgGroup').value.trim() || 'Nhập từ máy', floorLine: number($('bgFloor').value, 760), dataUrl });
    state.backgrounds = (await fetchJson('/v2/data/backgrounds/index.json')).items || [];
    renderLeft();
    note(`Đã nhập ${esc(result.item.name)} · ${esc(result.item.image)}. reviewStatus=${esc(result.item.reviewStatus)}`, 'warn');
  } catch (error) {
    note('Từ chối background: ' + esc(error.message), 'err');
  }
}

function previewHost(kind) {
  const host = $(kind === 'expr' ? 'exprPreview' : 'actionPreview');
  if (!host) return null;
  return host.firstElementChild || host;
}

async function rigFor(id, options = {}) {
  const option = optionFor(id);
  const record = option && option.record;
  const config = id && state.project.snapshots[id] ? state.project.snapshots[id] : undefined;
  return mount(previewHost(id === '__expr__' ? 'expr' : 'action'), record || (option ? null : null), { config, view: FULL_VIEW, ...options });
}

function stopActionPreview() {
  const tl = state.actionPreviewTl;
  if (tl && typeof tl.kill === 'function') {
    try { tl.pause(0); tl.kill(); } catch {}
  }
  state.actionPreviewTl = null;
}

function setActionPreviewStatus(text) {
  const el = document.getElementById('actionPreviewStatus');
  if (el) el.textContent = text || '';
}

function playActionPreview() {
  const tl = state.actionPreviewTl;
  if (!tl) { note('Chưa có action preview để phát', 'warn'); return; }
  tl.play();
  setActionPreviewStatus('Đang phát: ' + (state.actionPreviewId || ''));
}

function pauseActionPreview() {
  const tl = state.actionPreviewTl;
  if (!tl) { note('Chưa có action preview để tạm dừng', 'warn'); return; }
  tl.pause();
  setActionPreviewStatus('Tạm dừng: ' + (state.actionPreviewId || ''));
}

function restartActionPreview() {
  const tl = state.actionPreviewTl;
  if (!tl) { note('Chưa có action preview để restart', 'warn'); return; }
  tl.pause(0);
  tl.play();
  setActionPreviewStatus('Restart: ' + (state.actionPreviewId || ''));
}

async function previewAction(id) {
  let row = state.library && state.library.actions && state.library.actions.find((item) => item.id === id);

  if (!row) {
    try {
      const catalogResp = await fetch('/tools/action-catalog.json', { cache: 'no-store' });
      if (!catalogResp.ok) throw new Error('HTTP ' + catalogResp.status);
      const catalog = await catalogResp.json();
      const people = Array.isArray(catalog.people) ? catalog.people : [];
      const catalogEntry = people.find((item) => item.label === id || item.id === id);
      if (catalogEntry && Array.isArray(catalogEntry.steps) && catalogEntry.steps.length) {
        row = { id: catalogEntry.label || catalogEntry.id || id, kind: 'catalog', steps: catalogEntry.steps };
      }
    } catch (e) {
      console.warn('[scene] catalog fallback failed', e);
    }
  }

  if (!row) {
    const allActions = (state.library && state.library.allActions) || [];
    row = allActions.find((item) => item.id === id) || allActions.find((item) => item.label === id);
  }

  if (!row) {
    note('Không tìm thấy action ID: ' + id, 'err');
    setActionPreviewStatus('Lỗi: không tìm thấy action');
    return;
  }

  stopActionPreview();
  const support = actionPreviewSupport(row);
  if (!support.ok) {
    note(support.reason, 'warn');
    setActionPreviewStatus('Không preview: cần bối cảnh');
    status(support.reason);
    return;
  }

  const character = state.selected.kind === 'character' && scene().characters[state.selected.index]
    ? scene().characters[state.selected.index] : scene().characters[0];
  const rig = await rigFor(character ? character.id : 'default', { items: support.items, itemsHidden: support.itemsHidden });

  const missing = support.names.find((name) => typeof rig[name] !== 'function');
  if (missing) {
    const msg = 'Rig không hỗ trợ action: ' + missing;
    note(msg, 'err');
    setActionPreviewStatus('Lỗi: ' + missing);
    status(msg);
    console.error('[scene] previewAction unsupported', { id, actionName: missing, character: character ? character.id : null });
    return;
  }

  try {
    const tl = sequence(rig, support.steps, { gap: 0.08 });
    state.actionPreviewTl = tl;
    state.actionPreviewId = id;
    rig.render();
    if (tl && typeof tl.play === 'function') tl.play();
    setActionPreviewStatus('Đang phát: ' + id);
    status(`Preview ${row.kind || 'action'}: ${id}`);
  } catch (err) {
    console.error('[scene] previewAction failed', err);
    note('Preview lỗi: ' + (err && err.message ? err.message : String(err)), 'err');
    setActionPreviewStatus('Lỗi preview');
  }
}

function stopExprPreview() {
  const tl = state.exprPreviewTl;
  if (tl && typeof tl.kill === 'function') {
    try { tl.pause(0); tl.kill(); } catch {}
  }
  state.exprPreviewTl = null;
}

async function previewExpression(id) {
  const character = state.selected.kind === 'character' && scene().characters[state.selected.index]
    ? scene().characters[state.selected.index] : scene().characters[0];
  stopExprPreview();
  const rig = await mount(previewHost('expr'), (optionFor(character ? character.id : 'default') || {}).record || null,
    { config: character && state.project.snapshots[character.id] ? state.project.snapshots[character.id] : undefined });
  setView(rig, 'face');
  const faceBox = rig.svg.viewBox.baseVal;
  if (faceBox && faceBox.width) {
    const pad = Math.max(faceBox.width, faceBox.height) * 0.64;
    const cx = faceBox.x + faceBox.width / 2, cy = faceBox.y + faceBox.height / 2 + pad * 0.12;
    rig.svg.setAttribute('viewBox', `${cx - pad} ${cy - pad} ${pad * 2} ${pad * 2}`);
  }
  try {
    const tl = sequence(rig, [['express', id, 1.2]], { gap: 0 });
    state.exprPreviewTl = tl;
    state.exprPreviewId = id;
    state.expression = id;
    rig.render();
    if (tl && typeof tl.play === 'function') tl.play();
    status('Preview expression: ' + id);
  } catch (err) {
    console.error('[scene] previewExpression failed', err);
    note('Preview expression lỗi: ' + (err && err.message ? err.message : String(err)), 'err');
  }
}

function slowPause(row) {
  const base = number(row && row.durationHint, 1.2);
  const extra = base * (1 / state.speed - 1);
  return extra > 0.05 ? round(extra, 2) : 0;
}

function addActionToTurn(id, targetIndex = null) {
  const row = state.library.actions.find((item) => item.id === id);
  if (!row) return;
  const character = state.selected.kind === 'character' && scene().characters[state.selected.index]
    ? scene().characters[state.selected.index] : scene().characters[0];
  if (!character) { note('Cần một nhân vật trong cảnh để thêm action.', 'err'); return; }
  const pause = slowPause(row);
  commit(() => {
    let index = targetIndex;
    if (index === null || !steps()[index] || Array.isArray(steps()[index].together)) {
      steps().push({ who: character.name, do: [] });
      index = steps().length - 1;
    }
    const turn = steps()[index];
    if (turn.who !== character.name) turn.who = character.name;
    turn.do = Array.isArray(turn.do) ? turn.do : [];
    turn.do.push(...clone(row.steps || []));
    if (pause) turn.do.push(pause);
    if (turn.say) {
      const estimate = round(0.6 + 0.36 * String(turn.say).split(/\s+/).length, 1);
      turn.dur = Math.max(0.5, round(estimate / state.speed, 2));
    }
    state.selected = { kind: 'turn', index };
  }, `Đã thêm ${row.kind} ${id} vào shot #${(targetIndex === null ? steps().length : targetIndex + 1)}. Nhịp step/thoại ${round(state.speed, 2)}×.`);
}

function applyExpression(id) {
  const start = clamp(number(state.expressionRange.start, 0), 0, Math.max(0, steps().length - 1));
  const end = clamp(number(state.expressionRange.end, start), start, Math.max(0, steps().length - 1));
  const character = state.selected.kind === 'character' && scene().characters[state.selected.index]
    ? scene().characters[state.selected.index] : scene().characters[0];
  if (!character) { note('Cần một nhân vật để áp dụng biểu cảm.', 'err'); return; }
  commit(() => {
    for (let index = start; index <= end; index += 1) {
      const entry = steps()[index];
      if (!entry) continue;
      if (Array.isArray(entry.together)) {
        const turn = entry.together.find((item) => item.who === character.name) || entry.together[0];
        if (turn) turn.mood = id;
      } else if (!entry.who || entry.who === character.name) entry.mood = id;
    }
    state.selected = { kind: 'turn', index: start };
  }, `Đã áp dụng mood ${id} cho shot ${start + 1}–${end + 1}.`);
}

function addTurn() {
  const character = state.selected.kind === 'character' && scene().characters[state.selected.index]
    ? scene().characters[state.selected.index] : scene().characters[0];
  if (!character) { note('Cần một nhân vật để thêm shot.', 'err'); return; }
  commit(() => {
    steps().push({ who: character.name, say: 'Lời thoại mới.', dur: 2.4, mood: 'happy', shot: 'full' });
    state.selected = { kind: 'turn', index: steps().length - 1 };
  }, 'Đã thêm shot mới.');
}

function moveTurn(index, delta) {
  const target = index + delta;
  if (index < 0 || target < 0 || target >= steps().length) return;
  commit(() => {
    const list = steps();
    [list[index], list[target]] = [list[target], list[index]];
    state.selected = { kind: 'turn', index: target };
  }, 'Đã đổi sequence của shot.');
}

function deleteTurn(index) {
  if (index < 0 || !steps()[index]) return;
  commit(() => { steps().splice(index, 1); state.selected = { kind: 'scene', index: -1 }; }, 'Đã xoá shot.');
}

function removeStep(index, stepIndex) {
  const turn = steps()[index];
  if (!turn || !Array.isArray(turn.do)) return;
  commit(() => { turn.do.splice(stepIndex, 1); }, 'Đã xoá action step.');
}

function uniqueSceneId(base) {
  const ids = new Set(state.sceneList.map((item) => item.id));
  let id = base;
  let n = 2;
  while (ids.has(id)) id = `${base}-${n++}`;
  return id;
}

function newScene() {
  const id = uniqueSceneId('m3-new-scene');
  const sceneData = {
    id, seed: 7, width: 1920, height: 1080,
    background: { image: '../data/backgrounds/living-room.svg', wallDark: '#ecd6b9' },
    characters: [
      { name: 'a', id: 'default', x: 760, height: 760, faces: 'b' },
      { name: 'b', id: 'mother', x: 1160, height: 760, faces: 'a' },
    ],
    props: [{ kind: 'table', x: 960, height: 620, width: 260 }],
    script: [
      { who: 'a', say: 'Chào bạn, cùng thử Scene Studio nhé.', dur: 3, mood: 'happy', shot: 'wide' },
      { who: 'b', say: 'Ừ, mình dựng bằng Scene JSON thật.', dur: 3, mood: 'happy', shot: 'chest' },
    ],
    camera: true, captions: true, gap: 0.2,
  };
  const snapshots = {};
  const config = snapshotFor('mother');
  if (config) snapshots.mother = config;
  state.project = { id, name: id, scene: sceneData, snapshots, ui: { selected: null, lastTab: 'characters' } };
  state.build = null;
  state.timings = null;
  setDuration(0, 'estimate');
  state.rawTimelineDuration = 0;
  state.playhead = 0;
  state.dirty = true;
  state.undo = [];
  state.redo = [];
  state.selected = { kind: 'scene', index: -1 };
  $('previewFrame').removeAttribute('src');
  $('previewHolder').hidden = true;
  $('previewEmpty').hidden = false;
  renderAll();
  note('Scene mới tạo. Bấm Lưu để ghi vào v2/data/scenes.', 'warn');
}

async function importData(data, { persist = true } = {}) {
  const source = data && data.scene ? data.scene : data;
  if (!source || !SCENE_ID.test(String(source.id || ''))) throw new Error('Scene JSON cần id hợp lệ');
  const sceneData = copy(source);
  const id = persist ? uniqueSceneId(String(sceneData.id)) : String(sceneData.id);
  sceneData.id = id;
  state.project = {
    id, name: (data && data.name) || id, scene: sceneData,
    snapshots: copy((data && data.snapshots) || {}), ui: copy((data && data.ui) || {}),
  };
  state.build = null;
  state.timings = null;
  setDuration(0, 'estimate');
  state.rawTimelineDuration = 0;
  state.playhead = 0;
  state.undo = [];
  state.redo = [];
  state.selected = { kind: 'scene', index: -1 };
  if (persist) await save();
  renderAll();
  if (persist) await loadPreview(true);
  note(`Đã import ${esc(id)}.`, 'warn');
  return id;
}

async function importProject() {
  try {
    await importData(await pickJson());
  } catch (error) {
    note('Import thất bại: ' + esc(error.message), 'err');
  }
}

function exportFiles() {
  if (!state.project) return;
  downloadJson(`${state.project.id}.scene.json`, state.project.scene);
  downloadJson(`${state.project.id}.project.json`, {
    id: state.project.id, name: state.project.name, version: state.project.version || 1,
    sceneFile: `v2/scenes/${state.project.id}.json`, scene: state.project.scene,
    snapshots: state.project.snapshots || {}, ui: state.project.ui || {},
  });
}

async function openRenderModal() {
  if (!state.project) return;
  $('renderModal').hidden = false;
  $('renderSceneName').textContent = state.project.name || state.project.id;
  $('renderOutput').value = `v2/output/${state.project.id}.mp4`;
  $('renderStatus').textContent = 'Chưa bắt đầu · timeout 900s';
  $('renderFill').style.width = '0%';
  $('renderPct').textContent = '0%';
  $('renderLog').textContent = 'Chưa có log.';
  $('cancelRenderBtn').disabled = true;
  $('startRenderBtn').disabled = false;
  if (state.dirty) await save();
  if (!state.build || !state.build.ok) await build();
  $('renderSummary').textContent = `Luồng: Kiểm tra → Dựng composition → Xem trước → Xuất MP4 · ${round(state.build.duration, 1)}s · ${number(state.project.scene.width, 1920)}×${number(state.project.scene.height, 1080)} @ 30fps.`;
}

function closeRenderModal() {
  if (state.renderTimer) window.clearInterval(state.renderTimer);
  state.renderTimer = null;
  $('renderModal').hidden = true;
}

function renderJobView(job) {
  state.renderJob = job;
  $('renderStatus').textContent = `${job.status || 'queued'} · ${job.scene || ''}`;
  const pct = clamp(number(job.progress, 0), 0, 100);
  $('renderFill').style.width = pct + '%';
  $('renderPct').textContent = pct + '%';
  $('renderOutput').value = job.output || `v2/output/${state.project.id}.mp4`;
  const lines = [];
  if (job.error) lines.push('ERROR ' + job.error);
  if (job.seconds) lines.push(`seconds ${job.seconds}`);
  if (job.command) lines.push('$ ' + job.command);
  lines.push(...(job.logTail || []));
  $('renderLog').textContent = lines.join('\n') || 'Chưa có log.';
  $('cancelRenderBtn').disabled = ['done', 'error', 'timeout', 'cancelled'].includes(job.status) || !job.id;
  $('startRenderBtn').disabled = ['queued', 'running'].includes(job.status);
  if (['done', 'error', 'timeout', 'cancelled'].includes(job.status)) {
    if (state.renderTimer) window.clearInterval(state.renderTimer);
    state.renderTimer = null;
    status(`Render ${job.status}`, !['done'].includes(job.status));
    note(`Render ${job.status}: ${esc(job.output)}${job.error ? ' · ' + esc(job.error) : ''}`, job.status === 'done' ? 'warn' : 'err');
  }
}

async function pollRender() {
  if (!state.renderJob) return;
  try {
    renderJobView(await api('/render/' + encodeURIComponent(state.renderJob.id)));
  } catch (error) {
    $('renderLog').textContent = 'Không đọc được job: ' + error.message;
  }
}

async function startRender() {
  if (!state.build || !state.build.ok) await build();
  try {
    const result = await post('/render', { id: state.project.id, output: `v2/output/${state.project.id}.mp4` });
    renderJobView(result.job || { id: result.job, status: 'queued', scene: state.project.id });
    state.renderTimer = window.setInterval(pollRender, 1500);
    status('Render job đã xếp hàng');
  } catch (error) {
    note('Không start render: ' + esc(error.message), 'err');
  }
}

function wire() {
  $('scenePicker').addEventListener('change', (event) => {
    loadScene(event.target.value).catch((error) => note('Mở scene lỗi: ' + esc(error.message), 'err'));
  });
  $('openBtn').addEventListener('click', () => $('scenePicker').focus());
  $('newBtn').addEventListener('click', newScene);
  $('saveBtn').addEventListener('click', () => save().catch((error) => note('Lưu lỗi: ' + esc(error.message), 'err')));
  $('importBtn').addEventListener('click', importProject);
  $('exportSceneBtn').addEventListener('click', () => { if (state.dirty) save().then(() => exportFiles()); else exportFiles(); });
  $('exportProjectBtn').addEventListener('click', () => { if (state.dirty) save().then(() => exportFiles()); else exportFiles(); });
  $('undoBtn').addEventListener('click', undo);
  $('redoBtn').addEventListener('click', redo);
  $('validateBtn').addEventListener('click', () => validate().catch((error) => note('Validate lỗi: ' + esc(error.message), 'err')));
  $('buildBtn').addEventListener('click', () => build().catch((error) => note('Dựng composition lỗi: ' + esc(error.message), 'err')));
  $('previewBtn').addEventListener('click', () => loadPreview(true));
  $('renderBtn').addEventListener('click', () => openRenderModal().catch((error) => note('Render lỗi: ' + esc(error.message), 'err')));
  $('sceneName').addEventListener('change', (event) => {
    const value = event.target.value.trim();
    if (!value) return;
    commit(() => { state.project.name = value; }, 'Đã đổi tên project.');
  });
  $('sceneId').addEventListener('change', (event) => {
    const value = event.target.value.trim();
    if (!SCENE_ID.test(value)) { note('Scene ID: chữ thường, số, _ hoặc -, tối đa 64 ký tự.', 'err'); renderToolbar(); return; }
    if (value === state.project.id) return;
    commit(() => {
      state.project.id = value;
      state.project.scene.id = value;
      state.build = null;
      setDuration(0, 'estimate');
      state.rawTimelineDuration = 0;
    }, 'Đã đổi ID. Bấm Lưu để tạo scene mới với ID này.');
  });

  $('playBtn').addEventListener('click', () => {
    const tl = frameTl();
    if (!tl) { note('Preview chưa có timeline — bấm Dựng composition trước.', 'warn'); return; }
    tl.play();
    state.playing = true;
    startTicker();
  });
  $('pauseBtn').addEventListener('click', () => {
    const tl = frameTl();
    if (tl) tl.pause();
    state.playing = false;
  });
  $('stopBtn').addEventListener('click', () => {
    const tl = frameTl();
    if (tl) { tl.pause(); tl.totalTime(0, false); }
    state.playing = false;
    state.playhead = 0;
    updateTransport();
  });
  $('seek').addEventListener('input', (event) => seek(number(event.target.value, 0)));
  $('fitBtn').addEventListener('click', () => { state.viewMode = 'fit'; applyPreviewLayout(); });
  $('zoomBtn').addEventListener('click', () => { state.viewMode = 'zoom'; applyPreviewLayout(); });
  if (window.ResizeObserver) new ResizeObserver(() => applyPreviewLayout()).observe($('previewWrap'));
  else window.addEventListener('resize', () => applyPreviewLayout());

  $('leftTabs').addEventListener('click', (event) => {
    const button = event.target.closest('[data-tab]');
    if (!button) return;
    state.tab = button.dataset.tab;
    if (state.project) state.project.ui.lastTab = state.tab;
    renderLeft();
  });

  $('leftBody').addEventListener('click', async (event) => {
    const button = event.target.closest('[data-act]');
    if (!button) return;
    const action = button.dataset.act;
    const id = button.dataset.id;
    const index = number(button.dataset.index, -1);
    try {
      if (action === 'select-instance') { state.selected = { kind: 'character', index }; renderAll(); }
      else if (action === 'add-character') addCharacter(id);
      else if (action === 'apply-bg') applyBackground(id);
      else if (action === 'apply-prop') addProp(id);
      else if (action === 'preview-action') await previewAction(id);
      else if (action === 'add-action') addActionToTurn(id, state.selected.kind === 'turn' ? state.selected.index : null);
      else if (action === 'quick-action') { await previewAction(id); addActionToTurn(id, state.selected.kind === 'turn' ? state.selected.index : null); }
      else if (action === 'action-play') playActionPreview();
      else if (action === 'action-pause') pauseActionPreview();
      else if (action === 'action-restart') restartActionPreview();
      else if (action === 'preview-expr') await previewExpression(id);
      else if (action === 'apply-expr') applyExpression(id);
    } catch (error) {
      note('Thao tác lỗi: ' + esc(error.message), 'err');
    }
  });

  $('rightBody').addEventListener('click', (event) => {
    const button = event.target.closest('[data-act]');
    if (!button) return;
    const action = button.dataset.act;
    const index = number(button.dataset.index, -1);
    if (action === 'duplicate-instance') {
      const who = scene().characters[index];
      if (!who) return;
      const names = new Set(scene().characters.map((item) => item.name));
      let name = who.name + '_copy';
      let n = 2;
      while (names.has(name)) name = who.name + '_copy' + n++;
      commit(() => {
        scene().characters.push({ ...copy(who), name });
        state.selected = { kind: 'character', index: scene().characters.length - 1 };
      }, `Đã nhân bản instance ${name}.`);
    } else if (action === 'delete-instance') {
      const who = scene().characters[index];
      if (!who) return;
      commit(() => {
        scene().characters.splice(index, 1);
        steps().forEach((entry) => {
          if (entry.who === who.name) delete entry.who;
          if (Array.isArray(entry.together)) entry.together = entry.together.filter((turn) => turn.who !== who.name);
          if (entry.faces === who.name) delete entry.faces;
        });
        steps().filter((entry) => (entry.say && !entry.who) || (Array.isArray(entry.together) && !entry.together.length))
          .forEach((entry) => { entry.__remove = true; });
        scene().script = steps().filter((entry) => !entry.__remove);
        state.selected = { kind: 'scene', index: -1 };
      }, `Đã xoá instance ${who.name} và các shot liên quan.`);
    } else if (action === 'delete-prop') {
      commit(() => { scene().props.splice(index, 1); state.selected = { kind: 'scene', index: -1 }; }, 'Đã xoá prop.');
    } else if (action === 'move-turn') moveTurn(index, number(button.dataset.delta, 0));
    else if (action === 'delete-turn') deleteTurn(index);
    else if (action === 'remove-step') removeStep(index, number(button.dataset.step, -1));
  });

  $('timeline').addEventListener('click', (event) => {
    const block = event.target.closest('[data-act="select-turn"]');
    if (!block) return;
    state.selected = { kind: 'turn', index: number(block.dataset.index, -1) };
    renderAll();
    const time = turnTimes()[state.selected.index];
    if (time) seek(time.start);
  });
  $('addTurnBtn').addEventListener('click', addTurn);
  $('moveTurnUpBtn').addEventListener('click', () => moveTurn(state.selected.kind === 'turn' ? state.selected.index : -1, -1));
  $('moveTurnDownBtn').addEventListener('click', () => moveTurn(state.selected.kind === 'turn' ? state.selected.index : -1, 1));
  $('deleteTurnBtn').addEventListener('click', () => deleteTurn(state.selected.kind === 'turn' ? state.selected.index : -1));

  $('startRenderBtn').addEventListener('click', startRender);
  $('cancelRenderBtn').addEventListener('click', () => {
    if (!state.renderJob) return;
    post(`/render/${encodeURIComponent(state.renderJob.id)}/cancel`, {})
      .then((result) => { note('Đã gửi huỵ render: ' + esc(result.status), 'warn'); pollRender(); })
      .catch((error) => note('Huỵ lỗi: ' + esc(error.message), 'err'));
  });
  $('closeRenderBtn').addEventListener('click', closeRenderModal);

  document.addEventListener('keydown', (event) => {
    if (!(event.ctrlKey || event.metaKey)) return;
    if (event.key.toLowerCase() === 'z') { event.preventDefault(); event.shiftKey ? redo() : undo(); }
    if (event.key.toLowerCase() === 'y') { event.preventDefault(); redo(); }
    if (event.key.toLowerCase() === 's') { event.preventDefault(); save(); }
  });
}

async function main() {
  shell('scene.html');
  status('Đang tải dữ liệu Scene Studio…');
  wire();
  try {
    const [lib, backgrounds, catalog, chars, scenes] = await Promise.all([
      fetchJson('/v2/data/scene-library.json'),
      fetchJson('/v2/data/backgrounds/index.json'),
      fetchJson('/v2/data/catalog.json'),
      api('/characters'),
      api('/scenes'),
    ]);
    state.library = lib;
    state.backgrounds = backgrounds.items || [];
    state.catalog = catalog;
    state.characters = chars.characters || [];
    state.sceneList = scenes.scenes || [];
    MOODS.push(...((lib.expressions || []).map((item) => item.id)));
    $('scenePicker').innerHTML = state.sceneList.map((item) => `<option value="${esc(item.id)}">${esc(item.name)} · ${esc(item.id)}</option>`).join('');
    const wanted = new URLSearchParams(location.search).get('scene');
    const first = wanted || (state.sceneList.find((item) => item.id === 'm3-family-story') || state.sceneList[0] || {}).id;
    if (first) await loadScene(first);
    else newScene();
    renderAll();
    status('Scene Studio sẵn sàng');
    note('Sẵn sàng. Chọn tab bên trái để sửa Scene JSON; bấm Dựng composition rồi Xuất MP4.', 'warn');
    document.title = 'DONE';
  } catch (error) {
    status('Lỗi khởi tạo', true);
    note('Lỗi khởi tạo: ' + esc(error.message), 'err');
    document.title = 'ERROR: ' + String(error.message || 'init').slice(0, 60);
  }
}

window.__m3 = {
  state,
  tab: (name) => { state.tab = name; renderLeft(); return name; },
  selectScene: (id) => loadScene(id).then(() => id),
  selectTurn: (index) => { state.selected = { kind: 'turn', index: number(index, -1) }; renderAll(); return state.selected.index; },
  selectCharacter: (index) => { state.selected = { kind: 'character', index: number(index, -1) }; renderAll(); return state.selected.index; },
  speed: (value) => { state.speed = clamp(number(value, 1), 0.5, 2); renderLeft(); return state.speed; },
  save, build, validate, seek, newScene,
  importData, exportFiles, openRenderModal, closeRenderModal,
  addTurn, moveTurn, deleteTurn, applyExpression, addActionToTurn, previewAction,
  playActionPreview, pauseActionPreview, restartActionPreview,
  durationInfo: () => ({ duration: timelineDuration(), source: state.durationSource,
    rawTimelineDuration: state.rawTimelineDuration, previewSize: state.previewSize }),
  validation: () => state.validation,
  captionLayout: () => (state.build && state.build.captionLayout) || null,
  snapshot: () => ({
    id: state.project && state.project.id,
    tab: state.tab,
    scenes: state.sceneList.map((item) => item.id),
    characters: state.project ? state.project.scene.characters.length : 0,
    turns: steps().length,
    dirty: state.dirty,
    build: state.build ? { ok: state.build.ok, duration: state.build.duration } : null,
  }),
};
window.__scene = window.__m3;

main();

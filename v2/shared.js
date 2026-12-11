// shared.js — V2 Shell dùng chung cho Library / Builder / Catalog.
// Mọi nhân vật đều dựng bằng runtime gốc; trang này không vẽ SVG và không định nghĩa action.
import { createCharacter, createPet, applyConfig, registerCharacter, sequence, list, createAnthropomorphic } from '../runtime/index.js';
import { registerV2 } from '../characters/v2-adapter.js';
import { khungMat } from '../studio/params.js';

export const API = '/api/v2';
export const FULL_VIEW = '0 0 400 470';
export const PET_VIEW = '0 0 400 330';

export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/* ── Một dự án dùng chung cho mọi trang sản xuất ─────────────────────────── */
const ACTIVE_KEY = 'm5.activeProject';
const PROJECT_ID = /^[a-z][a-z0-9_-]{0,47}$/;
const projectCache = new Map();
const projectFlights = new Map();

export function isValidProjectId(pid) {
  return typeof pid === 'string' && PROJECT_ID.test(pid);
}

export function currentProject() {
  let pid = '';
  try { pid = localStorage.getItem(ACTIVE_KEY) || ''; } catch { return ''; }
  return isValidProjectId(pid) ? pid : '';
}

function projectName(pid) {
  const record = projectCache.get(pid);
  return record && record.name ? String(record.name) : 'Dự án đang chọn';
}

export function setActiveProject(pid) {
  const value = pid === null || pid === undefined ? '' : String(pid);
  if (value && !isValidProjectId(value)) {
    throw new RangeError('project id: dùng chữ thường, số, _ hoặc - (tối đa 48 ký tự)');
  }
  try { localStorage.setItem(ACTIVE_KEY, value); } catch { /* private mode */ }

  const header = document.getElementById('activeProject');
  if (header && header.value !== value) {
    if (value && !Array.from(header.options || []).some((option) => option.value === value)) {
      header.insertAdjacentHTML('beforeend', `<option value="${esc(value)}">${esc(projectName(value))}</option>`);
    }
    header.value = value;
  }

  const detail = { pid: value };
  document.dispatchEvent(new CustomEvent('m5:projectchange', { detail }));
  // Alias cho các trang cũ lắng nghe sự kiện tên ngắn.
  document.dispatchEvent(new CustomEvent('m:projectchange', { detail }));
  return value;
}

export function onActiveProject(cb) {
  if (typeof cb !== 'function') return () => {};
  const handler = (event) => {
    const pid = event && event.detail ? event.detail.pid : currentProject();
    if (pid === '' || isValidProjectId(pid)) cb(pid);
  };
  document.addEventListener('m5:projectchange', handler);
  const pid = currentProject();
  if (pid) cb(pid);
  return () => document.removeEventListener('m5:projectchange', handler);
}

/** Danh sách dự án được chia sẻ giữa header và các select của trang. */
export async function listProjects(trashed = false, force = false) {
  const key = trashed ? 'trashed' : 'active';
  if (!force && projectFlights.has(key)) return projectFlights.get(key);
  const flight = (async () => {
    const data = await m5api('/projects' + (trashed ? '?trashed=1' : ''));
    const projects = Array.isArray(data.projects) ? data.projects : [];
    projects.forEach((record) => { if (record && record.id) projectCache.set(record.id, record); });
    return projects;
  })();
  projectFlights.set(key, flight);
  try { return await flight; } finally { projectFlights.delete(key); }
}

export function invalidateProjects() {
  projectFlights.clear();
  projectCache.clear();
  document.dispatchEvent(new CustomEvent('m5:projectschange'));
}

export function activeProjectSummary() {
  return projectCache.get(currentProject()) || null;
}

export function projectLink(page, pid) {
  const target = page || 'index.html';
  if (!pid || !isValidProjectId(pid)) return target;
  return target + (target.includes('?') ? '&' : '?') + 'pid=' + encodeURIComponent(pid);
}

/**
 * Gắn một select của trang vào dự án dùng chung.
 * Ưu tiên ?pid= → localStorage → dự án đầu tiên; không có dự án thì vẫn hiển thị option rõ ràng.
 */
export async function bindActiveProject(select, onChange) {
  if (!select) return currentProject();
  const queryPid = new URLSearchParams(location.search).get('pid');
  const seedPid = isValidProjectId(queryPid) ? queryPid : '';
  let notified = null;
  let alive = true;
  let lastFetchFailed = false;

  function optionsFrom(projects) {
    const items = projects.filter((record) => record && record.id && !record.trashed);
    select.innerHTML = items.length
      ? items.map((record) => `<option value="${esc(record.id)}">${esc(record.name || 'Dự án chưa đặt tên')}</option>`).join('')
      : '<option value="">Chưa có dự án</option>';
    delete select.dataset.error;
  }

  async function populate() {
    lastFetchFailed = false;
    try {
      const projects = await listProjects(false);
      if (!alive) return '';
      optionsFrom(projects);
      const ids = new Set(projects.filter((record) => !record.trashed).map((record) => record.id));
      let pid = seedPid && ids.has(seedPid) ? seedPid : '';
      if (!pid) {
        const saved = currentProject();
        if (saved && ids.has(saved)) pid = saved;
      }
      if (!pid && ids.size) pid = projects.find((record) => !record.trashed).id;
      if (!pid) pid = '';
      if (select.value !== pid) select.value = pid;
      return pid;
    } catch (error) {
      lastFetchFailed = true;
      if (!alive) return '';
      select.innerHTML = '<option value="">Chưa có dự án</option>';
      select.dataset.error = error && error.message ? error.message : 'Không tải được dự án';
      try { status('Không tải được danh sách dự án', true); } catch { /* status element absent */ }
      document.dispatchEvent(new CustomEvent('m5:projectserror', { detail: { error } }));
      return '';
    }
  }

  function notify(pid) {
    if (notified === pid || typeof onChange !== 'function') return;
    notified = pid;
    try {
      const result = onChange(pid);
      if (result && typeof result.catch === 'function') result.catch((error) => note(esc(error && error.message), 'err'));
    } catch (error) { note(esc(error && error.message), 'err'); }
  }

  function onProjectChange(event) {
    const pid = event && event.detail ? event.detail.pid : currentProject();
    if (pid !== '' && !isValidProjectId(pid)) return;
    if (select.value !== pid) {
      if (pid && !Array.from(select.options || []).some((option) => option.value === pid)) {
        select.insertAdjacentHTML('beforeend', `<option value="${esc(pid)}">${esc(projectName(pid))}</option>`);
      }
      select.value = pid;
    }
    notify(pid);
  }

  async function onProjectsChange() {
    const pid = await populate();
    if (lastFetchFailed) return;
    if (pid !== currentProject()) { setActiveProject(pid); return; }
    if (select.value !== pid) select.value = pid;
  }

  const onSelectChange = () => {
    const pid = select.value || '';
    if (pid && !isValidProjectId(pid)) { select.value = currentProject(); return; }
    setActiveProject(pid);
  };
  select.addEventListener('change', onSelectChange);
  document.addEventListener('m5:projectchange', onProjectChange);
  document.addEventListener('m:projectchange', onProjectChange);
  document.addEventListener('m5:projectschange', onProjectsChange);
  select._m5Unbind = () => {
    alive = false;
    select.removeEventListener('change', onSelectChange);
    document.removeEventListener('m5:projectchange', onProjectChange);
    document.removeEventListener('m:projectchange', onProjectChange);
    document.removeEventListener('m5:projectschange', onProjectsChange);
  };

  const initial = await populate();
  if (!lastFetchFailed) setActiveProject(initial);
  return currentProject();
}

export function shell(active) {
  const groups = [
    { label: 'Tổng quan', links: [['index.html', 'Tổng quan']] },
    { label: 'Sản xuất', links: [
      ['projects.html', 'Dự án'],
      ['script.html', 'Kịch bản'],
      ['voice.html', 'Giọng đọc'],
      ['timeline.html', 'Timeline & Preview'],
      ['director.html', 'Đạo diễn AI'],
      ['render.html', 'Xuất video'],
      ['outputs.html', 'Video đã xuất'],
    ] },
    { label: 'Thư viện', links: [
      ['voice-library.html', 'Giọng đọc'],
      ['library.html', 'Thư viện nhân vật'],
      ['builder.html', 'Character Builder'],
      ['catalog.html', 'Asset Catalog'],
      ['scene.html?tab=backgrounds', 'Bối cảnh và đạo cụ'],
      ['scene.html?tab=actions', 'Hành động'],
      ['scene.html', 'Scene Studio'],
    ] },
    { label: 'Hệ thống', links: [
      ['settings.html', 'Cài đặt'],
      ['settings.html?tab=qa', 'Kiểm tra hệ thống'],
      ['storage.html', 'Quản lý lưu trữ'],
    ] },
  ];
  const current = typeof active === 'string' && active
    ? active
    : (location.pathname.split('/').filter(Boolean).pop() || 'index.html');

  const sidebar = groups.map((group) => {
    const open = group.links.some(([href]) => href === current) || group.label === 'Tổng quan' || group.label === 'Sản xuất';
    return `<details class="shell-group"${open ? ' open' : ''}>
      <summary>${esc(group.label)}</summary>
      <nav>${group.links.map(([href, label]) => {
        const isActive = href === current;
        return `<a href="${href}"${isActive ? ' class="active" aria-current="page"' : ''}>${esc(label)}</a>`;
      }).join('')}</nav>
    </details>`;
  }).join('');

  document.body.insertAdjacentHTML('afterbegin', `
    <header class="shell-header">
      <button type="button" class="btn ghost shell-menu-toggle" id="shellMenuToggle" aria-label="Mở menu điều hướng" aria-expanded="false">☰</button>
      <div class="brand"><i></i><span>AI-Motion-Studio <small>V2 · Studio</small></span></div>
      <div class="field shell-project"><label for="activeProject">Dự án hiện tại</label>
        <select id="activeProject"><option value="">Chưa có dự án</option></select>
      </div>
      <div class="shell-status" id="shellStatus">Đang tải runtime…</div>
    </header>
    <aside class="shell-sidebar" id="shellSidebar">
      <nav class="shell-groups" aria-label="Điều hướng studio">${sidebar}</nav>
      <div class="shell-sidebar-foot">Một dự án · nhiều bước sản xuất<br>Không tải tài nguyên từ mạng.</div>
    </aside>`);

  const headerEl = document.querySelector('.shell-header');
  const sidebarEl = document.getElementById('shellSidebar');
  const toggle = document.getElementById('shellMenuToggle');
  const syncHeaderHeight = () => {
    if (!headerEl) return;
    document.documentElement.style.setProperty('--shell-header-h', Math.round(headerEl.getBoundingClientRect().height) + 'px');
  };
  if (headerEl && typeof ResizeObserver !== 'undefined') new ResizeObserver(syncHeaderHeight).observe(headerEl);
  else window.addEventListener('resize', syncHeaderHeight);
  syncHeaderHeight();

  if (toggle) toggle.addEventListener('click', () => {
    const opened = document.body.classList.toggle('shell-sidebar-open');
    toggle.setAttribute('aria-expanded', String(opened));
  });
  if (sidebarEl) sidebarEl.addEventListener('click', (event) => {
    if (event.target.closest('a')) {
      document.body.classList.remove('shell-sidebar-open');
      if (toggle) toggle.setAttribute('aria-expanded', 'false');
    }
  });

  const headerSelect = document.getElementById('activeProject');
  if (headerSelect) bindActiveProject(headerSelect, null).catch((error) => note(esc(error && error.message), 'err'));
}

export async function api(path, options = {}) {
  const response = await fetch(API + path, {
    ...options,
    headers: options.body ? { 'Content-Type': 'application/json; charset=utf-8', ...(options.headers || {}) } : options.headers,
  });
  const text = await response.text();
  let body;
  try { body = JSON.parse(text); } catch { body = { error: text.slice(0, 300) }; }
  if (!response.ok) throw new Error(body.error || `HTTP ${response.status}`);
  return body;
}

export const post = (path, data) => api(path, { method: 'POST', body: JSON.stringify(data) });
export const put = (path, data) => api(path, { method: 'PUT', body: JSON.stringify(data) });
export const del = (path) => api(path, { method: 'DELETE' });

// Unified production API and the internal voice proxy both live under the same
// V2 origin. No page ever talks to the voice worker directly.
export const M5 = '/v2/api';
export const VOICE = M5 + '/voice';

export async function m5api(path, options = {}) {
  const response = await fetch(M5 + path, {
    ...options,
    headers: options.body ? { 'Content-Type': 'application/json; charset=utf-8', ...(options.headers || {}) } : options.headers,
  });
  const text = await response.text();
  let body;
  try { body = JSON.parse(text); } catch { body = { error: text.slice(0, 300) }; }
  if (!response.ok) throw new Error(body.error || `HTTP ${response.status}`);
  return body;
}
export const m5post = (path, data) => m5api(path, { method: 'POST', body: JSON.stringify(data) });
export const m5del = (path) => m5api(path, { method: 'DELETE' });

export async function voiceApi(path, data) {
  if (data === undefined) return m5api('/voice' + path);
  return m5post('/voice' + path, data);
}

export async function dataUrlFrom(path) {
  const response = await fetch(path.startsWith('/') ? path : '/' + path);
  if (!response.ok) throw new Error(`Không tải được ${path}: HTTP ${response.status}`);
  const blob = await response.blob();
  return await new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = () => reject(new Error('Không đọc được tệp âm thanh'));
    reader.readAsDataURL(blob);
  });
}

export function status(text, bad = false) {
  const el = document.getElementById('shellStatus');
  if (el) { el.innerHTML = bad ? `<span style="color:var(--danger)">${esc(text)}</span>` : `<b>●</b> ${esc(text)}`; }
}

export function note(text, kind = '') {
  const el = document.getElementById('notice');
  if (!el) return;
  el.className = 'notice ' + kind;
  el.innerHTML = text;
  el.hidden = !text;
}

let registered = new Set(Object.keys(list().people));
export function ensureRegistered(record) {
  if (!record || !record.id || registered.has(record.id)) return;
  registerV2(record, registerCharacter, record.id);
  registered.add(record.id);
}

export async function configFor(record) {
  if (record && record.liveConfig && Object.keys(record.liveConfig).length) return record.liveConfig;
  if (!record || !record.id) return null;
  try {
    const response = await fetch(`/configs/${encodeURIComponent(record.id)}.json`);
    if (!response.ok) return null;
    return await response.json();
  } catch { return null; }
}

/** Dừng timeline preview còn sống của một rig trước khi thay rig/host. */
export function stopRigTimeline(rig) {
  if (!rig) return;
  if (rig._previewTl && typeof rig._previewTl.kill === 'function') {
    try { rig._previewTl.pause(0); rig._previewTl.kill(); } catch {}
  }
  rig._previewTl = null;
}

export const UI_EXPRESSIONS = ['neutral', 'happy', 'sad', 'angry', 'surprised'];
export const EXPRESSION_LABELS = {
  neutral: 'Bình thường',
  happy: 'Vui',
  sad: 'Buồn',
  angry: 'Tức giận',
  surprised: 'Ngạc nhiên',
};

function stopExpressionTimeline(rig) {
  if (rig && rig._expressionTl && typeof rig._expressionTl.kill === 'function') {
    try { rig._expressionTl.pause(0); rig._expressionTl.kill(); } catch {}
  }
  if (rig) rig._expressionTl = null;
}

/**
 * Giữ biểu cảm khuôn mặt trên rig hiện tại. Đây là trạng thái bền vững, khác action
 * `express` tạm thời. Nếu một action preview đang chạy, action ấy bị dừng trước để
 * timeline cũ không ghi đè khuôn mặt; sau đó chạy action mới sẽ khép về biểu cảm này.
 */
export function applyExpression(rig, expressionId) {
  if (!rig) throw new Error('Chưa có nhân vật để áp dụng biểu cảm.');
  if (typeof rig.setExpression !== 'function') throw new Error('Rig này không hỗ trợ biểu cảm bền vững.');
  if (typeof rig.supportsExpression === 'function' && !rig.supportsExpression(expressionId)) {
    throw new Error(`Rig không hỗ trợ biểu cảm "${expressionId}".`);
  }
  stopExpressionTimeline(rig);
  if (rig._previewTl) {
    stopRigTimeline(rig);
    if (typeof rig.datNghi === 'function') rig.datNghi();
  }
  const tl = rig.setExpression(expressionId);
  rig._expressionId = expressionId;
  rig._expressionTl = tl;
  if (tl && typeof tl.play === 'function') tl.play();
  return tl;
}

/** Dựng một rig đứng yên. `record` có thể là record V2 (preset/user) hoặc null cho upstream. */
export async function mount(host, record, { config = undefined, view = FULL_VIEW, skipRegister = false, items = null, itemsHidden = false } = {}) {
  stopRigTimeline(host && host._rig);
  host.innerHTML = '';
  const id = record ? record.id : 'default';
  if (record && !skipRegister) ensureRegistered(record);
  const cfg = config === undefined ? await configFor(record) : config;
  const built = createCharacter(host, { id, config: null, items, itemsHidden });
  const rig = built.rig;                      // API công khai trả { rig, id } (xem runtime/index.js:276)
  if (cfg && Object.keys(cfg).length) applyConfig(rig, cfg);
  rig.render();
  rig.svg.setAttribute('viewBox', view);
  host._rig = rig;
  return rig;
}

/** Dựng một động vật nhân hóa qua factory chung; mọi record hợp lệ đều resolve được. */
export async function mountAnthropomorphicRecord(host, record, { config = undefined, view = FULL_VIEW } = {}) {
  if (!record || record.type !== 'anthropomorphic') throw new Error('mountAnthropomorphicRecord: not an anthropomorphic record');
  stopRigTimeline(host && host._rig);
  host.innerHTML = '';
  const built = createAnthropomorphic(host, {
    id: record.id, profile: record.geometryProfile || record.profile || 'capybara',
    config: config === undefined ? record.config : config,
    outfit: record.outfit || 'tee', wear: record.wear || [],
  });
  built.rig.render();
  built.rig.svg.setAttribute('viewBox', view);
  host._rig = built.rig;
  return built.rig;
}

/** Dựng một thú bằng createPet(); config là snapshot runtime thật, không phải CSS scale/SVG mới. */
export async function mountPet(host, species, config = null, wear = []) {
  stopRigTimeline(host && host._rig);
  host.innerHTML = '';
  const built = createPet(host, { species, config: config || null, wear: Array.isArray(wear) ? wear : [] });
  built.rig.svg.setAttribute('viewBox', PET_VIEW);
  host._rig = built.rig;
  return built.rig;
}

/** Record animal → baseSpecies + config snapshot → native Pet Runtime. */
export async function mountAnimalRecord(host, record, { config = undefined } = {}) {
  if (!record || record.type !== 'animal') throw new Error('mountAnimalRecord: not an animal record');
  const live = config === undefined ? (record.liveConfig || record.config || null) : config;
  return mountPet(host, record.baseSpecies, live, record.wear || []);
}

export function setView(rig, mode) {
  if (!rig) return;
  const pet = rig.NGHI && 'duoi' in rig.NGHI;
  rig.svg.setAttribute('viewBox', pet ? PET_VIEW : (mode === 'face' ? khungMat(rig, 108) : FULL_VIEW));
}

export function play(rig, actionId) {
  if (!rig) return null;
  setView(rig, 'body');
  rig.datNghi();
  stopRigTimeline(rig);
  // 1.6 là thời lượng hợp lệ cho phần lớn action, nhưng là đối số SAI cho action nhận
  // văn bản/đích/danh sách tham số. Mỗi trường hợp dưới đây dùng đúng chữ ký runtime.
  const PREVIEW_STEPS = {
    face: [['face', 'left']],
    speak: [['speak', 'Xin chào, đây là bản xem trước.']],
    point: [['point']],
    express: [['express', 'happy']],
    hide: [['hide']],
    leanOnLeg: [['leanOnLeg']],
    tugOfWar: [['tugOfWar']],
  };
  const steps = PREVIEW_STEPS[actionId] || [[actionId, 1.6]];
  const tl = sequence(rig, steps, { gap: 0 });
  rig._previewTl = tl;
  if (tl && typeof tl.play === 'function') tl.play();
  return tl;
}

/** Ảnh thumbnail PNG từ chính SVG của rig — không chụp màn hình, không phụ thuộc CSS ngoài. */
export async function pngOf(rig, width = 320, height = 376) {
  const clone = rig.svg.cloneNode(true);
  clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
  clone.setAttribute('width', String(width));
  clone.setAttribute('height', String(height));
  clone.removeAttribute('style');
  const svg = new XMLSerializer().serializeToString(clone);
  const url = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  const image = new Image();
  await new Promise((resolve, reject) => { image.onload = resolve; image.onerror = reject; image.src = url; });
  const canvas = document.createElement('canvas');
  canvas.width = width; canvas.height = height;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(image, 0, 0, width, height);
  return canvas.toDataURL('image/png');
}

export function downloadJson(name, value) {
  const blob = new Blob([JSON.stringify(value, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

export function pickJson() {
  return new Promise((resolve, reject) => {
    const input = document.createElement('input');
    input.type = 'file'; input.accept = '.json,application/json';
    input.onchange = () => { const file = input.files[0]; if (!file) return reject(new Error('Không có tệp')); file.text().then((text) => resolve(JSON.parse(text))).catch(reject); };
    input.click();
  });
}

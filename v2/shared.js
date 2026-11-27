// shared.js — V2 Shell dùng chung cho Library / Builder / Catalog.
// Mọi nhân vật đều dựng bằng runtime gốc; trang này không vẽ SVG và không định nghĩa action.
import { createCharacter, applyConfig, registerCharacter, sequence, list } from '../runtime/index.js';
import { registerV2 } from '../characters/v2-adapter.js';
import { khungMat } from '../studio/params.js';

export const API = '/api/v2';
export const FULL_VIEW = '0 0 400 470';

export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export function shell(active) {
  const links = [
    ['projects.html', 'Dự án'],
    ['script.html', 'Kịch bản'],
    ['voice.html', 'Giọng đọc'],
    ['timeline.html', 'Master Timeline'],
    ['director.html', 'Director Studio'],
    ['render.html', 'Render Manager'],
    ['outputs.html', 'Video đã xuất'],
    ['settings.html', 'Cài đặt / QA'],
    ['library.html', 'Thư viện nhân vật'],
    ['builder.html', 'Character Builder'],
    ['catalog.html', 'Asset Catalog'],
    ['scene.html', 'Scene Studio'],
    ['index.html', 'Tổng quan'],
  ];
  document.body.insertAdjacentHTML('afterbegin', `
    <header class="shell-header">
      <div class="brand"><i></i><span>AI-Motion-Studio <small>V2 · Studio</small></span></div>
      <nav class="shell-nav">${links.map(([href, label]) => `<a href="${href}" class="${active === href ? 'active' : ''}">${label}</a>`).join('')}</nav>
      <div class="shell-status" id="shellStatus">Đang tải runtime…</div>
    </header>`);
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

// Milestone 5: unified production API and the internal voice proxy both live
// under the same V2 origin.  No page ever talks to the voice worker directly.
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

/** Dựng một rig đứng yên. `record` có thể là record V2 (preset/user) hoặc null cho upstream. */
export async function mount(host, record, { config = undefined, view = FULL_VIEW, skipRegister = false } = {}) {
  host.innerHTML = '';
  const id = record ? record.id : 'default';
  if (record && !skipRegister) ensureRegistered(record);
  const cfg = config === undefined ? await configFor(record) : config;
  const built = createCharacter(host, { id, config: null });
  const rig = built.rig;                      // API công khai trả { rig, id } (xem runtime/index.js:276)
  if (cfg && Object.keys(cfg).length) applyConfig(rig, cfg);
  rig.render();
  rig.svg.setAttribute('viewBox', view);
  host._rig = rig;
  return rig;
}

export function setView(rig, mode) {
  if (!rig) return;
  rig.svg.setAttribute('viewBox', mode === 'face' ? khungMat(rig, 108) : FULL_VIEW);
}

export function play(rig, actionId) {
  if (!rig) return null;
  setView(rig, 'body');
  rig.datNghi();
  return sequence(rig, [[actionId, 1.6]], { gap: 0 });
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

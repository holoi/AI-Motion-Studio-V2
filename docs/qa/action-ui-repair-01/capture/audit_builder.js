(async () => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const raf = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  const hash = (s) => {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
    return h.toString(16).padStart(8, '0');
  };
  const stateSig = (rig) => {
    const v = {};
    for (const k of Object.keys(rig.s || {}).sort()) {
      const x = rig.s[k];
      if (typeof x === 'number') v[k] = Math.round(x * 1000) / 1000;
      else if (typeof x === 'string' || typeof x === 'boolean') v[k] = x;
    }
    return JSON.stringify(v);
  };
  const domSig = (rig) => {
    const nodes = rig.svg ? rig.svg.querySelectorAll('*') : [];
    const rows = [];
    for (const el of nodes) {
      const attrs = [];
      for (const a of el.attributes || []) {
        if (['id', 'class', 'style', 'd', 'fill', 'stroke', 'transform', 'x', 'y', 'cx', 'cy', 'rx', 'ry', 'width', 'height', 'opacity', 'display', 'stroke-width', 'filter'].includes(a.name)) attrs.push(a.name + '=' + a.value);
      }
      rows.push(el.tagName + ':' + attrs.join(','));
    }
    return hash(rows.join('|'));
  };
  const waitRig = async (label, prev) => {
    for (let i = 0; i < 160; i++) {
      await sleep(50);
      const host = document.getElementById('preview');
      if (host && host._rig && host._rig !== prev && document.querySelectorAll('#actions [data-action]').length) return null;
    }
    return 'preview did not mount: ' + label;
  };
  const change = async (el) => {
    const prev = document.getElementById('preview')._rig;
    el.dispatchEvent(new Event('change', { bubbles: true }));
    await waitRig(el.id, prev);
  };
  const testAction = async (action) => {
    const btn = [...document.querySelectorAll('#actions [data-action]')].find((b) => b.dataset.action === action);
    if (!btn) return { action, displayed: false };
    if (btn.disabled) return { action, displayed: true, disabled: true, reason: btn.title, timeline: false, motion: false };
    let thrown = null;
    try { btn.click(); } catch (e) { thrown = String(e && e.message || e); }
    const rig = document.getElementById('preview')._rig;
    const tl = rig && rig._previewTl;
    const status = (document.getElementById('shellStatus') || {}).textContent || '';
    const notice = (document.getElementById('notice') || {}).textContent || '';
    if (!tl) return { action, displayed: true, thrown, status, notice, timeline: false };
    const duration = tl.duration();
    const samples = [];
    for (const p of [0, 0.25, 0.5, 0.75, 1]) {
      tl.pause();
      tl.progress(p);
      rig.render();
      await raf();
      samples.push({ p, state: stateSig(rig), dom: domSig(rig) });
    }
    tl.pause(0);
    const uniqueState = new Set(samples.map((s) => s.state)).size;
    const uniqueDom = new Set(samples.map((s) => s.dom)).size;
    return {
      action, displayed: true, thrown, status, notice, timeline: true, duration: Math.round(duration * 1000) / 1000,
      uniqueState, uniqueDom, midState: new Set(samples.slice(1, 4).map((s) => s.state)).size,
      midDom: new Set(samples.slice(1, 4).map((s) => s.dom)).size,
      changedState: uniqueState > 1, changedDom: uniqueDom > 1, motion: uniqueState > 1 || uniqueDom > 1,
      signatures: samples.map((s) => ({ p: s.p, state: s.state, dom: s.dom })),
    };
  };
  const results = {};
  const run = async (key) => {
    const actions = [...document.querySelectorAll('#actions [data-action]')].map((b) => b.dataset.action);
    const rows = [];
    for (const a of actions) rows.push(await testAction(a));
    const rig = document.getElementById('preview')._rig;
    results[key] = { actions, rows, type: rig && rig.NGHI && 'duoi' in rig.NGHI ? 'quadruped' : 'humanoid',
      mode: document.getElementById('charType').value, species: document.getElementById('species').value,
      profile: document.getElementById('anthroProfile').value };
  };
  const charType = document.getElementById('charType');
  await run('human');
  charType.value = 'animal'; await change(charType);
  for (const species of ['dog', 'cat', 'rabbit']) {
    const sel = document.getElementById('species');
    if (sel.value !== species) { sel.value = species; await change(sel); }
    await run('animal-' + species);
  }
  charType.value = 'anthropomorphic'; await change(charType);
  await run('anthro-capybara');
  return { title: document.title, url: location.href, viewport: { w: innerWidth, h: innerHeight, dpr: devicePixelRatio }, results };
})()

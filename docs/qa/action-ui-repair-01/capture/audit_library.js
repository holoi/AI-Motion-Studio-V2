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
  const selectCard = async (id) => {
    const card = [...document.querySelectorAll('#cards .char-card')].find((c) => c.textContent.includes(id));
    if (!card) return { error: 'card not found: ' + id, cards: [...document.querySelectorAll('#cards .char-card')].map((c) => c.textContent.replace(/\s+/g, ' ').trim()).slice(0, 10) };
    const prev = document.getElementById('preview') && document.getElementById('preview')._rig;
    card.click();
    for (let i = 0; i < 120; i++) {
      await sleep(50);
      const host = document.getElementById('preview');
      if (host && host._rig && host._rig !== prev && document.querySelectorAll('#actions [data-action]').length) return null;
    }
    return { error: 'preview did not mount: ' + id };
  };
  const testAction = async (id, action) => {
    const btn = [...document.querySelectorAll('#actions [data-action]')].find((b) => b.dataset.action === action);
    if (!btn) return { action, displayed: false };
    const beforeNotice = (document.getElementById('notice') || {}).textContent || '';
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
    const midState = new Set(samples.slice(1, 4).map((s) => s.state)).size;
    const midDom = new Set(samples.slice(1, 4).map((s) => s.dom)).size;
    return {
      action, displayed: true, thrown, status, notice, timeline: true, duration: Math.round(duration * 1000) / 1000,
      uniqueState, uniqueDom, midState, midDom,
      changedState: uniqueState > 1, changedDom: uniqueDom > 1,
      motion: uniqueState > 1 || uniqueDom > 1,
      signatures: samples.map((s) => ({ p: s.p, state: s.state, dom: s.dom })),
    };
  };
  const results = {};
  for (const id of ['default', 'dog', 'rabbit', 'qa_anthro_capybara']) {
    const failed = await selectCard(id);
    if (failed) { results[id] = failed; continue; }
    const actions = [...document.querySelectorAll('#actions [data-action]')].map((b) => b.dataset.action);
    const rows = [];
    for (const a of actions) rows.push(await testAction(id, a));
    methods: {
      const rig = document.getElementById('preview')._rig;
      results[id] = { actions, rows, stateTag: (document.getElementById('stateTag') || {}).textContent || '', type: rig && rig.NGHI && 'duoi' in rig.NGHI ? 'quadruped' : 'humanoid' };
    }
  }
  return { title: document.title, url: location.href, viewport: { w: innerWidth, h: innerHeight, dpr: devicePixelRatio }, results };
})()

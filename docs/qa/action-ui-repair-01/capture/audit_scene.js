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
  await window.__m3.tab('actions');
  const rows = window.__m3.state.library.actions.slice();
  const out = [];
  for (const row of rows) {
    const host = document.getElementById('actionPreview').firstElementChild;
    const btn = [...document.querySelectorAll('#leftBody [data-act="preview-action"]')].find((b) => b.dataset.id === row.id);
    const disabled = !!(btn && btn.disabled), disabledReason = btn ? btn.title : '';
    let thrown = null;
    const noticeBefore = (document.getElementById('notice') || {}).textContent || '';
    try { await window.__m3.previewAction(row.id); } catch (e) { thrown = String(e && e.message || e); }
    const tl = window.__m3.state.actionPreviewTl;
    const rig = host && host._rig;
    const statusEl = document.getElementById('actionPreviewStatus');
    const status = statusEl ? statusEl.textContent : '';
    const notice = (document.getElementById('notice') || {}).textContent || '';
    if (!tl || !rig) {
      out.push({ id: row.id, action: row.action, kind: row.kind, group: row.group, steps: row.steps,
        timeline: false, thrown, status, notice, noticeChanged: notice !== noticeBefore, disabled, disabledReason });
      continue;
    }
    tl.pause();
    const samples = [];
    for (const p of [0, 0.25, 0.5, 0.75, 1]) {
      tl.progress(p);
      rig.render();
      await raf();
      samples.push({ p, state: stateSig(rig), dom: domSig(rig) });
    }
    tl.pause(0);
    const uniqueState = new Set(samples.map((s) => s.state)).size;
    const uniqueDom = new Set(samples.map((s) => s.dom)).size;
    out.push({ id: row.id, action: row.action, kind: row.kind, group: row.group, steps: row.steps,
      timeline: true, thrown, status, notice, disabled, disabledReason, duration: Math.round(tl.duration() * 1000) / 1000,
      uniqueState, uniqueDom, midState: new Set(samples.slice(1, 4).map((s) => s.state)).size,
      midDom: new Set(samples.slice(1, 4).map((s) => s.dom)).size,
      changedState: uniqueState > 1, changedDom: uniqueDom > 1, motion: uniqueState > 1 || uniqueDom > 1,
      signatures: samples.map((s) => ({ p: s.p, state: s.state, dom: s.dom })) });
  }
  return { title: document.title, url: location.href, viewport: { w: innerWidth, h: innerHeight, dpr: devicePixelRatio },
    character: window.__m3.state.project && window.__m3.state.project.scene.characters.map((c) => c.id),
    actions: out };
})()

(async () => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const raf = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  const sig = (rig) => JSON.stringify(Object.fromEntries(Object.keys(rig.s || {}).sort().filter((k) => ['number', 'string', 'boolean'].includes(typeof rig.s[k])).map((k) => [k, typeof rig.s[k] === 'number' ? Math.round(rig.s[k] * 1000) / 1000 : rig.s[k]])));
  const motion = async (tl, rig) => {
    const s = [];
    for (const p of [0, 0.25, 0.5, 0.75, 1]) { tl.pause(); tl.progress(p); rig.render(); await raf(); s.push(sig(rig)); }
    tl.pause(0);
    return { duration: Math.round(tl.duration() * 1000) / 1000, unique: new Set(s).size, motion: new Set(s).size > 1 };
  };
  const waitRig = async (prev) => {
    for (let i = 0; i < 160; i++) {
      await sleep(50);
      const host = document.getElementById('preview');
      if (host && host._rig && host._rig !== prev && document.querySelectorAll('#actions [data-action]').length) return host._rig;
    }
    return null;
  };
  const setField = async (id, value) => {
    const prev = (document.getElementById('preview') || {})._rig || null;
    const el = document.getElementById(id);
    el.value = value;
    el.dispatchEvent(new Event('change', { bubbles: true }));
    return waitRig(prev);
  };
  const click = (action) => {
    const btn = [...document.querySelectorAll('#actions [data-action]')].find((b) => b.dataset.action === action);
    if (!btn || btn.disabled) return { error: (btn ? 'disabled: ' + btn.title : 'button not found: ' + action) };
    btn.click();
    const rig = document.getElementById('preview')._rig;
    return { rig, tl: rig && rig._previewTl };
  };
  const out = { six: [], rapid: {}, switches: [], resources: performance.getEntriesByType('resource').length };

  await waitRig(null);
  out.sixActionsDisplayed = [...document.querySelectorAll('#actions [data-action]')].map((b) => b.dataset.action);
  for (const a of ['idle', 'wave', 'nod', 'speak', 'point', 'cheer']) {
    const c = click(a);
    if (!c.tl) { out.six.push({ action: a, timeline: false, error: c.error }); continue; }
    out.six.push({ action: a, timeline: true, ...(await motion(c.tl, c.rig)) });
  }

  const r1 = click('idle');
  const old1 = r1.tl;
  const t0 = old1.time();
  const r2 = click('wave');
  const r3 = click('speak');
  const r4 = click('point');
  const t3 = r4.tl;
  await sleep(60);
  const killedA = old1.time();
  await sleep(220);
  const killedB = old1.time();
  const start = t3.time();
  await sleep(220);
  const end = t3.time();
  out.rapid = {
    lengths: [old1.duration(), r2.tl.duration(), r3.tl.duration(), t3.duration()].map((x) => Math.round(x * 1000) / 1000),
    currentIsLast: r4.rig._previewTl === t3,
    oldKilledStable: killedA === killedB && killedA === t0,
    currentAdvancing: end > start,
    seconds: { killedA, killedB, start, end },
  };

  const humanRig = r4.rig, humanTl = t3;
  const dogRig0 = await setField('charType', 'animal');
  if (!dogRig0) out.switches.push({ to: 'animal/dog', error: 'mount timeout' });
  else {
    await setField('species', 'dog');
    const dogRig = document.getElementById('preview')._rig;
    await sleep(80);
    const h1 = humanTl.time();
    await sleep(220);
    const h2 = humanTl.time();
    const c = click('wagTail');
    const m = c.tl ? await motion(c.tl, c.rig) : null;
    out.switches.push({ to: 'animal/dog', rigChanged: dogRig !== humanRig, previousFrozen: h1 === h2, previousSample: [h1, h2], newMotion: !!(m && m.motion), newDuration: m && m.duration, testAction: 'wagTail', disabled: [...document.querySelectorAll('#actions [data-action]:disabled')].map((b) => b.dataset.action), displayed: document.querySelectorAll('#actions [data-action]').length });
  }
  const dogRigNow = document.getElementById('preview')._rig;
  const dogTl = dogRigNow && dogRigNow._previewTl;
  const catRig = await setField('species', 'cat');
  if (!catRig) out.switches.push({ to: 'animal/cat', error: 'mount timeout' });
  else {
    await sleep(80);
    const d1 = dogTl ? dogTl.time() : null;
    await sleep(220);
    const d2 = dogTl ? dogTl.time() : null;
    const c = click('idle');
    const m = c.tl ? await motion(c.tl, c.rig) : null;
    out.switches.push({ to: 'animal/cat', rigChanged: catRig !== dogRigNow, previousFrozen: d1 === d2, previousSample: [d1, d2], newMotion: !!(m && m.motion), newDuration: m && m.duration, testAction: 'idle', disabled: [...document.querySelectorAll('#actions [data-action]:disabled')].map((b) => b.dataset.action), displayed: document.querySelectorAll('#actions [data-action]').length });
  }
  const catRigNow = document.getElementById('preview')._rig;
  const catTl = catRigNow && catRigNow._previewTl;
  const anthroRig = await setField('charType', 'anthropomorphic');
  if (!anthroRig) out.switches.push({ to: 'anthropomorphic/capybara', error: 'mount timeout' });
  else {
    await sleep(80);
    const c1 = catTl ? catTl.time() : null;
    await sleep(220);
    const c2 = catTl ? catTl.time() : null;
    const c = click('wave');
    const m = c.tl ? await motion(c.tl, c.rig) : null;
    out.switches.push({ to: 'anthropomorphic/capybara', rigChanged: anthroRig !== catRigNow, previousFrozen: c1 === c2, previousSample: [c1, c2], newMotion: !!(m && m.motion), newDuration: m && m.duration, testAction: 'wave', actions: [...document.querySelectorAll('#actions [data-action]')].map((b) => b.dataset.action) });
  }
  out.noticeText = (document.getElementById('notice') || {}).textContent || '';
  return out;
})()

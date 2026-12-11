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
  const select = async (id) => {
    const prev = (document.getElementById('preview') || {})._rig || null;
    const card = [...document.querySelectorAll('#cards .char-card')].find((c) => (c.querySelector('.mono') || {}).textContent === id);
    if (!card) return { error: 'card not found: ' + id };
    card.click();
    const rig = await waitRig(prev);
    return rig ? { rig } : { error: 'mount timeout: ' + id };
  };
  const click = (action) => {
    const btn = [...document.querySelectorAll('#actions [data-action]')].find((b) => b.dataset.action === action);
    if (!btn) return { error: 'button not found: ' + action };
    btn.click();
    const rig = document.getElementById('preview')._rig;
    return { rig, tl: rig && rig._previewTl };
  };
  const out = { six: [], rapid: {}, switches: [], resources: performance.getEntriesByType('resource').length };

  const d = await select('default');
  if (d.error) return { ...out, error: d.error };
  const onlySix = [...document.querySelectorAll('#actions [data-action]')].map((b) => b.dataset.action);
  out.sixActionsDisplayed = onlySix;
  for (const a of ['idle', 'wave', 'nod', 'speak', 'point', 'cheer']) {
    const c = click(a);
    if (!c.tl) { out.six.push({ action: a, timeline: false, error: c.error }); continue; }
    out.six.push({ action: a, timeline: true, ...(await motion(c.tl, c.rig)) });
  }

  const r1 = click('idle');
  const old1 = r1.tl;
  const t0 = old1.time();
  const r2 = click('wave');
  const t1 = r2.tl;
  const r3 = click('speak');
  const t2 = r3.tl;
  const r4 = click('point');
  const t3 = r4.tl;
  await sleep(60);
  const killedTimeA = old1.time();
  await sleep(220);
  const killedTimeB = old1.time();
  const pointStart = t3.time();
  await sleep(220);
  const pointEnd = t3.time();
  out.rapid = {
    lengths: [old1.duration(), t1.duration(), t2.duration(), t3.duration()].map((x) => Math.round(x * 1000) / 1000),
    currentIsLast: r4.rig._previewTl === t3,
    oldKilledStable: killedTimeA === killedTimeB && killedTimeA === t0,
    currentAdvancing: pointEnd > pointStart,
    seconds: { killedTimeA, killedTimeB, pointStart, pointEnd },
  };

  await select('default');
  const w = click('wave');
  const oldRig = w.rig, oldTl = w.tl;
  const before = oldTl.time();
  const dog = await select('dog');
  if (dog.error) out.switches.push({ to: 'dog', error: dog.error });
  else {
    await sleep(220);
    const after = oldTl.time();
    const dw = click('wagTail');
    const dm = dw.tl ? await motion(dw.tl, dw.rig) : null;
    out.switches.push({ to: 'dog', rigChanged: dog.rig !== oldRig, oldFrozen: before === after, newMotion: !!(dm && dm.motion), newDuration: dm && dm.duration, testAction: 'wagTail', actions: [...document.querySelectorAll('#actions [data-action]')].map((b) => b.dataset.action) });
  }
  const dogRig = dog.rig;
  const dogTl = dog.rig && dog.rig._previewTl;
  const dogBefore = dogTl ? dogTl.time() : null;
  const cat = await select('rabbit');
  if (cat.error) out.switches.push({ to: 'rabbit', error: cat.error });
  else {
    await sleep(220);
    const dogAfter = dogTl ? dogTl.time() : null;
    const rw = click('binky');
    const rm = rw.tl ? await motion(rw.tl, rw.rig) : null;
    out.switches.push({ to: 'rabbit', rigChanged: cat.rig !== dogRig, previousFrozen: dogBefore === dogAfter, newMotion: !!(rm && rm.motion), newDuration: rm && rm.duration, testAction: 'binky', actions: [...document.querySelectorAll('#actions [data-action]')].map((b) => b.dataset.action) });
  }
  out.consoleErrorText = (document.querySelector('.notice') || {}).textContent || '';
  return out;
})()

(async () => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const until = async (fn, label, ms = 20000) => {
    const t0 = Date.now();
    while (Date.now() - t0 < ms) { const v = fn(); if (v) return v; await sleep(100); }
    throw new Error('timeout: ' + label);
  };
  const statusText = () => (document.getElementById('shellStatus') || {}).textContent || '';
  const noteText = () => (document.getElementById('notice') || {}).textContent || '';
  await until(() => window.__m3 && window.__m3.snapshot().id && window.__m3.state.library, 'scene ready');
  const snap = window.__m3.snapshot();
  const base = { id: snap.id, turns: snap.turns, dirty: snap.dirty, scenes: snap.scenes };
  const out = { base, validate: {}, build: {}, preview: {}, open: {}, undoRedo: {}, export: {}, renderModal: {}, resources: performance.getEntriesByType('resource').length };

  document.getElementById('validateBtn').click();
  await until(() => window.__m3.validation() || /CHƯA đạt|lỗi/i.test(statusText()), 'validate');
  out.validate = { ok: !!(window.__m3.validation() && window.__m3.validation().ok), status: statusText(), note: noteText().slice(0, 300) };

  const buildBefore = window.__m3.state.build;
  document.getElementById('buildBtn').click();
  await until(() => (window.__m3.state.build && window.__m3.state.build !== buildBefore) || /Dựng xong|lỗi/i.test(statusText()), 'build');
  await sleep(300);
  const b = window.__m3.state.build || {};
  out.build = { ok: !!b.ok, duration: b.duration, output: b.output, timelineDuration: b.timelineDuration, status: statusText(), note: noteText().slice(0, 300) };

  const frame = document.getElementById('previewFrame');
  await until(() => frame.getAttribute('src'), 'preview src');
  out.preview = { src: frame.getAttribute('src'), holderVisible: !document.getElementById('previewHolder').hidden, status: statusText() };

  const other = base.scenes.find((id) => id !== base.id);
  if (other) {
    const picker = document.getElementById('scenePicker');
    picker.value = other;
    picker.dispatchEvent(new Event('change', { bubbles: true }));
    await until(() => window.__m3.snapshot().id === other, 'open other');
    const opened = window.__m3.snapshot();
    await window.__m3.selectScene(base.id);
    const back = window.__m3.snapshot();
    out.open = { other, openedTurns: opened.turns, restored: back.id === base.id, restoredTurns: back.turns, status: statusText() };
  } else out.open = { skipped: 'only one scene' };

  await until(() => window.__m3.snapshot().id === base.id, 'back home');
  const t0 = window.__m3.snapshot().turns;
  document.getElementById('addTurnBtn').click();
  await sleep(120);
  const added = window.__m3.snapshot();
  const undoState = { enabled: !document.getElementById('undoBtn').disabled, dirty: added.dirty, turns: added.turns, label: (document.getElementById('dirtyLabel') || {}).textContent };
  document.getElementById('undoBtn').click();
  await sleep(120);
  const undone = window.__m3.snapshot();
  const redoState = { enabled: !document.getElementById('redoBtn').disabled, turns: undone.turns, label: (document.getElementById('dirtyLabel') || {}).textContent };
  document.getElementById('redoBtn').click();
  await sleep(120);
  const redone = window.__m3.snapshot();
  document.getElementById('undoBtn').click();
  await sleep(120);
  const back = window.__m3.snapshot();
  out.undoRedo = { baseline: t0, added, undoState, undone, redoState, redone, back, note: noteText().slice(0, 200) };

  window.__m3.exportFiles();
  await sleep(250);
  out.export = { fired: true, status: statusText(), note: noteText().slice(0, 160) };

  await window.__m3.openRenderModal();
  await sleep(200);
  out.renderModal = {
    open: !document.getElementById('renderModal').hidden,
    summary: (document.getElementById('renderSummary') || {}).textContent,
    output: (document.getElementById('renderOutput') || {}).value,
    autoSaved: window.__m3.snapshot().dirty,
  };
  window.__m3.closeRenderModal();
  out.final = window.__m3.snapshot();
  out.notice = noteText().slice(0, 300);
  return out;
})()

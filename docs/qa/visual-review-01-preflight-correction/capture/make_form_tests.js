const fs = require('fs');
const js = String.raw`
(async () => {
  const vr = window.__visualReview;
  const checks = [];
  const ok = (name, cond, detail) => checks.push({name, pass: !!cond, detail: detail === undefined ? null : detail});
  const rows = () => [...document.querySelectorAll('.review-row')];
  const row = id => document.querySelector('.review-row[data-id="' + id + '"]');
  const setVerdict = (id, verdict) => {
    const r = row(id);
    r.querySelectorAll('input[type="radio"]').forEach(input => { input.checked = input.value === verdict; });
    r.dispatchEvent(new Event('change', {bubbles: true}));
  };
  const setDefect = (id, text) => {
    const r = row(id);
    const ta = r.querySelector('[data-field="defect"]');
    ta.value = text;
    ta.dispatchEvent(new Event('input', {bubbles: true}));
  };
  const setNotes = (id, text) => {
    const r = row(id);
    const ta = r.querySelector('[data-field="notes"]');
    ta.value = text;
    ta.dispatchEvent(new Event('input', {bubbles: true}));
  };
  const statusText = () => document.getElementById('form-status').textContent.trim();
  const exportText = () => document.getElementById('export-status').textContent.trim();
  const jsonText = () => document.getElementById('result-json').value.trim();

  vr.clearDraft();
  const initial = vr.collect();
  ok('10 review rows rendered', rows().length === 10, rows().length);
  ok('initial 0 verdict => PENDING_USER', initial.status === 'PENDING_USER' && initial.summary.selected === 0, initial.status);
  ok('initial badge says PENDING_USER DRAFT', statusText().includes('PENDING_USER') && statusText().includes('DRAFT'), statusText());
  ok('initial not export ready', initial.summary.export_ready === false, initial.summary.export_ready);
  ok('initial no item has verdict', initial.items.every(i => i.verdict === null), initial.items.filter(i => i.verdict).length);

  const images = [...new Set([...document.images].map(i => i.src).filter(s => s.includes('/evidence/')))];
  ok('35 evidence images referenced in DOM', images.length === 35, images.length);
  const imageRes = await Promise.all(images.map(async src => {
    const res = await fetch(src, {cache: 'no-store'});
    const buf = await res.blob();
    return {src, status: res.status, bytes: buf.size};
  }));
  ok('all evidence images HTTP 200', imageRes.every(i => i.status === 200 && i.bytes > 0), imageRes.filter(i => i.status !== 200 || i.bytes === 0));
  const metaLinks = [...document.querySelectorAll('.meta-link a')].map(a => a.href);
  const metaRes = await Promise.all(metaLinks.map(async src => {
    const res = await fetch(src, {cache: 'no-store'});
    return {src, status: res.status};
  }));
  ok('all metadata links HTTP 200', metaRes.length === 7 && metaRes.every(m => m.status === 200), {count: metaRes.length, bad: metaRes.filter(m => m.status !== 200)});

  // 9/10 DRAFT
  const ids = vr.REVIEW_ITEMS.map(i => i.id);
  ids.slice(0, 9).forEach(id => setVerdict(id, 'ACCEPTED'));
  setVerdict(ids[9], null);
  let d = vr.collect();
  ok('9/10 => DRAFT', d.status === 'DRAFT' && d.summary.selected === 9, {status: d.status, selected: d.summary.selected});
  ok('9/10 badge says DRAFT 9/10', statusText().includes('DRAFT') && statusText().includes('9/10'), statusText());
  ok('9/10 export blocked', vr.generate() === null && jsonText() === '', exportText());
  ok('9/10 export message mentions 9/10', exportText().includes('9/10'), exportText());

  // 10/10 all accepted
  setVerdict(ids[9], 'ACCEPTED');
  d = vr.collect();
  ok('10/10 => READY_TO_SUBMIT', d.status === 'READY_TO_SUBMIT' && d.summary.selected === 10, d.status);
  ok('10/10 all accepted counts', d.summary.counts.ACCEPTED === 10 && d.summary.counts.REJECTED === 0 && d.summary.counts.NEEDS_REVIEW === 0, d.summary.counts);
  ok('10/10 badge shows counts', statusText().includes('10 ACCEPTED') && statusText().includes('0 REJECTED') && statusText().includes('0 NEEDS_REVIEW'), statusText());
  const exportedAll = vr.generate();
  const parsedAll = exportedAll ? JSON.parse(exportedAll) : null;
  ok('10/10 JSON exports and parses', !!parsedAll && parsedAll.items.length === 10 && parsedAll.status === 'READY_TO_SUBMIT', parsedAll && parsedAll.status);
  ok('export timestamp present', !!parsedAll && !Number.isNaN(Date.parse(parsedAll.exported_at)) && !Number.isNaN(Date.parse(parsedAll.reviewed_at)), parsedAll && parsedAll.exported_at);

  // Mixed: 7 accepted, 2 rejected (one missing defect), 1 needs review
  setVerdict(ids[0], 'REJECTED'); setDefect(ids[0], '');
  setVerdict(ids[1], 'REJECTED'); setDefect(ids[1], 'Point hand overlaps torso at 50%.');
  setVerdict(ids[2], 'NEEDS_REVIEW'); setNotes(ids[2], 'Need live check at full face framing.');
  d = vr.collect();
  ok('mixed counts 7/2/1', d.summary.counts.ACCEPTED === 7 && d.summary.counts.REJECTED === 2 && d.summary.counts.NEEDS_REVIEW === 1, d.summary.counts);
  ok('mixed READY but export blocked by missing defect', d.status === 'READY_TO_SUBMIT' && d.summary.export_ready === false && d.summary.missing_defect === 1, {status: d.status, ready: d.summary.export_ready, missing: d.summary.missing_defect});
  ok('missing defect row marked', row(ids[0]).classList.contains('missing-defect') && row(ids[0]).querySelector('[data-field="defect"]').getAttribute('aria-invalid') === 'true', row(ids[0]).className);
  ok('missing defect row error visible', row(ids[0]).querySelector('[data-error="defect"]').classList.contains('show'), row(ids[0]).querySelector('[data-error="defect"]').className);
  const blocked = vr.generate();
  ok('blocked export returns null and clears JSON', blocked === null && jsonText() === '', exportText());
  ok('blocked message names missing defect', exportText().includes('thiếu defect'), exportText());
  ok('badge still shows mixed counts', statusText().includes('7 ACCEPTED') && statusText().includes('2 REJECTED') && statusText().includes('1 NEEDS_REVIEW'), statusText());

  setDefect(ids[0], 'Speak mouth closes at 75%.');
  d = vr.collect();
  ok('defect filled => export ready', d.summary.export_ready === true && d.summary.missing_defect === 0, d.summary);
  const mixed = vr.generate();
  const parsedMixed = mixed ? JSON.parse(mixed) : null;
  ok('mixed JSON has 10 items and preserved defects', !!parsedMixed && parsedMixed.items.length === 10
    && parsedMixed.items.find(i => i.id === ids[0]).defect === 'Speak mouth closes at 75%.'
    && parsedMixed.items.find(i => i.id === ids[2]).verdict === 'NEEDS_REVIEW', parsedMixed && parsedMixed.items.filter(i => i.verdict === 'REJECTED'));
  ok('mixed JSON preserves per-item evidence', !!parsedMixed && parsedMixed.items.every(i => typeof i.evidence === 'string' && i.evidence.length > 10), parsedMixed && parsedMixed.items.map(i => i.id + ':' + (i.evidence ? i.evidence.length : 0)));
  ok('mixed export_ready true in JSON', !!parsedMixed && parsedMixed.summary.export_ready === true && parsedMixed.session_completion === 'READY_TO_SUBMIT', parsedMixed && parsedMixed.session_completion);
  ok('exported_reviewed_at present', !!parsedMixed && !Number.isNaN(Date.parse(parsedMixed.reviewed_at)), parsedMixed && parsedMixed.reviewed_at);

  // reset
  vr.clearDraft();
  d = vr.collect();
  ok('reset => PENDING_USER', d.status === 'PENDING_USER' && d.summary.selected === 0 && d.summary.counts.ACCEPTED === 0 && d.summary.counts.REJECTED === 0 && d.summary.counts.NEEDS_REVIEW === 0, d.summary);
  ok('reset clears verdicts and defects', d.items.every(i => i.verdict === null && i.defect === '' && i.notes === ''), d.items.filter(i => i.verdict || i.defect || i.notes).length);
  ok('reset badge PENDING_USER DRAFT', statusText().includes('PENDING_USER') && statusText().includes('DRAFT'), statusText());
  ok('reset export blocked', vr.generate() === null && jsonText() === '', exportText());
  ok('no ALL PASSED text in review UI', !/ALL PASSED/i.test(document.getElementById('review').innerText + document.getElementById('result').innerText), null);

  document.getElementById('review').scrollIntoView({block: 'start'});
  await new Promise(r => setTimeout(r, 250));

  return JSON.stringify({
    checks,
    pass: checks.every(c => c.pass),
    failed: checks.filter(c => !c.pass),
    images: imageRes.length,
    metadata: metaRes.length,
    finalStatus: statusText()
  }, null, 2);
})()
`;
const steps = [
  {eval: js},
  {screenshot: 'docs/qa/visual-review-01-preflight-correction/capture/review-form-tested.png'}
];
fs.writeFileSync('docs/qa/visual-review-01-preflight-correction/capture/form-tests.steps.json', JSON.stringify(steps, null, 2) + '\n');
console.log('wrote form-tests.steps.json');

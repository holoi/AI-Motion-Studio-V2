"""Maintenance 04.1 — same-origin iframe layout probe for Storage Manager."""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
OUT = WS / 'docs' / 'maintenance' / 'maintenance-04-1'
PROBE = OUT / 'layout-probe.html'
PROBE.write_text('''<!doctype html><meta charset="utf-8"><body style="margin:0">
<iframe id="f" src="/v2/storage.html" style="width:100vw;height:100vh;border:0"></iframe>
<pre id="result">PENDING</pre><script>
const q = new URLSearchParams(location.search);
const reqW = Number(q.get('w')) || 0, reqH = Number(q.get('h')) || 0;
const frame = document.getElementById('f');
if (reqW) frame.style.width = reqW + 'px';
if (reqH) frame.style.height = reqH + 'px';
const rects = (els) => Array.from(els).map(e => e.getBoundingClientRect());
const overlap = (a, b) => a.right > b.left + 1 && b.right > a.left + 1 && a.bottom > b.top + 1 && b.bottom > a.top + 1;
setTimeout(() => {
  const doc = document.getElementById('f').contentDocument;
  const win = document.getElementById('f').contentWindow;
  const out = {requested: [reqW, reqH], viewport: [win.innerWidth, win.innerHeight], checks: []};
  const stats = doc.querySelectorAll('.m5-stat b');
  out.checks.push({name: 'summary_cards_rendered', ok: stats.length >= 10, count: stats.length});
  out.checks.push({name: 'summary_numbers_not_clipped', ok: Array.from(stats).every(e => e.scrollWidth <= e.clientWidth + 1),
    widths: Array.from(stats).map(e => [e.scrollWidth, e.clientWidth])});
  const nums = doc.querySelectorAll('.m5-stat small .num');
  out.checks.push({name: 'exact_bytes_nowrap', ok: Array.from(nums).every(e => e.scrollWidth <= e.clientWidth + 1), count: nums.length});
  let kvBad = 0, kvTotal = 0;
  doc.querySelectorAll('.storage-card .storage-kv').forEach(kv => {
    const cells = kv.children; if (cells.length < 2) return;
    kvTotal++; const [a, b] = [cells[0].getBoundingClientRect(), cells[1].getBoundingClientRect()];
    if (overlap(a, b)) kvBad++;
  });
  out.checks.push({name: 'candidate_fields_no_overlap', ok: kvBad === 0 && kvTotal > 0, bad: kvBad, total: kvTotal});
  let rowBad = 0, rowTotal = 0;
  doc.querySelectorAll('.storage-archive-row').forEach(row => {
    const r = rects(row.children); rowTotal++;
    for (let i = 1; i < r.length; i++) if (overlap(r[i - 1], r[i])) rowBad++;
  });
  out.checks.push({name: 'archive_fields_no_overlap', ok: rowBad === 0 && rowTotal >= 20, bad: rowBad, total: rowTotal});
  out.checks.push({name: 'no_horizontal_overflow', ok: doc.documentElement.scrollWidth <= win.innerWidth + 1,
    scrollWidth: doc.documentElement.scrollWidth, viewportWidth: win.innerWidth});
  out.checks.push({name: 'scope_explanation_visible', ok: !!doc.getElementById('candidateScope') && !doc.getElementById('candidateScope').hidden});
  document.getElementById('result').textContent = JSON.stringify(out);
}, 5000);
</script></body>''', encoding='utf-8')

CHROME = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
results = {}
base = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8315'
profile = OUT / 'probe-profile'
for name, size, w, h in [('desktop', '1440,900', 1440, 900), ('tablet', '1024,768', 1024, 768), ('mobile', '390,844', 390, 844)]:
    url = base + '/docs/maintenance/maintenance-04-1/layout-probe.html?w=' + str(w) + '&h=' + str(h)
    r = subprocess.run([str(CHROME), '--headless=new', '--disable-gpu', '--no-first-run', '--user-data-dir=' + str(profile),
                        '--virtual-time-budget=9000', '--window-size=' + size, '--dump-dom', url],
                       capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
    m = re.search(r'<pre id="result">(.*?)</pre>', r.stdout or '', re.S)
    if not m:
        results[name] = {'status': 'BLOCKED', 'reason': 'no probe result', 'stderr': (r.stderr or '')[:300]}
        continue
    try:
        results[name] = json.loads(html.unescape(m.group(1)))
    except ValueError:
        results[name] = {'status': 'BLOCKED', 'reason': 'invalid probe result', 'raw': m.group(1)[:300]}
(OUT / 'layout-probe-results.json').write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k: (all(c['ok'] for c in v.get('checks', [])) if 'checks' in v else v.get('status')) for k, v in results.items()}, ensure_ascii=False))

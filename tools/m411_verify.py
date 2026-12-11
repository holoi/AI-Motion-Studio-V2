"""Maintenance 04.1.1 — real Chrome responsive overflow verification."""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
OUT = WS / 'docs' / 'maintenance' / 'maintenance-04-1-1'
OUT.mkdir(parents=True, exist_ok=True)
CHROME = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
PORT = 8316
BASE = f'http://127.0.0.1:{PORT}'
PROFILE = Path(tempfile.mkdtemp(prefix='m04-1-1-chrome-', dir=Path(os.environ.get('TEMP') or tempfile.gettempdir())))
PROBE = OUT / 'overflow-probe.html'
PROBE.write_text('''<!doctype html><meta charset="utf-8"><body style="margin:0">
<iframe id="f" src="/v2/storage.html" style="border:0"></iframe><pre id="result">PENDING</pre><script>
const q = new URLSearchParams(location.search);
const W = Number(q.get('w')) || 1440, H = Number(q.get('h')) || 900;
const frame = document.getElementById('f'); frame.style.width = W + 'px'; frame.style.height = H + 'px';
const box = (e) => { const r = e.getBoundingClientRect(); return {left: Math.round(r.left), right: Math.round(r.right),
  width: Math.round(r.width), height: Math.round(r.height)}; };
setTimeout(() => {
  const doc = frame.contentDocument;
  const root = doc.documentElement, body = doc.body, vw = root.clientWidth;
  const data = {
    requested: [W, H],
    document: {scrollWidth: root.scrollWidth, clientWidth: root.clientWidth},
    body: {scrollWidth: body.scrollWidth, clientWidth: body.clientWidth},
    hasHorizontalOverflow: root.scrollWidth > root.clientWidth + 1 || body.scrollWidth > body.clientWidth + 1,
    components: {},
    overflowElements: [],
    clippedText: [],
  };
  const targets = {
    header: '.shell-header', projectSelector: '.shell-project', runtimeStatus: '.shell-status',
    sidebar: '.shell-sidebar', overviewGrid: '.m5-stats', candidateCard: '.storage-card',
    archiveList: '.storage-rows', panel: '.panel', section: '.m5-section', main: '.shell-main'
  };
  for (const [name, sel] of Object.entries(targets)) {
    const el = doc.querySelector(sel);
    if (el) data.components[name] = {...box(el), scrollWidth: el.scrollWidth, clientWidth: el.clientWidth};
  }
  doc.querySelectorAll('body *').forEach((el) => {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) return;
    if (el.closest('.shell-sidebar') || el.classList.contains('shell-sidebar')) return;
    if (r.right > vw + 1 || r.left < -1) data.overflowElements.push({
      tag: el.tagName, cls: String(el.className).slice(0, 90), ...box(el)
    });
    if (el.children.length === 0 && el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflowX !== 'auto')
      data.clippedText.push({tag: el.tagName, cls: String(el.className).slice(0, 60),
        scrollWidth: el.scrollWidth, clientWidth: el.clientWidth, text: (el.textContent || '').trim().slice(0, 60)});
  });
  data.overflowElements = data.overflowElements.slice(0, 20);
  data.clippedText = data.clippedText.slice(0, 20);
  document.getElementById('result').textContent = JSON.stringify(data);
}, 5000);
</script></body>''', encoding='utf-8')

server = None
results = {}
checks = []
try:
    server = subprocess.Popen([sys.executable, 'tools/serve.py', str(PORT)], cwd=str(WS),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(30):
        try:
            urllib.request.urlopen(BASE + '/v2/storage.html', timeout=2)
            break
        except Exception:
            if server.poll() is not None:
                raise RuntimeError('owned Studio server exited early')
            time.sleep(0.5)
    else:
        raise RuntimeError('owned Studio server not ready in 15 s')
    if not CHROME.is_file():
        raise RuntimeError('Chrome executable not found')
    for endpoint in ('summary', 'candidates', 'archives', 'history', 'lifecycle', 'summary?refresh=1'):
        with urllib.request.urlopen(BASE + '/v2/api/storage/' + endpoint, timeout=15) as r:
            json.load(r)
            checks.append({'name': 'api_' + endpoint.split('?')[0], 'status': 'PASS' if r.status == 200 else 'FAIL',
                           'evidence': {'httpStatus': r.status}})
    common = ['--headless=new', '--disable-gpu', '--no-first-run', '--disable-extensions',
              '--user-data-dir=' + str(PROFILE / 'profile'), '--enable-logging=stderr', '--log-level=0']
    dom = subprocess.run([str(CHROME)] + common + ['--virtual-time-budget=9000', '--dump-dom',
                         BASE + '/v2/storage.html'], capture_output=True, text=True,
                         encoding='utf-8', errors='replace', timeout=60)
    fatal = [l for l in (dom.stderr or '').splitlines() if 'CONSOLE' in l.upper() and 'ERROR' in l]
    checks.append({'name': 'console_no_fatal_errors', 'status': 'PASS' if not fatal else 'FAIL',
                   'evidence': {'fatal': fatal[:8]}})
    for name, wh, w, h in [('mobile', '1440,900', 390, 844), ('tablet', '1440,900', 1024, 768),
                           ('desktop', '1440,900', 1440, 900)]:
        shot = OUT / f'{name}.png'
        subprocess.run([str(CHROME)] + common + [f'--window-size={wh}', f'--screenshot={shot}',
                       BASE + '/v2/storage.html'], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=60)
        checks.append({'name': 'screenshot_' + name,
                       'status': 'PASS' if shot.is_file() and shot.stat().st_size > 5000 else 'FAIL',
                       'evidence': {'path': str(shot), 'bytes': shot.stat().st_size if shot.is_file() else 0,
                                    'note': 'Chrome headless window has a ~500px minimum; exact 390px layout measured by probe iframe.'}})
        url = BASE + '/docs/maintenance/maintenance-04-1-1/overflow-probe.html?w=' + str(w) + '&h=' + str(h)
        r = subprocess.run([str(CHROME)] + common + ['--virtual-time-budget=9000', '--window-size=' + wh,
                           '--dump-dom', url], capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=60)
        m = re.search(r'<pre id="result">(.*?)</pre>', r.stdout or '', re.S)
        if not m:
            results[name] = {'status': 'BLOCKED', 'reason': 'no probe result', 'stderr': (r.stderr or '')[:300]}
            continue
        try:
            results[name] = json.loads(html.unescape(m.group(1)))
        except ValueError:
            results[name] = {'status': 'BLOCKED', 'reason': 'invalid probe result', 'raw': m.group(1)[:300]}
        results[name]['status'] = 'PASS' if not results[name].get('hasHorizontalOverflow') and not results[name].get('overflowElements') else 'FAIL'
        checks.append({'name': 'overflow_' + name, 'status': results[name]['status'],
                       'evidence': {k: results[name].get(k) for k in ('document', 'body', 'overflowElements')}})
except Exception as error:
    checks.append({'name': 'browser_launch', 'status': 'BLOCKED',
                   'evidence': {'reason': type(error).__name__ + ': ' + str(error)[:300]}})
finally:
    if server is not None and server.poll() is None:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)
    shutil.rmtree(PROFILE, ignore_errors=True)
    result = {'type': 'RESPONSIVE_VERIFICATION', 'generatedAt': time.strftime('%Y-%m-%d %H:%M:%S'),
              'status': 'PASS' if all(c['status'] == 'PASS' for c in checks) else 'FAIL',
              'browser': str(CHROME), 'baseUrl': BASE, 'realBrowser': True,
              'httpStatusIsNotAcceptance': True, 'profileCleaned': not PROFILE.exists(),
              'viewports': results, 'checks': checks}
    (OUT / 'browser-qa.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (OUT / 'responsive-verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': result['status'],
                      'viewports': {k: (v.get('document'), v.get('overflowElements'), v.get('status')) for k, v in results.items()},
                      'failed': [c['name'] for c in checks if c['status'] != 'PASS']}, ensure_ascii=False))

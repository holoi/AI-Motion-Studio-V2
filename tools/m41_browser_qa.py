"""Maintenance 04.1 — real Chrome browser QA at 3 viewports, owned profile/server."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
OUT = WS / 'docs' / 'maintenance' / 'maintenance-04-1'
OUT.mkdir(parents=True, exist_ok=True)
CHROME = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
PORT = 8315
BASE = f'http://127.0.0.1:{PORT}'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'after'
scratch = Path(tempfile.mkdtemp(prefix='m04-1-browser-', dir=Path(os.environ.get('TEMP') or tempfile.gettempdir())))
server = None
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
                raise RuntimeError('temporary Studio server exited early')
            time.sleep(0.5)
    else:
        raise RuntimeError('temporary Studio server not ready in 15 s')
    if not CHROME.is_file():
        raise RuntimeError('Chrome executable not found')
    for name in ('summary', 'candidates', 'archives', 'history', 'lifecycle'):
        with urllib.request.urlopen(BASE + '/v2/api/storage/' + name, timeout=15) as resp:
            body = json.load(resp)
            checks.append({'name': 'api_' + name, 'status': 'PASS' if resp.status == 200 and body else 'FAIL',
                           'evidence': {'httpStatus': resp.status, 'type': body.get('type'),
                                        'scanStatus': body.get('scanStatus'), 'generatedAt': body.get('generatedAt')}})
    with urllib.request.urlopen(BASE + '/v2/api/storage/summary?refresh=1', timeout=15) as resp:
        checks.append({'name': 'manual_refresh', 'status': 'PASS' if resp.status == 200 else 'FAIL',
                       'evidence': {'httpStatus': resp.status}})
    common = ['--headless=new', '--disable-gpu', '--no-first-run', '--disable-extensions',
              '--no-default-browser-check', '--user-data-dir=' + str(scratch / 'profile'),
              '--virtual-time-budget=8000', '--enable-logging=stderr', '--log-level=0']
    dom = subprocess.run([str(CHROME)] + common + ['--dump-dom', BASE + '/v2/storage.html'],
                         capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
    html = dom.stdout or ''
    tokens = ['Tổng quan dung lượng', 'Dữ liệu tạm thuộc run QA', 'Vòng đời sản xuất', 'Quét lại',
              'UNKNOWN_DEPENDENCY', 'READ_ONLY_CANDIDATE']
    for token in tokens:
        checks.append({'name': 'dom_' + token.lower().replace(' ', '_'),
                       'status': 'PASS' if token.lower() in html.lower() else 'FAIL',
                       'evidence': {'token': token, 'domBytes': len(html)}})
    for name, wh in [('desktop', '1440,900'), ('tablet', '1024,768'), ('mobile', '390,844')]:
        shot = OUT / f'{MODE.lower()}-{name}.png'
        cap = subprocess.run([str(CHROME)] + common + [f'--screenshot={shot}', f'--window-size={wh}',
                                                       BASE + '/v2/storage.html'],
                             capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
        checks.append({'name': f'screenshot_{name}', 'status': 'PASS' if shot.is_file() and shot.stat().st_size > 5000 else 'FAIL',
                       'evidence': {'path': str(shot), 'bytes': shot.stat().st_size if shot.is_file() else 0}})
    fatal = [l for l in (dom.stderr or '').splitlines() if 'CONSOLE' in l.upper() and 'ERROR' in l]
    checks.append({'name': 'console_no_fatal_errors', 'status': 'PASS' if not fatal else 'FAIL',
                   'evidence': {'fatal': fatal[:8]}})
    status = 'PASS' if all(c['status'] == 'PASS' for c in checks) else 'FAIL'
except Exception as error:
    checks.append({'name': 'browser_launch', 'status': 'BLOCKED',
                   'evidence': {'reason': type(error).__name__ + ': ' + str(error)[:300]}})
    status = 'BLOCKED'
finally:
    if server is not None and server.poll() is None:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)
    shutil.rmtree(scratch, ignore_errors=True)
    result = {'type': 'BROWSER_QA_04_1', 'mode': MODE, 'status': status,
              'generatedAt': time.strftime('%Y-%m-%d %H:%M:%S'), 'browser': str(CHROME),
              'baseUrl': BASE, 'realBrowser': True, 'httpStatusIsNotAcceptance': True,
              'profileCleaned': not scratch.exists(), 'checks': checks}
    (OUT / ('browser-qa-' + MODE + '.json')).write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'mode': MODE, 'status': status, 'failed': [c['name'] for c in checks if c['status'] != 'PASS']}, ensure_ascii=False))

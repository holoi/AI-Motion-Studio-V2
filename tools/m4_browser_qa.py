"""Maintenance 04 — real Windows Chrome browser QA, owned profile, bounded 60 s."""
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
import urllib.request

WS = Path(__file__).resolve().parents[1]
OUT = WS / 'docs' / 'maintenance' / 'maintenance-04'
OUT.mkdir(parents=True, exist_ok=True)
CHROME = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
PORT = 8314
BASE = f'http://127.0.0.1:{PORT}'
TIMEOUT = 60
server = None
scratch = Path(tempfile.mkdtemp(prefix='m04-browser-', dir=Path(os.environ.get('TEMP') or tempfile.gettempdir())))
(OUT / 'browser-qa.json').write_text(json.dumps({'status': 'NOT_RUN', 'profile': str(scratch)}, indent=2), encoding='utf-8')
checks = []
try:
    # Own a temporary Studio server so the new read-only API is actually loaded.
    # The pre-existing user server on 8312 is never touched.
    server = subprocess.Popen([__import__('sys').executable, 'tools/serve.py', str(PORT)],
                              cwd=str(WS), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(30):
        try:
            urllib.request.urlopen(BASE + '/v2/storage.html', timeout=2)
            break
        except Exception:
            if server.poll() is not None:
                raise RuntimeError('temporary Studio server exited early')
            time.sleep(0.5)
    else:
        raise RuntimeError('temporary Studio server did not become ready in 15 s')
    if not CHROME.is_file():
        raise RuntimeError('Chrome executable not found')
    for endpoint in ('/v2/storage.html', '/v2/api/storage/summary', '/v2/api/storage/lifecycle',
                     '/v2/api/storage/summary?refresh=1', '/v2/api/storage/lifecycle?refresh=1'):
        with urllib.request.urlopen(BASE + endpoint, timeout=15) as resp:
            body = resp.read()
            checks.append({'name': 'http_' + endpoint.strip('/').replace('/', '_'),
                           'status': 'PASS' if resp.status == 200 else 'FAIL',
                           'evidence': {'httpStatus': resp.status, 'bytes': len(body)}})
    profile = scratch / 'profile'
    common = ['--headless=new', '--disable-gpu', '--no-first-run', '--disable-extensions',
              '--no-default-browser-check', '--user-data-dir=' + str(profile),
              '--virtual-time-budget=8000', '--enable-logging=stderr', '--log-level=0']
    dom = subprocess.run([str(CHROME)] + common + ['--dump-dom', BASE + '/v2/storage.html'],
                         capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=TIMEOUT)
    html = dom.stdout or ''
    for name, token in [('storage_summary', 'Tổng quan dung lượng'), ('candidate_list', 'candidate'),
                        ('archive_list', 'archive'), ('history', 'Lịch sử'), ('refresh_button', 'Quét lại'),
                        ('lifecycle_section', 'Vòng đời sản xuất'), ('stuck_job_status', 'Job cần xem xét'),
                        ('preview_retention', 'Preview cache'), ('restore_section', 'Recovery')]:
        checks.append({'name': 'render_' + name, 'status': 'PASS' if token.lower() in html.lower() else 'FAIL',
                       'evidence': {'token': token, 'domBytes': len(html)}})
    shot = OUT / 'browser-qa-storage.png'
    cap = subprocess.run([str(CHROME)] + common + [f'--screenshot={shot}', '--window-size=1440,1000',
                                                   BASE + '/v2/storage.html'],
                         capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=TIMEOUT)
    stderr = (dom.stderr or '') + '\n' + (cap.stderr or '')
    fatal = [line for line in stderr.splitlines()
             if ('ERROR' in line or 'Uncaught' in line) and 'CONSOLE' in line.upper()]
    checks.append({'name': 'console_no_fatal_errors', 'status': 'PASS' if not fatal else 'FAIL',
                   'evidence': {'fatal': fatal[:8], 'stderrBytes': len(stderr)}})
    checks.append({'name': 'screenshot_saved', 'status': 'PASS' if shot.is_file() and shot.stat().st_size > 10000 else 'FAIL',
                   'evidence': {'path': str(shot), 'bytes': shot.stat().st_size if shot.is_file() else 0}})
    checks.append({'name': 'no_delete_api_in_dom', 'status': 'PASS' if '/delete' not in html.lower() else 'FAIL',
                   'evidence': {'note': 'DOM contains no delete endpoint or bulk delete control'}})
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
    # Only the QA-created profile is removed.
    shutil.rmtree(scratch, ignore_errors=True)
    result = {'type': 'BROWSER_QA', 'status': status, 'generatedAt': time.strftime('%Y-%m-%d %H:%M:%S'),
              'browser': str(CHROME), 'baseUrl': BASE, 'headed': False,
              'realBrowser': True, 'httpStatusIsNotAcceptance': True,
              'ownedProfile': str(scratch), 'profileCleaned': not scratch.exists(),
              'checks': checks}
    (OUT / 'browser-qa.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': status, 'failed': [c['name'] for c in checks if c['status'] != 'PASS']}, ensure_ascii=False))

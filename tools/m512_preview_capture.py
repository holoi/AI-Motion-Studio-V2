"""M5.12 — own-server Chrome capture for the walk preview.

Writes one PNG per requested pose plus a small capture manifest. Never touches
the M5.9/M5.10/M5.11 evidence or any shared server.
"""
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
OUT = WS / 'docs' / 'qa' / 'm5-12'
PAGE = 'docs/qa/m5-12/preview.html'
PORT = 8321
CHROME = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
BASE = f'http://127.0.0.1:{PORT}'
PROFILE = Path(tempfile.mkdtemp(prefix='m512-preview-', dir=Path(os.environ.get('TEMP') or tempfile.gettempdir())))

SHOTS = [
    ('preview-right-start.png', 1, 0.0),
    ('preview-right-peak.png', 1, 0.45),
    ('preview-right-mid.png', 1, 0.9),
    ('preview-right-settle.png', 1, 1.52),
    ('preview-right-end.png', 1, 2.02),
    ('preview-left-peak.png', -1, 0.45),
]


def url(t, d):
    return f'{BASE}/{PAGE}?dir={d}&t={t}&play=0'


server = None
try:
    server = subprocess.Popen([sys.executable, 'tools/serve.py', str(PORT)], cwd=str(WS),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(30):
        try:
            urllib.request.urlopen(BASE + '/' + PAGE, timeout=2)
            break
        except Exception:
            if server.poll() is not None:
                raise RuntimeError('owned server exited early')
            time.sleep(0.5)
    else:
        raise RuntimeError('owned server not ready')

    common = [str(CHROME), '--headless=new', '--disable-gpu', '--no-first-run', '--disable-extensions',
              '--hide-scrollbars', '--user-data-dir=' + str(PROFILE / 'profile'),
              '--window-size=1100,900', '--virtual-time-budget=6000']

    dom = subprocess.run(common + ['--dump-dom', url(0.45, 1)], capture_output=True, text=True,
                         encoding='utf-8', errors='replace', timeout=60)
    svg_ok = bool(re.search(r'<svg[\s>]', dom.stdout or '', re.I))
    status_m = re.search(r'id="status"[^>]*>(.*?)</div>', dom.stdout or '', re.S)
    status = re.sub(r'<[^>]+>', '', status_m.group(1)).strip() if status_m else None
    fatal = [l for l in (dom.stderr or '').splitlines() if 'CONSOLE' in l.upper() and 'ERROR' in l]

    manifest = {'page': PAGE, 'svg_present': svg_ok, 'status_text': status,
                'runtime_error': status if status and status.startswith('Runtime failed') else None,
                'console_fatal': fatal[:8], 'shots': []}
    for name, d, t in SHOTS:
        shot = OUT / name
        if shot.is_file():
            shot.unlink()
        r = subprocess.run(common + ['--screenshot=' + str(shot), url(t, d)], capture_output=True,
                           text=True, encoding='utf-8', errors='replace', timeout=60)
        manifest['shots'].append({'file': name, 'direction': d, 'time_s': t,
                                  'bytes': shot.stat().st_size if shot.is_file() else 0,
                                  'exit': r.returncode})
    (OUT / 'preview-capture.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
finally:
    if server is not None and server.poll() is None:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)
    shutil.rmtree(PROFILE, ignore_errors=True)

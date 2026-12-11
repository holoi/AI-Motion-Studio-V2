"""M5.12 real-Chrome runner with owned server, explicit timeout and separate evidence names.

Does not modify M5.9/M5.10/M5.11 evidence. Writes JSON before the optional screenshot.
"""
import argparse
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
AP = argparse.ArgumentParser()
AP.add_argument('--page', required=True)
AP.add_argument('--out', required=True)
AP.add_argument('--port', type=int, default=8320)
AP.add_argument('--json-name', default='runtime-motion-probe.json')
AP.add_argument('--png-name', default='runtime-motion-probe.png')
AP.add_argument('--budget', type=int, default=24000)
AP.add_argument('--timeout', type=int, default=90)
AP.add_argument('--screenshot-timeout', type=int, default=25)
AP.add_argument('--no-screenshot', action='store_true')
ARGS = AP.parse_args()
PAGE = ARGS.page.replace(os.sep, '/').lstrip('/')
OUT = WS / ARGS.out
OUT.mkdir(parents=True, exist_ok=True)
CHROME = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
PORT = ARGS.port
BASE = f'http://127.0.0.1:{PORT}'
PROFILE = Path(tempfile.mkdtemp(prefix='m512-chrome-', dir=Path(os.environ.get('TEMP') or tempfile.gettempdir())))
server = None
shot_note = ''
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
              '--user-data-dir=' + str(PROFILE / 'profile'), '--virtual-time-budget=' + str(ARGS.budget),
              '--window-size=1000,620', '--enable-logging=stderr', '--log-level=0']
    run = subprocess.run(common + ['--dump-dom', BASE + '/' + PAGE],
                         capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=ARGS.timeout)
    m = re.search(r'<pre id="result"[^>]*>(.*?)</pre>', run.stdout or '', re.S)
    if not m:
        raise RuntimeError('no probe result; stderr=' + (run.stderr or '')[:300])
    data = json.loads(html.unescape(m.group(1)))
    data['consoleFatal'] = [l for l in (run.stderr or '').splitlines() if 'CONSOLE' in l.upper() and 'ERROR' in l][:8]
    json_path = OUT / ARGS.json_name
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if not ARGS.no_screenshot:
        shot = OUT / ARGS.png_name
        if shot.is_file():
            shot.unlink()
        try:
            subprocess.run(common + ['--screenshot=' + str(shot), BASE + '/' + PAGE],
                           capture_output=True, text=True, encoding='utf-8', errors='replace',
                           timeout=ARGS.screenshot_timeout)
        except subprocess.TimeoutExpired:
            shot_note = 'screenshot timed out; JSON evidence still valid'
        if not shot.is_file():
            data['screenshot'] = None
            data['screenshotBytes'] = 0
            data['screenshotNote'] = shot_note or 'screenshot not produced'
        else:
            data['screenshot'] = str(shot)
            data['screenshotBytes'] = shot.stat().st_size
            if shot_note:
                data['screenshotNote'] = shot_note
        json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'ok': data.get('ok'), 'errors': data.get('errors'), 'screenshot': data.get('screenshotBytes'),
                      'screenshotNote': data.get('screenshotNote'), 'consoleFatal': data['consoleFatal']}, ensure_ascii=False))
finally:
    if server is not None and server.poll() is None:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill(); server.wait(timeout=5)
    shutil.rmtree(PROFILE, ignore_errors=True)

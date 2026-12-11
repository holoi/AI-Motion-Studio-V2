#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Library wave/nod network proof: confirm both actions are in-memory only.

Corrected sibling of the earlier hung attempt (that one used time.sleep(1000)).
No writes to production data; only reads /v2/library.html and lets the page
perform its own GET requests.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, r'D:\AI-Motion-Studio-V2\tools')
from chrome_run import DevTools  # noqa: E402

BASE = 'http://127.0.0.1:8392'
RUN = os.path.dirname(os.path.abspath(__file__))
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

profile = tempfile.mkdtemp(prefix='qa-ab-supp2-net-')
proc = subprocess.Popen(
    [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
     '--no-default-browser-check', '--remote-debugging-port=0',
     f'--user-data-dir={profile}', 'about:blank'],
    stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)

endpoint = None
started = time.time()
while time.time() - started < 30:
    line = proc.stderr.readline()
    if not line and proc.poll() is not None:
        break
    m = re.search(r'DevTools listening on (ws://\S+)', line or '')
    if m:
        endpoint = m.group(1)
        break
if not endpoint:
    print('ERROR: no devtools endpoint')
    try:
        proc.terminate()
    except Exception:
        pass
    raise SystemExit(1)

tools = DevTools(endpoint)
target = tools.call('Target.createTarget', {'url': 'about:blank'})['targetId']
session = tools.call('Target.attachToTarget', {'targetId': target, 'flatten': True})['sessionId']
call = lambda m, p=None: tools.call(m, p, session)  # noqa: E731
call('Runtime.enable')
call('Network.enable')
call('Log.enable')
call('Page.enable')

reqs, resps, logs, errs = [], [], [], []


def drain():
    while tools.events:
        ev = tools.events.pop(0)
        m = ev.get('method', '')
        p = ev.get('params', {})
        if m == 'Network.requestWillBeSent':
            r = p.get('request', {})
            reqs.append({'url': r.get('url', '')[:500], 'method': r.get('method'), 'type': p.get('type')})
        elif m == 'Network.responseReceived':
            r = p.get('response', {})
            resps.append({'url': r.get('url', '')[:500], 'status': r.get('status'), 'type': p.get('type')})
        elif m == 'Log.entryAdded':
            e = p.get('entry', {})
            logs.append({'level': e.get('level'), 'text': str(e.get('text', ''))[:300],
                         'url': str(e.get('url', ''))[:200]})
        elif m == 'Runtime.exceptionThrown':
            errs.append(str(p.get('exceptionDetails', {}))[:400])


def js(expr):
    r = call('Runtime.evaluate', {'expression': expr, 'returnByValue': True, 'awaitPromise': True})
    if 'exceptionDetails' in r:
        return {'__error': str(r['exceptionDetails'])[:300]}
    return r.get('result', {}).get('value')


call('Page.navigate', {'url': BASE + '/v2/library.html'})
time.sleep(4)
drain()
pick = js("([...document.querySelectorAll('button')].find(b=>(b.innerText||'').includes('Default (plain adult)'))||{}).click?.(); 'ok'")
time.sleep(2)
drain()
mark = len(reqs)
clicked_wave = js("(()=>{const b=[...document.querySelectorAll('button')].find(x=>x.innerText.trim().toLowerCase()==='wave'); if(b){b.click(); return true;} return false;})()")
time.sleep(2)
drain()
wave_reqs = reqs[mark:]
mark2 = len(reqs)
clicked_nod = js("(()=>{const b=[...document.querySelectorAll('button')].find(x=>x.innerText.trim().toLowerCase()==='nod'); if(b){b.click(); return true;} return false;})()")
time.sleep(2)
drain()
nod_reqs = reqs[mark2:]
write_methods = [r for r in reqs if (r.get('method') or '').upper() in ('POST', 'PUT', 'PATCH', 'DELETE')]
proof = {
    'page': BASE + '/v2/library.html',
    'pickedDefault': pick,
    'clickedWave': clicked_wave,
    'clickedNod': clicked_nod,
    'requestsAfterWave': wave_reqs,
    'requestsAfterNod': nod_reqs,
    'allMethods': sorted(set(r['method'] for r in reqs)),
    'allWriteMethodRequests': write_methods,
    'totalRequests': len(reqs),
    'totalResponses': len(resps),
    'responses404': [r for r in resps if r.get('status') == 404],
    'consoleErrors': [l for l in logs if l.get('level') in ('error', 'warning')],
    'pageErrors': errs[:10],
}
with open(os.path.join(RUN, '_library_network_proof.json'), 'w', encoding='utf-8') as f:
    json.dump(proof, f, ensure_ascii=False, indent=2)
    f.write('\n')
print('ok', json.dumps({'wave': clicked_wave, 'nod': clicked_nod,
                        'methods': proof['allMethods'], 'write': len(write_methods),
                        'reqAfterWave': len(wave_reqs), 'reqAfterNod': len(nod_reqs),
                        '404': len(proof['responses404'])}, ensure_ascii=True))
try:
    call('Browser.close')
except Exception:
    pass
proc.terminate()
try:
    proc.wait(timeout=3)
except Exception:
    pass

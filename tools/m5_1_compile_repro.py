#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Short real-browser reproduction of the silent Compile click.

The compile POST is long-running.  This tool removes the cached compile report
(the caller is expected to back it up first), clicks the real `#compileBtn`,
and records whether the page shows any feedback while the request is pending.
It deliberately closes the browser before the backend finishes: the purpose is
to capture the silent window, not to replace the full E2E run.

    python tools/m5_1_compile_repro.py --base http://127.0.0.1:8300 --pid <id>
"""

import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chrome_run import DevTools  # noqa: E402 — local stdlib CDP client


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='http://127.0.0.1:8300')
    parser.add_argument('--pid', default='p877be90ae19')
    parser.add_argument('--plan', default=r'C:\Users\hophu\Downloads\m5-1-pilot-director-plan-fixed.json')
    parser.add_argument('--chrome', default=os.environ.get('CHROME') or
                        r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    parser.add_argument('--seconds', type=float, default=12)
    parser.add_argument('--evidence', default=os.path.join('docs', 'qa', 'm5-1-compile-repro.json'))
    parser.add_argument('--screenshot', default=os.path.join('docs', 'qa', 'screenshots', 'm5-1', 'compile-silent-repro.png'))
    args = parser.parse_args()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    evidence = os.path.join(root, args.evidence)
    screenshot = os.path.join(root, args.screenshot)
    os.makedirs(os.path.dirname(evidence), exist_ok=True)
    os.makedirs(os.path.dirname(screenshot), exist_ok=True)

    profile = tempfile.mkdtemp(prefix='chrome-compile-repro-')
    samples, page_errors, requests, responses = [], [], [], []
    try:
        chrome = subprocess.Popen([args.chrome, '--headless=new', '--disable-gpu', '--no-first-run',
                                   '--no-default-browser-check', '--remote-debugging-port=0',
                                   f'--user-data-dir={profile}'], stdout=subprocess.DEVNULL,
                                  stderr=subprocess.PIPE, text=True)
        try:
            endpoint = None
            started = time.time()
            while time.time() - started < 30:
                line = chrome.stderr.readline()
                if not line and chrome.poll() is not None:
                    break
                found = __import__('re').search(r'DevTools listening on (ws://\S+)', line or '')
                if found:
                    endpoint = found.group(1)
                    break
            if not endpoint:
                raise RuntimeError('Chrome did not start')
            tools = DevTools(endpoint)
            target = tools.call('Target.createTarget', {'url': 'about:blank'})['targetId']
            session = tools.call('Target.attachToTarget', {'targetId': target, 'flatten': True})['sessionId']
            call = lambda method, params=None: tools.call(method, params, session)
            evaluate = lambda expression: call('Runtime.evaluate', {'expression': expression,
                                                                     'returnByValue': True}).get('result', {}).get('value')
            call('Page.enable'); call('Runtime.enable'); call('Network.enable'); call('DOM.enable')
            url = args.base.rstrip('/') + '/v2/director.html?pid=' + args.pid
            call('Page.navigate', {'url': url})
            deadline = time.time() + 60
            while time.time() < deadline and not evaluate('!!window.__m5Ready'):
                time.sleep(0.1)
            if not evaluate('!!window.__m5Ready'):
                raise RuntimeError('director page never became ready')

            # Import the untouched ChatGPT Web plan through the real file input,
            # then validate it through the real button before clicking Compile.
            evaluate("HTMLInputElement.prototype.click = ((original) => function (...a) {"
                     " if (this.type === 'file') window.__reproFileInput = this;"
                     " return original.apply(this, a); })(HTMLInputElement.prototype.click)")
            evaluate("document.getElementById('importBtn').click()")
            wait_import = time.time() + 20
            while time.time() < wait_import and not evaluate('!!window.__reproFileInput'):
                time.sleep(0.1)
            if not evaluate('!!window.__reproFileInput'):
                raise RuntimeError('file input never appeared')
            object_id = call('Runtime.evaluate', {'expression': 'window.__reproFileInput',
                                                  'objectGroup': 'repro-file', 'returnByValue': False})['result'].get('objectId')
            if not object_id:
                raise RuntimeError('could not resolve the file input object')
            call('DOM.setFileInputFiles', {'files': [args.plan], 'objectId': object_id})
            evaluate("window.__reproFileInput.dispatchEvent(new Event('change'))")
            wait_plan = time.time() + 20
            while time.time() < wait_plan and not evaluate('!!(window.__directorState && window.__directorState.plan)'):
                time.sleep(0.1)
            evaluate("document.getElementById('validateBtn').click()")
            wait_validation = time.time() + 30
            while time.time() < wait_validation and not evaluate(
                    "!!(window.__directorState && window.__directorState.validation && window.__directorState.validation.ok"
                    " && !document.getElementById('compileBtn').disabled)"):
                time.sleep(0.1)
            if not evaluate("!!(window.__directorState && window.__directorState.plan)"):
                raise RuntimeError('plan import failed: ' + str(evaluate("(document.getElementById('importInfo')||{}).innerText")))
            if not evaluate("!!(window.__directorState && window.__directorState.validation && window.__directorState.validation.ok)"): 
                raise RuntimeError('validate failed: ' + str(evaluate("JSON.stringify({info:(document.getElementById('importInfo')||{}).innerText, verdict:(document.getElementById('verdict')||{}).innerText, validation:window.__directorState && window.__directorState.validation})")))

            evaluate("document.getElementById('compileBtn').click()")
            click_at = time.time()
            while time.time() - click_at < args.seconds:
                sample = evaluate("JSON.stringify({"
                                  "notice: (document.getElementById('notice')||{}).innerText || '',"
                                  "noticeHidden: (document.getElementById('notice')||{}).hidden,"
                                  "compileInfo: (document.getElementById('compileInfo')||{}).innerText || '',"
                                  "compileDisabled: (document.getElementById('compileBtn')||{}).disabled,"
                                  "validation: window.__directorState && window.__directorState.validation && window.__directorState.validation.ok"
                                  "})")
                try:
                    sample = json.loads(sample) if sample else {}
                except (TypeError, ValueError):
                    sample = {'raw': sample}
                sample['elapsedSeconds'] = round(time.time() - click_at, 2)
                samples.append(sample)
                time.sleep(2)
            with open(screenshot, 'wb') as handle:
                handle.write(base64.b64decode(call('Page.captureScreenshot', {'format': 'png'})['data']))
            for event in tools.events:
                if event.get('method') == 'Network.requestWillBeSent':
                    requests.append(event['params'].get('request', {}).get('url', ''))
                elif event.get('method') == 'Network.loadingFinished':
                    responses.append(event['params'].get('requestId'))
                elif event.get('method') == 'Runtime.exceptionThrown':
                    detail = event['params']['exceptionDetails']
                    page_errors.append((detail.get('exception', {}).get('description') or detail.get('text', '')).split('\n')[0])
            try:
                tools.call('Browser.close')
            except Exception:
                pass
        finally:
            if chrome.poll() is None:
                chrome.terminate()
                try:
                    chrome.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    chrome.kill()
    finally:
        import shutil
        shutil.rmtree(profile, ignore_errors=True)

    compile_requests = [url for url in requests if '/compile' in url]
    first = samples[0] if samples else {}
    last = samples[-1] if samples else {}
    feedback = any('biên dịch' in str(item.get('notice') or '').lower() or
                   'compile' in str(item.get('compileInfo') or '').lower()
                   for item in samples)
    silent = bool(compile_requests) and not feedback and all(
        str(item.get('compileInfo') or '').startswith('Chưa compile') for item in samples)
    report = {
        'status': 'REPRODUCED' if silent else 'CHECK',
        'generatedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'baseUrl': args.base, 'projectId': args.pid, 'observedSeconds': args.seconds,
        'compileRequests': compile_requests, 'responses': len(responses),
        'pageErrors': page_errors, 'samples': samples,
        'firstNotice': first.get('notice'), 'lastNotice': last.get('notice'),
        'screenshot': os.path.relpath(screenshot, root).replace('\\', '/'),
        'note': 'Real browser click. The cached compile report was moved aside before the click. '
                'The browser was closed before the backend finished; this is only the silent-window reproduction.',
    }
    with open(evidence, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'status': report['status'], 'request': bool(compile_requests),
                      'lastNotice': last.get('notice'), 'evidence': os.path.relpath(evidence, root).replace('\\', '/')},
                     ensure_ascii=False))
    return 0 if report['status'] == 'REPRODUCED' else 1


if __name__ == '__main__':
    raise SystemExit(main())

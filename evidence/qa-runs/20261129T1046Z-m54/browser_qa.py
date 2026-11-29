#!/usr/bin/env python3
"""M5.4 small browser QA batch: Human Builder, Animal Builder, Library."""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

ROOT = r'D:\AI-Motion-Studio-V2'
RUN = os.path.join(ROOT, 'evidence', 'qa-runs', '20261129T1046Z-m54')
BASE = 'http://127.0.0.1:8300'
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
SHOTS = os.path.join(RUN, 'browser')
os.makedirs(SHOTS, exist_ok=True)

BASE_EVAL = ("JSON.stringify({title:document.title,"
             "overflow:document.documentElement.scrollWidth>window.innerWidth+2,"
             "objectText:(document.body.innerText||'').includes('[object Object]')")

PAGES = [
    ('human-builder', '/v2/builder.html', BASE_EVAL + ",humanVisible:!document.querySelector('#humanPanels').hidden,"
     "animalHidden:document.querySelector('#animalPanels').hidden,"
     "actions:document.querySelectorAll('#actions [data-action]').length})",
     lambda d: d.get('title') == 'DONE' and d.get('humanVisible') is True and d.get('animalHidden') is True
     and d.get('actions') == 6 and d.get('overflow') is False and d.get('objectText') is False),
    ('animal-builder', '/v2/builder.html?id=u_animal_m54_qa1', BASE_EVAL + ",animalVisible:!document.querySelector('#animalPanels').hidden,"
     "species:document.querySelector('#species').value,"
     "colors:document.querySelectorAll('#animalColors [data-pcolor]').length,"
     "shapes:document.querySelectorAll('#animalShapes [data-pshape]').length,"
     "actions:document.querySelectorAll('#actions [data-action]').length,"
     "moods:document.querySelectorAll('#moods [data-mood]').length,"
     "wearShown:[...document.querySelectorAll('#animalWear input')].filter(i=>!i.closest('label').hidden).length})",
     lambda d: d.get('title') == 'DONE' and d.get('animalVisible') is True and d.get('species') == 'cat'
     and d.get('colors') == 14 and d.get('shapes') == 7 and d.get('actions') == 51
     and d.get('moods') == 9 and d.get('wearShown') == 2 and d.get('overflow') is False
     and d.get('objectText') is False),
    ('library', '/v2/library.html', BASE_EVAL + ",cards:document.querySelectorAll('.char-card').length})",
     lambda d: d.get('title') == 'DONE' and (d.get('cards') or 0) > 0
     and d.get('overflow') is False and d.get('objectText') is False),
]


def main():
    results = []
    for name, path, expression, assert_fn in PAGES:
        log = os.path.join(SHOTS, name + '.errors.txt')
        network = os.path.join(SHOTS, name + '.network.json')
        screenshot = os.path.join(SHOTS, name + '.png')
        command = [sys.executable, os.path.join(ROOT, 'tools', 'chrome_run.py'), BASE + path,
                   '--chrome', CHROME, '--wait', 'DONE,ERROR', '--eval', expression,
                   '--timeout', '35', '--size', '1440x900', '--offline', '--log', log,
                   '--network-log', network, '--screenshot', screenshot]
        try:
            done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                                  encoding='utf-8', errors='replace', timeout=45)
            raw = done.stdout.strip().splitlines()
            data = json.loads(raw[-1]) if raw else None
            data = json.loads(data) if isinstance(data, str) else data
        except (subprocess.TimeoutExpired, ValueError, IndexError, TypeError) as error:
            done, data = None, {'error': str(error)[:200]}
        errors = open(log, encoding='utf-8', errors='replace').read().splitlines() if os.path.isfile(log) else []
        external = []
        if os.path.isfile(network):
            try:
                external = json.load(open(network, encoding='utf-8'))
            except (ValueError, OSError):
                external = [{'invalidLog': True}]
        shot_bytes = open(screenshot, 'rb').read() if os.path.isfile(screenshot) else b''
        ok = bool(done and done.returncode == 0 and data and assert_fn(data)
                  and not errors and not external and len(shot_bytes) > 1000)
        item = {'name': name, 'url': path, 'status': 'PASS' if ok else 'FAIL',
                'exitCode': done.returncode if done else None, 'eval': data,
                'pageErrors': errors, 'externalRequests': external,
                'screenshotBytes': len(shot_bytes),
                'screenshot': os.path.relpath(screenshot, ROOT).replace('\\', '/')}
        results.append(item)
        print(name, item['status'], json.dumps(data, ensure_ascii=True)[:240], flush=True)
    report = {'runId': '20261129T1046Z-m54', 'generatedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
              'baseUrl': BASE, 'viewport': '1440x900', 'offline': True,
              'assertion': 'Technical page readiness, schema-driven Animal Builder controls, no page error or external request; not visual/user acceptance.',
              'results': results,
              'summary': {'total': len(results), 'passed': sum(r['status'] == 'PASS' for r in results),
                          'failed': sum(r['status'] == 'FAIL' for r in results)}}
    with open(os.path.join(RUN, 'browser-qa.json'), 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print('summary', report['summary'], flush=True)
    return 0 if report['summary']['failed'] == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())

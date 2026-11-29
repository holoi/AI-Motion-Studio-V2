#!/usr/bin/env python3
"""M5.4 one-video native animal render acceptance smoke (M5.3 QA fixture reused)."""
import json
import os
import subprocess
import time
from datetime import datetime, timezone

import requests

ROOT = r'D:\AI-Motion-Studio-V2'
RUN = os.path.join(ROOT, 'evidence', 'qa-runs', '20261129T1046Z-m54')
BASE = 'http://127.0.0.1:8300'
SCENE = os.path.join(ROOT, 'evidence', 'qa-runs', '20261129T1019Z-m53', 'animal-scene.json')
OUTPUT = 'v2/output/m54_animal_qa.mp4'
report = {'runId': '20261129T1046Z-m54', 'generatedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
          'status': 'NOT_RUN', 'scene': 'm5-3-animal-qa', 'output': OUTPUT, 'checks': []}


def add(name, ok, **detail):
    report['checks'].append({'name': name, 'status': 'PASS' if ok else 'FAIL', **detail})
    print(name, 'PASS' if ok else 'FAIL', flush=True)


def main():
    scene = json.load(open(SCENE, encoding='utf-8'))
    project = {'id': 'm5-3-animal-qa', 'name': 'M5.3 custom animal render QA', 'scene': scene, 'snapshots': {}}
    r = requests.post(BASE + '/api/v2/scenes', json=project, timeout=15)
    add('sceneSaved', r.status_code in (200, 201), http=r.status_code, response=r.text[:200])
    if not all(c['status'] == 'PASS' for c in report['checks']):
        return finish(1)
    r = requests.post(BASE + '/api/v2/scenes/m5-3-animal-qa/build', json={}, timeout=120)
    add('sceneCompiled', r.status_code in (200, 201), http=r.status_code, response=r.text[:300])
    if not all(c['status'] == 'PASS' for c in report['checks']):
        return finish(1)
    r = requests.post(BASE + '/api/v2/render', json={'id': 'm5-3-animal-qa', 'output': OUTPUT}, timeout=15)
    if r.status_code != 202:
        add('renderAccepted', False, http=r.status_code, response=r.text[:300])
        return finish(1)
    job = r.json().get('job')
    add('renderAccepted', True, http=r.status_code, job=job)
    last = {}
    for _ in range(35):
        time.sleep(2)
        try:
            status = requests.get(BASE + '/api/v2/render/' + job, timeout=15).json()
        except Exception as error:
            last = {'error': str(error)[:200]}
            break
        last = status
        state = str(status.get('status') or '').lower()
        if state in ('done', 'succeeded', 'complete', 'completed'):
            break
        if state in ('failed', 'error', 'cancelled', 'canceled'):
            break
    state = str(last.get('status') or '').lower()
    add('renderCompleted', state in ('done', 'succeeded', 'complete', 'completed'), jobStatus=last)
    if state not in ('done', 'succeeded', 'complete', 'completed'):
        try:
            requests.post(BASE + '/api/v2/render/' + job + '/cancel', json={}, timeout=15)
        except Exception:
            pass
        return finish(1)
    path = os.path.join(ROOT, OUTPUT)
    exists = os.path.isfile(path) and os.path.getsize(path) > 1000
    add('mp4Exists', exists, bytes=os.path.getsize(path) if os.path.exists(path) else 0)
    probe = {}
    if exists:
        done = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                               'format=duration,size,format_name:stream=codec_name,width,height',
                               '-of', 'json', path], cwd=ROOT, capture_output=True, text=True, timeout=30)
        if done.returncode == 0:
            probe = json.loads(done.stdout)
    duration = float((probe.get('format') or {}).get('duration') or 0)
    add('mp4Decodes', bool(probe.get('streams')) and 0 < duration <= 15, duration=duration, probe=probe)
    return finish(0 if all(c['status'] == 'PASS' for c in report['checks']) else 1)


def finish(code):
    report['status'] = 'PASS' if code == 0 else 'FAIL'
    with open(os.path.join(RUN, 'render-qa.json'), 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print('summary', report['status'], flush=True)
    return code


if __name__ == '__main__':
    raise SystemExit(main())

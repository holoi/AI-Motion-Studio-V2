#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Measure the 10 Director Plan V2 actions in the real runtime.

The probe page imports runtime/index.js, builds the same character configs used
by the plan and calls VG.sequence(rig, steps).  Plan durationHint values are
recorded only for comparison; every reported runtime duration comes from the
GSAP timeline returned by sequence().
"""

import json
import os
import sys
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from subprocess import run

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / 'tools'
sys.path.insert(0, str(TOOLS))

import m5_action_review as review  # noqa: E402

OUT = ROOT / 'evidence' / 'm5-1-director-hotfix'
IDENT = 'm5_p877be90ae19'
PLAN_SOURCE = ROOT / 'v2' / 'data' / 'director' / 'projects' / IDENT / 'plan.json'

ROLE_TO_ASSET = {
    'me': 'mother',
    'con_nho': 'boy',
    'con_lon': 'young_man',
    'dong_nghiep': 'young_woman',
}


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def write_json(path, payload):
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write('\n')


def build_plan():
    source = json.loads(PLAN_SOURCE.read_text(encoding='utf-8'))
    tasks = []
    for scene in source.get('scenes') or []:
        for action in scene.get('actions') or []:
            role = str(action.get('character') or '')
            asset = ROLE_TO_ASSET.get(role)
            if not asset:
                raise SystemExit('unmapped V2 character role: ' + role)
            name = str(action.get('action') or '')
            config_file = ROOT / 'configs' / (asset + '.json')
            # boy has no file-backed config; the runtime's baked definition is
            # the same one the compiled scene uses.  Fetching a missing JSON
            # returns the server's HTML fallback, which invalidates the probe.
            config_path = '/configs/' + asset + '.json' if config_file.is_file() else None
            tasks.append({
                'id': action.get('id'),
                'sceneId': scene.get('id'),
                'sceneStart': scene.get('start'),
                'sceneEnd': scene.get('end'),
                'plannedAt': action.get('at'),
                'action': name,
                'label': 'Director Plan V2 · ' + scene.get('id'),
                'variant': 'director-plan-v2',
                'characterId': asset,
                'characterRole': role,
                'method': name,
                'steps': [name],
                'configPath': config_path,
                'setup': {},
                'requirements': {
                    'source': 'v2/data/director/projects/' + IDENT + '/plan.json',
                    'scene': scene.get('id'),
                    'at': action.get('at'),
                    'plannedDuration': action.get('duration'),
                    'note': 'No durationHint is used as a measurement; sequence().duration() is authoritative.',
                },
                'libraryHintSeconds': action.get('duration'),
            })
    plan = {
        'meta': {
            'source': 'v2/data/director/projects/' + IDENT + '/plan.json',
            'planName': source.get('name'),
            'contextRevision': source.get('contextRevision'),
            'actionCount': len(tasks),
            'durationSource': 'GSAP timeline returned by runtime sequence()',
            'defaultDurationUsed': False,
        },
        'tasks': tasks,
    }
    write_json(OUT / 'v2-timing-plan.json', plan)
    return plan


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plan = build_plan()
    chrome = review.find_chrome()
    report = {
        'chrome': chrome,
        'page': '/tools/m5_action_review.html',
        'plan': '/evidence/m5-1-director-hotfix/v2-timing-plan.json',
        'offlineChromeFlag': True,
        'exitCode': None,
        'seconds': None,
        'pageErrors': [],
        'externalRequests': [],
        'result': None,
        'error': None,
        'ok': False,
    }
    if not chrome:
        report['error'] = 'no Chrome/Chromium executable found'
        write_json(OUT / 'v2-timing-browser-report.json', report)
        raise SystemExit(report['error'])

    log_path = OUT / 'v2-timing-browser-errors.txt'
    network_path = OUT / 'v2-timing-browser-network.json'
    for path in (log_path, network_path):
        if path.is_file():
            path.unlink()
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    port = server.server_address[1]
    url = (f'http://127.0.0.1:{port}/tools/m5_action_review.html'
           '?plan=/evidence/m5-1-director-hotfix/v2-timing-plan.json')
    report['url'] = url.replace(str(port), '<loopback-port>')
    command = [
        sys.executable, str(TOOLS / 'chrome_run.py'), url,
        '--chrome', chrome, '--wait', 'DONE,ERROR', '--fail-on-error',
        '--eval', 'JSON.stringify(window.__m5ActionReview)', '--timeout', '300',
        '--size', '1024x768', '--offline', '--log', str(log_path),
        '--network-log', str(network_path),
    ]
    started = time.time()
    try:
        done = run(command, cwd=str(ROOT), capture_output=True, text=True,
                   encoding='utf-8', errors='replace', timeout=330)
        report['exitCode'] = done.returncode
        report['stderr'] = done.stderr.strip()[:2000]
        report['result'], parse_error = review.parse_chrome_stdout(done.stdout)
        if parse_error:
            report['error'] = parse_error
    except Exception as error:
        report['error'] = str(error)[:1000]
    finally:
        report['seconds'] = round(time.time() - started, 2)
        server.shutdown()
        server.server_close()

    report['pageErrors'] = log_path.read_text(encoding='utf-8').splitlines() if log_path.is_file() else []
    if network_path.is_file():
        try:
            report['externalRequests'] = json.loads(network_path.read_text(encoding='utf-8'))
        except (OSError, ValueError) as error:
            report['externalRequests'] = [{'invalidNetworkLog': str(error)}]
    result = report.get('result') or {}
    report['documentTitle'] = result.get('title')
    report['measurementCount'] = len(result.get('measurements') or [])
    report['failureCount'] = len(result.get('failures') or [])
    report['ok'] = bool(
        report['exitCode'] == 0 and not report['error'] and not report['pageErrors']
        and not any(item.get('url') for item in report['externalRequests'] if isinstance(item, dict))
        and result.get('status') == 'DONE'
        and report['measurementCount'] == len(plan['tasks'])
        and report['failureCount'] == 0
    )
    write_json(OUT / 'v2-timing-browser-report.json', report)

    rows = []
    by_id = {item.get('id'): item for item in result.get('measurements') or []}
    for task in plan['tasks']:
        measured = by_id.get(task['id']) or {}
        steps = measured.get('timelineSteps') or []
        first = steps[0] if steps else {}
        run_start = float(first.get('start') or 0)
        duration = float(measured.get('durationSeconds') or 0)
        rows.append({
            'id': task['id'],
            'sceneId': task['sceneId'],
            'action': task['action'],
            'characterRole': task['characterRole'],
            'characterId': task['characterId'],
            'plannedAt': task['plannedAt'],
            'plannedDurationSeconds': task['libraryHintSeconds'],
            'runtimeStartOffsetSeconds': run_start,
            'runtimeDurationSeconds': duration,
            'runtimeEndOffsetSeconds': round(run_start + duration, 6),
            'plannedRuntimeStartSeconds': round(float(task['plannedAt']) + run_start, 6),
            'plannedRuntimeEndSeconds': round(float(task['plannedAt']) + run_start + duration, 6),
            'methodFound': measured.get('methodFound'),
            'runtimeHintUsed': bool(measured.get('libraryHintUsed')),
            'timelineSteps': steps,
            'failure': next((f for f in result.get('failures') or [] if f.get('id') == task['id']), None),
        })
    write_json(OUT / 'v2-action-timings.json', {
        'schemaVersion': 'm5-1-director-v2-timings/1',
        'ok': report['ok'],
        'source': {
            'plan': 'v2/data/director/projects/' + IDENT + '/plan.json',
            'planName': plan['meta']['planName'],
            'contextRevision': plan['meta']['contextRevision'],
            'browserPage': '/tools/m5_action_review.html',
            'runtimeModule': (result.get('runtime') or {}).get('moduleVersion'),
            'gsapVersion': (result.get('runtime') or {}).get('gsapVersion'),
            'durationSource': (result.get('runtime') or {}).get('durationSource'),
            'defaultDurationUsed': False,
        },
        'taskCount': len(plan['tasks']),
        'measuredCount': len(rows),
        'failureCount': len(result.get('failures') or []),
        'actions': rows,
    })
    print('timing ok=' + str(report['ok']) + ' measured=' + str(report['measurementCount'])
          + ' failures=' + str(report['failureCount']))
    if not report['ok']:
        raise SystemExit('V2 timing probe not accepted')


if __name__ == '__main__':
    main()

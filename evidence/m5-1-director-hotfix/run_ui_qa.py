#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Browser QA for the M5.1 Director/Output UI hotfix (real server + headless Chrome)."""

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / 'tools'
sys.path.insert(0, str(TOOLS))

import m5_action_review as review  # noqa: E402

OUT = ROOT / 'evidence' / 'm5-1-director-hotfix'
PID = 'p877be90ae19'
PORT = 8311
BASE = f'http://127.0.0.1:{PORT}'


def write_json(path, payload):
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write('\n')


def wait_for_server():
    deadline = time.time() + 30
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(BASE + '/api/v2/health', timeout=2) as response:
                if response.status == 200:
                    return True
        except Exception:
            time.sleep(0.2)
    return False


def chrome_probe(page, url, wait_js, evaluate, screenshot):
    chrome = review.find_chrome()
    if not chrome:
        return {'ok': False, 'error': 'no Chrome/Chromium executable found'}
    log_path = OUT / f'{page}-browser-errors.txt'
    network_path = OUT / f'{page}-browser-network.json'
    command = [
        sys.executable, str(TOOLS / 'chrome_run.py'), url,
        '--chrome', chrome, '--wait-js', wait_js, '--eval', evaluate,
        '--screenshot', str(OUT / screenshot), '--size', '1360x1000', '--offline',
        '--log', str(log_path), '--network-log', str(network_path), '--timeout', '120',
    ]
    done = subprocess.run(command, cwd=str(ROOT), capture_output=True, text=True,
                          encoding='utf-8', errors='replace', timeout=150)
    lines = [line for line in done.stdout.splitlines() if line.strip()]
    result = None
    error = None
    if lines:
        try:
            result = json.loads(lines[-1])
            if isinstance(result, str):
                result = json.loads(result)
        except ValueError as exc:
            error = str(exc)
    page_errors = log_path.read_text(encoding='utf-8').splitlines() if log_path.is_file() else []
    external = []
    if network_path.is_file():
        try:
            external = [item for item in json.loads(network_path.read_text(encoding='utf-8'))
                        if isinstance(item, dict) and item.get('url')]
        except (OSError, ValueError):
            external = [{'invalidNetworkLog': True}]
    return {'ok': bool(done.returncode == 0 and result is not None and not page_errors and not external),
            'exitCode': done.returncode, 'stderr': done.stderr.strip()[:1000],
            'result': result, 'error': error, 'pageErrors': page_errors, 'externalRequests': external}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    evidence = json.loads((OUT / 'render-evidence.json').read_text(encoding='utf-8'))
    expected_short = evidence['fingerprint'][:12]
    expected_output = evidence['current']['path']

    server = subprocess.Popen([sys.executable, str(TOOLS / 'serve.py'), str(PORT)], cwd=str(ROOT),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    report = {'schemaVersion': 'm5-1-director-ui-qa/1', 'server': BASE, 'pid': PID}
    try:
        if not wait_for_server():
            raise RuntimeError('studio server did not become ready')
        with urllib.request.urlopen(BASE + f'/api/v2/director/project/m5_{PID}/render-status', timeout=10) as response:
            render_status = json.loads(response.read().decode('utf-8'))
        with urllib.request.urlopen(BASE + f'/v2/api/projects/{PID}/outputs', timeout=10) as response:
            outputs = json.loads(response.read().decode('utf-8'))['outputs']
        api_checks = {
            'renderStatusCurrent': render_status.get('status') == 'current',
            'renderOutputMatchesEvidence': render_status.get('output') == expected_output,
            'renderRevisionShortMatches': (render_status.get('revision') or {}).get('short') == expected_short,
            'currentOutputListed': any(item.get('renderStatus') == 'current'
                                       and item.get('path') == expected_output for item in outputs),
            'legacyLabeledStale': any(item.get('renderStatus') == 'stale-baseline'
                                      and 'Stale baseline' in item.get('label', '') for item in outputs),
            'legacyNotMarkedCurrent': not any(item.get('renderStatus') == 'current'
                                              and item.get('path', '').endswith('-director.mp4') for item in outputs),
        }
        report['api'] = {'renderStatus': render_status, 'outputs': outputs, 'checks': api_checks}

        director_eval = """JSON.stringify((() => {
          const host = document.getElementById('planSummary');
          const chips = Array.from(host.querySelectorAll('.tag'));
          const cards = Array.from(host.querySelectorAll('.preview-card'));
          const rect = host.getBoundingClientRect();
          return {
            ready: window.__m5Ready,
            planText: host.innerText,
            compileText: document.getElementById('compileInfo').innerText,
            horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth + 1,
            hostWidth: Math.round(rect.width),
            chipCount: chips.length,
            maxChipWidth: chips.length ? Math.round(Math.max(...chips.map(e => e.getBoundingClientRect().width))) : 0,
            cardCount: cards.length,
            maxCardWidth: cards.length ? Math.round(Math.max(...cards.map(e => e.getBoundingClientRect().width))) : 0,
          };
        })())"""
        report['director'] = chrome_probe(
            'director', BASE + f'/v2/director.html?pid={PID}',
            "window.__m5Ready && window.__m5Ready.page === 'director' && "
            "window.__m5Ready.renderStatus === 'current' && "
            "window.__m5Ready.planRevision && window.__m5Ready.planRevision.short",
            director_eval, 'director-hotfix.png')
        d = report['director'].get('result') or {}
        report['director']['checks'] = {
            'noHorizontalOverflow': not d.get('horizontalOverflow'),
            'chipsFitHost': d.get('maxChipWidth', 1) <= d.get('hostWidth', 0) + 1,
            'cardsMaxWidth': d.get('maxCardWidth', 999) <= 260,
            'showsRenderCurrent': 'Render · CURRENT' in d.get('planText', '')
                                  or 'RENDER · CURRENT' in d.get('planText', '').upper(),
            'showsCompileOk': 'COMPILE OK' in d.get('compileText', ''),
            'readyRenderStatusCurrent': (d.get('ready') or {}).get('renderStatus') == 'current',
            'readyRevisionMatches': ((d.get('ready') or {}).get('planRevision') or {}).get('short') == expected_short,
        }

        render_eval = """JSON.stringify((() => ({
          ready: window.__m5Ready,
          pipeline: document.getElementById('pipeline').innerText,
          result: document.getElementById('result').innerText,
          horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth + 1
        }))())"""
        report['render'] = chrome_probe(
            'render', BASE + f'/v2/render.html?pid={PID}',
            "window.__m5Ready && window.__m5Ready.page === 'render' && "
            "window.__m5Ready.projectName && window.__m5Ready.outputs > 0",
            render_eval, 'render-hotfix.png')
        r = report['render'].get('result') or {}
        report['render']['checks'] = {
            'noHorizontalOverflow': not r.get('horizontalOverflow'),
            'showsCurrentMp4Link': 'Tải MP4' in r.get('result', ''),
            'showsRenderReady': 'Render: SẴN' in r.get('pipeline', ''),
        }
    except Exception as error:
        report['error'] = str(error)[:1000]
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

    report['ok'] = bool(
        not report.get('error')
        and all(report.get('api', {}).get('checks', {}).values())
        and all(report.get('director', {}).get('checks', {}).values())
        and all(report.get('render', {}).get('checks', {}).values())
        and report.get('director', {}).get('ok')
        and report.get('render', {}).get('ok')
    )
    write_json(OUT / 'ui-qa.json', report)
    print('ui qa ok=' + str(report['ok']))
    if not report['ok']:
        print(json.dumps(report, ensure_ascii=False, indent=2)[:4000])
        raise SystemExit('UI QA not accepted')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Milestone 4 — process-scoped offline check for Director Studio and its scenes.

Runs tools/chrome_run.py --offline: external DNS is refused and every page-initiated
external request is recorded. Writes new m4-* QA files; M0–M3.1 evidence is untouched.

Run:  python tools/m4_offline_check.py [base_url]
"""
import json
import os
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
QA = ROOT / 'docs' / 'qa'
PY = ROOT / '.venv' / 'Scripts' / 'python.exe'
CHROME = os.environ.get('CHROME_BIN') or r'C:\Program Files\Google\Chrome\Application\chrome.exe'
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8301'
TIMEOUT = 120

PAGES = [
    ('v2-home', BASE + '/v2/index.html', ['--wait-js', "document.title.includes('Studio')"]),
    ('director-studio', BASE + '/v2/director.html', ['--wait-js', "document.title === 'Director Studio'"]),
    ('m4-scene-s1', BASE + '/v2/scenes/m4_m4-story_s1/index.html',
     ['--wait', 'm4-m4-story-s1']),
    ('m4-scene-s2', BASE + '/v2/scenes/m4_m4-story_s2/index.html',
     ['--wait', 'm4-m4-story-s2']),
    ('m4-scene-s3', BASE + '/v2/scenes/m4_m4-story_s3/index.html',
     ['--wait', 'm4-m4-story-s3']),
]


def check(name, url, wait_args):
    errors = QA / f'm4-offline-{name}-errors.txt'
    network = QA / f'm4-offline-{name}-network.json'
    command = [str(PY), str(ROOT / 'tools' / 'chrome_run.py'), url, '--chrome', CHROME,
               '--offline', '--network-log', str(network), '--log', str(errors),
               '--timeout', str(TIMEOUT), '--size', '1600x1000'] + wait_args
    started = time.time()
    try:
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT + 30)
        exit_code, detail = result.returncode, result.stderr.strip()[:400]
    except subprocess.TimeoutExpired as error:
        exit_code, detail = None, f'harness timeout after {TIMEOUT + 30}s: {error}'
    seconds = round(time.time() - started, 2)
    page_errors = errors.read_text(encoding='utf-8').strip() if errors.exists() else ''
    try:
        external = json.loads(network.read_text(encoding='utf-8')) if network.exists() else [{'error': 'no network log'}]
    except (ValueError, OSError):
        external = [{'error': 'invalid network log'}]
    if exit_code is None:
        status = 'PARTIAL'
    elif exit_code == 0 and not page_errors and not external:
        status = 'PASS'
    else:
        status = 'FAIL'
    return {'name': name, 'url': url, 'status': status, 'exit_code': exit_code,
            'seconds': seconds, 'wait': wait_args, 'page_errors': page_errors,
            'external_requests': external, 'detail': detail}


def main():
    QA.mkdir(parents=True, exist_ok=True)
    results = [check(*page) for page in PAGES]
    overall = 'PASS' if all(row['status'] == 'PASS' for row in results) else (
        'PARTIAL' if any(row['status'] == 'PARTIAL' for row in results) else 'FAIL')
    report = {
        'tool': 'tools/m4_offline_check.py', 'browser': CHROME, 'base': BASE,
        'dns_policy': 'MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost',
        'per_page_timeout_s': TIMEOUT, 'status': overall, 'checks': results,
        'note': 'Process-scoped DNS/proxy denial for the browser only; not a host firewall isolation.',
    }
    target = QA / 'm4-offline-results.json'
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for row in results:
        print(f"{row['status']:7s} {row['name']:20s} {row['seconds']:6.2f}s  "
              f"external={len(row['external_requests'])}  errors={len(row['page_errors'])}")
    print(f'overall: {overall} → {target.relative_to(ROOT)}')
    sys.exit(0 if overall == 'PASS' else 2)


if __name__ == '__main__':
    main()

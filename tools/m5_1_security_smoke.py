#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 5.1 browser-surface security smoke test.

Verifies that the tightened voice proxy refuses unsafe endpoints/paths and that
output deletion requires explicit confirmation and project ownership.

    python tools/m5_1_security_smoke.py --base http://127.0.0.1:8300 --pid <project-id>
"""

import argparse
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, 'docs', 'qa', 'm5-1-security-smoke.json')


def call(base, method, path, payload=None):
    data = None
    headers = {'Accept': 'application/json'}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        headers['Content-Type'] = 'application/json; charset=utf-8'
    request = urllib.request.Request(base.rstrip('/') + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.read().decode('utf-8', errors='replace')[:400]
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode('utf-8', errors='replace')[:400]
    except (urllib.error.URLError, OSError) as error:
        return 0, str(error)[:400]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='http://127.0.0.1:8300')
    parser.add_argument('--pid', default='')
    args = parser.parse_args()
    checks = []

    def check(name, ok, detail):
        checks.append({'name': name, 'pass': bool(ok), 'detail': detail})

    status, body = call(args.base, 'GET', '/v2/api/voice/tts/health')
    check('safeHealthReachable', status == 200 and '"ready"' in body, {'status': status, 'body': body[:120]})

    unsafe = [
        ('GET', '/v2/api/voice/tts/settings'),
        ('GET', '/v2/api/voice/tts/resource_catalog'),
        ('GET', '/v2/api/voice/tts/history'),
        ('GET', '/v2/api/voice/tts/library'),
        ('GET', '/v2/api/voice/tts/dict/acronyms'),
        ('GET', '/v2/api/voice/tts/voice_audio/piper/minhquang'),
        ('POST', '/v2/api/voice/tts/settings'),
        ('POST', '/v2/api/voice/tts/reset/abc123'),
        ('POST', '/v2/api/voice/tts/library/cleanup'),
        ('POST', '/v2/api/voice/tts/library/abc123/open-folder'),
        ('POST', '/v2/api/voice/tts/open_folder'),
        ('POST', '/v2/api/voice/tts/dict/words'),
        ('PATCH', '/v2/api/voice/tts/library/abc123/name'),
        ('DELETE', '/v2/api/voice/tts/history'),
        ('DELETE', '/v2/api/voice/tts/library/abc123/permanent'),
    ]
    for method, path in unsafe:
        status, body = call(args.base, method, path, {} if method in ('POST', 'PATCH') else None)
        check('blocked_' + method.lower() + '_' + path.split('/')[-1], status == 404,
              {'method': method, 'path': path, 'status': status, 'body': body[:120]})

    bad_downloads = [
        '/v2/api/voice/tts/download_file?path=../modules/voice/backend/main.py',
        '/v2/api/voice/tts/download_file?path=abc123/../../secret.txt',
        '/v2/api/voice/tts/download_file?path=abc123/unknown.bin',
        '/v2/api/voice/tts/download_file?path=/etc/passwd',
        '/v2/api/voice/tts/download_file?path=abc123/final.mp3&extra=1',
        '/v2/api/voice/tts/download_file?path=abc123%2Ffinal.mp3',
    ]
    for index, path in enumerate(bad_downloads):
        status, body = call(args.base, 'GET', path)
        check(f'blockedDownloadPath{index + 1}', status in (400, 404),
              {'path': path, 'status': status, 'body': body[:120]})

    if args.pid:
        path = '/v2/api/projects/' + args.pid + '/outputs?path=' + urllib.parse.quote(
            'v2/projects/' + args.pid + '/render/render.json', safe='')
        status, body = call(args.base, 'DELETE', path)
        check('outputDeleteRequiresConfirm', status == 400, {'status': status, 'body': body[:160]})
        foreign = '/v2/api/projects/' + args.pid + '/outputs?path=' + urllib.parse.quote(
            '../../docs/README.md', safe='') + '&confirm=1'
        status, body = call(args.base, 'DELETE', foreign)
        check('outputDeleteRejectsTraversal', status in (400, 404), {'status': status, 'body': body[:160]})

    failed = [item['name'] for item in checks if not item['pass']]
    report = {
        'status': 'PASS' if not failed else 'FAIL',
        'generatedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'baseUrl': args.base,
        'projectId': args.pid or None,
        'scope': 'browser-facing voice allowlist and output deletion guard only; no visual/user acceptance claim',
        'assertions': len(checks),
        'failed': failed,
        'checks': checks,
    }
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'status': report['status'], 'assertions': len(checks), 'failed': failed,
                      'evidence': os.path.relpath(REPORT, ROOT).replace(os.sep, '/')}, ensure_ascii=False))
    return 0 if not failed else 1


if __name__ == '__main__':
    raise SystemExit(main())

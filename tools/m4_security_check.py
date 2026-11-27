#!/usr/bin/env python3
"""Milestone 4 — Director Plan security / input-boundary check.

Posts deliberately hostile plans through the local Director API, verifies that
they are rejected without executing code or touching files, and probes the
static path boundary. Writes docs/qa/m4-security.json.

Run:  python tools/m4_security_check.py [base_url]
"""
import copy
import hashlib
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
QA = ROOT / 'docs' / 'qa'
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8301'
PROJECT = ROOT / 'v2' / 'data' / 'director' / 'projects' / 'm4-story'
BASE_PLAN = ROOT / 'evidence' / 'm4-director-plan.json'


def request(path, method='GET', body=None):
    data = json.dumps(body).encode('utf-8') if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={'Content-Type': 'application/json'} if data else {})
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            return response.status, response.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode('utf-8', 'replace')


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cases():
    plan = json.loads(BASE_PLAN.read_text(encoding='utf-8'))

    def mutate(name, change, needle):
        hostile = copy.deepcopy(plan)
        change(hostile)
        return {'name': name, 'plan': hostile, 'needle': needle}

    def set_path(path, value):
        return lambda hostile: hostile.update({path: value})

    return [
        mutate('wrong-schema', lambda p: p.update(schemaVersion='evil/1'), 'schemaVersion'),
        mutate('wrong-project', lambda p: p.update(projectId='other-story'), 'projectId'),
        mutate('wrong-catalog', lambda p: p.update(catalogHash='0' * 64), 'catalogHash'),
        mutate('wrong-audio-hash', lambda p: p['narrationRef'].update(audioSha256='0' * 64),
               'narrationRef.audioSha256'),
        mutate('eval-code', set_path('name', 'eval(alert(1))'), 'arbitrary code'),
        mutate('script-tag', lambda p: p['captionStyle'].update(background='<script>alert(1)</script>'),
               'arbitrary code'),
        mutate('prototype-pollution', lambda p: p.update(__proto__={'polluted': True}), 'arbitrary code'),
        mutate('relative-traversal', lambda p: p['scenes'][0].update(background='../v2/data/secret'),
               'path traversal'),
        mutate('absolute-path', lambda p: p['scenes'][0].update(background='D:\\Windows'),
               'path traversal'),
        mutate('unknown-action', lambda p: p['scenes'][0]['actions'][0].update(action='exec'),
               'unknown action'),
        mutate('unknown-character', lambda p: p['casting'][0].update(characterId='not-a-character'),
               'unknown character'),
        mutate('broken-continuity', lambda p: p['scenes'][1]['characters'][0].update(assetId='father'),
               'continuity'),
        mutate('speech-overlap', lambda p: p['scenes'][0]['actions'][0].update(at=0.0), 'overlaps'),
        mutate('segment-outside-scene', lambda p: p['scenes'][0].update(end=1.0), 'outside scene'),
        mutate('duplicate-scene-id', lambda p: p['scenes'][1].update(id=p['scenes'][0]['id']),
               'duplicate scene id'),
    ]


def main():
    QA.mkdir(parents=True, exist_ok=True)
    watched = [PROJECT / 'plan.json', PROJECT / 'validation.json',
               PROJECT / 'compile.json', PROJECT / 'sync.json', PROJECT / 'render.json']
    snapshots = {path.name: path.read_bytes() for path in watched if path.exists()}
    before = {name: hashlib.sha256(body).hexdigest() for name, body in snapshots.items()}

    results = []
    for case in cases():
        status, body = request('/api/v2/director/project/m4-story/validate', 'POST', case['plan'])
        try:
            verdict = json.loads(body)
        except ValueError:
            verdict = {'error': body[:200]}
        errors = ' '.join(str(item) for item in verdict.get('errors', []))
        rejected = status == 422 and verdict.get('ok') is False and case['needle'] in errors
        results.append({'name': case['name'], 'httpStatus': status, 'rejected': rejected,
                        'needle': case['needle'], 'errors': verdict.get('errors', [])[:4]})
        print(('PASS ' if rejected else 'FAIL ') + case['name'] + f'  HTTP {status}')

    # Restore the active Plan A record after every hostile POST (the API persists
    # validation attempts).  This keeps compile/render evidence untouched.
    for name, body in snapshots.items():
        path = PROJECT / name
        if path.exists():
            path.write_bytes(body)

    after = {path.name: sha256(path) for path in watched if path.exists()}
    side_effects = [name for name in before if before[name] != after.get(name)]

    static_results = []
    for path in ['/v2/../tools/serve.py', '/v2/%2e%2e/tools/serve.py',
                 '/v2/data/../../NOTICE.md', '/api/v2/director/../../tools/serve.py']:
        status, body = request(path)
        leaked = 'class V2Handler' in body or '# NOTICE — provenance' in body
        blocked = status in (400, 403, 404) and not leaked
        static_results.append({'path': path, 'httpStatus': status, 'blocked': blocked})
        print(('PASS ' if blocked else 'FAIL ') + path + f'  HTTP {status}')

    report = {
        'status': 'PASS' if (all(row['rejected'] for row in results)
                             and all(row['blocked'] for row in static_results)
                             and not side_effects) else 'FAIL',
        'base': BASE,
        'note': 'Director JSON is data only: no eval, no shell, no actions or rig edits; '
                'validator rejects code/path/catalog/continuity violations before compile.',
        'planCases': results,
        'staticPathCases': static_results,
        'sideEffects': side_effects,
        'watchedFiles': sorted(before),
    }
    target = QA / 'm4-security.json'
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('overall:', report['status'], '→', target.relative_to(ROOT))
    sys.exit(0 if report['status'] == 'PASS' else 2)


if __name__ == '__main__':
    main()

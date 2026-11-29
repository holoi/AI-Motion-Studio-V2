#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build and validate one QA Director Plan against the exported M5.5 context."""

import json
import os
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PID = os.environ.get('M55_QA_PID', 'p6fd18ed3191')
IDENT = 'm5_' + PID
CONTEXT = os.path.join(ROOT, 'v2', 'data', 'director', 'projects', IDENT, 'context.json')
BASE = 'http://127.0.0.1:8300'


def post(path, payload, timeout=120):
    body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    request = urllib.request.Request(BASE + path, data=body, method='POST',
                                     headers={'Content-Type': 'application/json; charset=utf-8'})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read().decode('utf-8', 'replace') or '{}')


def main():
    with open(CONTEXT, encoding='utf-8') as handle:
        result = json.load(handle)
    ctx = result.get('context') or result
    project = ctx['project']
    narration = ctx['narration']
    duration = float(narration['duration'])
    segments = narration['segments']
    background = (ctx.get('backgrounds') or [{}])[0].get('id')
    if not background:
        print('no background in context')
        return 1
    plan = {
        'schemaVersion': 'm4-director/1', 'projectId': project['id'],
        'contextRevision': ctx.get('contextRevision'), 'catalogHash': project['catalogHash'],
        'narrationRef': {'audioSha256': narration.get('audioSha256'), 'duration': duration},
        'totalDuration': duration, 'orientation': project['orientation'],
        'resolution': project['resolution'], 'fps': project['fps'],
        'casting': [
            {'instance': 'a', 'characterId': 'default', 'snapshotRef': None},
            {'instance': 'b', 'characterId': 'vet', 'snapshotRef': None},
        ],
        'scenes': [{
            'id': 'm55_qa_scene', 'start': 0, 'end': duration,
            'background': background,
            'characters': [
                {'instance': 'a', 'assetId': 'default', 'x': 150, 'height': 260, 'snapshotRef': None},
                {'instance': 'b', 'assetId': 'vet', 'x': 640, 'height': 260, 'snapshotRef': None},
            ],
            'dialogueSegments': [{
                'segmentId': seg['id'],
                'character': 'a' if (seg.get('speakerId') or 'narrator') in ('narrator', 'nhan_vat_a') else 'b',
                'talking': bool(seg.get('speakerId') and seg.get('characterId')),
            } for seg in segments],
            'actions': [], 'expressions': [], 'props': [], 'cameraTracks': [], 'transitions': [],
        }],
    }
    status, verdict = post('/api/v2/director/project/%s/validate' % IDENT, plan, 120)
    print('VALIDATE_STATUS=' + str(status))
    print(json.dumps(verdict, ensure_ascii=False, indent=2)[:4000])
    evidence = os.path.join(ROOT, 'docs', 'qa', 'm5-55-director-plan-validate.json')
    with open(evidence, 'w', encoding='utf-8') as handle:
        json.dump({'projectId': PID, 'directorId': IDENT, 'httpStatus': status,
                   'verdict': verdict, 'plan': plan}, handle, ensure_ascii=False, indent=2)
    return 0 if status == 200 and verdict.get('ok') else 1


if __name__ == '__main__':
    sys.exit(main())

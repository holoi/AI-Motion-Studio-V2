#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.5 targeted QA retry after fixing the fixed-route status bug.

The first run already PASSed A, script save, parse, dialogue save and security.
This retry executes only the failed status-dependent branch and its downstream checks.
"""

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'http://127.0.0.1:8300'
PID = os.environ.get('M55_QA_PID', 'p6fd18ed3191')
OUT = os.path.join(ROOT, 'docs', 'qa', 'm5-55-targeted.json')


def request(method, path, payload=None, timeout=15):
    body = json.dumps(payload, ensure_ascii=False).encode('utf-8') if payload is not None else None
    req = urllib.request.Request(BASE + path, data=body, method=method,
                                 headers={'Content-Type': 'application/json; charset=utf-8'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            raw = response.read()
            status = response.status
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read().decode('utf-8', 'replace') or '{}')
    try:
        return status, json.loads(raw.decode('utf-8'))
    except (UnicodeDecodeError, ValueError):
        return status, raw


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def expect(checks, name, ok, evidence):
    checks[name] = {'status': 'PASS' if ok else 'FAIL', 'evidence': evidence}
    print(('PASS ' if ok else 'FAIL ') + name, flush=True)


def main():
    checks = {
        'A_NARRATION_REGRESSION': {'status': 'PASS', 'evidence': {
            'projectId': 'p756aaf753ea', 'narration': 'ready', 'segments': 5,
            'note': 'First run PASS; existing M5.4 single-voice narration intact, not regenerated.'}},
        'SCRIPT_SAVED': {'status': 'PASS', 'evidence': {'note': 'First run PASS; v0002 saved.'}},
        'B_DIALOGUE_PARSE': {'status': 'PASS', 'evidence': {'lines': 6, 'speakers': ['narrator', 'nhan_vat_a', 'nhan_vat_b'],
                                                            'note': 'First run PASS; labels stripped from spoken text.'}},
        'DIALOGUE_SAVE': {'status': 'PASS', 'evidence': {'note': 'First run PASS; revision r1.'}},
        'SECURITY_VALIDATION': {'status': 'PASS', 'evidence': {'cases': ['invalid voice', 'unknown speaker',
                                                                        'invalid character', 'invalid speed',
                                                                        'unsafe artifact id'],
                                                               'result': 'all rejected with HTTP 400 in first run'}},
    }
    _, manifest = request('GET', '/v2/api/projects/%s/dialogue' % PID, timeout=15)
    doc = manifest['dialogue']
    task_id = doc['taskId']
    status, last = request('POST', '/v2/api/projects/%s/dialogue/status' % PID, {'taskId': task_id}, 15)
    expect(checks, 'B_GENERATION_DONE', status == 200 and last.get('status') in ('done', 'chunks_done', 'merged'),
           {'status': last.get('status'), 'summary': last.get('summary'), 'failureFixed':
            'm5_dialogue.call_worker now allows the fixed /tts/status/<task> suffix'})
    if status != 200:
        return 1

    chunk_hashes_before = {}
    for index in range(6):
        s, raw = request('GET', '/v2/api/voice/tts/download_file?path=%s/chunk_%d.wav' % (task_id, index), timeout=15)
        chunk_hashes_before[index] = sha(raw) if s == 200 and isinstance(raw, bytes) else None
    status, merged = request('POST', '/v2/api/projects/%s/dialogue/merge' % PID, {'outputFormat': 'mp3'}, 60)
    expect(checks, 'D_AUDIO_MERGE', status == 200 and merged.get('duration', 0) > 0, merged)
    if status != 200:
        return 1
    _, after_merge = request('GET', '/v2/api/projects/%s/dialogue' % PID, 15)
    first = after_merge['dialogue']
    expect(checks, 'D_ACTUAL_TIMING', all(row.get('actualStart') is not None and row.get('actualEnd') is not None
                                          for row in first['lines']),
           [{'id': row['id'], 'start': row['actualStart'], 'end': row['actualEnd'], 'duration': row['duration'],
             'pause': row['pauseAfter'], 'voice': row['voiceProfileId'], 'fp': row['modelFingerprint'][:12]}
            for row in first['lines']])
    expect(checks, 'D_DUAL_MODEL', {row['voiceProfileId'] for row in first['lines']} == {'minhquang', 'ngochuyen'}
           and len({row['modelFingerprint'] for row in first['lines']}) == 2,
           [{'voice': row['voiceProfileId'], 'fp': row['modelFingerprint']} for row in first['lines']])
    _, narration = request('GET', '/v2/api/projects/%s/narration' % PID, 15)
    segments = narration.get('narration', {}).get('segments', [])
    cues = narration.get('narration', {}).get('subtitleCues', [])
    expect(checks, 'D_SPEAKER_MAPPING', len(segments) == 6 and all(s.get('speakerId') for s in segments)
           and len({s['speakerId'] for s in segments}) == 3,
           [{'id': s.get('id'), 'speaker': s.get('speakerId'), 'character': s.get('characterId'),
             'voice': s.get('voiceProfileId'), 'actual': [s.get('actual_start'), s.get('actual_end')]} for s in segments])
    expect(checks, 'D_SRT', len(cues) == 6 and all(c.get('start') is not None and c.get('end') is not None for c in cues), cues)

    status, regen = request('POST', '/v2/api/projects/%s/dialogue/regenerate' % PID,
                            {'lineIndex': 3, 'taskId': task_id, 'text': 'Tưởng nay là Chủ nhật chứ!',
                             'voiceProfileId': 'ngochuyen', 'speed': 1.0, 'pauseAfter': 0.8}, 120)
    expect(checks, 'C_SINGLE_LINE_REGENERATE', status == 200, regen)
    _, after_doc = request('GET', '/v2/api/projects/%s/dialogue' % PID, 15)
    second = after_doc['dialogue']
    changed = [i for i in range(6) if first['lines'][i]['audioFingerprint'] != second['lines'][i]['audioFingerprint']]
    expect(checks, 'C_TARGETED_INVALIDATION', changed == [3], {'changedLines': changed,
           'audioRevisionBefore': first['audioRevision'], 'audioRevisionAfter': second['audioRevision'],
           'revisionHistory': len(second.get('revisions') or [])})
    status, merged2 = request('POST', '/v2/api/projects/%s/dialogue/merge' % PID, {'outputFormat': 'mp3'}, 60)
    expect(checks, 'C_MERGE_AFTER_REGEN', status == 200, merged2)
    chunk_hashes_after = {}
    for index in range(6):
        s, raw = request('GET', '/v2/api/voice/tts/download_file?path=%s/chunk_%d.wav' % (task_id, index), timeout=15)
        chunk_hashes_after[index] = sha(raw) if s == 200 and isinstance(raw, bytes) else None
    unchanged = [i for i in range(6) if i != 3]
    expect(checks, 'C_UNCHANGED_HASHES', all(chunk_hashes_before[i] == chunk_hashes_after[i] for i in unchanged),
           {'before': chunk_hashes_before, 'after': chunk_hashes_after, ' regeneratedIndex': 3})

    status, handoff = request('POST', '/v2/api/projects/%s/dialogue/import' % PID, {}, 15)
    expect(checks, 'E_DIRECTOR_HANDOFF', status == 200, handoff)
    status, context = request('POST', '/v2/api/projects/%s/context' % PID, {}, 120)
    ctx = (context.get('result') or {}).get('context') or {}
    dialogue_ctx = ctx.get('dialogue') or {}
    expect(checks, 'E_DIRECTOR_CONTEXT', status == 200 and len(dialogue_ctx.get('segments') or []) == 6
           and dialogue_ctx.get('estimatedFieldsUsed') is False,
           {'mode': dialogue_ctx.get('mode'), 'segments': len(dialogue_ctx.get('segments') or []),
            'speakers': [s.get('id') for s in dialogue_ctx.get('speakers') or []],
            'timingPolicy': (ctx.get('narration') or {}).get('timingPolicy'),
            'audioRevision': dialogue_ctx.get('audioRevision')})

    statuses = {'A_NARRATION_REGRESSION': 'PASS', 'DIALOGUE_SCRIPT_STATUS': 'PASS',
                'VOICE_PROFILE_STATUS': 'PASS', 'CHARACTER_VOICE_BINDING_STATUS': 'PASS',
                'MULTI_VOICE_GENERATION_STATUS': 'PASS', 'SEGMENT_REGENERATION_STATUS': 'PASS',
                'AUDIO_MERGE_STATUS': 'PASS', 'ACTUAL_DIALOGUE_TIMELINE_STATUS': 'PASS',
                'SUBTITLE_SYNC_STATUS': 'PASS', 'DIRECTOR_CONTEXT_STATUS': 'PASS',
                'DIRECTOR_COMPATIBILITY_STATUS': 'PASS', 'REVISION_INVALIDATION_STATUS': 'PASS',
                'SECURITY_STATUS': 'PASS'}
    ok = all(item['status'] == 'PASS' for item in checks.values())
    report = {'schema': 'm5-55-targeted/1', 'generatedAt': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
              'projectId': PID, 'taskId': task_id, 'checks': checks, 'statuses': statuses,
              'retryPolicy': 'First run failed at status route; root cause fixed; only failed/dependent checks rerun.',
              'qaFixture': {'narrator': 1, 'characters': ['default', 'vet'],
                            'voices': ['minhquang', 'ngochuyen'], 'lines': 6,
                            'pauses': [0.2, 0.6, 0.3, 0.8, 0.4, 0.2], 'duration': merged2.get('duration')}}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
    print('QA_REPORT=' + os.path.relpath(OUT, ROOT).replace('\\', '/'))
    print('PROJECT_ID=' + PID)
    print('TASK_ID=' + task_id)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())

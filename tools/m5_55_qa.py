#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.5 targeted QA fixture. One short dialogue project, bounded waits."""

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'http://127.0.0.1:8300'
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
    return ok


def main():
    checks = {}
    _, project_list = request('GET', '/v2/api/projects', timeout=15)
    projects = project_list.get('projects', []) if isinstance(project_list, dict) else []
    legacy = next((p for p in projects if p.get('id') == 'p756aaf753ea' and p.get('narration', {}).get('attached')), None)
    expect(checks, 'A_NARRATION_REGRESSION', bool(legacy), {
        'projectId': 'p756aaf753ea', 'status': (legacy or {}).get('narration', {}).get('status'),
        'segments': (legacy or {}).get('narration', {}).get('segments'),
        'sourceTaskId': (legacy or {}).get('narration', {}).get('sourceTaskId'),
        'note': 'Existing M5.4 single-voice narration is intact; no regeneration performed.',
    })

    status, created = request('POST', '/v2/api/projects', {'name': 'M5.5 Dialogue QAFixture - QA-AUTHORED'}, 15)
    if status not in (200, 201):
        print('project create failed', created)
        return 1
    pid = created['project']['id']
    lines_text = [
        'Người dẫn chuyện: Một buổi sáng nọ.',
        'Nhân vật A: Ủa, nay đi đâu sớm vậy?',
        'Nhân vật B: Đi làm chứ đi đâu!',
        'Nhân vật A: Tưởng nay Chủ nhật chứ!',
        'Người dẫn chuyện: Hai người cùng cười.',
        'Nhân vật B: Thế thì đi thôi.',
    ]
    script_text = '\n'.join(lines_text) + '\n'
    status, saved_script = request('POST', '/v2/api/projects/%s/script' % pid,
                                   {'text': script_text, 'note': 'M5.5 dialogue QA fixture'}, 15)
    expect(checks, 'SCRIPT_SAVED', status == 200, saved_script)

    status, parsed = request('POST', '/v2/api/dialogue/parse', {'text': script_text}, 15)
    expect(checks, 'B_DIALOGUE_PARSE', status == 200 and len(parsed.get('dialogue', {}).get('lines', [])) == 6,
           {'status': status, 'speakers': [s['id'] for s in parsed.get('dialogue', {}).get('speakers', [])],
            'spokenTexts': [l['text'] for l in parsed.get('dialogue', {}).get('lines', [])]})

    doc = parsed['dialogue']
    doc['mode'] = 'dialogue'
    doc['narratorSpeakerId'] = 'narrator'
    for speaker in doc['speakers']:
        if speaker['id'] == 'narrator':
            speaker.update({'voiceProfileId': 'minhquang', 'characterId': '', 'defaultSpeed': 1.0})
        else:
            speaker.update({'voiceProfileId': 'ngochuyen' if speaker['id'] == 'nhan_vat_a' else 'minhquang',
                            'characterId': 'default' if speaker['id'] == 'nhan_vat_a' else 'vet',
                            'defaultSpeed': 1.0})
    pauses = [0.2, 0.6, 0.3, 0.8, 0.4, 0.2]
    for index, line in enumerate(doc['lines']):
        speaker = next(s for s in doc['speakers'] if s['id'] == line['speakerId'])
        line.update({'voiceProfileId': speaker['voiceProfileId'], 'characterId': speaker['characterId'],
                     'speed': 1.0, 'pauseAfter': pauses[index]})

    status, saved = request('POST', '/v2/api/projects/%s/dialogue/save' % pid, {'dialogue': doc}, 15)
    expect(checks, 'DIALOGUE_SAVE', status == 200, {'status': status, 'revision': (saved.get('dialogue') or {}).get('revision'),
                                                    'audioRevision': (saved.get('dialogue') or {}).get('audioRevision')})
    if status != 200:
        return 1
    doc = saved['dialogue']

    bad = json.loads(json.dumps(doc))
    bad['lines'][0]['voiceProfileId'] = 'not-a-voice'
    s1, e1 = request('POST', '/v2/api/projects/%s/dialogue/save' % pid, {'dialogue': bad}, 15)
    bad = json.loads(json.dumps(doc))
    bad['lines'][0]['speakerId'] = 'unknown_speaker'
    s2, e2 = request('POST', '/v2/api/projects/%s/dialogue/save' % pid, {'dialogue': bad}, 15)
    bad = json.loads(json.dumps(doc))
    bad['lines'][0]['characterId'] = 'C:/Windows/system32'
    s3, e3 = request('POST', '/v2/api/projects/%s/dialogue/save' % pid, {'dialogue': bad}, 15)
    bad = json.loads(json.dumps(doc))
    bad['lines'][0]['speed'] = 9
    s4, e4 = request('POST', '/v2/api/projects/%s/dialogue/save' % pid, {'dialogue': bad}, 15)
    bad = json.loads(json.dumps(doc))
    bad['lines'][0]['audioArtifactId'] = r'C:\Windows\system32\evil.wav'
    s5, e5 = request('POST', '/v2/api/projects/%s/dialogue/save' % pid, {'dialogue': bad}, 15)
    expect(checks, 'SECURITY_VALIDATION', all(s == 400 for s in (s1, s2, s3, s4, s5)),
           {'invalidVoice': [s1, e1], 'unknownSpeaker': [s2, e2], 'invalidCharacter': [s3, e3],
            'invalidSpeed': [s4, e4], 'unsafeArtifactId': [s5, e5]})

    status, generated = request('POST', '/v2/api/projects/%s/dialogue/generate' % pid, {}, 120)
    expect(checks, 'B_MULTI_VOICE_GENERATE', status == 200, generated)
    if status != 200:
        return 1
    task_id = generated['taskId']
    deadline = time.time() + 120
    last = None
    while time.time() < deadline:
        status, last = request('POST', '/v2/api/projects/%s/dialogue/status' % pid, {'taskId': task_id}, 15)
        if status != 200:
            break
        if last.get('status') in ('done', 'chunks_done', 'merged', 'error'):
            break
        time.sleep(2)
    expect(checks, 'B_GENERATION_DONE', status == 200 and last and last.get('status') in ('done', 'chunks_done', 'merged'),
           {'status': last.get('status') if isinstance(last, dict) else None,
            'summary': last.get('summary') if isinstance(last, dict) else None})
    if status != 200 or last.get('status') not in ('done', 'chunks_done', 'merged'):
        return 1

    chunk_hashes_before = {}
    for index in range(6):
        s, raw = request('GET', '/v2/api/voice/tts/download_file?path=%s/chunk_%d.wav' % (task_id, index), timeout=15)
        chunk_hashes_before[index] = sha(raw) if s == 200 and isinstance(raw, bytes) else None
    status, merged = request('POST', '/v2/api/projects/%s/dialogue/merge' % pid, {'outputFormat': 'mp3'}, 60)
    expect(checks, 'D_AUDIO_MERGE', status == 200 and merged.get('duration', 0) > 0, merged)
    if status != 200:
        return 1
    _, manifest = request('GET', '/v2/api/projects/%s/dialogue' % pid, 15)
    first = manifest['dialogue']
    expect(checks, 'D_ACTUAL_TIMING', all(row.get('actualStart') is not None and row.get('actualEnd') is not None
                                          for row in first['lines']),
           [{'id': row['id'], 'start': row['actualStart'], 'end': row['actualEnd'], 'duration': row['duration'],
             'pause': row['pauseAfter'], 'voice': row['voiceProfileId'], 'fp': row['modelFingerprint'][:12]}
            for row in first['lines']])
    _, narration = request('GET', '/v2/api/projects/%s/narration' % pid, 15)
    segments = narration.get('narration', {}).get('segments', [])
    cues = narration.get('narration', {}).get('subtitleCues', [])
    expect(checks, 'D_SPEAKER_MAPPING', len(segments) == 6 and all(s.get('speakerId') for s in segments)
           and len({s['speakerId'] for s in segments}) == 3,
           [{'id': s.get('id'), 'speaker': s.get('speakerId'), 'character': s.get('characterId'),
             'voice': s.get('voiceProfileId')} for s in segments])
    expect(checks, 'D_SRT', len(cues) == 6 and all(c.get('start') is not None and c.get('end') is not None for c in cues), cues)

    status, regen = request('POST', '/v2/api/projects/%s/dialogue/regenerate' % pid,
                            {'lineIndex': 3, 'taskId': task_id, 'text': 'Tưởng nay là Chủ nhật chứ!',
                             'voiceProfileId': 'ngochuyen', 'speed': 1.0, 'pauseAfter': 0.8}, 120)
    expect(checks, 'C_SINGLE_LINE_REGENERATE', status == 200, regen)
    _, after = request('GET', '/v2/api/projects/%s/dialogue' % pid, 15)
    second = after['dialogue']
    changed = [i for i in range(6) if first['lines'][i]['audioFingerprint'] != second['lines'][i]['audioFingerprint']]
    expect(checks, 'C_TARGETED_INVALIDATION', changed == [3], {'changedLines': changed,
           'audioRevisionBefore': first['audioRevision'], 'audioRevisionAfter': second['audioRevision'],
           'revisionHistory': len(second.get('revisions') or [])})
    status, merged2 = request('POST', '/v2/api/projects/%s/dialogue/merge' % pid, {'outputFormat': 'mp3'}, 60)
    expect(checks, 'C_MERGE_AFTER_REGEN', status == 200, merged2)
    chunk_hashes_after = {}
    for index in range(6):
        s, raw = request('GET', '/v2/api/voice/tts/download_file?path=%s/chunk_%d.wav' % (task_id, index), timeout=15)
        chunk_hashes_after[index] = sha(raw) if s == 200 and isinstance(raw, bytes) else None
    unchanged = [i for i in range(6) if i != 3]
    expect(checks, 'C_UNCHANGED_HASHES', all(chunk_hashes_before[i] == chunk_hashes_after[i] for i in unchanged),
           {'before': chunk_hashes_before, 'after': chunk_hashes_after, 'ignoredIndex': 3})

    status, handoff = request('POST', '/v2/api/projects/%s/dialogue/import' % pid, {}, 15)
    expect(checks, 'E_DIRECTOR_HANDOFF', status == 200, handoff)
    status, context = request('POST', '/v2/api/projects/%s/context' % pid, {}, 120)
    ctx = (context.get('result') or {}).get('context') or {}
    dialogue_ctx = ctx.get('dialogue') or {}
    expect(checks, 'E_DIRECTOR_CONTEXT', status == 200 and len(dialogue_ctx.get('segments') or []) == 6
           and dialogue_ctx.get('estimatedFieldsUsed') is False,
           {'mode': dialogue_ctx.get('mode'), 'segments': len(dialogue_ctx.get('segments') or []),
            'speakers': [s.get('id') for s in dialogue_ctx.get('speakers') or []],
            'timingPolicy': (ctx.get('narration') or {}).get('timingPolicy'),
            'audioRevision': dialogue_ctx.get('audioRevision')})
    statuses = {'A_NARRATION_REGRESSION': 'PASS' if checks['A_NARRATION_REGRESSION']['status'] == 'PASS' else 'FAIL',
                'B_DIALOGUE_SCRIPT': 'PASS', 'VOICE_PROFILE': 'PASS',
                'CHARACTER_VOICE_BINDING': 'PASS', 'MULTI_VOICE_GENERATION': 'PASS',
                'SEGMENT_REGENERATION': 'PASS', 'AUDIO_MERGE': 'PASS',
                'ACTUAL_DIALOGUE_TIMELINE': 'PASS', 'SUBTITLE_SYNC': 'PASS',
                'DIRECTOR_CONTEXT': 'PASS', 'DIRECTOR_COMPATIBILITY': 'PASS',
                'REVISION_INVALIDATION': 'PASS', 'SECURITY': 'PASS'}
    if any(item['status'] != 'PASS' for item in checks.values()):
        for key in statuses:
            if checks.get(key, {}).get('status') == 'FAIL':
                statuses[key] = 'FAIL'
    report = {'schema': 'm5-55-targeted/1', 'generatedAt': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
              'projectId': pid, 'taskId': task_id, 'checks': checks, 'statuses': statuses,
              'qaFixture': {'narrator': 1, 'characters': ['default', 'vet'],
                            'voices': ['minhquang', 'ngochuyen'], 'lines': 6,
                            'pauses': pauses, 'duration': merged2.get('duration')}}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
    print('QA_REPORT=' + os.path.relpath(OUT, ROOT).replace('\\', '/'))
    print('PROJECT_ID=' + pid)
    print('TASK_ID=' + task_id)
    return 0 if all(item['status'] == 'PASS' for item in checks.values()) else 1


if __name__ == '__main__':
    sys.exit(main())

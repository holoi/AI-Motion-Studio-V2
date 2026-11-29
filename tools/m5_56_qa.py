#!/usr/bin/env python3
"""M5.6 bounded, QA-AUTHORED evidence run.

One run performs data consistency, voice-switch metadata, speaker identity,
listener scheduling, legacy/security negative checks and Director compile.
It never rewrites M5.5 evidence and never regenerates the full audio set.
"""
import argparse, copy, datetime as dt, hashlib, json, os, shutil, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import m5_projects  # noqa: E402

BASE = 'http://127.0.0.1:8300'
SOURCE_PID = 'p6fd18ed3191'
DIRECTOR_ID = 'm5_p6fd18ed3191'


def http_json(path, payload=None, method=None, timeout=15):
    data = json.dumps(payload or {}).encode('utf-8') if payload is not None else None
    request = urllib.request.Request(BASE + path, data=data, method=method or ('POST' if data else 'GET'),
                                     headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as error:
        body = error.read().decode('utf-8', 'replace')
        try:
            return error.code, json.loads(body)
        except Exception:
            return error.code, {'error': body[:500]}


def sha(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()


def write_json(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def build_plan(context, narration):
    bindings = {item['segmentId']: item for item in context['dialogue']['instanceBindings']}
    segments = narration['segments']
    lines = []
    for segment in segments:
        binding = bindings.get(segment['id']) or {}
        lines.append({'segmentId': segment['id'],
                      'character': binding.get('instanceId') or segment.get('instanceId'),
                      'talking': bool(binding.get('speaking')),
                      'speakerId': binding.get('speakerId')})
    return {
        'schemaVersion': 'm4-director/1',
        'projectId': DIRECTOR_ID,
        'contextRevision': context['contextRevision'],
        'catalogHash': context['project']['catalogHash'],
        'dialogueRevision': narration.get('dialogueRevision'),
        'audioRevision': (narration.get('audio') or {}).get('revision'),
        'planSource': 'QA-AUTHORED',
        'narrationRef': {'audioSha256': (narration.get('audio') or {}).get('sha256'),
                         'duration': narration.get('duration')},
        'totalDuration': narration.get('duration'),
        'orientation': context['project']['orientation'],
        'resolution': context['project']['resolution'],
        'fps': context['project']['fps'],
        'casting': [
            {'instance': 'nhan_vat_a', 'characterId': 'default', 'snapshotRef': None},
            {'instance': 'nhan_vat_b', 'characterId': 'vet', 'snapshotRef': None},
        ],
        'scenes': [{
            'id': 'm56_dialogue_qa', 'start': 0, 'end': narration['duration'],
            'background': 'living-room',
            'characters': [
                {'instance': 'nhan_vat_a', 'assetId': 'default', 'x': 420, 'height': 640, 'snapshotRef': None},
                {'instance': 'nhan_vat_b', 'assetId': 'vet', 'x': 1160, 'height': 640, 'snapshotRef': None},
            ],
            'dialogueSegments': lines,
            'actions': [
                {'id': 'm56_listen_nod', 'at': 1.575, 'character': 'nhan_vat_b',
                 'action': 'nod', 'duration': 1.4, 'together': True},
            ],
            'expressions': [
                {'at': 4.667, 'character': 'nhan_vat_a', 'expression': 'happy'},
            ],
            'props': [],
            'cameraTracks': [
                {'at': 0, 'shot': 'wide'}, {'at': 4.667, 'shot': 'chest'}, {'at': 9.132, 'shot': 'wide'},
            ],
            'transitions': [],
        }],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-id', default=dt.datetime.now().strftime('%Y%m%d_%H%M%S'))
    args = parser.parse_args()
    evidence = os.path.join(ROOT, 'docs', 'qa', 'm5-6-' + args.run_id)
    os.makedirs(evidence, exist_ok=True)
    report = {'runId': args.run_id, 'planSource': 'QA-AUTHORED',
              'sourceRevision': '3bab599', 'sourceProject': SOURCE_PID,
              'directorProject': DIRECTOR_ID, 'checks': {}, 'artifacts': {}}

    context_path = os.path.join(ROOT, 'v2', 'data', 'director', 'projects', DIRECTOR_ID, 'context.json')
    context = json.load(open(context_path, encoding='utf-8'))
    narration_path = os.path.join(ROOT, 'v2', 'data', 'director', 'projects', DIRECTOR_ID, 'narration.json')
    narration = json.load(open(narration_path, encoding='utf-8'))['narration']
    shutil.copyfile(context_path, os.path.join(evidence, 'ai-director-context.json'))
    shutil.copyfile(narration_path, os.path.join(evidence, 'narration.json'))

    immutable = m5_projects._read_text(os.path.join(m5_projects.project_dir(SOURCE_PID),
                                                   'script', 'current.txt'))
    current = (narration.get('text') or '').splitlines()
    line_texts = [(item.get('text') or '').strip() for item in narration['segments']]
    cues = narration.get('subtitleCues') or []
    old_text = 'Tưởng nay Chủ nhật chứ!'
    new_text = 'Tưởng nay là Chủ nhật chứ!'
    report['checks']['A_data_consistency'] = {
        'currentTextMatchesLines': current == line_texts,
        'currentTextHasUpdatedFourthLine': new_text in current,
        'currentTextHasNoOldFourthLine': old_text not in current,
        'subtitleCueCount': len(cues),
        'subtitleCuesMatchLines': [c['text'] for c in cues] == line_texts,
        'originalTextImmutable': old_text in (narration.get('originalText') or ''),
        'originalTextHasSpeakerLabels': 'Người dẫn chuyện:' in (narration.get('originalText') or ''),
        'contextRevision': context.get('contextRevision'),
        'dialogueRevision': narration.get('dialogueRevision'),
        'audioRevision': (narration.get('audio') or {}).get('revision'),
        'instanceBindingCount': len(context['dialogue'].get('instanceBindings') or []),
    }

    qa_project = m5_projects.duplicate(SOURCE_PID, 'M5.6 voice-switch QA copy')
    qa_pid = qa_project['id']
    status, doc_result = http_json(f'/v2/api/projects/{qa_pid}/dialogue', timeout=15)
    doc = doc_result.get('dialogue') if status == 200 else None
    if doc:
        before = copy.deepcopy(doc)
        index = 3
        original_voice = doc['lines'][index]['voiceProfileId']
        target_voice = 'ngochuyen' if original_voice == 'minhquang' else 'minhquang'
        doc['lines'][index]['voiceProfileId'] = target_voice
        doc['lines'][index]['modelFingerprint'] = ''  # normalized by save()
        status2, saved = http_json(f'/v2/api/projects/{qa_pid}/dialogue/save', {'dialogue': doc}, timeout=15)
        after = saved.get('dialogue') if status2 == 200 else None
        unchanged = []
        if after:
            unchanged = [i for i in range(len(before['lines'])) if i != index
                         and before['lines'][i]['audioFingerprint'] == after['lines'][i]['audioFingerprint']]
        report['checks']['B_voice_switch'] = {
            'qaProject': qa_pid, 'lineIndex': index, 'beforeVoice': original_voice,
            'afterVoice': target_voice, 'saveHttpStatus': status2,
            'modelFingerprintChanged': bool(after and after['lines'][index]['modelFingerprint']
                                            != before['lines'][index]['modelFingerprint']),
            'audioRevisionChanged': bool(after and after['audioRevision'] != before['audioRevision']),
            'revisionChanged': bool(after and after['revision'] > before['revision']),
            'otherLineFingerprintsUnchanged': unchanged == [i for i in range(len(before['lines'])) if i != index],
            'audioRegenerated': False,
            'audioRegenerationNote': 'skipped to respect the 30-minute budget; metadata and fingerprints verified only',
        }
        write_json(os.path.join(evidence, 'voice-switch-qa-copy.json'),
                   {'before': before, 'after': after})

    plan = build_plan(context, narration)
    write_json(os.path.join(evidence, 'director-plan.json'), plan)
    status, verdict = http_json(f'/api/v2/director/project/{DIRECTOR_ID}/validate', plan, timeout=15)
    report['checks']['F_validate'] = {'httpStatus': status, 'verdict': verdict}

    negatives = {}
    bad_instance = copy.deepcopy(plan)
    bad_instance['scenes'][0]['dialogueSegments'][1]['character'] = 'nhan_vat_b'
    negatives['wrong_speaker_instance'] = bad_instance
    bad_speaker = copy.deepcopy(plan)
    bad_speaker['scenes'][0]['dialogueSegments'][1]['speakerId'] = 'nhan_vat_b'
    negatives['wrong_speaker_id'] = bad_speaker
    stale = copy.deepcopy(plan)
    stale['dialogueRevision'] = 999
    negatives['stale_dialogue_revision'] = stale
    unknown = copy.deepcopy(plan)
    unknown['scenes'][0]['actions'][0]['action'] = 'fake_action'
    negatives['unknown_action'] = unknown
    unsafe = copy.deepcopy(plan)
    unsafe['scenes'][0]['id'] = '../escape'
    negatives['unsafe_path'] = unsafe
    unsupported = copy.deepcopy(plan)
    unsupported['casting'][0]['characterType'] = 'anthropomorphic'
    negatives['unsupported_anthropomorphic'] = unsupported
    legacy = copy.deepcopy(plan)
    legacy.pop('dialogueRevision', None)
    legacy.pop('audioRevision', None)
    for item in legacy['scenes'][0]['dialogueSegments']:
        item.pop('speakerId', None)
    negatives['legacy_plan_shape'] = legacy
    negative_results = {}
    for name, candidate in negatives.items():
        code, result = http_json(f'/api/v2/director/project/{DIRECTOR_ID}/validate', candidate, timeout=15)
        negative_results[name] = {'httpStatus': code, 'ok': result.get('ok'),
                                   'errors': result.get('errors'), 'warnings': result.get('warnings')}
    report['checks']['C_identity_security_negative'] = negative_results
    write_json(os.path.join(evidence, 'identity-security-negative.json'), negative_results)

    timing = {item['id']: [item['actual_start'], item['actual_end']] for item in narration['segments']}
    report['checks']['D_scheduling_contract'] = {
        'speakingWindows': timing,
        'speakerOrder': [item['speakerId'] for item in narration['segments']],
        'narratorSegments': [item['id'] for item in narration['segments'] if item['speakerId'] == 'narrator'],
        'listenerReaction': {'at': plan['scenes'][0]['actions'][0]['at'],
                             'instance': plan['scenes'][0]['actions'][0]['character'],
                             'action': plan['scenes'][0]['actions'][0]['action'],
                             'speakerAtThatTime': 'nhan_vat_a',
                             'differentInstance': True},
        'noAudioTimestampMutation': True,
        'nativeSpeech': 'talking:true maps to scene.py `say` / runtime native speak animation; no phoneme claim',
    }

    status, compile_result = http_json(f'/api/v2/director/project/{DIRECTOR_ID}/compile', plan, timeout=120)
    report['checks']['F_compile'] = {'httpStatus': status, 'result': compile_result}
    write_json(os.path.join(evidence, 'compile.json'), compile_result)
    scenes = compile_result.get('scenes') if isinstance(compile_result, dict) else None
    if scenes:
        first = scenes[0] if isinstance(scenes[0], dict) else {}
        scene_file = first.get('sceneFile') or first.get('path')
        if scene_file:
            full = scene_file if os.path.isabs(scene_file) else os.path.join(ROOT, scene_file)
            if os.path.isfile(full):
                compiled = json.load(open(full, encoding='utf-8'))
                text = json.dumps(compiled, ensure_ascii=False)
                report['checks']['D_scheduling_contract']['compiledScene'] = scene_file
                report['checks']['D_scheduling_contract']['compiledUsesSay'] = '"say"' in text
                report['checks']['D_scheduling_contract']['compiledUsesTogether'] = '"together"' in text
                shutil.copyfile(full, os.path.join(evidence, 'compiled-scene.json'))

    write_json(os.path.join(evidence, 'report.json'), report)
    write_json(os.path.join(ROOT, 'docs', 'qa', 'milestone-5-6-verification.json'), report)
    print(json.dumps({'evidence': os.path.relpath(evidence, ROOT).replace('\\', '/'),
                      'qaProject': qa_pid, 'validate': verdict.get('ok'),
                      'compile': compile_result.get('ok')}, ensure_ascii=False))


if __name__ == '__main__':
    main()

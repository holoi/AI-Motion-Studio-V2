#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.1 P0 proof: independent voice-over with same-character runtime actions.

This tool deliberately compiles a COPY of the pilot project id.  It never edits
the original Director Plan, narration, AI Context, runtime, rig, HyperFrames or
baseline MP4.  The generated plan is a throwaway prototype, not Director Plan V2.

    python tools/m5_1_voiceover_prototype.py
"""

import copy, hashlib, json, os, re, sys, time
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

import v2_director as vd  # noqa: E402

PROJECT_ID = 'm5_p877be90ae19'
PROTOTYPE_ID = 'm5_p877be90ae19_vo'
PROJECT_FILE = os.path.join(ROOT, 'v2', 'data', 'director', 'projects', PROJECT_ID + '.json')
PLAN_FILE = os.path.join(ROOT, 'v2', 'data', 'director', 'projects', PROJECT_ID, 'plan.json')
OUTPUT = os.path.join(ROOT, 'docs', 'qa', 'm5-1-voiceover-prototype.json')
PLAN_COPY = os.path.join(ROOT, 'evidence', 'm5-1-animation-quality', 'voiceover-prototype-plan.json')

# One same-character action during that character's own `talking:false` narration
# in every pilot scene.  Durations are only compiler clock hints; the evidence
# below records the REAL GSAP step start/end measured from the composition.
INJECTIONS = [
    # Each action shares an existing Director event timestamp with its own
    # `talking:false` narration.  That is what makes `conversation()` place it
    # in the same `together` group instead of appending it after the narration.
    ('s1', 4.415, 'me', 'wave', 1.6),
    ('s2', 7.634, 'me', 'ponder', 1.9),
    ('s3', 11.422, 'dong_nghiep', 'shake', 1.6),
    ('s4', 17.047, 'con_lon', 'nod', 1.6),
    ('s4', 19.500, 'con_lon', 'shake', 1.6),
    ('s5', 21.601, 'me', 'wipeTears', 2.0),
    ('s5', 24.021, 'me', 'lookAt', 1.4),
    ('s6', 29.483, 'con_lon', 'wave', 1.6),
    ('s6', 32.700, 'con_lon', 'ponder', 1.9),
    ('s7', 37.364, 'con_lon', 'lookAt', 1.4),
    ('s7', 40.500, 'con_lon', 'wave', 1.6),
    ('s8', 42.057, 'me', 'wave', 1.6),
]

# Review-report keys differ from Director catalog labels for two pilot-serving rows.
REVIEW_KEY = {
    'face right → front': 'face',
    'phoneUp → explain → phoneDown': 'phoneUp',
}


def sha256_file(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def read_json(path):
    return json.load(open(path, encoding='utf-8'))


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def text_key(value):
    return ' '.join(str(value or '').split())


def build_prototype_plan(project, source_plan):
    plan = copy.deepcopy(source_plan)
    plan['projectId'] = PROTOTYPE_ID
    plan['name'] = 'M5.1 voice-over prototype (not Director Plan V2)'
    for scene in plan['scenes']:
        scene_actions = scene.setdefault('actions', [])
        for sid, at, who, action, duration in INJECTIONS:
            if scene['id'] != sid:
                continue
            scene_actions.append({
                'id': f'vo_{sid}_{action}_{str(at).replace(".", "_")}',
                'at': at, 'character': who, 'action': action, 'duration': duration,
            })
        scene_actions.sort(key=lambda item: item['at'])
    return plan


def compiled_scene_map(compiled, plan):
    by_id = {item['id']: item for item in compiled}
    return {scene['id']: by_id[scene['id']] for scene in plan['scenes'] if scene['id'] in by_id}


def audio_elements(html):
    rows = []
    pattern = re.compile(r'<audio\s+id="voiceover-(\d+)"[^>]*?data-start="([0-9.]+)"[^>]*?data-duration="([0-9.]+)"', re.I)
    for match in pattern.finditer(html):
        rows.append({'index': int(match.group(1)), 'start': float(match.group(2)),
                     'duration': float(match.group(3))})
    return sorted(rows, key=lambda item: item['index'])


def qualification_rows():
    review = vd.m51_action_review()
    catalog = vd.action_qualification()
    by_action = {}
    for action in sorted({action for _, _, _, action, _ in INJECTIONS}):
        key = REVIEW_KEY.get(action, action)
        measured = review['byAction'].get(key) or {}
        entry = catalog['byId'].get(action) or {}
        by_action[action] = {
            'directorActionId': action,
            'reviewKey': key,
            'measured': {
                'durationSeconds': measured.get('durationSeconds'),
                'measurementCount': measured.get('measurementCount'),
                'status': measured.get('status') or 'visual-pending',
                'qualification': measured.get('qualification') or 'runtime-verified',
                'visualApproved': bool(measured.get('visualApproved', False)),
            },
            'catalog': {
                'qualifications': entry.get('qualifications') or [],
                'primaryQualification': entry.get('primaryQualification'),
                'stance': entry.get('stance') or {},
                'compatibility': entry.get('compatibility') or {},
                'review': entry.get('review') or {},
                'visualApproved': bool((entry.get('review') or {}).get('explicitVisualApprovalRecords')),
                'productionReady': bool((entry.get('review') or {}).get('productionReady', False)),
            },
        }
    return {'reviewSource': review['source'], 'reviewSha256': review['sha256'],
            'catalogDigest': catalog['digest'], 'actions': by_action}


def measure_scenes(project, plan, compiled):
    scenes = compiled_scene_map(compiled, plan)
    voice_rows, action_rows, problems = [], [], []
    segment_by_id = {item['id']: item for item in project['narration']['segments']}
    for scene in plan['scenes']:
        entry = scenes.get(scene['id'])
        if not entry:
            problems.append(f'{scene["id"]}: no compiled scene')
            continue
        composition = os.path.join(ROOT, 'v2', 'scenes', entry['compositionId'])
        timings_path = os.path.join(composition, 'timings.json')
        html_path = os.path.join(composition, 'index.html')
        timings = read_json(timings_path)
        html = open(html_path, encoding='utf-8').read()
        cues = timings.get('voiceover') or []
        lines = timings.get('lines') or []
        speech = timings.get('speech') or []
        action_steps = timings.get('actionSteps') or []
        audio = audio_elements(html)
        if speech:
            problems.append(f'{scene["id"]}: {len(speech)} lip-synced speech steps remain in the rig timeline')
        if len(cues) != len(scene.get('dialogueSegments') or []):
            problems.append(f'{scene["id"]}: {len(cues)} voice-over cues for '
                            f'{len(scene.get("dialogueSegments") or [])} narration segments')
        if any(step.get('name') in {'speak', 'explain', 'speakCues', 'call'} for step in action_steps):
            problems.append(f'{scene["id"]}: rig still performs a speech step')
        if len(audio) != len(cues):
            problems.append(f'{scene["id"]}: {len(audio)} narration audio clips for {len(cues)} cues')
        for cue_index, cue in enumerate(cues, 1):
            segment = segment_by_id.get(cue['id'])
            if not segment:
                problems.append(f'{scene["id"]}: unknown voice-over cue {cue["id"]!r}')
                continue
            scene_start = float(scene['start'])
            local_start = float(segment['start']) - scene_start
            local_end = float(segment['end']) - scene_start
            global_start = float(segment['start'])
            global_end = float(segment['end'])
            if abs(float(cue['start']) - local_start) > 0.02:
                problems.append(f'{scene["id"]}/{cue["id"]}: caption at local {cue["start"]:.3f}s, expected {local_start:.3f}s')
            if abs(float(cue['end']) - local_end) > 0.02:
                problems.append(f'{scene["id"]}/{cue["id"]}: caption end local {cue["end"]:.3f}s, expected {local_end:.3f}s')
            clip = next((item for item in audio if item['index'] == cue_index), None)
            if clip and abs(clip['start'] - local_start) > 0.02:
                problems.append(f'{scene["id"]}/{cue["id"]}: audio starts local {clip["start"]:.3f}s, expected {local_start:.3f}s')
            match = next((line for line in lines if text_key(line.get('text')) == text_key(segment.get('text'))), None)
            if not match:
                problems.append(f'{scene["id"]}/{cue["id"]}: no compiled caption line matches the narration text')
            voice_rows.append({
                'scene': scene['id'], 'compositionId': entry['compositionId'], 'segmentId': cue['id'],
                'character': cue.get('character'), 'talking': next(
                    (line.get('talking') for line in scene['dialogueSegments']
                     if line.get('segmentId') == cue['id']), None),
                'expectedStartLocal': round(local_start, 3), 'expectedEndLocal': round(local_end, 3),
                'captionStartLocal': round(float(cue['start']), 3), 'captionEndLocal': round(float(cue['end']), 3),
                'expectedStart': round(global_start, 3), 'expectedEnd': round(global_end, 3),
                'captionStart': round(scene_start + float(cue['start']), 3),
                'captionEnd': round(scene_start + float(cue['end']), 3),
                'audioStartLocal': round(clip['start'], 3) if clip else None,
                'audioStart': round(scene_start + clip['start'], 3) if clip else None,
                'captionLines': len(timings.get('captionLines') or []),
                'lipSyncSteps': len(speech),
            })
        for action in scene.get('actions') or []:
            if not str(action.get('id') or '').startswith('vo_'):
                continue
            scene_start = float(scene['start'])
            expected_local = float(action['at']) - scene_start
            in_window = [step for step in action_steps
                         if step.get('who') == action['character']
                         and float(step.get('start', -1)) + 0.05 >= expected_local
                         and float(step.get('start', -1)) <= expected_local + float(action.get('duration', 3)) + 2.0
                         and step.get('name') != 'idle']
            candidates = [step for step in in_window if step.get('name') == action['action']] or in_window
            if not candidates:
                problems.append(f'{scene["id"]}/{action["id"]}: no measured runtime step near local {expected_local:.3f}s')
                continue
            first, last = candidates[0], candidates[-1]
            global_start = scene_start + float(first['start'])
            global_end = scene_start + float(last['end'])
            segment_line = next((line for line in scene.get('dialogueSegments') or []
                                 if line.get('character') == action['character']
                                 and float(segment_by_id.get(line.get('segmentId'), {}).get('start', -1)) <= global_start
                                 <= float(segment_by_id.get(line.get('segmentId'), {}).get('end', -1))), None)
            seg = segment_by_id.get((segment_line or {}).get('segmentId')) or {}
            during = segment_line is not None
            if not during or segment_line.get('talking') is not False:
                problems.append(f'{scene["id"]}/{action["id"]}: action is not inside its own talking:false narration')
            action_rows.append({
                'scene': scene['id'], 'actionId': action['id'], 'character': action['character'],
                'directorAction': action['action'], 'plannedAtLocal': round(expected_local, 3),
                'plannedAt': round(scene_start + expected_local, 3),
                'runtimeStartedLocal': round(float(first['start']), 3),
                'runtimeEndedLocal': round(float(last['end']), 3),
                'runtimeStarted': round(global_start, 3), 'runtimeEnded': round(global_end, 3),
                'runtimeDuration': round(float(last['end']) - float(first['start']), 3),
                'runtimeSettleOffset': round(float(first['start']) - expected_local, 3),
                'runtimeSteps': [{'name': step['name'], 'start': round(float(step['start']), 3),
                                  'duration': round(float(step.get('duration') or 0), 3)}
                                 for step in candidates],
                'narrationSegmentId': seg.get('id'),
                'sameCharacterVoiceOver': during,
                'talkingFlag': segment_line.get('talking') if segment_line else None,
            })
    return voice_rows, action_rows, problems


def main():
    started = time.time()
    original_hashes = {path: sha256_file(os.path.join(ROOT, path)) for path in (
        'v2/data/director/projects/m5_p877be90ae19.json',
        'v2/data/director/projects/m5_p877be90ae19/plan.json',
        'v2/output/m5_p877be90ae19-director.mp4',
    )}
    project = read_json(PROJECT_FILE)
    source_plan = read_json(PLAN_FILE)
    plan = build_prototype_plan(project, source_plan)
    write_json(PLAN_COPY, plan)
    prototype_project = copy.deepcopy(project)
    prototype_project['id'] = PROTOTYPE_ID
    prototype_project['name'] = 'M5.1 voice-over prototype (not Director Plan V2)'

    verdict = vd.validate_plan(prototype_project, plan)
    report = {
        'schemaVersion': 'm5-1-voiceover-prototype/1',
        'generatedAt': datetime.now(timezone.utc).isoformat(),
        'purpose': 'P0 proof that a same-character action can run during that character\'s talking:false narration',
        'scope': 'Throwaway copied Director id; not Director Plan V2 and not a visual approval',
        'prototypeProjectId': PROTOTYPE_ID,
        'sourceProjectId': PROJECT_ID,
        'prototypePlan': os.path.relpath(PLAN_COPY, ROOT).replace('\\', '/'),
        'sourceHashes': original_hashes,
        'injectedActions': [{'scene': sid, 'at': at, 'character': who, 'action': action, 'plannedHint': duration}
                            for sid, at, who, action, duration in INJECTIONS],
        'validation': {'ok': verdict['ok'], 'errors': verdict['errors'], 'warnings': verdict['warnings']},
        'compile': None,
        'audioSync': None,
        'qualification': qualification_rows(),
        'voiceOver': [],
        'actions': [],
        'problems': [],
        'visualReviewStatus': 'PENDING_USER',
        'userAcceptanceStatus': 'PENDING_USER',
    }
    if not verdict['ok']:
        report['status'] = 'FAILED_VALIDATION'
        write_json(OUTPUT, report)
        print(json.dumps({'status': report['status'], 'errors': verdict['errors']}, ensure_ascii=False))
        return 1

    compiled = vd.compile_plan(prototype_project, plan, validate=False)
    report['compile'] = {'ok': bool(compiled.get('ok')), 'errors': compiled.get('errors') or [],
                         'warnings': compiled.get('warnings') or [], 'scenes': [
                             {'id': item['id'], 'compositionId': item['compositionId'],
                              'measuredDuration': item.get('measuredDuration')}
                             for item in compiled.get('scenes') or []],
                         'compileVersion': compiled.get('compileVersion')}
    if not compiled.get('ok'):
        report['status'] = 'FAILED_COMPILE'
        write_json(OUTPUT, report)
        print(json.dumps({'status': report['status'], 'errors': compiled['errors']}, ensure_ascii=False))
        return 1

    sync = vd.audio_sync_report(prototype_project, plan, compiled.get('scenes') or [])
    report['audioSync'] = sync
    voice_rows, action_rows, problems = measure_scenes(prototype_project, plan, compiled['scenes'])
    report['voiceOver'] = voice_rows
    report['actions'] = action_rows
    report['problems'] = problems + list(sync.get('problems') or [])
    unchanged = all(sha256_file(os.path.join(ROOT, path)) == digest
                    for path, digest in original_hashes.items())
    report['sourceFilesUnchanged'] = unchanged
    success = (unchanged and not report['problems'] and len(voice_rows) == 10
               and len(action_rows) == len(INJECTIONS)
               and all(row['sameCharacterVoiceOver'] and row['talkingFlag'] is False for row in action_rows)
               and all(row['lipSyncSteps'] == 0 for row in voice_rows))
    report['elapsedSeconds'] = round(time.time() - started, 2)
    report['status'] = 'PASS' if success else 'PARTIAL'
    report['VOICE_OVER_INDEPENDENCE_STATUS'] = 'PASS' if (
        sync.get('status') == 'PASS' and all(
            row['lipSyncSteps'] == 0
            and abs(row['captionStart'] - row['expectedStart']) <= 0.02
            and row['audioStart'] is not None
            and abs(row['audioStart'] - row['expectedStart']) <= 0.02
            for row in voice_rows)) else 'PARTIAL'
    report['ACTION_SCHEDULING_STATUS'] = 'PASS' if all(
        row['sameCharacterVoiceOver'] and row['runtimeStarted'] >= row['plannedAt'] - 0.05
        for row in action_rows) else 'PARTIAL'
    report['ACTION_QUALIFICATION_STATUS'] = 'RUNTIME_VERIFIED_VISUAL_PENDING'
    report['VISUAL_REVIEW_STATUS'] = 'PENDING_USER'
    report['USER_ACCEPTANCE_STATUS'] = 'PENDING_USER'
    write_json(OUTPUT, report)
    print(json.dumps({'status': report['status'], 'voiceOver': len(voice_rows),
                      'actions': len(action_rows), 'problems': len(report['problems']),
                      'elapsedSeconds': report['elapsedSeconds']}, ensure_ascii=False))
    return 0 if success else 2


if __name__ == '__main__':
    raise SystemExit(main())

"""M5.8 QA-only Director plan/compile probe.

Creates a fresh Director project fixture by copying the existing QA narration
project; the original fixture is never modified. The plan uses only actions and
expressions runtime-verified for the capybara geometry profile.
"""
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import v2_director as d  # noqa: E402

RUN = os.path.dirname(os.path.abspath(__file__))
SRC, DST = 'm5_p26def00b958', 'm5_pm58anthroqa'
ASSET = 'qa_anthro_capybara'
PROFILE = 'capybara'


def write(name, value):
    path = os.path.join(RUN, name)
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
    return path


def clone_project():
    source_file = os.path.join(d.PROJECTS, SRC + '.json')
    dest_file = os.path.join(d.PROJECTS, DST + '.json')
    if os.path.exists(dest_file):
        # Retry after a QA-script fix must never overwrite an existing fixture.
        return json.load(open(dest_file, encoding='utf-8'))
    if os.path.exists(os.path.join(d.PROJECTS, DST)):
        raise SystemExit('QA project directory exists without a project file; refusing to overwrite')
    shutil.copytree(os.path.join(d.PROJECTS, SRC), os.path.join(d.PROJECTS, DST))
    shutil.copyfile(source_file, dest_file)
    project = json.load(open(dest_file, encoding='utf-8'))
    project['id'] = DST
    project['name'] = 'M5.8 QA · Anthropomorphic Capybara'
    project['version'] = int(project.get('version') or 1) + 1
    project['updatedAt'] = d.utc_now()
    d.write_json(dest_file, project)
    return project


def make_plan(project, context):
    narration = project['narration']
    handoff = project.get('m5Handoff') or {}
    revision = int(handoff.get('revision') or 0)
    fingerprint = str(handoff.get('fingerprint') or '')
    context_revision = (f'{revision}:{fingerprint[:16]}' if revision and fingerprint
                        else (fingerprint[:16] if fingerprint else None))
    segments = narration.get('segments') or []
    bindings = {item.get('segmentId'): item
                for item in (narration.get('dialogue') or {}).get('instanceBindings') or []}
    dialogue = []
    for seg in segments:
        binding = bindings.get(seg['id']) or {}
        dialogue.append({
            'segmentId': seg['id'],
            'character': binding.get('instanceId') or 'narrator',
            'talking': bool(binding.get('speaking')),
        })
    return {
        'schemaVersion': d.SCHEMA_VERSION,
        'projectId': DST,
        'catalogHash': d.catalog_hash(),
        'contextRevision': context_revision,
        'narrationRef': {
            'audioSha256': narration['audio']['sha256'],
            'duration': narration['duration'],
        },
        'totalDuration': narration['duration'],
        'dialogueRevision': narration.get('dialogueRevision'),
        'audioRevision': narration['audio'].get('revision'),
        'orientation': project['orientation'],
        'resolution': project['resolution'],
        'fps': project['fps'],
        'captions': True,
        'casting': [
            {'instance': 'nhan_vat_a', 'characterId': 'default', 'snapshotRef': 'live'},
            {'instance': 'nhan_vat_b', 'characterId': 'vet', 'snapshotRef': 'live'},
            {'instance': 'anthro', 'characterId': ASSET, 'snapshotRef': 'live',
             'characterType': 'anthropomorphic', 'rigFamily': 'humanoid_compatible',
             'geometryProfile': PROFILE},
        ],
        'scenes': [{
            'id': 's1',
            'start': 0,
            'end': narration['duration'],
            'background': 'living-room',
            'characters': [
                {'instance': 'nhan_vat_a', 'assetId': 'default', 'snapshotRef': 'live',
                 'x': 520, 'height': 740},
                {'instance': 'nhan_vat_b', 'assetId': 'vet', 'snapshotRef': 'live',
                 'x': 930, 'height': 740},
                {'instance': 'anthro', 'assetId': ASSET, 'snapshotRef': 'live',
                 'x': 1400, 'height': 720},
            ],
            'dialogueSegments': dialogue,
            'actions': [
                {'id': 'm58_wave', 'at': 0.20, 'character': 'anthro', 'action': 'wave', 'duration': 1.2},
                {'id': 'm58_march', 'at': 2.00, 'character': 'anthro', 'action': 'march', 'duration': 1.2},
                {'id': 'm58_speak', 'at': 4.20, 'character': 'anthro', 'action': 'speak', 'duration': 1.2},
                {'id': 'm58_sitDown', 'at': 6.50, 'character': 'anthro', 'action': 'sitDown', 'duration': 1.2},
                {'id': 'm58_standUp', 'at': 9.20, 'character': 'anthro', 'action': 'standUp', 'duration': 1.2},
            ],
            'expressions': [
                {'at': 0.20, 'character': 'anthro', 'expression': 'happy'},
                {'at': 6.50, 'character': 'anthro', 'expression': 'sad'},
                {'at': 9.20, 'character': 'anthro', 'expression': 'surprised'},
            ],
            'cameraTracks': [{'at': 0, 'shot': 'wide'}, {'at': 4.20, 'shot': 'full'}],
            'transitions': [{'at': 0, 'type': 'cut'}],
        }],
    }


def main():
    started = time.time()
    clone_project()
    exported, error = d.export_context(DST)
    if error:
        raise SystemExit(error)
    context = exported['context']
    project = d.load_project(DST)
    if not project or not project.get('narration'):
        raise SystemExit('cloned project has no narration')
    plan = make_plan(project, context)
    write('m5-8-director-plan.json', plan)

    verdict, error = d.validate_project_plan(DST, plan, persist=True)
    if error:
        raise SystemExit(error)
    write('m5-8-director-validation.json', verdict)

    bad = json.loads(json.dumps(plan))
    bad['scenes'][0]['actions'] = [
        {'id': 'm58_reject_bark', 'at': 0.20, 'character': 'anthro', 'action': 'bark', 'duration': 1.2}
    ]
    bad_verdict = d.validate_plan(project, bad)
    write('m5-8-director-negative-validation.json', bad_verdict)

    compiled, error = d.compile_project(DST, plan, force=True, timeout=120)
    if error:
        raise SystemExit(error)
    summary = {key: compiled.get(key) for key in
               ('ok', 'errors', 'warnings', 'scenes', 'fingerprint', 'revision',
                'compileVersion', 'compiledAt', 'sync') if key in compiled}
    write('m5-8-director-compile.json', summary)
    print(json.dumps({
        'validation': verdict['ok'],
        'validationErrors': verdict['errors'],
        'negativeRejected': not bad_verdict['ok'],
        'negativeErrors': bad_verdict['errors'],
        'compileOk': bool(compiled.get('ok')),
        'compileErrors': compiled.get('errors'),
        'scenes': compiled.get('scenes'),
        'contextFile': exported['contextFile'],
        'contextRevision': context.get('contextRevision'),
        'seconds': round(time.time() - started, 2),
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

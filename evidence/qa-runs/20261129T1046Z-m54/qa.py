#!/usr/bin/env python3
"""M5.4 targeted QA — capability schema, compatibility, persistence, Director, scene compile."""
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

import requests

ROOT = r'D:\AI-Motion-Studio-V2'
RUN = os.path.join(ROOT, 'evidence', 'qa-runs', '20261129T1046Z-m54')
BASE = 'http://127.0.0.1:8300'
HUMAN_ID = 'u_human_m54_qa1'
ANIMAL_ID = 'u_animal_m54_qa1'
LEGACY_ANIMAL_ID = 'u_animal_m53_qa1'
PROJECT_ID = 'm5_p035ab801dd8'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import v2_director  # noqa: E402

OUT = {'runId': '20261129T1046Z-m54',
       'createdAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
       'scope': 'M5.4 targeted QA only; no full regression, no new species, no render', 'checks': {}}


def record(name, ok, **detail):
    OUT['checks'][name] = {'status': 'PASS' if ok else 'FAIL', **detail}
    print(name, OUT['checks'][name]['status'], flush=True)


def request(method, path, payload=None):
    response = requests.request(method, BASE + path, json=payload, timeout=15)
    try:
        body = response.json()
    except ValueError:
        body = response.text[:400]
    return response.status_code, body


def save(record_id, payload):
    code, _ = request('GET', '/api/v2/characters/' + record_id)
    method = 'PUT' if code == 200 else 'POST'
    path = '/api/v2/characters/' + record_id if method == 'PUT' else '/api/v2/characters'
    return request(method, path, payload)


def main():
    os.makedirs(RUN, exist_ok=True)
    catalog = json.load(open(os.path.join(ROOT, 'v2', 'data', 'catalog.json'), encoding='utf-8'))

    caps = catalog.get('characterCapabilities') or {}
    types = caps.get('types') or {}
    families = caps.get('rigFamilies') or {}
    ok = (types.get('human', {}).get('rigFamily') == 'humanoid'
          and types.get('human', {}).get('supported') is True
          and types.get('animal', {}).get('rigFamily') == 'quadruped'
          and types.get('animal', {}).get('supported') is True
          and types.get('anthropomorphic', {}).get('supported') is False
          and types.get('anthropomorphic', {}).get('status') == 'REQUIRES_RUNTIME_EXTENSION'
          and families.get('humanoid_compatible', {}).get('supported') is False)
    record('characterCapabilitySchema', ok, types={k: v.get('rigFamily') for k, v in types.items()},
           note='characterType and rigFamily are distinct; unsupported type is advertised as unsupported.')

    dog = (catalog.get('petCapabilities') or {}).get('dog') or {}
    schema = dog.get('configSchema') or {}
    ok = (dog.get('extension', {}).get('class') == 'A_config_based'
          and dog.get('extension', {}).get('geometryExtension') is False
          and dog.get('extension', {}).get('rigExtension') is False
          and 'fur' in schema.get('colors', [])
          and 'headSize' in schema.get('shape', [])
          and 'headSize' in dog.get('shapeRanges', {}))
    record('speciesConfigSchema', ok, extension=dog.get('extension', {}).get('class'),
           schema=schema, note='Existing RigThu.LOAI is the species registry; config variant is not a new species.')

    compat = catalog.get('actionCompatibility') or {}
    ok = (len(compat.get('human') or {}) == 124
          and len(compat.get('animal') or {}) == 72
          and len(compat.get('anthropomorphic') or {}) == 0
          and all(v.get('rigFamilies') == ['humanoid'] for v in (compat.get('human') or {}).values())
          and all(v.get('rigFamilies') == ['quadruped'] for v in (compat.get('animal') or {}).values())
          and all(v.get('visualQualification') == 'PENDING_USER' for v in (compat.get('animal') or {}).values()))
    record('actionCompatibilityExport', ok,
           counts={k: len(v) for k, v in compat.items() if isinstance(v, dict)},
           note='Runtime membership only; visual approval is never inferred.')

    bad = {'id': 'u_anthro_m54_rejected', 'type': 'animal', 'characterType': 'anthropomorphic',
           'rigFamily': 'humanoid_compatible', 'name': 'Unsupported anthro', 'baseSpecies': 'dog',
           'config': {}}
    code, body = request('POST', '/api/v2/characters', bad)
    record('unsupportedAnthropomorphicRejected', code == 400, http=code, response=body)

    human = {'id': HUMAN_ID, 'type': 'human', 'name': 'QA người M5.4', 'group': 'Người dùng',
             'definition': {'outfit': 'tee', 'hair': 'crop', 'colors': {'skin': '#f2cdb0'}}, 'config': {}}
    code, body = save(HUMAN_ID, human)
    created = code in (200, 201) and body.get('status') == 'ok'
    code, detail = request('GET', '/api/v2/characters/' + HUMAN_ID)
    saved = detail.get('record', detail) if isinstance(detail, dict) else {}
    ok = (created and code == 200 and saved.get('characterType') == 'human'
          and saved.get('rigFamily') == 'humanoid'
          and (saved.get('runtimeRequirements') or {}).get('rig') == 'humanoid')
    record('humanPersistenceRegression', ok, http=code, metadata={
        k: saved.get(k) for k in ('type', 'characterType', 'rigFamily', 'runtimeRequirements')})

    animal = {'id': ANIMAL_ID, 'type': 'animal', 'name': 'QA thú M5.4', 'group': 'Động vật',
              'characterType': 'animal', 'rigFamily': 'quadruped', 'baseSpecies': 'cat', 'base': 'cat',
              'configVersion': 1, 'wear': ['cone'],
              'config': {'colors': {'fur': '#778899'}, 'shape': {'headSize': 1.1}}}
    code, body = save(ANIMAL_ID, animal)
    created = code in (200, 201) and body.get('status') == 'ok'
    code, detail = request('GET', '/api/v2/characters/' + ANIMAL_ID)
    saved = detail.get('record', detail) if isinstance(detail, dict) else {}
    config = saved.get('config') or {}
    ok = (created and code == 200 and saved.get('characterType') == 'animal'
          and saved.get('rigFamily') == 'quadruped' and saved.get('baseSpecies') == 'cat'
          and config.get('colors', {}).get('fur') == '#778899'
          and config.get('shape', {}).get('headSize') == 1.1
          and (saved.get('runtimeRequirements') or {}).get('rig') == 'quadruped')
    record('animalPersistenceRegression', ok, http=code, config=config)

    project = v2_director.load_project(PROJECT_ID)
    context = v2_director.context_for(project)
    instructions = v2_director.instructions_for(context)
    animals = (context.get('characters') or {}).get('customAnimals') or []
    ok = (any(item.get('id') == LEGACY_ANIMAL_ID for item in animals)
          and bool(context.get('characterCapabilities'))
          and bool(context.get('actionCompatibility'))
          and 'REQUIRES_RUNTIME_EXTENSION' in instructions)
    record('directorContextExport', ok, customAnimals=len(animals),
           capabilityTypes=list((context.get('characterCapabilities') or {}).get('types', {})),
           note='Legacy M5.3 animal fixture remains visible; unsupported type is labelled in instructions.')

    plan_path = os.path.join(ROOT, 'v2', 'data', 'director', 'projects', PROJECT_ID, 'plan.json')
    with open(plan_path, encoding='utf-8') as handle:
        plan = json.load(handle)
    plan['catalogHash'] = context['project']['catalogHash']
    verdict = v2_director.validate_plan(project, plan)
    record('directorLegacyPlanRegression', verdict.get('ok') is True, verdict=verdict)

    unsupported_plan = json.loads(json.dumps(plan))
    unsupported_plan['qaFixture'] = 'M5.4 QA — unsupported type must be rejected'
    unsupported_plan['casting'].append({'instance': 'qa_anthro', 'characterId': LEGACY_ANIMAL_ID,
                                        'characterType': 'anthropomorphic',
                                        'rigFamily': 'humanoid_compatible', 'snapshotRef': 'live'})
    verdict = v2_director.validate_plan(project, unsupported_plan)
    rejected = (verdict.get('ok') is False
                and any('REQUIRES_RUNTIME_EXTENSION' in error or 'no implemented runtime' in error
                        for error in verdict.get('errors', [])))
    record('directorUnsupportedTypeRejected', rejected, verdict=verdict)

    scene_source = os.path.join(ROOT, 'evidence', 'qa-runs', '20261129T1019Z-m53', 'animal-scene.json')
    compiled = os.path.join(RUN, 'compiled')
    command = [sys.executable, os.path.join(ROOT, 'tools', 'v2_scene_build.py'), scene_source, '-o', compiled]
    try:
        done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                              encoding='utf-8', errors='replace', timeout=120)
        log = (done.stdout or '') + '\n[stderr]\n' + (done.stderr or '')
    except subprocess.TimeoutExpired as error:
        done, log = None, 'TIMEOUT: ' + str(error)[:400]
    build = {}
    build_path = os.path.join(compiled, 'build.json')
    if os.path.isfile(build_path):
        with open(build_path, encoding='utf-8') as handle:
            build = json.load(handle)
    html = ''
    index_path = os.path.join(compiled, 'index.html')
    if os.path.isfile(index_path):
        with open(index_path, encoding='utf-8') as handle:
            html = handle.read()
    snapshot_ok = ('species: "dog"' in html and '"fur": "#7a4b2a"' in html
                   and '"headSize": 1.2' in html and LEGACY_ANIMAL_ID not in html)
    record('sceneCompileAndSnapshot', bool(done and done.returncode == 0 and build.get('ok') is True and snapshot_ok),
           returncode=done.returncode if done else None, output=log[-1200:], build=build,
           note='M5.3 QA scene reused unchanged; config snapshot survived compile without fallback.')

    traversal = requests.get(BASE + '/api/v2/characters/..%2f..%2fetc%2fpasswd',
                             timeout=15, allow_redirects=False)
    record('securityPathTraversalRejected', traversal.status_code in (400, 404), http=traversal.status_code)

    passed = sum(1 for item in OUT['checks'].values() if item['status'] == 'PASS')
    OUT['summary'] = {'total': len(OUT['checks']), 'passed': passed,
                      'failed': len(OUT['checks']) - passed,
                      'status': 'PASS' if passed == len(OUT['checks']) else 'FAIL'}
    for name in ('verification.json',):
        path = os.path.join(RUN, name)
        with open(path, 'w', encoding='utf-8', newline='\n') as handle:
            json.dump(OUT, handle, ensure_ascii=False, indent=2)
            handle.write('\n')
    print('summary', OUT['summary'], flush=True)
    return 0 if OUT['summary']['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

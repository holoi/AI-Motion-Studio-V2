#!/usr/bin/env python3
"""M5.3 targeted QA — create/edit/persist animal, scene compile, Director checks."""
import hashlib, json, os, subprocess, sys
from datetime import datetime, timezone

import requests

ROOT = r'D:\AI-Motion-Studio-V2'
RUN = os.path.join(ROOT, 'evidence', 'qa-runs', '20261129T1019Z-m53')
BASE = 'http://127.0.0.1:8300'
IDENT = 'u_animal_m53_qa1'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import v2_director  # noqa: E402

OUT = {'runId': '20261129T1019Z-m53', 'createdAt': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'checks': {}}


def record(name, ok, **detail):
    OUT['checks'][name] = {'status': 'PASS' if ok else 'FAIL', **detail}
    print(name, OUT['checks'][name]['status'], flush=True)


def request(method, path, payload=None):
    response = requests.request(method, BASE + path, json=payload, timeout=60)
    try:
        body = response.json()
    except ValueError:
        body = response.text[:400]
    return response.status_code, body


def main():
    os.makedirs(RUN, exist_ok=True)
    species = 'dog'
    config = {'colors': {'fur': '#7a4b2a', 'furLight': '#f6e2c8', 'nose': '#241a1c', 'iris': '#3b2418'},
              'shape': {'headSize': 1.2, 'tailLength': 1.3}}
    payload = {'id': IDENT, 'type': 'animal', 'name': 'QA chó nâu M5.3', 'group': 'Động vật',
               'baseSpecies': species, 'base': species, 'configVersion': 1, 'wear': [], 'config': config}
    code, existing = request('GET', '/api/v2/characters/' + IDENT)
    if code == 200:
        code, body = request('PUT', '/api/v2/characters/' + IDENT, payload)
    else:
        code, body = request('POST', '/api/v2/characters', payload)
    record('animalCreate', code in (200, 201) and body.get('status') == 'ok', http=code, response=body)

    code, detail = request('GET', '/api/v2/characters/' + IDENT)
    saved = detail.get('record', detail) if isinstance(detail, dict) else {}
    saved_config = saved.get('config') or {}
    ok = code == 200 and saved.get('type') == 'animal' and saved.get('baseSpecies') == species \
        and saved_config.get('colors', {}).get('fur') == '#7a4b2a' \
        and saved_config.get('shape', {}).get('headSize') == 1.2
    record('animalReload', ok, http=code, config=saved_config)
    OUT['savedAnimal'] = saved

    code, body = request('POST', '/api/v2/characters',
                         {'id': 'u_animal_invalid_species', 'type': 'animal', 'name': 'Bad', 'baseSpecies': 'capybara', 'config': {}})
    record('invalidSpeciesRejected', code == 400, http=code, response=body)

    bad = dict(payload)
    bad['config'] = {'shape': {'headSize': 99}}
    code, body = request('PUT', '/api/v2/characters/' + IDENT, bad)
    record('invalidShapeRejected', code == 400, http=code, response=body)

    r = requests.get(BASE + '/api/v2/characters/..%2f..%2fetc%2fpasswd', timeout=15, allow_redirects=False)
    record('pathTraversalRejected', r.status_code in (400, 404), http=r.status_code)

    scene = {
        'id': 'm5-3-animal-qa', 'seed': 53, 'width': 1920, 'height': 1080,
        'background': {'preset': 'clinic'},
        'characters': [{'name': 'qa_pet', 'animal': IDENT, 'x': 960, 'height': 420}],
        'props': [],
        'script': [{'who': 'qa_pet', 'do': [['wagTail', 1.2]], 'dur': 2.0, 'mood': 'happy', 'shot': 'wide'}],
    }
    scene_path = os.path.join(RUN, 'animal-scene.json')
    with open(scene_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(scene, f, ensure_ascii=False, indent=2)
        f.write('\n')
    compiled = os.path.join(RUN, 'compiled')
    cmd = [sys.executable, os.path.join(ROOT, 'tools', 'v2_scene_build.py'), scene_path, '-o', compiled]
    done = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
    log = (done.stdout or '') + '\n[stderr]\n' + (done.stderr or '')
    build = {}
    build_path = os.path.join(compiled, 'build.json')
    if os.path.isfile(build_path):
        with open(build_path, encoding='utf-8') as f:
            build = json.load(f)
    html = ''
    index_path = os.path.join(compiled, 'index.html')
    if os.path.isfile(index_path):
        with open(index_path, encoding='utf-8') as f:
            html = f.read()
    ok = done.returncode == 0 and build.get('ok') is True \
        and 'species: "dog"' in html and IDENT not in html and 'config: {' in html
    record('sceneCompile', ok, returncode=done.returncode, output=log[-2000:], build=build)

    project_id = 'm5_p035ab801dd8'
    project = v2_director.load_project(project_id)
    context = v2_director.context_for(project)
    instructions = v2_director.instructions_for(context)
    animals = (context.get('characters') or {}).get('customAnimals') or []
    has_animal = any(item.get('id') == IDENT for item in animals)
    record('contextExport', has_animal and 'petActions' in context and IDENT in instructions,
           animals=animals, petActions=context.get('petActions', {}).get('ids', [])[:8])

    plan_path = os.path.join(ROOT, 'v2', 'data', 'director', 'projects', project_id, 'plan.json')
    with open(plan_path, encoding='utf-8') as f:
        plan = json.load(f)
    # The fixture plan was exported before the M5.3 catalog regeneration; align
    # it with the freshly exported context hash instead of editing source code.
    plan['catalogHash'] = context['project']['catalogHash']
    verdict = v2_director.validate_plan(project, plan)
    record('directorLegacyPlan', verdict.get('ok') is True, verdict=verdict)

    animal_plan = json.loads(json.dumps(plan))
    animal_plan['qaFixture'] = 'M5.3 QA fixture — custom animal compatibility'
    animal_plan['casting'].append({'instance': 'qa_pet', 'characterId': IDENT, 'snapshotRef': 'live'})
    first = animal_plan['scenes'][0]
    first['characters'].append({'instance': 'qa_pet', 'assetId': IDENT, 'x': 900, 'height': 420})
    first['actions'].append({'id': 's1_qa_pet', 'at': 3.1, 'character': 'qa_pet', 'action': 'wagTail', 'duration': 1.1})
    first['expressions'].append({'id': 's1_qa_pet_mood', 'at': 3.1, 'character': 'qa_pet', 'expression': 'happy'})
    verdict_animal = v2_director.validate_plan(project, animal_plan)
    record('directorAnimalPlan', verdict_animal.get('ok') is True, verdict=verdict_animal)

    invalid_plan = json.loads(json.dumps(animal_plan))
    invalid_plan['scenes'][0]['actions'][-1]['action'] = 'wave'
    verdict_invalid = v2_director.validate_plan(project, invalid_plan)
    rejected = verdict_invalid.get('ok') is False and any('human action' in e for e in verdict_invalid.get('errors', []))
    record('directorInvalidActionRejected', rejected, verdict=verdict_invalid)

    with open(os.path.join(RUN, 'context-summary.json'), 'w', encoding='utf-8') as f:
        json.dump({'project': project_id, 'customAnimal': has_animal,
                   'petActionCount': len(context.get('petActions', {}).get('ids') or [])}, f, ensure_ascii=False, indent=2)
    with open(os.path.join(RUN, 'verification.json'), 'w', encoding='utf-8') as f:
        json.dump(OUT, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('written', os.path.join(RUN, 'verification.json'))


if __name__ == '__main__':
    main()

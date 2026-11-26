#!/usr/bin/env python3
"""Milestone 3 — validate + compile Scene JSON bằng chính tools/scene.py của upstream.

Không tạo schema riêng: chỉ kiểm tra trước các field mà compiler sẽ đọc, chèn snapshot
config của nhân vật vào composition đã sinh (VGCharacter.__setBakedConfigs), rồi ghi log.
Không đọc/eval JS từ JSON; asset id không hợp lệ là LỖI, không thay bằng mặc định.
"""
import argparse, hashlib, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
sys.path.insert(0, TOOLS)
import scene as upstream  # noqa: E402 — schema/compiler chính thức

DATA = os.path.join(ROOT, 'v2', 'data')
SCENES = os.path.join(ROOT, 'v2', 'scenes')
CATALOG = os.path.join(DATA, 'catalog.json')
BACKGROUNDS = os.path.join(DATA, 'backgrounds', 'index.json')

CONFIG_GROUPS = {
    'colors': None,
    'restPose': {'x', 'y', 'opacity', 'scale', 'facing', 'lean', 'breath', 'shoulders', 'headTilt', 'headX', 'headY',
                 'upperArmL', 'upperArmR', 'forearmL', 'forearmR', 'armSwingL', 'armSwingR', 'thighL', 'thighR',
                 'shinL', 'shinR', 'kneeLiftL', 'kneeLiftR', 'seat', 'eyesClosed', 'lookX', 'lookY', 'browL', 'browR',
                 'mouthOpen', 'pucker', 'smile', 'handL', 'handR', 'itemL', 'itemR'},
    'proportions': {'neckDrop', 'headSize', 'torsoScale', 'legScale'},
    'arms': {'upperArmLength', 'forearmLength', 'armThickness', 'handSize', 'restUpperArm', 'restForearm'},
    'sleeves': {'sleeveLength', 'sleeveSlant', 'sleeveFlare', 'sleeveHemWidth', 'sleeveCornerRadius'},
    'legs': {'thighLength', 'shinLength', 'legThickness', 'legGap', 'footSize'},
    'faceShape': {'halfWidth', 'crownHeight', 'chinLength', 'widestY', 'foreheadSquareness', 'jawSquareness',
                  'foreheadWidth', 'chinWidth'},
    'brows': {'halfLength', 'thickness', 'arch', 'taper', 'slant'},
    'browPosition': {'browSpacing', 'browY'},
    'posture': {'stoop', 'skirtLength', 'skirtFlare'},
    'features': {'eyeSpacing', 'eyeY', 'eyeSize', 'noseOffsetY', 'noseSize', 'mouthY', 'mouthWidth'},
}
CONTROL_STEPS = {
    'mark', 'express', 'face', 'lookAt', 'walk', 'enter', 'exit', 'idle', 'sit', 'sitDown', 'standUp',
    'kneel', 'ride', 'getOff', 'showSize', 'phoneUp', 'phoneDown', 'holdSign', 'show', 'toast', 'popup',
    'sleep', 'lieDown', 'unwell', 'sitInBox', 'scratchItch', 'comeOut', 'goIn', 'limp', 'tremble',
}
IDENT = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
IMAGE_EXT = ('.png', '.jpg', '.jpeg', '.svg')


def read_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def known_ids():
    catalog = read_json(CATALOG, {}) or {}
    people = {p['id'] for p in catalog.get('people', [])}
    pets = {p['id'] for p in catalog.get('pets', [])}
    for file in os.listdir(DATA) if os.path.isdir(DATA) else []:
        if file.endswith('.json') and file != 'catalog.json':
            record = read_json(os.path.join(DATA, file), {}) or {}
            if record.get('id') and isinstance(record.get('config'), dict):
                people.add(record['id'])
    presets_dir = os.path.join(DATA, 'presets')
    if os.path.isdir(presets_dir):
        for file in os.listdir(presets_dir):
            if file.endswith('.json'):
                record = read_json(os.path.join(presets_dir, file), {}) or {}
                if record.get('id'):
                    people.add(record['id'])
    actions = set(catalog.get('personActions', [])) | set(catalog.get('combos', [])) | CONTROL_STEPS
    for row in catalog.get('demoRows', []):
        steps = row.get('steps') or []
        first = steps[0] if steps else None
        if isinstance(first, str): actions.add(first)
        elif isinstance(first, list) and first: actions.add(str(first[0]))
    props = set(catalog.get('props', []))
    return people, pets, actions, props, catalog


def validate_snapshot(config):
    problems = []
    if not isinstance(config, dict):
        return ['snapshot must be an object']
    for group, value in config.items():
        if group not in CONFIG_GROUPS:
            problems.append(f'snapshot.{group}: unsupported group')
            continue
        if not isinstance(value, dict):
            problems.append(f'snapshot.{group}: must be an object')
            continue
        for key, v in value.items():
            allowed = CONFIG_GROUPS[group]
            if allowed is not None and key not in allowed:
                problems.append(f'snapshot.{group}.{key}: unsupported key')
            elif group == 'colors':
                if not isinstance(v, str) or not re.match(r'^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$', v):
                    problems.append(f'snapshot.{group}.{key}: must be a hex color')
            elif isinstance(v, bool) or not isinstance(v, (int, float)):
                problems.append(f'snapshot.{group}.{key}: must be a number')
    return problems


def validate(scene, base_dir=None, snapshots=None):
    """Trả (problems, info). Không sửa scene, không thay thế id không hợp lệ."""
    problems, info = [], {}
    base_dir = base_dir or SCENES
    if not isinstance(scene, dict):
        return ['scene must be a JSON object'], info
    unknown = set(scene) - set(upstream.TOP_KEYS)
    if unknown:
        problems.append('scene: unknown key(s) ' + ', '.join(sorted(unknown)) + ' — allowed: ' + ', '.join(upstream.TOP_KEYS))
    people, pets, actions, props, catalog = known_ids()
    width, height = scene.get('width', 1920), scene.get('height', 1080)
    for key, value in (('width', width), ('height', height)):
        if isinstance(value, bool) or not isinstance(value, int) or not 320 <= value <= 4096:
            problems.append(f'scene.{key}: must be an integer between 320 and 4096')
    if isinstance(width, int) and isinstance(height, int):
        info['orientation'] = 'vertical' if height > width * 1.2 else 'landscape'
        info['aspectRatio'] = '9:16' if info['orientation'] == 'vertical' else '16:9'

    background = scene.get('background') or {}
    if background:
        if not isinstance(background, dict):
            problems.append('background: must be an object')
        else:
            unknown = set(background) - set(upstream.BACKGROUND_KEYS)
            if unknown: problems.append('background: unknown key(s) ' + ', '.join(sorted(unknown)))
            if 'preset' in background and background['preset'] not in upstream.PRESETS:
                problems.append(f'background.preset: unknown preset {background["preset"]!r}')
            if 'image' in background:
                if 'preset' in background:
                    problems.append('background: image and preset cannot be combined')
                image = str(background['image'])
                source = image if os.path.isabs(image) else os.path.join(base_dir, image)
                if not os.path.isfile(source):
                    problems.append(f'background.image not found: {image} (looked in {base_dir})')
                elif not image.lower().endswith(IMAGE_EXT):
                    problems.append('background.image: only PNG, JPG and SVG are accepted')
                else:
                    info['backgroundImage'] = image

    stage_set = scene.get('set')
    if stage_set is not None:
        if not isinstance(stage_set, dict):
            problems.append('set: must be an object')
        elif 'preset' in stage_set and stage_set['preset'] not in upstream.SET_PRESETS:
            problems.append(f'set.preset: unknown preset {stage_set["preset"]!r}')

    cast = scene.get('characters') or []
    if not isinstance(cast, list) or not cast:
        problems.append('characters: a non-empty list is required')
    else:
        names = set()
        for index, who in enumerate(cast):
            where = f'characters[{index}]'
            if not isinstance(who, dict):
                problems.append(f'{where}: must be an object'); continue
            unknown = set(who) - set(upstream.CHARACTER_KEYS)
            if unknown: problems.append(f'{where}: unknown key(s) ' + ', '.join(sorted(unknown)))
            name = who.get('name')
            if not isinstance(name, str) or not IDENT.match(name):
                problems.append(f'{where}.name: use a plain identifier (letters, digits, underscore)')
            elif name in names:
                problems.append(f'{where}.name: duplicate instance name {name!r}')
            names.add(name)
            if bool(who.get('id')) == bool(who.get('species')):
                problems.append(f'{where}: need exactly one of "id" (person) or "species" (pet)')
            if who.get('id') is not None and who['id'] not in people:
                problems.append(f'{where}.id: unknown character asset {who["id"]!r}')
            if who.get('species') is not None and who['species'] not in pets:
                problems.append(f'{where}.species: unknown pet asset {who["species"]!r}')
            if snapshots and who.get('id') and who['id'] in snapshots:
                problems += [f'{where}: ' + p for p in validate_snapshot(snapshots[who['id']])]
            for key in ('faces',):
                if who.get(key) is not None and who[key] not in names:
                    # `faces` may point to a name declared later; checked after the loop below.
                    pass
            if stage_set is None and ('z' in who or 'on' in who):
                problems.append(f'{where}: "z"/"on" require a 3D "set"')
        for who in cast:
            if isinstance(who, dict) and who.get('faces') and who['faces'] not in names:
                problems.append(f'characters: "faces" names unknown instance {who["faces"]!r}')
        info['characters'] = len(cast)

    for index, prop in enumerate(scene.get('props') or []):
        where = f'props[{index}]'
        if not isinstance(prop, dict):
            problems.append(f'{where}: must be an object'); continue
        unknown = set(prop) - set(upstream.PROP_KEYS)
        if unknown: problems.append(f'{where}: unknown key(s) ' + ', '.join(sorted(unknown)))
        if prop.get('kind') not in props:
            problems.append(f'{where}.kind: unknown prop kind {prop.get("kind")!r}')
        if 'x' not in prop:
            problems.append(f'{where}.x: required')
        if stage_set is not None:
            problems.append('props: 2D "props" cannot be combined with a 3D "set"')

    script = scene.get('script') or []
    if not isinstance(script, list) or not script:
        problems.append('script: a non-empty list is required')
    else:
        names = {who.get('name') for who in cast if isinstance(who, dict)}
        pets_by_name = {who.get('name') for who in cast if isinstance(who, dict) and who.get('species')}
        def check_turn(turn, where):
            if not isinstance(turn, dict):
                problems.append(f'{where}: must be an object'); return
            unknown = set(turn) - set(upstream.TURN_KEYS)
            if unknown: problems.append(f'{where}: unknown key(s) ' + ', '.join(sorted(unknown)))
            who = turn.get('who')
            if who not in names:
                problems.append(f'{where}.who: unknown character instance {who!r}')
            mood = turn.get('mood')
            if mood is not None:
                allowed = upstream.PET_MOODS if who in pets_by_name else upstream.MOODS
                if mood not in allowed:
                    problems.append(f'{where}.mood: {mood!r} is not supported; allowed: ' + ', '.join(allowed))
            if 'shot' in turn:
                shot = turn['shot']
                if shot is False: pass
                elif isinstance(shot, str) and shot in ('face', 'chest', 'full', 'wide'): pass
                elif isinstance(shot, list) and all(x in names for x in shot): pass
                else: problems.append(f'{where}.shot: must be face/chest/full/wide/false or a list of instance names')
                if stage_set is not None:
                    problems.append(f'{where}.shot: 2D camera shot cannot be used with a 3D "set"')
            if 'enter' in turn and turn['enter'] not in (True, 'left', 'right'):
                problems.append(f'{where}.enter: must be "left", "right" or true')
            for step in turn.get('do') or []:
                action = step[0] if isinstance(step, (list, tuple)) and step else (step if isinstance(step, str) else None)
                if not isinstance(action, str):
                    problems.append(f'{where}.do: each step must be a string or a list whose first item is a string')
                elif action not in actions:
                    problems.append(f'{where}.do: action {action!r} is not in the runtime catalog')
        for index, entry in enumerate(script):
            where = f'script[{index}]'
            if isinstance(entry, dict) and isinstance(entry.get('together'), list):
                if set(entry) - {'together', 'view', 'dur'}:
                    problems.append(f'{where}: a "together" entry accepts only together/view/dur')
                for n, turn in enumerate(entry['together']):
                    check_turn(turn, f'{where}.together[{n}]')
            else:
                check_turn(entry, where)
        info['turns'] = len(script)

    camera = scene.get('camera')
    if camera is not None:
        if isinstance(camera, dict) and set(camera) - {'kind'}:
            problems.append('camera: only "kind" is accepted in a 2D scene')
        elif not isinstance(camera, (dict, bool)):
            problems.append('camera: must be true, false or { "kind": … }')
    if scene.get('captions') is not None and not isinstance(scene['captions'], bool):
        problems.append('captions: must be true or false')
    if scene.get('gap') is not None and (isinstance(scene['gap'], bool) or not isinstance(scene['gap'], (int, float))):
        problems.append('gap: must be a number')
    info['problems'] = len(problems)
    return problems, info


def inject_snapshots(index_html, snapshots):
    """Chèn snapshot config SAU bundle当前, trước mọi lời gọi createCharacter."""
    script = '<script src="character.slim.js"></script>'
    if script not in index_html:
        raise RuntimeError('compiled index.html has no character bundle script tag')
    payload = json.dumps(snapshots or {}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    injection = script + f'\n  <script>window.VGCharacter.__setBakedConfigs({payload});</script>'
    return index_html.replace(script, injection, 1)


def build(scene_file, out_dir, snapshots=None, force=True):
    scene_file = os.path.abspath(scene_file)
    out_dir = os.path.abspath(out_dir)
    scene = read_json(scene_file)
    if scene is None:
        return {'ok': False, 'errors': [f'cannot read scene file: {scene_file}']}
    problems, info = validate(scene, os.path.dirname(scene_file), snapshots)
    if problems:
        return {'ok': False, 'errors': problems[:40], 'info': info}
    env = os.environ.copy()
    env['PYTHONUTF8'] = '1'
    env['PYTHONIOENCODING'] = 'utf-8'
    command = [sys.executable, os.path.join(TOOLS, 'scene.py'), scene_file, '-o', out_dir]
    if force:
        command.append('--force')
    done = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=180)
    log = (done.stdout or '') + (('\n[stderr]\n' + done.stderr) if done.stderr else '')
    if done.returncode != 0:
        return {'ok': False, 'errors': [line for line in log.splitlines() if line.strip()][-30:], 'log': log, 'info': info}
    index_html = os.path.join(out_dir, 'index.html')
    with open(index_html, encoding='utf-8') as f:
        html = f.read()
    html = inject_snapshots(html, snapshots)
    with open(index_html, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)
    timings = read_json(os.path.join(out_dir, 'timings.json'), {}) or {}
    result = {
        'ok': True, 'scene': scene.get('id'), 'output': os.path.relpath(out_dir, ROOT).replace('\\', '/'),
        'duration': timings.get('duration'), 'problems': [], 'warnings': [l for l in log.splitlines() if l.startswith('  !')],
        'snapshots': sorted(snapshots or {}), 'info': info, 'log': log[-8000:],
        'indexSha256': hashlib.sha256(html.encode('utf-8')).hexdigest(),
    }
    with open(os.path.join(out_dir, 'build.json'), 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene')
    parser.add_argument('-o', '--output')
    parser.add_argument('--snapshots', help='JSON file: {characterId: config}')
    parser.add_argument('--project', help='V2 project meta; its "snapshots" field is used')
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args()
    if args.project:
        project = read_json(args.project, {}) or {}
        snapshots = project.get('snapshots') or {}
    else:
        snapshots = read_json(args.snapshots, {}) if args.snapshots else {}
    scene = read_json(args.scene, {})
    problems, info = validate(scene, os.path.dirname(os.path.abspath(args.scene)), snapshots)
    if args.validate_only:
        print(json.dumps({'ok': not problems, 'problems': problems, 'info': info}, ensure_ascii=False, indent=2))
        sys.exit(0 if not problems else 1)
    out = args.output or os.path.join(os.path.dirname(os.path.abspath(args.scene)), scene.get('id', 'scene'))
    result = build(args.scene, out, snapshots)
    print(json.dumps({k: v for k, v in result.items() if k != 'log'}, ensure_ascii=False, indent=2))
    sys.exit(0 if result.get('ok') else 1)


if __name__ == '__main__':
    main()

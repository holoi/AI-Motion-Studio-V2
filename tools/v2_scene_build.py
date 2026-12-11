#!/usr/bin/env python3
"""Milestone 3 — validate + compile Scene JSON bằng chính tools/scene.py của upstream.

Không tạo schema riêng: chỉ kiểm tra trước các field mà compiler sẽ đọc, chèn snapshot
config của nhân vật vào composition đã sinh (VGCharacter.__setBakedConfigs), rồi ghi log.
Không đọc/eval JS từ JSON; asset id không hợp lệ là LỖI, không thay bằng mặc định.
"""
import argparse, copy, glob, hashlib, json, os, re, subprocess, sys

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
    'shape': {'headSize', 'bodyLength', 'bodyThickness', 'legLength', 'tailLength', 'tailCurl', 'earSize'},
}
CONTROL_STEPS = {
    'mark', 'express', 'face', 'lookAt', 'walk', 'enter', 'exit', 'idle', 'sit', 'sitDown', 'standUp',
    'kneel', 'ride', 'getOff', 'showSize', 'phoneUp', 'phoneDown', 'holdSign', 'show', 'toast', 'popup',
    'sleep', 'lieDown', 'unwell', 'sitInBox', 'scratchItch', 'comeOut', 'goIn', 'limp', 'tremble',
}
IDENT = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
IMAGE_EXT = ('.png', '.jpg', '.jpeg', '.svg')
SEATED_ACTIONS = {'sit', 'sitDown', 'kneel'}
RISE_ACTIONS = {'standUp', 'getOff'}
PROP_ACTIONS = {'showItem', 'hideItem', 'handOver', 'take'}

CAPTION_DEFAULTS = {
    'landscape': {
        'enabled': True, 'leftPercent': 50, 'widthPercent': 72, 'topPercent': None,
        # 5% = 54px at 1080p, clearing the declared 48px bottom safe margin.
        # The previous 4% (43px) put the caption box 5px inside the unsafe band.
        'bottomPercent': 5, 'fontSize': 44, 'color': '#f5f8fa', 'outline': True,
        'background': True, 'align': 'center', 'maxChars': 42, 'maxLines': 2,
        'padding': 10, 'cameraFill': 0.66, 'cameraCenterY': 0.45,
        'safeMargins': {'top': 60, 'right': 80, 'bottom': 48, 'left': 80},
    },
    'vertical': {
        # Stage 1B.3: moved below leg area for 1080x1920 portrait (QA 1B.2 evidence:
        # top 73% => y~1402-1493 overlapped calves; top 83% => y~1594-1667, above 180px safe bottom).
        # Portrait-only; landscape defaults unchanged.
        'enabled': True, 'leftPercent': 50, 'widthPercent': 86, 'topPercent': 83,
        'bottomPercent': None, 'fontSize': 46, 'color': '#f5f8fa', 'outline': True,
        'background': True, 'align': 'center', 'maxChars': 24, 'maxLines': 2,
        'padding': 8, 'cameraFill': 0.58, 'cameraCenterY': 0.38,
        'safeMargins': {'top': 96, 'right': 48, 'bottom': 180, 'left': 48},
    },
}

# 1280x720 leaves only ~63px between the floor line and the frame edge, so a
# full-width bottom caption covers feet. Keep this size in the centre gap between
# the two standard landscape marks and let it wrap to three lines instead.
COMPACT_LANDSCAPE_CAPTION = {
    'widthPercent': 24, 'fontSize': 30, 'padding': 8, 'maxLines': 3,
}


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
    # M5.8.1: Builder-authored anthropomorphic records resolve through the same
    # generic factory; the Scene compiler must accept them as person-rig assets.
    chars_dir = os.path.join(DATA, 'characters')
    for file in os.listdir(chars_dir) if os.path.isdir(chars_dir) else []:
        if not file.endswith('.json'):
            continue
        record = read_json(os.path.join(chars_dir, file), {}) or {}
        if record.get('id') and record.get('type') == 'anthropomorphic':
            people.add(record['id'])
    presets_dir = os.path.join(DATA, 'presets')
    if os.path.isdir(presets_dir):
        for file in os.listdir(presets_dir):
            if file.endswith('.json'):
                record = read_json(os.path.join(presets_dir, file), {}) or {}
                if record.get('id'):
                    people.add(record['id'])
    actions = set(catalog.get('personActions', [])) | set(catalog.get('combos', [])) | CONTROL_STEPS
    actions |= set(catalog.get('petActionIds', []))
    for row in catalog.get('demoRows', []):
        steps = row.get('steps') or []
        first = steps[0] if steps else None
        if isinstance(first, str): actions.add(first)
        elif isinstance(first, list) and first: actions.add(str(first[0]))
    props = set(catalog.get('props', []))
    return people, pets, actions, props, catalog


def animal_records():
    """Active custom animal records only (trash/ is never read as an asset)."""
    out = {}
    folder = os.path.join(DATA, 'characters')
    for file in sorted(glob.glob(os.path.join(folder, '*.json'))):
        record = read_json(file, {}) or {}
        if record.get('type') == 'animal' and record.get('id'):
            out[record['id']] = record
    return out


def normalise_animals(scene, snapshots=None):
    """Resolve `animal: <stable id>` to native `species + config snapshot`.

    No custom ID is ever passed to createPet(); unknown IDs are errors, never a fallback.
    """
    scene = copy.deepcopy(scene)
    problems, resolved = [], {}
    records = animal_records()
    snapshots = snapshots or {}
    for index, who in enumerate(scene.get('characters') or []):
        if not isinstance(who, dict) or not who.get('animal'):
            continue
        ident = who['animal']
        record = records.get(ident)
        if not record:
            problems.append(f'characters[{index}].animal: unknown animal record {ident!r}')
            continue
        species = record.get('baseSpecies')
        if species not in {p['id'] for p in (read_json(CATALOG, {}) or {}).get('pets', [])}:
            problems.append(f'characters[{index}].animal: invalid baseSpecies {species!r}')
            continue
        config = snapshots.get(ident) or record.get('config') or {}
        problems += [f'characters[{index}].animal: ' + p for p in validate_snapshot(config)]
        resolved[ident] = {'baseSpecies': species, 'config': config}
        who['species'] = species
        who['config'] = config
        who['baseSpecies'] = species
        del who['animal']
    return scene, problems, resolved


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


def caption_layout(scene, ui=None):
    """Trả layout phụ đề theo output canvas; project.ui.captionLayout được phép override."""
    height = int(scene.get('height', 1080) or 1080)
    vertical = height > int(scene.get('width', 1920) or 1920) * 1.2
    kind = 'vertical' if vertical else 'landscape'
    layout = copy.deepcopy(CAPTION_DEFAULTS[kind])
    if kind == 'landscape' and height <= 720:
        layout.update(COMPACT_LANDSCAPE_CAPTION)
    override = ((ui or {}).get('captionLayout') or {}) if isinstance(ui, dict) else {}
    if override and not isinstance(override, dict):
        override = {}
    for key, value in override.items():
        if key == 'safeMargins' and isinstance(value, dict):
            layout['safeMargins'].update({k: v for k, v in value.items() if k in layout['safeMargins']})
        elif key in layout:
            layout[key] = value
    layout['orientation'] = kind
    if not isinstance(layout.get('safeMargins'), dict):
        layout['safeMargins'] = dict(CAPTION_DEFAULTS[kind]['safeMargins'])
    return layout


def story_warnings(scene, rules=None):
    """Tách cảnh báo kỹ thuật (runtime stance/prop) khỏi hợp lý câu chuyện. Không sửa scene."""
    technical, story = [], []
    rules = rules if isinstance(rules, dict) else {}
    cast = [who for who in (scene.get('characters') or []) if isinstance(who, dict)]
    names = {who.get('name') for who in cast}
    by_name = {who.get('name'): who for who in cast}
    seated = {name: bool(by_name.get(name, {}).get('seated')) for name in names}
    shown = {name: bool(by_name.get(name, {}).get('holds')) and not by_name.get(name, {}).get('holdsHidden') for name in names}
    exited = set()
    expected_drinker = rules.get('drinker')

    turns = []
    for index, entry in enumerate(scene.get('script') or []):
        group = entry.get('together') if isinstance(entry, dict) and isinstance(entry.get('together'), list) else [entry]
        for turn in group:
            if isinstance(turn, dict):
                turns.append((index, turn))

    for index, turn in turns:
        where = f'script[{index}]'
        who = turn.get('who')
        steps = []
        for step in turn.get('do') or []:
            name = step[0] if isinstance(step, (list, tuple)) and step else (step if isinstance(step, str) else None)
            if isinstance(name, str):
                steps.append(name)
        if who not in names:
            continue
        if who in exited:
            technical.append(f'{where}.{who}: action after exit — runtime leaves the character hidden')
        for action in steps:
            if action in RISE_ACTIONS and not seated.get(who):
                technical.append(f'{where}.{who}: {action} requires a seated character (no prior sitDown/sit)')
            if action in SEATED_ACTIONS:
                seated[who] = True
            if action in RISE_ACTIONS:
                seated[who] = False
            if action == 'walk' and seated.get(who):
                technical.append(f'{where}.{who}: walk while seated — standUp first')
            if action in PROP_ACTIONS and not by_name[who].get('holds'):
                technical.append(f'{where}.{who}: {action} needs "holds" configured on the character')
            if action == 'showItem':
                shown[who] = True
            if action == 'hideItem':
                shown[who] = False
            if action == 'take':
                shown[who] = True
            if action == 'drink':
                if not shown.get(who):
                    technical.append(f'{where}.{who}: drink without a visible item — runtime performs a hand mime instead of holding a cup')
                if expected_drinker and who != expected_drinker:
                    story.append(f'{where}.{who}: drink conflicts with storyRules.drinker={expected_drinker!r}')
        if turn.get('exit'):
            exited.add(who)
    return technical, story


def apply_caption_layout(index_html, layout, width, height):
    """Post-process composition đã compile: chỉ CSS/camera/caption options, không đụng GSAP animation."""
    try:
        fontsize = max(18, min(120, int(layout.get('fontSize', 44))))
        padding = max(0, min(60, int(layout.get('padding', 10))))
        max_chars = max(8, min(200, int(layout.get('maxChars', 42))))
    except (TypeError, ValueError):
        fontsize, padding, max_chars = 44, 10, 42
    color = str(layout.get('color') or '#f5f8fa')
    if not re.fullmatch(r'#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?', color):
        color = '#f5f8fa'
    align = str(layout.get('align') or 'center')
    if align not in ('left', 'center', 'right'):
        align = 'center'
    vertical = layout.get('orientation') == 'vertical'
    if vertical:
        top = round(height * float(layout.get('topPercent', 73)) / 100)
        position = f'left: 50%; top: {top}px; bottom: auto; transform: translateX(-50%);'
    else:
        bottom = round(height * float(layout.get('bottomPercent', 4)) / 100)
        margins = layout.get('safeMargins') if isinstance(layout.get('safeMargins'), dict) else {}
        try:
            safe_bottom = float(margins.get('bottom') or 0)
        except (TypeError, ValueError):
            safe_bottom = 0
        bottom = max(bottom, round(safe_bottom))
        position = f'left: 50%; bottom: {bottom}px; top: auto; transform: translateX(-50%);'
    width_pct = max(20, min(98, float(layout.get('widthPercent', 88 if vertical else 72))))
    background = 'rgba(8, 12, 16, 0.78)' if layout.get('background') else 'transparent'
    outline = ('text-shadow: 0 2px 3px rgba(0,0,0,.95), 0 0 12px rgba(0,0,0,.85);'
               if layout.get('outline') else 'text-shadow: none;')
    display = 'display: none;' if layout.get('enabled') is False else ''
    declarations = (
        f'{display}position: absolute; {position} width: {width_pct:.2f}%; max-width: calc(100% - 24px); '
        f'padding: {padding}px {round(padding * 1.8)}px; border-radius: 14px; box-sizing: border-box; '
        f'overflow-wrap: anywhere; white-space: normal; background: {background}; color: {color}; '
        f'font: 600 {fontsize}px/1.25 system-ui, sans-serif; text-align: {align}; {outline} '
        f'pointer-events: none; opacity: 0; z-index: 5;'
    )
    html, count = re.subn(r'#caption\s*\{[^}]*\}', f'#caption {{ {declarations} }}', index_html, count=1)
    if not count:
        # scene.captions = false → compiler không sinh #caption; vẫn giữ camera layout.
        html = index_html
    if 'maxChars:' in html:
        html = re.sub(r'maxChars:\s*\d+', f'maxChars: {max_chars}', html, count=1)
    if 'centerY:' in html and layout.get('cameraCenterY') is not None:
        html = re.sub(r'centerY:\s*[0-9.]+', f'centerY: {float(layout["cameraCenterY"]):g}', html, count=1)
    if 'fill:' in html and layout.get('cameraFill') is not None:
        html = re.sub(r'fill:\s*[0-9.]+(?=, centerY|\s*\})', f'fill: {float(layout["cameraFill"]):g}', html, count=1)
    return html


def validate(scene, base_dir=None, snapshots=None):
    """Trả (problems, info). Không sửa scene, không thay thế id không hợp lệ."""
    resolved = {}
    if isinstance(scene, dict):
        scene, animal_problems, resolved = normalise_animals(scene, snapshots)
    else:
        animal_problems = []
    problems, info = list(animal_problems), {'customAnimals': resolved}
    base_dir = base_dir or SCENES
    if not isinstance(scene, dict):
        return ['scene must be a JSON object'] + problems, info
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

    voiceover = scene.get('voiceover')
    if voiceover is not None:
        if not isinstance(voiceover, list):
            problems.append('voiceover: must be a list of narration cues')
        else:
            seen_vo = set()
            for index, cue in enumerate(voiceover):
                where = f'voiceover[{index}]'
                if not isinstance(cue, dict):
                    problems.append(f'{where}: must be an object'); continue
                unknown = set(cue) - set(upstream.VOICEOVER_KEYS)
                if unknown: problems.append(f'{where}: unknown key(s) ' + ', '.join(sorted(unknown)))
                ident = str(cue.get('id') or index)
                if ident in seen_vo: problems.append(f'{where}: duplicate voice-over id {ident!r}')
                seen_vo.add(ident)
                if isinstance(cue.get('at'), bool) or not isinstance(cue.get('at'), (int, float)) or cue['at'] < 0:
                    problems.append(f'{where}.at: must be a non-negative number')
                if not isinstance(cue.get('text'), str) or not cue['text'].strip():
                    problems.append(f'{where}.text: narration text is required')
                if not isinstance(cue.get('audio'), str) or not os.path.isfile(os.path.join(base_dir, cue['audio'])):
                    problems.append(f'{where}.audio: file not found: {cue.get("audio")!r}')
                if cue.get('character') is not None and cue['character'] not in names:
                    problems.append(f'{where}.character: unknown instance {cue["character"]!r}')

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
    for timing_key in ('gap', 'leadIn', 'stepGap'):
        if scene.get(timing_key) is not None and (isinstance(scene[timing_key], bool) or not isinstance(scene[timing_key], (int, float)) or scene[timing_key] < 0):
            problems.append(f'{timing_key}: must be a non-negative number')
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


def build(scene_file, out_dir, snapshots=None, ui=None, force=True):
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
    normalised = normalise_animals(scene, snapshots)[0]
    compile_file = scene_file
    if normalised != scene:
        compile_file = scene_file + '.m53-normalized.json'
        with open(compile_file, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(normalised, f, ensure_ascii=False, indent=2)
            f.write('\n')
    command = [sys.executable, os.path.join(TOOLS, 'scene.py'), compile_file, '-o', out_dir]
    if force:
        command.append('--force')
    try:
        done = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=180)
    finally:
        if compile_file != scene_file and os.path.isfile(compile_file):
            os.remove(compile_file)
    log = (done.stdout or '') + (('\n[stderr]\n' + done.stderr) if done.stderr else '')
    if done.returncode != 0:
        return {'ok': False, 'errors': [line for line in log.splitlines() if line.strip()][-30:], 'log': log, 'info': info}
    index_html = os.path.join(out_dir, 'index.html')
    with open(index_html, encoding='utf-8') as f:
        html = f.read()
    html = inject_snapshots(html, snapshots)
    layout = caption_layout(scene, ui)
    html = apply_caption_layout(html, layout, int(scene.get('width', 1920)), int(scene.get('height', 1080)))
    with open(index_html, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)
    timings = read_json(os.path.join(out_dir, 'timings.json'), {}) or {}
    raw_duration = re.search(r'(?:window\.)?__sceneTimings\s*=\s*\{\s*duration:\s*[0-9.]+,\s*rawTimelineDuration:\s*([0-9.]+)', html)
    technical, story = story_warnings(scene, (ui or {}).get('storyRules'))
    try:
        output_label = os.path.relpath(out_dir, ROOT).replace('\\', '/')
    except ValueError:
        output_label = out_dir.replace('\\', '/')
    result = {
        'ok': True, 'scene': scene.get('id'), 'output': output_label,
        'duration': timings.get('duration'),
        'timelineDuration': timings.get('duration'), 'durationSource': 'timings.json / composition data-duration',
        'rawTimelineDuration': float(raw_duration.group(1)) if raw_duration else None,
        'boundary': timings.get('boundary') or None,
        'captionLayout': layout,
        'problems': [],
        'warnings': [l for l in log.splitlines() if l.startswith('  !')] + technical,
        'storyWarnings': story,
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
        ui = project.get('ui') or {}
    else:
        snapshots = read_json(args.snapshots, {}) if args.snapshots else {}
        ui = {}
    scene = read_json(args.scene, {})
    problems, info = validate(scene, os.path.dirname(os.path.abspath(args.scene)), snapshots)
    if args.validate_only:
        technical, story = story_warnings(scene, (ui or {}).get('storyRules'))
        info = dict(info, technicalWarnings=technical, storyWarnings=story)
        print(json.dumps({'ok': not problems, 'problems': problems, 'info': info}, ensure_ascii=False, indent=2))
        sys.exit(0 if not problems else 1)
    out = args.output or os.path.join(os.path.dirname(os.path.abspath(args.scene)), scene.get('id', 'scene'))
    result = build(args.scene, out, snapshots, ui)
    print(json.dumps({k: v for k, v in result.items() if k != 'log'}, ensure_ascii=False, indent=2))
    sys.exit(0 if result.get('ok') else 1)


if __name__ == '__main__':
    main()

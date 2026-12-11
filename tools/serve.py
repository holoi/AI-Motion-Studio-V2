#!/usr/bin/env python3
"""Server dev cho studio, V2 Character/Asset Studio và các trang kiểm tra.

    python3 tools/serve.py            # http://127.0.0.1:8300/studio/
    python3 tools/serve.py 8400
    python3 tools/serve.py 8400 --mount=/duong/dan/project     # phục vụ thư mục ấy ở /__project/

Khác `python3 -m http.server` ở hai điểm, cả hai đều từng gây lỗi khó lần:
  • Luôn gửi `Cache-Control: no-store`.
  • Nhận `POST /api/character/config/<id>` — nút Lưu của studio gốc — và ghi
    `configs/<id>.json`.

Milestone 2 bổ sung API JSON filesystem cho dữ liệu nhân vật V2. Mọi ghi đều
qua atomic replace, ID/đường dẫn bị kiểm soát chặt, và không đọc/thực thi JS.
Milestone 3 thêm API Scene/Background/Render job; route Milestone 2 giữ nguyên.
Chỉ nghe trên 127.0.0.1.
"""
import base64, functools, glob, http.server, json, os, re, shutil, subprocess, sys, threading, time, urllib.parse
import m5_voice_proxy
import m5_storage_manager
import m4_storage_lifecycle
import m5_projects
import m5_dialogue
import m5_voice_registry

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
CONG = int(ARGS[0]) if ARGS else 8300
MOUNT = next((os.path.abspath(a.split('=', 1)[1]) for a in sys.argv[1:] if a.startswith('--mount=')), None)
MOUNT_PREFIX = '/__project/'

V2_DATA = os.path.join(GOC, 'v2', 'data', 'characters')
V2_TRASH = os.path.join(V2_DATA, 'trash')
V2_THUMBS = os.path.join(V2_DATA, 'thumbs')
V2_PRESETS = os.path.join(GOC, 'v2', 'data', 'presets')
CONFIGS = os.path.join(GOC, 'configs')
# Milestone 3 — dữ liệu người dùng tách khỏi upstream; mọi đường dẫn đều nằm trong GOC.
V2_SCENES = os.path.join(GOC, 'v2', 'data', 'scenes')
V2_BACKGROUNDS = os.path.join(GOC, 'v2', 'data', 'backgrounds')
V2_UPLOADS = os.path.join(V2_BACKGROUNDS, 'uploads')
V2_COMPOSITIONS = os.path.join(GOC, 'v2', 'scenes')
V2_OUTPUT = os.path.join(GOC, 'v2', 'output')
V2_JOBS = os.path.join(GOC, 'v2', 'render', 'jobs')
ID_RE = re.compile(r'^[a-z][a-z0-9_]{0,63}$')
SCENE_ID_RE = re.compile(r'^[a-z][a-z0-9_-]{0,63}$')
OUTPUT_RE = re.compile(r'^v2/output/[A-Za-z0-9][A-Za-z0-9_-]{0,63}\.mp4$')
HEX_RE = re.compile(r'^#(?:[0-9a-f]{3}|[0-9a-f]{6})$', re.I)
LOCK = threading.Lock()
JOBS = {}
RENDER_TIMEOUT = 900
COMPILE_TIMEOUT = 900

COLOR_KEYS = {'skin', 'skinShadow', 'hair', 'hairHighlight', 'top', 'topShadow', 'trousers', 'shoes', 'iris', 'lips',
              'cheeks', 'accent', 'outline', 'lineStroke', 'brows', 'mouthInside', 'tongue', 'teeth', 'hat', 'hatHighlight',
              'innerShirt', 'stethoscope', 'buttons', 'tie', 'drawstrings', 'fur', 'furLight', 'furDark', 'stripes', 'nose',
              'collar', 'tag', 'earInner', 'patches', 'skirt'}
PET_SHAPE_KEYS = {'headSize', 'bodyLength', 'bodyThickness', 'legLength', 'tailLength', 'tailCurl', 'earSize'}
PET_SHAPE_RANGES = {
    'headSize': (0.7, 1.4), 'bodyLength': (0.7, 1.5), 'bodyThickness': (0.7, 1.4),
    'legLength': (0.6, 1.5), 'tailLength': (0.3, 1.8), 'tailCurl': (-1, 1), 'earSize': (0.6, 1.6),
}
PET_COLOR_KEYS = {'fur', 'furLight', 'furDark', 'stripes', 'nose', 'collar', 'tag', 'earInner', 'patches', 'iris'}
PET_WEAR = {'cone', 'bandage'}
ANIMAL_CONFIG_GROUPS = {'colors': COLOR_KEYS, 'shape': PET_SHAPE_KEYS}
CONFIG_GROUPS = {
    'colors': COLOR_KEYS,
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
HAND_SHAPES = {'relaxed', 'fist', 'thumb', 'point'}
DEFINITION_KEYS = {'outfit', 'body', 'hair', 'hat', 'backHair', 'stoop', 'skirt', 'faceShape', 'brows', 'restPose',
                   'colors', 'beard', 'faceExtras', 'heldItemR'}
OUTFITS = {'scrubs', 'pawTunic', 'coat', 'plainCoat', 'tee', 'shirt', 'dress', 'hoodie', 'suit'}
BODIES = {'child', 'teen', 'adult', 'tall', 'stocky'}
HAIRS = {'crop', 'sidePart', 'bob', 'long', 'ponytail', 'bun', 'pigtails', 'curly', 'spiky', 'tufts', 'bald'}
PARTS = {'roundGlasses', 'shortBeard', 'moustache', 'wrinkles', 'apronBib', 'cup', 'clipboard', 'phone', 'syringe',
         'pills', 'leash', 'bag', 'card', 'stampcard', 'cash'}
FACE_EXTRAS = {'roundGlasses', 'wrinkles', 'apronBib'}
# M5.4 — character type is metadata DISTINCT from rig family. Only families that the
# shipping runtime actually implements may be persisted as supported characters.
CHARACTER_TYPES = {'human': 'humanoid', 'animal': 'quadruped', 'anthropomorphic': 'humanoid_compatible'}
UNSUPPORTED_TYPES = {}
ANTHRO_PROFILES = {'capybara'}
RECORD_KEYS = {'id', 'name', 'type', 'characterType', 'rigFamily', 'runtimeRequirements', 'base', 'baseSpecies',
               'configVersion', 'wear', 'group', 'reviewStatus', 'source', 'license', 'createdAt', 'updatedAt',
               'version', 'thumbnail', 'definition', 'config', 'geometryProfile'}


def atomic_write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    os.replace(tmp, path)


def atomic_write_bytes(path, raw):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(raw)
    os.replace(tmp, path)


def read_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def reserved_ids():
    catalog = read_json(os.path.join(GOC, 'docs', 'qa', 'runtime-catalog.json'), {}) or {}
    ids = set(catalog.get('people', {})) | set(catalog.get('pets', {}))
    for path in glob.glob(os.path.join(V2_PRESETS, '*.json')):
        item = read_json(path, {}) or {}
        if item.get('id'):
            ids.add(item['id'])
    return ids


def known_pets():
    catalog = read_json(os.path.join(GOC, 'docs', 'qa', 'runtime-catalog.json'), {}) or {}
    return set(catalog.get('pets', {}))


def validate_config(config, label='config', kind='person'):
    problems = []
    if config is None:
        return problems
    if not isinstance(config, dict):
        return [f'{label} must be an object']
    groups = ANIMAL_CONFIG_GROUPS if kind == 'animal' else CONFIG_GROUPS
    for group, value in config.items():
        if group not in groups:
            problems.append(f'{label}.{group}: unsupported group')
            continue
        if not isinstance(value, dict):
            problems.append(f'{label}.{group}: must be an object')
            continue
        for key, v in value.items():
            if key not in groups[group] or (kind == 'animal' and group == 'colors' and key not in PET_COLOR_KEYS):
                problems.append(f'{label}.{group}.{key}: unsupported key')
            elif group == 'colors':
                if not isinstance(v, str) or not HEX_RE.match(v):
                    problems.append(f'{label}.colors.{key}: must be hex')
            elif group == 'restPose':
                if key in ('handL', 'handR'):
                    if v not in HAND_SHAPES:
                        problems.append(f'{label}.restPose.{key}: bad hand shape')
                elif not isinstance(v, (int, float)) or isinstance(v, bool):
                    problems.append(f'{label}.restPose.{key}: must be a number')
            elif not isinstance(v, (int, float)) or isinstance(v, bool):
                problems.append(f'{label}.{group}.{key}: must be a number')
            elif kind == 'animal' and group == 'shape':
                low, high = PET_SHAPE_RANGES.get(key, (None, None))
                if (low is not None and not low <= v <= high):
                    problems.append(f'{label}.shape.{key}: must be between {low} and {high}')
    return problems


def validate_definition(definition, label='definition'):
    problems = []
    if definition is None:
        return problems
    if not isinstance(definition, dict):
        return [f'{label} must be an object']
    for key in definition:
        if key not in DEFINITION_KEYS:
            problems.append(f'{label}.{key}: unsupported key')
    if definition.get('outfit') and definition['outfit'] not in OUTFITS:
        problems.append(f'{label}.outfit: unknown value')
    if definition.get('body') and definition['body'] not in BODIES:
        problems.append(f'{label}.body: unknown value')
    if definition.get('hair') and definition['hair'] not in HAIRS:
        problems.append(f'{label}.hair: unknown value')
    if definition.get('hat') is not None and not isinstance(definition['hat'], bool):
        problems.append(f'{label}.hat: must be true/false')
    if definition.get('backHair') not in (None, 'full', 'low', 'none'):
        problems.append(f'{label}.backHair: bad value')
    if definition.get('beard') and definition['beard'] not in PARTS:
        problems.append(f'{label}.beard: unknown value')
    if definition.get('heldItemR') and definition['heldItemR'] not in PARTS:
        problems.append(f'{label}.heldItemR: unknown value')
    extras = definition.get('faceExtras')
    if extras is not None:
        if not isinstance(extras, list) or any(x not in FACE_EXTRAS for x in extras):
            problems.append(f'{label}.faceExtras: unsupported list')
    if definition.get('colors') is not None:
        problems += validate_config({'colors': definition['colors']}, f'{label}.colors')
    for group in ('faceShape', 'brows', 'restPose'):
        if definition.get(group) is not None:
            problems += validate_config({group: definition[group]}, f'{label}.{group}')
    if definition.get('stoop') is not None and not isinstance(definition['stoop'], (int, float)):
        problems.append(f'{label}.stoop: must be a number')
    skirt = definition.get('skirt')
    if skirt is not None:
        if not isinstance(skirt, dict) or set(skirt) - {'kind', 'length', 'flare'} or skirt.get('kind') not in ('skirt', 'apron'):
            problems.append(f'{label}.skirt: bad definition')
    return problems


def validate_record(record, creating=False):
    problems = []
    if not isinstance(record, dict):
        return ['record must be an object']
    problems += [f'record.{k}: unsupported field' for k in record if k not in RECORD_KEYS]
    ident = record.get('id')
    if creating and not ident:
        pass
    elif not ID_RE.match(ident or ''):
        problems.append('record.id: use lowercase letters, digits and underscore')
    elif ident in reserved_ids():
        problems.append('record.id: reserved upstream/preset id')
    if not isinstance(record.get('name'), str) or not record['name'].strip():
        problems.append('record.name: required')
    kind = record.get('type', 'human')
    if kind not in CHARACTER_TYPES:
        problems.append(f'record.type: must be one of {", ".join(sorted(CHARACTER_TYPES))}')
    ctype = record.get('characterType', kind)
    if ctype in UNSUPPORTED_TYPES:
        problems.append(f'record.characterType: {ctype} is {UNSUPPORTED_TYPES[ctype]} — no production rig exists')
    elif ctype not in CHARACTER_TYPES:
        problems.append('record.characterType: must be human or animal')
    elif ctype != kind:
        problems.append('record.characterType: must agree with record.type')
    expected_family = CHARACTER_TYPES.get(ctype)
    if expected_family and record.get('rigFamily') not in (None, expected_family):
        problems.append(f'record.rigFamily: {ctype} requires {expected_family} in runtime 0.81.0')
    if kind == 'animal':
        if record.get('baseSpecies') not in known_pets():
            problems.append('record.baseSpecies: unknown native pet species')
        if record.get('configVersion') is not None and (isinstance(record['configVersion'], bool) or not isinstance(record['configVersion'], int)):
            problems.append('record.configVersion: must be an integer')
        wear = record.get('wear')
        if wear is not None and (not isinstance(wear, list) or any(w not in PET_WEAR for w in wear)):
            problems.append('record.wear: only cone and bandage are supported')
        if record.get('definition'):
            problems.append('record.definition: animal records use baseSpecies + config only')
    elif kind == 'anthropomorphic':
        profile = record.get('geometryProfile')
        if profile not in ANTHRO_PROFILES:
            problems.append(f'record.geometryProfile: only {", ".join(sorted(ANTHRO_PROFILES))} has a verified runtime factory')
        if record.get('baseSpecies'):
            problems.append('record.baseSpecies: anthropomorphic records use geometryProfile, not a quadruped species')
        if record.get('definition'):
            problems.append('record.definition: anthropomorphic records use geometryProfile + config only')
    elif creating:
        problems += validate_definition(record.get('definition'), 'record.definition')
    problems += validate_config(record.get('config'), 'record.config', kind)
    return problems


def rebuild_runtime():
    env = os.environ.copy()
    env['PYTHONUTF8'] = '1'
    env['PYTHONIOENCODING'] = 'utf-8'
    steps = [(sys.executable, 'v2_generate_characters.py'), (sys.executable, 'build.py'), ('node', 'v2_catalog.js')]
    for program, script in steps:
        try:
            done = subprocess.run([program, os.path.join(GOC, 'tools', script)], cwd=GOC,
                                  capture_output=True, text=True, env=env, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as error:
            return False, f'{script}: {error}'
        if done.returncode != 0:
            return False, (done.stderr.strip() or done.stdout.strip() or script)[-1200:]
    return True, ''


# ────────────────────────── Milestone 3: Scene / Render ──────────────────────────

def scene_tool():
    module_dir = os.path.dirname(os.path.abspath(__file__))
    if module_dir not in sys.path:
        sys.path.insert(0, module_dir)
    import v2_scene_build
    return v2_scene_build


def director_tool():
    module_dir = os.path.dirname(os.path.abspath(__file__))
    if module_dir not in sys.path:
        sys.path.insert(0, module_dir)
    import v2_director
    return v2_director


def director_render_worker(job_id, ident, force=False):
    job = job_of(job_id) or {'id': job_id}
    log_file = os.path.join(V2_JOBS, job_id + '.log')
    os.makedirs(V2_JOBS, exist_ok=True)
    job.update({'status': 'running', 'progress': 0, 'scene': ident, 'phase': 'starting',
                'currentScene': None, 'scenesDone': 0, 'startedAt': time.time(),
                'logTail': [], 'cancelRequested': False, 'log': os.path.relpath(log_file, GOC).replace(os.sep, '/')})
    write_job(job)

    def progress(value, info=None):
        live = job_of(job_id) or job
        live['progress'] = int(value)
        if isinstance(info, dict):
            for key in ('phase', 'currentScene', 'scenesDone', 'totalScenes'):
                if key in info:
                    live[key] = info[key]
        write_job(live)

    def log(message):
        live = job_of(job_id) or job
        tail = list(live.get('logTail') or [])
        tail.append(str(message))
        live['logTail'] = tail[-30:]
        write_job(live)
        with open(log_file, 'a', encoding='utf-8', errors='replace') as handle:
            handle.write(str(message) + '\n')

    def register(proc):
        with LOCK:
            getattr(stop_process, 'procs', {})[job_id] = proc
        live = job_of(job_id) or job
        live['pid'] = proc.pid
        write_job(live)

    def cancelled():
        return bool((job_of(job_id) or {}).get('cancelRequested'))

    try:
        result, error = director_tool().render_project(ident, progress=progress, log=log,
                                                        register=register, cancelled=cancelled,
                                                        force=force)
        live = job_of(job_id) or job
        if error == 'cancelled':
            live['status'] = 'cancelled'
        elif error:
            live['status'], live['error'] = 'error', str(error)[:800]
        elif result and result.get('ok'):
            live['status'], live['progress'] = 'done', 100
            live['output'] = result.get('output')
            live['verify'] = result.get('verify')
            for key in ('fingerprint', 'revision', 'outputSha256', 'outputBytes', 'compileFingerprint'):
                if key in result:
                    live[key] = result[key]
        else:
            live['status'] = 'error'
            live['error'] = '; '.join((result or {}).get('errors', ['render failed']))[:800]
        if cancelled():
            live['status'] = 'cancelled'
    except Exception as error:
        live = job_of(job_id) or job
        live['status'], live['error'] = 'error', str(error)[:800]
        live['phase'] = 'error'
        log(f'render worker error: {type(error).__name__}: {error}')
    finally:
        stop_process(job_id)
        live = job_of(job_id) or job
        # Maintenance 04: cleanup status is separate from render status. A cleanup
        # error must never rewrite RENDER_STATUS recorded above.
        try:
            lifecycle = m4_storage_lifecycle.render_finish_for_job(
                GOC, ident, live.get('status') or 'error', live)
            live['renderCleanup'] = lifecycle
            log(f"render cleanup: {lifecycle.get('CLEANUP_STATUS')}")
        except Exception as error:
            live['renderCleanup'] = {'CLEANUP_STATUS': 'CLEANUP_FAILED', 'error': str(error)[:400]}
            log(f'render cleanup failed: {type(error).__name__}: {error}')
        live['finishedAt'] = time.time()
        write_job(live)


def director_compile_worker(job_id, ident, plan, force=False):
    """Async Compile job: persisted phase, scene count, log tail and safe cancel."""
    job = job_of(job_id) or {'id': job_id}
    log_file = os.path.join(V2_JOBS, job_id + '.log')
    os.makedirs(V2_JOBS, exist_ok=True)
    total = len((plan or {}).get('scenes') or [])
    job.update({'kind': 'compile', 'status': 'running', 'progress': 0, 'scene': ident,
                'phase': 'starting', 'currentScene': None, 'scenesDone': 0, 'totalScenes': total,
                'startedAt': time.time(), 'cancelRequested': False, 'logTail': [],
                'log': os.path.relpath(log_file, GOC).replace(os.sep, '/')})
    write_job(job)

    def progress(value, info=None):
        live = job_of(job_id) or job
        live['progress'] = int(max(0, min(100, value)))
        if isinstance(info, dict):
            for key in ('phase', 'currentScene', 'currentSegment', 'scenesDone', 'totalScenes'):
                if key in info:
                    live[key] = info[key]
        write_job(live)

    def log(message):
        live = job_of(job_id) or job
        tail = list(live.get('logTail') or [])
        tail.append(str(message))
        live['logTail'] = tail[-30:]
        write_job(live)
        with open(log_file, 'a', encoding='utf-8', errors='replace') as handle:
            handle.write(str(message) + '\n')

    def cancelled():
        return bool((job_of(job_id) or {}).get('cancelRequested'))

    try:
        result, error = director_tool().compile_project(
            ident, plan, progress=progress, log=log, cancelled=cancelled,
            timeout=COMPILE_TIMEOUT, force=force)
        live = job_of(job_id) or job
        result = result or {}
        if cancelled() or result.get('cancelled'):
            live['status'] = 'cancelled'
        elif result.get('timeout'):
            live['status'] = 'timeout'
        elif error:
            live['status'], live['error'] = 'error', str(error)[:800]
        elif result.get('ok'):
            live['status'], live['progress'] = 'done', 100
            live['phase'] = 'done'
            live['result'] = {'ok': True, 'cached': bool(result.get('cached')), 'force': bool(force),
                              'sceneCount': len(result.get('scenes') or []),
                              'duration': result.get('duration'),
                              'fingerprint': result.get('fingerprint'),
                              'sync': (result.get('sync') or {}).get('status')}
        else:
            live['status'] = 'error'
            live['error'] = '; '.join(result.get('errors') or ['compile failed'])[:800]
        if cancelled():
            live['status'] = 'cancelled'
    except Exception as error:
        # Any worker crash must become a visible terminal job; never leave a
        # silent "running" job after the thread has already exited.
        live = job_of(job_id) or job
        live['status'], live['error'] = 'error', str(error)[:800]
        live['phase'] = 'error'
        log(f'compile worker error: {type(error).__name__}: {error}')
    finally:
        live = job_of(job_id) or job
        live['finishedAt'] = time.time()
        write_job(live)


def compile_jobs_for(ident, active_only=False):
    ids = set(JOBS)
    if os.path.isdir(V2_JOBS):
        ids.update(os.path.splitext(name)[0] for name in os.listdir(V2_JOBS) if name.endswith('.json'))
    found = []
    for job_id in ids:
        if not re.fullmatch(r'[a-z0-9]{1,24}', job_id):
            continue
        job = job_of(job_id)
        if not job or job.get('kind') != 'compile' or job.get('scene') != ident:
            continue
        if active_only and job.get('status') not in ('queued', 'running'):
            continue
        started = float(job.get('startedAt') or 0)
        if active_only and started and time.time() - started > COMPILE_TIMEOUT + 120:
            continue
        found.append(job)
    return sorted(found, key=lambda item: float(item.get('startedAt') or 0), reverse=True)


def director_project_detail(ident):
    tool = director_tool()
    project = tool.load_project(ident)
    if project is None:
        return None
    base = tool.project_dir(ident)
    detail = dict(project)
    for name, key in (('context.json', 'context'), ('plan.json', 'plan'),
                      ('validation.json', 'validation'), ('compile.json', 'compile'),
                      ('sync.json', 'sync'), ('render.json', 'render')):
        detail[key] = read_json(os.path.join(base, name))
    detail['instructions'] = None
    path = os.path.join(base, 'instructions.md')
    if os.path.isfile(path):
        detail['instructions'] = open(path, encoding='utf-8').read()
    detail['files'] = sorted(os.path.relpath(os.path.join(root, name), GOC).replace(os.sep, '/')
                             for root, _, names in os.walk(base) for name in names)
    detail['renderStatus'] = tool.render_output_status(ident)
    # The raw render report stays auditable, but only a byte-validated report
    # may drive the UI's green "rendered" state.
    status = detail['renderStatus']
    if isinstance(detail.get('render'), dict) and status.get('status') != 'current':
        detail['render'] = dict(detail['render'])
        detail['render']['ok'] = False
        detail['render']['status'] = status.get('status')
        detail['render']['statusReason'] = status.get('reason')
    return detail


def project_path(ident):
    return os.path.join(V2_SCENES, ident + '.project.json')


def scene_path(ident):
    return os.path.join(V2_COMPOSITIONS, ident + '.json')


def composition_path(ident):
    return os.path.join(V2_COMPOSITIONS, ident)


def read_project(ident):
    return read_json(project_path(ident))


def save_project(payload):
    """Trả (project, error). Ghi scene JSON và project meta cùng lúc, atomic."""
    if not isinstance(payload, dict):
        return None, 'project must be an object'
    ident = payload.get('id')
    if not isinstance(ident, str) or not SCENE_ID_RE.fullmatch(ident):
        return None, 'id: use lowercase letters, digits, underscore or hyphen'
    scene = payload.get('scene')
    snapshots = payload.get('snapshots') or {}
    if not isinstance(snapshots, dict):
        return None, 'snapshots must be an object'
    problems, info = scene_tool().validate(scene, V2_COMPOSITIONS, snapshots)
    if problems:
        return None, '; '.join(problems[:12])
    name = payload.get('name') or ident
    if not isinstance(name, str) or not name.strip() or len(name) > 120:
        return None, 'name: required, at most 120 characters'
    old = read_project(ident) or {}
    project = {
        'id': ident, 'name': name.strip(),
        'version': int(old.get('version') or 0) + 1,
        'updatedAt': __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(timespec='seconds'),
        'sceneFile': f'v2/scenes/{ident}.json', 'scene': scene, 'snapshots': snapshots,
        'ui': payload.get('ui') if isinstance(payload.get('ui'), dict) else (old.get('ui') or {}),
    }
    with LOCK:
        atomic_write(scene_path(ident), json.dumps(scene, ensure_ascii=False, indent=2) + '\n')
        atomic_write(project_path(ident), json.dumps(project, ensure_ascii=False, indent=2) + '\n')
    return project, None


def job_path(job_id):
    return os.path.join(V2_JOBS, job_id + '.json')


def write_job(job, locked=False):
    """Ghi job; `locked=True` chỉ dùng khi caller đã giữ LOCK (tránh deadlock)."""
    if not locked:
        with LOCK:
            write_job(job, True)
        return
    atomic_write(job_path(job['id']), json.dumps(job, ensure_ascii=False, indent=2) + '\n')
    JOBS[job['id']] = job


def job_of(job_id):
    if not isinstance(job_id, str) or not re.fullmatch(r'[a-z0-9]{1,24}', job_id):
        return None
    path = job_path(job_id)
    # The in-memory map is a cache, not the source of truth: a removed job file
    # must not resurrect a stale terminal job (e.g. a resumed "done" compile).
    cached = JOBS.get(job_id)
    if cached is not None and os.path.isfile(path):
        return cached
    if cached is not None:
        JOBS.pop(job_id, None)
    return read_json(path)


def stop_process(job_id):
    """Chỉ dừng đúng process tree của render job này; không kill theo tên phần mềm."""
    with LOCK:
        procs = getattr(stop_process, 'procs', {})
        proc = procs.get(job_id)
        if proc is not None and proc.poll() is not None:
            procs.pop(job_id, None)
            proc = None
    # Nếu worker chưa kịp đăng handle (hoặc server đã restart), vẫn chỉ dùng PID
    # đã ghi trong job này — không bao giờ kill theo tên tiến trình.
    pid = proc.pid if proc is not None else (job_of(job_id) or {}).get('pid')
    if not isinstance(pid, int) or pid <= 0 or pid == os.getpid():
        return False
    killed, detail = False, ''
    try:
        if os.name == 'nt':
            done = subprocess.run(['taskkill', '/PID', str(pid), '/T', '/F'],
                                  capture_output=True, text=True, timeout=20)
            detail = (done.stdout or done.stderr or '').strip()[-600:]
            killed = done.returncode == 0 or 'not found' in detail.lower()
        else:
            if proc is not None:
                proc.terminate()
            else:
                os.kill(pid, 15)
            killed = True
        if proc is not None:
            try:
                proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                pass
            killed = killed or proc.poll() is not None
        elif os.name == 'nt':
            check = subprocess.run(['tasklist', '/FI', f'PID eq {pid}'],
                                   capture_output=True, text=True, timeout=10)
            killed = killed and str(pid) not in check.stdout
    except (OSError, subprocess.TimeoutExpired) as error:
        detail = (detail + ' | ' + str(error))[-600:]
    with LOCK:
        getattr(stop_process, 'procs', {}).pop(job_id, None)
        job = job_of(job_id)
        if job is not None:
            job['cancelKill'] = {'pid': pid, 'killed': killed, 'detail': detail}
            write_job(job, True)
    return killed


def request_cancel(job_id):
    """Đánh dấu cancel dưới LOCK để worker và HTTP handler cùng thấy một trạng thái."""
    with LOCK:
        job = JOBS.get(job_id) or read_json(job_path(job_id))
        if job is None:
            return None, False
        if job.get('status') not in ('done', 'error', 'timeout', 'cancelled'):
            job['cancelRequested'] = True
            write_job(job, True)
        terminal = job.get('status') in ('done', 'error', 'timeout', 'cancelled')
    return job, not terminal and stop_process(job_id)


def render_worker(job_id, ident, out_abs):
    job = job_of(job_id) or {'id': job_id}
    log_file = os.path.join(V2_JOBS, job_id + '.log')
    os.makedirs(V2_JOBS, exist_ok=True)
    comp = os.path.relpath(composition_path(ident), GOC).replace(os.sep, '/')
    out = os.path.relpath(out_abs, GOC).replace(os.sep, '/')
    # Dữ liệu đã validate đi qua ENV; cmd.exe chỉ mở biến, không nối chuỗi từ payload.
    env = os.environ.copy()
    env.update({'HF_SCENE': comp, 'HF_OUTPUT': out, 'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8'})
    if os.name == 'nt':
        env['HF_BAT'] = os.path.join(GOC, 'env-v2.bat')
        env['HF_ROOT'] = GOC
        command = ('call "%HF_BAT%" && cd /d "%HF_ROOT%" && '
                   'call npx.cmd --offline hyperframes@0.9.52 render "%HF_SCENE%" -o "%HF_OUTPUT%" --fps 30 --strict')
    else:
        command = ['npx', '--offline', 'hyperframes@0.9.52', 'render', comp,
                   '-o', out, '--fps', '30', '--strict']
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    started = time.time()
    job.update({'status': 'running', 'progress': 5, 'startedAt': started, 'command': command,
                'pid': None, 'cancelRequested': False})
    write_job(job)
    tail, last_pos = [], 0
    try:
        with open(log_file, 'w', encoding='utf-8', errors='replace') as handle:
            proc = subprocess.Popen(command, cwd=GOC, shell=(os.name == 'nt'), env=env,
                                    stdout=handle, stderr=subprocess.STDOUT, text=True,
                                    encoding='utf-8', errors='replace', bufsize=1)
            with LOCK:
                getattr(stop_process, 'procs', {})[job_id] = proc
            job['pid'] = proc.pid
            write_job(job)
            while True:
                return_code = proc.poll()
                handle.flush()
                with open(log_file, encoding='utf-8', errors='replace') as reader:
                    reader.seek(last_pos)
                    chunk = reader.read()
                    last_pos = reader.tell()
                for line in chunk.splitlines():
                    tail.append(line.rstrip())
                    if len(tail) > 24:
                        tail.pop(0)
                    progress = re.search(r'@hf-progress.*?"pct"\s*:\s*(\d+)', line)
                    capture = re.search(r'Capturing frame (\d+)/(\d+)', line)
                    if progress:
                        job['progress'] = max(int(job.get('progress') or 0), min(100, int(progress.group(1))))
                    elif capture:
                        job['progress'] = 25 + round(60 * int(capture.group(1)) / max(1, int(capture.group(2))))
                job['logTail'] = tail
                live = job_of(job_id) or {}
                timed_out = (time.time() - started) > RENDER_TIMEOUT
                if return_code is None and (live.get('cancelRequested') or timed_out):
                    job['status'] = 'timeout' if timed_out else 'cancelled'
                    job['cancelRequested'] = True
                    stop_process(job_id)
                    break
                if return_code is not None:
                    job['returnCode'] = return_code
                    break
                time.sleep(0.35)
        if job.get('status') == 'running':
            job['status'] = 'done' if job.get('returnCode') == 0 and os.path.isfile(out_abs) else 'error'
            job['progress'] = 100 if job['status'] == 'done' else job.get('progress', 0)
    except (OSError, subprocess.TimeoutExpired, ValueError) as error:
        job['status'], job['error'] = 'error', str(error)[:600]
    finally:
        stop_process(job_id)
        job['finishedAt'] = time.time()
        job['seconds'] = round(job['finishedAt'] - (job.get('startedAt') or job['finishedAt']), 2)
        job['output'] = out
        job['log'] = os.path.relpath(log_file, GOC).replace(os.sep, '/')
        write_job(job)


def start_render(ident, output_rel=None):
    project = read_project(ident)
    if project is None:
        return None, 'scene project not found'
    if not os.path.isfile(os.path.join(composition_path(ident), 'index.html')):
        return None, 'composition not compiled — call /build first'
    if output_rel is not None and not isinstance(output_rel, str):
        return None, 'output must be a string like v2/output/<name>.mp4'
    ident_job = __import__('secrets').token_hex(6)
    output_rel = output_rel or f'v2/output/{ident}.mp4'
    if output_rel.startswith(('/', '\\')) or '\\' in output_rel:
        return None, 'output must be relative and match v2/output/<name>.mp4'
    output_rel = output_rel.replace('\\', '/').strip('/')
    if not OUTPUT_RE.fullmatch(output_rel):
        return None, 'output must match v2/output/<name>.mp4 (letters, digits, _ or -; no paths or shell characters)'
    out_abs = os.path.realpath(os.path.join(GOC, output_rel))
    out_root = os.path.realpath(V2_OUTPUT)
    if os.path.commonpath([out_abs, out_root]) != out_root or os.path.dirname(out_abs) != out_root:
        return None, 'output must stay directly inside v2/output'
    job = {'id': ident_job, 'scene': ident, 'status': 'queued', 'progress': 0,
           'output': output_rel, 'cancelRequested': False, 'logTail': []}
    write_job(job)
    threading.Thread(target=render_worker, args=(ident_job, ident, out_abs), daemon=True).start()
    return job, None


def import_background(payload):
    """Chỉ nhận data URL PNG/JPG/SVG; SVG bị chặn script/URL ngoài."""
    if not isinstance(payload, dict):
        return None, 'payload must be an object'
    ident = payload.get('id')
    if not isinstance(ident, str) or not ID_RE.fullmatch(ident):
        return None, 'id: use lowercase letters, digits and underscore'
    data = str(payload.get('dataUrl') or '')
    match = re.fullmatch(r'data:(image/(?:png|jpeg|svg\+xml));base64,(.+)', data, re.S)
    if not match:
        return None, 'dataUrl: only base64 PNG, JPG or SVG is accepted'
    mime, encoded = match.groups()
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (ValueError, base64.binascii.Error):
        return None, 'dataUrl: invalid base64'
    if not 100 < len(raw) < 8_000_000:
        return None, 'image must be between 100 bytes and 8 MB'
    ext = {'image/png': '.png', 'image/jpeg': '.jpg', 'image/svg+xml': '.svg'}[mime]
    if ext == '.png' and not raw.startswith(b'\x89PNG\r\n\x1a\n'):
        return None, 'PNG signature mismatch'
    if ext == '.jpg' and not raw.startswith(b'\xff\xd8\xff'):
        return None, 'JPEG signature mismatch'
    if ext == '.svg':
        text = raw.decode('utf-8', errors='strict')
        lowered = text.lower()
        if ('<script' in lowered or 'javascript:' in lowered or 'foreignobject' in lowered
                or re.search(r'\b(?:href|src)\s*=\s*["\']https?://', lowered)):
            return None, 'SVG contains script, external URL or foreignObject — refused'
    os.makedirs(V2_UPLOADS, exist_ok=True)
    file_name = ident + ext
    atomic_write_bytes(os.path.join(V2_UPLOADS, file_name), raw)
    index_file = os.path.join(V2_BACKGROUNDS, 'index.json')
    index = read_json(index_file, {'_about': '', 'version': 1, 'acceptedImport': [], 'items': []}) or {}
    items = index.setdefault('items', [])
    item = next((row for row in items if row.get('id') == ident), None)
    if item is None:
        item = {'id': ident}
        items.append(item)
    item.update({
        'name': str(payload.get('name') or ident)[:80],
        'group': str(payload.get('group') or 'Nhập từ máy'),
        'image': 'uploads/' + file_name, 'thumbnail': 'uploads/' + file_name,
        'width': payload.get('width') or 1920, 'height': payload.get('height') or 1080,
        'aspectRatio': payload.get('aspectRatio') or '16:9',
        'floorLine': payload.get('floorLine'),
        'safeArea': payload.get('safeArea') or {'x': 0, 'y': 0, 'width': 1920, 'height': 1080},
        'layers': payload.get('layers') or [{'name': 'imported', 'z': 0, 'note': 'Single image layer'}],
        'source': 'Imported by user via Scene Studio', 'license': 'User-provided asset — verify before distribution',
        'version': int(item.get('version') or 0) + 1, 'reviewStatus': 'pending-visual',
    })
    atomic_write(index_file, json.dumps(index, ensure_ascii=False, indent=2) + '\n')
    return item, None


class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, *a):
        pass

    def translate_path(self, path):
        raw = path.split('?', 1)[0].split('#', 1)[0]
        # Milestone 4: refuse traversal segments before normpath can collapse
        # them back inside GOC.  Decode repeatedly so %2e%2e / double encoding
        # cannot smuggle a parent segment past the check.
        decoded = raw
        for _ in range(3):
            nxt = urllib.parse.unquote(decoded)
            if nxt == decoded:
                break
            decoded = nxt
        for candidate in (raw, decoded):
            if '..' in re.split(r'[\\/]+', candidate):
                return os.path.join(GOC, '__outside__')
        clean = decoded
        if MOUNT and clean.startswith(MOUNT_PREFIX):
            base, relative = MOUNT, clean[len(MOUNT_PREFIX):]
        else:
            base, relative = GOC, clean.lstrip('/')
        target = os.path.realpath(os.path.normpath(os.path.join(base, relative)))
        root = os.path.realpath(base)
        if target != root and not target.startswith(root + os.sep):
            return os.path.join(base, '__outside__')
        return target

    def _tra(self, ma, noi_dung):
        than = json.dumps(noi_dung, ensure_ascii=False).encode('utf-8')
        self.send_response(ma)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(than)))
        self.end_headers()
        self.wfile.write(than)

    def _body(self, limit=8_000_000):
        length = int(self.headers.get('Content-Length') or 0)
        if not 0 < length <= limit:
            raise ValueError('payload size')
        return json.loads(self.rfile.read(length).decode('utf-8'))

    def _body_bytes(self, limit=120_000_000):
        length = int(self.headers.get('Content-Length') or 0)
        if not 0 < length <= limit:
            raise ValueError('payload size')
        return self.rfile.read(length)

    def _raw(self, ma, raw, media='application/octet-stream', filename=None):
        data = bytes(raw)
        self.send_response(ma)
        self.send_header('Content-Type', media)
        self.send_header('Content-Length', str(len(data)))
        if filename:
            safe = re.sub(r'[^A-Za-z0-9._-]', '_', filename)
            self.send_header('Content-Disposition', 'attachment; filename="' + safe + '"')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        split = urllib.parse.urlsplit(self.path)
        path = split.path
        if path.startswith('/v2/api/voice/'):
            return m5_voice_proxy.handle(self, path, split.query, 'GET')
        if path.startswith('/v2/api/storage/'):
            try:
                action = path.rsplit('/', 1)[-1]
                refresh = urllib.parse.parse_qs(split.query).get('refresh', [''])[0] == '1'
                if action == 'summary':
                    body = m5_storage_manager.scan(force=refresh)
                elif action == 'candidates':
                    body = m5_storage_manager.candidates(force=refresh)
                elif action == 'archives':
                    body = m5_storage_manager.archives()
                elif action == 'history':
                    body = m5_storage_manager.history()
                elif action == 'lifecycle':
                    # Maintenance 04 — read-only; no delete endpoint is added.
                    body = {
                        'status': 'OK', 'scannedAt': m4_storage_lifecycle.utc(),
                        'render': m4_storage_lifecycle.audit_render(GOC),
                        'preview': m4_storage_lifecycle.preview_plan(
                            os.path.join(GOC, 'modules', 'voice', 'data', 'audio', '_preview'),
                            32 * 1024 * 1024, 24 * 3600),
                        'tts': m4_storage_lifecycle.tts_audit(
                            os.path.join(GOC, 'modules', 'voice'), GOC),
                        'jobs': m4_storage_lifecycle.audit_jobs(GOC),
                        'restore': {'status': 'VERIFIED_TEST_FIXTURE',
                                    'report': 'docs/maintenance/maintenance-04/restore-verification.json',
                                    'workspaceOverwrite': False},
                        'policy': 'Read-only lifecycle view. Cleanup requires an explicit owned job/fixture operation.',
                    }
                else:
                    return self._tra(404, {'error': 'unknown storage action'})
                return self._tra(200, body)
            except Exception as error:
                return self._tra(500, {'error': type(error).__name__ + ': ' + str(error)[:300]})
        if path == '/v2/api/voice-library/registry':
            return self._tra(200, m5_voice_registry.registry())
        # ── Milestone 5.5 · Dialogue / multi-voice ──
        if path == '/v2/api/dialogue/profiles':
            try:
                return self._tra(200, m5_dialogue.profiles())
            except (ValueError, TypeError, OSError) as error:
                return self._tra(400, {'error': str(error)})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/dialogue', path)
        if m:
            try:
                return self._tra(200, m5_dialogue.project_manifest(m.group(1)))
            except ValueError as error:
                return self._tra(404, {'error': str(error)})
        # ── Milestone 5 · Unified projects ──
        if path == '/v2/api/catalog/qualification':
            try:
                import m5_action_catalog
                report = m5_action_catalog.build_report()
                return self._tra(200, {
                    'status': 'ok', 'sourceDigest': report.get('sourceManifestDigest'),
                    'counts': report.get('counts'), 'claims': report.get('claims'),
                    'inconsistencies': report.get('inconsistencies'),
                    'actions': [{'id': entry['id'], 'label': entry.get('label'),
                                 'domain': entry.get('domain'),
                                 'primaryQualification': entry.get('primaryQualification'),
                                 'runtimeStepStatus': entry.get('runtimeStepStatus'),
                                 'visualStatus': (entry.get('review') or {}).get('visualStatus')}
                                for entry in report.get('entries', [])],
                })
            except (ImportError, OSError, ValueError, TypeError, KeyError) as error:
                return self._tra(500, {'error': str(error)})
        if path == '/v2/api/system/preflight':
            try:
                done = subprocess.run([sys.executable, os.path.join(GOC, 'tools', 'm5_preflight.py')],
                                      cwd=GOC, capture_output=True, text=True,
                                      encoding='utf-8', errors='replace', timeout=45)
                return self._tra(200 if done.returncode == 0 else 503,
                                 json.loads(done.stdout) if done.stdout.strip() else
                                 {'status': 'ERROR', 'detail': done.stderr[:400]})
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                return self._tra(500, {'error': str(error)})
        if path == '/v2/api/system/status':
            source = os.path.join(GOC, 'docs', 'qa', 'milestone-4-verification.json')
            report = read_json(source, {}) or {}
            return self._tra(200, {'status': 'ok', 'source': 'docs/qa/milestone-4-verification.json',
                                   'statuses': report.get('statuses') or {},
                                   'overallStatus': report.get('overallStatus')})
        if path == '/v2/api/projects':
            return self._tra(200, {'projects': m5_projects.list_all('trashed' in split.query),
                                   'root': m5_projects.PROJECTS})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/script', path)
        if m:
            pid = m.group(1)
            try:
                directory = m5_projects.project_dir(pid)
                source = os.path.join(directory, 'script', 'current.txt')
                if not os.path.isfile(source):
                    return self._tra(404, {'error': 'project not found'})
                with open(source, encoding='utf-8') as handle:
                    text = handle.read()
                versions = m5_projects._read_json(m5_projects.versions_file(pid, directory), {}) or {}
                return self._tra(200, {'projectId': pid, 'text': text,
                                       'versions': versions.get('versions') or [],
                                       'selected': versions.get('selected')})
            except (ValueError, OSError) as error:
                return self._tra(400, {'error': str(error)})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/narration', path)
        if m:
            try:
                return self._tra(200, m5_projects.get_narration(m.group(1)))
            except ValueError as error:
                return self._tra(404, {'error': str(error)})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/outputs', path)
        if m:
            pid = m.group(1)
            try:
                base = m5_projects.project_dir(pid)
                items, seen = [], set()

                def add(target, source, url, label=None, status=None):
                    target = os.path.realpath(target)
                    if target in seen or os.path.islink(target) or not os.path.isfile(target):
                        return
                    size = os.path.getsize(target)
                    if size == 0:
                        return
                    seen.add(target)
                    item = {'path': os.path.relpath(target, GOC).replace(os.sep, '/'),
                            'bytes': size, 'url': url, 'source': source,
                            'label': label or os.path.basename(target)}
                    if status:
                        item['renderStatus'] = status
                    items.append(item)

                for folder in ('render', 'output'):
                    root = os.path.join(base, folder)
                    for current, dirs, files in os.walk(root):
                        dirs[:] = [name for name in dirs if not name.startswith('.')]
                        for name in sorted(files):
                            target = os.path.join(current, name)
                            rel = os.path.relpath(target, base).replace(os.sep, '/')
                            add(target, 'Project', '/v2/projects/' + pid + '/' + rel)
                legacy = 'm5_' + pid
                render_status = director_tool().render_output_status(legacy)
                current = render_status.get('status') == 'current' and render_status.get('output')
                if current:
                    current_rel = str(current)
                    add(os.path.join(GOC, current_rel), 'Director Render',
                        '/' + current_rel.replace('\\', '/'),
                        'Video đã render · revision ' + str((render_status.get('revision') or {}).get('short') or '—'),
                        'current')
                # The fixed legacy filename is retained for comparison only.  It
                # must never be presented as the render of the current plan.
                add(os.path.join(V2_OUTPUT, legacy + '-director.mp4'),
                    'Baseline (stale)' if not current else 'Baseline (reference)',
                    '/v2/output/' + legacy + '-director.mp4',
                    'Stale baseline MP4 · không phải plan hiện tại' if not current
                    else 'Stale baseline MP4 · chỉ để so sánh', 'stale-baseline')
                for name in ('render.json', 'render.log'):
                    target = os.path.join(m5_projects.DIRECTOR_PROJECTS, legacy, name)
                    add(target, 'Director Report',
                        '/v2/data/director/projects/' + legacy + '/' + name)
                items.sort(key=lambda item: (item['source'], item['path']))
                return self._tra(200, {'projectId': pid, 'outputs': items})
            except (ValueError, OSError) as error:
                return self._tra(400, {'error': str(error)})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/package', path)
        if m:
            pid = m.group(1)
            try:
                return self._raw(200, m5_projects.export_package(pid), 'application/zip', pid + '.zip')
            except ValueError as error:
                return self._tra(400, {'error': str(error)})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})', path)
        if m:
            try:
                return self._tra(200, m5_projects.get(m.group(1)))
            except ValueError as error:
                return self._tra(404, {'error': str(error)})
        if path == '/api/v2/health':
            return self._tra(200, {'status': 'ok', 'characters': len(glob.glob(os.path.join(V2_DATA, '*.json'))),
                                   'trash': len(glob.glob(os.path.join(V2_TRASH, '*.json'))), 'upstream': 'f7f3512'})
        if path == '/api/v2/characters':
            items = []
            for folder, trashed in ((V2_DATA, False), (V2_TRASH, True)):
                for file in sorted(glob.glob(os.path.join(folder, '*.json'))):
                    record = read_json(file, {}) or {}
                    record['trashed'] = trashed
                    record['liveConfig'] = read_json(os.path.join(CONFIGS, record.get('id', '') + '.json'), {})
                    items.append(record)
            return self._tra(200, {'characters': items})
        m = re.fullmatch(r'/api/v2/characters/([a-z][a-z0-9_]{0,63})', path)
        if m:
            ident = m.group(1)
            file = os.path.join(V2_DATA, ident + '.json')
            if not os.path.isfile(file):
                file = os.path.join(V2_TRASH, ident + '.json')
            record = read_json(file)
            if record is None:
                return self._tra(404, {'error': 'not found'})
            record['liveConfig'] = read_json(os.path.join(CONFIGS, ident + '.json'), {})
            return self._tra(200, record)
        # ── Milestone 3 ──
        if path == '/api/v2/scenes':
            items = []
            for file in sorted(glob.glob(os.path.join(V2_SCENES, '*.project.json'))):
                project = read_json(file, {}) or {}
                ident = project.get('id')
                build = read_json(os.path.join(V2_COMPOSITIONS, ident or '', 'build.json'), {}) if ident else {}
                timings = read_json(os.path.join(V2_COMPOSITIONS, ident or '', 'timings.json'), {}) if ident else {}
                output = f'v2/output/{ident}.mp4' if ident else ''
                items.append({k: project.get(k) for k in ('id', 'name', 'version', 'updatedAt', 'sceneFile')} | {
                    'built': bool(build.get('ok')), 'duration': timings.get('duration'),
                    'rendered': os.path.isfile(os.path.join(GOC, output)) if ident else False})
            return self._tra(200, {'scenes': items})
        m = re.fullmatch(r'/api/v2/scenes/([a-z][a-z0-9_-]{0,63})/validate', path)
        if m:
            ident = m.group(1)
            project = read_project(ident)
            if project is None:
                return self._tra(404, {'error': 'not found'})
            scene_data = read_json(scene_path(ident), project.get('scene'))
            tool = scene_tool()
            problems, info = tool.validate(scene_data, V2_COMPOSITIONS, project.get('snapshots') or {})
            technical, story = tool.story_warnings(scene_data, (project.get('ui') or {}).get('storyRules'))
            return self._tra(200, {'ok': not problems, 'problems': problems,
                                   'technicalWarnings': technical, 'storyWarnings': story, 'info': info})
        m = re.fullmatch(r'/api/v2/scenes/([a-z][a-z0-9_-]{0,63})', path)
        if m:
            ident = m.group(1)
            project = read_project(ident)
            if project is None:
                return self._tra(404, {'error': 'not found'})
            result = dict(project)
            result['scene'] = read_json(scene_path(ident), project.get('scene'))
            result['build'] = read_json(os.path.join(composition_path(ident), 'build.json'))
            return self._tra(200, result)
        # ── Milestone 4 · Director Studio ──
        if path == '/api/v2/director/sources':
            return self._tra(200, {'sources': director_tool().list_sources(),
                                   'root': director_tool().TAO_ROOT})
        if path == '/api/v2/director/projects':
            return self._tra(200, {'projects': director_tool().list_projects()})
        m = re.fullmatch(r'/api/v2/director/render/([a-z0-9]{1,24})', path)
        if m:
            job = job_of(m.group(1))
            if job is None:
                return self._tra(404, {'error': 'not found'})
            return self._tra(200, job)
        m = re.fullmatch(r'/api/v2/director/compile/([a-z0-9]{1,24})', path)
        if m:
            job = job_of(m.group(1))
            if job is None or job.get('kind') != 'compile':
                return self._tra(404, {'error': 'not found'})
            return self._tra(200, job)
        m = re.fullmatch(r'/api/v2/director/project/([a-z][a-z0-9_-]{0,47})/compile-job', path)
        if m:
            jobs = compile_jobs_for(m.group(1))
            job = jobs[0] if jobs else None
            return self._tra(200, {'status': job.get('status') if job else 'none', 'job': job})
        m = re.fullmatch(r'/api/v2/director/project/([a-z][a-z0-9_-]{0,47})/context', path)
        if m:
            result, error = director_tool().export_context(m.group(1))
            if error:
                return self._tra(400, {'error': error})
            return self._tra(200, {'status': 'ok', 'contextFile': result['contextFile'],
                                   'instructionsFile': result['instructionsFile']})
        m = re.fullmatch(r'/api/v2/director/project/([a-z][a-z0-9_-]{0,47})/sync', path)
        if m:
            result, error = director_tool().sync_report_for(m.group(1))
            if error:
                return self._tra(400, {'error': error})
            return self._tra(200, result)
        m = re.fullmatch(r'/api/v2/director/project/([a-z][a-z0-9_-]{0,47})/render-status', path)
        if m:
            ident = m.group(1)
            if not ident.startswith('m5_'):
                ident = 'm5_' + ident
            return self._tra(200, director_tool().render_output_status(ident))
        m = re.fullmatch(r'/api/v2/director/project/([a-z][a-z0-9_-]{0,47})', path)
        if m:
            detail = director_project_detail(m.group(1))
            if detail is None:
                return self._tra(404, {'error': 'not found'})
            return self._tra(200, detail)
        if path == '/api/v2/render':
            items = []
            for file in sorted(glob.glob(os.path.join(V2_JOBS, '*.json'))):
                job = read_json(file, {}) or {}
                items.append({k: job.get(k) for k in ('id', 'scene', 'status', 'progress', 'output', 'seconds', 'error')})
            return self._tra(200, {'jobs': items})
        m = re.fullmatch(r'/api/v2/render/([a-z0-9]{1,24})', path)
        if m:
            job = job_of(m.group(1))
            if job is None:
                return self._tra(404, {'error': 'not found'})
            return self._tra(200, job)
        return super().do_GET()

    def _create(self):
        try:
            record = self._body()
        except (ValueError, UnicodeDecodeError) as error:
            return self._tra(400, {'error': str(error)})
        problems = validate_record(record, creating=True)
        if problems:
            return self._tra(400, {'error': '; '.join(problems[:12])})
        with LOCK:
            ident = record.get('id')
            if not ident:
                stamp = os.urandom(4).hex()
                ident = 'u_character_' + stamp
                record['id'] = ident
            if os.path.exists(os.path.join(V2_DATA, ident + '.json')) or os.path.exists(os.path.join(V2_TRASH, ident + '.json')):
                return self._tra(409, {'error': 'id already exists'})
            now = __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(timespec='seconds')
            record.setdefault('type', 'human')
            record.setdefault('characterType', record['type'])
            record.setdefault('rigFamily', CHARACTER_TYPES[record['characterType']])
            record['runtimeRequirements'] = {'runtime': '0.81.0', 'rig': record['rigFamily']}
            if record['type'] == 'animal':
                record.setdefault('configVersion', 1)
                record.setdefault('base', record.get('baseSpecies'))
                record.setdefault('source', 'V2 Universal Character Builder · native pet runtime')
            else:
                record.setdefault('base', 'default')
            record.setdefault('group', 'Người dùng')
            record.setdefault('reviewStatus', 'draft')
            record.setdefault('source', 'V2 Character Builder')
            record.setdefault('license', 'MIT (upstream-derived)')
            record.setdefault('thumbnail', f'/v2/data/characters/thumbs/{ident}.png')
            record.setdefault('createdAt', now)
            record['updatedAt'] = now
            record.setdefault('version', 1)
            atomic_write(os.path.join(V2_DATA, ident + '.json'), json.dumps(record, ensure_ascii=False, indent=2) + '\n')
            atomic_write(os.path.join(CONFIGS, ident + '.json'), json.dumps(record.get('config') or {}, ensure_ascii=False, indent=2) + '\n')
            ok, error = rebuild_runtime()
            if not ok:
                return self._tra(500, {'error': 'saved but rebuild failed: ' + error, 'id': ident})
            return self._tra(201, {'status': 'ok', 'id': ident})

    def _update(self, ident):
        file = os.path.join(V2_DATA, ident + '.json')
        record = read_json(file)
        if record is None:
            return self._tra(404, {'error': 'not found'})
        try:
            patch = self._body()
        except (ValueError, UnicodeDecodeError) as error:
            return self._tra(400, {'error': str(error)})
        if not isinstance(patch, dict) or set(patch) - RECORD_KEYS - {'trashed', 'liveConfig'}:
            return self._tra(400, {'error': 'unsupported update field'})
        merged = dict(record)
        merged.update({k: v for k, v in patch.items() if k in RECORD_KEYS})
        merged['id'] = ident
        problems = validate_record(merged)
        if problems:
            return self._tra(400, {'error': '; '.join(problems[:12])})
        with LOCK:
            now = __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(timespec='seconds')
            merged['updatedAt'] = now
            merged['version'] = int(record.get('version') or 1) + 1
            atomic_write(file, json.dumps(merged, ensure_ascii=False, indent=2) + '\n')
            config = merged.get('config')
            if config is not None:
                atomic_write(os.path.join(CONFIGS, ident + '.json'), json.dumps(config, ensure_ascii=False, indent=2) + '\n')
            ok, error = rebuild_runtime()
            if not ok:
                return self._tra(500, {'error': 'saved but rebuild failed: ' + error})
            return self._tra(200, {'status': 'ok', 'id': ident, 'version': merged['version']})

    def _move(self, ident, action):
        active, trashed = os.path.join(V2_DATA, ident + '.json'), os.path.join(V2_TRASH, ident + '.json')
        config = os.path.join(CONFIGS, ident + '.json')
        with LOCK:
            if action == 'trash':
                if not os.path.isfile(active):
                    return self._tra(404, {'error': 'not found'})
                os.makedirs(V2_TRASH, exist_ok=True)
                os.replace(active, trashed)
                if os.path.isfile(config):
                    os.remove(config)
            else:
                if not os.path.isfile(trashed):
                    return self._tra(404, {'error': 'not found'})
                os.makedirs(V2_DATA, exist_ok=True)
                os.replace(trashed, active)
                record = read_json(active, {}) or {}
                atomic_write(config, json.dumps(record.get('config') or {}, ensure_ascii=False, indent=2) + '\n')
            ok, error = rebuild_runtime()
            if not ok:
                return self._tra(500, {'error': 'moved but rebuild failed: ' + error})
            return self._tra(200, {'status': 'ok', 'id': ident, 'action': action})

    def _thumbnail(self, ident):
        file = os.path.join(V2_DATA, ident + '.json')
        if not os.path.isfile(file):
            file = os.path.join(V2_TRASH, ident + '.json')
        if not os.path.isfile(file):
            return self._tra(404, {'error': 'not found'})
        try:
            payload = self._body(limit=6_000_000).get('data', '')
            header, encoded = payload.split(',', 1)
            if not header.startswith('data:image/png;base64'):
                raise ValueError('only PNG data URLs are accepted')
            raw = base64.b64decode(encoded, validate=True)
            if not 100 < len(raw) < 4_000_000:
                raise ValueError('thumbnail size')
        except (ValueError, AttributeError) as error:
            return self._tra(400, {'error': str(error)})
        atomic_write_bytes(os.path.join(V2_THUMBS, ident + '.png'), raw)
        return self._tra(200, {'status': 'ok'})

    def _save_scene(self):
        try:
            payload = self._body(12_000_000)
        except (ValueError, UnicodeDecodeError) as error:
            return self._tra(400, {'error': str(error)})
        project, error = save_project(payload)
        if error:
            return self._tra(400, {'error': error})
        return self._tra(200, {'status': 'ok', 'id': project['id'], 'version': project['version']})

    def _build_scene(self, ident):
        project = read_project(ident)
        try:
            payload = self._body(12_000_000)
        except (ValueError, UnicodeDecodeError):
            payload = {}
        if isinstance(payload, dict) and payload.get('scene'):
            project, error = save_project(payload)
            if error:
                return self._tra(400, {'error': error})
        if project is None:
            return self._tra(404, {'error': 'not found'})
        scene_file = scene_path(ident)
        if not os.path.isfile(scene_file):
            return self._tra(400, {'error': 'scene JSON file missing — save the project first'})
        try:
            result = scene_tool().build(scene_file, composition_path(ident), project.get('snapshots') or {}, project.get('ui') or {})
        except (OSError, subprocess.TimeoutExpired, RuntimeError) as error:
            return self._tra(500, {'error': str(error)[:800]})
        self._tra(200 if result.get('ok') else 400, result)

    def _render(self):
        try:
            payload = self._body(200_000)
        except (ValueError, UnicodeDecodeError) as error:
            return self._tra(400, {'error': str(error)})
        ident = payload.get('id') if isinstance(payload, dict) else None
        if not isinstance(ident, str) or not SCENE_ID_RE.fullmatch(ident):
            return self._tra(400, {'error': 'id: invalid scene id'})
        job, error = start_render(ident, payload.get('output'))
        if error:
            return self._tra(400, {'error': error})
        return self._tra(202, {'status': 'accepted', 'job': job['id'], 'output': job['output']})

    def _background(self):
        try:
            payload = self._body(12_000_000)
        except (ValueError, UnicodeDecodeError) as error:
            return self._tra(400, {'error': str(error)})
        item, error = import_background(payload)
        if error:
            return self._tra(400, {'error': error})
        return self._tra(201, {'status': 'ok', 'item': item})

    def do_POST(self):
        split = urllib.parse.urlsplit(self.path)
        path = split.path
        if path.startswith('/v2/api/voice/'):
            return m5_voice_proxy.handle(self, path, split.query, 'POST')
        if path in ('/v2/api/voice-library/refresh', '/v2/api/voice-library/toggle'):
            try:
                payload = self._body()
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            try:
                if path.endswith('/refresh'):
                    return self._tra(200, m5_voice_registry.refresh())
                payload = payload if isinstance(payload, dict) else {}
                return self._tra(200, {'voice': m5_voice_registry.toggle(
                    payload.get('voiceId'), payload.get('enabled'))})
            except (ValueError, TypeError, OSError) as error:
                return self._tra(400, {'error': str(error)})
        # ── Milestone 5.5 · Dialogue / multi-voice ──
        if path == '/v2/api/dialogue/parse':
            try:
                payload = self._body()
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            if not isinstance(payload, dict):
                return self._tra(400, {'error': 'JSON object required'})
            try:
                return self._tra(200, {'status': 'ok', 'dialogue': m5_dialogue.parse_dialogue(
                    payload.get('text', ''), payload.get('bindings') or {})})
            except (ValueError, TypeError) as error:
                return self._tra(400, {'error': str(error)})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/dialogue/(save|generate|status|regenerate|resume|merge|import|isolate)', path)
        if m:
            pid, action = m.group(1), m.group(2)
            try:
                payload = self._body(120_000_000)
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            if not isinstance(payload, dict):
                return self._tra(400, {'error': 'JSON object required'})
            try:
                if action == 'save':
                    return self._tra(200, {'status': 'ok', 'dialogue': m5_dialogue.save(pid, payload.get('dialogue') or payload)})
                if action == 'generate':
                    return self._tra(200, m5_dialogue.generate(pid))
                if action == 'status':
                    return self._tra(200, m5_dialogue.status(pid, payload.get('taskId') or ''))
                if action == 'isolate':
                    return self._tra(200, m5_dialogue.isolate_task(
                        pid, payload.get('sourceTaskId'), payload.get('newTaskId'), payload.get('actor') or 'qa'))
                if action == 'regenerate':
                    return self._tra(200, m5_dialogue.regenerate(pid, payload))
                if action == 'resume':
                    return self._tra(200, m5_dialogue.resume(pid, payload.get('taskId') or ''))
                if action == 'merge':
                    return self._tra(200, m5_dialogue.merge(pid, payload))
                return self._tra(200, m5_dialogue.import_to_director(pid))
            except (ValueError, TypeError, OSError) as error:
                return self._tra(400, {'error': str(error)})
        # ── Milestone 5 · Unified projects ──
        if path == '/v2/api/projects/package/import':
            try:
                raw = self._body_bytes()
                project = m5_projects.import_package(raw)
            except (ValueError, OSError) as error:
                return self._tra(400, {'error': str(error)})
            return self._tra(201, {'status': 'ok', 'project': project})
        if path == '/v2/api/projects':
            try:
                payload = self._body()
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            if not isinstance(payload, dict):
                return self._tra(400, {'error': 'JSON object required'})
            try:
                project = m5_projects.create(payload.get('name', ''), payload.get('script') or '')
            except (ValueError, TypeError) as error:
                return self._tra(400, {'error': str(error)})
            return self._tra(201, {'status': 'ok', 'project': project})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/settings', path)
        if m:
            try:
                payload = self._body()
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            if not isinstance(payload, dict):
                return self._tra(400, {'error': 'JSON object required'})
            try:
                project = m5_projects.update_settings(m.group(1), payload)
            except (ValueError, TypeError) as error:
                return self._tra(400, {'error': str(error)})
            return self._tra(200, {'status': 'ok', 'project': project})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/(rename|duplicate)', path)
        if m:
            pid, action = m.group(1), m.group(2)
            try:
                payload = self._body()
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            if not isinstance(payload, dict):
                return self._tra(400, {'error': 'JSON object required'})
            try:
                project = (m5_projects.rename(pid, payload.get('name', '')) if action == 'rename'
                           else m5_projects.duplicate(pid, payload.get('name') or None))
            except (ValueError, TypeError) as error:
                return self._tra(400, {'error': str(error)})
            return self._tra(201 if action == 'duplicate' else 200,
                             {'status': 'ok', 'project': project})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/(trash|restore|handoff)', path)
        if m:
            pid, action = m.group(1), m.group(2)
            try:
                result = (m5_projects.trash(pid) if action == 'trash' else
                          m5_projects.restore(pid) if action == 'restore' else
                          m5_projects.handoff_to_director(pid))
            except ValueError as error:
                return self._tra(400, {'error': str(error)})
            return self._tra(200, {'status': 'ok', 'result': result})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/context', path)
        if m:
            pid = m.group(1)
            try:
                handoff = m5_projects.handoff_to_director(pid)
            except ValueError as error:
                return self._tra(400, {'error': str(error)})
            legacy = handoff.get('id') or ('m5_' + pid)
            result, error = director_tool().export_context(legacy)
            if error:
                return self._tra(400, {'error': error})
            result.update({
                'id': legacy, 'projectId': pid, 'handoffRevision': handoff.get('revision'),
                'handoffFingerprint': handoff.get('fingerprint'),
            })
            context_dir = os.path.join(m5_projects.project_dir(pid), 'context')
            atomic_write_bytes(os.path.join(context_dir, 'context.json'),
                               json.dumps(result['context'], ensure_ascii=False, indent=2).encode('utf-8'))
            atomic_write_bytes(os.path.join(context_dir, 'instructions.md'),
                               result['instructions'].encode('utf-8'))
            return self._tra(200, {'status': 'ok', 'result': result})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/script/select', path)
        if m:
            try:
                payload = self._body()
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            if not isinstance(payload, dict):
                return self._tra(400, {'error': 'JSON object required'})
            try:
                version = m5_projects.select_version(m.group(1), payload.get('versionId', ''))
            except (ValueError, TypeError) as error:
                return self._tra(400, {'error': str(error)})
            return self._tra(200, {'status': 'ok', 'version': version})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/script', path)
        if m:
            try:
                payload = self._body(6_000_000)
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            if not isinstance(payload, dict):
                return self._tra(400, {'error': 'JSON object required'})
            try:
                version = m5_projects.save_script(m.group(1), payload.get('text', ''), payload.get('note') or '')
            except (ValueError, TypeError) as error:
                return self._tra(400, {'error': str(error)})
            return self._tra(200, {'status': 'ok', 'version': version})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/narration', path)
        if m:
            try:
                payload = self._body(120_000_000)
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            if not isinstance(payload, dict) or not isinstance(payload.get('narration'), dict):
                return self._tra(400, {'error': 'narration must be a JSON object'})
            try:
                result = m5_projects.attach_narration(
                    m.group(1), payload['narration'],
                    audio_wav=payload.get('audioWav'), audio_mp3=payload.get('audioMp3'),
                    srt_text=payload.get('srtText'), source_task_id=payload.get('sourceTaskId'))
            except (ValueError, TypeError) as error:
                return self._tra(400, {'error': str(error)})
            return self._tra(200, {'status': 'ok', 'result': result})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/import', path)
        if m:
            try:
                payload = self._body(120_000_000)
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            if not isinstance(payload, dict):
                return self._tra(400, {'error': 'JSON object required'})
            value = payload.get('data')
            try:
                if not isinstance(value, str):
                    raise ValueError('data: base64 data URL required')
                header, separator, encoded = value.strip().partition(',')
                if not separator or ';base64' not in header:
                    raise ValueError('data: base64 data URL required')
                raw = base64.b64decode(''.join(encoded.split()), validate=True)
                item = m5_projects.import_audio(m.group(1), payload.get('filename', ''), raw)
            except (ValueError, TypeError, base64.binascii.Error) as error:
                return self._tra(400, {'error': str(error)})
            return self._tra(201, {'status': 'ok', 'item': item})
        # ── Milestone 4 · Director Studio ──
        if path == '/api/v2/director/projects':
            try:
                payload = self._body()
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            with LOCK:
                project, error = director_tool().create_project(payload)
            if error:
                return self._tra(400, {'error': error})
            return self._tra(201, {'status': 'ok', 'project': project})
        m = re.fullmatch(r'/api/v2/director/project/([a-z][a-z0-9_-]{0,47})/narration', path)
        if m:
            try:
                payload = self._body()
            except (ValueError, UnicodeDecodeError) as error:
                return self._tra(400, {'error': str(error)})
            result, error = director_tool().import_source(m.group(1), payload.get('sourceId'),
                                                           payload.get('maxSegments'))
            if error:
                return self._tra(400, {'error': error})
            return self._tra(200, {'status': 'ok', 'narration': result['import']['narration']})
        m = re.fullmatch(r'/api/v2/director/project/([a-z][a-z0-9_-]{0,47})/compile-job', path)
        if m:
            ident = m.group(1)
            try:
                payload = self._body()
            except (ValueError, UnicodeDecodeError):
                return self._tra(400, {'error': 'JSON body required'})
            if not isinstance(payload, dict):
                return self._tra(400, {'error': 'Director Plan phải là đối tượng JSON'})
            force = payload.get('force') is True
            with LOCK:
                active = compile_jobs_for(ident, active_only=True)
                if active:
                    return self._tra(409, {'error': 'Compile đang chạy cho dự án này',
                                           'job': active[0].get('id')})
                job_id = 'mc' + __import__('secrets').token_hex(6)
                job = {'id': job_id, 'kind': 'compile', 'status': 'queued', 'scene': ident,
                       'progress': 0, 'phase': 'queued', 'scenesDone': 0, 'force': force,
                       'totalScenes': len(payload.get('scenes') or []), 'logTail': [],
                       'cancelRequested': False, 'startedAt': time.time()}
                write_job(job, True)
            threading.Thread(target=director_compile_worker,
                             args=(job_id, ident, payload, force), daemon=True).start()
            return self._tra(202, {'status': 'accepted', 'job': job_id})
        m = re.fullmatch(r'/api/v2/director/compile/([a-z0-9]{1,24})/cancel', path)
        if m:
            job, killed = request_cancel(m.group(1))
            if job is None or job.get('kind') != 'compile':
                return self._tra(404, {'error': 'not found'})
            return self._tra(200, {'status': job.get('status'),
                                   'cancelRequested': bool(job.get('cancelRequested')),
                                   'processStopped': killed})
        m = re.fullmatch(r'/api/v2/director/project/([a-z][a-z0-9_-]{0,47})/(context|validate|compile|render)', path)
        if m:
            ident, action = m.group(1), m.group(2)
            payload = {}
            try:
                payload = self._body()
            except (ValueError, UnicodeDecodeError):
                if action in ('validate', 'compile'):
                    return self._tra(400, {'error': 'JSON body required'})
            if action == 'context':
                result, error = director_tool().export_context(ident)
                if error:
                    return self._tra(400, {'error': error})
                return self._tra(200, {'status': 'ok', 'contextFile': result['contextFile']})
            if action == 'validate':
                verdict, error = director_tool().validate_project_plan(ident, payload)
                if error:
                    return self._tra(400, {'error': error})
                return self._tra(200 if verdict['ok'] else 422, verdict)
            force = payload.get('force') is True if isinstance(payload, dict) else False
            if action == 'compile':
                result, error = director_tool().compile_project(ident, payload or None, force=force)
                if error:
                    return self._tra(400, {'error': error})
                return self._tra(200 if result.get('ok') else 422, result)
            job_id = 'm4' + __import__('secrets').token_hex(6)
            job = {'id': job_id, 'scene': ident, 'status': 'queued', 'progress': 0,
                   'force': force, 'cancelRequested': False, 'logTail': []}
            write_job(job)
            threading.Thread(target=director_render_worker,
                             args=(job_id, ident, force), daemon=True).start()
            return self._tra(202, {'status': 'accepted', 'job': job_id})
        m = re.fullmatch(r'/api/v2/director/render/([a-z0-9]{1,24})/cancel', path)
        if m:
            job, killed = request_cancel(m.group(1))
            if job is None:
                return self._tra(404, {'error': 'not found'})
            return self._tra(200, {'status': job.get('status'), 'processStopped': killed})
        if path == '/api/v2/scenes':
            return self._save_scene()
        if path == '/api/v2/backgrounds':
            return self._background()
        if path == '/api/v2/render':
            return self._render()
        m = re.fullmatch(r'/api/v2/scenes/([a-z][a-z0-9_-]{0,63})/build', path)
        if m:
            return self._build_scene(m.group(1))
        m = re.fullmatch(r'/api/v2/render/([a-z0-9]{1,24})/cancel', path)
        if m:
            job, killed = request_cancel(m.group(1))
            if job is None:
                return self._tra(404, {'error': 'not found'})
            if job.get('status') in ('done', 'error', 'timeout', 'cancelled'):
                return self._tra(200, {'status': job['status']})
            return self._tra(200, {'status': 'cancelling', 'processStopped': killed})
        if path == '/api/v2/characters':
            return self._create()
        m = re.fullmatch(r'/api/v2/characters/([a-z][a-z0-9_]{0,63})/thumbnail', path)
        if m:
            return self._thumbnail(m.group(1))
        m = re.fullmatch(r'/api/v2/characters/([a-z][a-z0-9_]{0,63})/(trash|restore)', path)
        if m:
            return self._move(m.group(1), m.group(2))
        if path == '/api/v2/rebuild':
            with LOCK:
                ok, error = rebuild_runtime()
            return self._tra(200 if ok else 500, {'status': 'ok' if ok else 'error', 'error': error})
        m = re.fullmatch(r'/api/character/config/([a-z][a-z0-9_]{0,63})', path)
        if not m:
            return self._tra(404, {'error': 'not found'})
        try:
            du_lieu = self._body(200_000)
        except ValueError as error:
            return self._tra(400, {'error': str(error)})
        if not isinstance(du_lieu, dict):
            return self._tra(400, {'error': 'config must be an object'})
        ident = m.group(1)
        atomic_write(os.path.join(CONFIGS, ident + '.json'), json.dumps(du_lieu, ensure_ascii=False, indent=2) + '\n')
        # Studio gốc có thể chỉnh một nhân vật V2 đã lưu: dựng lại bundle để Scene JSON dùng số mới.
        if os.path.isfile(os.path.join(V2_DATA, ident + '.json')):
            with LOCK:
                ok, error = rebuild_runtime()
            if not ok:
                return self._tra(500, {'error': 'saved but rebuild failed: ' + error})
        self._tra(200, {'status': 'ok', 'file': f'configs/{ident}.json'})

    def do_PATCH(self):
        split = urllib.parse.urlsplit(self.path)
        if split.path.startswith('/v2/api/voice/'):
            return m5_voice_proxy.handle(self, split.path, split.query, 'PATCH')
        return self._tra(404, {'error': 'not found'})

    def do_PUT(self):
        m = re.fullmatch(r'/api/v2/characters/([a-z][a-z0-9_]{0,63})', urllib.parse.urlsplit(self.path).path)
        if not m:
            return self._tra(404, {'error': 'not found'})
        return self._update(m.group(1))

    def do_DELETE(self):
        split = urllib.parse.urlsplit(self.path)
        if split.path.startswith('/v2/api/voice/'):
            return m5_voice_proxy.handle(self, split.path, split.query, 'DELETE')
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})/outputs', split.path)
        if m:
            query = urllib.parse.parse_qs(split.query, keep_blank_values=True)
            values = query.get('path') or []
            if len(values) != 1 or not values[0]:
                return self._tra(400, {'error': 'exactly one path query is required'})
            if set(query) - {'path', 'confirm'} or query.get('confirm') != ['1']:
                return self._tra(400, {'error': 'confirm=1 is required to delete an output'})
            try:
                result = m5_projects.delete_output(m.group(1), values[0], confirm=True)
            except ValueError as error:
                return self._tra(400, {'error': str(error)})
            except OSError as error:
                return self._tra(500, {'error': str(error)})
            return self._tra(200, {'status': 'ok', 'result': result})
        m = re.fullmatch(r'/v2/api/projects/([a-z][a-z0-9_-]{0,47})', split.path)
        if m:
            if 'confirm=1' not in split.query:
                return self._tra(400, {'error': 'confirm=1 is required for permanent deletion'})
            try:
                result = m5_projects.delete_permanent(m.group(1), confirm=True)
            except ValueError as error:
                return self._tra(400, {'error': str(error)})
            return self._tra(200, {'status': 'ok', 'result': result})
        m = re.fullmatch(r'/api/v2/characters/([a-z][a-z0-9_]{0,63})', split.path)
        if not m:
            return self._tra(404, {'error': 'not found'})
        ident = m.group(1)
        with LOCK:
            trashed = os.path.join(V2_TRASH, ident + '.json')
            if not os.path.isfile(trashed):
                return self._tra(400, {'error': 'only characters in Trash can be deleted permanently'})
            os.remove(trashed)
            thumb = os.path.join(V2_THUMBS, ident + '.png')
            if os.path.isfile(thumb):
                os.remove(thumb)
        return self._tra(200, {'status': 'ok'})


if __name__ == '__main__':
    for folder in (V2_DATA, V2_TRASH, V2_THUMBS, CONFIGS,
                   V2_SCENES, V2_UPLOADS, V2_OUTPUT, V2_JOBS):
        os.makedirs(folder, exist_ok=True)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', CONG), functools.partial(H, directory=GOC))
    print(f'studio:  http://127.0.0.1:{CONG}/studio/', flush=True)
    print(f'V2:      http://127.0.0.1:{CONG}/v2/', flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass

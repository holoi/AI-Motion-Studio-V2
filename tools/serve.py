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
Chỉ nghe trên 127.0.0.1.
"""
import base64, functools, glob, http.server, json, os, re, shutil, subprocess, sys, threading, urllib.parse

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
ID_RE = re.compile(r'^[a-z][a-z0-9_]{0,63}$')
HEX_RE = re.compile(r'^#(?:[0-9a-f]{3}|[0-9a-f]{6})$', re.I)
LOCK = threading.Lock()

COLOR_KEYS = {'skin', 'skinShadow', 'hair', 'hairHighlight', 'top', 'topShadow', 'trousers', 'shoes', 'iris', 'lips',
              'cheeks', 'accent', 'outline', 'lineStroke', 'brows', 'mouthInside', 'tongue', 'teeth', 'hat', 'hatHighlight',
              'innerShirt', 'stethoscope', 'buttons', 'tie', 'drawstrings', 'fur', 'furLight', 'furDark', 'stripes', 'nose',
              'collar', 'tag', 'earInner', 'patches', 'skirt'}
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
RECORD_KEYS = {'id', 'name', 'base', 'group', 'reviewStatus', 'source', 'license', 'createdAt', 'updatedAt', 'version',
               'thumbnail', 'definition', 'config'}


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


def validate_config(config, label='config'):
    problems = []
    if config is None:
        return problems
    if not isinstance(config, dict):
        return [f'{label} must be an object']
    for group, value in config.items():
        if group not in CONFIG_GROUPS:
            problems.append(f'{label}.{group}: unsupported group')
            continue
        if not isinstance(value, dict):
            problems.append(f'{label}.{group}: must be an object')
            continue
        for key, v in value.items():
            if key not in CONFIG_GROUPS[group]:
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
    if creating:
        problems += validate_definition(record.get('definition'), 'record.definition')
    problems += validate_config(record.get('config'), 'record.config')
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


class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, *a):
        pass

    def translate_path(self, path):
        clean = path.split('?', 1)[0].split('#', 1)[0]
        if MOUNT and clean.startswith(MOUNT_PREFIX):
            target = os.path.normpath(os.path.join(MOUNT, urllib.parse.unquote(clean[len(MOUNT_PREFIX):])))
            return target if target == MOUNT or target.startswith(MOUNT + os.sep) else os.path.join(MOUNT, '__outside__')
        return super().translate_path(path)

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

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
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

    def do_POST(self):
        path = urllib.parse.urlsplit(self.path).path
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

    def do_PUT(self):
        m = re.fullmatch(r'/api/v2/characters/([a-z][a-z0-9_]{0,63})', urllib.parse.urlsplit(self.path).path)
        if not m:
            return self._tra(404, {'error': 'not found'})
        return self._update(m.group(1))

    def do_DELETE(self):
        m = re.fullmatch(r'/api/v2/characters/([a-z][a-z0-9_]{0,63})', urllib.parse.urlsplit(self.path).path)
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
    for folder in (V2_DATA, V2_TRASH, V2_THUMBS, CONFIGS):
        os.makedirs(folder, exist_ok=True)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', CONG), functools.partial(H, directory=GOC))
    print(f'studio:  http://127.0.0.1:{CONG}/studio/', flush=True)
    print(f'V2:      http://127.0.0.1:{CONG}/v2/', flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass

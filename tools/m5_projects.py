#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 5 - unified V2 production project data layer.

Dependency-free, path-independent storage for script versions, narration,
Director handoff, packages and trash.  Every path is resolved from this module
file; nothing is read from or written to a fixed drive or the voice worker.

    python tools/m5_projects.py smoke
"""

import argparse, base64, hashlib, io, json, os, posixpath, re, shutil, struct, sys, tempfile, threading, time, uuid, zipfile
from contextlib import contextmanager
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V2 = os.path.join(ROOT, 'v2')
PROJECTS = os.path.join(V2, 'projects')
TRASH = os.path.join(PROJECTS, '.trash')
DIRECTOR_PROJECTS = os.path.join(V2, 'data', 'director', 'projects')
QA_FILE = os.path.join(ROOT, 'docs', 'qa', 'm5-projects-smoke.json')

SCHEMA_VERSION = 'm5-project/1'
SCRIPT_SCHEMA = 'm5-script/1'
NARRATION_SCHEMA = 'm5-narration/1'
MANIFEST_SCHEMA = 'm5-voice-manifest/1'
PACKAGE_SCHEMA = 'm5-package/1'
HANDOFF_SCHEMA = 'm5-handoff/1'

ID_RE = re.compile(r'^[a-z][a-z0-9_-]{0,47}$')
VERSION_RE = re.compile(r'^v\d{4,6}$')
TASK_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$')
FILE_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$')
STAMP_RE = re.compile(r'(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})')
UNSAFE_PATH_RE = re.compile(r'(?:^[A-Za-z]:[\\/])|(?:^\\\\)|(?:^/)|(?:^|/)\.\.(?:/|$)|(?:^|\\)\.\.(?:\\|$)')
PATH_KEY_RE = re.compile(r'(?:^|[_-])(?:path|file|ref|url|uri|src|href|dir|folder|location)(?:$|[_-])', re.I)
PATH_KEYS = {'path', 'filepath', 'file_path', 'audio_path', 'audioppath', 'finalaudio',
             'subtitlefile', 'contextfile', 'sourcepath', 'absolutepath', 'directory',
             'folder', 'url', 'uri', 'href', 'src'}
DROP_KEYS = {'path', 'filepath', 'file_path', 'audio_path', 'audioppath', 'sourcepath',
             'absolutepath', 'url', 'uri', 'href', 'src', 'directory', 'folder'}
FORBIDDEN_KEYS = {'__proto__', 'prototype', 'constructor'}
STATUS_ORDER = (
    'Render Failed', 'Validation Failed', 'Rendering', 'Render Completed', 'Scene Compiled',
    'Director Plan Imported', 'AI Context Ready', 'Narration Generating', 'Narration Ready',
    'Script Ready', 'Draft',
)
MAX_BYTES = 100 * 1024 * 1024
MAX_PACKAGE_BYTES = 300 * 1024 * 1024
MAX_SCRIPT_BYTES = 4 * 1024 * 1024
MAX_SRT_BYTES = 8 * 1024 * 1024
LOCK_FILE = os.path.join(PROJECTS, '.m5-projects.lock')
THREAD_LOCK = threading.RLock()


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def sha256_text(text):
    return sha256_bytes(text.encode('utf-8'))


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def _reserved(name):
    stem = str(name).split('.', 1)[0].upper()
    return stem in {'CON', 'PRN', 'AUX', 'NUL'} or bool(re.fullmatch(r'(?:COM|LPT)[1-9]', stem))


def valid_id(value):
    return isinstance(value, str) and bool(ID_RE.fullmatch(value)) and not _reserved(value)


def new_id():
    """Collision-resistant lowercase id that also satisfies valid_id()."""
    return 'p' + uuid.uuid4().hex[:11]


def _check_id(pid):
    if not valid_id(pid):
        raise ValueError('project id: use lowercase letters, digits, _ or - (max 48)')
    return pid


def _check_task(task_id):
    if task_id is None:
        return None
    if not isinstance(task_id, str) or not TASK_RE.fullmatch(task_id) or _reserved(task_id):
        raise ValueError('sourceTaskId: invalid task id')
    return task_id


def _check_filename(name, allowed=None):
    if not isinstance(name, str) or not name or '/' in name or '\\' in name:
        raise ValueError('filename: invalid name')
    if UNSAFE_PATH_RE.search(name) or not FILE_RE.fullmatch(name) or _reserved(name):
        raise ValueError('filename: invalid name')
    if allowed and os.path.splitext(name)[1].lower() not in allowed:
        raise ValueError('filename: unsupported extension')
    return name


def _check_text(value, label, limit, allow_empty=True):
    if not isinstance(value, str):
        raise ValueError(f'{label} must be a string')
    if not allow_empty and not value.strip():
        raise ValueError(f'{label} must not be empty')
    if '\x00' in value or len(value.encode('utf-8')) > limit:
        raise ValueError(f'{label} is empty, too long or contains NUL')
    return value


def _check_name(name):
    name = _check_text(name, 'name', 240, allow_empty=False).strip()
    if len(name) > 120 or any(char in name for char in '/\\<>|'):
        raise ValueError('name: required, at most 120 characters, no path characters')
    return name


def _reject_unsafe_keys(value, path='data'):
    if isinstance(value, dict):
        for key, item in value.items():
            text = str(key)
            if text.lower() in FORBIDDEN_KEYS:
                raise ValueError(f'{path}.{text}: prototype-pollution keys are not allowed')
            _reject_unsafe_keys(item, path + '.' + text)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _reject_unsafe_keys(item, f'{path}[{index}]')


def _is_path_key(key):
    text = str(key).lower()
    return text in PATH_KEYS or bool(PATH_KEY_RE.search(text))


def _check_manifest_paths(value, path='manifest'):
    """Reject absolute/traversing paths in data that will be persisted."""
    if isinstance(value, dict):
        for key, item in value.items():
            here = path + '.' + str(key)
            if _is_path_key(key) and isinstance(item, str) and UNSAFE_PATH_RE.search(item.replace('\\', '/')):
                raise ValueError(f'{here}: external paths are not allowed')
            _check_manifest_paths(item, here)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _check_manifest_paths(item, f'{path}[{index}]')


def _ensure_json(value, label):
    _reject_unsafe_keys(value, label)
    try:
        json.dumps(value, ensure_ascii=False)
    except (TypeError, ValueError) as error:
        raise ValueError(f'{label}: not JSON-serializable ({error})')


@contextmanager
def locked(timeout=12):
    """Cross-process and in-process lock; the lock file is removed on release."""
    with THREAD_LOCK:
        os.makedirs(PROJECTS, exist_ok=True)
        deadline = time.monotonic() + timeout
        while True:
            try:
                handle = os.fdopen(os.open(LOCK_FILE, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), 'w')
                break
            except FileExistsError:
                try:
                    stale = time.time() - os.path.getmtime(LOCK_FILE) > 30
                except OSError:
                    stale = True
                if stale:
                    try:
                        os.remove(LOCK_FILE)
                    except OSError:
                        pass
                if time.monotonic() >= deadline:
                    raise TimeoutError('project storage is locked')
                time.sleep(0.01)
        try:
            with handle:
                handle.write(str(os.getpid()))
            yield
        finally:
            try:
                os.remove(LOCK_FILE)
            except OSError:
                pass


def _atomic_bytes(path, raw):
    directory = os.path.dirname(path) or ROOT
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.m5-', suffix='.tmp', dir=directory)
    try:
        with os.fdopen(fd, 'wb') as handle:
            handle.write(raw)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def _atomic_text(path, text):
    _atomic_bytes(path, text.encode('utf-8'))


def _atomic_json(path, value):
    _ensure_json(value, os.path.basename(path))
    _atomic_text(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def _read_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as handle:
            return json.load(handle)
    except (OSError, ValueError, TypeError):
        return default


def _read_text(path, default=''):
    try:
        with open(path, encoding='utf-8') as handle:
            return handle.read()
    except (OSError, UnicodeDecodeError):
        return default


def _goc_rel(path):
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    if rel.startswith('../') or re.match(r'^[A-Za-z]:', rel):
        raise ValueError('path outside the project root is not allowed')
    return rel


def project_dir(pid):
    return os.path.join(PROJECTS, _check_id(pid))


def project_file(pid):
    return os.path.join(project_dir(pid), 'project.json')


def trash_dir(pid):
    return os.path.join(TRASH, _check_id(pid))


def versions_file(pid, directory=None):
    return os.path.join(directory or project_dir(pid), 'script', 'versions.json')


def narration_file(pid, directory=None):
    return os.path.join(directory or project_dir(pid), 'voice', 'narration.json')


def _find_dir(pid):
    _check_id(pid)
    active = os.path.join(PROJECTS, pid)
    if os.path.isdir(active):
        return active
    trashed = os.path.join(TRASH, pid)
    if os.path.isdir(trashed):
        return trashed
    raise ValueError(f'project not found: {pid}')


def _require_active(pid):
    directory = project_dir(pid)
    if not os.path.isdir(directory) or not os.path.isfile(os.path.join(directory, 'project.json')):
        raise ValueError(f'project not found: {pid}')
    return directory


def _meta(directory, pid):
    value = _read_json(os.path.join(directory, 'project.json'))
    if not isinstance(value, dict):
        raise ValueError(f'project metadata is missing: {pid}')
    return value


def _is_trashed(directory):
    return os.path.normcase(os.path.dirname(directory)) == os.path.normcase(TRASH)


def _wav_ok(raw):
    return len(raw) >= 12 and raw[:4] == b'RIFF' and raw[8:12] == b'WAVE'


def _mp3_ok(raw):
    if raw[:3] == b'ID3':
        return True
    if len(raw) < 4 or raw[0] != 0xFF or (raw[1] & 0xE0) != 0xE0:
        return False
    version = (raw[1] >> 4) & 0x03
    layer = (raw[1] >> 1) & 0x03
    bitrate = (raw[2] >> 4) & 0x0F
    return version != 1 and layer != 0 and bitrate not in (0, 15)


def _decode_audio(value, label):
    if value is None:
        return None
    if isinstance(value, (bytes, bytearray)):
        raw = bytes(value)
    elif isinstance(value, str):
        header, separator, encoded = value.strip().partition(',')
        if not separator or ';base64' not in header:
            raise ValueError(f'{label}: expected a base64 data URL')
        try:
            raw = base64.b64decode(''.join(encoded.split()), validate=True)
        except (ValueError, base64.binascii.Error) as error:
            raise ValueError(f'{label}: invalid base64 ({error})')
    else:
        raise ValueError(f'{label}: expected bytes or a base64 data URL')
    if not raw:
        raise ValueError(f'{label} is empty')
    if len(raw) > MAX_BYTES:
        raise ValueError(f'{label} exceeds the 100 MB limit')
    return raw


def _parse_srt(text):
    cues = []
    for block in re.split(r'\r?\n\r?\n+', (text or '').strip()):
        lines = [line for line in block.splitlines() if line.strip()]
        if len(lines) < 2:
            continue
        found = STAMP_RE.search(lines[1])
        if not found:
            continue
        h1, m1, s1, ms1, h2, m2, s2, ms2 = [int(part) for part in found.groups()]
        cues.append({
            'index': int(lines[0]) if lines[0].strip().isdigit() else len(cues) + 1,
            'start': round(h1 * 3600 + m1 * 60 + s1 + ms1 / 1000, 6),
            'end': round(h2 * 3600 + m2 * 60 + s2 + ms2 / 1000, 6),
            'text': '\n'.join(lines[2:]).strip(),
        })
    return cues


def _format_srt(cues):
    def stamp(value):
        ms = int(round(float(value) * 1000))
        hours, ms = divmod(ms, 3600000)
        minutes, ms = divmod(ms, 60000)
        seconds, ms = divmod(ms, 1000)
        return f'{hours:02d}:{minutes:02d}:{seconds:02d},{ms:03d}'

    lines = []
    for index, cue in enumerate(cues, 1):
        lines.append(f"{index}\n{stamp(cue.get('start') or 0)} --> {stamp(cue.get('end') or 0)}\n{cue.get('text', '')}\n")
    return '\n'.join(lines)


def _clean_narration(value, audio_rel):
    """Keep narration data only; asset references become project-relative ids."""
    _ensure_json(value, 'narration')

    def walk(node, path='narration'):
        if isinstance(node, dict):
            result = {}
            for key, item in node.items():
                text = str(key)
                if text.lower() in DROP_KEYS:
                    continue
                if _is_path_key(text) and isinstance(item, str) and UNSAFE_PATH_RE.search(item.replace('\\', '/')):
                    raise ValueError(f'{path}.{text}: external paths are not allowed')
                result[text] = walk(item, path + '.' + text)
            return result
        if isinstance(node, list):
            return [walk(item, f'{path}[{index}]') for index, item in enumerate(node)]
        return node

    def references(node):
        if isinstance(node, dict):
            for key, item in node.items():
                lowered = str(key).lower()
                if lowered == 'audioref':
                    node[key] = audio_rel
                elif lowered == 'audioname':
                    node[key] = posixpath.basename(str(item).replace('\\', '/')) or posixpath.basename(audio_rel)
                else:
                    references(item)
        elif isinstance(node, list):
            for item in node:
                references(item)

    result = walk(value)
    references(result)
    return result


def _current_script(directory):
    path = os.path.join(directory, 'script', 'current.txt')
    text = _read_text(path)
    return text, sha256_text(text), os.path.getsize(path) if os.path.isfile(path) else 0


def _is_stale(directory, script_sha):
    record = _read_json(narration_file('', directory), {}) or {}
    if not isinstance(record, dict) or not record.get('narration'):
        return False
    return record.get('scriptSha256') != script_sha


def _bytes_report(directory):
    report = {'total': 0, 'files': 0, 'script': 0, 'voice': 0, 'context': 0, 'production': 0}
    for root, dirs, names in os.walk(directory):
        dirs[:] = [name for name in dirs if name != '__pycache__']
        for name in names:
            path = os.path.join(root, name)
            if os.path.islink(path) or not os.path.isfile(path):
                continue
            size = os.path.getsize(path)
            rel = os.path.relpath(path, directory).replace(os.sep, '/')
            report['total'] += size
            report['files'] += 1
            if rel.startswith('script/'):
                report['script'] += size
            if rel.startswith('voice/'):
                report['voice'] += size
            if rel.startswith('context/'):
                report['context'] += size
            if rel.startswith(('scenes/', 'render/', 'output/')):
                report['production'] += size
    return report


def _director_render(pid):
    """Read the Director render through the same revision/byte validation as the API.

    A report saying `ok: true` is not proof: earlier hotfix attempts patched the
    fingerprint while the MP4 stayed byte-identical to the baseline.  The
    Director helper now checks compile artifacts, versions, output revision and
    the actual SHA-256/byte count of the named MP4.
    """
    ident = 'm5_' + _check_id(pid)
    tools = os.path.dirname(os.path.abspath(__file__))
    if tools not in sys.path:
        sys.path.insert(0, tools)
    raw = _read_json(os.path.join(DIRECTOR_PROJECTS, ident, 'render.json'), {}) or {}
    if not isinstance(raw, dict):
        raw = {}
    try:
        import v2_director
        status = v2_director.render_output_status(ident) or {}
    except Exception as error:  # defensive: a broken report must not claim success
        status = {'status': 'error', 'reason': str(error)[:200]}
    ok = status.get('status') == 'current'
    # Keep the report's own `ok` for genuine render failures.  A missing or
    # merely stale render must not turn an ordinary project into "Render Failed".
    report = dict(raw)
    report.update({key: value for key, value in status.items() if key not in ('ok',)})
    rel = status.get('output') if isinstance(status.get('output'), str) else None
    return {'ok': ok, 'report': report, 'output': rel, 'exists': ok,
            'verify': {'sha256': status.get('sha256'), 'bytes': status.get('bytes'),
                       'renderedAt': status.get('renderedAt'), 'status': status.get('status'),
                       'reason': status.get('reason')}}


def compute_status(pid):
    """Derive one real pipeline label plus every achieved label from artifacts."""
    directory = _find_dir(pid)
    text, script_sha, _ = _current_script(directory)
    record = _read_json(narration_file('', directory), {}) or {}
    narration = record.get('narration') if isinstance(record, dict) else None
    stale = _is_stale(directory, script_sha)
    has_wav = os.path.isfile(os.path.join(directory, 'voice', 'final.wav'))
    has_mp3 = os.path.isfile(os.path.join(directory, 'voice', 'final.mp3'))
    has_srt = os.path.isfile(os.path.join(directory, 'voice', 'final.srt'))
    generating = isinstance(record, dict) and record.get('status') == 'generating'
    if not generating:
        tasks = os.path.join(directory, 'voice', 'tasks')
        for name in sorted(os.listdir(tasks)) if os.path.isdir(tasks) else []:
            task = _read_json(os.path.join(tasks, name, 'status.json'), {}) or {}
            if task.get('status') == 'generating':
                generating = True
                break
    narration_ready = bool(narration) and (has_wav or has_mp3) and has_srt and not stale
    has_context = os.path.isfile(os.path.join(directory, 'context', 'context.json'))
    plan = _read_json(os.path.join(directory, 'director', 'plan.json'))
    validation = _read_json(os.path.join(directory, 'director', 'validation.json'), {}) or {}
    verdict = validation.get('verdict') if isinstance(validation, dict) else None
    validation_ok = isinstance(verdict, dict) and verdict.get('ok') is True
    validation_failed = isinstance(verdict, dict) and verdict.get('ok') is False
    compile_report = _read_json(os.path.join(directory, 'director', 'compile.json'), {}) or {}
    compiled = bool(compile_report.get('ok'))
    render = _read_json(os.path.join(directory, 'render', 'render.json'), {}) or {}
    director_render = _director_render(pid)
    rendering = render.get('status') in ('running', 'rendering') or render.get('active') is True
    rendered = render.get('ok') is True or director_render['ok']
    render_failed = (render.get('ok') is False or render.get('status') == 'failed'
                     or director_render['report'].get('ok') is False)

    achieved = []
    if text.strip():
        achieved.append('Script Ready')
    if generating:
        achieved.append('Narration Generating')
    if narration_ready:
        achieved.append('Narration Ready')
    if narration_ready and has_context:
        achieved.append('AI Context Ready')
    if narration_ready and isinstance(plan, dict) and validation_ok:
        achieved.append('Director Plan Imported')
    if narration_ready and compiled:
        achieved.append('Scene Compiled')
    if rendering:
        achieved.append('Rendering')
    if rendered:
        achieved.append('Render Completed')
    if render_failed:
        achieved.append('Render Failed')
    if validation_failed:
        achieved.append('Validation Failed')
    labels = [label for label in STATUS_ORDER if label in achieved]
    status = labels[0] if labels else 'Draft'
    flags = {
        'hasScript': bool(text.strip()), 'stale': stale, 'scriptStale': stale,
        'narrationStale': stale, 'narrationGenerating': generating,
        'hasNarration': bool(narration), 'hasWav': has_wav, 'hasMp3': has_mp3,
        'hasSrt': has_srt, 'narrationReady': narration_ready, 'hasContext': has_context,
        'hasPlan': isinstance(plan, dict), 'validationPassed': validation_ok,
        'validationFailed': validation_failed, 'compiled': compiled, 'rendering': rendering,
        'rendered': rendered, 'renderFailed': render_failed, 'trashed': _is_trashed(directory),
        'directorRendered': director_render['ok'], 'directorRenderOutput': director_render['output'],
    }
    reasons = []
    if stale:
        reasons.append('narration was generated from a different script version')
    if validation_failed:
        reasons.append('Director Plan validation failed')
    if render_failed:
        reasons.append('render failed')
    if not reasons:
        reasons.append('derived from persisted project artifacts')
    return {'status': status, 'label': status, 'labels': labels, 'flags': flags,
            'reasons': reasons, 'stale': stale}


def get(pid):
    """Metadata plus computed status, script info, narration summary and sizes."""
    directory = _find_dir(pid)
    meta = _meta(directory, pid)
    text, script_sha, script_bytes = _current_script(directory)
    versions = _read_json(versions_file(pid, directory), {}) or {}
    records = versions.get('versions') if isinstance(versions.get('versions'), list) else []
    record = _read_json(narration_file(pid, directory), {}) or {}
    narration = record.get('narration') if isinstance(record, dict) else None
    summary = {
        'attached': bool(narration), 'status': record.get('status') if isinstance(record, dict) else None,
        'scriptSha256': record.get('scriptSha256') if isinstance(record, dict) else None,
        'scriptVersion': record.get('scriptVersion') if isinstance(record, dict) else None,
        'sourceTaskId': record.get('sourceTaskId') if isinstance(record, dict) else None,
        'duration': (narration or {}).get('duration') if isinstance(narration, dict) else None,
        'segments': len((narration or {}).get('segments') or []) if isinstance(narration, dict) else 0,
        'hasWav': os.path.isfile(os.path.join(directory, 'voice', 'final.wav')),
        'hasMp3': os.path.isfile(os.path.join(directory, 'voice', 'final.mp3')),
        'hasSrt': os.path.isfile(os.path.join(directory, 'voice', 'final.srt')),
        'stale': _is_stale(directory, script_sha),
    }
    director_render = _director_render(pid)
    summary['directorRender'] = {'ok': director_render['ok'], 'output': director_render['output'],
                                 'exists': director_render['exists'], 'verify': director_render['verify']}
    detail = compute_status(pid)
    result = dict(meta)
    result.update({
        'id': pid, 'name': meta.get('name') or pid, 'trashed': detail['flags']['trashed'],
        'script': {
            'currentVersion': meta.get('scriptVersion'), 'selected': versions.get('selected'),
            'sha256': script_sha, 'bytes': script_bytes, 'preview': text[:160],
            'versionCount': len(records), 'versions': [item.get('id') for item in records if isinstance(item, dict)],
        },
        'narration': summary, 'status': detail['status'], 'statusDetail': detail,
        'flags': detail['flags'], 'bytes': _bytes_report(directory),
        'updatedAt': meta.get('updatedAt'),
    })
    return result


def list_all(include_trashed=False):
    """List active projects; trashed projects are opt-in."""
    items = []
    for pid in sorted(os.listdir(PROJECTS)) if os.path.isdir(PROJECTS) else []:
        if not valid_id(pid) or not os.path.isfile(os.path.join(PROJECTS, pid, 'project.json')):
            continue
        items.append(get(pid))
    if include_trashed and os.path.isdir(TRASH):
        for pid in sorted(os.listdir(TRASH)):
            if valid_id(pid) and os.path.isfile(os.path.join(TRASH, pid, 'project.json')):
                items.append(get(pid))
    return items


def create(name, script='', project_id=None):
    """Create the full project skeleton; an optional id supports smoke tests."""
    name = _check_name(name)
    text = _check_text(script, 'script', MAX_SCRIPT_BYTES)
    pid = _check_id(project_id if project_id is not None else new_id())
    with locked():
        if os.path.exists(os.path.join(PROJECTS, pid)) or os.path.exists(os.path.join(TRASH, pid)):
            raise ValueError('project already exists')
        directory = project_dir(pid)
        for part in ('script', 'script/versions', 'voice', 'voice/tasks', 'context',
                     'director', 'scenes', 'render', 'output'):
            os.makedirs(os.path.join(directory, *part.split('/')), exist_ok=True)
        now = utc_now()
        script_sha = sha256_text(text)
        versions, selected = [], None
        if text:
            selected = 'v0001'
            record = {'id': selected, 'savedAt': now, 'bytes': len(text.encode('utf-8')),
                      'sha256': script_sha, 'note': 'initial script'}
            versions.append(record)
            _atomic_text(os.path.join(directory, 'script', 'versions', selected + '.txt'), text)
        _atomic_text(os.path.join(directory, 'script', 'current.txt'), text)
        _atomic_json(versions_file(pid, directory), {'schemaVersion': SCRIPT_SCHEMA, 'versions': versions, 'selected': selected})
        _atomic_json(narration_file(pid, directory), {
            'schemaVersion': NARRATION_SCHEMA, 'narration': None, 'attachedAt': None,
            'scriptSha256': None, 'scriptVersion': None, 'sourceTaskId': None, 'status': 'empty',
        })
        meta = {
            'schemaVersion': SCHEMA_VERSION, 'id': pid, 'name': name,
            'orientation': 'landscape', 'resolution': {'width': 1920, 'height': 1080}, 'fps': 30,
            'snapshots': {}, 'createdAt': now, 'updatedAt': now, 'version': 1,
            'scriptVersion': selected, 'scriptSha256': script_sha if text else None,
        }
        _atomic_json(project_file(pid), meta)
    return get(pid)


def update_settings(pid, settings):
    """Update only orientation/resolution/fps for an existing active project."""
    if not isinstance(settings, dict):
        raise ValueError('settings must be a JSON object')
    allowed = set(settings) - {'orientation', 'resolution', 'fps'}
    if allowed:
        raise ValueError('unsupported setting: ' + ', '.join(sorted(allowed)[:8]))
    orientation = settings.get('orientation')
    if orientation is not None and orientation not in ('landscape', 'portrait', 'vertical', 'square'):
        raise ValueError('orientation: invalid value')
    fps = settings.get('fps')
    if fps is not None and (isinstance(fps, bool) or not isinstance(fps, int) or fps not in (24, 25, 30, 60)):
        raise ValueError('fps: expected 24, 25, 30 or 60')
    resolution = settings.get('resolution')
    if resolution is not None:
        if not isinstance(resolution, dict) or set(resolution) - {'width', 'height'}:
            raise ValueError('resolution: width and height are required')
        width, height = resolution.get('width'), resolution.get('height')
        if (isinstance(width, bool) or not isinstance(width, int) or not 320 <= width <= 4096
                or isinstance(height, bool) or not isinstance(height, int) or not 320 <= height <= 4096):
            raise ValueError('resolution: width/height must be between 320 and 4096')
    with locked():
        directory = _require_active(pid)
        meta = _meta(directory, pid)
        if orientation is not None:
            meta['orientation'] = orientation
        if fps is not None:
            meta['fps'] = fps
        if resolution is not None:
            meta['resolution'] = {'width': int(resolution['width']), 'height': int(resolution['height'])}
        meta['updatedAt'] = utc_now()
        meta['version'] = int(meta.get('version') or 1) + 1
        _atomic_json(os.path.join(directory, 'project.json'), meta)
    return get(pid)


def _save_script_unlocked(pid, text, note):
    directory = _require_active(pid)
    meta = _meta(directory, pid)
    script_sha = sha256_text(text)
    _, current_sha, _ = _current_script(directory)
    versions_path = versions_file(pid, directory)
    versions_doc = _read_json(versions_path, {}) or {}
    records = versions_doc.get('versions') if isinstance(versions_doc.get('versions'), list) else []
    if current_sha == script_sha and records:
        record = dict(records[-1])
        record['unchanged'] = True
        record['stale'] = _is_stale(directory, script_sha)
        return record
    numbers = [int(item['id'][1:]) for item in records
               if isinstance(item, dict) and isinstance(item.get('id'), str)
               and item['id'].startswith('v') and item['id'][1:].isdigit()]
    number = max(numbers, default=0) + 1
    if number > 999999:
        raise ValueError('script version limit reached')
    version_id = f'v{number:04d}'
    record = {'id': version_id, 'savedAt': utc_now(), 'bytes': len(text.encode('utf-8')),
              'sha256': script_sha, 'note': note}
    _atomic_text(os.path.join(directory, 'script', 'versions', version_id + '.txt'), text)
    _atomic_text(os.path.join(directory, 'script', 'current.txt'), text)
    records.append(record)
    _atomic_json(versions_path, {'schemaVersion': SCRIPT_SCHEMA, 'versions': records, 'selected': version_id})
    meta.update({'scriptVersion': version_id, 'scriptSha256': script_sha,
                 'updatedAt': utc_now(), 'version': int(meta.get('version') or 1) + 1})
    _atomic_json(project_file(pid), meta)
    result = dict(record)
    result.update({'unchanged': False, 'stale': _is_stale(directory, script_sha)})
    return result


def save_script(pid, text, note=''):
    """Save a new immutable script version.  Narration files are never touched."""
    text = _check_text(text, 'script', MAX_SCRIPT_BYTES, allow_empty=False)
    note = _check_text(note, 'note', 240)
    with locked():
        return _save_script_unlocked(pid, text, note)


def select_version(pid, version_id):
    """Select an existing script version without changing generated narration."""
    if not isinstance(version_id, str) or not VERSION_RE.fullmatch(version_id):
        raise ValueError('version_id: invalid script version')
    with locked():
        directory = _require_active(pid)
        versions_path = versions_file(pid, directory)
        doc = _read_json(versions_path, {}) or {}
        records = doc.get('versions') if isinstance(doc.get('versions'), list) else []
        record = next((item for item in records if isinstance(item, dict) and item.get('id') == version_id), None)
        source = os.path.join(directory, 'script', 'versions', version_id + '.txt')
        if record is None or not os.path.isfile(source):
            raise ValueError(f'script version not found: {version_id}')
        text = _read_text(source)
        _atomic_text(os.path.join(directory, 'script', 'current.txt'), text)
        doc['selected'] = version_id
        _atomic_json(versions_path, doc)
        meta = _meta(directory, pid)
        meta.update({'scriptVersion': version_id, 'scriptSha256': sha256_text(text),
                     'updatedAt': utc_now(), 'version': int(meta.get('version') or 1) + 1})
        _atomic_json(project_file(pid), meta)
        result = dict(record)
        result.update({'selectedAt': meta['updatedAt'], 'stale': _is_stale(directory, sha256_text(text))})
        return result


def get_narration(pid):
    directory = _find_dir(pid)
    value = _read_json(narration_file(pid, directory))
    if not isinstance(value, dict):
        raise ValueError(f'narration not found: {pid}')
    return value


def attach_narration(pid, narration, audio_wav=None, audio_mp3=None, srt_text=None, source_task_id=None):
    """Attach a narration document and copy audio/subtitles into the project."""
    if not isinstance(narration, dict):
        raise ValueError('narration must be a dict')
    with locked():
        directory = _require_active(pid)
        meta = _meta(directory, pid)
        wav = _decode_audio(audio_wav, 'audio_wav')
        mp3 = _decode_audio(audio_mp3, 'audio_mp3')
        if wav is not None and not _wav_ok(wav):
            raise ValueError('audio_wav: missing RIFF/WAVE magic')
        if mp3 is not None and not _mp3_ok(mp3):
            raise ValueError('audio_mp3: missing ID3 or MPEG frame magic')
        task_id = _check_task(source_task_id)
        audio_rel = 'voice/final.mp3' if mp3 is not None else 'voice/final.wav'
        clean = _clean_narration(narration, audio_rel)
        if srt_text is None:
            cues = clean.get('subtitleCues')
            if not isinstance(cues, list) or not cues:
                cues = [{'start': item.get('start', 0), 'end': item.get('end', 0), 'text': item.get('text', '')}
                        for item in clean.get('segments') or [] if isinstance(item, dict)]
            srt_text = _format_srt(cues)
        srt_text = _check_text(srt_text, 'srt_text', MAX_SRT_BYTES)
        script_sha, _, _ = (lambda parts: (parts[1], parts[0], parts[2]))(_current_script(directory))
        now = utc_now()
        voice = os.path.join(directory, 'voice')
        files = []
        if wav is not None:
            _atomic_bytes(os.path.join(voice, 'final.wav'), wav)
            files.append({'name': 'final.wav', 'bytes': len(wav), 'sha256': sha256_bytes(wav)})
        if mp3 is not None:
            _atomic_bytes(os.path.join(voice, 'final.mp3'), mp3)
            files.append({'name': 'final.mp3', 'bytes': len(mp3), 'sha256': sha256_bytes(mp3)})
        _atomic_text(os.path.join(voice, 'final.srt'), srt_text)
        files.append({'name': 'final.srt', 'bytes': len(srt_text.encode('utf-8')), 'sha256': sha256_text(srt_text)})

        audio_info = dict(clean.get('audio') if isinstance(clean.get('audio'), dict) else {})
        audio_info.update({
            'codec': 'mp3' if mp3 is not None else ('wav' if wav is not None else None),
            'format': 'mp3' if mp3 is not None else ('wav' if wav is not None else None),
            'size': len(mp3) if mp3 is not None else (len(wav) if wav is not None else 0),
            'sha256': sha256_bytes(mp3) if mp3 is not None else (sha256_bytes(wav) if wav is not None else None),
        })
        clean['audio'] = audio_info
        clean.setdefault('duration', float(audio_info.get('duration') or 0))
        clean.setdefault('originalText', _read_text(os.path.join(directory, 'script', 'current.txt')))
        record = {
            'schemaVersion': NARRATION_SCHEMA, 'narration': clean, 'attachedAt': now,
            'scriptSha256': script_sha, 'scriptVersion': meta.get('scriptVersion'),
            'sourceTaskId': task_id, 'status': 'ready',
        }
        _atomic_json(narration_file(pid, directory), record)
        manifest = {
            'schemaVersion': MANIFEST_SCHEMA, 'projectId': pid, 'attachedAt': now,
            'scriptSha256': script_sha, 'sourceTaskId': task_id, 'files': files,
        }
        _atomic_json(os.path.join(voice, 'manifest.json'), manifest)
        if task_id:
            task_path = os.path.join(voice, 'tasks', task_id)
            os.makedirs(task_path, exist_ok=True)
            _atomic_json(os.path.join(task_path, 'status.json'), {
                'taskId': task_id, 'status': 'ready', 'updatedAt': now,
                'scriptSha256': script_sha, 'files': files,
            })
        meta.update({'updatedAt': now, 'version': int(meta.get('version') or 1) + 1})
        _atomic_json(project_file(pid), meta)
        return {'ok': True, 'projectId': pid, 'attachedAt': now, 'scriptSha256': script_sha,
                'stale': False, 'sourceTaskId': task_id, 'files': files, 'narration': clean}


def import_audio(pid, filename, raw):
    """Validate and copy a .wav/.mp3/.srt/.json asset into voice/imports/."""
    name = _check_filename(filename, ('.wav', '.mp3', '.srt', '.json'))
    if not isinstance(raw, (bytes, bytearray)):
        raise ValueError('raw must be bytes')
    data = bytes(raw)
    if not data:
        raise ValueError('raw is empty')
    if len(data) > MAX_BYTES:
        raise ValueError('raw exceeds the 100 MB limit')
    extension = os.path.splitext(name)[1].lower()
    if extension == '.wav' and not _wav_ok(data):
        raise ValueError('import_audio: missing RIFF/WAVE magic')
    if extension == '.mp3' and not _mp3_ok(data):
        raise ValueError('import_audio: missing ID3 or MPEG frame magic')
    if extension == '.srt':
        _check_text(data.decode('utf-8', 'strict'), 'srt', MAX_SRT_BYTES)
    if extension == '.json':
        try:
            manifest = json.loads(data.decode('utf-8'))
        except (UnicodeDecodeError, ValueError) as error:
            raise ValueError(f'import_audio: invalid manifest JSON ({error})')
        _reject_unsafe_keys(manifest, 'manifest')
        _check_manifest_paths(manifest, 'manifest')
    with locked():
        directory = _require_active(pid)
        target = os.path.join(directory, 'voice', 'imports', name)
        _atomic_bytes(target, data)
        index_path = os.path.join(directory, 'voice', 'imports', 'index.json')
        index = _read_json(index_path, {}) or {}
        items = index.get('items') if isinstance(index.get('items'), list) else []
        record = {'name': name, 'kind': extension[1:], 'bytes': len(data),
                  'sha256': sha256_bytes(data), 'importedAt': utc_now(),
                  'path': _goc_rel(target)}
        items = [item for item in items if not (isinstance(item, dict) and item.get('name') == name)]
        items.append(record)
        items.sort(key=lambda item: str(item.get('name')))
        _atomic_json(index_path, {'schemaVersion': 'm5-imports/1', 'items': items})
        return record


def handoff_to_director(pid):
    """Create/refresh an M4-shaped Director project under an m5_ id, idempotently."""
    with locked():
        directory = _require_active(pid)
        meta = _meta(directory, pid)
        record = get_narration(pid)
        narration = record.get('narration')
        if not isinstance(narration, dict):
            raise ValueError('attach narration before Director handoff')
        mp3_path = os.path.join(directory, 'voice', 'final.mp3')
        if not os.path.isfile(mp3_path):
            raise ValueError('MP3 narration is required for Director handoff')
        with open(mp3_path, 'rb') as handle:
            mp3 = handle.read()
        srt = _read_text(os.path.join(directory, 'voice', 'final.srt'))
        # Never copy a previous context.json here.  It can contain stale
        # approval/productionReady prose from an older handoff.  The Director
        # context is regenerated by v2_director.export_context() below.
        legacy_id = 'm5_' + pid
        if not legacy_id.startswith('m5_'):
            raise ValueError('refusing to write a non-M5 Director project')
        target_file = os.path.join(DIRECTOR_PROJECTS, legacy_id + '.json')
        target_dir = os.path.join(DIRECTOR_PROJECTS, legacy_id)
        if os.path.exists(target_file) and not os.path.isfile(target_file):
            raise ValueError('Director handoff target is not a file')
        existing = _read_json(target_file)
        if os.path.isfile(target_file) and not isinstance(existing, dict):
            raise ValueError('refusing to overwrite an unreadable Director project')
        if isinstance(existing, dict) and existing.get('id') != legacy_id:
            raise ValueError('refusing to overwrite a foreign Director project')

        source = {
            'projectId': pid, 'metaVersion': meta.get('version'), 'scriptSha256': record.get('scriptSha256'),
            'narrationSha256': sha256_bytes(json.dumps(record, ensure_ascii=False, sort_keys=True).encode('utf-8')),
            'mp3Sha256': sha256_bytes(mp3), 'srtSha256': sha256_text(srt),
        }
        fingerprint = sha256_bytes(json.dumps(source, ensure_ascii=False, sort_keys=True).encode('utf-8'))
        expected = [os.path.join(target_dir, 'narration.json'), os.path.join(target_dir, 'audio', 'final.mp3'),
                    os.path.join(target_dir, 'audio', 'final.srt'), os.path.join(target_dir, 'subtitles.srt')]
        if isinstance(existing, dict):
            previous = existing.get('m5Handoff') or {}
            if (isinstance(previous, dict) and previous.get('fingerprint') == fingerprint
                    and all(os.path.isfile(path) for path in expected)):
                return {'ok': True, 'id': legacy_id, 'projectId': legacy_id, 'refreshed': False,
                        'revision': int(previous.get('revision') or 1), 'fingerprint': fingerprint,
                        'projectFile': _goc_rel(target_file), 'directory': _goc_rel(target_dir)}

        revision = int(((existing or {}).get('m5Handoff') or {}).get('revision') or 0) + 1
        now = utc_now()
        audio_rel = _goc_rel(os.path.join(target_dir, 'audio', 'final.mp3'))
        srt_rel = _goc_rel(os.path.join(target_dir, 'audio', 'final.srt'))
        legacy_narration = dict(narration)
        audio_info = dict(narration.get('audio') or {})
        audio_info.update({'codec': 'mp3', 'format': 'mp3', 'size': len(mp3),
                           'sha256': sha256_bytes(mp3), 'integrity': 'copied from unified project'})
        legacy_narration['audio'] = audio_info
        legacy_narration['duration'] = float(narration.get('duration') or audio_info.get('duration') or 0)
        segments = []
        for index, segment in enumerate(narration.get('segments') or []):
            if not isinstance(segment, dict):
                continue
            item = dict(segment)
            item.setdefault('id', f'seg_{index}')
            item['audioName'] = 'final.mp3'
            item['audioRef'] = audio_rel
            segments.append(item)
        legacy_narration['segments'] = segments
        if not legacy_narration.get('subtitleCues'):
            legacy_narration['subtitleCues'] = _parse_srt(srt)
        legacy_narration.setdefault('taskId', record.get('sourceTaskId') or legacy_id)
        legacy_narration.setdefault('originalText', _read_text(os.path.join(directory, 'script', 'current.txt')))
        handoff = {'schema': HANDOFF_SCHEMA, 'sourceProjectId': pid, 'revision': revision,
                   'handoffAt': now, 'fingerprint': fingerprint}
        legacy = {
            'id': legacy_id, 'name': meta.get('name') or legacy_id,
            'orientation': meta.get('orientation') or 'landscape',
            'resolution': meta.get('resolution') or {'width': 1920, 'height': 1080},
            'fps': int(meta.get('fps') or 30), 'snapshots': meta.get('snapshots') or {},
            'createdAt': (existing or {}).get('createdAt') or now, 'updatedAt': now,
            'version': int((existing or {}).get('version') or 0) + 1,
            'narration': legacy_narration,
            'narrationImport': {
                'sourceId': record.get('sourceTaskId') or legacy_id, 'importedAt': now,
                'finalAudio': audio_rel, 'subtitleFile': srt_rel, 'sourceProjectId': pid,
                'scriptSha256': record.get('scriptSha256'), 'scriptVersion': record.get('scriptVersion'),
                'stale': bool(_is_stale(directory, _current_script(directory)[1])),
                'handoffRevision': revision, 'handoffFingerprint': fingerprint,
            },
            'm5Handoff': handoff,
        }
        _check_manifest_paths(legacy, 'handoff')
        _ensure_json(legacy, 'handoff')

        os.makedirs(os.path.join(target_dir, 'audio'), exist_ok=True)
        _atomic_bytes(os.path.join(target_dir, 'audio', 'final.mp3'), mp3)
        _atomic_bytes(os.path.join(target_dir, 'audio', 'final.srt'), srt.encode('utf-8'))
        _atomic_text(os.path.join(target_dir, 'subtitles.srt'), srt)
        _atomic_json(os.path.join(target_dir, 'narration.json'), {
            'schemaVersion': NARRATION_SCHEMA, 'sourceId': legacy_narration.get('taskId'),
            'importedAt': now, 'narration': legacy_narration, 'm5Handoff': handoff,
        })
        _atomic_json(target_file, legacy)
        # Regenerate both files from the current project instead of inheriting
        # stale bytes.  If the Director layer is unavailable, leave no copied
        # context behind; the explicit context endpoint will regenerate it.
        try:
            import v2_director
            v2_director.export_context(legacy_id)
        except Exception:
            stale_context = os.path.join(target_dir, 'context.json')
            if os.path.isfile(stale_context):
                os.remove(stale_context)
        return {'ok': True, 'id': legacy_id, 'projectId': legacy_id, 'refreshed': True,
                'revision': revision, 'fingerprint': fingerprint,
                'projectFile': _goc_rel(target_file), 'directory': _goc_rel(target_dir)}


def _package_name(path, directory):
    rel = os.path.relpath(path, directory).replace(os.sep, '/')
    parts = rel.split('/')
    if rel.startswith('/') or ':' in parts[0] or '..' in parts or any(not part for part in parts):
        raise ValueError(f'unsafe package member: {rel}')
    return rel


def export_package(pid):
    """Export all project files in a zip using relative member names only."""
    with locked():
        directory = _require_active(pid)
        buffer = io.BytesIO()
        names = []
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
            for root, dirs, files in os.walk(directory):
                dirs[:] = sorted(name for name in dirs if name != '__pycache__' and not name.startswith('.'))
                for name in sorted(files):
                    path = os.path.join(root, name)
                    if os.path.islink(path) or not os.path.isfile(path) or name.startswith('.m5-') or name.endswith('.tmp'):
                        continue
                    rel = _package_name(path, directory)
                    if rel == 'package.json':
                        continue
                    archive.write(path, rel)
                    names.append(rel)
            meta = {'schemaVersion': PACKAGE_SCHEMA, 'projectId': pid, 'exportedAt': utc_now(), 'files': sorted(names)}
            archive.writestr('package.json', json.dumps(meta, ensure_ascii=False, indent=2) + '\n')
        return buffer.getvalue()


def delete_output(pid, rel_path, confirm=False):
    """Quarantine one real output file and append an auditable record.

    `rel_path` is repository-relative (as returned by the outputs API). Only
    files inside the project's render/output folders or the M5 Director output
    directory for that same project can be removed. Nothing is ever deleted by
    a URL alone: an explicit `confirm=True` is required at this layer.
    """
    if confirm is not True:
        raise ValueError('explicit confirmation is required to delete an output')
    if not isinstance(rel_path, str) or not rel_path or '\\' in rel_path:
        raise ValueError('invalid output path')
    candidate = rel_path.lstrip('/')
    if candidate.startswith(('v2/projects/', 'v2/output/', 'v2/data/director/projects/')) is False:
        raise ValueError('output path is outside the allowed output roots')
    parts = re.split(r'[\\/]+', candidate)
    if '..' in parts or any(part in ('', '.') for part in parts):
        raise ValueError('unsafe output path')
    if re.search(r'[\x00-\x1f\x7f]', candidate):
        raise ValueError('unsafe output path')

    with locked():
        directory = _require_active(pid)
        target = os.path.realpath(os.path.join(ROOT, *candidate.split('/')))
        root_real = os.path.realpath(ROOT)
        try:
            target.relative_to(root_real)
        except ValueError as error:
            raise ValueError('output path is outside the project root') from error
        legacy = 'm5_' + pid
        allowed_roots = [
            os.path.realpath(os.path.join(directory, 'render')),
            os.path.realpath(os.path.join(directory, 'output')),
            os.path.realpath(os.path.join(ROOT, 'v2', 'output')),
            os.path.realpath(os.path.join(DIRECTOR_PROJECTS, legacy)),
        ]
        if not any(target == root or root in target.parents for root in allowed_roots):
            raise ValueError('output path is not owned by this project')
        if target in allowed_roots:
            raise ValueError('output root directories cannot be deleted')
        if os.path.islink(target) or not os.path.isfile(target):
            raise ValueError('output file not found')

        rel = _goc_rel(target)
        if rel.startswith('v2/output/'):
            if os.path.basename(target) != legacy + '-director.mp4':
                raise ValueError('only this project\'s Director video can be deleted')
        if rel.startswith('v2/data/director/projects/'):
            parent = os.path.basename(os.path.dirname(target))
            if parent != legacy or os.path.basename(target) not in ('render.json', 'render.log'):
                raise ValueError('only this project\'s Director render report can be deleted')

        digest = hashlib.sha256()
        with open(target, 'rb') as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b''):
                digest.update(block)
        size = os.path.getsize(target)
        quarantine = os.path.join(directory, '.trash-outputs')
        os.makedirs(quarantine, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        safe_name = re.sub(r'[^A-Za-z0-9._-]+', '_', os.path.basename(target))[:96]
        moved = os.path.join(quarantine, stamp + '_' + safe_name)
        if os.path.exists(moved):
            raise ValueError('quarantine name collision; retry')
        os.replace(target, moved)
        audit_path = os.path.join(directory, 'render', 'output-audit.json')
        audit = _read_json(audit_path, {'schemaVersion': 'm5-output-audit/1', 'items': []}) or {}
        items = audit.get('items') if isinstance(audit.get('items'), list) else []
        items.append({
            'action': 'delete', 'path': rel, 'movedTo': _goc_rel(moved),
            'bytes': size, 'sha256': digest.hexdigest(), 'at': utc_now(),
        })
        audit.update({'schemaVersion': 'm5-output-audit/1', 'items': items[-500:]})
        _atomic_json(audit_path, audit)
        return {'ok': True, 'path': rel, 'movedTo': _goc_rel(moved),
                'bytes': size, 'sha256': digest.hexdigest(), 'audit': _goc_rel(audit_path)}


def _validate_member(name):
    if not isinstance(name, str) or not name or '\x00' in name or '\\' in name:
        raise ValueError(f'unsafe zip member: {name!r}')
    if name.startswith(('/', '\\')) or re.match(r'^[A-Za-z]:', name):
        raise ValueError(f'unsafe zip member: {name!r}')
    parts = [part for part in name.split('/') if part]
    if not parts or any(part in ('.', '..') or _reserved(part) for part in parts):
        raise ValueError(f'unsafe zip member: {name!r}')
    return '/'.join(parts)


def _rewrite_ids(directory, old_id, new_id):
    for root, dirs, files in os.walk(directory):
        dirs[:] = [name for name in dirs if not name.startswith('.')]
        for name in files:
            if not name.endswith('.json') or name == 'package.json':
                continue
            path = os.path.join(root, name)
            value = _read_json(path)
            if not isinstance(value, dict):
                continue

            def walk(node):
                if isinstance(node, dict):
                    for key, item in node.items():
                        if str(key).lower() in ('id', 'projectid', 'sourceprojectid', 'pid') and item == old_id:
                            node[key] = new_id
                        elif isinstance(item, str) and _is_path_key(key) and old_id in item:
                            node[key] = item.replace(old_id, new_id)
                        else:
                            walk(item)
                elif isinstance(node, list):
                    for item in node:
                        walk(item)

            walk(value)
            _atomic_json(path, value)


def import_package(raw):
    """Import a package from bytes, always under a freshly generated id."""
    if not isinstance(raw, (bytes, bytearray)):
        raise ValueError('raw package must be bytes')
    data = bytes(raw)
    if not data or len(data) > MAX_PACKAGE_BYTES:
        raise ValueError('raw package is empty or too large')
    entries, seen, total = [], set(), 0
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for info in archive.infolist():
                name = _validate_member(info.filename)
                if info.is_dir():
                    continue
                if name in seen:
                    raise ValueError(f'duplicate zip member: {name}')
                seen.add(name)
                if info.flag_bits & 0x1:
                    raise ValueError(f'encrypted zip member: {name}')
                if (info.external_attr >> 16) & 0o170000 == 0o120000:
                    raise ValueError(f'symlink zip member: {name}')
                total += info.file_size
                if info.file_size > MAX_BYTES or total > MAX_PACKAGE_BYTES:
                    raise ValueError('package exceeds the size limit')
                entries.append((name, archive.read(info)))
    except zipfile.BadZipFile as error:
        raise ValueError(f'invalid package: {error}')

    metadata = [value for name, value in entries if name == 'project.json']
    if len(metadata) != 1:
        raise ValueError('package must contain exactly one project.json')
    try:
        meta = json.loads(metadata[0].decode('utf-8'))
    except (UnicodeDecodeError, ValueError) as error:
        raise ValueError(f'invalid project.json ({error})')
    if not isinstance(meta, dict) or not isinstance(meta.get('id'), str):
        raise ValueError('project.json: missing id')
    old_id = meta['id']
    if not 1 <= len(old_id) <= 120 or UNSAFE_PATH_RE.search(old_id):
        raise ValueError('project.json: invalid packed id')
    for name, value in entries:
        if name.endswith('.json'):
            try:
                parsed = json.loads(value.decode('utf-8'))
            except (UnicodeDecodeError, ValueError) as error:
                raise ValueError(f'{name}: invalid JSON ({error})')
            _reject_unsafe_keys(parsed, name)
            _check_manifest_paths(parsed, name)

    new_pid = new_id()
    with locked():
        if os.path.exists(project_dir(new_pid)):
            raise ValueError('generated project id already exists')
        staging = os.path.join(PROJECTS, '.stage-' + new_pid)
        shutil.rmtree(staging, ignore_errors=True)
        os.makedirs(staging)
        try:
            for name, value in entries:
                if name == 'package.json':
                    continue
                target = os.path.join(staging, *name.split('/'))
                os.makedirs(os.path.dirname(target), exist_ok=True)
                if os.path.commonpath([os.path.abspath(target), os.path.abspath(staging)]) != os.path.abspath(staging):
                    raise ValueError(f'unsafe zip member: {name}')
                _atomic_bytes(target, value)
            _rewrite_ids(staging, old_id, new_pid)
            now = utc_now()
            current = _read_json(os.path.join(staging, 'project.json'), {}) or {}
            current['id'] = new_pid
            current['name'] = _check_name(str(current.get('name') or new_pid) + ' (imported)')
            current['createdAt'] = now
            current['updatedAt'] = now
            current['version'] = int(current.get('version') or 1) + 1
            current['importedFrom'] = old_id
            current['importedAt'] = now
            _atomic_json(os.path.join(staging, 'project.json'), current)
            os.replace(staging, project_dir(new_pid))
        except BaseException:
            shutil.rmtree(staging, ignore_errors=True)
            raise
    result = get(new_pid)
    result['importedFrom'] = old_id
    return result


def rename(pid, name):
    name = _check_name(name)
    with locked():
        directory = _require_active(pid)
        meta = _meta(directory, pid)
        meta.update({'name': name, 'updatedAt': utc_now(), 'version': int(meta.get('version') or 1) + 1})
        _atomic_json(project_file(pid), meta)
    return get(pid)


def duplicate(pid, new_name=None):
    with locked():
        source = _require_active(pid)
        meta = _meta(source, pid)
        name = _check_name(new_name or (str(meta.get('name') or pid) + ' (copy)'))
        target_id = new_id()
        staging = os.path.join(PROJECTS, '.stage-' + target_id)
        shutil.rmtree(staging, ignore_errors=True)
        os.makedirs(staging)
        try:
            for root, dirs, files in os.walk(source):
                dirs[:] = sorted(item for item in dirs if item != '__pycache__' and not item.startswith('.'))
                rel_root = os.path.relpath(root, source)
                destination_root = staging if rel_root == '.' else os.path.join(staging, rel_root)
                os.makedirs(destination_root, exist_ok=True)
                for item in sorted(files):
                    if item.startswith('.m5-') or item.endswith('.tmp'):
                        continue
                    path = os.path.join(root, item)
                    if os.path.islink(path) or not os.path.isfile(path):
                        continue
                    shutil.copy2(path, os.path.join(destination_root, item))
            _rewrite_ids(staging, pid, target_id)
            now = utc_now()
            current = _read_json(os.path.join(staging, 'project.json'), {}) or {}
            current.update({'id': target_id, 'name': name, 'createdAt': now, 'updatedAt': now,
                            'version': int(current.get('version') or 1) + 1, 'duplicatedFrom': pid})
            _atomic_json(os.path.join(staging, 'project.json'), current)
            os.replace(staging, project_dir(target_id))
        except BaseException:
            shutil.rmtree(staging, ignore_errors=True)
            raise
    return get(target_id)


def trash(pid):
    with locked():
        source = _require_active(pid)
        target = trash_dir(pid)
        os.makedirs(TRASH, exist_ok=True)
        if os.path.exists(target):
            raise ValueError('project is already trashed')
        meta = _meta(source, pid)
        meta.update({'trashed': True, 'trashedAt': utc_now(),
                     'version': int(meta.get('version') or 1) + 1})
        _atomic_json(project_file(pid), meta)
        os.replace(source, target)
    return {'ok': True, 'pid': pid, 'action': 'trash', 'trashed': True,
            'path': _goc_rel(target)}


def restore(pid):
    with locked():
        source = trash_dir(pid)
        if not os.path.isdir(source) or not os.path.isfile(os.path.join(source, 'project.json')):
            raise ValueError(f'trashed project not found: {pid}')
        target = project_dir(pid)
        if os.path.exists(target):
            raise ValueError('an active project already uses this id')
        meta = _meta(source, pid)
        meta.update({'trashed': False, 'trashedAt': None, 'updatedAt': utc_now(),
                     'version': int(meta.get('version') or 1) + 1})
        _atomic_json(os.path.join(source, 'project.json'), meta)
        os.replace(source, target)
    return get(pid)


def delete_permanent(pid, confirm=False):
    """Hard delete from active storage or trash; never without confirm=True."""
    if confirm is not True:
        raise ValueError('confirm=True is required for permanent deletion')
    with locked():
        _check_id(pid)
        active = os.path.join(PROJECTS, pid)
        trashed = os.path.join(TRASH, pid)
        if os.path.isdir(active) and os.path.isfile(os.path.join(active, 'project.json')):
            target, origin = active, 'active'
        elif os.path.isdir(trashed) and os.path.isfile(os.path.join(trashed, 'project.json')):
            target, origin = trashed, 'trash'
        else:
            raise ValueError(f'project not found: {pid}')
        shutil.rmtree(target)
    return {'ok': True, 'pid': pid, 'action': 'delete_permanent', 'deleted': True, 'from': origin}


def _smoke_audio():
    samples = b'\x00\x00' * 800
    fmt = struct.pack('<HHIIHH', 1, 1, 8000, 16000, 2, 16)
    riff = b'fmt ' + struct.pack('<I', len(fmt)) + fmt + b'data' + struct.pack('<I', len(samples)) + samples
    wav = b'RIFF' + struct.pack('<I', len(riff) + 4) + b'WAVE' + riff
    frame = b'\xff\xfb\x90\x64' + b'\x00' * 413
    mp3 = b'ID3\x03\x00\x00\x00\x00\x00\x00' + frame * 3
    return wav, mp3


def smoke():
    """Create a temporary project, exercise the API, clean up and write evidence."""
    checks = []

    def check(name, passed, detail=''):
        checks.append({'name': name, 'pass': bool(passed), 'detail': str(detail)[:400]})

    script = 'M5 smoke script.\\nLine two.'
    changed = script + '\\nChanged line.'
    wav, mp3 = _smoke_audio()
    srt = '1\\n00:00:00,000 --> 00:00:00,300\\nSmoke line one.\\n\\n2\\n00:00:00,300 --> 00:00:00,600\\nSmoke line two.\\n'
    narration = {
        'source': 'm5-smoke', 'duration': 0.6, 'originalText': script,
        'segments': [
            {'id': 'seg_0', 'index': 0, 'text': 'Smoke line one.', 'start': 0.0, 'end': 0.3},
            {'id': 'seg_1', 'index': 1, 'text': 'Smoke line two.', 'start': 0.3, 'end': 0.6},
        ],
        'subtitleCues': [
            {'index': 1, 'start': 0.0, 'end': 0.3, 'text': 'Smoke line one.'},
            {'index': 2, 'start': 0.3, 'end': 0.6, 'text': 'Smoke line two.'},
        ],
    }
    pid = 'm5smoke' + uuid.uuid4().hex[:8]
    legacy_id = 'm5_' + pid
    created = [pid]
    imported_id = None
    hashes = {}
    details = {}
    projects_existed = os.path.isdir(PROJECTS)
    trash_existed = os.path.isdir(TRASH)
    try:
        project = create('M5 Smoke Project', script, project_id=pid)
        check('create.id', project['id'] == pid, project['id'])
        check('create.layout', all(os.path.exists(os.path.join(project_dir(pid), *part.split('/')))
                                   for part in ('script/versions', 'voice/tasks', 'context', 'director',
                                                'scenes', 'render', 'output')), True)
        version_id = project['script']['currentVersion']
        check('create.scriptVersion', version_id == 'v0001', version_id)
        hashes['scriptSha256'] = project['script']['sha256']
        check('create.scriptHash', hashes['scriptSha256'] == sha256_text(script), hashes['scriptSha256'])
        check('status.draftAfterCreate', compute_status(pid)['status'] in ('Script Ready', 'Draft'),
              compute_status(pid)['status'])

        attached = attach_narration(pid, narration, audio_wav=wav, audio_mp3=mp3,
                                    srt_text=srt, source_task_id='smoke_task')
        check('narration.attached', attached['ok'] and get(pid)['narration']['attached'], True)
        check('narration.notStale', get(pid)['narration']['stale'] is False, get(pid)['narration']['stale'])
        hashes['wavSha256'] = sha256_bytes(wav)
        hashes['mp3Sha256'] = sha256_bytes(mp3)
        hashes['srtSha256'] = sha256_text(srt)
        check('narration.audioHashes', attached['files'][0]['sha256'] == hashes['wavSha256']
              and attached['files'][1]['sha256'] == hashes['mp3Sha256'], attached['files'])
        check('narration.noExternalPath', all(not str(value).startswith(('/', '\\\\'))
              and not re.match(r'^[A-Za-z]:', str(value)) for value in
              [segment.get('audioRef') for segment in get_narration(pid)['narration']['segments']]), True)
        check('status.narrationReady', compute_status(pid)['status'] == 'Narration Ready',
              compute_status(pid)['status'])
        check('listAll.includesProject', any(item['id'] == pid for item in list_all()), True)

        imported_audio = import_audio(pid, 'extra.wav', wav)
        check('importAudio.bytes', imported_audio['sha256'] == hashes['wavSha256'], imported_audio)

        first = handoff_to_director(pid)
        second = handoff_to_director(pid)
        check('handoff.id', first['id'] == legacy_id, first['id'])
        check('handoff.idempotent', second['refreshed'] is False and second['revision'] == first['revision'],
              {'first': first['revision'], 'second': second['revision']})
        legacy_text = open(os.path.join(DIRECTOR_PROJECTS, legacy_id + '.json'), encoding='utf-8').read()
        check('handoff.relativePaths', not re.search(r'"(?:finalAudio|subtitleFile|audioRef)"\s*:\s*"(?:[A-Za-z]:|/|\\\\)', legacy_text), True)
        check('handoff.files', all(os.path.isfile(os.path.join(DIRECTOR_PROJECTS, legacy_id, *part.split('/')))
                                   for part in ('narration.json', 'audio/final.mp3', 'audio/final.srt')), True)
        check('handoff.notM4', not legacy_id.startswith('m4-'), legacy_id)
        details['handoffRevision'] = first['revision']
        hashes['handoffFingerprint'] = first['fingerprint']

        package = export_package(pid)
        hashes['packageSha256'] = sha256_bytes(package)
        with zipfile.ZipFile(io.BytesIO(package)) as archive:
            names = archive.namelist()
        check('package.relativeNames', all(not name.startswith(('/', '\\')) and '..' not in name.split('/')
              and ':' not in name.split('/')[0] for name in names), names[:12])
        check('package.includesProject', 'project.json' in names and 'voice/final.mp3' in names, len(names))

        imported = import_package(package)
        imported_id = imported['id']
        created.append(imported_id)
        check('importPackage.newId', imported_id != pid and valid_id(imported_id), imported_id)
        check('importPackage.script', imported['script']['sha256'] == hashes['scriptSha256'], imported['script']['sha256'])
        check('importPackage.narration', imported['narration']['attached'] and imported['narration']['hasMp3'], True)

        saved = save_script(pid, changed, note='stale marker')
        check('saveScript.newVersion', saved['id'] == 'v0002' and saved['unchanged'] is False, saved)
        check('saveScript.staleMarker', get(pid)['flags']['scriptStale'] is True, get(pid)['flags']['scriptStale'])
        check('saveScript.statusFallsBack', compute_status(pid)['status'] == 'Script Ready',
              compute_status(pid)['status'])
        check('saveScript.narrationKept', os.path.isfile(os.path.join(project_dir(pid), 'voice', 'final.mp3')), True)
        selected = select_version(pid, version_id)
        check('selectVersion.unstales', selected['id'] == version_id and get(pid)['flags']['scriptStale'] is False,
              get(pid)['flags']['scriptStale'])
        check('selectVersion.statusRecovered', compute_status(pid)['status'] == 'Narration Ready',
              compute_status(pid)['status'])

        trash(pid)
        check('trash.moved', not os.path.isdir(project_dir(pid)) and os.path.isdir(trash_dir(pid)), True)
        restore(pid)
        check('restore.movedBack', os.path.isdir(project_dir(pid)) and not os.path.isdir(trash_dir(pid)), True)
        refused = False
        try:
            delete_permanent(pid, confirm=False)
        except ValueError:
            refused = True
        check('delete.requiresConfirm', refused, refused)
        deletion = delete_permanent(pid, confirm=True)
        check('delete.permanent', deletion['deleted'] and not os.path.isdir(project_dir(pid)), deletion)
        details['deletedFrom'] = deletion['from']
    except Exception as error:
        check('smoke.exception', False, f'{type(error).__name__}: {error}')
    finally:
        for item in created:
            shutil.rmtree(os.path.join(PROJECTS, item), ignore_errors=True)
            shutil.rmtree(os.path.join(TRASH, item), ignore_errors=True)
        shutil.rmtree(os.path.join(DIRECTOR_PROJECTS, legacy_id), ignore_errors=True)
        try:
            os.remove(os.path.join(DIRECTOR_PROJECTS, legacy_id + '.json'))
        except OSError:
            pass
        if not trash_existed and os.path.isdir(TRASH) and not os.listdir(TRASH):
            try:
                os.rmdir(TRASH)
            except OSError:
                pass
        if not projects_existed and os.path.isdir(PROJECTS) and not os.listdir(PROJECTS):
            try:
                os.rmdir(PROJECTS)
            except OSError:
                pass
        check('cleanup.noSmokeProject', not any(name.startswith('m5smoke') for name in
              (os.listdir(PROJECTS) if os.path.isdir(PROJECTS) else [])), True)
        check('cleanup.noLegacyHandoff', not os.path.exists(os.path.join(DIRECTOR_PROJECTS, legacy_id + '.json')), True)
        check('cleanup.noLock', not os.path.exists(LOCK_FILE), True)

    passed = all(item['pass'] for item in checks)
    evidence = {
        'status': 'PASS' if passed else 'FAIL',
        'command': 'python tools/m5_projects.py smoke', 'generatedAt': utc_now(),
        'rootResolution': 'module file (path-independent)',
        'assertions': checks,
        'hashes': hashes,
        'ids': {'temporaryProject': pid, 'legacyDirectorProject': legacy_id, 'importedProject': imported_id},
        'details': details,
    }
    _atomic_json(QA_FILE, evidence)
    print(json.dumps({'status': evidence['status'], 'assertions': len(checks),
                      'failed': [item['name'] for item in checks if not item['pass']],
                      'evidence': _goc_rel(QA_FILE), 'ids': evidence['ids']}, ensure_ascii=False))
    return 0 if passed else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description='Milestone 5 production project data layer')
    parser.add_argument('action', nargs='?', default='smoke', choices=['smoke'])
    args = parser.parse_args(argv)
    return smoke()


if __name__ == '__main__':
    raise SystemExit(main())

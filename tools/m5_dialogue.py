#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.5 - multi-character dialogue orchestration over the shipping Piper worker.

This module never starts or mutates the voice engine.  It only uses the fixed
local worker routes already exposed by tools/m5_voice_proxy.py and stores a
dialogue revision beside the M5 project.  Every audio revision records the
voice model fingerprint, speed, pause and exact text so a changed line can be
invalidated without regenerating unchanged speech.
"""

import copy
import hashlib
import json
import os
import re
import secrets
import shutil
import time
import unicodedata
import urllib.error
import urllib.request

import m5_projects
import m5_voice_registry

ROOT = m5_projects.ROOT
VOICE_MODELS = os.path.join(ROOT, 'modules', 'voice', 'models', 'piper')
CATALOG = os.path.join(ROOT, 'v2', 'data', 'catalog.json')
SCHEMA = 'm5-dialogue/1'
FP_SCHEMA = 'm5-dialogue-fp/1'
LEGACY_FP_SCHEMA = 'm5-dialogue/1'
AUDIO_ROOT = os.path.join(ROOT, 'modules', 'voice', 'data', 'audio')
TASK_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$')
SPEAKER_RE = re.compile(r'^[A-Za-z][A-Za-z0-9_-]{0,47}$')
INSTANCE_RE = re.compile(r'^[A-Za-z][A-Za-z0-9_-]{0,47}$')
LABEL_RE = re.compile(r'^\s*([^:\n]{1,60}?)\s*:\s*(.+?)\s*$')
UNSAFE_RE = re.compile(r'[\\/]|^\.\.|[<>|"\x00-\x1f]')
_FINGERPRINT_CACHE = {}


def now():
    return m5_projects.utc_now()


def sha(value):
    raw = value.encode('utf-8') if isinstance(value, str) else value
    return hashlib.sha256(raw).hexdigest()


def json_sha(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True))


def sha_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def synthesis_fingerprint(row):
    """Waveform inputs only: pause, bindings and line order are metadata."""
    return json_sha({
        'schema': FP_SCHEMA,
        'text': str(row.get('text') or ''),
        'voiceProfileId': str(row.get('voiceProfileId') or ''),
        'modelFingerprint': str(row.get('modelFingerprint') or ''),
        'speed': float(row.get('speed') or 1.0),
    })


def synthesis_revision(doc):
    return json_sha({
        'schema': FP_SCHEMA,
        'lines': [synthesis_fingerprint(row) for row in (doc.get('lines') or [])],
    })


def content_fingerprint(doc):
    """Identity of the script/metadata revision; never mistaken for audio bytes."""
    return json_sha({
        'schema': FP_SCHEMA,
        'mode': doc.get('mode') or 'narration',
        'narratorSpeakerId': doc.get('narratorSpeakerId') or '',
        'speakers': doc.get('speakers') or [],
        'lines': [{key: row.get(key) for key in (
            'text', 'speakerId', 'characterId', 'instanceId', 'voiceProfileId',
            'speed', 'pauseAfter', 'modelFingerprint')} for row in (doc.get('lines') or [])],
    })


def artifact_path(task_id, artifact):
    match = re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,47}/(chunk_\d+\.wav|final\.(?:wav|mp3|srt))', str(artifact or ''))
    if not match or not TASK_RE.fullmatch(str(task_id or '')):
        raise ValueError('unsafe audio artifact reference')
    return os.path.join(AUDIO_ROOT, str(task_id), match.group(1))


def migrate(doc):
    """Stable one-time M5.5/M5.6 -> M5.6.1 migration; never re-synthesizes."""
    if not isinstance(doc, dict):
        raise ValueError('dialogue must be a JSON object')
    if doc.get('fingerprintSchema') == FP_SCHEMA:
        return copy.deepcopy(doc)
    result = copy.deepcopy(doc)
    rows = result.get('lines') or []
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            continue
        row = dict(row)
        row['legacyAudioFingerprint'] = str(row.get('audioFingerprint') or '')
        row['synthesisFingerprint'] = synthesis_fingerprint(row)
        row['mergedSynthesisFingerprint'] = str(row.get('mergedSynthesisFingerprint') or row['synthesisFingerprint'])
        row['acceptedAudioRevision'] = str(row.get('acceptedAudioRevision') or result.get('audioRevision') or '')
        row['audioSha256'] = str(row.get('audioSha256') or '')
        artifact = row.get('audioArtifactId') or ''
        task_id = str(row.get('taskId') or result.get('taskId') or '')
        if artifact and not row['audioSha256']:
            try:
                path = artifact_path(task_id, artifact)
                if os.path.isfile(path):
                    row['audioSha256'] = sha_file(path)
            except ValueError:
                pass
        row['audioFingerprint'] = row['synthesisFingerprint']
        if (row.get('audioStatus') == 'done' and
                row.get('synthesisFingerprint') == row.get('mergedSynthesisFingerprint') and
                row.get('audioSha256')):
            row['audioStatus'] = 'merged'
        rows[index] = row
    result['lines'] = rows
    result['fingerprintSchema'] = FP_SCHEMA
    result['legacyFingerprintSchema'] = str(doc.get('fingerprintSchema') or doc.get('schema') or LEGACY_FP_SCHEMA)
    result['migratedAt'] = now()
    result['acceptedAudioRevision'] = str(result.get('audioRevision') or '')
    result['mergedSynthesisRevision'] = str(result.get('audioRevision') or '')
    result['migrationPolicy'] = 'legacy combined fingerprint treated as merged baseline; no audio re-synthesis'
    return result


def dialogue_file(pid, directory=None):
    return os.path.join(directory or m5_projects.project_dir(pid), 'dialogue', 'dialogue.json')


def _read(pid):
    directory = m5_projects.project_dir(pid)
    value = m5_projects._read_json(dialogue_file(pid, directory))
    if not isinstance(value, dict):
        return None
    return value


def get(pid):
    doc = _read(pid)
    if doc is None:
        raise ValueError('dialogue project not found')
    return migrate(doc)


def save(pid, doc):
    with m5_projects.locked():
        m5_projects._require_active(pid)
        previous_raw = _read(pid)
        previous = migrate(previous_raw) if isinstance(previous_raw, dict) else None
        validated = normalize(doc, previous=previous)
        validated['projectId'] = pid
        directory = m5_projects.project_dir(pid)
        if isinstance(previous_raw, dict):
            validated['revision'] = int(previous_raw.get('revision') or 0) + 1
            validated['revisions'] = list(previous_raw.get('revisions') or [])
            validated['metadataRevision'] = int(previous_raw.get('metadataRevision') or 0) + 1
        else:
            validated['revision'] = int(validated.get('revision') or 1)
            validated['revisions'] = []
            validated['metadataRevision'] = 1
        m5_projects._atomic_json(dialogue_file(pid, directory), validated)
    return validated


def _rewrite_task_text(path, old, new):
    raw = m5_projects._read_text(path, None)
    if raw is None:
        return False
    updated = raw.replace(old, new)
    if updated != raw:
        m5_projects._atomic_text(path, updated)
    return True


def isolate_task(pid, source_task_id=None, new_task_id=None, actor='qa'):
    """Copy-on-write a worker task so a QA copy can never overwrite a fixture."""
    with m5_projects.locked():
        doc = get(pid)
        source = str(source_task_id or doc.get('taskId') or '')
        new = str(new_task_id or secrets.token_hex(6))
        if not TASK_RE.fullmatch(source) or not TASK_RE.fullmatch(new):
            raise ValueError('invalid task id')
        source_dir = os.path.join(AUDIO_ROOT, source)
        target_dir = os.path.join(AUDIO_ROOT, new)
        if not os.path.isfile(os.path.join(source_dir, 'tts_task_manifest.json')):
            raise ValueError('source voice task not found')
        if os.path.exists(target_dir):
            raise ValueError('isolated task id already exists')
        before = copy.deepcopy(doc)
        shutil.copytree(source_dir, target_dir)
        for name in ('tts_task_manifest.json', 'segments.json'):
            path = os.path.join(target_dir, name)
            if os.path.isfile(path):
                _rewrite_task_text(path, source, new)
        doc['taskId'] = new
        doc['sourceFixtureTaskId'] = str(doc.get('sourceFixtureTaskId') or source)
        doc['taskIsolation'] = {'isolated': True, 'sourceTaskId': source,
                                'isolatedTaskId': new, 'actor': str(actor), 'at': now()}
        for row in doc.get('lines') or []:
            row['taskId'] = new
            artifact = str(row.get('audioArtifactId') or '')
            if artifact.startswith(source + '/'):
                row['audioArtifactId'] = new + '/' + artifact.split('/', 1)[1]
        validated = normalize(doc, previous=before)
        validated['projectId'] = pid
        for row in validated.get('lines') or []:
            artifact = str(row.get('audioArtifactId') or '')
            if artifact.startswith(source + '/'):
                row['audioArtifactId'] = new + '/' + artifact.split('/', 1)[1]
            if artifact.startswith(new + '/chunk_'):
                path = artifact_path(new, artifact)
                row['audioSha256'] = sha_file(path) if os.path.isfile(path) else ''
        m5_projects._atomic_json(dialogue_file(pid), validated)
    return {'status': 'ok', 'sourceTaskId': source, 'isolatedTaskId': new,
            'chunkSha256': {str(i): row.get('audioSha256') for i, row in enumerate(validated['lines'])}}


def _port():
    return m5_voice_proxy_port()


def m5_voice_proxy_port():
    import m5_voice_proxy
    return m5_voice_proxy._port()


def call_worker(method, suffix, payload=None, timeout=120):
    """Call one fixed worker suffix.  Request paths are never caller-controlled."""
    allowed = {
        ('GET', '/narration/profiles'), ('GET', '/tts/health'),
        ('GET', '/tts/model_status'), ('POST', '/tts/generate-plan'),
        ('POST', '/tts/regenerate_chunk'), ('POST', '/tts/merge'),
        ('POST', '/tts/resume'), ('GET', '/tts/status'),
        ('GET', '/tts/download_file'),
    }
    base = suffix.split('?', 1)[0]
    dynamic_ok = ((method == 'GET' and re.fullmatch(r'/tts/status/[A-Za-z0-9_-]{1,48}', base)) or
                  (method == 'POST' and re.fullmatch(r'/tts/resume/[A-Za-z0-9_-]{1,48}', base)))
    if (method, base) not in allowed and not dynamic_ok:
        raise ValueError('worker route is not allowed')
    if dynamic_ok and not TASK_RE.fullmatch(base.rsplit('/', 1)[-1]):
        raise ValueError('invalid task id')
    url = 'http://127.0.0.1:%d%s' % (_port(), suffix)
    body = json.dumps(payload, ensure_ascii=False).encode('utf-8') if payload is not None else None
    request = urllib.request.Request(url, data=body, method=method,
                                     headers={'Content-Type': 'application/json; charset=utf-8',
                                              'Accept': '*/*'})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
            status = response.status
    except urllib.error.HTTPError as error:
        raw = error.read()
        status = error.code
    except (urllib.error.URLError, OSError) as error:
        raise ValueError('voice worker unavailable: %s' % str(error)[:200])
    content_type = 'application/json'
    try:
        value = json.loads(raw.decode('utf-8'))
    except (UnicodeDecodeError, ValueError):
        value = raw
        content_type = 'application/octet-stream'
    if status >= 400:
        detail = value.get('error') or value.get('detail') if isinstance(value, dict) else str(value)[:200]
        raise ValueError('voice worker %s: %s' % (status, detail))
    return value, content_type


def _fingerprint_file(path):
    stat = os.stat(path)
    key = (path, stat.st_size, stat.st_mtime_ns)
    if key in _FINGERPRINT_CACHE:
        return _FINGERPRINT_CACHE[key]
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    value = digest.hexdigest()
    _FINGERPRINT_CACHE[key] = value
    return value


def model_fingerprint(voice_id):
    if not SPEAKER_RE.fullmatch(voice_id or ''):
        raise ValueError('invalid voice id')
    row = m5_voice_registry.by_id().get(voice_id) or {}
    model_name = os.path.basename(str(row.get('modelPath') or voice_id + '.onnx'))
    config_name = os.path.basename(str(row.get('configPath') or voice_id + '.onnx.json'))
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,95}', model_name) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,95}', config_name):
        raise ValueError('unsafe voice model path in registry')
    parts = []
    for name in (model_name, config_name):
        path = os.path.join(VOICE_MODELS, name)
        if not os.path.isfile(path):
            raise ValueError('voice model not found: ' + voice_id)
        parts.append(name + ':' + _fingerprint_file(path))
    return sha('|'.join(parts))[:32]


def profiles():
    registry, _ = call_worker('GET', '/narration/profiles', timeout=15)
    health, _ = call_worker('GET', '/tts/health', timeout=15)
    voices = registry.get('voices') if isinstance(registry.get('voices'), dict) else {}
    health_voices = health.get('voices') if isinstance(health.get('voices'), dict) else {}
    registry_rows = {row.get('voiceId'): row for row in m5_voice_registry.profiles()
                     if isinstance(row, dict) and row.get('voiceId')}
    result = []
    for voice_id, item in voices.items():
        if not SPEAKER_RE.fullmatch(str(voice_id)) or voice_id not in registry_rows:
            continue
        state = health_voices.get(voice_id) or {}
        row = registry_rows[voice_id]
        result.append({
            'voiceId': voice_id,
            'displayName': item.get('label') or row.get('displayName') or voice_id,
            'language': row.get('language') or 'vi',
            'provider': 'internal-piper-cpu',
            'engine': row.get('engine') or 'piper',
            'availability': 'ready' if state.get('ready') else 'unavailable',
            'modelFingerprint': model_fingerprint(voice_id),
            'defaultSpeed': 1.0,
            'styleSettings': {'supported': list(registry.get('native_controls') or [])},
            'unsupportedSettings': list(registry.get('unsupported_native_controls') or []),
            'sampleRate': item.get('sample_rate') or row.get('sampleRate'),
            'region': row.get('region') or 'DIALECT_UNVERIFIED',
            'licenseStatus': row.get('licenseStatus') or 'UNVERIFIED',
            'commercialUsageStatus': row.get('commercialUsageStatus') or 'UNVERIFIED',
            'userReviewStatus': row.get('userReviewStatus') or 'PENDING',
            'note': 'Region/dialect is not asserted unless the registry records verified provenance.',
        })
    return {'schema': SCHEMA, 'profiles': result,
            'speedPresets': registry.get('speed_presets') or {},
            'pausePresets': registry.get('pause_presets') or {},
            'limits': registry.get('limits') or {}}


def character_ids():
    ids = set()
    catalog = m5_projects._read_json(CATALOG, {}) or {}
    for item in catalog.get('people') or []:
        if isinstance(item, dict) and item.get('id'):
            ids.add(str(item['id']))
    for path in os.listdir(os.path.join(ROOT, 'v2', 'data')):
        if path.endswith('.json') and path != 'catalog.json':
            item = m5_projects._read_json(os.path.join(ROOT, 'v2', 'data', path), {}) or {}
            if isinstance(item, dict) and item.get('id'):
                ids.add(str(item['id']))
    return ids


def slug(label):
    text = unicodedata.normalize('NFKD', str(label or ''))
    text = ''.join(char for char in text if not unicodedata.combining(char))
    text = re.sub(r'[^A-Za-z0-9]+', '_', text).strip('_').lower()
    return text[:40] or ('speaker_' + sha(str(label))[:8])


def parse_dialogue(text, bindings=None):
    """Plain 'Speaker: line' import. Labels are metadata, never spoken text."""
    if not isinstance(text, str):
        raise ValueError('text must be a string')
    bindings = bindings if isinstance(bindings, dict) else {}
    speakers, lines = [], []
    seen = {}
    for raw in text.splitlines():
        value = raw.strip()
        if not value:
            continue
        match = LABEL_RE.match(value)
        label, spoken = (match.group(1).strip(), match.group(2).strip()) if match else ('Người dẫn chuyện', value)
        speaker_id = seen.get(label)
        if not speaker_id:
            candidate = slug(label)
            if candidate == 'narrator' or label in ('Người dẫn chuyện', 'Narrator', 'người dẫn chuyện'):
                candidate = 'narrator'
            speaker_id = candidate
            if speaker_id in seen.values():
                speaker_id = candidate + '_' + sha(label)[:6]
            seen[label] = speaker_id
            binding = bindings.get(speaker_id) or bindings.get(label) or {}
            speakers.append({
                'id': speaker_id, 'label': label,
                'kind': 'narrator' if speaker_id == 'narrator' else 'character',
                'characterId': binding.get('characterId') or '',
                'voiceProfileId': binding.get('voiceProfileId') or '',
                'defaultSpeed': binding.get('defaultSpeed', 1.0),
                'speechStyle': binding.get('speechStyle') or '',
                'version': binding.get('version', 1),
            })
        lines.append({'speakerId': speaker_id, 'speakerLabel': label, 'text': spoken,
                      'pauseAfter': 0.25})
    return {'schema': SCHEMA, 'mode': 'dialogue', 'narratorSpeakerId': 'narrator' if any(
        s['id'] == 'narrator' for s in speakers) else '', 'speakers': speakers,
        'lines': lines, 'bindings': bindings, 'reviewRequired': True}


def _number(value, name, low, high, default):
    try:
        number = float(default if value in (None, '') else value)
    except (TypeError, ValueError):
        raise ValueError('%s must be a number' % name)
    if not low <= number <= high:
        raise ValueError('%s must be between %s and %s' % (name, low, high))
    return round(number, 3)


def normalize(doc, previous=None):
    if not isinstance(doc, dict):
        raise ValueError('dialogue must be a JSON object')
    doc = migrate(doc)
    previous = migrate(previous) if isinstance(previous, dict) else None
    mode = doc.get('mode') or 'narration'
    if mode not in ('narration', 'dialogue'):
        raise ValueError('mode must be narration or dialogue')
    speakers = doc.get('speakers') or []
    lines = doc.get('lines') or []
    if not isinstance(speakers, list) or not isinstance(lines, list):
        raise ValueError('speakers and lines must be arrays')
    if not 1 <= len(lines) <= 100:
        raise ValueError('dialogue needs 1-100 lines')
    profile_rows = profiles()['profiles']
    valid_voices = {item['voiceId'] for item in profile_rows}
    first_voice = profile_rows[0]['voiceId'] if profile_rows else ''
    valid_characters = character_ids()
    speaker_map = {}
    for item in speakers:
        if not isinstance(item, dict) or not SPEAKER_RE.fullmatch(str(item.get('id') or '')):
            raise ValueError('invalid speaker id')
        ident = str(item['id'])
        label = str(item.get('label') or ident)
        if not label or len(label) > 80 or UNSAFE_RE.search(ident):
            raise ValueError('invalid speaker label')
        character = str(item.get('characterId') or '') or None
        if character and character not in valid_characters:
            raise ValueError('unknown character binding: ' + character)
        voice = str(item.get('voiceProfileId') or '')
        if voice and voice not in valid_voices:
            raise ValueError('invalid voice id: ' + voice)
        item = dict(item)
        instance = str(item.get('instanceId') or ident)
        if not INSTANCE_RE.fullmatch(instance) or UNSAFE_RE.search(instance):
            raise ValueError('invalid speaking instance id')
        item.update({'id': ident, 'label': label, 'characterId': character or '',
                     'instanceId': instance,
                     'voiceProfileId': voice, 'defaultSpeed': _number(
                         item.get('defaultSpeed'), 'defaultSpeed', 0.8, 1.2, 1.0),
                     'speechStyle': str(item.get('speechStyle') or '')[:80],
                     'version': max(1, int(item.get('version') or 1))})
        speaker_map[ident] = item
    if mode == 'narration' and not speaker_map:
        speaker_map['narrator'] = {'id': 'narrator', 'label': 'Người dẫn chuyện', 'kind': 'narrator',
                                   'characterId': '', 'instanceId': 'narrator_offscreen',
                                   'voiceProfileId': first_voice,
                                   'defaultSpeed': 1.0, 'speechStyle': '', 'version': 1}
    narrator = str(doc.get('narratorSpeakerId') or '') or ('narrator' if 'narrator' in speaker_map else '')
    if narrator and narrator not in speaker_map:
        raise ValueError('unknown narrator speaker')
    previous_rows = (previous or {}).get('lines') or []
    previous_by_synthesis = {}
    for prior in previous_rows:
        if isinstance(prior, dict):
            previous_by_synthesis.setdefault(synthesis_fingerprint(prior), []).append(prior)
    audio_fields = ('audioStatus', 'audioArtifactId', 'audioSha256', 'mergedSynthesisFingerprint',
                    'acceptedAudioRevision', 'duration', 'actualStart', 'actualEnd',
                    'taskId', 'regeneratedAt')
    clean_lines = []
    for index, item in enumerate(lines, 1):
        if not isinstance(item, dict):
            raise ValueError('line %d must be an object' % index)
        speaker_id = str(item.get('speakerId') or '')
        if speaker_id not in speaker_map:
            raise ValueError('line %d: unknown speaker %s' % (index, speaker_id))
        binding = speaker_map[speaker_id]
        text = str(item.get('text') or '').strip()
        if not text or len(text) > 500 or UNSAFE_RE.search(speaker_id):
            raise ValueError('line %d: invalid text or speaker' % index)
        voice = str(item.get('voiceProfileId') or binding['voiceProfileId'] or '')
        if voice not in valid_voices:
            raise ValueError('line %d: invalid voice id' % index)
        artifact = str(item.get('audioArtifactId') or '')
        if artifact and not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,47}/(?:chunk_\d+\.wav|final\.(?:wav|mp3|srt))', artifact):
            raise ValueError('line %d: unsafe audio artifact id' % index)
        character = str(item.get('characterId') or binding['characterId'] or '') or None
        if character and character not in valid_characters:
            raise ValueError('line %d: invalid character binding' % index)
        clean = {
            'id': str(item.get('id') or ('line_%d' % index)),
            'speakerId': speaker_id,
            'speakerLabel': str(item.get('speakerLabel') or binding['label']),
            'characterId': character or '',
            'instanceId': str(item.get('instanceId') or binding['instanceId']),
            'voiceProfileId': voice,
            'speed': _number(item.get('speed'), 'speed', 0.8, 1.2, binding['defaultSpeed']),
            'pauseAfter': _number(item.get('pauseAfter'), 'pauseAfter', 0.0, 3.0, 0.25),
            'text': text,
            'modelFingerprint': model_fingerprint(voice),
            'synthesisFingerprint': '',
            'mergedSynthesisFingerprint': '',
            'audioSha256': '',
            'historicalAudioArtifactId': '',
            'audioFingerprint': '',
            'audioStatus': str(item.get('audioStatus') or 'missing'),
            'duration': float(item.get('duration') or 0),
            'actualStart': item.get('actualStart'),
            'actualEnd': item.get('actualEnd'),
            'taskId': item.get('taskId') or '',
            'audioArtifactId': item.get('audioArtifactId') or '',
            'regeneratedAt': item.get('regeneratedAt') or '',
        }
        clean['synthesisFingerprint'] = synthesis_fingerprint(clean)
        match = (previous_by_synthesis.get(clean['synthesisFingerprint']) or [None])[0]
        if match is not None:
            for key in audio_fields:
                if key in match:
                    clean[key] = match.get(key)
        else:
            fallback = previous_rows[index - 1] if index - 1 < len(previous_rows) else {}
            fallback = fallback if isinstance(fallback, dict) else {}
            clean['historicalAudioArtifactId'] = str(fallback.get('audioArtifactId') or artifact or '')
            clean['audioArtifactId'] = ''
            clean['audioSha256'] = ''
            clean['mergedSynthesisFingerprint'] = ''
            clean['audioStatus'] = 'stale'
            clean['duration'] = 0
            clean['actualStart'] = None
            clean['actualEnd'] = None
            clean['taskId'] = clean['taskId'] or str(fallback.get('taskId') or '')
        clean['audioFingerprint'] = clean['synthesisFingerprint']
        clean_lines.append(clean)
    result = {
        'schema': SCHEMA, 'fingerprintSchema': FP_SCHEMA,
        'mode': mode, 'projectId': str(doc.get('projectId') or ''),
        'revision': int(doc.get('revision') or 1),
        'narratorSpeakerId': narrator,
        'speakers': list(speaker_map.values()), 'lines': clean_lines,
        'bindings': {ident: {'characterId': item['characterId'], 'instanceId': item['instanceId'],
                             'voiceProfileId': item['voiceProfileId'], 'defaultSpeed': item['defaultSpeed']}
                     for ident, item in speaker_map.items()},
        'bindingsSource': 'speakers',
        'taskId': str(doc.get('taskId') or ''),
        'sourceFixtureTaskId': str(doc.get('sourceFixtureTaskId') or (previous or {}).get('sourceFixtureTaskId') or ''),
        'taskIsolation': doc.get('taskIsolation') or (previous or {}).get('taskIsolation') or {},
        'audioRevision': str(doc.get('audioRevision') or ''),
        'acceptedAudioRevision': '', 'mergedSynthesisRevision': '', 'pendingAudioRevision': '',
        'mergeFingerprint': str(doc.get('mergeFingerprint') or ''),
        'audioStale': bool(doc.get('audioStale', True)),
        'updatedAt': now(),
        'revisions': list(doc.get('revisions') or []),
        'metadataRevision': int(doc.get('metadataRevision') or (previous or {}).get('metadataRevision') or 0),
    }
    result['contentFingerprint'] = content_fingerprint(result)
    result['synthesisRevision'] = synthesis_revision(result)
    previous_revision = synthesis_revision(previous) if previous else ''
    unchanged_synthesis = previous is not None and result['synthesisRevision'] == previous_revision
    if unchanged_synthesis:
        result['audioRevision'] = str(previous.get('audioRevision') or result['synthesisRevision'])
        result['acceptedAudioRevision'] = str(previous.get('acceptedAudioRevision') or result['audioRevision'])
        result['mergedSynthesisRevision'] = str(previous.get('mergedSynthesisRevision') or result['audioRevision'])
    else:
        result['audioRevision'] = result['synthesisRevision']
        result['acceptedAudioRevision'] = str((previous or {}).get('acceptedAudioRevision') or (previous or {}).get('audioRevision') or '')
        result['mergedSynthesisRevision'] = str((previous or {}).get('mergedSynthesisRevision') or (previous or {}).get('audioRevision') or '')
        result['pendingAudioRevision'] = result['synthesisRevision']
    result['audioStale'] = any(
        row.get('synthesisFingerprint') != row.get('mergedSynthesisFingerprint') or
        row.get('audioStatus') in ('stale', 'missing', 'generating', 'pending', 'error')
        for row in clean_lines)
    for row in clean_lines:
        row['audioRevision'] = result['audioRevision']
    return result


def generate(pid):
    with m5_projects.locked():
        doc = get(pid)
        source = ''.join(row['text'] for row in doc['lines'])
        if len(source) > 20000:
            raise ValueError('dialogue text is too long')
        segments = [{'text': row['text'], 'voice_id': row['voiceProfileId'],
                     'speed': row['speed'], 'pause_after': row['pauseAfter']} for row in doc['lines']]
        result, _ = call_worker('POST', '/tts/generate-plan', {
            'source_text': source, 'segments': segments, 'voice_mode': 'low',
            'voice_id': doc['lines'][0]['voiceProfileId'], 'output_format': 'mp3',
            'normalize': False, 'clean': False, 'normalize_audio': True,
        }, timeout=120)
        task_id = str(result.get('task_id') or '')
        if not TASK_RE.fullmatch(task_id):
            raise ValueError('worker returned an invalid task id')
        previous = str(doc.get('taskId') or '')
        if previous and previous != task_id:
            doc.setdefault('revisions', []).append({
                'audioRevision': doc.get('audioRevision'), 'taskId': previous,
                'supersededAt': now(), 'reason': 'new dialogue generation',
            })
        doc['taskId'] = task_id
        doc['audioRevision'] = synthesis_revision(doc)
        doc['acceptedAudioRevision'] = str(doc.get('acceptedAudioRevision') or '')
        doc['mergedSynthesisRevision'] = str(doc.get('mergedSynthesisRevision') or '')
        doc['pendingAudioRevision'] = doc['audioRevision']
        doc['fingerprintSchema'] = FP_SCHEMA
        doc['audioStale'] = True
        doc['mergeFingerprint'] = ''
        doc['sourceText'] = immutable_script_text(pid)
        doc['status'] = 'generating'
        doc['generatedAt'] = now()
        doc['updatedAt'] = now()
        for row in doc['lines']:
            row['audioStatus'] = 'generating'
            row['taskId'] = task_id
            row['duration'] = 0
            row['actualStart'] = None
            row['actualEnd'] = None
        m5_projects._atomic_json(dialogue_file(pid), doc)
    return {'status': 'ok', 'taskId': task_id, 'audioRevision': doc['audioRevision'],
            'lines': len(doc['lines'])}


def status(pid, task_id):
    if not TASK_RE.fullmatch(str(task_id or '')):
        raise ValueError('invalid task id')
    result, _ = call_worker('GET', '/tts/status/' + str(task_id), timeout=15)
    with m5_projects.locked():
        doc = get(pid)
        if doc.get('taskId') != task_id:
            raise ValueError('task does not belong to this dialogue revision')
        chunks = result.get('chunks') or []
        for index, row in enumerate(doc['lines']):
            if index >= len(chunks):
                break
            chunk = chunks[index]
            state = chunk.get('status') or row['audioStatus']
            if state == 'done' and row.get('mergedSynthesisFingerprint') != row.get('synthesisFingerprint'):
                state = 'pending_merge'
            elif state == 'done' and row.get('mergedSynthesisFingerprint') == row.get('synthesisFingerprint'):
                state = 'merged'
            row['audioStatus'] = state
            row['duration'] = float(chunk.get('speech_duration') or chunk.get('duration') or 0)
            if chunk.get('actual_start') is not None:
                row['actualStart'] = chunk.get('actual_start')
            if chunk.get('actual_end') is not None:
                row['actualEnd'] = chunk.get('actual_end')
            row['voiceProfileId'] = chunk.get('voice_id') or row['voiceProfileId']
        doc['status'] = result.get('status')
        doc['updatedAt'] = now()
        m5_projects._atomic_json(dialogue_file(pid), doc)
    return {'status': result.get('status'), 'summary': result.get('summary'),
            'canResume': bool(result.get('can_resume')), 'lines': doc['lines']}


def resume(pid, task_id):
    if not TASK_RE.fullmatch(str(task_id or '')):
        raise ValueError('invalid task id')
    result, _ = call_worker('POST', '/tts/resume/' + str(task_id), timeout=15)
    return result


def regenerate(pid, payload):
    if not isinstance(payload, dict):
        raise ValueError('JSON object required')
    index = int(payload.get('lineIndex', payload.get('chunkIndex', -1)))
    with m5_projects.locked():
        doc = get(pid)
        if not 0 <= index < len(doc['lines']):
            raise ValueError('invalid line index')
        before = copy.deepcopy(doc)
        row = doc['lines'][index]
        task_id = str(payload.get('taskId') or doc.get('taskId') or '')
        if not TASK_RE.fullmatch(task_id) or task_id != doc.get('taskId'):
            raise ValueError('task does not belong to this dialogue revision')
        body = {'task_id': task_id, 'chunk_index': index,
                'text': str(payload.get('text') or row['text']),
                'voice_id': str(payload.get('voiceProfileId') or row['voiceProfileId']),
                'speed': _number(payload.get('speed'), 'speed', 0.8, 1.2, row['speed']),
                'pause_after': _number(payload.get('pauseAfter'), 'pauseAfter', 0.0, 3.0, row['pauseAfter'])}
        available = {item['voiceId']: item for item in profiles()['profiles']}
        if body['voice_id'] not in available or available[body['voice_id']]['availability'] != 'ready':
            raise ValueError('voice model is not ready: ' + body['voice_id'])
        for other_index, other in enumerate(doc['lines']):
            if other_index == index:
                continue
            if (other.get('synthesisFingerprint') != other.get('mergedSynthesisFingerprint') or
                    other.get('audioStatus') not in ('merged', 'done', 'pending_merge')):
                raise ValueError('other dialogue lines are not at a current audio revision')
        result, _ = call_worker('POST', '/tts/regenerate_chunk', body, timeout=60)
        new_row = copy.deepcopy(row)
        new_row.update({'text': body['text'], 'voiceProfileId': body['voice_id'],
                        'speed': body['speed'], 'pauseAfter': body['pause_after'],
                        'modelFingerprint': model_fingerprint(body['voice_id']),
                        'audioStatus': 'pending_merge' if result.get('status') == 'done' else 'error',
                        'duration': float(result.get('duration') or 0),
                        'actualStart': None, 'actualEnd': None,
                        'regeneratedAt': now(),
                        'historicalAudioArtifactId': row.get('audioArtifactId') or row.get('historicalAudioArtifactId') or '',
                        'audioArtifactId': '%s/chunk_%d.wav' % (task_id, index)})
        new_row['synthesisFingerprint'] = synthesis_fingerprint(new_row)
        doc['lines'][index] = new_row
        validated = normalize(doc, previous=before)
        validated['projectId'] = pid
        updated = validated['lines'][index]
        updated['audioStatus'] = new_row['audioStatus']
        updated['audioArtifactId'] = new_row['audioArtifactId']
        updated['historicalAudioArtifactId'] = new_row['historicalAudioArtifactId']
        path = artifact_path(task_id, updated['audioArtifactId'])
        updated['audioSha256'] = sha_file(path) if os.path.isfile(path) else ''
        validated['audioStale'] = True
        validated['mergeFingerprint'] = ''
        validated['pendingAudioRevision'] = validated['audioRevision']
        validated['updatedAt'] = now()
        validated.setdefault('revisions', []).append({
            'beforeAudioRevision': before.get('audioRevision'),
            'audioRevision': validated['audioRevision'], 'taskId': task_id,
            'lineIndex': index, 'lineId': updated['id'], 'changedAt': now(),
            'reason': 'single-line regenerate', 'unchangedLinesKept': True,
            'regeneratedChunkSha256': updated['audioSha256'],
        })
        m5_projects._atomic_json(dialogue_file(pid), validated)
    return {'status': 'ok', 'worker': result, 'lineIndex': index,
            'audioRevision': validated['audioRevision'], 'audioStale': True,
            'synthesisFingerprint': updated['synthesisFingerprint'],
            'chunkSha256': updated['audioSha256']}


def _download(task_id, filename):
    if not re.fullmatch(r'(?:final\.(?:wav|mp3|srt)|chunk_\d+\.wav|segments\.json)', filename):
        raise ValueError('unsafe artifact name')
    value, _ = call_worker('GET', '/tts/download_file?path=%s/%s' % (task_id, filename), timeout=60)
    if isinstance(value, dict) and value.get('error'):
        raise ValueError(str(value.get('error')))
    return value


def immutable_script_text(pid):
    """Read the selected immutable script version; never derived from dialogue lines."""
    directory = m5_projects.project_dir(pid)
    versions_dir = os.path.join(directory, 'script', 'versions')
    names = sorted(name for name in os.listdir(versions_dir) if name.endswith('.txt')) if os.path.isdir(versions_dir) else []
    if not names:
        return ''
    return m5_projects._read_text(os.path.join(versions_dir, names[0]))


def _narration_from_doc(pid, doc, task_id, duration, srt):
    cues = []
    try:
        cues = m5_projects._parse_srt(srt) or []
    except Exception:
        cues = []
    if not cues:
        cues = [{'start': row['actualStart'] or 0, 'end': row['actualEnd'] or 0, 'text': row['text']}
                for row in doc['lines']]
    segments = []
    for index, row in enumerate(doc['lines']):
        segments.append({
            'id': row['id'], 'index': index + 1, 'text': row['text'],
            'start': float(row['actualStart'] or 0), 'end': float(row['actualEnd'] or 0),
            'actual_start': row['actualStart'], 'actual_end': row['actualEnd'],
            'duration': row['duration'], 'pauseAfter': row['pauseAfter'],
            'speakerId': row['speakerId'], 'speakerLabel': row['speakerLabel'],
            'characterId': row['characterId'], 'instanceId': row['instanceId'],
            'voiceProfileId': row['voiceProfileId'],
            'modelFingerprint': row['modelFingerprint'], 'audioRevision': doc['audioRevision'],
            'audioFingerprint': row['audioFingerprint'],
            'audioArtifactId': '%s/chunk_%d.wav' % (task_id, index),
            'speakingMode': 'character' if row['characterId'] else 'narrator',
            'lipSyncClaim': 'none — no phoneme-level lip-sync in M5.5',
        })
    current_text = '\n'.join(row['text'] for row in doc['lines'])
    original_text = immutable_script_text(pid)
    return {
        'text': current_text,
        'textRole': 'current spoken text; derived from dialogue lines in the merged audio revision',
        'currentSpokenText': current_text,
        'originalText': original_text,
        'originalTextRole': 'immutable source script; never rewritten by dialogue regeneration',
        'dialogueRevision': int(doc.get('revision') or 1),
        'duration': float(duration or 0), 'taskId': task_id, 'sourceTaskId': task_id,
        'audio': {'duration': float(duration or 0), 'format': 'mp3', 'revision': doc['audioRevision'],
                  'mergeFingerprint': doc['mergeFingerprint']},
        'segments': segments, 'subtitleCues': cues,
        'dialogue': {
            'schema': SCHEMA, 'mode': doc['mode'], 'speakers': doc['speakers'],
            'narratorSpeakerId': doc['narratorSpeakerId'],
            'dialogueRevision': int(doc.get('revision') or 1),
            'audioRevision': doc['audioRevision'], 'mergeFingerprint': doc['mergeFingerprint'],
            'modelFingerprints': {row['voiceProfileId']: row['modelFingerprint'] for row in doc['lines']},
            'instanceBindings': [{
                'segmentId': row['id'], 'speakerId': row['speakerId'],
                'characterId': row['characterId'] or None,
                'instanceId': row['instanceId'], 'voiceProfileId': row['voiceProfileId'],
                'speaking': bool(row['characterId']),
            } for row in doc['lines']],
            'lines': segments, 'estimatedFieldsUsed': False,
            'policy': 'speaker, character asset and speaking instance are distinct; narrator is off-screen; '
                      'speaking character requires a valid characterId binding; voice ID is never used to infer speaker; '
                      'no phoneme-level lip-sync.',
        },
    }


def merge(pid, payload=None):
    payload = payload if isinstance(payload, dict) else {}
    doc = get(pid)
    doc['projectId'] = pid
    doc['sourceText'] = immutable_script_text(pid)
    if not isinstance(doc.get('bindings'), dict) or not doc['bindings']:
        doc['bindings'] = {
            item['id']: {'characterId': item.get('characterId') or '',
                         'instanceId': item.get('instanceId') or item['id'],
                         'voiceProfileId': item.get('voiceProfileId') or '',
                         'defaultSpeed': item.get('defaultSpeed', 1.0)}
            for item in doc.get('speakers') or [] if isinstance(item, dict) and item.get('id')}
        doc['bindingsSource'] = 'speakers'
    task_id = str(payload.get('taskId') or doc.get('taskId') or '')
    if not TASK_RE.fullmatch(task_id):
        raise ValueError('invalid task id')
    fmt = payload.get('outputFormat') or 'mp3'
    if fmt not in ('mp3', 'wav'):
        raise ValueError('outputFormat must be mp3 or wav')
    for index, row in enumerate(doc.get('lines') or []):
        state = row.get('audioStatus')
        if state in ('stale', 'missing', 'generating', 'pending', 'error'):
            raise ValueError('line %d is %s; do not merge a stale or pending dialogue' % (index + 1, state))
        if row.get('synthesisFingerprint') != row.get('mergedSynthesisFingerprint') and state != 'pending_merge':
            raise ValueError('line %d has unmerged synthesis inputs' % (index + 1))
        artifact = row.get('audioArtifactId')
        if not artifact or not row.get('audioSha256'):
            raise ValueError('line %d has no verified audio artifact' % (index + 1))
        path = artifact_path(task_id, artifact)
        if not os.path.isfile(path) or sha_file(path) != row['audioSha256']:
            raise ValueError('line %d audio artifact hash changed' % (index + 1))
    check, _ = call_worker('GET', '/tts/status/' + task_id, timeout=15)
    if check.get('status') == 'processing':
        raise ValueError('dialogue audio is still generating')
    result, _ = call_worker('POST', '/tts/merge', {
        'task_id': task_id, 'output_format': fmt, 'fade_edges': True,
        'volume_match': True, 'crossfade': False, 'compressor': True,
    }, timeout=45)
    measured, _ = call_worker('GET', '/tts/status/' + task_id, timeout=15)
    for index, row in enumerate(doc['lines']):
        chunks = measured.get('chunks') or []
        if index >= len(chunks):
            break
        chunk = chunks[index]
        row['actualStart'] = chunk.get('actual_start')
        row['actualEnd'] = chunk.get('actual_end')
        row['duration'] = float(chunk.get('speech_duration') or chunk.get('duration') or 0)
    wav = _download(task_id, 'final.wav')
    mp3 = _download(task_id, 'final.mp3')
    srt = _download(task_id, 'final.srt')
    duration = float(result.get('duration') or 0)
    doc['mergeFingerprint'] = sha(json.dumps({
        'taskId': task_id, 'audioRevision': doc['audioRevision'],
        'duration': duration, 'wav': m5_projects.sha256_bytes(wav),
        'mp3': m5_projects.sha256_bytes(mp3),
    }, ensure_ascii=False, sort_keys=True))
    doc['audioStale'] = False
    doc['status'] = 'merged'
    doc['mergedAt'] = now()
    doc['updatedAt'] = now()
    doc['mergedSynthesisRevision'] = doc['audioRevision']
    doc['acceptedAudioRevision'] = doc['audioRevision']
    doc['pendingAudioRevision'] = ''
    for index, row in enumerate(doc['lines']):
        artifact = '%s/chunk_%d.wav' % (task_id, index)
        path = artifact_path(task_id, artifact)
        row['audioStatus'] = 'merged'
        row['audioArtifactId'] = artifact
        row['historicalAudioArtifactId'] = ''
        row['mergedSynthesisFingerprint'] = row['synthesisFingerprint']
        row['acceptedAudioRevision'] = doc['audioRevision']
        row['audioSha256'] = sha_file(path) if os.path.isfile(path) else row.get('audioSha256', '')
    speaker_map = {item.get('id'): item for item in doc.get('speakers') or [] if isinstance(item, dict)}
    for row in doc['lines']:
        speaker = speaker_map.get(row.get('speakerId')) or {}
        row.setdefault('instanceId', speaker.get('instanceId') or row.get('speakerId') or 'narrator_offscreen')
    narration = _narration_from_doc(pid, doc, task_id, duration, srt.decode('utf-8', 'replace'))
    narration_sha = m5_projects.sha256_bytes(json.dumps(narration, ensure_ascii=False, sort_keys=True).encode('utf-8'))
    with m5_projects.locked():
        m5_projects._atomic_json(dialogue_file(pid), doc)
    attached = m5_projects.attach_narration(pid, narration, audio_wav=wav, audio_mp3=mp3,
                                            srt_text=srt.decode('utf-8', 'replace'),
                                            source_task_id=task_id)
    return {'status': 'ok', 'taskId': task_id, 'duration': duration,
            'mergeFingerprint': doc['mergeFingerprint'], 'narrationSha256': narration_sha,
            'attached': attached, 'audioRevision': doc['audioRevision']}


def import_to_director(pid):
    doc = get(pid)
    if doc.get('audioStale'):
        raise ValueError('audio is stale; regenerate or merge before Director import')
    if any(row.get('synthesisFingerprint') != row.get('mergedSynthesisFingerprint') or
           row.get('audioStatus') not in ('merged',) for row in doc.get('lines') or []):
        raise ValueError('one or more dialogue lines are pending; merge before Director import')
    attached = m5_projects.get_narration(pid).get('narration') or {}
    if (attached.get('audio') or {}).get('revision') != doc.get('audioRevision'):
        raise ValueError('attached narration is not current; merge this dialogue revision first')
    handoff = m5_projects.handoff_to_director(pid)
    return {'status': 'ok', 'handoff': handoff, 'audioRevision': doc['audioRevision']}


def project_manifest(pid):
    doc = get(pid)
    return {'status': 'ok', 'projectId': pid, 'dialogue': doc,
            'source': dialogue_file(pid)}

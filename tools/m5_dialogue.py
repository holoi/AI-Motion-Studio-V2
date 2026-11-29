#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.5 - multi-character dialogue orchestration over the shipping Piper worker.

This module never starts or mutates the voice engine.  It only uses the fixed
local worker routes already exposed by tools/m5_voice_proxy.py and stores a
dialogue revision beside the M5 project.  Every audio revision records the
voice model fingerprint, speed, pause and exact text so a changed line can be
invalidated without regenerating unchanged speech.
"""

import hashlib
import json
import os
import re
import time
import unicodedata
import urllib.error
import urllib.request

import m5_projects

ROOT = m5_projects.ROOT
VOICE_MODELS = os.path.join(ROOT, 'modules', 'voice', 'models', 'piper')
CATALOG = os.path.join(ROOT, 'v2', 'data', 'catalog.json')
SCHEMA = 'm5-dialogue/1'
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
    return doc


def save(pid, doc):
    validated = normalize(doc)
    validated['projectId'] = pid
    directory = m5_projects.project_dir(pid)
    with m5_projects.locked():
        m5_projects._require_active(pid)
        previous = _read(pid)
        if isinstance(previous, dict):
            validated['revision'] = int(previous.get('revision') or 0) + 1
            validated['revisions'] = list(previous.get('revisions') or [])
        else:
            validated['revision'] = int(validated.get('revision') or 1)
            validated['revisions'] = []
        if validated.get('audioRevision') and validated.get('audioRevision') != (previous or {}).get('audioRevision'):
            validated['audioStale'] = True
        m5_projects._atomic_json(dialogue_file(pid, directory), validated)
    return validated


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
    parts = []
    for suffix in ('.onnx', '.onnx.json'):
        path = os.path.join(VOICE_MODELS, voice_id + suffix)
        if not os.path.isfile(path):
            raise ValueError('voice model not found: ' + voice_id)
        parts.append(voice_id + suffix + ':' + _fingerprint_file(path))
    return sha('|'.join(parts))[:32]


def profiles():
    registry, _ = call_worker('GET', '/narration/profiles', timeout=15)
    health, _ = call_worker('GET', '/tts/health', timeout=15)
    voices = registry.get('voices') if isinstance(registry.get('voices'), dict) else {}
    health_voices = health.get('voices') if isinstance(health.get('voices'), dict) else {}
    result = []
    for voice_id, item in voices.items():
        if not SPEAKER_RE.fullmatch(str(voice_id)):
            continue
        state = health_voices.get(voice_id) or {}
        result.append({
            'voiceId': voice_id,
            'displayName': item.get('label') or voice_id,
            'language': 'vi',
            'provider': 'internal-piper-cpu',
            'availability': 'ready' if state.get('ready') else 'unavailable',
            'modelFingerprint': model_fingerprint(voice_id),
            'defaultSpeed': 1.0,
            'styleSettings': {'supported': list(registry.get('native_controls') or [])},
            'unsupportedSettings': list(registry.get('unsupported_native_controls') or []),
            'sampleRate': item.get('sample_rate'),
            'note': 'Region/dialect is not asserted; identity comes from the local ONNX model.',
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


def normalize(doc):
    if not isinstance(doc, dict):
        raise ValueError('dialogue must be a JSON object')
    mode = doc.get('mode') or 'narration'
    if mode not in ('narration', 'dialogue'):
        raise ValueError('mode must be narration or dialogue')
    speakers = doc.get('speakers') or []
    lines = doc.get('lines') or []
    if not isinstance(speakers, list) or not isinstance(lines, list):
        raise ValueError('speakers and lines must be arrays')
    if not 1 <= len(lines) <= 100:
        raise ValueError('dialogue needs 1-100 lines')
    valid_voices = {item['voiceId'] for item in profiles()['profiles']}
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
                                   'voiceProfileId': 'minhquang',
                                   'defaultSpeed': 1.0, 'speechStyle': '', 'version': 1}
    narrator = str(doc.get('narratorSpeakerId') or '') or ('narrator' if 'narrator' in speaker_map else '')
    if narrator and narrator not in speaker_map:
        raise ValueError('unknown narrator speaker')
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
        clean_lines.append({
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
            'audioFingerprint': '',
            'audioStatus': str(item.get('audioStatus') or 'missing'),
            'duration': float(item.get('duration') or 0),
            'actualStart': item.get('actualStart'),
            'actualEnd': item.get('actualEnd'),
            'taskId': item.get('taskId') or '',
            'audioArtifactId': item.get('audioArtifactId') or '',
            'regeneratedAt': item.get('regeneratedAt') or '',
        })
    result = {
        'schema': SCHEMA, 'mode': mode, 'projectId': str(doc.get('projectId') or ''),
        'revision': int(doc.get('revision') or 1),
        'narratorSpeakerId': narrator,
        'speakers': list(speaker_map.values()), 'lines': clean_lines,
        'bindings': {ident: {'characterId': item['characterId'], 'instanceId': item['instanceId'],
                             'voiceProfileId': item['voiceProfileId'], 'defaultSpeed': item['defaultSpeed']}
                     for ident, item in speaker_map.items()},
        'bindingsSource': 'speakers',
        'taskId': str(doc.get('taskId') or ''),
        'audioRevision': str(doc.get('audioRevision') or ''),
        'mergeFingerprint': str(doc.get('mergeFingerprint') or ''),
        'audioStale': bool(doc.get('audioStale', True)),
        'updatedAt': now(),
        'revisions': list(doc.get('revisions') or []),
    }
    result['contentFingerprint'] = sha(json.dumps({
        'mode': result['mode'], 'narratorSpeakerId': narrator,
        'speakers': result['speakers'],
        'lines': [{k: row[k] for k in ('text', 'speakerId', 'characterId', 'instanceId',
                                       'voiceProfileId', 'speed', 'pauseAfter', 'modelFingerprint')} for row in clean_lines],
    }, ensure_ascii=False, sort_keys=True))
    result['audioRevision'] = result['contentFingerprint']
    for row in result['lines']:
        row['audioFingerprint'] = sha(json.dumps({
            'text': row['text'], 'voiceProfileId': row['voiceProfileId'],
            'modelFingerprint': row['modelFingerprint'], 'speed': row['speed'],
            'pauseAfter': row['pauseAfter'], 'characterId': row['characterId'],
            'instanceId': row['instanceId'],
        }, ensure_ascii=False, sort_keys=True))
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
        doc['audioRevision'] = doc['contentFingerprint']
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
            row['audioStatus'] = chunk.get('status') or row['audioStatus']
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
        row = doc['lines'][index]
        task_id = str(payload.get('taskId') or doc.get('taskId') or '')
        if not TASK_RE.fullmatch(task_id):
            raise ValueError('invalid task id')
        body = {'task_id': task_id, 'chunk_index': index,
                'text': str(payload.get('text') or row['text']),
                'voice_id': str(payload.get('voiceProfileId') or row['voiceProfileId']),
                'speed': _number(payload.get('speed'), 'speed', 0.8, 1.2, row['speed']),
                'pause_after': _number(payload.get('pauseAfter'), 'pauseAfter', 0.0, 3.0, row['pauseAfter'])}
        if body['voice_id'] not in {item['voiceId'] for item in profiles()['profiles']}:
            raise ValueError('invalid voice id')
        result, _ = call_worker('POST', '/tts/regenerate_chunk', body, timeout=120)
        row.update({'text': body['text'], 'voiceProfileId': body['voice_id'],
                    'speed': body['speed'], 'pauseAfter': body['pause_after'],
                    'modelFingerprint': model_fingerprint(body['voice_id']),
                    'audioStatus': 'generating', 'duration': 0,
                    'actualStart': None, 'actualEnd': None,
                    'regeneratedAt': now()})
        row['audioFingerprint'] = sha(json.dumps({
            'text': row['text'], 'voiceProfileId': row['voiceProfileId'],
            'modelFingerprint': row['modelFingerprint'], 'speed': row['speed'],
            'pauseAfter': row['pauseAfter'], 'characterId': row['characterId'],
            'instanceId': row['instanceId'],
        }, ensure_ascii=False, sort_keys=True))
        doc['contentFingerprint'] = sha(json.dumps({
            'mode': doc['mode'], 'narratorSpeakerId': doc['narratorSpeakerId'],
            'speakers': doc['speakers'],
            'lines': [{key: line[key] for key in ('text', 'speakerId', 'characterId', 'instanceId',
                                                  'voiceProfileId', 'speed', 'pauseAfter',
                                                  'modelFingerprint')} for line in doc['lines']],
        }, ensure_ascii=False, sort_keys=True))
        doc['audioRevision'] = doc['contentFingerprint']
        doc['audioStale'] = True
        doc['mergeFingerprint'] = ''
        doc['updatedAt'] = now()
        doc.setdefault('revisions', []).append({
            'audioRevision': doc['audioRevision'], 'taskId': task_id,
            'lineIndex': index, 'lineId': row['id'], 'changedAt': now(),
            'reason': 'single-line regenerate', 'unchangedLinesKept': True,
        })
        m5_projects._atomic_json(dialogue_file(pid), doc)
    return {'status': 'ok', 'worker': result, 'lineIndex': index,
            'audioRevision': doc['audioRevision'], 'audioStale': True}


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
    check, _ = call_worker('GET', '/tts/status/' + task_id, timeout=15)
    if check.get('status') == 'processing':
        raise ValueError('dialogue audio is still generating')
    result, _ = call_worker('POST', '/tts/merge', {
        'task_id': task_id, 'output_format': fmt, 'fade_edges': True,
        'volume_match': True, 'crossfade': False, 'compressor': True,
    }, timeout=60)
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
    for index, row in enumerate(doc['lines']):
        row['audioStatus'] = 'merged'
        row['audioArtifactId'] = '%s/chunk_%d.wav' % (task_id, index)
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
    attached = m5_projects.get_narration(pid).get('narration') or {}
    if (attached.get('audio') or {}).get('revision') != doc.get('audioRevision'):
        raise ValueError('attached narration is not current; merge this dialogue revision first')
    handoff = m5_projects.handoff_to_director(pid)
    return {'status': 'ok', 'handoff': handoff, 'audioRevision': doc['audioRevision']}


def project_manifest(pid):
    doc = get(pid)
    return {'status': 'ok', 'projectId': pid, 'dialogue': doc,
            'source': dialogue_file(pid)}

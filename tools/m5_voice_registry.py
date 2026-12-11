#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.7 dynamic Voice Registry: single source of truth for installed voices."""

import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE_ROOT = os.path.join(ROOT, 'modules', 'voice')

def _resolve_paths():
    # Dev default: preserve existing project-relative paths.
    piper_dir = os.path.join(VOICE_ROOT, 'models', 'piper')
    registry_file = os.path.join(VOICE_ROOT, 'registry', 'voices.json')
    mode = (os.environ.get('AMS_PATH_MODE') or '').strip().lower()
    qa_root = (os.environ.get('AMS_QA_ROOT') or '').strip()
    run_id = (os.environ.get('AMS_QA_RUN_ID') or '').strip()
    if mode == 'qa':
        if not qa_root or not run_id or not os.path.isdir(qa_root):
            raise ValueError('Invalid QA voice registry path config')
        try:
            from path_manager import PathManager
        except Exception:
            import sys
            tools_dir = os.path.join(ROOT, 'tools')
            if tools_dir not in sys.path:
                sys.path.insert(0, tools_dir)
            from path_manager import PathManager
        pm = PathManager.for_qa(ROOT, qa_root, run_id)
        # Registry is mutable in QA -> QA run root. Piper models are read-only shared source.
        registry_file = pm.get('voice_registry_file')
        piper_dir = str(os.path.join(pm.get('source_voice_models_dir'), 'piper'))
        # Fail closed if resolved registry escapes QA run root.
        qa_run = os.path.realpath(str(os.path.join(qa_root, run_id)))
        rr = os.path.realpath(registry_file)
        if os.path.commonpath([rr, qa_run]) != qa_run:
            raise ValueError('QA registry path escapes QA run root')
    elif mode and mode not in ('development', 'dev'):
        raise ValueError('Invalid AMS_PATH_MODE for voice registry')
    return piper_dir, registry_file

PIPER_DIR = os.path.join(VOICE_ROOT, 'models', 'piper')
REGISTRY_FILE = os.path.join(VOICE_ROOT, 'registry', 'voices.json')
try:
    PIPER_DIR, REGISTRY_FILE = _resolve_paths()
except Exception:
    # Keep import-safe for legacy dev callers; runtime operations will still fail when used with bad QA config.
    if (os.environ.get('AMS_PATH_MODE') or '').strip().lower() == 'qa':
        # fail closed in QA
        raise
    PIPER_DIR = os.path.join(VOICE_ROOT, 'models', 'piper')
    REGISTRY_FILE = os.path.join(VOICE_ROOT, 'registry', 'voices.json')
SCHEMA = 'm5-voice-registry/1'
VOICE_ID_RE = re.compile(r'^[A-Za-z][A-Za-z0-9_-]{0,47}$')


def _read(path, default=None):
    try:
        with open(path, encoding='utf-8') as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return default


def _atomic(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp = path + '.tmp'
    with open(temp, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    os.replace(temp, path)


def _sha(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def _safe_path(relative):
    name = os.path.basename(str(relative or ''))
    if not name or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,95}', name):
        raise ValueError('unsafe model path in registry')
    path = os.path.join(PIPER_DIR, name)
    if os.path.commonpath([os.path.realpath(path), os.path.realpath(PIPER_DIR)]) != os.path.realpath(PIPER_DIR):
        raise ValueError('model path escapes V2 project')
    return path


def records():
    doc = _read(REGISTRY_FILE, {}) or {}
    return [item for item in (doc.get('voices') or []) if isinstance(item, dict)]


def by_id():
    return {str(item.get('voiceId')): item for item in records()
            if VOICE_ID_RE.fullmatch(str(item.get('voiceId') or ''))}


def registry():
    voices = []
    for item in records():
        voice_id = str(item.get('voiceId') or '')
        if not VOICE_ID_RE.fullmatch(voice_id):
            continue
        row = dict(item)
        try:
            model = _safe_path(row.get('modelPath'))
            config = _safe_path(row.get('configPath'))
        except ValueError as error:
            row.update({'installed': False, 'healthStatus': 'INVALID_PATH',
                        'healthError': str(error), 'runtimeReady': False})
            voices.append(row)
            continue
        installed = os.path.isfile(model) and os.path.isfile(config)
        health = 'MISSING'
        error = ''
        sample_rate = row.get('sampleRate')
        if installed:
            row['modelSha256'] = _sha(model)
            row['configSha256'] = _sha(config)
            row['modelBytes'] = os.path.getsize(model)
            row['modelFingerprint'] = hashlib.sha256((
                '%s:%s|%s:%s' % (os.path.basename(model), row['modelSha256'],
                                 os.path.basename(config), row['configSha256'])).encode('utf-8')).hexdigest()[:32]
            try:
                cfg = json.loads(open(config, encoding='utf-8').read())
                sample_rate = (cfg.get('audio') or {}).get('sample_rate')
                if not sample_rate:
                    raise ValueError('audio.sample_rate missing')
            except (OSError, ValueError) as exc:
                health = 'INVALID_CONFIG'
                error = str(exc)[:240]
            else:
                health = 'READY' if row.get('enabled') is True else 'DISABLED'
        else:
            error = 'Model hoặc config không tồn tại trong modules/voice/models/piper.'
        row.update({'installed': installed, 'sampleRate': sample_rate,
                    'healthStatus': health, 'healthError': error,
                    'runtimeReady': bool(installed and health == 'READY'),
                    'externalPath': False})
        voices.append(row)
    return {'schema': SCHEMA, 'source': 'modules/voice/registry/voices.json',
            'policy': 'Project-relative paths only; missing and invalid models are reported, never replaced.',
            'voices': voices}


def profiles():
    return [item for item in registry()['voices'] if item.get('enabled') is True]


def validate_selection(voice_id):
    row = by_id().get(str(voice_id or ''))
    if row is None:
        raise ValueError('Giọng đọc không có trong Voice Registry: %s' % voice_id)
    status = next((item for item in registry()['voices']
                   if item.get('voiceId') == voice_id), {})
    if status.get('healthStatus') != 'READY':
        raise ValueError(status.get('healthError') or
                         'Giọng đọc chưa sẵn sàng (%s); không tự chuyển sang giọng khác.' %
                         status.get('healthStatus', 'UNKNOWN'))
    return status


def toggle(voice_id, enabled):
    if not VOICE_ID_RE.fullmatch(str(voice_id or '')) or not isinstance(enabled, bool):
        raise ValueError('invalid voice toggle request')
    doc = _read(REGISTRY_FILE, {}) or {}
    found = False
    for item in doc.get('voices') or []:
        if isinstance(item, dict) and item.get('voiceId') == voice_id:
            item['enabled'] = enabled
            found = True
    if not found:
        raise ValueError('voice not found in registry')
    _atomic(REGISTRY_FILE, doc)
    return next(item for item in registry()['voices'] if item.get('voiceId') == voice_id)


def refresh():
    doc = _read(REGISTRY_FILE, {}) or {}
    for item in records():
        voice_id = str(item.get('voiceId') or '')
        if not VOICE_ID_RE.fullmatch(voice_id):
            continue
        status = next((row for row in registry()['voices'] if row.get('voiceId') == voice_id), {})
        item['healthStatus'] = status.get('healthStatus')
        item['healthError'] = status.get('healthError', '')
        if status.get('modelSha256'):
            item['modelSha256'] = status['modelSha256']
            item['configSha256'] = status['configSha256']
            item['modelBytes'] = status['modelBytes']
            item['modelFingerprint'] = status['modelFingerprint']
            item['sampleRate'] = status.get('sampleRate')
        item['installed'] = bool(status.get('installed'))
    doc['voices'] = records()
    _atomic(REGISTRY_FILE, doc)
    return registry()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 5.1 — prepare one real vertical-video pilot and stop at handoff.

The script keeps the user-supplied narration text byte-for-byte, generates real
audio through the browser-safe V2 voice proxy, attaches it to one unified
project, exports AI Context/instructions, and writes evidence. It never calls
ChatGPT, never writes a Director Plan, and never promotes visual or user
acceptance status.

    python tools/m5_1_prepare_pilot.py --base http://127.0.0.1:8300
"""

import argparse
import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_NAME = 'Cuộc gọi về cho mẹ'
PILOT_SCRIPT = (
    'Ngày còn nhỏ, chúng ta thường nghĩ rằng mẹ sẽ luôn ở đó. '
    'Mỗi sáng, mẹ gọi ta thức dậy. '
    'Mỗi chiều, mẹ đứng trước cửa chờ ta trở về. '
    'Rồi một ngày, ta lớn lên, rời xa quê nhà và mải mê với công việc của mình. '
    'Có những cuộc gọi của mẹ, ta vội vàng nói rằng mình đang bận. '
    'Nhưng mẹ chưa bao giờ trách. '
    'Mẹ chỉ nhẹ nhàng nhắc rằng, nhớ ăn uống đầy đủ, đừng làm việc quá sức. '
    'Đến khi trải qua những ngày mệt mỏi nhất, ta mới hiểu rằng, '
    'người thực sự mong ta bình an đôi khi chẳng cần bất cứ điều gì từ ta. '
    'Nếu hôm nay bạn vẫn còn có thể gọi về cho mẹ, hãy gọi đi. '
    'Đừng để sự quan tâm trở thành điều chỉ còn trong ký ức.'
)
STYLE = 'cham_rai'
VOICE_ID = 'minhquang'
EVIDENCE = os.path.join(ROOT, 'evidence', 'm5-1')
REPORT = os.path.join(ROOT, 'docs', 'qa', 'm5-1-pilot.json')


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def request_json(base, path, payload=None, method=None, timeout=300):
    url = base.rstrip('/') + path
    data = None
    headers = {'Accept': 'application/json'}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        headers['Content-Type'] = 'application/json; charset=utf-8'
    verb = method or ('POST' if payload is not None else 'GET')
    req = urllib.request.Request(url, data=data, headers=headers, method=verb)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            raw = response.read()
    except urllib.error.HTTPError as error:
        detail = error.read().decode('utf-8', errors='replace')[:800]
        raise RuntimeError(f'{verb} {path} -> HTTP {error.code}: {detail}') from error
    if not raw:
        return {}
    try:
        return json.loads(raw.decode('utf-8'))
    except (ValueError, UnicodeDecodeError):
        return {'_raw': raw}


def request_bytes(base, path, timeout=300):
    url = base.rstrip('/') + path
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.read()


def data_url(raw, media_type):
    return 'data:' + media_type + ';base64,' + base64.b64encode(raw).decode('ascii')


def find_project(base):
    data = request_json(base, '/v2/api/projects')
    for item in data.get('projects') or []:
        if item.get('name') == PROJECT_NAME and not item.get('trashed'):
            return item
    created = request_json(base, '/v2/api/projects', {'name': PROJECT_NAME, 'script': PILOT_SCRIPT})['project']
    return created


def proxy_path(task, name):
    # The proxy deliberately rejects encoded separators, so keep the slash
    # literal and only escape the already-restricted task identifier.
    return ('/v2/api/voice/tts/download_file?path='
            + urllib.parse.quote(task, safe='') + '/' + name)


def wait_status(base, task, wanted, deadline_seconds=900):
    started = time.time()
    last = None
    while time.time() - started < deadline_seconds:
        last = request_json(base, '/v2/api/voice/tts/status/' + urllib.parse.quote(task, safe=''))
        status = last.get('status')
        if status in wanted:
            return last
        if status in ('error', 'partial', 'paused') and status not in wanted:
            return last
        time.sleep(1.5)
    raise TimeoutError('voice status deadline exceeded: ' + str((last or {}).get('status')))


def ffprobe(path):
    executable = shutil.which('ffprobe')
    if not executable:
        return {'available': False, 'reason': 'ffprobe not on PATH'}
    done = subprocess.run(
        [executable, '-v', 'error', '-show_entries',
         'stream=codec_name,sample_rate,channels,duration:format=duration',
         '-of', 'json', path],
        capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
    if done.returncode != 0:
        return {'available': True, 'error': done.stderr.strip()[:400]}
    return {'available': True, 'raw': json.loads(done.stdout or '{}')}


def write_evidence(name, raw):
    os.makedirs(EVIDENCE, exist_ok=True)
    path = os.path.join(EVIDENCE, name)
    with open(path, 'wb') as handle:
        handle.write(raw)
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='http://127.0.0.1:8300')
    parser.add_argument('--force-voice', action='store_true', help='regenerate narration even if attached')
    args = parser.parse_args()
    base = args.base.rstrip('/')
    report = {
        'milestone': '5.1',
        'kind': 'real-vertical-video-pilot-preparation',
        'generatedAt': utc_now(),
        'baseUrl': base,
        'status': 'HANDOFF_READY',
        'note': ('AI Context and instructions were exported for user-owned ChatGPT Web. '
                 'No Director JSON was generated by the assistant. visual/user acceptance remain user-owned.'),
        'statusFields': {
            'VISUAL_REVIEW_STATUS': 'PARTIAL',
            'USER_ACCEPTANCE_STATUS': 'PARTIAL',
            'CHATGPT_WEB_PILOT_STATUS': 'USER_INPUT_REQUIRED',
            'REAL_SHORT_VIDEO_STATUS': 'USER_INPUT_REQUIRED',
            'REAL_LONG_VIDEO_STATUS': 'BLOCKED_ON_SHORT_ACCEPTANCE',
        },
        'scriptPolicy': {
            'exactUserScript': True,
            'characters': len(PILOT_SCRIPT),
            'sha256': sha256_bytes(PILOT_SCRIPT.encode('utf-8')),
            'changedToForceDuration': False,
        },
        'voicePreference': {'engine': 'internal Voice Studio', 'voiceId': VOICE_ID, 'style': STYLE},
        'checks': [],
    }

    def check(name, ok, detail=None):
        report['checks'].append({'name': name, 'pass': bool(ok), 'detail': detail})
        if not ok:
            raise RuntimeError(f'check failed: {name}: {detail}')

    project = find_project(base)
    pid = project['id']
    report['project'] = {'id': pid, 'name': project.get('name')}
    check('projectCreated', bool(pid), pid)

    settings = request_json(
        base, f'/v2/api/projects/{pid}/settings',
        {'orientation': 'vertical', 'resolution': {'width': 1080, 'height': 1920}, 'fps': 30},
        method='POST')['project']
    check('verticalSettings', settings.get('orientation') == 'vertical'
          and settings.get('resolution') == {'width': 1080, 'height': 1920}
          and settings.get('fps') == 30, settings.get('resolution'))

    script = request_json(base, f'/v2/api/projects/{pid}/script')
    check('scriptPreservedExactly', script.get('text') == PILOT_SCRIPT,
          {'project': len(script.get('text') or ''), 'expected': len(PILOT_SCRIPT)})

    health = request_json(base, '/v2/api/voice/tts/health')
    check('internalVoiceReady', bool(health.get('ready')), health.get('voices'))
    if not bool((health.get('voices') or {}).get(VOICE_ID, {}).get('ready')):
        raise RuntimeError('requested voice is not ready')

    narration_record = request_json(base, f'/v2/api/projects/{pid}/narration')
    attached = bool((narration_record.get('narration') or {}).get('segments'))
    if args.force_voice or not attached:
        analysis = request_json(base, '/v2/api/voice/narration/analyze',
                                {'text': PILOT_SCRIPT, 'style': STYLE, 'voice_id': VOICE_ID})
        segments = analysis.get('segments') or []
        check('analysisPreservesScript', ''.join(s['text'] for s in segments) == PILOT_SCRIPT,
              {'segments': len(segments)})
        generated = request_json(base, '/v2/api/voice/tts/generate-plan', {
            'source_text': PILOT_SCRIPT, 'segments': segments, 'voice_mode': 'low',
            'voice_id': VOICE_ID, 'output_format': 'mp3', 'speed': 1.0,
        })
        task = generated['task_id']
        status = wait_status(base, task, {'chunks_done', 'done', 'partial', 'error'})
        if status.get('status') == 'chunks_done':
            merged = request_json(base, '/v2/api/voice/tts/merge',
                                  {'task_id': task, 'output_format': 'mp3'})
            check('mergeReturnedAudio', bool(merged.get('audio_url')), merged.get('merge_mode'))
            status = wait_status(base, task, {'done', 'error'}, deadline_seconds=600)
        check('voiceTaskDone', status.get('status') == 'done',
              {'status': status.get('status'), 'error': status.get('error'),
               'progress': status.get('progress')})

        manifest_raw = request_bytes(base, proxy_path(task, 'tts_task_manifest.json'))
        manifest = json.loads(manifest_raw.decode('utf-8'))
        chunks = manifest.get('chunks') or []
        timed = [c for c in chunks if c.get('actual_start') is not None and c.get('actual_end') is not None]
        check('manifestHasActualTimings', bool(timed) and len(timed) == len(chunks),
              {'chunks': len(chunks), 'timed': len(timed)})
        srt_preview = request_json(base, '/v2/api/voice/tts/srt/preview',
                                   {'task_id': task, 'timing': 'actual'})
        srt_text = srt_preview.get('content') or ''
        check('srtUsesActualTiming', srt_preview.get('timing') == 'actual-segment' and bool(srt_text),
              srt_preview.get('timing'))

        wav_raw = request_bytes(base, proxy_path(task, 'final.wav'))
        mp3_raw = request_bytes(base, proxy_path(task, 'final.mp3'))
        narration = {
            'source': 'V2 Voice Studio · Milestone 5.1 real pilot',
            'taskId': task,
            'voiceId': VOICE_ID,
            'style': STYLE,
            'duration': float(status.get('duration') or 0),
            'originalText': PILOT_SCRIPT,
            'segments': [
                {
                    'id': f'seg_{c.get("index", i)}',
                    'index': int(c.get('index', i)),
                    'text': c.get('text', ''),
                    'start': float(c['actual_start']),
                    'end': float(c['actual_end']),
                    'voiceId': c.get('voice_id') or VOICE_ID,
                    'emotion': c.get('emotion') or STYLE,
                }
                for i, c in enumerate(chunks)
            ],
            'subtitleCues': [
                {'index': i + 1, 'start': float(c['actual_start']), 'end': float(c['actual_end']),
                 'text': c.get('text', '')}
                for i, c in enumerate(chunks)
            ],
            'timingPolicy': {
                'authoritativeFields': ['chunks[*].actual_start', 'chunks[*].actual_end'],
                'estimatedFieldsUsed': False,
            },
            'audio': {'duration': float(status.get('duration') or 0), 'format': 'mp3'},
        }
        attached_result = request_json(base, f'/v2/api/projects/{pid}/narration', {
            'narration': narration, 'audioWav': data_url(wav_raw, 'audio/wav'),
            'audioMp3': data_url(mp3_raw, 'audio/mpeg'), 'srtText': srt_text,
            'sourceTaskId': task,
        }, method='POST')
        check('narrationAttached', bool(attached_result.get('status') == 'ok'),
              attached_result.get('result', {}).get('files'))
    else:
        task = narration_record.get('sourceTaskId')
        check('existingNarrationReused', bool(task), task)

    manifest_raw = request_bytes(base, proxy_path(task, 'tts_task_manifest.json'))
    manifest = json.loads(manifest_raw.decode('utf-8'))
    chunks = manifest.get('chunks') or []
    timed = [c for c in chunks if c.get('actual_start') is not None and c.get('actual_end') is not None]
    check('authoritativeTimingOnly', bool(timed) and len(timed) == len(chunks),
          {'actual': len(timed), 'chunks': len(chunks)})

    handoff = request_json(base, f'/v2/api/projects/{pid}/handoff', {}, method='POST')
    check('directorHandoff', bool(handoff.get('result', {}).get('ok')),
          {'id': handoff.get('result', {}).get('id'), 'revision': handoff.get('result', {}).get('revision')})

    exported = request_json(base, f'/v2/api/projects/{pid}/context', {}, method='POST')
    context_result = exported['result']
    check('contextExported', bool(context_result.get('contextFile')) and
          bool(context_result.get('instructionsFile')),
          {'contextRevision': context_result.get('contextRevision'),
           'handoffRevision': context_result.get('handoffRevision')})
    legacy = context_result['id']
    context_raw = request_bytes(base, f'/v2/data/director/projects/{legacy}/context.json')
    instructions_raw = request_bytes(base, f'/v2/data/director/projects/{legacy}/instructions.md')
    context = json.loads(context_raw.decode('utf-8'))
    check('contextVersionPreserved', context.get('contextVersion') == 'm4-context/1', context.get('contextVersion'))
    check('contextRevisionBound', context.get('contextRevision') == context_result.get('contextRevision'),
          context.get('contextRevision'))

    project_dir = os.path.join(ROOT, 'v2', 'projects', pid)
    copies = {}
    for name, source in (
        ('m5-1-pilot-context.json', os.path.join(project_dir, 'context', 'context.json')),
        ('m5-1-pilot-instructions.md', os.path.join(project_dir, 'context', 'instructions.md')),
        ('m5-1-pilot-narration-manifest.json', os.path.join(project_dir, 'voice', 'manifest.json')),
        ('m5-1-pilot-voice.wav', os.path.join(project_dir, 'voice', 'final.wav')),
        ('m5-1-pilot-voice.mp3', os.path.join(project_dir, 'voice', 'final.mp3')),
        ('m5-1-pilot-voice.srt', os.path.join(project_dir, 'voice', 'final.srt')),
        # The worker task manifest is downloaded through the proxy above; the
        # unified project only stores a small status.json for the task id.
        ('m5-1-pilot-tts-task-manifest.json', None),
    ):
        if source is None:
            raw = manifest_raw
        else:
            if not os.path.isfile(source):
                # Context may only exist in the Director project on older layouts.
                fallback = os.path.join(ROOT, *context_result['contextFile'].split('/')) if name.endswith('context.json') else None
                if fallback and os.path.isfile(fallback):
                    source = fallback
                elif name.endswith('instructions.md'):
                    source = os.path.join(ROOT, *context_result['instructionsFile'].split('/'))
            if not os.path.isfile(source):
                raise RuntimeError('evidence source missing: ' + source)
            with open(source, 'rb') as handle:
                raw = handle.read()
        path = write_evidence(name, raw)
        copies[name] = {
            'path': os.path.relpath(path, ROOT).replace(os.sep, '/'),
            'bytes': len(raw), 'sha256': sha256_bytes(raw),
        }

    wav_path = os.path.join(EVIDENCE, 'm5-1-pilot-voice.wav')
    report['voice'] = {
        'taskId': task,
        'voiceId': VOICE_ID,
        'style': STYLE,
        'durationSeconds': float(context['project'].get('narrationDuration') or 0),
        'within60Seconds': float(context['project'].get('narrationDuration') or 0) <= 60,
        'durationPolicy': ('Real duration recorded as measured; script was not changed to force a 60s limit.'
                           if float(context['project'].get('narrationDuration') or 0) <= 60 else
                           'Real duration exceeds 60s; script was NOT changed to force the limit.'),
        'segmentCount': len(timed),
        'firstActual': {'start': timed[0]['actual_start'], 'end': timed[0]['actual_end']},
        'lastActual': {'start': timed[-1]['actual_start'], 'end': timed[-1]['actual_end']},
        'wavProbe': ffprobe(wav_path),
    }
    report['context'] = {
        'contextVersion': context.get('contextVersion'),
        'contextRevision': context.get('contextRevision'),
        'handoffRevision': context_result.get('handoffRevision'),
        'handoffFingerprint': context_result.get('handoffFingerprint'),
        'directorProjectId': legacy,
        'files': {
            'contextFile': context_result.get('contextFile'),
            'instructionsFile': context_result.get('instructionsFile'),
        },
    }
    report['evidence'] = copies
    report['statusFields']['CHATGPT_WEB_PILOT_STATUS'] = 'USER_INPUT_REQUIRED'
    report['nextUserAction'] = (
        'Send evidence/m5-1/m5-1-pilot-context.json and m5-1-pilot-instructions.md to ChatGPT Web yourself, '
        'then return the Director JSON for validation. The assistant does not create it.'
    )
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'status': 'HANDOFF_READY', 'projectId': pid, 'taskId': task,
                      'duration': report['voice']['durationSeconds'],
                      'report': os.path.relpath(REPORT, ROOT).replace(os.sep, '/')},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as error:
        print('M5.1 pilot preparation failed: ' + str(error), file=sys.stderr)
        raise

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.2 — fresh AI Context / Director Instructions handoff evidence.

    python tools/m5_2_context_handoff.py --base http://127.0.0.1:8320

Creates a new unified Studio project with a real 2–3 minute Vietnamese
storytelling script, generates real Voice Studio narration, exports AI Context
and Director Instructions, then verifies that no Director plan, validation,
compile or render artifact was created.  This tool deliberately stops before
the Director planning gate and never grants visual or user approval.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

OUT = os.path.join(ROOT, 'evidence', 'm5-2', 'context-handoff', 'report.json')
TIMEOUTS = {
    'api': 30, 'analysis': 60, 'ttsGenerate': 300, 'ttsMerge': 300,
    'download': 120, 'contextExport': 120, 'voiceStatus': 300,
    'fullHandoff': 900,
}
STYLE = 'cham_rai'
VOICE_ID = 'minhquang'
PROJECT_NAME = 'Chuyến xe cuối năm — câu chuyện dài 2–3 phút'
SCRIPT = (
    'Hôm đó là hai mươi ba tháng chạp, xe buýt rời bến lúc trời chưa sáng. '
    'Tôi ngồi cạnh cửa, tay bám chiếc túi vải cũ, trong đó có lá thư chưa kịp gửi của bà. '
    'Bà viết thư từ khi tôi còn đi học, chữ nghiêng, nét mực đậm chỗ này, nhạt chỗ kia. '
    'Tôi đọc từng dòng mà như nghe bà ngồi bên bếp lửa, kể về những mùa bánh chưng xưa. '
    'Xe qua cánh đồng, sương còn đậu trên cỏ, những hàng cây trụi lá hiện ra rồi lại khuất. '
    'Tôi nghĩ về cái sân nhà cũ, nơi bà thường phơi nắng chiếc áo len của tôi. '
    'Năm ấy tôi đi xa, mang theo một cái điện thoại nhỏ và lời hứa sẽ gọi thường xuyên. '
    'Nhưng công việc cứ kéo dài, cuộc gọi vì thế cũng ngày một ngắn lại. '
    'Tôi bảo bà rằng mình bận, rồi hứa tuần sau sẽ gọi dài hơn. '
    'Tuần sau lại thành tháng sau, và tháng sau lại thành một cái tin nhắn vội vã. '
    'Chiều nay, khi xe dừng ở bến cũ, tôi thấy bà đứng dưới gốc cây, áo len vẫn màu xanh năm ấy. '
    'Bà không hỏi tại sao tôi về muộn, chỉ đưa tay lấy chiếc túi vải và cười. '
    'Tôi đưa lá thư cho bà, bảo rằng tôi đã đọc nó mười lần nhưng vẫn chưa hiểu hết. '
    'Bà bảo, thư viết cho người đi xa, nên phải đọc bằng cả chỗ nhớ và chỗ hối tiếc. '
    'Tôi ngồi xuống bậc thềm, kể cho bà nghe về thành phố, về những đêm làm việc muộn, '
    'và về lần tôi cầm điện thoại lên rồi lại đặt xuống vì không biết mở đầu thế nào. '
    'Bà lắng nghe, đôi khi gật đầu, đôi khi đưa tay sửa lại cái khăn choàng vai tôi. '
    'Rồi bà bảo, con không cần một câu chuyện hoàn hảo để gọi cho mẹ. '
    'Chỉ cần con nghĩ đến nhà, và bấm nút gọi trước khi lưỡng lự kịp lớn lên. '
    'Tôi hứa sẽ làm như vậy, không đợi đến lễ, không đợi đến khi mọi việc đều xong xuôi. '
    'Tối ấy, trong căn bếp vẫn mùi gạo nếp và quế, tôi ngồi cạnh bà và gọi cho mẹ. '
    'Tiếng chuông vang lên hai lần rồi đầu dây kia vui vẻ hỏi, con ơi, con có ăn cơm chưa. '
    'Tôi cười, bảo có, và nói rằng hôm nay con có nhiều chuyện để kể. '
    'Chiếc điện thoại nhỏ năm ấy vẫn nằm trong ngăn kéo, nhưng tôi đã tìm được cách dùng nó. '
    'Đó không phải là một phát minh lớn, cũng chẳng phải điều gì đáng khoe với ai. '
    'Chỉ là một câu gọi bình thường, được thực hiện đúng lúc, giữa một mùa sắp tàn. '
    'Nếu bạn đang đọc câu chuyện này mà thấy mình cũng có một cuộc gọi đang chờ, '
    'thì xin hãy dừng lại một nhịp, thở đều, và bấm nút ấy ngay hôm nay. '
    'Không cần đợi đến tết, không cần viết trước một lời hay, không cần ai nhắc bạn. '
    'Bởi đôi khi điều giữ một người lại gần ta, không phải là lời hứa dài, '
    'mà là tiếng chuông ngắn vang lên từ một bàn tay đang run rẩy nhưng đã quyết định gọi.'
)


class HandoffError(RuntimeError):
    pass


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def read_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return default


def write_json(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp = path + '.tmp'
    with open(temp, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    os.replace(temp, path)


def rel(path):
    return os.path.relpath(path, ROOT).replace('\\', '/')


def request_json(base, path, payload=None, method=None, timeout=TIMEOUTS['api']):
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
        detail = error.read().decode('utf-8', errors='replace')[:1600]
        raise HandoffError(f'{verb} {path} -> HTTP {error.code}: {detail}') from error
    if not raw:
        return {}
    try:
        return json.loads(raw.decode('utf-8'))
    except (ValueError, UnicodeDecodeError):
        return {'_raw': raw[:200].decode('utf-8', errors='replace')}


def request_bytes(base, path, timeout=TIMEOUTS['download']):
    with urllib.request.urlopen(base.rstrip('/') + path, timeout=timeout) as response:
        return response.read()


def proxy_path(task, name):
    return ('/v2/api/voice/tts/download_file?path='
            + urllib.parse.quote(task, safe='') + '/' + name)


def record_timeout(report, task_id, command, detail):
    entry = {'taskId': task_id, 'command': command, 'detail': detail,
             'at': utc(), 'result': 'TIMEOUT'}
    report.setdefault('timeouts', []).append(entry)
    return entry


def guard(report, deadline, task_id):
    if time.monotonic() >= deadline:
        record_timeout(report, task_id, task_id,
                       f'deadline {TIMEOUTS["fullHandoff"]}s exceeded')
        raise HandoffError(f'{task_id}: handoff deadline exceeded')


def wait_status(base, task, wanted, report=None, label='voiceStatus'):
    deadline_seconds = TIMEOUTS['voiceStatus']
    started = time.monotonic()
    last = None
    while time.monotonic() - started < deadline_seconds:
        last = request_json(base, '/v2/api/voice/tts/status/' + urllib.parse.quote(task, safe=''),
                            timeout=TIMEOUTS['api'])
        if last.get('status') in wanted:
            return last
        if last.get('status') in ('error', 'partial', 'paused') and last.get('status') not in wanted:
            return last
        time.sleep(2.0)
    detail = 'voice status deadline exceeded: ' + str((last or {}).get('status'))
    if report is not None:
        record_timeout(report, label, 'GET /v2/api/voice/tts/status/' + task, detail)
    raise HandoffError(detail)


def check(report, name, ok, detail=None):
    report['checks'].append({'name': name, 'pass': bool(ok), 'detail': detail})
    if not ok:
        raise HandoffError(f'check failed: {name}: {detail}')
    return True


def data_url(raw, media_type):
    return 'data:' + media_type + ';base64,' + base64.b64encode(raw).decode('ascii')


def make_voice(base, report):
    health = request_json(base, '/v2/api/voice/tts/health', timeout=TIMEOUTS['api'])
    check(report, 'voiceReady', bool(health.get('ready'))
          and bool((health.get('voices') or {}).get(VOICE_ID, {}).get('ready')),
          {'ready': health.get('ready'), 'voice': VOICE_ID})
    analysis = request_json(base, '/v2/api/voice/narration/analyze',
                            {'text': SCRIPT, 'style': STYLE, 'voice_id': VOICE_ID},
                            timeout=TIMEOUTS['analysis'])
    segments = analysis.get('segments') or []
    check(report, 'analysisPreservesScript',
          ''.join(item.get('text', '') for item in segments) == SCRIPT,
          {'segments': len(segments), 'characters': len(SCRIPT)})
    generated = request_json(base, '/v2/api/voice/tts/generate-plan', {
        'source_text': SCRIPT, 'segments': segments, 'voice_mode': 'low',
        'voice_id': VOICE_ID, 'output_format': 'mp3', 'speed': 1.0,
    }, timeout=TIMEOUTS['ttsGenerate'])
    task = str(generated.get('task_id') or '')
    check(report, 'ttsTaskCreated', bool(task), task)
    status = wait_status(base, task, {'chunks_done', 'done', 'partial', 'error'},
                         report=report, label='ttsChunks')
    if status.get('status') == 'chunks_done':
        merged = request_json(base, '/v2/api/voice/tts/merge',
                              {'task_id': task, 'output_format': 'mp3'},
                              timeout=TIMEOUTS['ttsMerge'])
        check(report, 'ttsMerged', bool(merged.get('audio_url')), merged.get('merge_mode'))
        status = wait_status(base, task, {'done', 'error'}, report=report, label='ttsMergeWait')
    check(report, 'ttsDone', status.get('status') == 'done',
          {'status': status.get('status'), 'error': status.get('error')})
    duration = float(status.get('duration') or 0)
    check(report, 'duration2To3Minutes', 120.0 <= duration <= 180.0, {'seconds': duration})

    manifest_raw = request_bytes(base, proxy_path(task, 'tts_task_manifest.json'))
    manifest = json.loads(manifest_raw.decode('utf-8'))
    chunks = manifest.get('chunks') or []
    timed = [item for item in chunks
             if item.get('actual_start') is not None and item.get('actual_end') is not None]
    check(report, 'actualTimingOnly', bool(timed) and len(timed) == len(chunks),
          {'chunks': len(chunks), 'timed': len(timed)})
    srt_preview = request_json(base, '/v2/api/voice/tts/srt/preview',
                               {'task_id': task, 'timing': 'actual'},
                               timeout=TIMEOUTS['analysis'])
    srt_text = srt_preview.get('content') or ''
    check(report, 'srtActualSegments', srt_preview.get('timing') == 'actual-segment' and bool(srt_text),
          srt_preview.get('timing'))
    wav_raw = request_bytes(base, proxy_path(task, 'final.wav'))
    mp3_raw = request_bytes(base, proxy_path(task, 'final.mp3'))
    narration = {
        'source': 'V2 Voice Studio · M5.2 storytelling context handoff',
        'taskId': task,
        'voiceId': VOICE_ID,
        'style': STYLE,
        'duration': duration,
        'originalText': SCRIPT,
        'segments': [
            {
                'id': f'seg_{item.get("index", i)}',
                'index': int(item.get('index', i)),
                'text': item.get('text', ''),
                'start': float(item['actual_start']),
                'end': float(item['actual_end']),
                'voiceId': item.get('voice_id') or VOICE_ID,
                'emotion': item.get('emotion') or STYLE,
            }
            for i, item in enumerate(chunks)
        ],
        'subtitleCues': [
            {'index': i + 1, 'start': float(item['actual_start']),
             'end': float(item['actual_end']), 'text': item.get('text', '')}
            for i, item in enumerate(chunks)
        ],
        'timingPolicy': {
            'authoritativeFields': ['chunks[*].actual_start', 'chunks[*].actual_end'],
            'estimatedFieldsUsed': False,
        },
        'audio': {'duration': duration, 'format': 'mp3'},
    }
    report['voice'] = {
        'taskId': task, 'voiceId': VOICE_ID, 'style': STYLE,
        'durationSeconds': duration, 'segmentCount': len(narration['segments']),
        'manifestSha256': sha256_bytes(manifest_raw),
        'mp3Sha256': sha256_bytes(mp3_raw),
        'wavSha256': sha256_bytes(wav_raw),
        'srtSha256': sha256_bytes(srt_text.encode('utf-8')),
    }
    return narration, wav_raw, mp3_raw, srt_text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='http://127.0.0.1:8320')
    parser.add_argument('--out', default=rel(OUT))
    parser.add_argument('--deadline', type=int, default=TIMEOUTS['fullHandoff'],
                        help='hard deadline for the whole handoff in seconds')
    args = parser.parse_args()
    deadline = time.monotonic() + max(60, args.deadline)

    report = {
        'schemaVersion': 'm5-2-context-handoff/1',
        'generatedAt': utc(),
        'baseUrl': args.base.rstrip('/'),
        'provenance': {
            'isUserProject': True,
            'isQaFixture': False,
            'isChatGptWebPlan': False,
            'authoredBy': 'V2 unified Studio workflow (API-equivalent to UI)',
            'purpose': 'Fresh AI Context + Director Instructions handoff only; no Director plan',
        },
        'checks': [],
        'timeouts': [],
        'timeoutPolicy': dict(TIMEOUTS, fullHandoff=args.deadline),
        'CONTEXT_EXPORT_STATUS': 'PENDING',
        'VISUAL_REVIEW_STATUS': 'PENDING_USER',
        'USER_ACCEPTANCE_STATUS': 'PENDING_USER',
    }
    try:
        guard(report, deadline, 'projectCreate')
        created = request_json(args.base, '/v2/api/projects',
                               {'name': PROJECT_NAME, 'script': SCRIPT},
                               timeout=TIMEOUTS['api'])
        pid = str(created.get('id') or created.get('projectId') or created.get('project', {}).get('id') or '')
        check(report, 'projectCreated', bool(pid), pid)
        report['projectId'] = pid
        report['projectName'] = PROJECT_NAME
        report['directorProjectId'] = 'm5_' + pid

        guard(report, deadline, 'scriptSave')
        saved = request_json(args.base, f'/v2/api/projects/{pid}/script',
                             {'text': SCRIPT, 'note': 'M5.2 storytelling handoff source'},
                             timeout=TIMEOUTS['api'])
        check(report, 'scriptSaved', saved.get('status') == 'ok',
              {'status': saved.get('status'), 'version': saved.get('version')})

        guard(report, deadline, 'voiceNarration')
        narration, wav_raw, mp3_raw, srt_text = make_voice(args.base, report)
        guard(report, deadline, 'narrationAttach')
        attached = request_json(args.base, f'/v2/api/projects/{pid}/narration', {
            'narration': narration,
            'audioWav': data_url(wav_raw, 'audio/wav'),
            'audioMp3': data_url(mp3_raw, 'audio/mpeg'),
            'srtText': srt_text,
            'sourceTaskId': report['voice']['taskId'],
        }, timeout=TIMEOUTS['contextExport'])
        check(report, 'narrationAttached', attached.get('status') == 'ok',
              {'status': attached.get('status'),
               'files': [item.get('name') for item in (attached.get('result') or []).get('files', [])]})

        exported = request_json(args.base, f'/v2/api/projects/{pid}/context', {},
                                timeout=TIMEOUTS['contextExport'])
        result = exported.get('result') or exported
        check(report, 'contextExportReturned', exported.get('status') == 'ok'
              and bool(result.get('contextRevision'))
              and bool((result.get('context') or {}).get('project')),
              {'status': exported.get('status'), 'keys': list(result.keys())[:12],
               'contextRevision': result.get('contextRevision')})
        revision = str(result.get('contextRevision'))

        detail = request_json(args.base, f'/v2/api/projects/{pid}', timeout=TIMEOUTS['api'])
        project = detail.get('project') or detail
        flags = project.get('flags') or {}
        check(report, 'flagsFreshContextOnly',
              flags.get('hasContext') is True
              and flags.get('stale') is False
              and flags.get('hasPlan') is False
              and flags.get('validationPassed') is False
              and flags.get('compiled') is False
              and flags.get('rendered') is False
              and flags.get('rendering') is False,
              {'status': project.get('status'), 'flags': flags})
        check(report, 'noDirectorProductionArtifacts',
              all(flags.get(key) is False for key in
                  ('hasPlan', 'validationPassed', 'compiled', 'rendered')))

        unified_context = os.path.join(ROOT, 'v2', 'projects', pid, 'context', 'context.json')
        unified_instructions = os.path.join(ROOT, 'v2', 'projects', pid, 'context', 'instructions.md')
        director_root = os.path.join(ROOT, 'v2', 'data', 'director', 'projects', 'm5_' + pid)
        context = read_json(unified_context)
        instructions = ''
        if os.path.isfile(unified_instructions):
            instructions = open(unified_instructions, encoding='utf-8').read()
        check(report, 'contextFilesFresh',
              bool(context) and context.get('contextRevision') == revision
              and bool(context.get('generatedAt')) and revision in instructions,
              {'contextRevision': (context or {}).get('contextRevision'),
               'generatedAt': (context or {}).get('generatedAt'),
               'instructionsHasRevision': revision in instructions})
        source_id = ((context or {}).get('project') or {}).get('sourceProjectId')
        check(report, 'contextPointsToUserProject', source_id == pid, source_id)

        forbidden = ['plan.json', 'validation.json', 'compile.json', 'render.json', 'sync.json']
        forbidden_state = {name: os.path.exists(os.path.join(director_root, name))
                           for name in forbidden}
        check(report, 'directorArtifactsAbsent', not any(forbidden_state.values()), forbidden_state)

        project_context = os.path.join(director_root, 'context.json')
        project_instructions = os.path.join(director_root, 'instructions.md')
        check(report, 'directorContextFilesExist',
              os.path.isfile(project_context) and os.path.isfile(project_instructions),
              {'context': os.path.isfile(project_context),
               'instructions': os.path.isfile(project_instructions)})
        report['artifacts'] = {
            'unifiedContext': rel(unified_context),
            'unifiedInstructions': rel(unified_instructions),
            'directorContext': rel(project_context),
            'directorInstructions': rel(project_instructions),
            'contextSha256': sha256_file(unified_context) if os.path.isfile(unified_context) else None,
            'instructionsSha256': sha256_file(unified_instructions)
            if os.path.isfile(unified_instructions) else None,
            'bytes': os.path.getsize(unified_context) if os.path.isfile(unified_context) else None,
        }
        report['contextRevision'] = revision
        report['generatedAt'] = (context or {}).get('generatedAt')
        report['status'] = project.get('status')
        report['flags'] = flags
        report['CONTEXT_EXPORT_STATUS'] = 'PASS'
    except TimeoutError as error:
        report['CONTEXT_EXPORT_STATUS'] = 'TIMEOUT'
        record_timeout(report, 'contextHandoff', 'm5_2_context_handoff.py', TIMEOUTS['fullHandoff'],
                       error)
        report['error'] = f'{type(error).__name__}: {error}'
    except Exception as error:
        report['CONTEXT_EXPORT_STATUS'] = 'FAIL'
        report['error'] = f'{type(error).__name__}: {error}'

    out = os.path.abspath(os.path.join(ROOT, args.out))
    write_json(out, report)
    print(json.dumps({'status': report['CONTEXT_EXPORT_STATUS'],
                      'failed': [item['name'] for item in report['checks'] if not item['pass']],
                      'projectId': report.get('projectId'),
                      'contextRevision': report.get('contextRevision'),
                      'evidence': rel(out)}, ensure_ascii=False, indent=2))
    return 0 if report['CONTEXT_EXPORT_STATUS'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

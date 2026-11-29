#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.2 — two real, QA-authored Director fixtures (vertical A, horizontal B).

    python tools/m5_2_qa_fixtures.py --base http://127.0.0.1:8320

Each fixture is authored by this QA tool, never copied from a ChatGPT Web plan
and never attributed to the user.  It runs the real sequence:

    project + settings -> Voice Studio TTS -> narration handoff -> AI Context
    -> QA-authored Director Plan -> Validate -> Compile -> Preview -> Render

It records compiled action timing (``timings.json.actionSteps``), concurrency,
props/partner/target interaction, camera shot timelines, caption safe-area
geometry, render-state transitions, MP4 technical checks and contact sheets.
Visual review and user acceptance remain PENDING_USER.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import os
import re
import shutil
import socket
import subprocess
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

import m5_2_action_timing as timing  # noqa: E402

FRAME = 1.0 / 30.0
COMPILE_VERSION = 'm4-compile/5'
CHROME = os.environ.get('CHROME') or r'C:\Program Files\Google\Chrome\Application\chrome.exe'

STYLE = 'cham_rai'
VOICE_ID = 'minhquang'
EVIDENCE_ROOT = os.path.join(ROOT, 'evidence', 'qa-fixtures')
RUNS_ROOT = os.path.join(ROOT, 'evidence', 'qa-runs')
AGGREGATE = os.path.join(ROOT, 'docs', 'qa', 'm5-2-qa-fixtures.json')
LATEST_ATTEMPT = os.path.join(ROOT, 'docs', 'qa', 'm5-2-latest-attempt.json')

# Real measured medians from docs/qa/m5-1-action-review.json.  These are timing
# evidence only; they are not visual approval and never replace defaultDuration
# claims in the catalog.
D = {'nod': 1.4, 'wave': 2.25, 'lookAt': 1.9, 'handOver': 1.33,
     'take': 1.33, 'walk': 2.43, 'shake': 1.5, 'highFive': 2.1}


def studio_orientation(fixture):
    """Studio settings/plan contract uses `landscape` for horizontal framing."""
    return 'landscape' if fixture['orientation'] == 'horizontal' else fixture['orientation']

FIXTURES = {
    'A': {
        'label': 'A',
        'name': 'M5.2 QA FIXTURE A — VERTICAL — QA-AUTHORED',
        'script': (
            'Đây là phim kiểm thử ngắn, ký hiệu A, do QA dựng trực tiếp trong phòng thí nghiệm. '
            'Hai nhân vật đứng trong khung hình dọc. '
            'Người đầu tiên nhìn sang bạn diễn, đưa chiếc cốc, và người kia nhận lấy. '
            'Camera lần lượt chuyển từ toàn cảnh đến toàn thân, trung cảnh rồi cận mặt. '
            'Phụ đề luôn nằm trong vùng an toàn.'
        ),
        'orientation': 'vertical',
        'resolution': {'width': 1080, 'height': 1920},
        'background': 'yard',
        'giver': 'young_woman',
        'receiver': 'young_man',
        'positions': {'a': 480, 'b': 660},
        'height': 720,
        'lookPointA': {'x': 390, 'y': 150},
        'lookPointB': {'x': 20, 'y': 150},
    },
    'B': {
        'label': 'B',
        'name': 'M5.2 QA FIXTURE B — HORIZONTAL — QA-AUTHORED',
        'script': (
            'Đây là phim kiểm thử ngắn, ký hiệu B, dùng khung hình ngang để kiểm tra bố cục. '
            'Hai nhân vật đứng gần nhau phía trước bối cảnh. '
            'Họ trao nhau chiếc cốc rồi cùng vẫy tay. '
            'Máy quay đi từ toàn cảnh đến cận mặt, các cạnh phụ đề vẫn cách đều mép hình. '
            'Toàn bộ là dữ kiện QA, không phải phim nghiệm thu.'
        ),
        'orientation': 'horizontal',
        'resolution': {'width': 1920, 'height': 1080},
        'background': 'living-room',
        'giver': 'young_man',
        'receiver': 'young_woman',
        'positions': {'a': 885, 'b': 1035},
        'height': 620,
        'lookPointA': {'x': 390, 'y': 150},
        'lookPointB': {'x': 20, 'y': 150},
    },
}


class FixtureError(RuntimeError):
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


def write_bytes(path, raw):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as handle:
        handle.write(raw)
    return path


def rel(path):
    return os.path.relpath(path, ROOT).replace('\\', '/')


def request_json(base, path, payload=None, method=None, timeout=900):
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
        raise FixtureError(f'{verb} {path} -> HTTP {error.code}: {detail}') from error
    if not raw:
        return {}
    try:
        return json.loads(raw.decode('utf-8'))
    except (ValueError, UnicodeDecodeError):
        return {'_raw': raw[:200].decode('utf-8', errors='replace')}


def request_bytes(base, path, timeout=900):
    url = base.rstrip('/') + path
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return response.read()


def run(command, timeout=900):
    return subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          text=True, encoding='utf-8', errors='replace', timeout=timeout)


def proxy_path(task, name):
    return ('/v2/api/voice/tts/download_file?path='
            + urllib.parse.quote(task, safe='') + '/' + name)


def wait_status(base, task, wanted, deadline_seconds=900):
    started = time.time()
    last = None
    while time.time() - started < deadline_seconds:
        last = request_json(base, '/v2/api/voice/tts/status/' + urllib.parse.quote(task, safe=''),
                            timeout=60)
        if last.get('status') in wanted:
            return last
        if last.get('status') in ('error', 'partial', 'paused') and last.get('status') not in wanted:
            return last
        time.sleep(1.5)
    raise FixtureError('voice status deadline exceeded: ' + str((last or {}).get('status')))


def check(report, name, ok, detail=None):
    report['checks'].append({'name': name, 'pass': bool(ok), 'detail': detail})
    if not ok:
        raise FixtureError(f'check failed: {name}: {detail}')
    return True


def data_url(raw, media_type):
    return 'data:' + media_type + ';base64,' + base64.b64encode(raw).decode('ascii')


def make_voice(base, fixture, report):
    script = fixture['script']
    health = request_json(base, '/v2/api/voice/tts/health', timeout=60)
    check(report, 'voiceReady', bool(health.get('ready'))
          and bool((health.get('voices') or {}).get(VOICE_ID, {}).get('ready')),
          {'ready': health.get('ready'), 'voice': VOICE_ID})
    analysis = request_json(base, '/v2/api/voice/narration/analyze',
                            {'text': script, 'style': STYLE, 'voice_id': VOICE_ID}, timeout=180)
    segments = analysis.get('segments') or []
    check(report, 'analysisPreservesScript',
          ''.join(item.get('text', '') for item in segments) == script,
          {'segments': len(segments), 'characters': len(script)})
    generated = request_json(base, '/v2/api/voice/tts/generate-plan', {
        'source_text': script, 'segments': segments, 'voice_mode': 'low',
        'voice_id': VOICE_ID, 'output_format': 'mp3', 'speed': 1.0,
    }, timeout=180)
    task = str(generated.get('task_id') or '')
    check(report, 'ttsTaskCreated', bool(task), task)
    status = wait_status(base, task, {'chunks_done', 'done', 'partial', 'error'})
    if status.get('status') == 'chunks_done':
        merged = request_json(base, '/v2/api/voice/tts/merge',
                              {'task_id': task, 'output_format': 'mp3'}, timeout=300)
        check(report, 'ttsMerged', bool(merged.get('audio_url')), merged.get('merge_mode'))
        status = wait_status(base, task, {'done', 'error'})
    check(report, 'ttsDone', status.get('status') == 'done',
          {'status': status.get('status'), 'error': status.get('error')})

    manifest_raw = request_bytes(base, proxy_path(task, 'tts_task_manifest.json'))
    manifest = json.loads(manifest_raw.decode('utf-8'))
    chunks = manifest.get('chunks') or []
    timed = [c for c in chunks if c.get('actual_start') is not None and c.get('actual_end') is not None]
    check(report, 'actualTimingOnly', bool(timed) and len(timed) == len(chunks),
          {'chunks': len(chunks), 'timed': len(timed)})
    srt_preview = request_json(base, '/v2/api/voice/tts/srt/preview',
                               {'task_id': task, 'timing': 'actual'}, timeout=180)
    srt_text = srt_preview.get('content') or ''
    check(report, 'srtActualSegments', srt_preview.get('timing') == 'actual-segment' and bool(srt_text),
          srt_preview.get('timing'))
    wav_raw = request_bytes(base, proxy_path(task, 'final.wav'))
    mp3_raw = request_bytes(base, proxy_path(task, 'final.mp3'))

    duration = float(status.get('duration') or 0)
    check(report, 'duration20To30s', 20.0 <= duration <= 30.0, {'seconds': duration})
    narration = {
        'source': f'V2 Voice Studio · M5.2 QA fixture {fixture["label"]}',
        'taskId': task,
        'voiceId': VOICE_ID,
        'style': STYLE,
        'duration': duration,
        'originalText': script,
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
        'audio': {'duration': duration, 'format': 'mp3'},
    }
    report['voice'] = {
        'taskId': task, 'voiceId': VOICE_ID, 'style': STYLE,
        'durationSeconds': duration, 'segmentCount': len(narration['segments']),
        'manifestSha256': sha256_bytes(manifest_raw),
    }
    return narration, wav_raw, mp3_raw, srt_text, manifest_raw


def snap_frame(value):
    """Nearest 30 FPS frame boundary."""
    return round(float(value) * 30.0) / 30.0


def floor_frame(value):
    return math.floor(float(value) * 30.0 + 1e-9) / 30.0


def ceil_frame(value):
    return math.ceil(float(value) * 30.0 - 1e-9) / 30.0


def split_segments(segments, count=4):
    ordered = sorted(segments, key=lambda item: float(item.get('start') or 0))
    if len(ordered) < count:
        raise FixtureError(f'need at least {count} narration segments, got {len(ordered)}')
    total = float(ordered[-1].get('end') or 0)
    cuts = [0]
    for index in range(1, count):
        target = total * index / count
        candidates = [i for i in range(1, len(ordered) - (count - index)) if i > cuts[-1]]
        if not candidates:
            raise FixtureError('not enough segments for four scenes')
        best = min(candidates, key=lambda i: abs(float(ordered[i].get('end') or 0) - target))
        cuts.append(best)
    cuts.append(len(ordered))
    groups = [ordered[cuts[i]:cuts[i + 1]] for i in range(count)]
    if any(not group for group in groups):
        raise FixtureError('empty scene segment group')
    return groups


def place(start, end, offset, duration, after=None):
    latest = end - duration - 0.12
    at = start + offset
    if after is not None:
        at = max(at, after)
    at = min(at, latest)
    return round(snap_frame(max(start, at)), 6)


def build_plan(fixture, context, narration, did):
    segments = narration['segments']
    groups = split_segments(segments, 4)
    shots = ['wide', 'full', 'chest', 'face']
    project = context['project']
    scenes = []
    actions = []
    # Frame-align the plan boundaries first: the renderer quantises every
    # scene to whole 30 FPS frames, so sub-frame segment edges otherwise make
    # later scene starts drift by 1–2 frames in the rendered MP4.
    bounds = [(round(floor_frame(group[0]['start']), 6),
               round(ceil_frame(group[-1]['end']), 6)) for group in groups]
    for index, (group, shot) in enumerate(zip(groups, shots)):
        sid = f's{index + 1}'
        start, end = bounds[index]
        if index == 2:
            # The horizontal narration group is shorter than wave + the
            # camera's 0.25s opening. Borrow part of the following gap so the
            # concurrent pair can start at a clean +0.50s and finish inside
            # the scene; A's longer group needs no adjustment.
            needed = round(ceil_frame(start + 0.50 + max(D['wave'], D['shake']) + 0.12), 6)
            if end < needed:
                end = needed
            if index + 1 < len(bounds):
                end = min(end, round(floor_frame(bounds[index + 1][0] - FRAME), 6))
            if end < needed:
                raise FixtureError(f's3 needs {needed}s but only {end}s fits before s4')
            bounds[index] = (start, end)
        scene_actions = []

        def add(ident, who, action, at, duration, args=None):
            item = {'id': ident, 'at': round(snap_frame(at), 6), 'character': who,
                    'action': action, 'duration': duration}
            if args is not None:
                item['args'] = args
            scene_actions.append(item)
            actions.append(dict(item, sceneId=sid))
            return at

        if index == 0:
            a1 = add(f'{sid}_a1', 'a', 'lookAt',
                     place(start, end, 0.40, D['lookAt']),
                     D['lookAt'], [fixture['lookPointA'], {'hold': 1.2}])
            add(f'{sid}_a2', 'b', 'nod', place(start, end, 0.40, D['nod']), D['nod'])
            add(f'{sid}_a3', 'a', 'wave',
                place(start, end, 2.75, D['wave'], after=a1 + D['lookAt'] + 0.15), D['wave'])
        elif index == 1:
            # The camera-only opening turn consumes 0.25s. Place the bare
            # hand-over on its trailing edge and keep the partners within
            # unassisted reach; scene.py then auto-adds the partner's `take`
            # at the same moment. A concurrent lookAt here would put the two
            # turns in one `together` group and suppress that auto-pairing.
            add(f'{sid}_a1', 'a', 'handOver', round(snap_frame(start + 0.3), 6),
                D['handOver'], ['@b'])
        elif index == 2:
            # This scene is shorter than shake + nod on one character. Put the
            # two actions on different characters at the SAME absolute time so
            # the compiler emits one `together` turn; unequal starts would play
            # as sequential turns and drift by a whole action.
            pair_at = min(place(start, end, 0.50, D['wave']),
                          place(start, end, 0.50, D['shake']))
            add(f'{sid}_a1', 'b', 'wave', pair_at, D['wave'])
            add(f'{sid}_a2', 'a', 'shake', pair_at, D['shake'])
        else:
            a1 = add(f'{sid}_a1', 'a', 'wave', place(start, end, 0.50, D['wave']), D['wave'])
            add(f'{sid}_a2', 'b', 'nod', place(start, end, 0.50, D['nod']), D['nod'])
            add(f'{sid}_a3', 'a', 'lookAt',
                place(start, end, 3.00, D['lookAt'], after=a1 + D['wave'] + 0.15),
                D['lookAt'], [fixture['lookPointA'], {'hold': 1.2}])

        scenes.append({
            'id': sid, 'start': start, 'end': end,
            'background': fixture['background'], 'seed': 71 + index * 13,
            'characters': [
                {'instance': 'a', 'assetId': fixture['giver'],
                 'x': fixture['positions']['a'], 'height': fixture['height'],
                 'faces': 'b', 'holds': 'cup'},
                {'instance': 'b', 'assetId': fixture['receiver'],
                 'x': fixture['positions']['b'], 'height': fixture['height'],
                 'faces': 'a', 'holds': 'cup', 'holdsHidden': True},
            ],
            'dialogueSegments': [
                {'segmentId': item['id'], 'character': 'a' if number % 2 == 0 else 'b',
                 'talking': False}
                for number, item in enumerate(group)
            ],
            'actions': scene_actions,
            'expressions': [],
            'props': [],
            'cameraTracks': [{'at': start, 'shot': shot}],
            'transitions': [],
        })

    return {
        'schemaVersion': 'm4-director/1',
        'projectId': did,
        'name': f'{fixture["name"]} — Director Plan',
        'catalogHash': project['catalogHash'],
        'contextRevision': context['contextRevision'],
        'narrationRef': {
            'audioSha256': narration['audio']['sha256'],
            'duration': float(narration['duration']),
        },
        'totalDuration': float(narration['duration']),
        'orientation': studio_orientation(fixture),
        'resolution': dict(fixture['resolution']),
        'fps': 30,
        'captions': True,
        'casting': [
            {'instance': 'a', 'characterId': fixture['giver'], 'snapshotRef': 'live'},
            {'instance': 'b', 'characterId': fixture['receiver'], 'snapshotRef': 'live'},
        ],
        'camera': None,
        'globalStyle': None,
        'scenes': scenes,
        'qaFixture': {
            'fixture': fixture['label'],
            'authoredBy': 'tools/m5_2_qa_fixtures.py',
            'authoredByQA': True,
            'isUserPlan': False,
            'isChatGptWebPlan': False,
            'purpose': 'M5.2 production action scheduling and interaction verification',
            'visualReviewStatus': 'PENDING_USER',
            'userAcceptanceStatus': 'PENDING_USER',
        },
    }


def render_status(base, did):
    return request_json(base, f'/api/v2/director/project/{did}/render-status', timeout=60)


def compile_plan(base, did, plan, force=False):
    # The HTTP handler treats the body as the Director Plan itself and only
    # reads `force` as a control flag, so carry both in the same object.
    payload = json.loads(json.dumps(plan, ensure_ascii=False))
    if force:
        payload['force'] = True
    result = request_json(base, f'/api/v2/director/project/{did}/compile', payload, timeout=1200)
    check_shape = result if isinstance(result, dict) else {}
    if not check_shape.get('ok'):
        raise FixtureError('compile failed: ' + json.dumps(check_shape, ensure_ascii=False)[:1600])
    return result


def render_plan(base, did, force=False):
    accepted = request_json(base, f'/api/v2/director/project/{did}/render',
                            {'force': bool(force)}, timeout=120)
    job_id = str(accepted.get('job') or '')
    if not job_id:
        raise FixtureError('render did not return a job: ' + json.dumps(accepted, ensure_ascii=False))
    started = time.time()
    job = {}
    while time.time() - started < 2400:
        job = request_json(base, f'/api/v2/director/render/{job_id}', timeout=60)
        if job.get('status') in ('done', 'error', 'timeout', 'cancelled'):
            break
        time.sleep(2.0)
    if job.get('status') != 'done':
        raise FixtureError('render job failed: ' + json.dumps(job, ensure_ascii=False)[:1600])
    return accepted, job


def shot_expression(caption_safe, seek_time):
    return """(() => {
  const ids = Object.keys(window.__timelines || {});
  const id = ids[0];
  const tl = id && window.__timelines[id];
  if (!tl) return { error: 'timeline missing' };
  const shots = [];
  (function walk(node, offset, depth) {
    if (!node || depth > 6) return;
    if (node.data && node.data.type === 'character-shot') {
      const st = node.startTime();
      shots.push({ localStart: +(offset + st).toFixed(3),
                   localEnd: +(offset + st + node.duration()).toFixed(3),
                   duration: +node.duration().toFixed(3),
                   kind: node.data.kind, target: node.data.target,
                   subjects: (node.data.subjects || []).map((r) =>
                     (r.host && (r.host.id || r.host.dataset.name)) || r.publicId || '') });
    }
    if (node.getChildren) {
      const parentOffset = offset + (depth > 0 && node.startTime ? node.startTime() : 0);
      node.getChildren(false, false, true).forEach((child) => walk(child, parentOffset, depth + 1));
    }
  })(tl, 0, 0);
  shots.sort((a, b) => a.localStart - b.localStart);
  const scaleOf = (text) => {
    const m = /matrix\\(([^)]+)\\)/.exec(text || '');
    if (!m) return null;
    const p = m.group ? null : m[1].split(',').map((n) => parseFloat(n));
    return p && p.length >= 2 ? +Math.hypot(p[0], p[1]).toFixed(6) : null;
  };
  const samples = shots.map((shot, i) => {
    // Shots can overlap by a few frames.  Sampling at localEnd would measure
    // the NEXT shot, so probe just before the following shot takes over.
    const next = shots[i + 1];
    let at = shot.localEnd;
    if (next && next.localStart > shot.localStart + 0.02) {
      at = Math.min(at, next.localStart - 0.01);
    }
    at = Math.max(shot.localStart + 0.001, Math.min(at, tl.duration()));
    tl.seek(at, false);
    const wall = document.querySelector('#wall');
    const caption = document.querySelector('#caption');
    const wallTransform = wall ? getComputedStyle(wall).transform : null;
    const capTransform = caption ? getComputedStyle(caption).transform : null;
    return { at: +at.toFixed(3), shotKind: shot.kind,
             wallTransform, computedWallScale: scaleOf(wallTransform),
             targetScale: shot.target && shot.target.scale,
             captionTransform: capTransform };
  });
  const seek = %s;
  tl.seek(Math.max(0, Math.min(seek, tl.duration())), false);
  const caption = document.querySelector('#caption');
  const rect = caption ? caption.getBoundingClientRect() : null;
  const captionStyle = caption ? getComputedStyle(caption) : null;
  const timings = window.__sceneTimings || {};
  return {
    timelineId: id, timelineCount: ids.length, duration: +tl.duration().toFixed(3),
    shots, samples, seek: +seek.toFixed(3),
    actionSteps: timings.actionSteps || [],
    lines: timings.lines || [],
    voiceover: timings.voiceover || [],
    shotLog: (window.__set && window.__set.shotLog) || [],
    framing: window.__framing ? window.__framing() : [],
    caption: rect ? {
      exists: true, layoutIgnore: caption.hasAttribute('data-layout-ignore'),
      text: (caption.textContent || '').trim().slice(0, 200),
      rect: { left: +rect.left.toFixed(2), top: +rect.top.toFixed(2),
              right: +rect.right.toFixed(2), bottom: +rect.bottom.toFixed(2),
              width: +rect.width.toFixed(2), height: +rect.height.toFixed(2) },
      display: captionStyle.display, visibility: captionStyle.visibility,
      opacity: +captionStyle.opacity,
    } : { exists: false, layoutIgnore: false, text: '', rect: null },
    viewport: { width: window.innerWidth, height: window.innerHeight,
                scrollWidth: document.documentElement.scrollWidth,
                horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth + 2 },
    safe: %s
  };
})()""" % (json.dumps(seek_time), json.dumps(caption_safe))


def preview_scenes(base, did, fixture, plan, compile_result, outdir, report):
    probes = []
    planned_scenes = {str(item.get('id')): item for item in plan.get('scenes') or []}
    for scene in compile_result.get('scenes') or []:
        composition = str(scene.get('compositionId') or '')
        html_path = os.path.join(ROOT, 'v2', 'scenes', composition, 'index.html')
        if not os.path.isfile(html_path):
            raise FixtureError('compiled preview missing: ' + rel(html_path))
        html = open(html_path, encoding='utf-8', errors='replace').read()
        match = re.search(r'window\.__timelines\["([^"]+)"\]', html)
        check(report, f'previewTimelineId_{scene.get("id")}', bool(match), composition)
        timeline_id = match.group(1)
        lines = read_json(
            os.path.join(ROOT, 'v2', 'scenes', composition, 'timings.json'), {}) or {}
        voice = lines.get('lines') or lines.get('voiceover') or []
        cue = voice[len(voice) // 2] if voice else {}
        seek = (float(cue.get('start') or 0) + float(cue.get('end') or 0)) / 2 if cue else 1.0
        safe = ((scene.get('build') or {}).get('captionLayout') or {}).get('safeMargins') or {}
        steps = [
            {'eval': shot_expression(safe, seek)},
            {'screenshot': os.path.join(outdir, f'preview-{scene.get("id")}.png')},
        ]
        steps_path = os.path.join(outdir, f'steps-{scene.get("id")}.json')
        error_log = os.path.join(outdir, f'preview-{scene.get("id")}.errors.txt')
        network_log = os.path.join(outdir, f'preview-{scene.get("id")}.network.json')
        write_json(steps_path, steps)
        url = base + f'/v2/scenes/{composition}/index.html'
        done = run([
            sys.executable, os.path.join(TOOLS, 'chrome_run.py'), url,
            '--chrome', CHROME, '--wait-js', f'window.__timelines[{json.dumps(timeline_id)}]',
            '--timeout', '120', '--size',
            f'{fixture["resolution"]["width"]}x{fixture["resolution"]["height"]}',
            '--fail-on-error', '--offline', '--network-log', network_log,
            '--log', error_log, '--steps', steps_path,
        ], timeout=240)
        page_errors = []
        if os.path.isfile(error_log):
            page_errors = [line for line in open(error_log, encoding='utf-8', errors='replace').read().splitlines() if line]
        external = read_json(network_log, []) or []
        values = []
        if done.returncode == 0 and done.stdout.strip():
            try:
                values = json.loads(done.stdout.strip().splitlines()[-1])
            except (ValueError, IndexError):
                values = []
        data = values[0] if values else {}
        screenshot = os.path.join(outdir, f'preview-{scene.get("id")}.png')
        shot_kinds = [item.get('kind') for item in (data.get('shots') or [])]
        planned = planned_scenes.get(str(scene.get('id'))) or {}
        expected_shot = next((item.get('shot') for item in planned.get('cameraTracks') or []), None)
        sample_deltas = []
        for sample in data.get('samples') or []:
            target = sample.get('targetScale')
            actual = sample.get('computedWallScale')
            if isinstance(target, (int, float)) and isinstance(actual, (int, float)):
                sample_deltas.append(abs(float(target) - float(actual)))
        # Overlapping camera cuts are legitimate here: the later cut takes over
        # before the earlier tween can reach its target, so only the last active
        # shot can be measured at full scale.  Require every sample to match when
        # there is no overlap; otherwise require the active shot to match.
        overlapping_shots = any(
            float(b.get('localStart') or 0) < float(a.get('localEnd') or 0)
            for a, b in zip(data.get('shots') or [], (data.get('shots') or [])[1:]))
        scale_ok = bool(sample_deltas) and (
            all(delta <= 0.05 for delta in sample_deltas)
            or (overlapping_shots and sample_deltas[-1] <= 0.05))
        caption = data.get('caption') or {}
        rect = caption.get('rect') or {}
        safe_margin = data.get('safe') or safe
        width = float((data.get('viewport') or {}).get('width') or fixture['resolution']['width'])
        height = float((data.get('viewport') or {}).get('height') or fixture['resolution']['height'])
        within_safe = bool(rect) and all([
            float(rect.get('left') or -1) >= float(safe_margin.get('left') or 0) - 2,
            float(rect.get('right') or -1) <= width - float(safe_margin.get('right') or 0) + 2,
            float(rect.get('top') or -1) >= float(safe_margin.get('top') or 0) - 2,
            float(rect.get('bottom') or -1) <= height - float(safe_margin.get('bottom') or 0) + 2,
        ])
        checks = {
            'exit0': done.returncode == 0,
            'timelineLoaded': bool(data) and not data.get('error'),
            'firstShotMatchesPlan': bool(shot_kinds) and shot_kinds[0] == expected_shot,
            'mandatoryShotKind': expected_shot in shot_kinds,
            'shotScalesMatchTargets': scale_ok,
            'captionLayoutIgnore': bool(caption.get('layoutIgnore')),
            'captionInsideSafeArea': within_safe,
            'captionUnaffectedByCamera': len({item.get('captionTransform')
                                              for item in data.get('samples') or []}) == 1,
            'noHorizontalOverflow': (data.get('viewport') or {}).get('horizontalOverflow') is False,
            'screenshotSaved': os.path.isfile(screenshot) and os.path.getsize(screenshot) > 1000,
            'noPageErrors': not page_errors,
            'noExternalRequests': not external,
        }
        probes.append({
            'sceneId': scene.get('id'), 'compositionId': composition,
            'timelineId': data.get('timelineId') or timeline_id,
            'expectedShot': expected_shot, 'shotKinds': shot_kinds,
            'shots': data.get('shots') or [], 'samples': data.get('samples') or [],
            'overlappingShots': overlapping_shots, 'scaleDeltas': sample_deltas,
            'actionStepCount': len(data.get('actionSteps') or []),
            'shotLogEntries': len(data.get('shotLog') or []),
            'framingEntries': len(data.get('framing') or []),
            'caption': caption, 'safeMargins': safe_margin,
            'captionInsideSafeArea': within_safe,
            'viewport': data.get('viewport') or {}, 'seekSeconds': data.get('seek'),
            'checks': checks, 'pass': all(checks.values()),
            'pageErrors': page_errors, 'externalRequests': external,
            'screenshot': rel(screenshot) if os.path.isfile(screenshot) else None,
            'screenshotSha256': sha256_file(screenshot) if os.path.isfile(screenshot) else None,
            'stderrTail': done.stderr.strip()[-500:],
        })
        check(report, f'previewPass_{scene.get("id")}', all(checks.values()),
              {'failed': [name for name, ok in checks.items() if not ok],
               'shotKinds': shot_kinds, 'caption': caption.get('rect')})
    return probes


def compiled_interaction_evidence(fixture, plan, did, report):
    project_dir = os.path.join(ROOT, 'v2', 'data', 'director', 'projects', did)
    compile_result = read_json(os.path.join(project_dir, 'compile.json'), {}) or {}
    scene_plans = {item.get('id'): item for item in plan.get('scenes') or []}
    interactions = []
    for scene in compile_result.get('scenes') or []:
        sid = str(scene.get('id'))
        composition = str(scene.get('compositionId') or '')
        timings = read_json(os.path.join(ROOT, 'v2', 'scenes', composition, 'timings.json'), {}) or {}
        steps = [item for item in timings.get('actionSteps') or [] if isinstance(item, dict)]
        scene_data = read_json(os.path.join(ROOT, 'v2', 'scenes', composition + '.json'), {}) or {}
        chars = {item.get('name') or item.get('instance'): item
                 for item in scene_data.get('characters') or []}
        expected = scene_plans.get(sid, {})
        look_actions = [item for item in expected.get('actions') or [] if item.get('action') == 'lookAt']
        look_point_ok = bool(look_actions) and all(
            any(step.get('name') == 'lookAt' for step in steps) for _ in look_actions)
        script_text = json.dumps(scene_data.get('script') or [], ensure_ascii=False)
        html_path = os.path.join(ROOT, 'v2', 'scenes', composition, 'index.html')
        runtime_code = open(html_path, encoding='utf-8', errors='replace').read() \
            if os.path.isfile(html_path) else ''
        hand = [item for item in steps if item.get('name') == 'handOver']
        take = [item for item in steps if item.get('name') == 'take']
        paired = any(abs(float(h.get('start') or 0) - float(t.get('start') or 0)) <= FRAME
                     for h in hand for t in take)
        # scene.py adds the partner's `take` while generating the runtime
        # conversation, not in the authored Scene JSON.  Verify the compiled
        # runtime code, and require the measured step starts to agree.
        together = ('"handOver"' in runtime_code and '"take"' in runtime_code
                    and 'together:' in runtime_code)
        props_ok = (
            bool(chars.get('a', {}).get('holds') == 'cup')
            and bool(chars.get('b', {}).get('holds') == 'cup')
            and bool(chars.get('b', {}).get('holdsHidden')) is True
            and chars.get('a', {}).get('faces') == 'b'
            and chars.get('b', {}).get('faces') == 'a'
        )
        interactions.append({
            'sceneId': sid, 'compositionId': composition,
            'lookAtTargetPoint': bool(look_actions) and bool(look_actions[0].get('args'))
            and isinstance(look_actions[0]['args'][0], dict),
            'lookAtCompiled': look_point_ok,
            'handOverSteps': len(hand), 'takeSteps': len(take),
            'handOverTakeSameStart': paired,
            'partnerTogetherInSceneScript': together,
            'runtimeCodePath': rel(html_path) if os.path.isfile(html_path) else None,
            'holdsCup': props_ok,
            'stepNames': [item.get('name') for item in steps],
        })
    hand_scene = next((item for item in interactions if item['sceneId'] == 's2'), {})
    check(report, 'propCupPartnerAndHiddenHold', bool(hand_scene.get('holdsCup')), hand_scene)
    check(report, 'trueHandOverTakeInteraction',
          bool(hand_scene.get('handOverTakeSameStart')) and bool(hand_scene.get('partnerTogetherInSceneScript')),
          hand_scene)
    check(report, 'lookAtTargetPointCompiled',
          any(item.get('lookAtTargetPoint') and item.get('lookAtCompiled') for item in interactions),
          [{'sceneId': item['sceneId'], 'lookAtTargetPoint': item['lookAtTargetPoint'],
            'lookAtCompiled': item['lookAtCompiled']} for item in interactions])
    return interactions


def probe_frames(base, fixture, outdir, mp4_path, compile_result, report):
    frames = []
    width = 180 if fixture['orientation'] == 'vertical' else 320
    height = 320 if fixture['orientation'] == 'vertical' else 180
    for index, scene in enumerate(compile_result.get('scenes') or [], start=1):
        mid = (float(scene.get('start') or 0) + float(scene.get('end') or 0)) / 2.0
        thumb = os.path.join(outdir, f'frame_{index:02d}.png')
        done = run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{mid:.3f}',
                    '-i', mp4_path, '-frames:v', '1',
                    '-vf', f'scale={width}:{height}:flags=lanczos', thumb], timeout=180)
        frames.append({
            'index': index, 'sceneId': scene.get('id'), 'timeSeconds': round(mid, 3),
            'image': rel(thumb) if os.path.isfile(thumb) else None,
            'sha256': sha256_file(thumb) if os.path.isfile(thumb) else None,
            'pass': done.returncode == 0 and os.path.isfile(thumb),
        })
    check(report, 'contactSheetFrames', bool(frames) and all(item['pass'] for item in frames), frames)
    pattern = os.path.join(outdir, 'frame_%02d.png')
    sheet = os.path.join(outdir, 'contact-sheet.png')
    done = run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '1', '-i', pattern,
                '-vf', 'tile=2x2:padding=8:margin=8:color=0x0d1a22',
                '-frames:v', '1', sheet], timeout=180)
    check(report, 'contactSheetCreated',
          done.returncode == 0 and os.path.isfile(sheet) and os.path.getsize(sheet) > 1000,
          done.stderr.strip()[:300])
    return {'frames': frames, 'path': rel(sheet), 'sha256': sha256_file(sheet),
            'bytes': os.path.getsize(sheet)}


def mp4_verification(base, did, fixture, outdir, render_status, render_report, report):
    output_rel = str(render_status.get('output') or render_report.get('output') or '')
    check(report, 'renderOutputDeclared', bool(output_rel), output_rel)
    raw = request_bytes(base, '/' + output_rel.lstrip('/'), timeout=600)
    downloaded = os.path.join(outdir, 'fixture-' + fixture['label'] + '.mp4')
    write_bytes(downloaded, raw)
    verify = render_report.get('verify') or {}
    status_sha = str(render_status.get('sha256') or '')
    downloaded_sha = sha256_bytes(raw)
    check(report, 'mp4BytesMatchRenderStatus',
          len(raw) == int(render_status.get('bytes') or -1) == int(render_report.get('outputBytes') or -1),
          {'downloaded': len(raw), 'status': render_status.get('bytes'),
           'report': render_report.get('outputBytes')})
    check(report, 'mp4ShaMatchesRenderEvidence',
          downloaded_sha == status_sha == str(verify.get('sha256') or '') ==
          str(render_report.get('outputSha256') or ''),
          {'downloaded': downloaded_sha, 'status': status_sha, 'verify': verify.get('sha256')})

    probe = run(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', downloaded])
    info = json.loads(probe.stdout) if probe.returncode == 0 else {}
    streams = info.get('streams') or []
    video = next((item for item in streams if item.get('codec_type') == 'video'), {})
    audio = next((item for item in streams if item.get('codec_type') == 'audio'), {})
    duration = float((info.get('format') or {}).get('duration') or 0)
    fps_text = str(video.get('avg_frame_rate') or video.get('r_frame_rate') or '')
    fps = 0.0
    if '/' in fps_text:
        top, bottom = fps_text.split('/', 1)
        try:
            fps = float(top) / float(bottom)
        except (ValueError, ZeroDivisionError):
            fps = 0.0
    else:
        try:
            fps = float(fps_text)
        except ValueError:
            fps = 0.0
    check(report, 'videoCodecH264', str(video.get('codec_name') or '').lower() == 'h264', video.get('codec_name'))
    check(report, 'audioCodecAac', str(audio.get('codec_name') or '').lower() == 'aac', audio.get('codec_name'))
    check(report, 'resolutionMatchesFixture',
          (video.get('width'), video.get('height')) ==
          (fixture['resolution']['width'], fixture['resolution']['height']),
          {'actual': [video.get('width'), video.get('height')],
           'expected': fixture['resolution']})
    check(report, 'fps30', abs(fps - 30.0) < 0.05, fps_text)
    check(report, 'duration20To30s', 20.0 <= duration <= 30.0, duration)

    count = run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
                 '-show_entries', 'stream=nb_read_frames', '-of', 'json', downloaded], timeout=300)
    counted = 0
    if count.returncode == 0:
        try:
            counted = int((json.loads(count.stdout).get('streams') or [{}])[0].get('nb_read_frames') or 0)
        except (ValueError, IndexError, TypeError):
            counted = 0
    expected_frames = int((verify.get('videoFrames') or render_report.get('timeline', {}).get('videoFrames') or 0))
    check(report, 'frameCountMatchesTimeline', counted == expected_frames and counted > 0,
          {'counted': counted, 'expected': expected_frames})

    decode = run(['ffmpeg', '-v', 'error', '-i', downloaded, '-f', 'null', '-'], timeout=900)
    check(report, 'fullDecodeClean', decode.returncode == 0 and not decode.stderr.strip(),
          decode.stderr.strip()[:500])
    black = run(['ffmpeg', '-hide_banner', '-nostats', '-i', downloaded,
                 '-vf', 'blackdetect=d=0.08:pix_th=0.10', '-an', '-f', 'null', '-'], timeout=900)
    black_intervals = []
    for match in re.finditer(r'black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)', black.stderr):
        black_intervals.append({'start': float(match.group(1)), 'end': float(match.group(2)),
                                'duration': float(match.group(3))})
    long_black = [item for item in black_intervals if item['duration'] >= 0.5]
    check(report, 'noBlackLongerThanHalfSecond', not long_black, long_black)
    silence = run(['ffmpeg', '-hide_banner', '-nostats', '-i', downloaded,
                   '-af', 'silencedetect=noise=-45dB:d=2.0', '-f', 'null', '-'], timeout=900)
    gaps, pending = [], None
    for line in silence.stderr.splitlines():
        start = re.search(r'silence_start:\s*([0-9.]+)', line)
        end = re.search(r'silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)', line)
        if start:
            pending = float(start.group(1))
        elif end and pending is not None:
            gaps.append({'start': pending, 'end': float(end.group(1)), 'duration': float(end.group(2))})
            pending = None
    if pending is not None:
        gaps.append({'start': pending, 'end': None, 'duration': None})
    check(report, 'noSilenceLongerThanTwoSeconds', not gaps, gaps)
    timeline = render_report.get('timeline') or {}
    check(report, 'renderTimelinePass',
          timeline.get('status') == 'PASS' and bool(timeline.get('scenes'))
          and all(item.get('pass') for item in timeline.get('scenes') or []),
          {'status': timeline.get('status'), 'frames': timeline.get('videoFrames')})
    return {
        'output': output_rel, 'downloaded': rel(downloaded), 'bytes': len(raw),
        'sha256': downloaded_sha, 'renderStatusSha256': status_sha,
        'verify': verify, 'probe': {'format': info.get('format'), 'video': video, 'audio': audio},
        'durationSeconds': duration, 'fps': fps, 'frameCount': counted,
        'blackIntervals': black_intervals, 'silenceGaps': gaps,
        'timeline': timeline,
    }


def run_fixture(base, label, run_id=None, run_dir=None):
    fixture = FIXTURES[label]
    outdir = os.path.join(run_dir, label) if run_dir else os.path.join(EVIDENCE_ROOT, label)
    os.makedirs(outdir, exist_ok=True)
    try:
        revision = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True,
                                  text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        revision = 'UNKNOWN'
    report = {
        'schemaVersion': 'm5-2-qa-fixture/1',
        'fixture': label,
        'name': fixture['name'],
        'runId': run_id,
        'startedAt': utc(),
        'sourceRevision': revision,
        'scope': 'm5.2 integrated fixture, technical checks only; visual/user review stays PENDING_USER',
        'generatedAt': utc(),
        'baseUrl': base,
        'artifacts': [],
        'timeoutRecords': [],
        'authoredBy': 'tools/m5_2_qa_fixtures.py',
        'isUserPlan': False,
        'isChatGptWebPlan': False,
        'script': fixture['script'],
        'scriptSha256': sha256_bytes(fixture['script'].encode('utf-8')),
        'orientation': fixture['orientation'],
        'resolution': fixture['resolution'],
        'checks': [],
        'statuses': {
            'VALIDATION_STATUS': 'PENDING',
            'COMPILE_STATUS': 'PENDING',
            'PREVIEW_STATUS': 'PENDING',
            'RENDER_STATUS': 'PENDING',
            'ACTION_TIMING_STATUS': 'PENDING',
            'INTERACTION_STATUS': 'PENDING',
            'CAMERA_CONTROL_STATUS': 'PENDING',
            'SUBTITLE_SAFETY_STATUS': 'PENDING',
            'AUDIO_SYNC_STATUS': 'PENDING',
            'CACHE_STATUS': 'PENDING',
            'TECHNICAL_STATUS': 'PENDING',
            'VISUAL_REVIEW_STATUS': 'PENDING_USER',
            'USER_ACCEPTANCE_STATUS': 'PENDING_USER',
        },
    }
    try:
        health = request_json(base, '/api/v2/health', timeout=30)
        check(report, 'serverHealthy', health.get('status') == 'ok', health)

        created = request_json(base, '/v2/api/projects',
                               {'name': fixture['name'], 'script': fixture['script']}, timeout=120)
        pid = str((created.get('project') or {}).get('id') or '')
        check(report, 'projectCreated', bool(pid), pid)
        # The Studio settings contract uses `landscape`; fixture B is described
        # as `horizontal` so the report states framing plainly.
        settings_orientation = studio_orientation(fixture)
        settings = request_json(base, f'/v2/api/projects/{pid}/settings',
                                {'orientation': settings_orientation,
                                 'resolution': fixture['resolution'], 'fps': 30}, timeout=120)['project']
        check(report, 'settingsApplied',
              settings.get('orientation') == settings_orientation
              and settings.get('resolution') == fixture['resolution']
              and settings.get('fps') == 30,
              {'settings': settings, 'expectedOrientation': settings_orientation})
        report['project'] = {'id': pid, 'name': fixture['name'], 'settings': settings}

        narration, wav, mp3, srt, manifest = make_voice(base, fixture, report)
        attached = request_json(base, f'/v2/api/projects/{pid}/narration', {
            'narration': narration, 'audioWav': data_url(wav, 'audio/wav'),
            'audioMp3': data_url(mp3, 'audio/mpeg'), 'srtText': srt,
            'sourceTaskId': narration['taskId'],
        }, timeout=600)
        check(report, 'narrationAttached', attached.get('status') == 'ok',
              (attached.get('result') or {}).get('files'))
        write_bytes(os.path.join(outdir, 'voice.mp3'), mp3)
        write_bytes(os.path.join(outdir, 'voice.wav'), wav)
        write_bytes(os.path.join(outdir, 'voice.srt'), srt.encode('utf-8'))
        write_bytes(os.path.join(outdir, 'tts-manifest.json'), manifest)

        handoff = request_json(base, f'/v2/api/projects/{pid}/handoff', {}, timeout=300)
        did = str((handoff.get('result') or {}).get('id') or '')
        check(report, 'directorHandoff', bool(did) and did.startswith('m5_'), did)
        report['director'] = {
            'id': did, 'revision': (handoff.get('result') or {}).get('revision'),
            'fingerprint': (handoff.get('result') or {}).get('fingerprint'),
        }
        state_before_plan = render_status(base, did)
        check(report, 'stateMissingBeforePlan', state_before_plan.get('status') == 'missing',
              state_before_plan)

        context_export = request_json(base, f'/v2/api/projects/{pid}/context', {}, timeout=300)
        context_result = context_export.get('result') or {}
        context = context_result.get('context') or {}
        instructions = str(context_result.get('instructions') or '')
        check(report, 'contextExported', bool(context) and bool(instructions),
              {'contextRevision': context.get('contextRevision'),
               'contextFile': context_result.get('contextFile')})
        write_json(os.path.join(outdir, 'context.json'), context)
        write_bytes(os.path.join(outdir, 'instructions.md'), instructions.encode('utf-8'))
        check(report, 'contextQualificationHonest',
              context.get('contextVersion') == 'm4-context/1'
              and (context.get('actionQualification') or {}).get('counts', {}).get('visualApproved', 0) == 0,
              {'contextVersion': context.get('contextVersion'),
               'counts': (context.get('actionQualification') or {}).get('counts')})

        record = request_json(base, f'/v2/api/projects/{pid}/narration', timeout=120)
        narration_record = record.get('narration') or {}
        plan = build_plan(fixture, context, narration_record, did)
        write_json(os.path.join(outdir, 'plan.json'), plan)
        report['plan'] = {
            'path': rel(os.path.join(outdir, 'plan.json')),
            'sceneCount': len(plan['scenes']),
            'actionCount': sum(len(item['actions']) for item in plan['scenes']),
            'cameraTracks': [item['cameraTracks'][0]['shot'] for item in plan['scenes']],
        }
        verdict = request_json(base, f'/api/v2/director/project/{did}/validate', plan, timeout=300)
        write_json(os.path.join(outdir, 'validation.json'), verdict)
        check(report, 'validationPass', verdict.get('ok') is True and not verdict.get('errors'),
              {'ok': verdict.get('ok'), 'errors': verdict.get('errors'),
               'warnings': len(verdict.get('warnings') or [])})
        state_after_plan = render_status(base, did)
        check(report, 'stateStaleCompileAfterPlan', state_after_plan.get('status') == 'stale-compile',
              state_after_plan)

        compiled = compile_plan(base, did, plan, force=False)
        write_json(os.path.join(outdir, 'compile.json'), compiled)
        check(report, 'compilePass', compiled.get('ok') is True,
              {'version': compiled.get('compileVersion'), 'scenes': len(compiled.get('scenes') or [])})
        check(report, 'compileVersionExpected', compiled.get('compileVersion') == COMPILE_VERSION,
              compiled.get('compileVersion'))
        check(report, 'audioSyncPass', (compiled.get('sync') or {}).get('status') == 'PASS',
              (compiled.get('sync') or {}).get('status'))
        report['statuses']['VALIDATION_STATUS'] = 'PASS'
        report['statuses']['COMPILE_STATUS'] = 'PASS'
        report['statuses']['AUDIO_SYNC_STATUS'] = 'PASS'
        state_after_compile = render_status(base, did)
        check(report, 'stateStaleRenderAfterCompile',
              state_after_compile.get('status') == 'stale-render', state_after_compile)

        cached = compile_plan(base, did, plan, force=False)
        check(report, 'cachedCompileReused', bool(cached.get('cached')),
              {'cached': cached.get('cached'), 'version': cached.get('compileVersion')})
        state_after_cached = render_status(base, did)
        check(report, 'stateStillStaleRenderAfterCachedCompile',
              state_after_cached.get('status') == 'stale-render', state_after_cached)
        report['statuses']['CACHE_STATUS'] = 'PASS'

        accepted_first, job_first = render_plan(base, did, force=False)
        state_after_render = render_status(base, did)
        check(report, 'stateCurrentAfterRender', state_after_render.get('status') == 'current',
              state_after_render)
        report['renderStates'] = {
            'beforePlan': state_before_plan.get('status'),
            'afterPlan': state_after_plan.get('status'),
            'afterCompile': state_after_compile.get('status'),
            'afterCachedCompile': state_after_cached.get('status'),
            'afterRender': state_after_render.get('status'),
        }
        report['firstRender'] = {'job': job_first.get('id'), 'status': job_first.get('status'),
                                 'output': job_first.get('output')}
        state_after_cached_render_compile = compile_plan(base, did, plan, force=False)
        check(report, 'cachedCompileAfterRenderKeepsCurrent',
              bool(state_after_cached_render_compile.get('cached'))
              and render_status(base, did).get('status') == 'current',
              {'cached': state_after_cached_render_compile.get('cached')})

        forced = compile_plan(base, did, plan, force=True)
        write_json(os.path.join(outdir, 'compile-forced.json'), forced)
        check(report, 'forcedCompileRebuilt', not forced.get('cached') and forced.get('ok') is True,
              {'cached': forced.get('cached'), 'version': forced.get('compileVersion')})
        check(report, 'forcedCompileVersionExpected',
              forced.get('compileVersion') == COMPILE_VERSION, forced.get('compileVersion'))
        state_after_forced = render_status(base, did)
        check(report, 'forcedCompileInvalidatesRender', state_after_forced.get('status') != 'current',
              state_after_forced)
        report['renderStates']['afterForcedCompile'] = state_after_forced.get('status')

        timing_report = timing.analyze(did, os.path.join(outdir, 'action-timings.json'))
        check(report, 'actionTimingPass', timing_report['summary']['status'] == 'PASS',
              timing_report['summary'])
        check(report, 'actionTimingWithinOneFrame',
              timing_report['summary']['withinOneFrame'] == timing_report['summary']['plannedActions'],
              timing_report['summary'])
        check(report, 'concurrencyPass',
              timing_report['summary']['concurrentGroups'] > 0
              and timing_report['summary']['concurrentGroupsPass'] == timing_report['summary']['concurrentGroups'],
              timing_report['concurrency'])
        check(report, 'noActionOverlapConflicts', timing_report['summary']['overlapConflicts'] == 0,
              timing_report['overlaps'])
        report['statuses']['ACTION_TIMING_STATUS'] = 'PASS'
        report['actionTiming'] = timing_report['summary']

        interactions = compiled_interaction_evidence(fixture, plan, did, report)
        report['interactions'] = interactions
        report['statuses']['INTERACTION_STATUS'] = 'PASS'

        previews = preview_scenes(base, did, fixture, plan, forced, outdir, report)
        all_kinds = sorted({kind for item in previews for kind in item['shotKinds'] if kind})
        check(report, 'cameraWideFullChestFace',
              all(shot in all_kinds for shot in ['wide', 'full', 'chest', 'face']),
              {'observed': all_kinds})
        check(report, 'subtitleSafeArea',
              all(item['checks']['captionInsideSafeArea'] for item in previews),
              [{'sceneId': item['sceneId'], 'rect': item['caption'].get('rect')} for item in previews])
        report['previews'] = previews
        report['cameraKinds'] = all_kinds
        report['statuses']['PREVIEW_STATUS'] = 'PASS'
        report['statuses']['CAMERA_CONTROL_STATUS'] = 'PASS'
        report['statuses']['SUBTITLE_SAFETY_STATUS'] = 'PASS'

        accepted, job = render_plan(base, did, force=True)
        final_status = render_status(base, did)
        check(report, 'finalRenderCurrent', final_status.get('status') == 'current', final_status)
        check(report, 'finalRenderJobDone', job.get('status') == 'done', job.get('status'))
        report['render'] = {'job': job.get('id'), 'status': job.get('status'),
                            'state': final_status.get('status'),
                            'output': final_status.get('output')}
        report['renderStates']['afterForcedRender'] = final_status.get('status')
        report['statuses']['RENDER_STATUS'] = 'PASS'

        render_report = read_json(os.path.join(ROOT, 'v2', 'data', 'director', 'projects', did, 'render.json'), {}) or {}
        video = mp4_verification(base, did, fixture, outdir, final_status, render_report, report)
        report['video'] = video
        sheet = probe_frames(base, fixture, outdir, video['downloaded'], forced, report)
        report['contactSheet'] = sheet
        report['statuses']['TECHNICAL_STATUS'] = 'PASS'
        report['status'] = 'PASS'
    except Exception as error:
        report['status'] = 'FAIL'
        report['error'] = f'{type(error).__name__}: {error}'
        if isinstance(error, (subprocess.TimeoutExpired, TimeoutError, urllib.error.URLError, socket.timeout)):
            report['timeoutRecords'].append({
                'type': 'TIMEOUT' if isinstance(error, subprocess.TimeoutExpired) else 'NETWORK_ERROR',
                'detail': str(error)[:500], 'at': utc(),
            })
        for key in list(report['statuses']):
            if report['statuses'][key] == 'PENDING':
                report['statuses'][key] = 'NOT_RUN'
    finally:
        report['finishedAt'] = utc()
        report['artifacts'] = artifact_manifest(outdir)
        write_json(os.path.join(outdir, 'report.json'), report)
    return report


def artifact_manifest(outdir):
    """Path + hash inventory for one run; never mutates the artifacts."""
    rows = []
    for name in sorted(os.listdir(outdir)):
        path = os.path.join(outdir, name)
        if not os.path.isfile(path):
            continue
        digest = hashlib.sha256()
        size = 0
        with open(path, 'rb') as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b''):
                digest.update(chunk)
                size += len(chunk)
        rows.append({'path': os.path.join(os.path.relpath(outdir, ROOT), name).replace('\\', '/'),
                     'bytes': size, 'sha256': digest.hexdigest()})
    return rows


def publish_aggregate(run_dir, aggregate):
    """Keep the last SUCCESSFUL aggregate; expose the latest attempt separately.

    A failed attempt must not erase earlier PASS evidence, and a stale PASS must
    not hide the current failure: latest-attempt always reflects this run.
    """
    write_json(LATEST_ATTEMPT, aggregate)
    write_json(os.path.join(run_dir, 'aggregate.json'), aggregate)
    if aggregate.get('status') == 'PASS':
        write_json(AGGREGATE, aggregate)
        return AGGREGATE
    return LATEST_ATTEMPT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='http://127.0.0.1:8320')
    parser.add_argument('--only', choices=['A', 'B'], help='run only one fixture')
    parser.add_argument('--run-id', default=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'),
                        help='unique run directory under evidence/qa-runs; never overwrites older runs')
    args = parser.parse_args()
    os.makedirs(EVIDENCE_ROOT, exist_ok=True)
    run_dir = os.path.join(RUNS_ROOT, args.run_id)
    os.makedirs(run_dir, exist_ok=True)
    run_started = utc()
    labels = [args.only] if args.only else ['A', 'B']
    reports = []
    for label in labels:
        print(f'=== M5.2 QA fixture {label} (run {args.run_id}) ===', flush=True)
        report = run_fixture(args.base, label, run_id=args.run_id, run_dir=run_dir)
        reports.append(report)
        print(json.dumps({'fixture': label, 'status': report.get('status'),
                          'error': report.get('error'),
                          'failedChecks': [item['name'] for item in report['checks'] if not item['pass']],
                          'report': rel(os.path.join(run_dir, label, 'report.json'))},
                         ensure_ascii=False, indent=2), flush=True)
    aggregate = {
        'schemaVersion': 'm5-2-qa-fixtures/1',
        'generatedAt': utc(),
        'baseUrl': args.base.rstrip('/'),
        'purpose': 'Two real QA-authored Director fixtures, not user plans and not ChatGPT Web plans',
        'status': 'PASS' if all(item.get('status') == 'PASS' for item in reports) else 'FAIL',
        'fixtures': reports,
        'statuses': {
            'TECHNICAL_STATUS': 'PASS' if all(item.get('status') == 'PASS' for item in reports) else 'FAIL',
            'VISUAL_REVIEW_STATUS': 'PENDING_USER',
            'USER_ACCEPTANCE_STATUS': 'PENDING_USER',
        },
    }
    published = publish_aggregate(run_dir, aggregate)
    metadata = {
        'schemaVersion': 'm5-2-qa-run/1',
        'runId': args.run_id,
        'startedAt': run_started,
        'finishedAt': utc(),
        'sourceRevision': reports[0].get('sourceRevision') if reports else 'UNKNOWN',
        'scope': 'fixtures ' + ','.join(labels) + '; technical only, visual/user PENDING_USER',
        'baseUrl': args.base.rstrip('/'),
        'result': aggregate['status'],
        'failureReason': [item.get('error') for item in reports if item.get('error')],
        'timeoutRecords': [record for item in reports for record in item.get('timeoutRecords', [])],
        'latestAttempt': rel(LATEST_ATTEMPT),
        'lastSuccessfulAggregate': rel(AGGREGATE),
        'published': rel(published),
        'artifacts': [row for item in reports for row in item.get('artifacts', [])],
    }
    write_json(os.path.join(run_dir, 'run.json'), metadata)
    print(json.dumps({'status': aggregate['status'], 'runId': args.run_id,
                      'published': rel(published), 'evidence': rel(os.path.join(run_dir, 'run.json'))},
                     ensure_ascii=False, indent=2), flush=True)
    return 0 if aggregate['status'] == 'PASS' else 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise
    except Exception as error:
        print('M5.2 QA fixtures failed: ' + str(error), file=sys.stderr)
        raise

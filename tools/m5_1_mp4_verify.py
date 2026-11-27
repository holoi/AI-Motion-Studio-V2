#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify the real M5.1 render artifact and build a contact sheet.

    python tools/m5_1_mp4_verify.py --outdir docs/qa/m5-1-compile-hotfix

Runs ffprobe, blackdetect, silencedetect and extracts one frame at the midpoint
of every compiled scene into a labelled-by-order contact sheet.  Nothing here
promotes visual acceptance — the sheet is evidence for the user's review.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAME = 1.0 / 30.0


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def run(command, timeout=600):
    return subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True, timeout=timeout)


def sha256(path):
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


def check(checks, name, ok, detail):
    checks.append({'name': name, 'status': 'PASS' if ok else 'FAIL', 'detail': detail})
    return bool(ok)


def frame_rate(value):
    try:
        numerator, denominator = str(value).split('/', 1)
        return float(numerator) / float(denominator)
    except (ValueError, ZeroDivisionError):
        try:
            return float(value)
        except ValueError:
            return 0.0


def parse_blackdetect(stderr):
    intervals = []
    for match in re.finditer(r'black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)', stderr):
        intervals.append({'start': float(match.group(1)), 'end': float(match.group(2)),
                          'duration': float(match.group(3))})
    return intervals


def parse_silencedetect(stderr):
    gaps, pending = [], None
    for line in stderr.splitlines():
        start = re.search(r'silence_start:\s*([0-9.]+)', line)
        end = re.search(r'silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)', line)
        if start:
            pending = float(start.group(1))
        elif end and pending is not None:
            gaps.append({'start': pending, 'end': float(end.group(1)),
                         'duration': float(end.group(2))})
            pending = None
    if pending is not None:
        gaps.append({'start': pending, 'end': None, 'duration': None})
    return gaps


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--outdir', default=os.path.join('docs', 'qa', 'm5-1-compile-hotfix'))
    parser.add_argument('--mp4', default='v2/output/m5_p877be90ae19-director.mp4')
    parser.add_argument('--expected-duration', type=float, default=45.980)
    parser.add_argument('--duration-tolerance', type=float, default=0.20)
    args = parser.parse_args()
    out = os.path.join(ROOT, args.outdir)
    os.makedirs(out, exist_ok=True)
    mp4 = os.path.join(ROOT, args.mp4)
    if not os.path.isfile(mp4):
        raise SystemExit('MP4 not found: ' + mp4)

    checks = []
    project = os.path.join(ROOT, 'v2', 'data', 'director', 'projects', 'm5_p877be90ae19')
    compile_report = read_json(os.path.join(project, 'compile.json'), {}) or {}
    sync_report = read_json(os.path.join(project, 'sync.json'), {}) or {}
    render_report = read_json(os.path.join(project, 'render.json'), {}) or {}
    narration = read_json(os.path.join(project, 'narration.json'), {}) or {}

    probe = run(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', mp4])
    if probe.returncode != 0:
        raise SystemExit('ffprobe failed: ' + probe.stderr.strip()[:500])
    info = json.loads(probe.stdout)
    streams = info.get('streams') or []
    video = next((item for item in streams if item.get('codec_type') == 'video'), {})
    audio = next((item for item in streams if item.get('codec_type') == 'audio'), {})
    duration = float(info.get('format', {}).get('duration') or video.get('duration') or 0)
    fps = frame_rate(video.get('avg_frame_rate') or video.get('r_frame_rate'))

    check(checks, 'videoCodecH264', str(video.get('codec_name', '')).lower() == 'h264',
          video.get('codec_name'))
    check(checks, 'audioCodecAac', str(audio.get('codec_name', '')).lower() == 'aac',
          audio.get('codec_name'))
    check(checks, 'resolution1080x1920', (video.get('width'), video.get('height')) == (1080, 1920),
          f"{video.get('width')}x{video.get('height')}")
    check(checks, 'fps30', abs(fps - 30.0) < 0.05, video.get('avg_frame_rate') or video.get('r_frame_rate'))
    check(checks, 'durationMatchesNarration', abs(duration - args.expected_duration) <= args.duration_tolerance,
          {'actual': round(duration, 6), 'expected': args.expected_duration,
           'tolerance': args.duration_tolerance})
    check(checks, 'audioStreamPresent', bool(audio), {'channels': audio.get('channels'),
                                                      'sampleRate': audio.get('sample_rate'),
                                                      'duration': audio.get('duration')})

    scenes = compile_report.get('scenes') or []
    timeline = render_report.get('timeline') or {}
    timeline_scenes = timeline.get('scenes') or []
    check(checks, 'eightCompiledScenes', len(scenes) == 8,
          [scene.get('id') for scene in scenes])
    check(checks, 'eightRenderedScenesOnTimeline', len(timeline_scenes) == 8,
          [item.get('id') for item in timeline_scenes])
    check(checks, 'renderTimelineFrameAccurate',
          bool(timeline_scenes) and all(item.get('pass') for item in timeline_scenes),
          {'status': timeline.get('status'), 'videoFrames': timeline.get('videoFrames'),
           'videoDuration': timeline.get('videoDuration'),
           'maxDelta': max((abs(float(item.get('delta') or 0)) for item in timeline_scenes), default=None)})
    check(checks, 'renderVersionCurrent', render_report.get('renderVersion') == 'm4-render/2',
          render_report.get('renderVersion'))
    check(checks, 'audioSyncPass', sync_report.get('status') == 'PASS',
          {'status': sync_report.get('status'), 'problems': sync_report.get('problems') or [],
           'badSegments': [row.get('segmentId') for row in (sync_report.get('segments') or [])
                           if not row.get('pass')]})

    black = run(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4,
                 '-vf', 'blackdetect=d=0.08:pix_th=0.10', '-an', '-f', 'null', '-'], timeout=900)
    black_intervals = parse_blackdetect(black.stderr)
    long_black = [item for item in black_intervals if item['duration'] >= 0.5]
    check(checks, 'noUnintendedBlackFrames', not long_black,
          {'intervals': black_intervals, 'longIntervals': long_black})

    silence = run(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4,
                   '-af', 'silencedetect=noise=-45dB:d=2.0', '-f', 'null', '-'], timeout=900)
    silence_gaps = parse_silencedetect(silence.stderr)
    check(checks, 'noLostAudioLongerThan2s', not silence_gaps, {'gaps': silence_gaps})

    captions = []
    for scene in scenes:
        composition = os.path.join(ROOT, 'v2', 'scenes', str(scene.get('compositionId')))
        index = os.path.join(composition, 'index.html')
        caption_element = False
        if os.path.isfile(index):
            with open(index, encoding='utf-8', errors='replace') as handle:
                caption_element = '#caption' in handle.read()
        captions.append({'scene': scene.get('id'), 'indexExists': os.path.isfile(index),
                         'captionElement': caption_element})
    srt_candidates = [os.path.join(project, 'audio', 'final.srt'),
                      os.path.join(project, 'final.srt'),
                      os.path.join(ROOT, 'v2', 'data', 'narration', 'm5_p877be90ae19.srt')]
    srt = next((path for path in srt_candidates if os.path.isfile(path)), None)
    srt_cues = 0
    if srt:
        text = open(srt, encoding='utf-8', errors='replace').read()
        srt_cues = len(re.findall(r'(?m)^\d+\s*$', text))
    check(checks, 'compiledCaptionsPresent',
          len(captions) == 8 and all(item['captionElement'] for item in captions), captions)
    check(checks, 'subtitleCuesPresent', srt_cues >= 10, {'file': srt, 'cueCount': srt_cues})

    # One frame per compiled scene midpoint, in scene order.  The JSON records
    # the order and timestamp because the contact sheet itself has no labels.
    frames = []
    thumbs = []
    for index, scene in enumerate(scenes, start=1):
        start, end = float(scene.get('start') or 0), float(scene.get('end') or 0)
        time_at = start + (end - start) / 2.0
        thumb = os.path.join(out, f'thumb_{index:02d}.png')
        extracted = run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{time_at:.3f}',
                         '-i', mp4, '-frames:v', '1', '-vf', 'scale=180:320:flags=lanczos', thumb])
        if extracted.returncode != 0 or not os.path.isfile(thumb):
            check(checks, 'contactSheetFrame' + str(index), False, extracted.stderr.strip()[:200])
            continue
        frames.append({'index': index, 'scene': scene.get('id'), 'time': round(time_at, 3),
                       'image': os.path.relpath(thumb, ROOT).replace('\\', '/'),
                       'sha256': sha256(thumb)})
        thumbs.append(thumb)
    contact = os.path.join(out, 'contact-sheet.png')
    if len(thumbs) == 8:
        tiled = run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '1',
                     '-i', os.path.join(out, 'thumb_%02d.png'),
                     '-vf', 'tile=4x2:padding=8:margin=8:color=0x0d1a22',
                     '-frames:v', '1', contact])
        check(checks, 'contactSheetCreated', tiled.returncode == 0 and os.path.isfile(contact),
              tiled.stderr.strip()[:300] or os.path.relpath(contact, ROOT).replace('\\', '/'))
    else:
        check(checks, 'contactSheetCreated', False, f'only {len(thumbs)} frames extracted')

    evidence = {
        'generatedAt': utc(), 'tool': 'tools/m5_1_mp4_verify.py',
        'mp4': os.path.relpath(mp4, ROOT).replace('\\', '/'),
        'mp4Sha256': sha256(mp4),
        'mp4Bytes': os.path.getsize(mp4),
        'contactSheet': (os.path.relpath(contact, ROOT).replace('\\', '/')
                         if os.path.isfile(contact) else None),
        'contactSheetSha256': sha256(contact) if os.path.isfile(contact) else None,
        'probe': {'format': info.get('format'), 'video': video, 'audio': audio},
        'measured': {'duration': duration, 'fps': fps, 'blackIntervals': black_intervals,
                     'silenceGaps': silence_gaps, 'srtCues': srt_cues},
        'compile': {'version': compile_report.get('compileVersion'),
                    'sceneCount': len(scenes),
                    'scenes': [{'id': scene.get('id'), 'start': scene.get('start'),
                                'end': scene.get('end')} for scene in scenes]},
        'sync': {'status': sync_report.get('status'), 'problems': sync_report.get('problems') or [],
                 'segments': sync_report.get('segments') or [], 'gaps': sync_report.get('gaps') or []},
        'render': {'version': render_report.get('renderVersion'), 'verify': render_report.get('verify'),
                   'timeline': timeline},
        'captions': captions, 'frames': frames, 'checks': checks,
        'statuses': {
            'RENDER_STATUS': 'PASS' if all(item['status'] == 'PASS' for item in checks) else 'FAIL',
            'AUDIO_SYNC_STATUS': 'PASS' if sync_report.get('status') == 'PASS' else 'FAIL',
            'SUBTITLE_SYNC_STATUS': 'PASS' if srt_cues >= 10 and all(item['captionElement'] for item in captions) else 'FAIL',
            'VISUAL_REVIEW_STATUS': 'PENDING_USER',
            'USER_ACCEPTANCE_STATUS': 'PENDING_USER',
        },
    }
    path = os.path.join(out, 'm5-1-mp4-verification.json')
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(evidence, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'evidence': os.path.relpath(path, ROOT).replace('\\', '/'),
                      'contactSheet': evidence['contactSheet'],
                      'failed': [item['name'] for item in checks if item['status'] == 'FAIL'],
                      'duration': round(duration, 3), 'fps': fps,
                      'blackIntervals': len(black_intervals), 'silenceGaps': len(silence_gaps)},
                     ensure_ascii=False))
    return 0 if all(item['status'] == 'PASS' for item in checks) else 1


if __name__ == '__main__':
    raise SystemExit(main())

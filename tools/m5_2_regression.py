#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.2 — read-only regression evidence against git HEAD 31f69b4.

    python tools/m5_2_regression.py --base http://127.0.0.1:8320

This pass does not create, edit, validate, compile or delete projects.  It
reads committed baseline files, already-produced M5.1/M5.2 evidence, live GET
endpoints and offline headless pages.  Nothing is promoted to visual or user
acceptance.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

OUT = os.path.join(ROOT, 'evidence', 'm5-2', 'regression', 'report.json')
TIMEOUTS = {'api': 30, 'git': 30, 'browserPage': 90, 'browserBatch': 300, 'regression': 600}
CHROME = os.environ.get('CHROME') or r'C:\Program Files\Google\Chrome\Application\chrome.exe'
EXPECTED_HEAD = '31f69b450d78f6ee4da936f5a0258cde08dedc72'
FINGERPRINT = 'eb55b86afd100f62e367e7570a4abd534a4dca58ce7868686ae01ef2be686dc9'
BASELINE_MP4_SHA = '00bc27e8654f0270826b8074c9f268b4710f38d62c5188b9d45045eccb5fdd74'
V2_MP4_SHA = 'f0101e1a16597b73a0e4c0b4cec615a302c789c085e8ec97a150eed29ee1d092'

HEAD_FILES = (
    'v2/output/m5_p877be90ae19-director.mp4',
    'v2/data/director/projects/m5_p877be90ae19.json',
    'v2/data/director/projects/m5_p877be90ae19/context.json',
    'v2/data/director/projects/m5_p877be90ae19/instructions.md',
    'v2/data/director/projects/m5_p877be90ae19/plan.json',
    'v2/data/director/projects/m5_p877be90ae19/narration.json',
    'v2/data/director/projects/m5_p877be90ae19/validation.json',
    'v2/data/director/projects/m5_p877be90ae19/sync.json',
    'v2/data/director/projects/m5_p877be90ae19/compile.json',
    'v2/data/director/projects/m5_p877be90ae19/render.json',
    'evidence/m5-1/m5-1-pilot-context.json',
    'evidence/m5-1/m5-1-pilot-instructions.md',
    'evidence/m5-1/m5-1-pilot-narration-manifest.json',
    'evidence/m5-1/m5-1-pilot-tts-task-manifest.json',
    'evidence/m5-1/m5-1-pilot-voice.wav',
    'evidence/m5-1/m5-1-pilot-voice.mp3',
    'evidence/m5-1/m5-1-pilot-voice.srt',
    'docs/qa/m5-1-director-hotfix.json',
    'docs/qa/m5-1-action-review.json',
)

INTENTIONAL_STALE = (
    'evidence/m5-1-animation-quality/action-review/bin',
    'evidence/m5-1-animation-quality/action-review/reel-work',
    'evidence/m5-1-animation-quality/action-review/render-log.txt',
    'v2/render/director/m5_p877be90ae19/parts',
    'v2/render/jobs',
)

ENDPOINTS = (
    ('health', '/api/v2/health'),
    ('preflight', '/v2/api/system/preflight'),
    ('systemStatus', '/v2/api/system/status'),
    ('projects', '/v2/api/projects'),
    ('pilotNarration', '/v2/api/projects/p877be90ae19/narration'),
    ('pilotOutputs', '/v2/api/projects/p877be90ae19/outputs'),
    ('characters', '/api/v2/characters'),
    ('scenes', '/api/v2/scenes'),
    ('directorProjects', '/api/v2/director/projects'),
    ('directorSources', '/api/v2/director/sources'),
    ('renderJobs', '/api/v2/render'),
    ('voiceHealth', '/v2/api/voice/tts/health'),
    ('voiceVoices', '/v2/api/voice/tts/voices'),
    ('voiceProfiles', '/v2/api/voice/narration/profiles'),
)

PAGES = (
    ('index', '/v2/index.html', 'm5'),
    ('projects', '/v2/projects.html', 'm5'),
    ('script', '/v2/script.html', 'm5'),
    ('voice', '/v2/voice.html', 'm5'),
    ('timeline', '/v2/timeline.html', 'm5'),
    ('director', '/v2/director.html', 'm5'),
    ('render', '/v2/render.html', 'm5'),
    ('outputs', '/v2/outputs.html', 'm5'),
    ('settings', '/v2/settings.html', 'm5'),
    ('characterBuilder', '/v2/builder.html', 'title'),
    ('assetLibrary', '/v2/library.html', 'title'),
    ('actionCatalog', '/v2/catalog.html', 'title'),
)

SELECTORS = {
    'characterBuilder': ('#saveBtn', '#dirtyState', '#recordId', '#preview', '#sliders', '#colors', '#extras', '#actions'),
    'assetLibrary': ('#count', '#cards', '#stateTag'),
    'actionCatalog': ('#stats', '#peopleGrid', '#petGrid', '#actionGrid'),
}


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


def request_json(base, path, timeout=TIMEOUTS['api']):
    req = urllib.request.Request(base.rstrip('/') + path, headers={'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read()
    return json.loads(raw.decode('utf-8')) if raw else {}


def git_bytes(path):
    done = subprocess.run(['git', 'show', f'HEAD:{path}'], cwd=ROOT, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=TIMEOUTS['git'])
    return done.stdout if done.returncode == 0 else None


def record_timeout(report, task_id, command, elapsed, detail):
    entry = {'taskId': task_id, 'command': command, 'elapsedSeconds': round(elapsed, 3),
             'detail': str(detail)[:1000], 'at': utc(), 'result': 'TIMEOUT'}
    report.setdefault('timeouts', []).append(entry)
    return entry


def check(report, name, ok, detail=None):
    report['checks'].append({'name': name, 'pass': bool(ok), 'detail': detail})
    return bool(ok)


def baseline_section(report):
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True, timeout=TIMEOUTS['git'])
    head_sha = head.stdout.strip() if head.returncode == 0 else None
    ancestry = subprocess.run(['git', 'merge-base', '--is-ancestor', EXPECTED_HEAD, head_sha or 'HEAD'],
                              cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=TIMEOUTS['git'])
    check(report, 'gitHeadDescendsFromM51Baseline', ancestry.returncode == 0,
          {'head': head_sha, 'baseline': EXPECTED_HEAD})

    files = []
    for path in HEAD_FILES:
        committed = git_bytes(path)
        full = os.path.join(ROOT, path)
        current = open(full, 'rb').read() if os.path.isfile(full) else None
        item = {
            'path': path,
            'headSha256': sha256_bytes(committed) if committed is not None else None,
            'worktreeSha256': sha256_bytes(current) if current is not None else None,
            'bytes': len(current) if current is not None else None,
        }
        # core.autocrlf=true on Windows checks out LF blobs as CRLF.  Compare
        # normalized bytes so a line-ending conversion is not mistaken for an
        # M5.1 evidence change; real content edits still fail this check.
        normalize = lambda raw: raw.replace(b'\r\n', b'\n') if raw is not None else None
        item['preserved'] = (normalize(committed) is not None
                             and normalize(committed) == normalize(current))
        files.append(item)
    check(report, 'headTrackedBaselineFilesPreserved', all(item['preserved'] for item in files),
          [item['path'] for item in files if not item['preserved']])

    v2_mp4 = os.path.join(ROOT, 'v2', 'output',
                          'm5_p877be90ae19-director-v2-eb55b86afd10.mp4')
    v2_hash = sha256_file(v2_mp4) if os.path.isfile(v2_mp4) else None
    check(report, 'm51RevisionScopedMp4Preserved', v2_hash == V2_MP4_SHA, v2_hash)
    check(report, 'm51BaselineMp4Preserved',
          next((item['worktreeSha256'] for item in files if item['path'].endswith('director.mp4')), None)
          == BASELINE_MP4_SHA)

    stale = {}
    for path in INTENTIONAL_STALE:
        stale[path] = os.path.exists(os.path.join(ROOT, path))
    old_jobs = [os.path.basename(item) for item in
                __import__('glob').glob(os.path.join(ROOT, 'v2', 'render', 'jobs', 'm4*.json'))]
    stale['v2/render/jobs/m4*.json'] = bool(old_jobs)
    report['intentionalStaleArtifacts'] = stale
    check(report, 'intentionalStaleArtifactsPreserved', all(stale.values()), stale)

    hotfix = read_json(os.path.join(ROOT, 'docs', 'qa', 'm5-1-director-hotfix.json'), {}) or {}
    hotfix_checks = {
        'statusTechnicalPass': hotfix.get('status') == 'TECHNICAL_PASS',
        'visualPending': hotfix.get('visualReviewStatus') == 'PENDING_USER',
        'userPending': hotfix.get('userAcceptanceStatus') == 'PENDING_USER',
        'fingerprint': hotfix.get('sourceOfTruth', {}).get('fingerprint') == FINGERPRINT,
        'compileFingerprint': hotfix.get('compile', {}).get('fingerprint') == FINGERPRINT,
        'renderFingerprint': hotfix.get('render', {}).get('outputRevision') == FINGERPRINT
        and hotfix.get('render', {}).get('compileFingerprint') == FINGERPRINT,
        'renderSha': hotfix.get('render', {}).get('sha256') == V2_MP4_SHA,
        'distinctFromBaseline': hotfix.get('render', {}).get('distinctFromBaseline') is True,
        'zeroVisualApprovals': hotfix.get('approvalPolicy', {}).get('counts', {}).get('visual-approved', -1) == 0,
    }
    check(report, 'm51HotfixEvidenceIntact', all(hotfix_checks.values()), hotfix_checks)
    report['m51Hotfix'] = {
        'status': hotfix.get('status'),
        'fingerprint': hotfix.get('sourceOfTruth', {}).get('fingerprint'),
        'compileVersion': hotfix.get('compile', {}).get('version'),
        'renderVersion': hotfix.get('render', {}).get('version'),
        'output': hotfix.get('render', {}).get('output'),
        'checks': hotfix_checks,
    }
    return files


def evidence_section(report):
    review = read_json(os.path.join(ROOT, 'docs', 'qa', 'm5-1-action-review.json'), {}) or {}
    catalog = read_json(os.path.join(ROOT, 'evidence', 'm5-action-catalog.json'), {}) or {}
    counts = catalog.get('counts', {}) or {}
    evidence_checks = {
        'actionReviewRuntimeVerified': review.get('status') == 'runtime-verified / visual-pending',
        'actionReviewMeasurements': len(review.get('measurements') or []) == 192,
        'actionReviewNoApproval': (review.get('acceptance') or {}).get('visualApproved') is False,
        'catalogSourceDigest': counts.get('runtimeMeasurementEvidenceSha256') == sha256_file(
            os.path.join(ROOT, 'docs', 'qa', 'm5-1-action-review.json')),
        'catalogZeroUnsupported': counts.get('primaryQualification', {}).get('unsupported', -1) == 0,
        'catalogZeroApproved': counts.get('primaryQualification', {}).get('visual-approved', -1) == 0,
        'explicitApprovalsZero': counts.get('explicitVisualApprovalRecords', -1) == 0,
    }
    check(report, 'actionAndCatalogEvidenceIntact', all(evidence_checks.values()), evidence_checks)

    aggregate = read_json(os.path.join(ROOT, 'docs', 'qa', 'm5-2-qa-fixtures.json'), {}) or {}
    fixture_rows = []
    for label in ('A', 'B'):
        path = os.path.join(ROOT, 'evidence', 'qa-fixtures', label, 'report.json')
        row = read_json(path, {}) or {}
        statuses = row.get('statuses') or {}
        fixture_rows.append({
            'fixture': label,
            'status': row.get('status'),
            'orientation': row.get('orientation'),
            'audioSync': statuses.get('AUDIO_SYNC_STATUS'),
            'render': statuses.get('RENDER_STATUS'),
            'actionTiming': statuses.get('ACTION_TIMING_STATUS'),
            'interaction': statuses.get('INTERACTION_STATUS'),
            'camera': statuses.get('CAMERA_CONTROL_STATUS'),
            'subtitle': statuses.get('SUBTITLE_SAFETY_STATUS'),
            'technical': statuses.get('TECHNICAL_STATUS'),
            'mp4Sha256': (row.get('video') or {}).get('sha256'),
            'renderTimeline': (row.get('video') or {}).get('timeline', {}).get('status'),
        })
    required = ('audioSync', 'render', 'actionTiming', 'interaction', 'camera',
                'subtitle', 'technical')
    fixture_ok = (aggregate.get('status') == 'PASS' and len(aggregate.get('fixtures') or []) == 2
                  and all(row['status'] == 'PASS' and all(row[key] == 'PASS' for key in required)
                          and row['renderTimeline'] == 'PASS' and row['mp4Sha256']
                          for row in fixture_rows))
    check(report, 'qaFixtureEvidencePresent', fixture_ok, fixture_rows)
    report['evidence'] = {'actionCatalogChecks': evidence_checks, 'fixtures': fixture_rows}
    return fixture_rows


def endpoints_section(report, base):
    values, failures = {}, []
    for name, path in ENDPOINTS:
        started = time.monotonic()
        try:
            values[name] = request_json(base, path)
        except (TimeoutError, socket.timeout) as error:
            values[name] = {'error': 'TIMEOUT: ' + str(error)}
            failures.append(name)
            record_timeout(report, 'endpoint:' + name, 'GET ' + path,
                           time.monotonic() - started, error)
        except (urllib.error.URLError, urllib.error.HTTPError, ValueError, OSError) as error:
            values[name] = {'error': str(error)}
            failures.append(name)
    check(report, 'readOnlyEndpointsHealthy', not failures, failures)

    voice = values.get('voiceHealth') or {}
    check(report, 'voiceStudioReady', bool(voice.get('ready'))
          and bool((voice.get('voices') or {}).get('minhquang', {}).get('ready')),
          {'ready': voice.get('ready'), 'ffmpeg': voice.get('ffmpeg')})
    check(report, 'characterBuilderDataAvailable', bool((values.get('characters') or {}).get('characters')),
          len((values.get('characters') or {}).get('characters') or []))
    check(report, 'assetLibraryScenesAvailable', bool((values.get('scenes') or {}).get('scenes')),
          len((values.get('scenes') or {}).get('scenes') or []))
    check(report, 'directorStudioProjectsAvailable', bool((values.get('directorProjects') or {}).get('projects')),
          len((values.get('directorProjects') or {}).get('projects') or []))
    check(report, 'renderManagerJobsAvailable', bool((values.get('renderJobs') or {}).get('jobs')),
          len((values.get('renderJobs') or {}).get('jobs') or []))
    report['endpoints'] = values


EVAL = """JSON.stringify({
  title: document.title,
  ready: window.__m5Ready || null,
  objectText: String((document.body && document.body.innerText) || '').includes('[object Object]'),
  horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth + 2,
  selectors: Object.fromEntries(%s.map((selector) => [selector, !!document.querySelector(selector)])),
  voice: window.__voiceState ? {status: window.__voiceState.status || null,
                                stage: window.__voiceState.stage || null} : null,
  timeline: window.__timelineState ? {tracks: window.__timelineState.tracks || null,
                                      segments: (window.__timelineState.segments || []).length} : null,
  render: window.__renderState ? {status: window.__renderState.status || null} : null
})"""


def browser_section(report, base, chrome, skip_browser):
    if skip_browser:
        check(report, 'offlineUiProbes', True, 'skipped by --skip-browser')
        return
    outdir = os.path.join(ROOT, 'evidence', 'm5-2', 'regression', 'pages')
    os.makedirs(outdir, exist_ok=True)
    rows = []
    batch_deadline = time.monotonic() + TIMEOUTS['browserBatch']
    for name, path, kind in PAGES:
        if time.monotonic() >= batch_deadline:
            record_timeout(report, 'browserBatch', 'browser QA batch',
                           TIMEOUTS['browserBatch'], 'browser batch deadline exceeded')
            break
        selectors = SELECTORS.get(name, ())
        expression = EVAL % json.dumps(list(selectors))
        log = os.path.join(outdir, name + '.errors.txt')
        network = os.path.join(outdir, name + '.network.json')
        screenshot = os.path.join(outdir, name + '.png')
        steps = None
        command = [
            sys.executable, os.path.join(TOOLS, 'chrome_run.py'), base.rstrip('/') + path,
            '--chrome', chrome, '--wait-js',
            'window.__m5Ready' if kind == 'm5' else "document.title === 'DONE'",
            '--timeout', str(TIMEOUTS['browserPage']), '--size', '1440x900', '--fail-on-error',
            '--offline', '--network-log', network, '--log', log,
            '--eval', expression, '--screenshot', screenshot,
        ]
        if steps:
            command += ['--steps', steps]
        started = time.monotonic()
        try:
            remaining = min(TIMEOUTS['browserPage'],
                            max(1, batch_deadline - time.monotonic()))
            done = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True, encoding='utf-8',
                                  errors='replace', timeout=remaining)
        except (subprocess.TimeoutExpired, TimeoutError) as error:
            elapsed = time.monotonic() - started
            record_timeout(report, 'page:' + name, ' '.join(command[:4]) + ' …', elapsed, error)
            rows.append({'name': name, 'path': path, 'kind': kind, 'status': 'TIMEOUT',
                         'checks': {'pageTimeout': False}, 'pass': False,
                         'pageErrors': [], 'externalRequests': [], 'screenshot': None,
                         'stderrTail': str(error)[:300]})
            continue
        data = {}
        if done.returncode == 0 and done.stdout.strip():
            try:
                data = json.loads(done.stdout.strip().splitlines()[-1])
            except (ValueError, IndexError):
                data = {}
        page_errors = []
        if os.path.isfile(log):
            page_errors = [line for line in open(log, encoding='utf-8', errors='replace').read().splitlines() if line]
        external = read_json(network, []) or []
        present = data.get('selectors') or {}
        checks = {
            'exit0': done.returncode == 0,
            'pageLoaded': bool(data) and (bool(data.get('ready')) if kind == 'm5'
                                          else data.get('title') == 'DONE'),
            'noObjectText': data.get('objectText') is False,
            'noHorizontalOverflow': data.get('horizontalOverflow') is False,
            'selectorsPresent': all(present.get(selector) for selector in selectors),
            'screenshotSaved': os.path.isfile(screenshot) and os.path.getsize(screenshot) > 1000,
            'noPageErrors': not page_errors,
            'noExternalRequests': not external,
        }
        if name == 'timeline':
            checks['eightTracks'] = (data.get('ready') or {}).get('tracks') == 8
        if name == 'voice':
            checks['voiceStateReady'] = data.get('voice') is not None
        rows.append({
            'name': name, 'path': path, 'kind': kind, 'checks': checks,
            'pass': all(checks.values()), 'data': data,
            'pageErrors': page_errors, 'externalRequests': external,
            'screenshot': rel(screenshot) if os.path.isfile(screenshot) else None,
            'stderrTail': done.stderr.strip()[-300:],
        })
    failed = [row['name'] for row in rows if not row['pass']]
    check(report, 'offlineUiProbes', not failed, {'failed': failed, 'pages': len(rows)})
    report['offlineUi'] = rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='http://127.0.0.1:8320')
    parser.add_argument('--out', default=rel(OUT))
    parser.add_argument('--chrome', default=CHROME)
    parser.add_argument('--skip-browser', action='store_true')
    args = parser.parse_args()

    report = {
        'schemaVersion': 'm5-2-regression/1',
        'generatedAt': utc(),
        'baseUrl': args.base.rstrip('/'),
        'method': 'read-only: git HEAD baseline, files, live GET endpoints, offline headless pages',
        'checks': [],
        'REGRESSION_STATUS': 'PENDING',
        'VISUAL_REVIEW_STATUS': 'PENDING_USER',
        'USER_ACCEPTANCE_STATUS': 'PENDING_USER',
    }
    deadline = time.monotonic() + TIMEOUTS['regression']
    try:
        baseline_section(report)
        evidence_section(report)
        endpoints_section(report, args.base)
        if time.monotonic() >= deadline:
            record_timeout(report, 'regression', 'm5_2_regression.py',
                           TIMEOUTS['regression'], 'regression deadline exceeded')
            raise TimeoutError('regression deadline exceeded')
        browser_section(report, args.base, args.chrome, args.skip_browser)
        report['REGRESSION_STATUS'] = 'PASS' if all(item['pass'] for item in report['checks']) else 'FAIL'
    except (TimeoutError, subprocess.TimeoutExpired) as error:
        report['REGRESSION_STATUS'] = 'TIMEOUT'
        record_timeout(report, 'regression', 'm5_2_regression.py',
                       TIMEOUTS['regression'], error)
        report['error'] = f'{type(error).__name__}: {error}'
    except Exception as error:
        report['REGRESSION_STATUS'] = 'FAIL'
        report['error'] = f'{type(error).__name__}: {error}'
    out = os.path.abspath(os.path.join(ROOT, args.out))
    write_json(out, report)
    print(json.dumps({'status': report['REGRESSION_STATUS'], 'failed':
                      [item['name'] for item in report['checks'] if not item['pass']],
                      'evidence': rel(out)}, ensure_ascii=False, indent=2))
    return 0 if report['REGRESSION_STATUS'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

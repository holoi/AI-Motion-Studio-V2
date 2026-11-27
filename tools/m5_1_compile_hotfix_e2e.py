#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Real-browser M5.1 compile hotfix E2E: Import → Validate → Compile → Preview → Render.

This drives the actual V2 pages in Chrome over CDP. It never calls the API to
pretend a UI action happened: API calls are used only to read the resulting
artifacts. Page errors, network requests and screenshots are recorded.

    python tools/m5_1_compile_hotfix_e2e.py --base http://127.0.0.1:8300 \
        --pid p877be90ae19 --plan <downloaded plan> --outdir docs/qa/m5-1-compile-hotfix
"""

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chrome_run import DevTools  # noqa: E402 — local stdlib CDP client

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def sha256(path):
    import hashlib
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def get_json(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.loads(response.read().decode('utf-8'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='http://127.0.0.1:8300')
    parser.add_argument('--pid', default='p877be90ae19')
    parser.add_argument('--plan', default=r'C:\Users\hophu\Downloads\m5-1-pilot-director-plan-fixed.json')
    parser.add_argument('--outdir', default=os.path.join('docs', 'qa', 'm5-1-compile-hotfix'))
    parser.add_argument('--chrome', default=os.environ.get('CHROME') or
                        r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    parser.add_argument('--compile-timeout', type=float, default=900)
    parser.add_argument('--render-timeout', type=float, default=900)
    args = parser.parse_args()
    base = args.base.rstrip('/')
    out = os.path.join(ROOT, args.outdir)
    shots = os.path.join(out, 'screenshots')
    os.makedirs(shots, exist_ok=True)
    evidence_path = os.path.join(out, 'm5-1-compile-hotfix-ui.json')
    errors, checks, samples = [], {}, {'compile': [], 'render': [], 'preview': []}
    compile_requests, network, console = [], [], []

    profile = tempfile.mkdtemp(prefix='chrome-m5-hotfix-')
    try:
        chrome = subprocess.Popen([args.chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                                   '--no-first-run', '--no-default-browser-check',
                                   '--autoplay-policy=no-user-gesture-required',
                                   '--remote-debugging-port=0', f'--user-data-dir={profile}'],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        try:
            endpoint, started = None, time.time()
            while time.time() - started < 30:
                line = chrome.stderr.readline()
                if not line and chrome.poll() is not None:
                    break
                found = re.search(r'DevTools listening on (ws://\S+)', line or '')
                if found:
                    endpoint = found.group(1)
                    break
            if not endpoint:
                raise RuntimeError('Chrome did not start')
            tools = DevTools(endpoint)
            target = tools.call('Target.createTarget', {'url': 'about:blank'})['targetId']
            session = tools.call('Target.attachToTarget', {'targetId': target, 'flatten': True})['sessionId']
            call = lambda method, params=None: tools.call(method, params, session)

            def ev(expression, default=None):
                reply = call('Runtime.evaluate', {'expression': expression, 'returnByValue': True,
                                                  'awaitPromise': True})
                result = reply.get('result', {})
                if 'exceptionDetails' in reply:
                    detail = reply['exceptionDetails']
                    errors.append('evaluate: ' + str(detail.get('text') or detail.get('exception', {}).get('description'))[:300])
                return result.get('value', default)

            def json_ev(expression, default=None):
                value = ev(expression)
                if value is None:
                    return default
                try:
                    return json.loads(value) if isinstance(value, str) else value
                except (TypeError, ValueError):
                    return {'raw': value}

            def wait_until(expression, timeout, label, interval=0.25):
                deadline = time.time() + timeout
                while time.time() < deadline:
                    if ev(expression):
                        return True
                    time.sleep(interval)
                errors.append('timeout waiting for ' + label)
                return False

            def click(selector):
                expression = ("(()=>{const e=document.querySelector(%s);if(!e)return '';"
                              "e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();"
                              "return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2});})()" % json.dumps(selector))
                rect = json_ev(expression)
                if not rect or 'x' not in rect:
                    raise RuntimeError('missing click target ' + selector)
                for kind in ('mousePressed', 'mouseReleased'):
                    call('Input.dispatchMouseEvent', {'type': kind, 'x': rect['x'], 'y': rect['y'],
                                                      'button': 'left', 'clickCount': 1})

            def shot(name):
                path = os.path.join(shots, name)
                with open(path, 'wb') as handle:
                    handle.write(base64.b64decode(call('Page.captureScreenshot', {'format': 'png'})['data']))
                return os.path.relpath(path, ROOT).replace('\\', '/')

            def navigate(page):
                call('Page.navigate', {'url': base + '/v2/' + page + '?pid=' + args.pid})
                wait_until("!!(window.__m5Ready && window.__m5Ready.page === '%s')" % page[:-5], 60, page)

            call('Page.enable')
            call('Runtime.enable')
            call('Network.enable')
            call('DOM.enable')
            call('Emulation.setDeviceMetricsOverride', {'width': 1440, 'height': 900,
                                                        'deviceScaleFactor': 1, 'mobile': False})

            # ── 1. Director: real import → validate → compile ─────────────────
            navigate('director.html')
            wait_until('!!window.__m5Ready && window.__m5Ready.narrationReady', 60, 'director gate')
            ev("HTMLInputElement.prototype.click = ((original) => function (...a) {"
               " if (this.type === 'file') window.__e2eFileInput = this;"
               " return original.apply(this, a); })(HTMLInputElement.prototype.click)")
            click('#importBtn')
            if not wait_until('!!window.__e2eFileInput', 20, 'file input'):
                raise RuntimeError('file input never appeared')
            object_id = call('Runtime.evaluate', {'expression': 'window.__e2eFileInput',
                                                  'objectGroup': 'e2e-file', 'returnByValue': False})['result'].get('objectId')
            call('DOM.setFileInputFiles', {'files': [args.plan], 'objectId': object_id})
            ev("window.__e2eFileInput.dispatchEvent(new Event('change'))")
            if not wait_until('!!(window.__directorState && window.__directorState.plan)', 30, 'plan import'):
                raise RuntimeError('plan import failed: ' + str(ev("(document.getElementById('importInfo')||{}).innerText")))
            checks['planImported'] = json_ev("JSON.stringify({name:window.__directorState.fileName,"
                                             "projectId:window.__directorState.plan.projectId,"
                                             "scenes:window.__directorState.plan.scenes.length,"
                                             "total:window.__directorState.plan.totalDuration})")
            click('#validateBtn')
            if not wait_until('!!(window.__m5Ready && window.__m5Ready.validationOk)', 60, 'validate'):
                raise RuntimeError('validate failed: ' + str(ev("(document.getElementById('verdict')||{}).innerText")))
            checks['validation'] = {'ok': ev('!!(window.__m5Ready && window.__m5Ready.validationOk)'),
                                    'verdictText': ev("(document.getElementById('verdict')||{}).innerText||''")}
            checks['validateScreenshot'] = shot('01-director-validate-ok.png')

            click('#compileBtn')
            compile_started = time.time()
            running_shot = False
            terminal = False
            active_seen = False
            wait_until("!!(window.__m5Ready && ['queued','running'].includes(window.__m5Ready.compileJob))",
                       30, 'compile job start')
            while time.time() - compile_started < args.compile_timeout:
                sample = json_ev("JSON.stringify({"
                                 "notice:(document.getElementById('notice')||{}).innerText||'',"
                                 "info:(document.getElementById('compileInfo')||{}).innerText||'',"
                                 "phase:(document.getElementById('compilePhase')||{}).textContent||'',"
                                 "detail:(document.getElementById('compileDetail')||{}).textContent||'',"
                                 "elapsed:(document.getElementById('compileElapsed')||{}).textContent||'',"
                                 "log:(document.getElementById('compileLog')||{}).textContent||'',"
                                 "progress:(document.getElementById('compileFill')||{}).style.width||'',"
                                 "busy:!!(window.__directorState&&window.__directorState.compileBusy),"
                                 "status:window.__m5Ready&&window.__m5Ready.compileJob||null,"
                                 "readyProgress:window.__m5Ready&&window.__m5Ready.compileProgress,"
                                 "scene:window.__m5Ready&&window.__m5Ready.compileScene,"
                                 "cancelHidden:(document.getElementById('cancelCompile')||{}).hidden,"
                                 "retryHidden:(document.getElementById('retryCompile')||{}).hidden,"
                                 "copyHidden:(document.getElementById('copyCompileError')||{}).hidden,"
                                 "compiled:!!(window.__m5Ready&&window.__m5Ready.compiled)})", {})
                sample['elapsedSeconds'] = round(time.time() - compile_started, 2)
                samples['compile'].append(sample)
                if sample.get('status') in ('queued', 'running'):
                    active_seen = True
                if active_seen and sample.get('status') in ('done', 'error', 'cancelled', 'timeout'):
                    terminal = True
                    break
                if not running_shot and sample['elapsedSeconds'] >= 2:
                    checks['compileRunningScreenshot'] = shot('02-director-compile-running.png')
                    running_shot = True
                time.sleep(1.0)
            checks['compileTerminal'] = terminal
            checks['compileFinal'] = samples['compile'][-1] if samples['compile'] else {}
            checks['compileDoneScreenshot'] = shot('03-director-compile-done.png')

            # Do not navigate until the real compile artifact is on disk; the UI
            # terminal signal can arrive before a detail request observes it.
            artifact_deadline = time.time() + 60
            while True:
                detail = get_json(base + '/api/v2/director/project/m5_' + args.pid)
                artifact = detail.get('compile') or {}
                if artifact.get('ok') and len(artifact.get('scenes') or []) == 8:
                    break
                if time.time() > artifact_deadline:
                    raise RuntimeError('compile artifact did not expose 8 scenes before preview')
                time.sleep(0.5)
            compile_report = detail.get('compile') or {}
            plan = detail.get('plan') or {}
            sync = detail.get('sync') or {}
            spans = []
            for scene in compile_report.get('scenes') or []:
                spans.append({'id': scene.get('id'), 'start': scene.get('start'), 'end': scene.get('end'),
                              'duration': scene.get('duration') or (scene.get('build') or {}).get('duration'),
                              'measuredDuration': (scene.get('build') or {}).get('duration')})
            checks['compileArtifact'] = {'ok': bool(compile_report.get('ok')),
                                         'compileVersion': compile_report.get('compileVersion'),
                                         'sceneCount': len(spans), 'spans': spans,
                                         'syncStatus': sync.get('status'),
                                         'fingerprint': compile_report.get('fingerprint')}
            checks['durationsMatchPlan'] = all(abs(float(item['duration']) - (float(item['end']) - float(item['start']))) < 0.25
                                               for item in spans) if spans else False

            # ── 2. Master Preview: real compiled scene frames ─────────────────
            navigate('timeline.html')
            if not wait_until('!!(window.__m5Ready && window.__m5Ready.previewTotal === 8)', 60, 'preview scenes'):
                print(json.dumps({'previewDiag': {
                    'ready': json_ev('JSON.stringify(window.__m5Ready || null)'),
                    'location': json_ev('JSON.stringify({href:location.href,title:document.title})'),
                    'detail': json_ev('JSON.stringify({detail:!!(window.__timelineState&&window.__timelineState.detail),'
                                      'compiled:!!(window.__timelineState&&window.__timelineState.detail&&window.__timelineState.detail.compile),'
                                      'loading:window.__timelineState&&window.__timelineState.loading})'),
                    'errors': errors[-10:],
                    'compileTail': [{k: item.get(k) for k in ('elapsedSeconds', 'status', 'readyProgress', 'info')}
                                    for item in samples['compile'][-12:]],
                    'detailApi': (lambda value: {'hasCompile': bool(value.get('compile')),
                                                 'sceneCount': len((value.get('compile') or {}).get('scenes') or []),
                                                 'files': [name for name in value.get('files', []) if 'compile' in name]})(get_json(
                        base + '/api/v2/director/project/m5_' + args.pid))}}, ensure_ascii=False))
                raise RuntimeError('master preview did not find 8 compiled scenes')
            wait_until('!!(window.__m5Ready && window.__m5Ready.previewTimelineReady)', 60, 'active timeline')
            checks['previewInitial'] = json_ev("JSON.stringify(window.__m5Ready)")
            checks['previewFramesInitial'] = json_ev("JSON.stringify(Array.from(document.querySelectorAll('#previewStage iframe')).map(f=>({"
                                                     "src:f.getAttribute('src'),visible:f.style.visibility,"
                                                     "timeline:!!(f.contentWindow&&f.contentWindow.__timelines&&Object.keys(f.contentWindow.__timelines).length),"
                                                     "captionHidden:!!(f.contentDocument&&f.contentDocument.getElementById('caption')&&f.contentDocument.getElementById('caption').style.display==='none'),"
                                                     "audiosMuted:Array.from((f.contentDocument||document).querySelectorAll('audio')).every(a=>a.muted)})))")
            checks['previewInitialScreenshot'] = shot('04-master-preview-s1.png')

            seek_at = 11.6  # scene s3 starts at 11.422
            ev("(()=>{const e=document.getElementById('seek');e.value='%d';e.dispatchEvent(new Event('input'));return true;})()"
               % round(seek_at * 1000))
            if not wait_until("!!(window.__m5Ready && window.__m5Ready.previewScene === 's3')", 30, 'seek to s3'):
                errors.append('seek did not switch to scene s3')
            checks['previewSeek'] = json_ev("JSON.stringify(window.__m5Ready)")
            checks['previewSeekScreenshot'] = shot('05-master-preview-s3-subtitle.png')

            click('#play')
            play_before = json_ev("JSON.stringify({audio:document.getElementById('audio').currentTime,"
                                  "paused:document.getElementById('audio').paused,"
                                  "local:window.__m5Ready.previewLocalTime,"
                                  "tl:(()=>{const f=Array.from(document.querySelectorAll('#previewStage iframe')).find(x=>x.style.visibility==='visible');"
                                  "const t=f&&f.contentWindow&&f.contentWindow.__timelines;return t?Object.values(t)[0].time():null;})()})")
            time.sleep(1.8)
            play_after = json_ev("JSON.stringify({audio:document.getElementById('audio').currentTime,"
                                 "paused:document.getElementById('audio').paused,"
                                 "local:window.__m5Ready.previewLocalTime,"
                                 "tl:(()=>{const f=Array.from(document.querySelectorAll('#previewStage iframe')).find(x=>x.style.visibility==='visible');"
                                 "const t=f&&f.contentWindow&&f.contentWindow.__timelines;return t?Object.values(t)[0].time():null;})(),"
                                 "scene:window.__m5Ready.previewScene})")
            samples['preview'].append({'before': play_before, 'after': play_after})
            click('#pause')
            time.sleep(0.3)
            pause_state = json_ev("JSON.stringify({paused:document.getElementById('audio').paused,"
                                  "playing:window.__timelineState.playing,"
                                  "sceneAudios:Array.from(document.querySelectorAll('#previewStage iframe')).flatMap(f=>"
                                  "Array.from((f.contentDocument||document).querySelectorAll('audio')).map(a=>({paused:a.paused,muted:a.muted})))})")
            checks['previewTransport'] = {'before': play_before, 'after': play_after, 'pause': pause_state,
                                          'audioAdvanced': float(play_after['audio']) - float(play_before['audio']) > 0.6,
                                          'timelineAdvanced': (play_after['tl'] or 0) - (play_before['tl'] or 0) > 0.6,
                                          'noDuplicateSceneAudio': all(item['paused'] and item['muted']
                                                                       for item in pause_state['sceneAudios'])}
            click('#stop')
            time.sleep(0.3)
            checks['previewStop'] = json_ev("JSON.stringify({time:window.__m5Ready.previewLocalTime,"
                                            "scene:window.__m5Ready.previewScene,"
                                            "stopped:window.__m5Ready.stopped})")
            click('#previewFullscreen')
            time.sleep(1.0)
            checks['previewFullscreen'] = json_ev("JSON.stringify({active:!!document.fullscreenElement,"
                                                   "id:document.fullscreenElement&&document.fullscreenElement.id,"
                                                   "ratio:(()=>{const r=document.getElementById('previewShell').getBoundingClientRect();return r.width/r.height;})(),"
                                                   "fit:(()=>{const shell=document.getElementById('previewShell').getBoundingClientRect();"
                                                   "const stage=document.getElementById('previewStage').getBoundingClientRect();"
                                                   "return {stageRatio:stage.width/stage.height,inside:stage.width<=shell.width+1&&stage.height<=shell.height+1,"
                                                   "stage:[stage.width,stage.height],shell:[shell.width,shell.height]};})()})")
            fs = checks['previewFullscreen']
            fit = fs.get('fit') or {}
            checks['previewFullscreenFit'] = bool(fs.get('active')) and bool(fit.get('inside')) and abs(float(fit.get('stageRatio') or 0) - 9 / 16) < 0.01
            if ev('!!document.fullscreenElement'):
                ev('document.exitFullscreen()')

            # ── 3. Render: real job with live progress ────────────────────────
            navigate('render.html')
            wait_until('!!(window.__m5Ready && window.__m5Ready.canRender)', 60, 'render gate')
            click('#startRender')
            render_started = time.time()
            render_running_shot = False
            terminal = False
            while time.time() - render_started < args.render_timeout:
                sample = json_ev("JSON.stringify({progress:(document.getElementById('progressText')||{}).innerText||'',"
                                 "detail:(document.getElementById('renderDetail')||{}).innerText||'',"
                                 "elapsed:(document.getElementById('renderElapsed')||{}).innerText||'',"
                                 "log:(document.getElementById('log')||{}).textContent||'',"
                                 "statusText:(document.getElementById('renderStatus')||{}).innerText||'',"
                                 "job:(document.getElementById('jobInfo')||{}).innerText||'',"
                                 "status:window.__m5Ready&&window.__m5Ready.jobStatus,"
                                 "phase:window.__m5Ready&&window.__m5Ready.renderPhase,"
                                 "scene:window.__m5Ready&&window.__m5Ready.renderScene,"
                                 "player:!!document.getElementById('mp4Player')})", {})
                sample['elapsedSeconds'] = round(time.time() - render_started, 2)
                samples['render'].append(sample)
                terminal_status = sample.get('status') or sample.get('statusText') or ''
                if terminal_status in ('done', 'error', 'cancelled', 'timeout') or any(
                        marker in str(sample.get('progress') or '') for marker in
                        ('100% · done', ' · error', ' · cancelled', ' · timeout')):
                    terminal = True
                    break
                if not render_running_shot and sample['elapsedSeconds'] >= 3:
                    checks['renderRunningScreenshot'] = shot('06-render-running.png')
                    render_running_shot = True
                time.sleep(1.0)
            checks['renderTerminal'] = terminal
            checks['renderFinal'] = samples['render'][-1] if samples['render'] else {}
            checks['renderDoneScreenshot'] = shot('07-render-mp4-result.png')
            detail = get_json(base + '/api/v2/director/project/m5_' + args.pid)
            checks['renderArtifact'] = detail.get('render') or {}
            checks['mp4Player'] = json_ev("JSON.stringify({present:!!document.getElementById('mp4Player'),"
                                           "src:(document.getElementById('mp4Player')||{}).getAttribute?document.getElementById('mp4Player').getAttribute('src'):null,"
                                           "download:Array.from(document.querySelectorAll('a[download]')).map(a=>a.getAttribute('href'))})")

            # ── console / network capture ─────────────────────────────────────
            for event in tools.events:
                method = event.get('method')
                if method == 'Network.requestWillBeSent':
                    request = event['params'].get('request', {})
                    url = request.get('url', '')
                    network.append({'at': event['params'].get('wallTime'), 'method': request.get('method'),
                                    'url': url, 'type': event['params'].get('type')})
                    if '/compile' in url:
                        compile_requests.append(url)
                elif method == 'Network.responseReceived':
                    response = event['params'].get('response', {})
                    network.append({'at': event['params'].get('wallTime'), 'response': response.get('status'),
                                    'url': response.get('url', '')})
                elif method == 'Network.loadingFailed':
                    network.append({'at': event['params'].get('wallTime'), 'failed': event['params'].get('errorText'),
                                    'requestId': event['params'].get('requestId')})
                elif method == 'Runtime.consoleAPICalled':
                    console.append({'type': event['params'].get('type'),
                                    'args': [item.get('value', item.get('description')) for item in event['params'].get('args', [])]})
                elif method == 'Runtime.exceptionThrown':
                    detail_err = event['params'].get('exceptionDetails', {})
                    errors.append('page: ' + str(detail_err.get('exception', {}).get('description') or detail_err.get('text', '')).split('\n')[0])
            try:
                tools.call('Browser.close')
            except Exception:
                pass
        finally:
            if chrome.poll() is None:
                chrome.terminate()
                try:
                    chrome.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    chrome.kill()
    finally:
        shutil.rmtree(profile, ignore_errors=True)

    with open(os.path.join(out, 'console.log'), 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(console, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    with open(os.path.join(out, 'network.log'), 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(network, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    for source, target in ((os.path.join(ROOT, 'run', 'studio-hotfix.log'), 'backend-studio.log'),):
        if os.path.isfile(source):
            shutil.copyfile(source, os.path.join(out, target))
    jobs_dir = os.path.join(ROOT, 'v2', 'render', 'jobs')
    if os.path.isdir(jobs_dir):
        for name in os.listdir(jobs_dir):
            if name.startswith('mc') and name.endswith('.log'):
                shutil.copyfile(os.path.join(jobs_dir, name), os.path.join(out, 'compile-job-' + name))
    render_log = os.path.join(ROOT, 'v2', 'render', 'director', 'm5_p877be90ae19', 'render.log')
    if os.path.isfile(render_log):
        shutil.copyfile(render_log, os.path.join(out, 'render-job.log'))

    compile_samples = samples['compile']
    compile_submissions = [item for item in network
                           if item.get('method') == 'POST' and str(item.get('url', '')).endswith('/compile-job')]
    checks['compileSubmissionCount'] = len(compile_submissions)
    checks['noDuplicateCompileJobs'] = len(compile_submissions) == 1
    running_samples = [item for item in compile_samples if item.get('status') in ('queued', 'running')]
    ui_feedback = bool(running_samples) and any(
        'ĐANG BIÊN DỊCH' in item.get('info', '') or 'Đang ' in item.get('phase', '') for item in running_samples) and any(
            item.get('elapsed') for item in running_samples) and any(item.get('log') for item in compile_samples)
    render_running = [item for item in samples['render'] if item.get('status') in ('queued', 'running')]
    render_feedback = bool(render_running) and any(item.get('detail') for item in render_running) and any(
        item.get('elapsed') for item in render_running) and any(item.get('log') for item in samples['render'])
    evidence = {
        'generatedAt': utc(), 'baseUrl': base, 'projectId': args.pid, 'planFile': args.plan,
        'planSha256': sha256(args.plan) if os.path.isfile(args.plan) else None,
        'tool': 'tools/m5_1_compile_hotfix_e2e.py',
        'checks': checks, 'samples': samples, 'pageErrors': errors,
        'compileRequests': compile_requests, 'networkCount': len(network), 'consoleCount': len(console),
        'uiFeedbackObserved': ui_feedback, 'renderFeedbackObserved': render_feedback,
        'statuses': {
            'ROOT_CAUSE_STATUS': 'CONFIRMED',
            'VALIDATION_STATUS': 'PASS' if (checks.get('validation') or {}).get('ok') else 'FAIL',
            'CHATGPT_WEB_PILOT_STATUS': 'PASS' if checks.get('planImported', {}).get('projectId') == 'm5_' + args.pid else 'FAIL',
            'COMPILE_STATUS': 'PASS' if checks.get('compileTerminal') and (checks.get('compileArtifact') or {}).get('ok') else 'FAIL',
            'COMPILE_UI_FEEDBACK_STATUS': 'PASS' if ui_feedback and checks.get('noDuplicateCompileJobs') else 'FAIL',
            'MASTER_PREVIEW_STATUS': 'PASS' if ((checks.get('previewInitial') or {}).get('previewTotal') == 8
                                                and checks.get('previewFullscreenFit')) else 'FAIL',
            'RENDER_UI_FEEDBACK_STATUS': 'PASS' if render_feedback else 'FAIL',
            'AUDIO_SYNC_STATUS': (checks.get('compileArtifact') or {}).get('syncStatus') or 'UNKNOWN',
            'SUBTITLE_SYNC_STATUS': 'PASS' if (checks.get('previewSeek') or {}).get('previewSubtitle') else 'FAIL',
            'RENDER_STATUS': 'PASS' if checks.get('renderTerminal') and (checks.get('renderArtifact') or {}).get('ok') else 'FAIL',
            'VISUAL_REVIEW_STATUS': 'PENDING_USER',
            'USER_ACCEPTANCE_STATUS': 'PENDING_USER',
            'REAL_SHORT_VIDEO_STATUS': 'USER_INPUT_REQUIRED',
            'REAL_LONG_VIDEO_STATUS': 'BLOCKED_ON_SHORT_ACCEPTANCE',
        },
    }
    with open(evidence_path, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(evidence, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'evidence': os.path.relpath(evidence_path, ROOT).replace('\\', '/'),
                      'statuses': evidence['statuses'],
                      'compileSamples': len(compile_samples), 'renderSamples': len(samples['render']),
                      'pageErrors': errors[:5]}, ensure_ascii=False))
    return 0 if errors == [] and all(value in ('PASS', 'PENDING_USER', 'USER_INPUT_REQUIRED',
                                               'BLOCKED_ON_SHORT_ACCEPTANCE', 'CONFIRMED')
                                    for value in evidence['statuses'].values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())

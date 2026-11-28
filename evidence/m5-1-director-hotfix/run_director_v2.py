#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.1 hotfix: real forced compile + render of the saved Director Plan V2.

Nothing in this driver edits the plan or narration.  It only calls the existing
Director tool with force=True and records the returned evidence, real timings,
log lines and MP4 hashes so stale-cache behaviour cannot pass unnoticed.
"""

import hashlib
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'tools')
sys.path.insert(0, TOOLS)

import v2_director as d  # noqa: E402

IDENT = 'm5_p877be90ae19'
OUT = os.path.join(ROOT, 'evidence', 'm5-1-director-hotfix')
os.makedirs(OUT, exist_ok=True)
LOG = os.path.join(OUT, 'compile-render.log')
BASELINE = os.path.join(ROOT, 'v2', 'output', IDENT + '-director.mp4')


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def log(message):
    line = time.strftime('%Y-%m-%dT%H:%M:%S') + ' ' + str(message)
    print(line, flush=True)
    with open(LOG, 'a', encoding='utf-8', errors='replace') as handle:
        handle.write(line + '\n')


def write(name, payload):
    path = os.path.join(OUT, name)
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True, default=str)
        handle.write('\n')
    return path


def progress(value, info=None):
    log('progress ' + str(value) + '% ' + json.dumps(info or {}, ensure_ascii=False, sort_keys=True))


def main():
    with open(LOG, 'w', encoding='utf-8', errors='replace') as handle:
        handle.write('M5.1 Director Plan V2 forced compile/render\n')
    project = d.load_project(IDENT)
    if project is None:
        raise SystemExit('Director project not found')
    plan = d.read_json(os.path.join(d.project_dir(IDENT), 'plan.json'))
    mark = d.fingerprint(project, plan)
    baseline_before = {
        'exists': os.path.isfile(BASELINE),
        'bytes': os.path.getsize(BASELINE) if os.path.isfile(BASELINE) else None,
        'sha256': sha256(BASELINE) if os.path.isfile(BASELINE) else None,
    }
    log('plan fingerprint ' + mark)
    log('baseline before ' + json.dumps(baseline_before, sort_keys=True))

    compile_started = time.perf_counter()
    compile_result, compile_error = d.compile_project(
        IDENT, force=True, progress=progress, log=log, timeout=1800)
    compile_seconds = round(time.perf_counter() - compile_started, 3)
    compile_summary = dict(compile_result or {})
    compile_summary.pop('plan', None)
    write('compile-run.json', {
        'startedAt': time.strftime('%Y-%m-%dT%H:%M:%S'),
        'seconds': compile_seconds,
        'error': compile_error,
        'result': compile_summary,
    })
    log('compile seconds ' + str(compile_seconds) + ' error ' + str(compile_error))
    if compile_error or not (compile_result or {}).get('ok'):
        raise SystemExit('forced compile failed')
    if (compile_summary.get('sync') or {}).get('status') != 'PASS':
        raise SystemExit('audio sync is not PASS')

    render_started = time.perf_counter()
    render_result, render_error = d.render_project(
        IDENT, force=True, progress=progress, log=log)
    render_seconds = round(time.perf_counter() - render_started, 3)
    write('render-run.json', {
        'startedAt': time.strftime('%Y-%m-%dT%H:%M:%S'),
        'seconds': render_seconds,
        'error': render_error,
        'result': render_result or {},
    })
    log('render seconds ' + str(render_seconds) + ' error ' + str(render_error))
    if render_error or not (render_result or {}).get('ok'):
        raise SystemExit('forced render failed')

    output_rel = render_result['output']
    output_abs = os.path.join(ROOT, *output_rel.split('/'))
    current = {
        'path': output_rel,
        'exists': os.path.isfile(output_abs),
        'bytes': os.path.getsize(output_abs),
        'sha256': sha256(output_abs),
        'distinctFromBaseline': sha256(output_abs) != baseline_before['sha256'],
        'status': d.render_output_status(IDENT),
    }
    baseline_after = dict(baseline_before)
    if os.path.isfile(BASELINE):
        baseline_after = {
            'exists': True,
            'bytes': os.path.getsize(BASELINE),
            'sha256': sha256(BASELINE),
        }
    write('render-evidence.json', {
        'fingerprint': mark,
        'planName': plan.get('name'),
        'baseline': baseline_before,
        'baselineAfter': baseline_after,
        'current': current,
        'compileSeconds': compile_seconds,
        'renderSeconds': render_seconds,
    })
    shutil.copyfile(os.path.join(d.project_dir(IDENT), 'compile.json'),
                    os.path.join(OUT, 'compile.json'))
    shutil.copyfile(os.path.join(d.project_dir(IDENT), 'render.json'),
                    os.path.join(OUT, 'render.json'))
    shutil.copyfile(os.path.join(d.project_dir(IDENT), 'sync.json'),
                    os.path.join(OUT, 'sync.json'))
    log('current output ' + json.dumps(current, ensure_ascii=False, sort_keys=True))
    if not current['distinctFromBaseline'] or current['status'].get('status') != 'current':
        raise SystemExit('render is not a distinct, current MP4')


if __name__ == '__main__':
    main()

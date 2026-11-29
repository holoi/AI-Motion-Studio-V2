"""M5.2 internal timing probe (not a QA fixture, not a user Director plan).

Copies the saved M5.1 plan into a separate m5_2_* project so the new compiled
action retiming can be proven without touching M5.1 artifacts.  The copied plan
is labelled as an internal regression probe only.
"""

from __future__ import annotations

import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import v2_director as d  # noqa: E402

SOURCE = 'm5_p877be90ae19'
PROBE = 'm5_2_timing_probe'


def main():
    source = d.load_project(SOURCE)
    if source is None:
        raise SystemExit('source M5.1 project not found')
    plan = d.read_json(os.path.join(d.project_dir(SOURCE), 'plan.json'))
    if not isinstance(plan, dict):
        raise SystemExit('source plan not found')

    project = json.loads(json.dumps(source, ensure_ascii=False))
    project['id'] = PROBE
    project['name'] = 'M5.2 INTERNAL TIMING PROBE — derived from saved M5.1 plan; not a user plan'
    project['version'] = int(project.get('version') or 1) + 1
    project['updatedAt'] = d.utc_now()
    d.save_project(project)

    src_dir, dest_dir = d.project_dir(SOURCE), d.project_dir(PROBE)
    os.makedirs(os.path.join(dest_dir, 'audio'), exist_ok=True)
    for name in ('narration.json', 'context.json', 'instructions.md'):
        src = os.path.join(src_dir, name)
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(dest_dir, name))
    for name in ('final.mp3', 'final.srt'):
        src = os.path.join(src_dir, 'audio', name)
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(dest_dir, 'audio', name))

    probe_plan = json.loads(json.dumps(plan, ensure_ascii=False))
    probe_plan['projectId'] = PROBE
    probe_plan['name'] = 'M5.2 INTERNAL TIMING PROBE — QA artifact only'
    probe_plan['qaFixture'] = {
        'probe': True,
        'authoredBy': 'tools/m5_2_timing_probe.py',
        'notUserPlan': True,
        'purpose': 'compiled action retiming regression only',
    }
    d.write_json(os.path.join(dest_dir, 'plan.json'), probe_plan)

    verdict, error = d.validate_project_plan(PROBE, probe_plan, persist=True)
    if error or not verdict.get('ok'):
        raise SystemExit('probe plan invalid: ' + json.dumps(verdict, ensure_ascii=False)[:1200])

    result, error = d.compile_project(PROBE, probe_plan, force=True, timeout=1200,
                                      log=lambda text: print(text, flush=True))
    if error or not result.get('ok'):
        raise SystemExit('probe compile failed: ' + json.dumps(result or error, ensure_ascii=False)[:1600])

    out = os.path.join(ROOT, 'evidence', 'm5-2', 'timing-probe-compile.json')
    d.write_json(out, {
        'schemaVersion': 'm5-2-timing-probe/1',
        'sourceProject': SOURCE,
        'probeProject': PROBE,
        'note': 'Internal regression probe; not a QA fixture video and not a user Director JSON.',
        'compileVersion': result.get('compileVersion'),
        'fingerprint': result.get('fingerprint'),
        'syncStatus': (result.get('sync') or {}).get('status'),
        'warnings': result.get('warnings') or [],
        'scenes': [{
            'id': scene.get('id'),
            'compositionId': scene.get('compositionId'),
            'actionTargets': scene.get('actionTargets') or [],
            'actionTiming': scene.get('actionTiming') or [],
            'waits': scene.get('waits') or {},
            'history': scene.get('history') or [],
        } for scene in result.get('scenes') or []],
    })
    print(json.dumps({
        'report': os.path.relpath(out, ROOT).replace('\\', '/'),
        'compileVersion': result.get('compileVersion'),
        'warnings': result.get('warnings') or [],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

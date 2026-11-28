#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble the M5.1 Director hotfix report/QA from the new evidence only."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'evidence' / 'm5-1-director-hotfix'
DOCS = ROOT / 'docs'
QA = DOCS / 'qa'
IDENT = 'm5_p877be90ae19'
LEGACY = 'v2/output/' + IDENT + '-director.mp4'


def load(name):
    return json.loads((OUT / name).read_text(encoding='utf-8'))


def rel(path):
    return str(Path(path).resolve().relative_to(ROOT)).replace('\\', '/')


def action_slots(compile_result):
    found = []
    for scene in compile_result.get('scenes') or []:
        for slot in scene.get('slots') or []:
            if isinstance(slot, (list, tuple)) and len(slot) >= 2 and str(slot[0]) == 'event':
                value = str(slot[1])
                if value.startswith('action:'):
                    found.append({'scene': scene.get('id'), 'actionId': value.split(':', 1)[1]})
    return found


def main():
    render_evidence = load('render-evidence.json')
    compile_run = load('compile-run.json')
    render_run = load('render-run.json')
    compile_report = compile_run['result']
    render_report = render_run['result']
    plan = json.loads((ROOT / 'v2/data/director/projects' / IDENT / 'plan.json').read_text(encoding='utf-8'))
    timings = load('v2-action-timings.json')
    contact = load('contact-sheet.json')
    catalog = json.loads((ROOT / 'evidence/m5-action-catalog.json').read_text(encoding='utf-8'))
    ui = load('ui-qa.json')
    slots = action_slots(compile_report)

    checks = {
        'planIsSavedSourceOfTruth': plan.get('schemaVersion') == 'm4-director/1'
                                    and plan.get('projectId') == IDENT
                                    and 'V2' in str(plan.get('name') or ''),
        'planHasEightScenes': len(plan.get('scenes') or []) == 8,
        'planHasTenActions': sum(len(s.get('actions') or []) for s in plan['scenes']) == 10,
        'fingerprintStable': render_evidence['fingerprint'] == (render_report.get('revision') or {}).get('fingerprint')
                             == compile_report.get('fingerprint')
                             == render_report.get('outputRevision'),
        'forcedCompileOk': compile_run.get('error') is None and compile_report.get('ok') is True,
        'compileVersionBumped': compile_report.get('compileVersion') == 'm4-compile/4',
        'compiledActionSlotsTen': len(slots) == 10,
        'audioSyncPass': (compile_report.get('sync') or {}).get('status') == 'PASS',
        'forcedRenderOk': render_run.get('error') is None and render_report.get('ok') is True,
        'renderVersionBumped': render_report.get('renderVersion') == 'm4-render/3',
        'verifyOk': (render_report.get('verify') or {}).get('ok') is True,
        'currentStatus': render_evidence['current']['status'].get('status') == 'current',
        'outputDistinctFromBaseline': render_evidence['current']['distinctFromBaseline'] is True,
        'bytesAndHashMatch': render_evidence['current']['bytes'] == render_report.get('outputBytes')
                             and render_evidence['current']['sha256'] == render_report.get('outputSha256'),
        'framesMatch': (render_report.get('verify') or {}).get('videoFrames')
                       == (render_report.get('timeline') or {}).get('videoFrames'),
        'durationMatchesNarration': abs((render_report.get('verify') or {}).get('duration', 0)
                                        - plan.get('totalDuration', 0)) <= 0.02,
        'tenRuntimeTimingsMeasured': timings.get('ok') is True and timings.get('measuredCount') == 10
                                     and timings.get('failureCount') == 0,
        'contactSheetBuilt': contact['current']['path'] == render_evidence['current']['path']
                             and contact['current']['sha256'] == render_evidence['current']['sha256'],
        'noFalseVisualApproval': catalog['counts']['primaryQualification']['visual-approved'] == 0
                                 and catalog['counts']['explicitVisualApprovalRecords'] == 0,
        'uiHotfixPass': ui.get('ok') is True,
    }
    status = 'TECHNICAL_PASS' if all(checks.values()) else 'TECHNICAL_FAIL'

    qa = {
        'schemaVersion': 'm5-1-director-hotfix/1',
        'status': status,
        'visualReviewStatus': 'PENDING_USER',
        'userAcceptanceStatus': 'PENDING_USER',
        'scope': {
            'includes': ['Director revision/cache/download hotfix', 'Director Studio metadata layout',
                         'approval classification policy', 'forced compile/render of the saved V2 plan',
                         'real runtime timings', 'baseline-vs-V2 contact sheet'],
            'excludes': ['Milestone 6', 'new Director JSON', 'narration/voice regeneration',
                         'Character Runtime rewrite', 'Rig Engine change', 'SVG redesign',
                         'GSAP/HyperFrames replacement', 'new TTS', 'Voice Engine internals',
                         'TaoGiongDoc edit', 'validator loosening', 'assistant visual/user approval', 'push'],
        },
        'sourceOfTruth': {
            'plan': 'v2/data/director/projects/' + IDENT + '/plan.json',
            'planName': plan.get('name'),
            'contextRevision': plan.get('contextRevision'),
            'fingerprint': render_evidence['fingerprint'],
            'duration': plan.get('totalDuration'),
            'scenes': len(plan.get('scenes') or []),
            'actions': sum(len(s.get('actions') or []) for s in plan['scenes']),
        },
        'baseline': render_evidence['baseline'],
        'compile': {
            'seconds': render_evidence['compileSeconds'],
            'version': compile_report.get('compileVersion'),
            'fingerprint': compile_report.get('fingerprint'),
            'ok': compile_report.get('ok'),
            'scenes': len(compile_report.get('scenes') or []),
            'actionSlots': slots,
            'syncStatus': (compile_report.get('sync') or {}).get('status'),
            'evidence': [rel(OUT / 'compile-run.json'), rel(OUT / 'compile.json'), rel(OUT / 'sync.json')],
        },
        'render': {
            'seconds': render_evidence['renderSeconds'],
            'version': render_report.get('renderVersion'),
            'output': render_report.get('output'),
            'sha256': render_report.get('outputSha256'),
            'bytes': render_report.get('outputBytes'),
            'outputRevision': render_report.get('outputRevision'),
            'compileFingerprint': render_report.get('compileFingerprint'),
            'verify': render_report.get('verify'),
            'timelineStatus': (render_report.get('timeline') or {}).get('status'),
            'distinctFromBaseline': render_evidence['current']['distinctFromBaseline'],
            'status': render_evidence['current']['status'],
            'evidence': [rel(OUT / 'render-run.json'), rel(OUT / 'render.json'),
                         rel(OUT / 'render-evidence.json')],
        },
        'runtimeTimings': {
            'ok': timings['ok'],
            'taskCount': timings['taskCount'],
            'measuredCount': timings['measuredCount'],
            'failureCount': timings['failureCount'],
            'runtime': timings['source']['runtimeModule'],
            'gsap': timings['source']['gsapVersion'],
            'durationSource': timings['source']['durationSource'],
            'actions': [{'id': a['id'], 'action': a['action'], 'plannedAt': a['plannedAt'],
                         'plannedDurationSeconds': a['plannedDurationSeconds'],
                         'runtimeDurationSeconds': a['runtimeDurationSeconds'],
                         'runtimeEndOffsetSeconds': a['runtimeEndOffsetSeconds'],
                         'plannedRuntimeStartSeconds': a['plannedRuntimeStartSeconds'],
                         'plannedRuntimeEndSeconds': a['plannedRuntimeEndSeconds']}
                        for a in timings['actions']],
            'evidence': [rel(OUT / 'v2-timing-plan.json'), rel(OUT / 'v2-timing-browser-report.json'),
                         rel(OUT / 'v2-action-timings.json')],
        },
        'visualComparison': {
            'sheet': contact['sheet'],
            'size': contact['size'],
            'baseline': contact['baseline'],
            'current': contact['current'],
            'samples': contact['timestamps'],
            'evidence': [rel(OUT / 'contact-sheet.json'), contact['sheet']],
            'note': 'Frame comparison only; visual approval remains user-owned.',
        },
        'approvalPolicy': {
            'registry': 'v2/data/director/visual-approvals.json',
            'counts': catalog['counts']['primaryQualification'],
            'explicitVisualApprovalRecords': catalog['counts']['explicitVisualApprovalRecords'],
            'evidence': 'evidence/m5-action-catalog.json',
        },
        'ui': {
            'ok': ui['ok'],
            'apiChecks': ui['api']['checks'],
            'directorChecks': ui['director']['checks'],
            'renderChecks': ui['render']['checks'],
            'screenshots': [rel(OUT / 'director-hotfix.png'), rel(OUT / 'render-hotfix.png')],
            'evidence': rel(OUT / 'ui-qa.json'),
        },
        'checks': checks,
        'excludedEvidence': [
            'docs/M5_1_PRODUCTION_ANIMATION_QUALITY_REPORT.md (stale handoff result)',
            'docs/qa/m5-1-animation-quality.json (stale handoff result)',
            'v2/data/director/projects/' + IDENT + '/context.m5-1-production-animation-quality.json (stale handoff context)',
            LEGACY + ' (baseline only, not current render proof)',
        ],
    }
    QA.mkdir(parents=True, exist_ok=True)
    qa_path = QA / 'm5-1-director-hotfix.json'
    qa_path.write_text(json.dumps(qa, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    render = qa['render']
    verify = render['verify']
    lines = [
        '# M5.1 Director Hotfix — revision, stale render, approval and Plan V2 evidence',
        '',
        '## Status',
        '',
        f'- Technical checks: **{status}**',
        '- Visual review: **PENDING_USER**',
        '- User acceptance: **PENDING_USER**',
        '- No push. Any commit is local only.',
        '',
        '## Source of truth',
        '',
        f"- Saved plan: `{qa['sourceOfTruth']['plan']}`",
        f"- Name: **{qa['sourceOfTruth']['planName']}**",
        f"- contextRevision: `{qa['sourceOfTruth']['contextRevision']}`",
        f"- Fingerprint: `{qa['sourceOfTruth']['fingerprint']}`",
        f"- {qa['sourceOfTruth']['scenes']} scenes / {qa['sourceOfTruth']['actions']} actions / "
        f"{qa['sourceOfTruth']['duration']}s",
        '',
        'This report does not create, replace or rewrite a Director JSON. Narration and voice assets are unchanged.',
        '',
        '## Root causes fixed',
        '',
        '1. Render cache trusted only fingerprint/version/file existence and always wrote the fixed legacy MP4. '
        'It now requires a revision-scoped filename, matching compile fingerprint, version, actual SHA-256 and byte count.',
        '2. Compile cache trusted only the existence of `timings.json`. It now checks every compiled scene JSON, '
        'composition artifacts, per-scene report version/fingerprint and all eight scene boundaries; forced compile rebuilds all scenes.',
        '3. A fresh compile no longer leaves an old render marked valid: `render.json` is invalidated immediately and download listing '
        'only presents a byte-validated current MP4; the fixed legacy file is labelled as stale baseline.',
        '4. `243 visual-approved` came from free-text scanning that treated policy/report wording as approval. '
        'Approval now requires an explicit record in `v2/data/director/visual-approvals.json` with approver, time and per-entry target.',
        '5. Director Studio metadata chips/preview cards were allowed to stretch. They are now content-sized, wrap safely, '
        'and display plan name, revision, fingerprint, compile state and render status.',
        '',
        '## Forced compile and render evidence',
        '',
        f"- Forced compile: **{compile_report.get('ok')}** in {render_evidence['compileSeconds']}s · "
        f"`{compile_report.get('compileVersion')}` · {len(compile_report.get('scenes') or [])} scenes · "
        f"{len(slots)} compiled action slots · audio sync **{(compile_report.get('sync') or {}).get('status')}**",
        f"- Forced render: **{render_report.get('ok')}** in {render_evidence['renderSeconds']}s · "
        f"`{render_report.get('renderVersion')}`",
        f"- Current MP4: `{render_report.get('output')}`",
        f"- SHA-256: `{render_report.get('outputSha256')}`",
        f"- Bytes: `{render_report.get('outputBytes')}` · frames: `{verify.get('videoFrames')}` · "
        f"duration: `{verify.get('duration')}`s / expected `{verify.get('expected')}`s",
        f"- Distinct from baseline: **{render_evidence['current']['distinctFromBaseline']}**",
        f"- Baseline retained for comparison only: `{LEGACY}` "
        f"`{render_evidence['baseline']['sha256']}`",
        f"- Byte-level status: `{render_evidence['current']['status']['status']}`",
        '',
        '## Runtime timing of all 10 V2 actions',
        '',
        'Measured with the real runtime `VG.sequence()` through the existing browser harness; '
        '`durationHint` was recorded for comparison but never used as the measurement.',
        '',
        '| Action | Scene | At (s) | Runtime duration (s) | Runtime end (s) |',
        '|---|---|---:|---:|---:|',
    ]
    for action in qa['runtimeTimings']['actions']:
        lines.append(f"| `{action['id']}` · {action['action']} | {action['id'].split('_')[0]} | "
                     f"{action['plannedAt']:.3f} | {action['runtimeDurationSeconds']:.3f} | "
                     f"{action['plannedRuntimeEndSeconds']:.3f} |")
    lines += [
        '',
        f"- Runtime `{qa['runtimeTimings']['runtime']}` · GSAP `{qa['runtimeTimings']['gsap']}` · "
        f"{qa['runtimeTimings']['measuredCount']} measured / {qa['runtimeTimings']['failureCount']} failed",
        f"- Evidence: `{qa['runtimeTimings']['evidence'][2]}`",
        '',
        '## Visual comparison',
        '',
        f"- Contact sheet: `{qa['visualComparison']['sheet']}`",
        f"- Baseline: `{qa['visualComparison']['baseline']['path']}` "
        f"`{qa['visualComparison']['baseline']['sha256'][:16]}`",
        f"- Plan V2: `{qa['visualComparison']['current']['path']}` "
        f"`{qa['visualComparison']['current']['sha256'][:16]}`",
        f"- {len(qa['visualComparison']['samples'])} aligned timestamps; "
        f"{qa['visualComparison']['size']['width']}×{qa['visualComparison']['size']['height']} PNG",
        '- This is a frame comparison only. It does not grant visual approval or user acceptance.',
        '',
        '## Approval classification',
        '',
        f"- `runtime-verified`: {qa['approvalPolicy']['counts']['runtime-verified']}",
        f"- `visual-pending`: {qa['approvalPolicy']['counts']['visual-pending']}",
        f"- `visual-approved`: {qa['approvalPolicy']['counts']['visual-approved']}",
        f"- Explicit approval records: {qa['approvalPolicy']['explicitVisualApprovalRecords']}",
        '',
        '## UI verification',
        '',
        f"- Headless Chrome API/UI QA: **{'PASS' if ui['ok'] else 'FAIL'}**",
        f"- Director Studio: `{qa['ui']['screenshots'][0]}`",
        f"- Render Manager: `{qa['ui']['screenshots'][1]}`",
        f"- Current output listed, legacy MP4 labelled stale: "
        f"`{qa['ui']['apiChecks']['currentOutputListed']}` / `{qa['ui']['apiChecks']['legacyLabeledStale']}`",
        '',
        '## Check matrix',
        '',
        '| Check | Result |',
        '|---|---|',
    ]
    for name, value in checks.items():
        lines.append(f'| `{name}` | {"PASS" if value else "FAIL"} |')
    lines += [
        '',
        '## Evidence excluded from this hotfix',
        '',
    ]
    for item in qa['excludedEvidence']:
        lines.append(f'- `{item}`')
    lines += [
        '',
        '## Reproduce',
        '',
        '```powershell',
        '.venv\\Scripts\\python.exe tools/m5_action_catalog.py report --out evidence/m5-action-catalog.json',
        '.venv\\Scripts\\python.exe evidence/m5-1-director-hotfix/run_director_v2.py',
        '.venv\\Scripts\\python.exe evidence/m5-1-director-hotfix/run_v2_timing.py',
        '.venv\\Scripts\\python.exe evidence/m5-1-director-hotfix/make_contact_sheet.py',
        '.venv\\Scripts\\python.exe evidence/m5-1-director-hotfix/run_ui_qa.py',
        '.venv\\Scripts\\python.exe evidence/m5-1-director-hotfix/make_report.py',
        '```',
        '',
        f'Machine-readable result: `{rel(qa_path)}`',
        '',
    ]
    report_path = DOCS / 'M5_1_DIRECTOR_HOTFIX_REPORT.md'
    report_path.write_text('\n'.join(lines), encoding='utf-8')
    print(status + ' → ' + rel(qa_path) + ' + ' + rel(report_path))
    if status != 'TECHNICAL_PASS':
        raise SystemExit('one or more hotfix checks failed')


if __name__ == '__main__':
    main()

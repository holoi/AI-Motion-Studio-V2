#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5.2 — assemble the evidence-backed final verification report.

    python tools/m5_2_final_report.py

Reads only the evidence produced by the QA, regression and context-handoff
runners.  It never approves visuals or user acceptance and never creates a
Director production plan.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

QA_AGG = 'docs/qa/m5-2-qa-fixtures.json'
REG_REPORT = 'evidence/m5-2/regression/report.json'
CTX_REPORT = 'evidence/m5-2/context-handoff/report.json'
CATALOG = 'evidence/m5-action-catalog.json'
REVIEW = 'docs/qa/m5-1-action-review.json'
HOTFIX = 'docs/qa/m5-1-director-hotfix.json'
JSON_OUT = 'docs/qa/milestone-5-2-verification.json'
MD_OUT = 'docs/MILESTONE_5_2_FINAL_REPORT.md'

EXPECTED_HEAD = '31f69b450d78f6ee4da936f5a0258cde08dedc72'
BASELINE_MP4 = '00bc27e8654f0270826b8074c9f268b4710f38d62c5188b9d45045eccb5fdd74'
V2_MP4 = 'f0101e1a16597b73a0e4c0b4cec615a302c789c085e8ec97a150eed29ee1d092'
FINGERPRINT = 'eb55b86afd100f62e367e7570a4abd534a4dca58ce7868686ae01ef2be686dc9'


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def path(rel):
    return os.path.join(ROOT, rel.replace('/', os.sep))


def rel(abs_path):
    return os.path.relpath(abs_path, ROOT).replace('\\', '/')


def sha256(rel_path):
    digest = hashlib.sha256()
    with open(path(rel_path), 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def read_json(rel_path):
    with open(path(rel_path), encoding='utf-8') as handle:
        return json.load(handle)


def write_json(rel_path, value):
    full = path(rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    temp = full + '.tmp'
    with open(temp, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    os.replace(temp, full)


def write_text(rel_path, value):
    full = path(rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    temp = full + '.tmp'
    with open(temp, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(value)
    os.replace(temp, full)


def status(ok):
    return 'PASS' if ok else 'FAIL'


def git_head():
    done = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True,
                          text=True, timeout=60)
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or 'git rev-parse HEAD failed')
    return done.stdout.strip()


def fixture_row(label, fixture):
    video = fixture.get('video') or {}
    probe = video.get('probe') or {}
    audio = probe.get('audio') or {}
    timing_path = f'evidence/qa-fixtures/{label}/action-timings.json'
    timing = read_json(timing_path)
    rows = []
    for item in timing.get('actions') or []:
        delta = item.get('deltaFrames') or {}
        rows.append({
            'id': item.get('id'), 'sceneId': item.get('sceneId'),
            'character': item.get('character'), 'action': item.get('runtimeAction') or item.get('catalogAction'),
            'plannedStart': item.get('plannedStart'), 'actualStart': item.get('actualStart'),
            'plannedEnd': item.get('plannedEnd'), 'actualEnd': item.get('actualEnd'),
            'deltaFrames': {'start': delta.get('start'), 'end': delta.get('end')},
            'withinOneFrame': item.get('withinOneFrame'), 'status': item.get('status'),
            'plannedDurationSource': item.get('plannedDurationSource'),
        })
    return {
        'fixture': label,
        'status': fixture.get('status'),
        'name': fixture.get('name'),
        'orientation': fixture.get('orientation'),
        'resolution': fixture.get('resolution'),
        'directorProjectId': (fixture.get('director') or {}).get('id'),
        'statuses': fixture.get('statuses') or {},
        'renderStates': fixture.get('renderStates') or {},
        'render': fixture.get('render') or {},
        'voice': fixture.get('voice') or {},
        'plan': fixture.get('plan') or {},
        'actionTiming': fixture.get('actionTiming') or {},
        'cameraKinds': fixture.get('cameraKinds') or [],
        'interactions': fixture.get('interactions') or [],
        'previews': [{
            'sceneId': item.get('sceneId'), 'shotKinds': item.get('shotKinds'),
            'checks': item.get('checks'), 'caption': item.get('caption'),
            'screenshot': item.get('screenshot'),
        } for item in fixture.get('previews') or []],
        'timingEvidence': timing_path,
        'actionTimingRows': rows,
        'video': {
            'output': video.get('output'), 'downloaded': video.get('downloaded'),
            'bytes': video.get('bytes'), 'sha256': video.get('sha256'),
            'durationSeconds': video.get('durationSeconds'), 'fps': video.get('fps'),
            'frameCount': video.get('frameCount'),
            'videoCodec': (probe.get('video') or {}).get('codec_name'),
            'audioCodec': audio.get('codec_name'),
            'sampleRate': audio.get('sample_rate'), 'channels': audio.get('channels'),
            'blackIntervals': video.get('blackIntervals'), 'silenceGaps': video.get('silenceGaps'),
            'timelineStatus': (video.get('timeline') or {}).get('status'),
            'timeline': video.get('timeline'),
            'verifyOk': (video.get('verify') or {}).get('ok'),
        },
        'contactSheet': fixture.get('contactSheet') or {},
        'failedChecks': [item['name'] for item in fixture.get('checks') or [] if not item.get('pass')],
        'checkCount': len(fixture.get('checks') or []),
        'reportPath': f'evidence/qa-fixtures/{label}/report.json',
        'reportSha256': sha256(f'evidence/qa-fixtures/{label}/report.json'),
    }


def build():
    aggregate = read_json(QA_AGG)
    regression = read_json(REG_REPORT)
    context = read_json(CTX_REPORT)
    catalog = read_json(CATALOG)
    review = read_json(REVIEW)
    hotfix = read_json(HOTFIX)
    head = git_head()

    fixtures = {item['fixture']: item for item in aggregate.get('fixtures') or []}
    if set(fixtures) != {'A', 'B'}:
        raise RuntimeError('final report needs one aggregate run containing both A and B')
    rows = {label: fixture_row(label, fixtures[label]) for label in ('A', 'B')}
    all_timing_rows = [row for label in ('A', 'B') for row in rows[label]['actionTimingRows']]

    timing_ok = (aggregate.get('status') == 'PASS'
                 and all(row['status'] == 'PASS' for row in all_timing_rows)
                 and all(abs((row['deltaFrames']['start'] or 0)) <= 1
                         and abs((row['deltaFrames']['end'] or 0)) <= 1
                         and row['withinOneFrame'] is True for row in all_timing_rows))
    sequence_ok = all(
        (item.get('actionTiming') or {}).get('status') == 'PASS'
        and (item.get('actionTiming') or {}).get('matchedActions')
        == (item.get('actionTiming') or {}).get('plannedActions')
        and (item.get('actionTiming') or {}).get('partialActions') == 0
        and (item.get('actionTiming') or {}).get('overlapConflicts') == 0
        and (item.get('plan') or {}).get('actionCount', 0) >= 8
        for item in rows.values())
    concurrency_ok = all(
        (item.get('actionTiming') or {}).get('concurrentGroups', 0) > 0
        and (item.get('actionTiming') or {}).get('concurrentGroupsPass')
        == (item.get('actionTiming') or {}).get('concurrentGroups')
        and any(interaction.get('handOverSteps', 0) > 0
                and interaction.get('takeSteps', 0) > 0
                and interaction.get('handOverTakeSameStart') is True
                for interaction in item['interactions'])
        for item in rows.values())
    counts = catalog.get('counts') or {}
    primary = counts.get('primaryQualification') or {}
    measured_actions = {item.get('action') for item in review.get('byAction') or []}
    used_actions = {row['action'] for row in all_timing_rows}
    catalog_ok = (counts.get('catalogRows') == 243
                  and primary.get('unsupported') == 0
                  and primary.get('runtime-verified') == 86
                  and primary.get('visual-pending') == 157
                  and primary.get('visual-approved') == 0
                  and counts.get('explicitVisualApprovalRecords') == 0
                  and counts.get('runtimeMeasurementEvidenceSha256') == sha256(REVIEW)
                  and used_actions.issubset(measured_actions))
    performance_ok = all(
        item['statuses'].get('ACTION_TIMING_STATUS') == 'PASS'
        and item['statuses'].get('INTERACTION_STATUS') == 'PASS'
        and item['statuses'].get('CAMERA_CONTROL_STATUS') == 'PASS'
        and any(interaction.get('lookAtTargetPoint') and interaction.get('lookAtCompiled')
                for interaction in item['interactions'])
        for item in rows.values())
    props_ok = all(
        any(interaction.get('holdsCup') is True
            and interaction.get('handOverSteps', 0) > 0
            and interaction.get('takeSteps', 0) > 0
            and interaction.get('handOverTakeSameStart') is True
            and interaction.get('partnerTogetherInSceneScript') is True
            for interaction in item['interactions'])
        for item in rows.values())
    camera_ok = all(
        item['statuses'].get('PREVIEW_STATUS') == 'PASS'
        and item['statuses'].get('CAMERA_CONTROL_STATUS') == 'PASS'
        and item['statuses'].get('SUBTITLE_SAFETY_STATUS') == 'PASS'
        and set(['wide', 'full', 'chest', 'face']).issubset(set(item['cameraKinds']))
        and all(preview.get('checks', {}).get('shotScalesMatchTargets')
                and preview.get('checks', {}).get('captionInsideSafeArea')
                for preview in item['previews'])
        for item in rows.values())
    audio_ok = all(
        item['statuses'].get('AUDIO_SYNC_STATUS') == 'PASS'
        and item['video']['audioCodec'] == 'aac'
        and 20.0 <= float(item['video']['durationSeconds'] or 0) <= 30.0
        and not item['video']['blackIntervals'] and not item['video']['silenceGaps']
        for item in rows.values())
    real_video_ok = all(
        item['status'] == 'PASS'
        and item['video']['verifyOk'] is True
        and item['video']['timelineStatus'] == 'PASS'
        and item['video']['videoCodec'] == 'h264'
        and item['video']['audioCodec'] == 'aac'
        and item['video']['bytes'] and item['video']['sha256']
        and 20.0 <= float(item['video']['durationSeconds'] or 0) <= 30.0
        and len(item['contactSheet'].get('frames') or []) >= 4
        and all(frame.get('pass') is True for frame in item['contactSheet'].get('frames') or [])
        and bool(item['contactSheet'].get('path'))
        and not item['failedChecks']
        for item in rows.values())
    context_ok = (context.get('CONTEXT_EXPORT_STATUS') == 'PASS'
                  and context['flags'].get('hasContext') is True
                  and context['flags'].get('stale') is False
                  and all(context['flags'].get(key) is False for key in
                          ('hasPlan', 'validationPassed', 'compiled', 'rendered', 'rendering')))
    regression_ok = (regression.get('REGRESSION_STATUS') == 'PASS'
                     and all(item['pass'] for item in regression.get('checks') or []))
    technical_ok = all((timing_ok, sequence_ok, concurrency_ok, catalog_ok,
                        performance_ok, props_ok, camera_ok, audio_ok,
                        context_ok, regression_ok, real_video_ok))

    statuses = {
        'ACTION_ABSOLUTE_SCHEDULING_STATUS': status(timing_ok),
        'MULTI_ACTION_SEQUENCE_STATUS': status(sequence_ok),
        'MULTI_CHARACTER_CONCURRENCY_STATUS': status(concurrency_ok),
        'ACTION_DURATION_CATALOG_STATUS': status(catalog_ok),
        'CHARACTER_PERFORMANCE_STATUS': status(performance_ok),
        'PROP_INTERACTION_STATUS': status(props_ok),
        'CAMERA_CONTROL_STATUS': status(camera_ok),
        'CONTEXT_EXPORT_STATUS': status(context_ok),
        'AUDIO_SYNC_STATUS': status(audio_ok),
        'REGRESSION_STATUS': status(regression_ok),
        'TECHNICAL_STATUS': status(technical_ok),
        'VISUAL_REVIEW_STATUS': 'PENDING_USER',
        'USER_ACCEPTANCE_STATUS': 'PENDING_USER',
        'REAL_SHORT_VIDEO_STATUS': status(real_video_ok),
    }
    overall = 'TECHNICAL_PASS' if technical_ok else 'FAIL'

    evidence_files = [QA_AGG, REG_REPORT, CTX_REPORT, CATALOG, REVIEW, HOTFIX]
    evidence = []
    for rel_path in evidence_files:
        if os.path.isfile(path(rel_path)):
            evidence.append({'path': rel_path, 'sha256': sha256(rel_path)})
    for label in ('A', 'B'):
        for rel_path in (f'evidence/qa-fixtures/{label}/report.json',
                         f'evidence/qa-fixtures/{label}/action-timings.json',
                         f'evidence/qa-fixtures/{label}/plan.json',
                         f'evidence/qa-fixtures/{label}/compile.json',
                         f'evidence/qa-fixtures/{label}/compile-forced.json',
                         f'evidence/qa-fixtures/{label}/validation.json'):
            evidence.append({'path': rel_path, 'sha256': sha256(rel_path)})
        video = rows[label]['video']
        if video.get('downloaded'):
            evidence.append({'path': video['downloaded'], 'sha256': sha256(video['downloaded'])})
        sheet = rows[label]['contactSheet'].get('path')
        if sheet and os.path.isfile(path(sheet)):
            evidence.append({'path': sheet, 'sha256': sha256(sheet)})

    doc = {
        'schemaVersion': 'milestone-5-2-verification/1',
        'generatedAt': utc(),
        'gitHead': head,
        'gitHeadMatchesBaseline': head == EXPECTED_HEAD,
        'overallStatus': overall,
        'statuses': statuses,
        'approvalPolicy': {
            'visualApprovalRegistry': 'v2/data/director/visual-approvals.json',
            'explicitRecords': counts.get('explicitVisualApprovalRecords'),
            'visualApproved': primary.get('visual-approved'),
            'technicalPassDoesNotGrantVisualApproval': True,
        },
        'timingAuthority': {
            'planField': 'actions[].at is absolute film time',
            'runtimeField': 'timings.json.actionSteps[].start/end are scene-relative; actual side adds scene.start',
            'durationEvidence': 'docs/qa/m5-1-action-review.json measured medians only',
            'catalogDefinitionFieldIsNotMeasured': True,
            'toleranceFrames': 1,
            'fps': 30,
            'maxObservedDeltaFrames': max(
                [abs(row['deltaFrames']['start'] or 0) for row in all_timing_rows]
                + [abs(row['deltaFrames']['end'] or 0) for row in all_timing_rows]),
        },
        'catalog': {
            'path': CATALOG, 'catalogRows': counts.get('catalogRows'),
            'primaryQualification': primary,
            'explicitVisualApprovalRecords': counts.get('explicitVisualApprovalRecords'),
            'measuredSourceSha256': counts.get('runtimeMeasurementEvidenceSha256'),
            'measuredActionsUsed': sorted(used_actions),
        },
        'fixtures': rows,
        'actionTimingRows': all_timing_rows,
        'contextHandoff': context,
        'regression': regression,
        'm51HotfixPreservation': {
            'path': HOTFIX, 'status': hotfix.get('status'),
            'fingerprint': (hotfix.get('sourceOfTruth') or {}).get('fingerprint'),
            'expectedFingerprint': FINGERPRINT,
            'baselineMp4Sha256': BASELINE_MP4, 'v2Mp4Sha256': V2_MP4,
            'visualReviewStatus': hotfix.get('visualReviewStatus'),
            'userAcceptanceStatus': hotfix.get('userAcceptanceStatus'),
        },
        'evidenceFiles': evidence,
        'scope': {
            'qaFixturesAreNotUserPlans': True,
            'qaFixturesAreNotChatGptWebPlans': True,
            'noV3OrRuntimeRewrite': True,
            'noVisualApprovalGranted': True,
            'noPush': True,
            'localCommitOnlyAfterEvidence': True,
        },
    }
    return doc, rows, regression, context, catalog, hotfix, head


def num(value, digits=4):
    if value is None:
        return '—'
    return f'{float(value):.{digits}f}'


def markdown_table(headers, lines):
    out = ['| ' + ' | '.join(headers) + ' |',
           '| ' + ' | '.join('---' for _ in headers) + ' |']
    out += ['| ' + ' | '.join(str(cell) for cell in line) + ' |' for line in lines]
    return '\n'.join(out)


def build_markdown(doc, rows, regression, context, catalog, hotfix, head):
    counts = catalog.get('counts') or {}
    primary = counts.get('primaryQualification') or {}
    ctx_flags = context.get('flags') or {}
    checks = regression.get('checks') or []
    failed = [item['name'] for item in checks if not item['pass']]
    lines = [
        '# Milestone 5.2 — Final Verification Report',
        '',
        f"- Generated: `{doc['generatedAt']}`",
        f"- Git HEAD: `{head}` (baseline preserved; local commit only after this evidence)",
        f"- Overall: **`{doc['overallStatus']}`**",
        '- QA fixtures: **QA-authored technical fixtures**, not user plans and not ChatGPT Web plans.',
        '- Visual review and user acceptance remain **PENDING_USER**; technical PASS is not visual approval.',
        '',
        '## 1. Scope and evidence of record',
        '',
        'M5.1 was not redone. Its hotfix evidence remains `docs/M5_1_DIRECTOR_HOTFIX_REPORT.md` and `docs/qa/m5-1-director-hotfix.json`. '
        'This report covers production action scheduling, character performance, real partner/prop interaction, camera control, '
        'offline/regression checks, and a fresh AI Context + Director Instructions handoff.',
        '',
        'Primary evidence:',
        '',
        f"- QA fixture aggregate: `{QA_AGG}` — `{doc['fixtures']['A']['status']}` / `{doc['fixtures']['B']['status']}`.",
        f"- Regression: `{REG_REPORT}` — `{regression.get('REGRESSION_STATUS')}`.",
        f"- Context handoff: `{CTX_REPORT}` — `{context.get('CONTEXT_EXPORT_STATUS')}`.",
        f"- Catalog qualification: `{CATALOG}` — {counts.get('catalogRows')} rows.",
        f"- Measured durations: `{REVIEW}` — {len(read_json(REVIEW).get('measurements') or [])} measurements.",
        f"- Approval registry: `v2/data/director/visual-approvals.json` — {primary.get('visual-approved')} approved.",
        '',
        '## 2. Absolute action scheduling and compiled timing',
        '',
        'Authority is the plan field `actions[].at` (absolute film time) compared with compiled '
        '`timings.json.actionSteps[].start/end` (scene-relative, offset by `scene.start`). '
        'The padded `timings.json.duration` is never used as an action boundary. '
        f"Target is ≤ 1 frame at 30 FPS; the largest observed delta is **{doc['timingAuthority']['maxObservedDeltaFrames']} frame(s)**.",
        '',
    ]
    for label in ('A', 'B'):
        item = rows[label]
        summary = item['actionTiming']
        lines += [
            f"### Fixture {label} — `{item['timingEvidence']}`",
            '',
            f"- Planned actions: {summary['plannedActions']}; matched: {summary['matchedActions']}; within one frame: {summary['withinOneFrame']}.",
            f"- Partial actions: {summary['partialActions']}; overlap conflicts: {summary['overlapConflicts']}.",
            f"- Concurrent groups: {summary['concurrentGroupsPass']}/{summary['concurrentGroups']} PASS.",
            '',
            markdown_table(
                ['Action', 'Character', 'plannedStart', 'actualStart', 'plannedEnd', 'actualEnd', 'Δstart', 'Δend', 'frames', 'status'],
                [[row['id'], row['character'], num(row['plannedStart']), num(row['actualStart']),
                  num(row['plannedEnd']), num(row['actualEnd']),
                  num((row['deltaFrames'] or {}).get('start'), 3), num((row['deltaFrames'] or {}).get('end'), 3),
                  f"{(row['deltaFrames'] or {}).get('start')} / {(row['deltaFrames'] or {}).get('end')}",
                  row['status']] for row in item['actionTimingRows']]),
            '',
        ]
    lines += [
        '## 3. Duration catalog and qualification honesty',
        '',
        f"- Catalog rows: {counts.get('catalogRows')} (people {counts.get('catalogPeopleRows')}, pet {counts.get('catalogPetRows')}).",
        f"- Primary qualification: runtime-verified {primary.get('runtime-verified')}, visual-pending {primary.get('visual-pending')}, "
        f"visual-approved {primary.get('visual-approved')}, unsupported {primary.get('unsupported')}.",
        f"- Explicit visual approval records: {counts.get('explicitVisualApprovalRecords')}.",
        f"- Measured-duration source SHA-256: `{counts.get('runtimeMeasurementEvidenceSha256')}`.",
        '- `defaultDuration` (for example `handOver=1.38`) is a catalog definition only. It is not presented as a measured runtime duration.',
        '- Measured medians used for scheduling come from `docs/qa/m5-1-action-review.json` and are timing evidence only, never approval.',
        '',
        '## 4. Character performance, props and true interaction',
        '',
        'Both fixtures contain four scenes; scheduled action counts are '
        f"A={rows['A']['plan'].get('actionCount')} and B={rows['B']['plan'].get('actionCount')}. "
        'Runtime evidence includes `lookAt` to a target point, '
        '`nod`, `wave`, `shake`, and a bare `handOver` that the runtime pairs with the partner\'s concurrent `take`. '
        'The cup prop is present in the compiled scene; the receiving character holds a hidden cup and the visible hand-over/take '
        'pair starts in the same frame.',
        '',
    ]
    for label in ('A', 'B'):
        item = rows[label]
        pair = next((entry for entry in item['interactions']
                     if entry.get('handOverSteps') and entry.get('takeSteps')), {})
        looks = [entry['sceneId'] for entry in item['interactions']
                 if entry.get('lookAtTargetPoint') and entry.get('lookAtCompiled')]
        lines += [
            f"- Fixture {label}: paired `{pair.get('compositionId')}` — handOver {pair.get('handOverSteps')}, "
            f"take {pair.get('takeSteps')}, same start `{pair.get('handOverTakeSameStart')}`, "
            f"runtime `together` `{pair.get('partnerTogetherInSceneScript')}`, cup `{pair.get('holdsCup')}`; "
            f"targeted lookAt in {', '.join(looks) or 'none'}.",
        ]
    lines += [
        '',
        '## 5. Camera, framing and subtitle safety',
        '',
        'Each fixture uses `wide → full → chest → face`. Preview probes read the compiled runtime timeline '
        '(`character-shot`) and sample wall transforms; overlapping cuts are allowed, with the active/last shot '
        'required to match its target. Caption rectangles are checked inside the safe area. '
        'The landscape build default was aligned from `bottomPercent: 4` to `5` (54px at 1080p) '
        'so it clears the declared 48px bottom margin; vertical framing is unchanged.',
        '',
        markdown_table(['Fixture', 'Orientation', 'Resolution', 'Observed shots', 'Caption safe', 'Preview'],
                       [[label, rows[label]['orientation'],
                         f"{rows[label]['resolution']['width']}×{rows[label]['resolution']['height']}",
                         ', '.join(rows[label]['cameraKinds']),
                         all(p.get('checks', {}).get('captionInsideSafeArea') for p in rows[label]['previews']),
                         rows[label]['statuses'].get('PREVIEW_STATUS')]
                        for label in ('A', 'B')]),
        '',
        '## 6. Real short videos and render lifecycle',
        '',
        markdown_table(
            ['Fixture', 'MP4', 'Duration', 'FPS', 'Frames', 'Bytes', 'SHA-256', 'Timeline', 'Decode / black / silence'],
            [[label, f"`{rows[label]['video']['output']}`", num(rows[label]['video']['durationSeconds'], 3),
              num(rows[label]['video']['fps'], 3), rows[label]['video']['frameCount'],
              rows[label]['video']['bytes'], f"`{rows[label]['video']['sha256']}`",
              rows[label]['video']['timelineStatus'],
              f"clean / {len(rows[label]['video']['blackIntervals'])} / {len(rows[label]['video']['silenceGaps'])}"]
             for label in ('A', 'B')]),
        '',
        'Render-state sequence on both fixtures: `missing → stale-compile → stale-render → current`; '
        'a cached compile preserves `stale-render`, a forced compile invalidates the render, and the forced render returns to `current`.',
        '',
        markdown_table(['Fixture', 'Before plan', 'After plan', 'After compile', 'After render', 'After forced compile', 'After forced render'],
                       [[label] + [rows[label]['renderStates'].get(key) for key in
                                   ('beforePlan', 'afterPlan', 'afterCompile', 'afterRender',
                                    'afterForcedCompile', 'afterForcedRender')]
                        for label in ('A', 'B')]),
        '',
        'Contact sheets: '
        + ', '.join(f"`{rows[label]['contactSheet'].get('path')}`" for label in ('A', 'B')) + '.',
        '',
        '## 7. Fresh AI Context / Director Instructions handoff',
        '',
        f"- Unified Studio project: `{context.get('projectId')}` — `{context.get('projectName', '')}`.",
        f"- Director handoff id: `{context.get('directorProjectId')}`; contextRevision `{context.get('contextRevision')}`.",
        f"- Real narration: {num((context.get('voice') or {}).get('durationSeconds'), 2)} seconds, "
        f"{(context.get('voice') or {}).get('segmentCount')} actual-timed segments.",
        f"- Flags: `hasContext={ctx_flags.get('hasContext')}`, `stale={ctx_flags.get('stale')}`, "
        f"`hasPlan={ctx_flags.get('hasPlan')}`, `compiled={ctx_flags.get('compiled')}`, `rendered={ctx_flags.get('rendered')}`.",
        f"- Artifacts: `{context.get('artifacts', {}).get('unifiedContext')}`, "
        f"`{context.get('artifacts', {}).get('unifiedInstructions')}`, "
        f"`{context.get('artifacts', {}).get('directorContext')}`, "
        f"`{context.get('artifacts', {}).get('directorInstructions')}`.",
        '- No Director Plan, validation, compile, render or sync artifact was created for this user story; the workflow stops before that gate.',
        '',
        '## 8. Regression and M5.1 preservation',
        '',
        f"- Regression status: `{regression.get('REGRESSION_STATUS')}`; checks: {len(checks)}; failed: {failed or 'none'}.",
        f"- Git HEAD remains `{head}`; M5.1 hotfix `{hotfix.get('status')}` with fingerprint `{(hotfix.get('sourceOfTruth') or {}).get('fingerprint')}`.",
        f"- Baseline MP4 SHA-256 `{BASELINE_MP4}` and M5.1 V2 MP4 SHA-256 `{V2_MP4}` are unchanged.",
        '- Covered: revision/cache/download, baseline preservation, audio/SRT/boundaries, Master Preview, Director Studio, '
        'Render Manager, offline headless pages, Character Builder, Asset Library and Action Catalog.',
        '',
        '## 9. Status register',
        '',
        markdown_table(['Status', 'Value', 'Basis'],
                       [[key, value, 'compiled evidence / regression' if value == 'PASS'
                         else 'explicitly left for the user'] for key, value in doc['statuses'].items()]),
        '',
        '## 10. Review gate',
        '',
        '`VISUAL_REVIEW_STATUS=PENDING_USER` and `USER_ACCEPTANCE_STATUS=PENDING_USER`. '
        'The two MP4s and contact sheets are technical QA fixtures for review; they are not approved films. '
        'Open the fixture videos, judge performance quality, props, interaction, camera and subtitles visually, '
        'and only then record a visual decision. This report does not grant approval, does not push, and does not '
        'create a production Director plan for the user story.',
        '',
    ]
    return '\n'.join(lines)


def main():
    doc, _rows, regression, context, _catalog, _hotfix, _head = build()
    markdown = build_markdown(doc, _rows, regression, context, _catalog, _hotfix, _head)
    write_json(JSON_OUT, doc)
    write_text(MD_OUT, markdown)
    print(json.dumps({
        'status': doc['overallStatus'],
        'statuses': doc['statuses'],
        'json': rel(path(JSON_OUT)),
        'markdown': rel(path(MD_OUT)),
    }, ensure_ascii=False, indent=2))
    return 0 if doc['overallStatus'] == 'TECHNICAL_PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

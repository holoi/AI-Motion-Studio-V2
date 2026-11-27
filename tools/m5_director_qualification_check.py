#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 5 QA: Director qualification overlay stays read-only and honest.

    python tools/m5_director_qualification_check.py

The check reads M4 artifacts only.  It never calls validate/compile with
persistence and never edits Character Runtime, Rig Engine, SVG/GSAP, TTS,
Blender/MoCap, upstream sources or M0-M4 evidence.
"""

import hashlib
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

import m5_action_catalog
import v2_director

EVIDENCE = os.path.join(ROOT, 'evidence', 'm5-action-catalog.json')
REPORT = os.path.join(ROOT, 'docs', 'qa', 'm5-director-qualification.json')
PROJECT_ID = 'm4-story'


def sha(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def main():
    checks = []

    def check(name, ok, detail=''):
        checks.append({'name': name, 'pass': bool(ok), 'detail': str(detail)[:400]})

    evidence = json.load(open(EVIDENCE, encoding='utf-8'))
    report = m5_action_catalog.build_report()
    digest = report.get('sourceManifestDigest')
    check('evidenceDigestMatchesFreshReport', digest == evidence.get('sourceManifestDigest'),
          {'evidence': evidence.get('sourceManifestDigest'), 'fresh': digest})

    project = v2_director.read_json(os.path.join(v2_director.PROJECTS, PROJECT_ID + '.json'))
    context = v2_director.context_for(project or {})
    check('m4ContextVersionUnchanged', context.get('contextVersion') == v2_director.CONTEXT_VERSION,
          context.get('contextVersion'))
    overlay = context.get('actionQualification') or {}
    expected = (evidence.get('counts') or {}).get('primaryQualification') or {}
    check('contextCountsMatchCatalogEvidence', overlay.get('counts') == expected,
          {'context': overlay.get('counts'), 'evidence': expected})
    check('contextDigestMatchesCatalogEvidence', overlay.get('sourceDigest') == evidence.get('sourceManifestDigest'),
          overlay.get('sourceDigest'))

    items = (context.get('actions') or {}).get('items') or []
    expected_people = (evidence.get('counts') or {}).get('catalogPeopleRows')
    check('peopleActionsEnriched', len(items) == expected_people,
          {'items': len(items), 'expected': expected_people})
    check('everyActionHasQualificationFields', all(
        isinstance(item, dict)
        and item.get('catalogEntryId')
        and item.get('qualificationSource') == 'tools/m5_action_catalog.py'
        and item.get('runtimeQualification')
        and item.get('primaryQualification')
        and item.get('visualStatus')
        and isinstance(item.get('explicitVisualApproval'), bool)
        and item.get('durationHintIsMeasured') is False
        for item in items), len(items))
    check('noAutomaticVisualSignOff', not any(
        item.get('explicitVisualApproval') for item in items if isinstance(item, dict)),
          sum(1 for item in items if isinstance(item, dict) and item.get('explicitVisualApproval')))

    by_id = {item.get('id'): item for item in items if isinstance(item, dict)}
    plan_path = os.path.join(v2_director.PROJECTS, PROJECT_ID, 'plan.json')
    validation_path = os.path.join(v2_director.PROJECTS, PROJECT_ID, 'validation.json')
    plan = v2_director.read_json(plan_path) or {}
    used = sorted({action.get('action') for scene in plan.get('scenes') or []
                   for action in (scene.get('actions') or []) if isinstance(action, dict) and action.get('action')})
    check('planActionsAreKnown', bool(used) and all(name in by_id for name in used), used)
    check('planActionsNotVisuallySignedOff', all(
        by_id.get(name, {}).get('primaryQualification') != v2_director.APPROVED_TIER for name in used), used)

    compile_report = v2_director.read_json(os.path.join(v2_director.PROJECTS, PROJECT_ID, 'compile.json'), {}) or {}
    compiled_plan = compile_report.get('plan') or {}
    compiled_actions = sorted({action.get('action') for scene in compiled_plan.get('scenes') or []
                               for action in (scene.get('actions') or []) if isinstance(action, dict) and action.get('action')})
    check('compiledActionsUseSameCatalog', bool(compiled_actions)
          and all(name in by_id for name in compiled_actions)
          and all(by_id[name]['qualificationSourceDigest'] == evidence.get('sourceManifestDigest')
                  for name in compiled_actions), compiled_actions)
    check('compiledActionsNotVisuallySignedOff', all(
        by_id.get(name, {}).get('primaryQualification') != v2_director.APPROVED_TIER for name in compiled_actions),
          compiled_actions)

    before = {path: sha(path) for path in (plan_path, validation_path)}
    verdict, error = v2_director.validate_project_plan(PROJECT_ID, plan, persist=False)
    after = {path: sha(path) for path in (plan_path, validation_path)}
    check('validatorStillAcceptsM4Plan', bool(verdict and verdict.get('ok')) and not error,
          {'ok': (verdict or {}).get('ok'), 'errors': (verdict or {}).get('errors') or [], 'error': error})
    check('validatorProbeDidNotWriteM4', before == after, {'before': before, 'after': after})

    approvals = m5_action_catalog.find_approvals({'v2_director': m5_action_catalog.read_text('v2_director')})
    check('directorSourceHasNoExplicitApprovalText', not approvals, approvals)

    failed = [item['name'] for item in checks if not item['pass']]
    output = {
        'status': 'PASS' if not failed else 'FAIL',
        'generatedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'scope': 'read-only M4 artifacts; no persist, no render, no source edits',
        'sourceDigest': digest,
        'counts': expected,
        'planActions': used,
        'compiledActions': compiled_actions,
        'assertions': len(checks),
        'failed': failed,
        'checks': checks,
    }
    with open(REPORT, 'w', encoding='utf-8') as handle:
        json.dump(output, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'status': output['status'], 'assertions': len(checks), 'failed': failed,
                      'evidence': os.path.relpath(REPORT, ROOT).replace('\\', '/')}, ensure_ascii=False))
    return 0 if not failed else 1


if __name__ == '__main__':
    raise SystemExit(main())

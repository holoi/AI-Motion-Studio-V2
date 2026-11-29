"""M5.2 — production action timing analyzer.

This tool reads the *compiled* Director evidence, not an isolated
``VG.sequence().duration()`` measurement.  For every planned action it reports:

* ``plannedStart`` / ``plannedEnd`` from the saved Director Plan, and
* ``actualStart`` / ``actualEnd`` from ``timings.json.actionSteps`` written by
  the real browser compile.

``durationHint`` is never used as a measured runtime duration.  A missing plan
duration is left unknown unless a real M5.1 browser measurement exists.

The tool is deliberately read-only: it never recompiles, rerenders or rewrites
any project artifact.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
FRAME = 1.0 / 30.0
TOLERANCE_FRAMES = 1.0
SCHEMA = 'm5-2-action-timing/1'

DIRECTOR_ROOT = os.path.join(ROOT, 'v2', 'data', 'director', 'projects')
COMPOSITIONS = os.path.join(ROOT, 'v2', 'scenes')
CATALOG_FILE = os.path.join(ROOT, 'v2', 'data', 'catalog.json')
REVIEW_FILE = os.path.join(ROOT, 'docs', 'qa', 'm5-1-action-review.json')
COMBOS_FILE = os.path.join(ROOT, 'runtime', 'combos.js')

# Steps that are bookkeeping in the compiled timeline, not Director actions.
BOOKKEEPING = {
    'idle', 'mood', 'mark', 'speak', 'speakCues', 'explain', 'call',
    'voiceover', 'caption', 'cut',
}


def load_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return default


def rel(path):
    try:
        return os.path.relpath(path, ROOT).replace('\\', '/')
    except ValueError:
        return path.replace('\\', '/')


def sha256_file(path):
    import hashlib
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(65536), b''):
            digest.update(chunk)
    return digest.hexdigest()


def runtime_aliases():
    """Map catalog IDs to runtime action names (alias/variant aware)."""
    catalog = load_json(CATALOG_FILE, {}) or {}
    aliases = {}
    for item in catalog.get('actions', []) or []:
        if isinstance(item, dict) and item.get('id'):
            aliases[str(item['id'])] = str(item.get('action') or item['id'])
    return aliases


def combos():
    """Read the native combo table from the BEGIN/END block in combos.js."""
    try:
        text = open(COMBOS_FILE, encoding='utf-8').read()
    except OSError:
        return {}
    match = re.search(r'BEGIN COMBOS(.*?)END COMBOS', text, re.S)
    if not match:
        return {}
    block = match.group(1)
    start = block.find('{')
    end = block.rfind('}')
    if start < 0 or end <= start:
        return {}
    try:
        parsed = json.loads(block[start:end + 1])
    except ValueError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def expand_combo(name, table, seen=None):
    """Return the primary rig's step names for a native combo."""
    seen = set(seen or ())
    if name not in table or name in seen:
        return [name]
    seen.add(name)
    out = []
    for raw in table[name].get('steps', []) or []:
        step = raw.get('step') if isinstance(raw, dict) else raw
        if isinstance(step, (list, tuple)) and step:
            child = str(step[0])
        elif isinstance(step, str):
            child = step
        else:
            continue
        if child in table:
            out.extend(expand_combo(child, table, seen))
        elif child not in BOOKKEEPING:
            out.append(child)
    return out


def measured_durations():
    """Real browser-measured durations from the preserved M5.1 review evidence."""
    report = load_json(REVIEW_FILE, {}) or {}
    out = {}
    for row in report.get('measurements', []) or []:
        if not isinstance(row, dict):
            continue
        name = row.get('action')
        value = row.get('durationSeconds')
        if isinstance(name, str) and isinstance(value, (int, float)) and not isinstance(value, bool):
            out.setdefault(name, []).append(float(value))
    return {name: sorted(values)[len(values) // 2] for name, values in out.items()}


def expected_steps(action, aliases, combo_table):
    """Runtime step names a Director action expands to on its own rig."""
    name = aliases.get(str(action), str(action))
    if name in combo_table:
        return expand_combo(name, combo_table)
    return [name]


def find_step_window(steps, names, pointer):
    """Find an ordered window of compiled steps matching the expected names."""
    if not names:
        return []
    start = pointer
    while start <= len(steps) - len(names):
        window = steps[start:start + len(names)]
        if all(step.get('name') == wanted for step, wanted in zip(window, names)):
            return window
        start += 1
    # A single action may be present while a longer combo is partially
    # expanded; fall back to the first exact step for single-step actions.
    if len(names) == 1:
        for index in range(pointer, len(steps)):
            if steps[index].get('name') == names[0]:
                return [steps[index]]
    return []


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def rounded(value, places=6):
    return round(float(value), places) if number(value) else None


def analyze(project_id, report_path=None):
    dest = os.path.join(DIRECTOR_ROOT, project_id)
    compile_path = os.path.join(dest, 'compile.json')
    compiled = load_json(compile_path, {}) or {}
    if not compiled.get('ok') and not compiled.get('scenes'):
        raise SystemExit(f'no successful compile evidence for {project_id!r}: {rel(compile_path)}')
    plan = compiled.get('plan') or load_json(os.path.join(dest, 'plan.json'), {}) or {}
    scenes_plan = {str(item.get('id')): item for item in plan.get('scenes', []) if isinstance(item, dict)}
    aliases = runtime_aliases()
    combos_table = combos()
    median = measured_durations()

    actions, problems = [], []
    scene_rows = []
    scene_compile = {}
    for row in compiled.get('scenes', []) or []:
        scene_id = str(row.get('id'))
        scene = scenes_plan.get(scene_id, (row.get('scene') or {}))
        composition = os.path.join(COMPOSITIONS, str(row.get('compositionId')))
        timings = load_json(os.path.join(composition, 'timings.json'), {}) or {}
        steps = [step for step in timings.get('actionSteps', []) or [] if isinstance(step, dict)]
        scene_compile[scene_id] = {
            'scene': scene, 'compile': row, 'timings': timings, 'steps': steps,
            'pointers': {},
        }
        scene_rows.append({
            'sceneId': scene_id,
            'compositionId': row.get('compositionId'),
            'plannedStart': rounded(row.get('start')),
            'plannedEnd': rounded(row.get('end')),
            'plannedDuration': rounded(row.get('duration')),
            'compiledMeasuredDuration': rounded(row.get('measuredDuration')),
            'timingsDuration': rounded(timings.get('duration')),
            'actionStepCount': len(steps),
            'plannedActionCount': len(scene.get('actions', []) or []),
            'compileVersion': (row.get('build') or {}).get('compileVersion'),
        })

    for scene_id, bundle in scene_compile.items():
        scene = bundle['scene']
        scene_start = float(scene.get('start') or 0)
        scene_end = float(scene.get('end') or 0)
        steps = bundle['steps']
        for index, item in enumerate(scene.get('actions', []) or []):
            if not isinstance(item, dict):
                continue
            action_id = str(item.get('id') or f'{scene_id}_a{index + 1}')
            who = str(item.get('character') or '')
            declared = str(item.get('action') or '')
            runtime_name = aliases.get(declared, declared)
            # Director `actions[].at` is already an absolute film timestamp.
            # `timings.json.actionSteps[].start` is scene-relative, so only the
            # actual side is offset by `scene.start`.
            planned_start = float(item.get('at') or 0)
            plan_duration = float(item.get('duration')) if number(item.get('duration')) else None
            measured_hint = median.get(runtime_name)
            planned_duration = plan_duration if plan_duration is not None else measured_hint
            planned_end = planned_start + planned_duration if planned_duration is not None else None

            names = expected_steps(declared, aliases, combos_table)
            pointer_key = (who, tuple(names))
            pointer = bundle['pointers'].get(pointer_key, 0)
            window = find_step_window(
                [s for s in steps if str(s.get('who')) == who and str(s.get('name')) not in BOOKKEEPING],
                names, pointer,
            )
            if window:
                bundle['pointers'][pointer_key] = steps.index(window[-1]) + 1
                actual_start = scene_start + float(window[0].get('start') or 0)
                actual_end = scene_start + float(window[-1].get('end') or 0)
                actual_duration = actual_end - actual_start
                matched = [{'name': s.get('name'), 'start': rounded(scene_start + float(s.get('start') or 0)),
                            'end': rounded(scene_start + float(s.get('end') or 0))} for s in window]
            else:
                actual_start = actual_end = actual_duration = None
                matched = []

            delta_start = actual_start - planned_start if actual_start is not None else None
            delta_end = actual_end - planned_end if actual_end is not None and planned_end is not None else None
            delta_start_frames = delta_start / FRAME if delta_start is not None else None
            delta_end_frames = delta_end / FRAME if delta_end is not None else None
            beyond_scene = actual_end is not None and actual_end > scene_end + FRAME + 1e-6
            timing_ok = (
                bool(matched)
                and abs(delta_start_frames) <= TOLERANCE_FRAMES + 1e-9
                and delta_end_frames is not None
                and abs(delta_end_frames) <= TOLERANCE_FRAMES + 1e-9
                and not beyond_scene
            )
            reasons = []
            if not matched:
                reasons.append('compiled action step not found')
            if delta_start_frames is not None and abs(delta_start_frames) > TOLERANCE_FRAMES:
                reasons.append(f'start drift {delta_start_frames:.2f} frames')
            if delta_end_frames is None:
                reasons.append('no plan duration and no runtime measurement for planned end')
            elif abs(delta_end_frames) > TOLERANCE_FRAMES:
                reasons.append(f'end drift {delta_end_frames:.2f} frames')
            if beyond_scene:
                reasons.append(f'action tail exceeds scene end by {actual_end - scene_end:.3f}s')
            actions.append({
                'id': action_id,
                'sceneId': scene_id,
                'character': who,
                'catalogAction': declared,
                'runtimeAction': runtime_name,
                'expandedSteps': names,
                'plannedStart': rounded(planned_start),
                'actualStart': rounded(actual_start),
                'plannedEnd': rounded(planned_end),
                'actualEnd': rounded(actual_end),
                'plannedDuration': rounded(planned_duration),
                'actualDuration': rounded(actual_duration),
                'plannedDurationSource': 'director plan' if plan_duration is not None else (
                    'M5.1 runtime measurement median' if measured_hint is not None else 'unknown'),
                'deltaSeconds': {'start': rounded(delta_start), 'end': rounded(delta_end)},
                'deltaFrames': {'start': rounded(delta_start_frames, 3), 'end': rounded(delta_end_frames, 3)},
                'withinOneFrame': timing_ok,
                'status': 'PASS' if timing_ok else 'PARTIAL',
                'reasons': reasons,
                'compiledSteps': matched,
            })
            if not timing_ok:
                problems.extend(f'{action_id}: {reason}' for reason in reasons)

    # Overlap between planned actions on the same character, using real timings.
    overlaps = []
    by_character = {}
    for item in actions:
        if item['actualStart'] is None or item['actualEnd'] is None:
            continue
        by_character.setdefault(item['character'], []).append(item)
    for who, items in by_character.items():
        ordered = sorted(items, key=lambda value: value['actualStart'])
        for left, right in zip(ordered, ordered[1:]):
            overlap = left['actualEnd'] - right['actualStart']
            if overlap > FRAME + 1e-6:
                overlaps.append({'character': who, 'first': left['id'], 'second': right['id'],
                                 'overlapSeconds': rounded(overlap), 'status': 'CONFLICT'})

    # Concurrency: actions planned at one timestamp on different characters.
    groups = {}
    for item in actions:
        groups.setdefault(item['plannedStart'], []).append(item)
    concurrency = []
    for planned_at, items in sorted(groups.items(), key=lambda pair: pair[0]):
        characters = {item['character'] for item in items}
        if len(items) < 2 or len(characters) < 2:
            continue
        starts = [item['actualStart'] for item in items if item['actualStart'] is not None]
        spread = max(starts) - min(starts) if len(starts) == len(items) else None
        drift = max(abs(item['deltaFrames']['start']) for item in items
                    if item['deltaFrames']['start'] is not None) if starts else None
        ok = spread is not None and spread <= FRAME + 1e-6 and drift is not None and drift <= TOLERANCE_FRAMES
        concurrency.append({
            'plannedStart': rounded(planned_at),
            'actions': [item['id'] for item in items],
            'characters': sorted(characters),
            'actualStartSpreadSeconds': rounded(spread),
            'maxStartDriftFrames': rounded(drift, 3),
            'status': 'PASS' if ok else 'PARTIAL',
        })
        if not ok:
            problems.append(f'concurrency at {planned_at:.3f}s did not start within one frame')

    passed = sum(1 for item in actions if item['withinOneFrame'])
    report = {
        'schemaVersion': SCHEMA,
        'projectId': project_id,
        'generatedAt': __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),
        'source': {
            'compile': rel(compile_path),
            'plan': rel(os.path.join(dest, 'plan.json')),
            'timings': 'v2/scenes/<compositionId>/timings.json',
            'authority': ('compiled timings.json.actionSteps, not isolated sequence().duration(); '
                          'plan actions[].at is absolute, actionSteps[].start is scene-relative'),
            'frameSeconds': FRAME,
            'toleranceFrames': TOLERANCE_FRAMES,
        },
        'summary': {
            'plannedActions': len(actions),
            'matchedActions': sum(1 for item in actions if item['actualStart'] is not None),
            'withinOneFrame': passed,
            'partialActions': len(actions) - passed,
            'overlapConflicts': len(overlaps),
            'concurrentGroups': len(concurrency),
            'concurrentGroupsPass': sum(1 for item in concurrency if item['status'] == 'PASS'),
            'status': 'PASS' if actions and passed == len(actions) and not overlaps
                      and all(item['status'] == 'PASS' for item in concurrency) else 'PARTIAL',
        },
        'scenes': scene_rows,
        'actions': actions,
        'overlaps': overlaps,
        'concurrency': concurrency,
        'problems': problems,
    }
    if report_path:
        out = os.path.abspath(os.path.join(ROOT, report_path)) if not os.path.isabs(report_path) else report_path
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8', newline='\n') as handle:
            json.dump(report, handle, ensure_ascii=False, indent=2)
            handle.write('\n')
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', help='Director project id, e.g. m5_p877be90ae19')
    parser.add_argument('--out', help='Write the JSON report to this path')
    parser.add_argument('--check', action='store_true', help='Exit 1 unless every action is within one frame')
    args = parser.parse_args(argv)
    report = analyze(args.project, args.out)
    print(json.dumps(report['summary'], ensure_ascii=False, indent=2))
    for item in report['actions']:
        start = item['deltaFrames']['start']
        end = item['deltaFrames']['end']
        print(f"{item['id']:<18} {item['status']:<7} start={start if start is not None else 'n/a':>8}f "
              f"end={end if end is not None else 'n/a':>8}f  {item['catalogAction']}")
    if args.check and report['summary']['status'] != 'PASS':
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

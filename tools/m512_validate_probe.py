"""M5.12 probe validator: exact-60fps sampling, velocity, ground reference, contact/slip.

Reads only docs/qa/m5-12/runtime-motion-probe.json. Writes M5.12 evidence JSON.
Does not touch runtime or older evidence.
"""
import json
import math
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
SRC = WS / 'docs' / 'qa' / 'm5-12' / 'runtime-motion-probe.json'
SAMPLING_OUT = WS / 'docs' / 'qa' / 'm5-12' / 'sampling-validation.json'
CONTACT_OUT = WS / 'docs' / 'qa' / 'm5-12' / 'contact-metrics.json'
MOTION_OUT = WS / 'docs' / 'qa' / 'm5-12' / 'runtime-motion-metrics.json'
D = json.loads(SRC.read_text(encoding='utf-8'))
FPS = 60.0
TOLERANCES = [0.5, 1.0, 1.5]


def rnd(v, d=6):
    return None if v is None or not math.isfinite(v) else round(v, d)


def pct(values, p):
    if not values:
        return None
    vals = sorted(values)
    return vals[min(len(vals) - 1, int(math.ceil(p * len(vals))) - 1)]


def grid_frames(run):
    return [f for f in run['frames'] if not f.get('isEndpoint')]


def all_frames(run):
    return sorted(run['frames'], key=lambda f: f['time_s'])


def sampling_validation(run):
    grid = grid_frames(run)
    dts = [grid[i]['time_s'] - grid[i - 1]['time_s'] for i in range(1, len(grid))]
    times = [f['time_s'] for f in grid]
    duplicates = len(times) - len(set(times))
    offstep = sum(1 for dt in dts if abs(dt - 1 / FPS) > 1e-9)
    endpoint = next((f for f in run['frames'] if f.get('isEndpoint')), None)
    return {
        'fps': FPS,
        'duration_s': rnd(run['duration'], 9),
        'sample_count': len(run['frames']),
        'grid_frames': len(grid),
        'endpoint_added': endpoint is not None,
        'endpoint_time_s': rnd(endpoint['time_s'], 9) if endpoint else None,
        'grid_first_time_s': rnd(grid[0]['time_s'], 9),
        'grid_last_time_s': rnd(grid[-1]['time_s'], 9),
        'grid_coverage_s': rnd(grid[-1]['time_s'] - grid[0]['time_s'], 9),
        'dt_min_s': rnd(min(dts), 12) if dts else None,
        'dt_median_s': rnd(pct(dts, 0.5), 12) if dts else None,
        'dt_max_s': rnd(max(dts), 12) if dts else None,
        'duplicate_timestamps': duplicates,
        'off_step_intervals': offstep,
        'uniform_60fps': duplicates == 0 and offstep == 0 and all(abs(dt - 1 / FPS) <= 1e-9 for dt in dts),
        'last_endpoint_only_interval_s': rnd(endpoint['time_s'] - grid[-1]['time_s'], 12) if endpoint else None,
    }


def velocity_metrics(run):
    grid = grid_frames(run)
    samples = []
    for i in range(1, len(grid)):
        a, b = grid[i - 1], grid[i]
        dt = b['time_s'] - a['time_s']
        if dt <= 0:
            continue
        dx = b['x'] - a['x']
        v = dx / dt
        samples.append({'frameIndex': b.get('frameIndex'), 'time_s': b['time_s'], 'dt_s': dt, 'dx': dx, 'v': v, 'abs_v': abs(v)})
    for i, s in enumerate(samples):
        if i == 0:
            s['acc'] = 0.0
            s['jerk'] = 0.0
            continue
        dt = s['time_s'] - samples[i - 1]['time_s']
        s['acc'] = (s['v'] - samples[i - 1]['v']) / dt if dt > 0 else 0.0
    for i, s in enumerate(samples):
        if i == 0:
            s['jerk'] = 0.0
            continue
        dt = s['time_s'] - samples[i - 1]['time_s']
        s['jerk'] = (s['acc'] - samples[i - 1]['acc']) / dt if dt > 0 else 0.0
    abs_vs = [s['abs_v'] for s in samples]
    peak = max(samples, key=lambda s: s['abs_v']) if samples else None
    endpoint_sep = None
    endpoint = next((f for f in run['frames'] if f.get('isEndpoint')), None)
    if endpoint and grid:
        dt = endpoint['time_s'] - grid[-1]['time_s']
        dx = endpoint['x'] - grid[-1]['x']
        endpoint_sep = {'dt_s': rnd(dt, 12), 'dx': rnd(dx, 6), 'v': rnd(dx / dt, 6) if dt else None,
                        'excluded_from_peak_stats': True}
    return {
        'sample_count': len(samples),
        'peak_abs_v': rnd(peak['abs_v'], 6) if peak else None,
        'peak_signed_v': rnd(peak['v'], 6) if peak else None,
        'peak_time_s': rnd(peak['time_s'], 9) if peak else None,
        'peak_frame_index': peak['frameIndex'] if peak else None,
        'peak_dx': rnd(peak['dx'], 6) if peak else None,
        'peak_dt_s': rnd(peak['dt_s'], 12) if peak else None,
        'p95_abs_v': rnd(pct(abs_vs, 0.95), 6),
        'rms_abs_v': rnd(math.sqrt(sum(v * v for v in abs_vs) / len(abs_vs)), 6) if abs_vs else None,
        'mean_abs_v': rnd(sum(abs_vs) / len(abs_vs), 6) if abs_vs else None,
        'peak_abs_acc': rnd(max((abs(s['acc']) for s in samples), default=0), 6),
        'peak_abs_jerk': rnd(max((abs(s['jerk']) for s in samples), default=0), 6),
        'endpoint_interval': endpoint_sep,
        'top8': [
            {'frameIndex': s['frameIndex'], 'time_s': rnd(s['time_s'], 9), 'dx': rnd(s['dx'], 6),
             'dt_s': rnd(s['dt_s'], 12), 'v': rnd(s['v'], 6), 'abs_v': rnd(s['abs_v'], 6)}
            for s in sorted(samples, key=lambda s: -s['abs_v'])[:8]
        ],
        'profile': [
            {'frameIndex': s['frameIndex'], 'time_s': rnd(s['time_s'], 9), 'x': rnd(grid[i + 1]['x'], 6),
             'dx': rnd(s['dx'], 6), 'dt_s': rnd(s['dt_s'], 12), 'v': rnd(s['v'], 6),
             'acc': rnd(s['acc'], 6), 'jerk': rnd(s['jerk'], 6)}
            for i, s in enumerate(samples)
        ],
    }


def ground_reference(run):
    vals = [run['restGroundStart']['soleL']['y'], run['restGroundStart']['soleR']['y'],
            run['restGroundEnd']['soleL']['y'], run['restGroundEnd']['soleR']['y']]
    ground = sum(vals) / len(vals)
    stability = max(vals) - min(vals)
    return {
        'source': 'avg of left/right sole lowest-y at rest pose before and after run (not max soleY across animation)',
        'rest_start_L': rnd(run['restGroundStart']['soleL']['y'], 6),
        'rest_start_R': rnd(run['restGroundStart']['soleR']['y'], 6),
        'rest_end_L': rnd(run['restGroundEnd']['soleL']['y'], 6),
        'rest_end_R': rnd(run['restGroundEnd']['soleR']['y'], 6),
        'ground_y': rnd(ground, 6),
        'stability_span_px': rnd(stability, 6),
        'stable': stability <= 0.01,
        'rest_pose_flat': abs(run['restGroundStart']['soleL']['y'] - run['restGroundStart']['soleR']['y']) <= 0.01,
    }


def classify_foot(y, ground, tol):
    delta = y - ground
    if delta > tol:
        return 'penetrating', delta
    if delta >= -tol:
        return 'contact', delta
    return 'airborne', delta


def state_at_frame(f, ground, tol):
    l, dl = classify_foot(f['soleL']['y'], ground, tol)
    r, dr = classify_foot(f['soleR']['y'], ground, tol)
    sl, sr = l != 'airborne', r != 'airborne'
    if sl and sr:
        state = 'double'
    elif sl:
        state = 'left_single'
    elif sr:
        state = 'right_single'
    else:
        state = 'flight'
    return state, l, r, dl, dr


def state_runs(frames, ground, tol):
    runs, prev, start = [], None, frames[0]['time_s']
    for i, f in enumerate(frames):
        st, *_ = state_at_frame(f, ground, tol)
        if i and st != prev:
            runs.append({'state': prev, 'start_s': rnd(start, 9), 'end_s': rnd(f['time_s'], 9),
                         'duration_s': rnd(f['time_s'] - start, 9)})
            start = f['time_s']
        prev = st
    runs.append({'state': prev, 'start_s': rnd(start, 9), 'end_s': rnd(frames[-1]['time_s'], 9),
                 'duration_s': rnd(frames[-1]['time_s'] - start, 9)})
    return runs


def foot_intervals(frames, foot, ground, tol):
    support = []
    for f in frames:
        cls, _ = classify_foot(f['sole' + foot]['y'], ground, tol)
        support.append(cls != 'airborne')
    runs, prev, start_idx = [], False, 0
    for i, on in enumerate(support):
        if on and not prev:
            start_idx = i
        if not on and prev:
            runs.append({'start_idx': start_idx, 'end_idx': i,
                         'start_s': rnd(frames[start_idx]['time_s'], 9), 'end_s': rnd(frames[i]['time_s'], 9),
                         'duration_s': rnd(frames[i]['time_s'] - frames[start_idx]['time_s'], 9)})
        prev = on
    if prev:
        runs.append({'start_idx': start_idx, 'end_idx': len(frames) - 1,
                     'start_s': rnd(frames[start_idx]['time_s'], 9), 'end_s': rnd(frames[-1]['time_s'], 9),
                     'duration_s': rnd(frames[-1]['time_s'] - frames[start_idx]['time_s'], 9)})
    out, dx_all, anomalies = [], [], []
    for r in runs:
        xs, dxs = [], []
        for i in range(r['start_idx'], r['end_idx'] + 1):
            xs.append(frames[i]['sole' + foot]['x'])
            if i > r['start_idx']:
                dx = frames[i]['sole' + foot]['x'] - frames[i - 1]['sole' + foot]['x']
                dxs.append((i, frames[i]['time_s'], dx))
        if not dxs:
            continue
        abs_dx = [abs(d[2]) for d in dxs]
        dx_all.extend(abs_dx)
        for i, t, dx in dxs:
            if abs(dx) > 2.0:
                anomalies.append({'frameIndex': frames[i].get('frameIndex'), 'time_s': rnd(t, 9), 'dx': rnd(dx, 6)})
        out.append({
            'start_s': r['start_s'], 'end_s': r['end_s'], 'duration_s': r['duration_s'],
            'frames': r['end_idx'] - r['start_idx'] + 1,
            'mean_abs_dx_px': rnd(sum(abs_dx) / len(abs_dx), 6),
            'p95_abs_dx_px': rnd(pct(abs_dx, 0.95), 6),
            'max_abs_dx_px': rnd(max(abs_dx), 6),
            'drift_end_px': rnd(xs[-1] - xs[0], 6),
            'drift_abs_px': rnd(abs(xs[-1] - xs[0]), 6),
            'drift_range_px': rnd(max(xs) - min(xs), 6),
        })
    return {
        'foot': foot,
        'contact_intervals': out,
        'contact_duration_s': rnd(sum(r['duration_s'] for r in out), 9),
        'mean_abs_dx_px': rnd(sum(dx_all) / len(dx_all), 6) if dx_all else None,
        'p95_abs_dx_px': rnd(pct(dx_all, 0.95), 6) if dx_all else None,
        'max_abs_dx_px': rnd(max(dx_all), 6) if dx_all else None,
        'total_abs_drift_px': rnd(sum(r['drift_abs_px'] for r in out), 6),
        'anomaly_steps_gt_2px': anomalies[:20],
    }


def foot_clearance(frames, ground):
    """How far each sole ever rises above the verified rest ground.

    This is the diagnostic for contact-classification stability: if the swing
    clearance is comparable to the contact tolerance, a ground band cannot tell
    swing from stance and double-support/flight become tolerance-driven.
    """
    out = {}
    for foot in ('L', 'R'):
        vals = [(ground - f['sole' + foot]['y'], f['time_s'], f.get('frameIndex')) for f in frames]
        lift, t, idx = max(vals)
        out[foot] = {
            'max_lift_px': rnd(lift, 6),
            'max_lift_time_s': rnd(t, 9),
            'max_lift_frame_index': idx,
            'min_sole_y': rnd(ground - lift, 6),
            'negative_lift_min_px': rnd(min(v[0] for v in vals), 6),
            'frames_within_0.5px': sum(1 for v in vals if v[0] <= 0.5),
            'frames_within_1.0px': sum(1 for v in vals if v[0] <= 1.0),
            'frames_within_1.5px': sum(1 for v in vals if v[0] <= 1.5),
            'frames_total': len(vals),
        }
    return out


def contact_metrics(run, ground, tol):
    frames = all_frames(run)
    runs = state_runs(frames, ground, tol)
    total = frames[-1]['time_s'] - frames[0]['time_s']
    dur = {k: 0.0 for k in ['double', 'left_single', 'right_single', 'flight']}
    frames_count = {k: 0 for k in dur}
    for r in runs:
        dur[r['state']] += r['duration_s']
    states = []
    for f in frames:
        st, l, rr, dl, dr = state_at_frame(f, ground, tol)
        frames_count[st] += 1
        states.append({'frameIndex': f.get('frameIndex'), 'time_s': rnd(f['time_s'], 9), 'state': st,
                       'footL': l, 'footR': rr, 'deltaL_px': rnd(dl, 6), 'deltaR_px': rnd(dr, 6)})
    return {
        'tolerance_px': tol,
        'total_duration_s': rnd(total, 9),
        'state_duration_s': {k: rnd(v, 9) for k, v in dur.items()},
        'state_ratio': {k: rnd(v / total, 6) if total else None for k, v in dur.items()},
        'state_frame_count': frames_count,
        'sum_state_duration_s': rnd(sum(dur.values()), 9),
        'sum_matches_duration': abs(sum(dur.values()) - total) <= 1e-6,
        'state_runs': runs,
        'feet': {'L': foot_intervals(frames, 'L', ground, tol), 'R': foot_intervals(frames, 'R', ground, tol)},
        'foot_clearance': foot_clearance(frames, ground),
        'per_frame': states,
    }


def settle_metrics(run, ground, start, end, direction):
    frames = [f for f in all_frames(run) if start - 1e-9 <= f['time_s'] <= end + 1e-9]
    near, far = ('L', 'R') if direction > 0 else ('R', 'L')
    near_xs = [f['sole' + near]['x'] for f in frames]
    far_xs = [f['sole' + far]['x'] for f in frames]
    near_drift = max(near_xs) - min(near_xs)
    far_clear = max(ground - f['sole' + far]['y'] for f in frames)
    seam_i = next((i for i, f in enumerate(all_frames(run)) if f['time_s'] >= start - 1e-9), None)
    seam = None
    if seam_i:
        a, b = all_frames(run)[seam_i - 1], all_frames(run)[seam_i]
        seam = {'at_s': rnd(b['time_s'], 9), 'root_dx': rnd(b['x'] - a['x'], 6),
                'soleL_dx': rnd(b['soleL']['x'] - a['soleL']['x'], 6),
                'soleR_dx': rnd(b['soleR']['x'] - a['soleR']['x'], 6),
                'soleL_dy': rnd(b['soleL']['y'] - a['soleL']['y'], 6),
                'soleR_dy': rnd(b['soleR']['y'] - a['soleR']['y'], 6)}
    return {
        'window_s': [rnd(start, 9), rnd(end, 9)], 'near_foot': near, 'far_foot': far,
        'near_sole_drift_px': rnd(near_drift, 6),
        'near_pass_lt_1px': near_drift < 1.0,
        'far_clearance_px': rnd(far_clear, 6),
        'far_pass_gt_1px': far_clear > 1.0,
        'root_settle_dx': rnd(frames[-1]['x'] - frames[0]['x'], 6),
        'seam': seam,
    }


def endpoint_check(run):
    final = run['final']
    return {'expected_x': run.get('expected_final_x'), 'actual_x': rnd(final['x'], 6),
            'error': rnd(final['x'] - run.get('expected_final_x', final['x']), 6),
            'pass': abs(final['x'] - run.get('expected_final_x', final['x'])) < 1e-6,
            'final_huong': rnd(final['huong'], 6), 'final_legs': final['legs']}


runs = D['runs']
sampling, contacts, motion = {}, {}, {}
for name, run in runs.items():
    sampling[name] = sampling_validation(run)
    ground = ground_reference(run)
    vel = velocity_metrics(run)
    contact_by_tol = {}
    for tol in TOLERANCES:
        contact_by_tol[str(tol)] = contact_metrics(run, ground['ground_y'], tol)
    reference = contact_by_tol['1.0']
    if name in ('walk_right', 'walk_left'):
        direction = 1 if run['final']['x'] >= 0 else -1
        start = run['duration'] - 0.5
        settle = settle_metrics(run, ground['ground_y'], start, run['duration'], direction)
    else:
        ww = run.get('walkWindow') or {}
        settle = None
        if ww.get('settleStart') is not None:
            settle = settle_metrics(run, ground['ground_y'], ww['settleStart'], ww['settleEnd'], ww.get('direction', 1))
    motion[name] = {
        'builder': run.get('builder'), 'endpoint': endpoint_check(run),
        'ground': ground, 'sampling': sampling[name], 'velocity': {k: v for k, v in vel.items() if k != 'profile'},
        'velocity_profile': vel['profile'], 'settle': settle,
        'contact_reference': {k: v for k, v in reference.items() if k != 'per_frame'},
        'final_pose': run['final']['legs'], 'final_huong': run['final']['huong'],
    }
    contacts[name] = {'ground': ground, 'reference_tolerance_px': 1.0,
                      'by_tolerance': {k: {kk: vv for kk, vv in v.items() if kk != 'per_frame'} for k, v in contact_by_tol.items()}}

# Sensitivity summary: how much double-support duration moves with tolerance.
sensitivity = {}
slip_sensitivity = {}
for name in runs:
    vals = {tol: contacts[name]['by_tolerance'][tol]['state_duration_s']['double'] for tol in ['0.5', '1.0', '1.5']}
    span = max(vals.values()) - min(vals.values())
    base = vals['1.0'] or 0
    sensitivity[name] = {'double_support_s': vals, 'span_s': rnd(span, 9),
                         'relative_span': rnd(span / base, 6) if base else None,
                         'stable': span <= 0.05}
    slip_sensitivity[name] = {}
    for foot in ('L', 'R'):
        slip_sensitivity[name][foot] = {
            tol: {'mean_abs_dx_px': contacts[name]['by_tolerance'][tol]['feet'][foot]['mean_abs_dx_px'],
                  'max_abs_dx_px': contacts[name]['by_tolerance'][tol]['feet'][foot]['max_abs_dx_px'],
                  'contact_duration_s': contacts[name]['by_tolerance'][tol]['feet'][foot]['contact_duration_s']}
            for tol in ['0.5', '1.0', '1.5']
        }

endpoint_checks = [{'name': k, **motion[k]['endpoint']} for k in runs]
sampling_result = {
    'source': str(SRC.relative_to(WS)), 'ok': D['ok'], 'errors': D['errors'],
    'fps': FPS, 'tolerances_px': TOLERANCES, 'runs': sampling,
    'all_uniform_60fps': all(v['uniform_60fps'] for v in sampling.values()),
    'duplicate_timestamps_total': sum(v['duplicate_timestamps'] for v in sampling.values()),
    'off_step_intervals_total': sum(v['off_step_intervals'] for v in sampling.values()),
}
contact_result = {'source': str(SRC.relative_to(WS)), 'tolerances_px': TOLERANCES,
                  'ground_method': 'rest-pose sole average, verified before/after each run',
                  'classification_method': 'sole lowest-point delta = y - ground; penetrating if delta > tol, contact if delta >= -tol, else airborne',
                  'caveat': 'Sole lowest-point includes heel-to-toe roll and swing-phase skimming. Where swing clearance is <= tolerance, contact/double-support/flight and per-foot slip are tolerance-driven and must not be treated as stable.',
                  'runs': contacts, 'sensitivity': sensitivity, 'slip_sensitivity': slip_sensitivity}
motion_result = {'source': str(SRC.relative_to(WS)), 'ok': D['ok'], 'errors': D['errors'],
                 'endpoint_checks': endpoint_checks, 'runs': motion}
SAMPLING_OUT.write_text(json.dumps(sampling_result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
CONTACT_OUT.write_text(json.dumps(contact_result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
MOTION_OUT.write_text(json.dumps(motion_result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({
    'ok': D['ok'], 'all_uniform_60fps': sampling_result['all_uniform_60fps'],
    'endpoint_checks': endpoint_checks,
    'walk_right': {k: motion['walk_right']['velocity'].get(k) for k in ['peak_abs_v', 'peak_time_s', 'p95_abs_v', 'rms_abs_v']},
    'walk_left': {k: motion['walk_left']['velocity'].get(k) for k in ['peak_abs_v', 'peak_time_s', 'p95_abs_v', 'rms_abs_v']},
    'sensitivity': sensitivity,
    'swing_clearance_px': {n: {f: contacts[n]['by_tolerance']['1.0']['foot_clearance'][f]['max_lift_px']
                               for f in ('L', 'R')} for n in runs},
}, ensure_ascii=False, indent=2))

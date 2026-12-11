"""Derive M5.11 walk/root-velocity/double-support metrics from real-browser probe JSON.

Extends M5.10 analysis with velocity profile (dx, velocity, accel, jerk, peak/P95/RMS),
per-frame contact states, and double-support detection from real sole geometry.
"""
import json
import math
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
SRC = WS / 'docs' / 'qa' / 'm5-11' / 'runtime-motion-probe.json'
OUT = WS / 'docs' / 'qa' / 'm5-11' / 'runtime-motion-metrics.json'
D = json.loads(SRC.read_text(encoding='utf-8'))


def cx(r):
    return (r['l'] + r['r']) / 2 if r else None


def cy(r):
    return (r['t'] + r['b']) / 2 if r else None


def velocity_profile(frames):
    samples = []
    for a, b in zip(frames, frames[1:]):
        dt = b['time'] - a['time']
        if dt <= 0:
            continue
        dx = b['x'] - a['x']
        v = dx / dt
        samples.append({'t': b['time'], 'dt': dt, 'dx': dx, 'v': v, 'abs_v': abs(v)})
    if not samples:
        return {'samples': [], 'summary': None}
    # accel/jerk on velocity samples (using dt between sample times)
    for i, s in enumerate(samples):
        if i == 0:
            s['acc'] = 0.0
            s['jerk'] = 0.0
            continue
        dt = s['t'] - samples[i - 1]['t']
        s['acc'] = (s['v'] - samples[i - 1]['v']) / dt if dt > 0 else 0.0
    for i, s in enumerate(samples):
        if i == 0:
            s['jerk'] = 0.0
            continue
        dt = s['t'] - samples[i - 1]['t']
        s['jerk'] = (s['acc'] - samples[i - 1]['acc']) / dt if dt > 0 else 0.0
    abs_vs = [s['abs_v'] for s in samples]
    abs_vs_sorted = sorted(abs_vs)
    n = len(abs_vs_sorted)
    p95 = abs_vs_sorted[min(n - 1, int(math.ceil(0.95 * n) - 1))]
    rms = math.sqrt(sum(v * v for v in abs_vs) / len(abs_vs))
    peak = max(samples, key=lambda s: s['abs_v'])
    acc_abs = [abs(s['acc']) for s in samples]
    jerk_abs = [abs(s['jerk']) for s in samples]
    summary = {
        'sample_count': len(samples),
        'dt_median': round(sorted(s['dt'] for s in samples)[len(samples) // 2], 4),
        'peak_abs_v': round(peak['abs_v'], 2),
        'peak_t': peak['t'],
        'peak_dx': round(peak['dx'], 3),
        'peak_dt': round(peak['dt'], 4),
        'peak_signed_v': round(peak['v'], 2),
        'p95_abs_v': round(p95, 2),
        'rms_abs_v': round(rms, 2),
        'mean_abs_v': round(sum(abs_vs) / len(abs_vs), 2),
        'peak_abs_acc': round(max(acc_abs), 2),
        'peak_abs_jerk': round(max(jerk_abs), 2),
        'top5': [
            {'t': s['t'], 'dx': round(s['dx'], 3), 'dt': round(s['dt'], 4),
             'v': round(s['v'], 2), 'abs_v': round(s['abs_v'], 2)}
            for s in sorted(samples, key=lambda s: -s['abs_v'])[:8]
        ],
    }
    # Compact per-frame profile for evidence
    compact = [
        {'t': s['t'], 'x': round(frames[i + 1]['x'], 3), 'dx': round(s['dx'], 3),
         'dt': round(s['dt'], 4), 'v': round(s['v'], 2), 'acc': round(s['acc'], 2), 'jerk': round(s['jerk'], 2)}
        for i, s in enumerate(samples)
    ]
    return {'summary': summary, 'profile': compact}


def contact_states(frames, bottom, contact_band=1.0):
    states = []
    for f in frames:
        L, R = f['soleL'], f['soleR']
        onL = L['y'] >= bottom - contact_band
        onR = R['y'] >= bottom - contact_band
        if onL and onR:
            state = 'double'
        elif onL:
            state = 'left'
        elif onR:
            state = 'right'
        else:
            state = 'flight'
        states.append({'t': f['time'], 'state': state, 'onL': onL, 'onR': onR,
                       'soleL_y': L['y'], 'soleR_y': R['y'],
                       'clearL': round(bottom - L['y'], 3), 'clearR': round(bottom - R['y'], 3)})
    # summarize runs
    runs = []
    cur = None
    for s in states:
        if cur and cur['state'] == s['state']:
            cur['end'] = s['t']
            cur['frames'] += 1
        else:
            if cur:
                runs.append(cur)
            cur = {'state': s['state'], 'start': s['t'], 'end': s['t'], 'frames': 1}
    if cur:
        runs.append(cur)
    double_frames = sum(1 for s in states if s['state'] == 'double')
    single_frames = sum(1 for s in states if s['state'] in ('left', 'right'))
    flight_frames = sum(1 for s in states if s['state'] == 'flight')
    dur = frames[-1]['time'] - frames[0]['time'] if len(frames) > 1 else 0
    return {
        'contact_band_px': contact_band,
        'ground_sole_y_px': round(bottom, 2),
        'double_support_frames': double_frames,
        'single_support_frames': single_frames,
        'flight_frames': flight_frames,
        'double_support_ratio': round(double_frames / len(states), 4) if states else None,
        'double_support_duration_s': round(double_frames * dur / max(1, len(states) - 1), 4) if len(states) > 1 else 0,
        'runs': runs,
        'per_frame': states,
    }


def intervals_of(frames, bottom, contact_band=1.0):
    intervals = []
    active = None
    for i, f in enumerate(frames):
        L, R = f['soleL'], f['soleR']
        onL, onR = L['y'] >= bottom - contact_band, R['y'] >= bottom - contact_band
        stance = 'L' if (onL and (not onR or L['y'] >= R['y'])) else ('R' if onR else None)
        if stance != (active['stance'] if active else None):
            if active:
                active['end'] = frames[i - 1]['time']
                intervals.append(active)
            active = {'stance': stance, 'start': f['time'], 'end': f['time'], 'dx': []} if stance else None
        elif active and i:
            active['dx'].append(f['sole' + stance]['x'] - frames[i - 1]['sole' + stance]['x'])
    if active:
        active['end'] = frames[-1]['time']
        intervals.append(active)
    return intervals


def motion_metrics(frames):
    bottoms = [f['soleL']['y'] for f in frames] + [f['soleR']['y'] for f in frames]
    bottom = max(bottoms)
    contact_band = 1.0
    root_dx, head_dx, head_dy = [], [], []
    for i, f in enumerate(frames):
        if i:
            root_dx.append(f['x'] - frames[i - 1]['x'])
            head_dx.append(cx(f['head']) - cx(frames[i - 1]['head']))
            head_dy.append(cy(f['head']) - cy(frames[i - 1]['head']))
    intervals = intervals_of(frames, bottom, contact_band)
    stride = intervals[:-1] if intervals else []
    stance_dx = [d for iv in intervals for d in iv['dx']]
    stride_dx = [d for iv in stride for d in iv['dx']]
    all_abs = sorted((abs(d) for d in stance_dx), reverse=True)
    stride_abs = sorted((abs(d) for d in stride_dx), reverse=True)
    root_peak = max(range(len(root_dx)), key=lambda i: abs(root_dx[i])) if root_dx else None

    duration = frames[-1]['time']
    settle_start = round(duration - 0.5, 3)
    direction = 1 if frames[-1]['x'] >= frames[0]['x'] else -1
    near, far = ('L', 'R') if direction > 0 else ('R', 'L')
    settle_frames = [f for f in frames if f['time'] >= settle_start - 1e-9]

    def foot_window(side):
        return [f['sole' + side]['x'] for f in settle_frames]

    near_xs, far_xs = foot_window(near), foot_window(far)
    near_drift = round(max(near_xs) - min(near_xs), 3)
    far_drift = round(max(far_xs) - min(far_xs), 3)
    lock_start = None
    for i in range(1, len(settle_frames)):
        if abs(settle_frames[i]['sole' + near]['x'] - settle_frames[i - 1]['sole' + near]['x']) < 0.05:
            lock_start = settle_frames[i - 1]['time']
            break
    far_clearance = round(max(bottom - f['sole' + far]['y'] for f in settle_frames), 3)
    far_contact_frames = sum(1 for f in settle_frames if f['sole' + far]['y'] >= bottom - contact_band)
    root_settle = [f['x'] for f in settle_frames]
    root_settle_dx = round(root_settle[-1] - root_settle[0], 3)

    seam_i = next((i for i, f in enumerate(frames) if f['time'] >= settle_start - 1e-9), None)
    seam = None
    if seam_i:
        a, b = frames[seam_i - 1], frames[seam_i]
        seam = {
            'at': b['time'],
            'root_dx': round(b['x'] - a['x'], 3),
            'soleL_dx': round(b['soleL']['x'] - a['soleL']['x'], 3),
            'soleR_dx': round(b['soleR']['x'] - a['soleR']['x'], 3),
            'soleL_dy': round(b['soleL']['y'] - a['soleL']['y'], 3),
            'soleR_dy': round(b['soleR']['y'] - a['soleR']['y'], 3),
        }

    fc = intervals[-1] if intervals else None
    if fc:
        xs = [f['sole' + fc['stance']]['x'] for f in frames
              if fc['start'] - 1e-9 <= f['time'] <= fc['end'] + 1e-9]
        final_contact = {
            'stance': fc['stance'], 'start': fc['start'], 'end': fc['end'],
            'frames': len(xs), 'drift_px': round(max(xs) - min(xs), 3),
            'dx_sum_px': round(sum(fc['dx']), 3),
            'dx_max_abs_px': round(max(map(abs, fc['dx']), default=0), 3),
        }
    else:
        final_contact = None

    settle = {
        'window': [settle_start, duration], 'direction': direction,
        'near_foot': near, 'far_foot': far,
        'near_sole_drift_px': near_drift,
        'near_sole_lock_start': lock_start,
        'far_sole_drift_px': far_drift,
        'far_clearance_px': far_clearance,
        'far_contact_frames': far_contact_frames,
        'settle_frames': len(settle_frames),
        'root_settle_dx': root_settle_dx,
        'near_pass': near_drift < 1.0, 'far_lift_pass': far_clearance > 1.0,
        'seam': seam,
    }

    vel = velocity_profile(frames)
    contact = contact_states(frames, bottom, contact_band)
    # Also provide a compact contact run summary without per-frame dump in top-level
    contact_summary = {k: v for k, v in contact.items() if k != 'per_frame'}

    return {
        'frames': len(frames), 'duration': frames[-1]['time'],
        'root_start_x': frames[0]['x'], 'root_final_x': frames[-1]['x'],
        'root_total_x': round(frames[-1]['x'] - frames[0]['x'], 2),
        'root_dx_max_abs': round(max(map(abs, root_dx)), 3),
        'root_dx_max_time': frames[root_peak + 1]['time'] if root_peak is not None else None,
        'head_dx_max_abs': round(max(map(abs, head_dx)), 3),
        'head_dy_max_abs': round(max(map(abs, head_dy)), 3),
        'ground_sole_y_px': round(bottom, 2), 'contact_band_px': contact_band,
        'contact_intervals_count': len(intervals),
        'contact_intervals': [{'stance': iv['stance'], 'start': iv['start'], 'end': iv['end'],
                               'dx_sum': round(sum(iv['dx']), 3),
                               'dx_max_abs': round(max(map(abs, iv['dx']), default=0), 3),
                               'frames': len(iv['dx']) + 1} for iv in intervals],
        'stance_abs_dx_mean_px': round(sum(all_abs) / len(all_abs), 3) if all_abs else None,
        'stance_abs_dx_max_px': round(all_abs[0], 3) if all_abs else None,
        'stance_top5_dx_px': [round(v, 3) for v in all_abs[:5]],
        'stride_only_abs_dx_mean_px': round(sum(stride_abs) / len(stride_abs), 3) if stride_abs else None,
        'final_contact': final_contact,
        'settle': settle,
        'velocity': vel['summary'],
        'velocity_profile': vel['profile'],
        'contact_summary': contact_summary,
        'contact_per_frame': contact['per_frame'],
    }


def walk_settle(frames, start, end, direction, contact_band=1.0):
    bottom = max(max(f['soleL']['y'], f['soleR']['y']) for f in frames)
    window = [f for f in frames if start - 1e-9 <= f['time'] <= end + 1e-9]
    near, far = ('L', 'R') if direction > 0 else ('R', 'L')
    near_xs = [f['sole' + near]['x'] for f in window]
    lock_start = None
    for i in range(1, len(window)):
        if abs(window[i]['sole' + near]['x'] - window[i - 1]['sole' + near]['x']) < 0.05:
            lock_start = window[i - 1]['time']
            break
    return {
        'window': [start, end], 'near_foot': near, 'far_foot': far,
        'near_sole_drift_px': round(max(near_xs) - min(near_xs), 3),
        'near_sole_lock_start': lock_start,
        'far_clearance_px': round(max(bottom - f['sole' + far]['y'] for f in window), 3),
        'root_settle_dx': round(window[-1]['x'] - window[0]['x'], 3),
        'near_pass': max(near_xs) - min(near_xs) < 1.0,
        'far_lift_pass': max(bottom - f['sole' + far]['y'] for f in window) > 1.0,
    }


def transition_metrics(frames):
    root_dx, head_dx, head_dy = [], [], []
    for i, f in enumerate(frames):
        if i:
            root_dx.append(f['x'] - frames[i - 1]['x'])
            head_dx.append(cx(f['head']) - cx(frames[i - 1]['head']))
            head_dy.append(cy(f['head']) - cy(frames[i - 1]['head']))
    peak = max(range(len(root_dx)), key=lambda i: abs(root_dx[i])) if root_dx else None
    last = frames[-1]
    settle = walk_settle(frames, 2.62, 3.12, 1)
    vel = velocity_profile(frames)
    return {
        'frames': len(frames), 'duration': last['time'],
        'root_final_x': last['x'], 'root_total_x': round(last['x'] - frames[0]['x'], 2),
        'root_dx_max_abs': round(max(map(abs, root_dx)), 3),
        'root_dx_max_time': frames[peak + 1]['time'] if peak is not None else None,
        'head_dx_max_abs': round(max(map(abs, head_dx)), 3),
        'head_dy_max_abs': round(max(map(abs, head_dy)), 3),
        'final_pose': last['legs'],
        'final_huong': last['huong'],
        'walk_settle': settle,
        'velocity': vel['summary'],
    }


runs = D['runs']
checks = []
for name, expect in [('walk_right', 140.0), ('walk_left', -140.0),
                     ('walk_idle', 120.0), ('walk_turn_idle', 120.0)]:
    got = runs[name][-1]['x']
    checks.append({'name': name, 'expected_final_x': expect, 'actual_final_x': got,
                   'pass': abs(got - expect) < 1e-6})

result = {
    'source': str(SRC.relative_to(WS)), 'ok': D['ok'], 'errors': D['errors'],
    'endpoint_checks': checks,
    'walk_right': motion_metrics(runs['walk_right']),
    'walk_left': motion_metrics(runs['walk_left']),
    'walk_idle': transition_metrics(runs['walk_idle']),
    'walk_turn_idle': transition_metrics(runs['walk_turn_idle']),
}
OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
summary = {
    'ok': result['ok'],
    'endpoints': checks,
    'walk_right': {
        'peak': result['walk_right']['velocity']['peak_abs_v'],
        'p95': result['walk_right']['velocity']['p95_abs_v'],
        'rms': result['walk_right']['velocity']['rms_abs_v'],
        'near_drift': result['walk_right']['settle']['near_sole_drift_px'],
        'far_clear': result['walk_right']['settle']['far_clearance_px'],
        'stride_mean': result['walk_right']['stride_only_abs_dx_mean_px'],
        'stride_max': result['walk_right']['stance_abs_dx_max_px'],
        'final': result['walk_right']['root_final_x'],
    },
    'walk_left': {
        'peak': result['walk_left']['velocity']['peak_abs_v'],
        'p95': result['walk_left']['velocity']['p95_abs_v'],
        'rms': result['walk_left']['velocity']['rms_abs_v'],
        'near_drift': result['walk_left']['settle']['near_sole_drift_px'],
        'far_clear': result['walk_left']['settle']['far_clearance_px'],
        'stride_mean': result['walk_left']['stride_only_abs_dx_mean_px'],
        'stride_max': result['walk_left']['stance_abs_dx_max_px'],
        'final': result['walk_left']['root_final_x'],
    },
}
print(json.dumps(summary, ensure_ascii=False, indent=2))

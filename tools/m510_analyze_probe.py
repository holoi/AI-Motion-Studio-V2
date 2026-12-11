"""Derive M5.10 walk settle/foot-lock metrics from the real-browser probe JSON."""
import json
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
SRC = WS / 'docs' / 'qa' / 'm5-10' / 'runtime-motion-probe.json'
OUT = WS / 'docs' / 'qa' / 'm5-10' / 'runtime-motion-metrics.json'
D = json.loads(SRC.read_text(encoding='utf-8'))


def cx(r):
    return (r['l'] + r['r']) / 2 if r else None


def cy(r):
    return (r['t'] + r['b']) / 2 if r else None


def intervals_of(frames, bottom, contact_band=1.0):
    """Same contact/intervals method as M5.9 so the numbers stay comparable."""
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
    # The lowest sampled sole point is the real contact point; ground is the
    # lowest point reached anywhere in this run.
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

    # --- M5.10 settle window -------------------------------------------------
    # The settle is the last 0.5 s of the walk (the proxy `#khepDi` starts when the
    # stride ends). Measure each foot on its OWN, because the contact tie-break can
    # flip and because the whole point is that the NEAR foot stays planted while the
    # FAR foot lifts and steps into rest. The near foot is L walking right, R walking left.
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
    # Cross-check: first time the near sole stops moving (per-frame |dx| < 0.05 px).
    lock_start = None
    for i in range(1, len(settle_frames)):
        if abs(settle_frames[i]['sole' + near]['x'] - settle_frames[i - 1]['sole' + near]['x']) < 0.05:
            lock_start = settle_frames[i - 1]['time']
            break
    # Far foot must leave the contact band: clearance is how far its sole rises
    # above the ground plane (screen y is inverted, so smaller y = higher).
    far_clearance = round(max(bottom - f['sole' + far]['y'] for f in settle_frames), 3)
    far_contact_frames = sum(1 for f in settle_frames
                             if f['sole' + far]['y'] >= bottom - contact_band)
    root_settle = [f['x'] for f in settle_frames]
    root_settle_dx = round(root_settle[-1] - root_settle[0], 3)

    # Seam continuity at the stride→settle junction: per-frame deltas of root and
    # both soles in the two frames spanning `settle_start`.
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

    # Final planted interval, kept for comparison with the M5.9 report.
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
    }


def walk_settle(frames, start, end, direction, contact_band=1.0):
    """Per-foot settle metrics for a known walk window inside a longer run."""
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
    # The probe fixture fixes `idle(1) + gap(0.1) + walk(4,120)`; `walk` lasts 2.02 s,
    # so its settle window is 2.62..3.12 s in both transition runs.
    settle = walk_settle(frames, 2.62, 3.12, 1)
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
print(json.dumps(result, ensure_ascii=False, indent=2))

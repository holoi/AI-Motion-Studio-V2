"""Derive quantitative M5.9 motion metrics from the real-browser probe JSON."""
import json
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
SRC = WS / 'docs' / 'qa' / 'm5-9' / 'runtime-motion-probe.json'
OUT = WS / 'docs' / 'qa' / 'm5-9' / 'runtime-motion-metrics.json'
D = json.loads(SRC.read_text(encoding='utf-8'))


def cx(r):
    return (r['l'] + r['r']) / 2 if r else None


def cy(r):
    return (r['t'] + r['b']) / 2 if r else None


def motion_metrics(frames):
    # The lowest sampled sole point is the real contact point. `bottom` is the
    # ground plane; a foot is in contact when its sole is within 1 px of it.
    bottoms = [f['soleL']['y'] for f in frames] + [f['soleR']['y'] for f in frames]
    bottom = max(bottoms)
    contact_band = 1.0
    root_dx, head_dx, head_dy = [], [], []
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
        if i:
            root_dx.append(f['x'] - frames[i - 1]['x'])
            head_dx.append(cx(f['head']) - cx(frames[i - 1]['head']))
            head_dy.append(cy(f['head']) - cy(frames[i - 1]['head']))
    if active:
        active['end'] = frames[-1]['time']
        intervals.append(active)
    stance_dx = [d for iv in intervals for d in iv['dx']]
    all_abs = sorted((abs(d) for d in stance_dx), reverse=True)
    return {
        'frames': len(frames), 'duration': frames[-1]['time'],
        'root_total_x': round(frames[-1]['x'] - frames[0]['x'], 2),
        'root_dx_max_abs': round(max(map(abs, root_dx)), 3),
        'head_dx_max_abs': round(max(map(abs, head_dx)), 3),
        'head_dy_max_abs': round(max(map(abs, head_dy)), 3),
        'ground_sole_y_px': round(bottom, 2), 'contact_band_px': contact_band,
        'contact_intervals': [{**iv, 'dx_sum': round(sum(iv['dx']), 3), 'dx_max_abs': round(max(map(abs, iv['dx']), default=0), 3),
                               'frames': len(iv['dx']) + 1} for iv in intervals],
        'stance_abs_dx_sum_px': round(sum(all_abs), 2),
        'stance_abs_dx_mean_px': round(sum(all_abs) / len(all_abs), 3) if all_abs else None,
        'stance_abs_dx_max_px': round(all_abs[0], 3) if all_abs else None,
        'stance_top5_dx_px': [round(v, 3) for v in all_abs[:5]],
    }


def expression_metrics(frames):
    keys = ['cuoi', 'mieng', 'matY', 'dau']
    changes, prev = [], None
    for f in frames:
        vals = {k: f['face'][k] for k in keys}
        if prev:
            changes.append(max(abs(vals[k] - prev[k]) for k in keys))
        prev = vals
    states = []
    for t in (0, 1, 1.5, 2, 2.2, 2.5, 3.2, 3.5, 4.2, 4.5, 5, 5.5, frames[-1]['time']):
        f = min(frames, key=lambda x: abs(x['time'] - t))
        states.append({'t': f['time'], **f['face']})
    return {'state_samples': states, 'max_face_delta_per_frame': round(max(changes), 3),
            'distinct_states': len({tuple(f['face'].values()) for f in frames})}


result = {
    'source': str(SRC.relative_to(WS)), 'ok': D['ok'], 'errors': D['errors'],
    'human_walk': motion_metrics(D['human']),
    'anthro_march': motion_metrics(D['anthro']),
    'expression': expression_metrics(D['expression']),
}
OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))

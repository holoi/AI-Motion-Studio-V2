from PIL import Image, ImageChops
import hashlib, os, json, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
full_dir = os.path.join(ROOT, 'capture', 'full')
out_dir = os.path.join(ROOT, 'evidence', 'builder')
os.makedirs(out_dir, exist_ok=True)
crop = (263, 404, 951, 1213)  # floor/ceil of #stage rect x263 y404.5 w687.25 h807.515625
viewport = {'width': 1440, 'height': 1300, 'dpr': 1}


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def iso_mtime(p):
    ts = os.path.getmtime(p)
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).astimezone().isoformat()


def load_stdout(name):
    raw = open(name, encoding='utf-8').read().strip()
    arr = json.loads(raw)
    return [json.loads(x) if isinstance(x, str) else x for x in arr]


def changed_pixels(diff):
    n = 0
    for px in diff.getdata():
        if px != (0, 0, 0):
            n += 1
    return n


summary = {}
for action in ['nod', 'wave']:
    meta = load_stdout(os.path.join(ROOT, 'capture', 'builder-%s.stdout.txt' % action))
    setup, click, frames, final = meta[0], meta[1], meta[2:7], meta[7]
    frames_meta = []
    for e in frames:
        p = e['progress']
        pct = int(round(p * 100))
        src = os.path.join(full_dir, 'builder-%s-%03d.full.png' % (action, pct))
        dst = os.path.join(out_dir, 'builder-%s-%03d.png' % (action, pct))
        im = Image.open(src).convert('RGB')
        im.crop(crop).save(dst, optimize=True)
        cropped = Image.open(dst)
        frames_meta.append({
            'action_id': action,
            'character_id': 'builder-human-default',
            'record_id': setup['record_id'],
            'rig_public_id': setup['rig_public_id'],
            'profile': setup['profile'],
            'base': setup['base'],
            'progress': p,
            'progress_label': '%d%%' % pct,
            'timeline_time_seconds': round(e['time'], 6),
            'timeline_duration_seconds': e['duration'],
            'timeline_progress_actual': e['actual_progress'],
            'timeline_paused': e['paused'],
            'timeline_action': e['timeline_action'],
            'timeline_steps': e['timeline_steps'],
            'status_text': e['status'],
            'viewport': viewport,
            'capture_timestamp': iso_mtime(src),
            'screenshot_path': os.path.relpath(dst, ROOT).replace(os.sep, '/'),
            'screenshot_sha256': sha256_file(dst),
            'screenshot_size': {'w': cropped.size[0], 'h': cropped.size[1]},
            'source_full_screenshot_path': os.path.relpath(src, ROOT).replace(os.sep, '/'),
            'source_full_sha256': sha256_file(src),
            'source_full_size': {'w': im.size[0], 'h': im.size[1]},
            'crop_rect': {'x': crop[0], 'y': crop[1], 'w': crop[2] - crop[0], 'h': crop[3] - crop[1]},
            'svg_signature_sha256': e['svg_signature_sha256'],
            'svg_signature_length': e['svg_signature_length'],
            'svg_signature_sample': e['svg_signature_sample'],
        })
    base = Image.open(os.path.join(out_dir, 'builder-%s-000.png' % action)).convert('RGB')
    diffs = []
    for fm in frames_meta:
        im = Image.open(os.path.join(ROOT, fm['screenshot_path'])).convert('RGB')
        d = ImageChops.difference(base, im)
        diffs.append({
            'progress_label': fm['progress_label'],
            'changed_pixels_vs_000': changed_pixels(d),
            'diff_bbox_vs_000': d.getbbox(),
        })
    src_steps = os.path.join(ROOT, 'capture', 'builder-%s.steps.json' % action)
    agg = {
        'schema_version': '1.0',
        'action_id': action,
        'character_id': 'builder-human-default',
        'record_id': setup['record_id'],
        'rig_public_id': setup['rig_public_id'],
        'profile': setup['profile'],
        'base': setup['base'],
        'species': 'human',
        'timeline_action': click['timeline_action'],
        'timeline_steps': click['timeline_steps'],
        'timeline_duration_seconds': click['duration'],
        'timeline_was_paused_at_capture': click['paused'],
        'capture_method': 'click action once via #actions [data-action], immediately tl.pause(); tl.progress(p); await 2 rAF; screenshot',
        'capture_source': os.path.relpath(src_steps, ROOT).replace(os.sep, '/'),
        'viewport': viewport,
        'stage_rect': setup['stage_rect'],
        'crop_rect': {'x': crop[0], 'y': crop[1], 'w': crop[2] - crop[0], 'h': crop[3] - crop[1]},
        'frames': frames_meta,
        'pixel_difference_checks': diffs,
        'notes': [
            'Captured at 1440x1300 so the full #stage rect (bottom 1212.02 CSS px) is inside the viewport.',
            'Each frame was sought by timeline progress, not by wall-clock milliseconds.',
            'Frame 000 and 100 may be identical when the action returns to rest.',
        ],
    }
    with open(os.path.join(out_dir, 'builder-%s.metadata.json' % action), 'w', encoding='utf-8') as f:
        json.dump(agg, f, ensure_ascii=False, indent=2)
    summary[action] = {
        'duration': agg['timeline_duration_seconds'],
        'frames': len(frames_meta),
        'diffs': diffs,
        'hashes': [x['screenshot_sha256'][:12] for x in frames_meta],
    }

print(json.dumps(summary, ensure_ascii=False, indent=1))

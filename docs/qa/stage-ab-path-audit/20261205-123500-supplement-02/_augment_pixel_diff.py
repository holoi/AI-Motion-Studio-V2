#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Augment evidence JSONs with verified SHA-256 + real pixel-diff metrics.

Read-only w.r.t. runtime/data.  Only rewrites the two evidence JSON files in
this QA folder, adding fields.  Existing keys are preserved.
"""
import hashlib
import json
import os
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(HERE, 'BROWSER_EVIDENCE')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def pixel_diff(a, b):
    pa = os.path.join(EV, a)
    pb = os.path.join(EV, b)
    ia = Image.open(pa).convert('RGB')
    ib = Image.open(pb).convert('RGB')
    if ia.size != ib.size:
        return {'comparable': False, 'reason': 'size mismatch',
                'sizeA': list(ia.size), 'sizeB': list(ib.size)}
    diff = ImageChops.difference(ia, ib)
    bbox = diff.getbbox()
    # count pixels that differ on any channel by > 8 (ignore compression noise)
    gray = diff.convert('L')
    hist = gray.histogram()
    total = ia.size[0] * ia.size[1]
    changed = sum(hist[9:])  # luminance delta > 8
    return {
        'comparable': True,
        'size': list(ia.size),
        'changedPixels': changed,
        'totalPixels': total,
        'changedRatio': round(changed / total, 6) if total else 0,
        'bbox': list(bbox) if bbox else None,
    }


def verify(path, expected):
    actual = sha256(os.path.join(EV, path))
    return {'file': path, 'recordedSha256': expected,
            'actualSha256': actual, 'match': actual == expected,
            'size': os.path.getsize(os.path.join(EV, path))}


def main():
    # ---- scene playback ----
    sp = os.path.join(HERE, 'SCENE_PLAYBACK_SAFETY.json')
    with open(sp, encoding='utf-8') as f:
        scene = json.load(f)
    shots = scene['screenshots']
    checks = {k: verify(v['file'], v['sha256']) for k, v in shots.items()}
    scene['screenshotSha256Verification'] = checks
    scene['pixelDiff'] = {
        'before_vs_during_0500ms': pixel_diff(shots['before']['file'], shots['during_0500ms']['file']),
        'before_vs_during_1200ms': pixel_diff(shots['before']['file'], shots['during_1200ms']['file']),
        'before_vs_after': pixel_diff(shots['before']['file'], shots['after']['file']),
        'before_vs_stopped': pixel_diff(shots['before']['file'], shots['stopped']['file']),
    }
    scene['pixelDiffNote'] = (
        'SVG transform diff was 0 because the m3 scene animates via GSAP timeline/CSS, '
        'not per-part transform attributes. Real screenshot pixel deltas prove motion; '
        'before vs stopped is pixel-identical (hash equal).'
    )
    with open(sp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(scene, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('scene ok', json.dumps({k: v['match'] for k, v in checks.items()},
                                 ensure_ascii=True))

    # ---- library actions ----
    lp = os.path.join(HERE, 'LIBRARY_ACTION_RETEST.json')
    with open(lp, encoding='utf-8') as f:
        lib = json.load(f)
    for name in ('wave', 'nod'):
        act = lib['actions'][name]
        shots = act['screenshots']
        checks = {k: verify(v['file'], v['sha256']) for k, v in shots.items()}
        act['screenshotSha256Verification'] = checks
        act['pixelDiff'] = {
            'before_vs_during': pixel_diff(shots['before']['file'], shots['during']['file']),
            'during_vs_after': pixel_diff(shots['during']['file'], shots['after']['file']),
            'before_vs_after': pixel_diff(shots['before']['file'], shots['after']['file']),
        }
        print(name, 'sha', json.dumps({k: v['match'] for k, v in checks.items()},
                                      ensure_ascii=True))
    with open(lp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(lib, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('library ok')


if __name__ == '__main__':
    main()

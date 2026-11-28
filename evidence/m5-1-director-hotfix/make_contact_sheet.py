#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a baseline-vs-Director-Plan-V2 contact sheet from the real MP4 files."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'evidence' / 'm5-1-director-hotfix'
BASELINE_REL = 'v2/output/m5_p877be90ae19-director.mp4'
CELL_W, CELL_H = 180, 320
LABEL_W, HEADER_H, FOOTER_H = 96, 54, 96


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def ffprobe(path):
    done = subprocess.run(
        ['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
         'stream=nb_frames,r_frame_rate,width,height:format=duration', '-of', 'json', str(path)],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip()[:300])
    return json.loads(done.stdout)


def extract(path, timestamp, target):
    done = subprocess.run(
        ['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{timestamp:.3f}', '-i', str(path),
         '-frames:v', '1', '-vf', f'scale={CELL_W}:{CELL_H}:force_original_aspect_ratio=decrease,'
         f'pad={CELL_W}:{CELL_H}:(ow-iw)/2:(oh-ih)/2', str(target)],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    if done.returncode != 0 or not target.is_file():
        raise RuntimeError(done.stderr.strip()[:300])
    return Image.open(target).convert('RGB')


def font(size, bold=False):
    candidates = [r'C:\Windows\Fonts\segoeuib.ttf' if bold else r'C:\Windows\Fonts\seguiemj.ttf',
                  r'C:\Windows\Fonts\arial.ttf', r'C:\Windows\Fonts\segoeui.ttf']
    for candidate in candidates:
        if os.path.isfile(candidate):
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                pass
    return ImageFont.load_default()


def main():
    evidence = json.loads((OUT / 'render-evidence.json').read_text(encoding='utf-8'))
    current_rel = evidence['current']['path'].replace('\\', '/')
    baseline = ROOT / BASELINE_REL
    current = ROOT / current_rel
    baseline_probe = ffprobe(baseline)
    current_probe = ffprobe(current)
    baseline_duration = float(baseline_probe['format']['duration'])
    current_duration = float(current_probe['format']['duration'])
    limit = min(baseline_duration, current_duration)
    timestamps = [round(t, 3) for t in (0.5, 4.8, 8.0, 12.0, 18.0, 22.5, 30.5, 38.0, 42.6, limit - 0.4)
                  if 0 <= t <= limit]
    # Keep unique, ordered sample points.
    timestamps = sorted(set(timestamps))

    sheet = Image.new('RGB', (LABEL_W + len(timestamps) * CELL_W,
                              HEADER_H + 2 * CELL_H + FOOTER_H), (16, 24, 32))
    draw = ImageDraw.Draw(sheet)
    draw.text((12, 10), 'M5.1 · Baseline vs Director Plan V2', font=font(20, True), fill=(220, 240, 245))
    draw.text((12, 36), 'Same timestamps · real MP4 frames · no regenerated plan', font=font(12), fill=(150, 180, 190))

    small = font(11, True)
    tiny = font(10)
    differences = []
    frames_dir = OUT / 'contact-frames'
    frames_dir.mkdir(exist_ok=True)
    for col, timestamp in enumerate(timestamps):
        x = LABEL_W + col * CELL_W
        draw.text((x + 4, HEADER_H - 18), f'{timestamp:.1f}s', font=small, fill=(210, 230, 235))
        base_image = extract(baseline, timestamp, frames_dir / f'baseline-{timestamp:.3f}.png')
        v2_image = extract(current, timestamp, frames_dir / f'v2-{timestamp:.3f}.png')
        sheet.paste(base_image, (x, HEADER_H))
        sheet.paste(v2_image, (x, HEADER_H + CELL_H))
        diff = ImageChops.difference(base_image, v2_image)
        stat = ImageStat.Stat(diff)
        mean_abs = round(sum(stat.mean) / len(stat.mean), 3)
        changed = round(sum(1 for pixel in diff.resize((60, 107)).getdata()
                            if max(pixel) > 12) / (60 * 107), 4)
        differences.append({'timestamp': timestamp, 'meanAbsoluteRgbDifference': mean_abs,
                            'changedPixelRatio': changed})
        draw.text((x + 4, HEADER_H + 4), f'Δ {mean_abs:.1f}', font=tiny, fill=(255, 210, 120))
        draw.text((x + 4, HEADER_H + CELL_H + 4), f'{changed:.0%} changed', font=tiny, fill=(255, 210, 120))

    draw.text((12, HEADER_H + 12), 'BASELINE', font=small, fill=(255, 170, 120))
    draw.text((12, HEADER_H + CELL_H + 12), 'PLAN V2', font=small, fill=(110, 225, 185))
    footer_y = HEADER_H + 2 * CELL_H + 10
    draw.text((12, footer_y), f'baseline  {BASELINE_REL}  sha256 {evidence["baseline"]["sha256"][:16]}', font=tiny, fill=(160, 190, 200))
    draw.text((12, footer_y + 18), f'plan v2   {current_rel}  sha256 {evidence["current"]["sha256"][:16]}', font=tiny, fill=(160, 190, 200))
    draw.text((12, footer_y + 38),
              f'frames: baseline {baseline_probe["streams"][0].get("nb_frames")} · '
              f'v2 {current_probe["streams"][0].get("nb_frames")} · '
              f'duration: {baseline_duration:.3f}s → {current_duration:.3f}s', font=tiny, fill=(160, 190, 200))
    draw.text((12, footer_y + 58), 'Visual approval and user acceptance remain PENDING_USER.', font=tiny, fill=(230, 150, 120))

    sheet_path = OUT / 'director-v2-contact-sheet.png'
    sheet.save(sheet_path)
    meta = {
        'schemaVersion': 'm5-1-director-contact-sheet/1',
        'baseline': {'path': BASELINE_REL, 'sha256': sha256(baseline), 'bytes': baseline.stat().st_size,
                     'duration': baseline_duration, 'frames': baseline_probe['streams'][0].get('nb_frames')},
        'current': {'path': current_rel, 'sha256': sha256(current), 'bytes': current.stat().st_size,
                    'duration': current_duration, 'frames': current_probe['streams'][0].get('nb_frames')},
        'timestamps': differences,
        'sheet': 'evidence/m5-1-director-hotfix/director-v2-contact-sheet.png',
        'size': {'width': sheet.width, 'height': sheet.height},
        'note': 'Frame comparison only; it is not visual approval or user acceptance.',
    }
    (OUT / 'contact-sheet.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('wrote ' + str(sheet_path) + ' ' + str(sheet.size))


if __name__ == '__main__':
    main()

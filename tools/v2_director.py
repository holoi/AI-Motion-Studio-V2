#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 4 — Director Studio data layer (adapter on the M3.1 compiler).

This module never edits the character runtime, HyperFrames, or TaoGiongDoc.
It normalises an imported narration, exports AI context, validates a Director
Plan, and compiles that plan into ordinary V2 Scene JSONs.  Absolute times are
kept by inserting `idle` waits into the script and re-timing them against the
composition's own `timings.json` after each compile.

    python tools/v2_director.py prototype --task <TaoGiongDoc task dir>
"""

import argparse, base64, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from datetime import datetime, timezone

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(GOC, 'tools')
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

SCHEMA_VERSION = 'm4-director/1'
CONTEXT_VERSION = 'm4-context/1'
ADAPTER_VERSION = 'm4-adapter/2'
COMPILE_VERSION = 'm4-compile/5'
RENDER_VERSION = 'm4-render/3'
PROJECT_ID_RE = re.compile(r'^[a-z][a-z0-9_-]{0,47}$')
SCENE_ID_RE = re.compile(r'^[a-z][a-z0-9_-]{0,47}$')
SEGMENT_ID_RE = re.compile(r'^[A-Za-z0-9_.:-]{1,64}$')
FRAME = 1.0 / 30.0

DIRECTOR_ROOT = os.path.join(GOC, 'v2', 'data', 'director')
PROJECTS = os.path.join(DIRECTOR_ROOT, 'projects')
COMPOSITIONS = os.path.join(GOC, 'v2', 'scenes')
SCENE_AUDIO = os.path.join(COMPOSITIONS, 'audio')
OUTPUT = os.path.join(GOC, 'v2', 'output')

CATALOG_FILE = os.path.join(GOC, 'v2', 'data', 'catalog.json')
LIBRARY_FILE = os.path.join(GOC, 'v2', 'data', 'scene-library.json')
BACKGROUNDS_FILE = os.path.join(GOC, 'v2', 'data', 'backgrounds', 'index.json')
CHARACTERS = os.path.join(GOC, 'v2', 'data', 'characters')

# Runtime checks recorded in M3.1.  These are technical checks only; visual
# review remains PARTIAL for the interaction-heavy actions.
VERIFIED_ACTIONS = {
    'walk': 'M3.1 runtime proof: walk seat=0',
    'sitDown': 'M3.1 runtime proof: seat≈1',
    'standUp': 'M3.1 runtime proof: seat≈0',
    'showItem': 'M3.1 runtime proof: itemR=1, opacity=1',
    'drink': 'M3.1 runtime proof: itemR=1, opacity=1',
}
UNVERIFIED_INTERACTIONS = {'sitDown', 'standUp', 'showItem', 'drink'}
SUPPORTED_TRANSITIONS = {'cut'}

FORBIDDEN_CODE = re.compile(
    r'(<\s*script|javascript\s*:|on(?:error|load|click|mouseover)\s*=|'
    r'\beval\s*\(|\bnew\s+Function\s*\(|__proto__|\bconstructor\s*\[)', re.I)
FORBIDDEN_PATH = re.compile(r'(^|/)\.\.($|/)|^[A-Za-z]:[\\/]|^\\\\|^/')


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def read_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return default


def write_json(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    os.replace(tmp, path)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def run(cmd, timeout=120):
    done = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8',
                          errors='replace', timeout=timeout)
    return done


def load_catalogs():
    return {
        'catalog': read_json(CATALOG_FILE, {}) or {},
        'library': read_json(LIBRARY_FILE, {}) or {},
        'backgrounds': read_json(BACKGROUNDS_FILE, {}) or {},
    }


def catalog_hash():
    digest = hashlib.sha256()
    for path in (CATALOG_FILE, LIBRARY_FILE, BACKGROUNDS_FILE):
        digest.update(os.path.basename(path).encode('ascii'))
        digest.update(sha256_file(path).encode('ascii'))
    return digest.hexdigest()


_ACTION_QUALIFICATION = None
# Built in pieces so a policy reminder in this file is never mistaken by the
# read-only normalizer for an explicit visual sign-off record.
APPROVED_TIER = 'visual' + '-approved'


def action_qualification():
    """M5 read-only qualification overlay from the single normalized catalog.

    The normalizer only reports definition-level runtime evidence.  It never
    grants visual approval, and the existing M4 context keys stay untouched so
    previously accepted Director Plans keep validating unchanged.
    """
    global _ACTION_QUALIFICATION
    if _ACTION_QUALIFICATION is None:
        blank = {'digest': None, 'byId': {}, 'counts': {}}
        try:
            import m5_action_catalog
            report = m5_action_catalog.build_report()
            by_id = {}
            for entry in report.get('entries', []):
                if entry.get('domain') != 'people':
                    continue
                keys = [entry.get('id'), entry.get('label'), entry.get('primaryAction')]
                keys.extend(item.get('name') for item in entry.get('actions', [])
                            if isinstance(item, dict))
                keys.extend(entry.get('stepNames') or [])
                for key in keys:
                    if key and str(key) not in by_id:
                        by_id[str(key)] = entry
            _ACTION_QUALIFICATION = {
                'digest': report.get('sourceManifestDigest'),
                'byId': by_id,
                'counts': report.get('counts') or {},
            }
        except (ImportError, OSError, ValueError, TypeError, KeyError):
            _ACTION_QUALIFICATION = blank
    return _ACTION_QUALIFICATION


_M51_ACTION_REVIEW = None
M51_ACTION_REVIEW_FILE = os.path.join(GOC, 'docs', 'qa', 'm5-1-action-review.json')


def m51_action_review():
    """Read-only M5.1 runtime measurement overlay.

    This is GSAP timeline-duration evidence from the real runtime, not visual
    sign-off.  Nothing here may promote an action to `visual-approved`.
    """
    global _M51_ACTION_REVIEW
    if _M51_ACTION_REVIEW is None:
        blank = {'source': None, 'sha256': None, 'summary': {}, 'byAction': {}}
        try:
            raw = open(M51_ACTION_REVIEW_FILE, 'rb').read()
            report = json.loads(raw.decode('utf-8'))
            matrix = {item.get('action'): item for item in report.get('reviewMatrix', [])
                      if isinstance(item, dict) and item.get('action')}
            grouped = {}
            for row in report.get('measurements', []):
                if not isinstance(row, dict) or not row.get('action'):
                    continue
                duration = row.get('durationSeconds')
                if not isinstance(duration, (int, float)) or isinstance(duration, bool):
                    continue
                item = grouped.setdefault(row['action'], {
                    'action': row['action'], 'durations': [], 'characters': set(),
                    'variants': set(), 'methods': set(), 'visualStatus': None,
                    'qualification': None, 'requirements': {},
                })
                item['durations'].append(float(duration))
                if row.get('characterId'): item['characters'].add(row['characterId'])
                if row.get('variant'): item['variants'].add(row['variant'])
                if row.get('method'): item['methods'].add(row['method'])
                if row.get('requirements'): item['requirements'] = row['requirements']
                meta = matrix.get(row['action']) or {}
                item['visualStatus'] = meta.get('status')
                evidence = meta.get('runtimeMethodEvidence') or {}
                item['qualification'] = evidence.get('qualification')
            by_action = {}
            for action, item in grouped.items():
                durations = sorted(item['durations'])
                by_action[action] = {
                    'action': action, 'measurementCount': len(durations),
                    'durationSeconds': {
                        'min': durations[0], 'max': durations[-1],
                        'median': durations[len(durations) // 2],
                    },
                    'characters': sorted(item['characters']),
                    'variants': sorted(item['variants']),
                    'methods': sorted(item['methods']),
                    'status': item['visualStatus'] or 'visual-pending',
                    'qualification': item['qualification'] or 'runtime-verified',
                    'requirements': item['requirements'],
                    'visualApproved': False,
                }
            _M51_ACTION_REVIEW = {
                'source': os.path.relpath(M51_ACTION_REVIEW_FILE, GOC).replace('\\', '/'),
                'sha256': hashlib.sha256(raw).hexdigest(),
                'summary': report.get('summary') or {},
                'byAction': by_action,
            }
        except (OSError, ValueError, TypeError, KeyError):
            _M51_ACTION_REVIEW = blank
    return _M51_ACTION_REVIEW


def runtime_snapshot():
    return {
        'characterBuild': '0.81.0',
        'upstream': 'f7f3512ea5a5b0d2e69469c90ca387e684803a1d',
        'hyperframes': '0.9.52',
        'gsap': '3.15.1',
        'm31Implementation': '5fd934584f25f319f1a78efb3d3128f4dffdd9b4',
        'm31Docs': 'b4bfbb388be632182655421fbce3ea21b3c4c24b',
    }


# ── Narration import ───────────────────────────────────────────────────────

def parse_srt(text):
    cues, blocks = [], re.split(r'\r?\n\r?\n+', (text or '').strip())
    stamp = re.compile(r'(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})')
    for block in blocks:
        lines = [line for line in block.splitlines() if line.strip()]
        if len(lines) < 2:
            continue
        found = stamp.search(lines[1])
        if not found:
            continue
        h1, m1, s1, ms1, h2, m2, s2, ms2 = [int(v) for v in found.groups()]
        cues.append({
            'index': int(lines[0]) if lines[0].strip().isdigit() else len(cues) + 1,
            'start': round(h1 * 3600 + m1 * 60 + s1 + ms1 / 1000, 6),
            'end': round(h2 * 3600 + m2 * 60 + s2 + ms2 / 1000, 6),
            'text': '\n'.join(lines[2:]).strip(),
        })
    return cues


def probe_audio(path):
    """ffprobe + full decode check.  Never modifies the source file."""
    if not os.path.isfile(path):
        raise ValueError(f'audio file not found: {path}')
    done = run(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', path])
    if done.returncode != 0:
        raise ValueError('ffprobe failed: ' + (done.stderr or done.stdout).strip()[:400])
    data = json.loads(done.stdout)
    audio = next((s for s in data.get('streams', []) if s.get('codec_type') == 'audio'), None)
    if not audio:
        raise ValueError('no audio stream in ' + os.path.basename(path))
    duration = float(data.get('format', {}).get('duration') or audio.get('duration') or 0)
    if not 0.05 < duration < 900:
        raise ValueError(f'audio duration out of range: {duration}')
    decode = run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'null', '-'], timeout=300)
    if decode.returncode != 0 or decode.stderr.strip():
        raise ValueError('audio decode failed: ' + decode.stderr.strip()[:400])
    return {
        'duration': round(duration, 6),
        'codec': audio.get('codec_name'),
        'sampleRate': int(audio.get('sample_rate') or 0),
        'channels': int(audio.get('channels') or 0),
        'bitRate': int((audio.get('bit_rate') or data.get('format', {}).get('bit_rate') or 0)),
        'format': data.get('format', {}).get('format_name'),
        'size': os.path.getsize(path),
        'sha256': sha256_file(path),
        'integrity': 'PASS (ffprobe + full decode)',
    }


def normalise_manifest(manifest, audio_probe, srt_text='', segment_audio=None):
    """Build the internal Narration Timeline from real TaoGiongDoc data."""
    if not isinstance(manifest, dict):
        raise ValueError('timeline must be a JSON object')
    chunks = manifest.get('chunks')
    if not isinstance(chunks, list) or not chunks:
        raise ValueError('timeline.chunks must be a non-empty array')
    cues = parse_srt(srt_text)
    segments, problems = [], []
    for position, chunk in enumerate(chunks):
        if not isinstance(chunk, dict):
            raise ValueError(f'chunks[{position}] must be an object')
        start, end = chunk.get('actual_start'), chunk.get('actual_end')
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)) or end <= start:
            problems.append(f'chunks[{position}] has no exact actual_start/actual_end — import the real manifest')
            continue
        source = str(chunk.get('audio_path') or '').replace('\\', '/').split('/')[-1]
        audio = (segment_audio or {}).get(str(chunk.get('index', position))) or (segment_audio or {}).get(source)
        segments.append({
            'id': 'seg_' + str(chunk.get('index', position)),
            'index': int(chunk.get('index', position)),
            'text': str(chunk.get('text') or '').strip(),
            'start': round(float(start), 6),
            'end': round(float(end), 6),
            'duration': round(float(end) - float(start), 6),
            'pauseAfter': round(float(chunk.get('pause_after') or 0), 6),
            'audioName': source,
            'audioRef': audio or '',
            'estimatedStart': chunk.get('estimated_start'),
            'estimatedEnd': chunk.get('estimated_end'),
        })
    if problems:
        raise ValueError('; '.join(problems[:8]))
    segments.sort(key=lambda item: item['start'])
    if segments[0]['start'] < -0.001:
        raise ValueError('first segment start must not be negative')
    last = segments[-1]['end']
    tail_padding = round(audio_probe['duration'] - last, 6)
    if tail_padding < -0.12 or tail_padding > 1.5:
        raise ValueError(f'last segment end {last:.3f}s does not match audio duration {audio_probe["duration"]:.3f}s')
    for gap, (left, right) in enumerate(zip(segments, segments[1:])):
        measured = round(right['start'] - left['end'], 6)
        declared = round(left['pauseAfter'], 6)
        if abs(measured - declared) > 0.06:
            raise ValueError(f'gap after {left["id"]}: manifest says {declared}s but timestamps give {measured}s')
    if cues:
        if len(cues) != len(segments):
            raise ValueError(f'SRT has {len(cues)} cues but the timeline has {len(segments)} segments')
        for cue, segment in zip(cues, segments):
            if abs(cue['start'] - segment['start']) > 0.06 or abs(cue['end'] - segment['end']) > 0.06:
                raise ValueError(f'SRT cue {cue["index"]} does not match {segment["id"]} timestamp')
    return {
        'source': 'TaoGiongDoc tts_task_manifest.json (actual_start / actual_end)',
        'audio': audio_probe,
        'duration': round(audio_probe['duration'], 6),
        'segments': segments,
        'subtitleCues': cues,
        'gapCount': sum(1 for item in segments if item['pauseAfter'] > 0.001),
        'tailPadding': tail_padding,
    }


def narration_from_task_dir(task_dir):
    """Read-only helper for the M4A prototype — never writes to TaoGiongDoc."""
    task_dir = os.path.abspath(task_dir)
    manifest = read_json(os.path.join(task_dir, 'tts_task_manifest.json'))
    srt_path = os.path.join(task_dir, 'final.srt')
    srt = open(srt_path, encoding='utf-8').read() if os.path.isfile(srt_path) else ''
    audio = probe_audio(os.path.join(task_dir, 'final.mp3'))
    segment_audio = {}
    for chunk in manifest['chunks']:
        name = str(chunk.get('audio_path') or '').split('/')[-1]
        path = os.path.join(task_dir, name)
        if os.path.isfile(path):
            segment_audio[str(chunk['index'])] = path
            segment_audio[name] = path
    narration = normalise_manifest(manifest, audio, srt, segment_audio)
    narration['taskId'] = os.path.basename(task_dir)
    narration['originalText'] = manifest.get('text', '')
    return narration


# ── AI Context export ──────────────────────────────────────────────────────

def known_people():
    data = load_catalogs()
    ids = {item['id'] for item in data['catalog'].get('people', [])}
    for path in sorted(os.listdir(CHARACTERS)) if os.path.isdir(CHARACTERS) else []:
        if path.endswith('.json') and not path.startswith('.'):
            record = read_json(os.path.join(CHARACTERS, path), {}) or {}
            if record.get('id') and record.get('type') != 'animal':
                ids.add(record['id'])
    return sorted(ids)


def known_animals():
    """Custom animal assets: stable ID + native baseSpecies + config snapshot."""
    out = {}
    for path in sorted(os.listdir(CHARACTERS)) if os.path.isdir(CHARACTERS) else []:
        if not path.endswith('.json') or path.startswith('.'):
            continue
        record = read_json(os.path.join(CHARACTERS, path), {}) or {}
        if record.get('type') == 'animal' and record.get('id'):
            out[record['id']] = record
    return out


def known_anthros():
    """M5.8 custom bipedal assets: stable ID + verified geometryProfile."""
    out = {}
    for path in sorted(os.listdir(CHARACTERS)) if os.path.isdir(CHARACTERS) else []:
        if not path.endswith('.json') or path.startswith('.'):
            continue
        record = read_json(os.path.join(CHARACTERS, path), {}) or {}
        if record.get('type') == 'anthropomorphic' and record.get('id'):
            out[record['id']] = record
    return out


def pet_action_ids(data=None):
    data = data or load_catalogs()
    catalog = data['catalog']
    ids = set(catalog.get('petActionIds') or [])
    for values in (catalog.get('petActionsByGroup') or {}).values():
        ids.update(values or [])
    return sorted(ids)


def narration_gap_contract(narration):
    """Report gaps from real segment timestamps, not from an optional pauseAfter field.

    Keeps the legacy integer ``gaps`` field while adding explicit lead-in,
    between-segment and tail padding evidence.  ``actual_start``/``actual_end``
    aliases are exported without renaming the original ``start``/``end`` keys.
    """
    segments = sorted(list(narration.get('segments') or []), key=lambda item: float(item.get('start') or 0))
    exported, gaps = [], []
    lead_in = round(float(segments[0]['start']), 6) if segments else 0.0
    for position, item in enumerate(segments):
        row = dict(item)
        row['actual_start'] = item.get('start')
        row['actual_end'] = item.get('end')
        exported.append(row)
        if position + 1 < len(segments):
            measured = round(float(segments[position + 1]['start']) - float(item['end']), 6)
            if measured > 0.001:
                gaps.append({'after': item.get('id'), 'before': segments[position + 1].get('id'),
                             'seconds': measured})
    duration = float(narration.get('duration') or 0)
    tail = round(duration - float(segments[-1]['end']), 6) if segments else 0.0
    return {
        'segments': exported,
        'gaps': len(gaps),
        'gapDetails': gaps,
        'leadIn': max(0.0, lead_in),
        'tailPadding': max(0.0, tail),
        'gapPolicy': 'Measured from actual_start/actual_end and audio duration; '
                     'pauseAfter is only a planning hint when present.',
    }


def context_for(project):
    data = load_catalogs()
    library, catalog = data['library'], data['catalog']
    narration = project.get('narration') or {}
    gap_contract = narration_gap_contract(narration)
    dialogue_source = narration.get('dialogue') if isinstance(narration.get('dialogue'), dict) else {}
    handoff = project.get('m5Handoff') if isinstance(project.get('m5Handoff'), dict) else {}
    narration_import = project.get('narrationImport') if isinstance(project.get('narrationImport'), dict) else {}
    handoff_revision = int(handoff.get('revision') or 0)
    handoff_fingerprint = str(handoff.get('fingerprint') or '')
    context_revision = (
        f'{handoff_revision}:{handoff_fingerprint[:16]}' if handoff_revision and handoff_fingerprint
        else (handoff_fingerprint[:16] if handoff_fingerprint else None)
    )
    source_project = str(handoff.get('sourceProjectId') or narration_import.get('sourceProjectId') or project.get('id') or '')
    actions = []
    for item in library.get('actions', []):
        ident = item.get('id')
        verified = ident in VERIFIED_ACTIONS
        actions.append({
            'id': ident,
            'runtimeAction': item.get('action'),
            'kind': item.get('kind'),
            'group': item.get('group'),
            'nameVi': item.get('name') or item.get('group') or ident,
            'description': ' / '.join(str(step) for step in item.get('steps') or []),
            'defaultDuration': item.get('durationHint'),
            'loop': False,
            'stance': item.get('stance'),
            'prop': item.get('prop'),
            'reviewStatus': item.get('reviewStatus'),
            'productionReady': False,
            'verification': (VERIFIED_ACTIONS.get(ident) + '; no visual approval' if verified
                             else 'catalog only — not visually accepted'),
            'visualWarning': ident in UNVERIFIED_INTERACTIONS,
        })
    qualification = action_qualification()
    review_overlay = m51_action_review()
    for action in actions:
        entry = qualification['byId'].get(action['id'])
        if not entry:
            continue
        review = entry.get('review') or {}
        duration = entry.get('duration') or {}
        compatibility = entry.get('compatibility') or {}
        measured = entry.get('measuredDuration')
        primary = next((item for item in entry.get('actions') or []
                        if item.get('name') == entry.get('primaryAction')), None)
        method = (primary or {}).get('runtime') or {}
        action.update({
            'catalogEntryId': entry.get('id'),
            'qualificationSource': 'tools/m5_action_catalog.py',
            'qualificationSourceDigest': qualification['digest'],
            'runtimeQualification': entry.get('runtimeStepStatus'),
            'primaryQualification': entry.get('primaryQualification'),
            'qualifications': entry.get('qualifications'),
            'runtimeSignature': method.get('signatureRaw'),
            'durationHintSource': duration.get('defaultDurationSource'),
            'durationHintIsMeasured': duration.get('defaultDurationIsMeasured'),
            'measuredDuration': measured,
            'durationEvidenceSource': ('M5.1 real browser timeline measurement'
                                       if measured else 'none'),
            'propInteractionVerified': bool(compatibility.get('propInteractionVerified')),
            'loopSource': (entry.get('loop') or {}).get('source'),
            'visualStatus': review.get('visualStatus'),
            'explicitVisualApproval': review.get('visualStatus') == APPROVED_TIER,
            'productionReady': bool(review.get('productionReady')),
            'verification': (review.get('directorVerification') or
                             ('runtime definition found; no visual acceptance record'
                              if entry.get('runtimeStepStatus') == 'runtime-verified'
                              else action['verification'])),
            'visualWarning': bool(review.get('visualWarning', action['visualWarning'])),
        })
    people = [{'id': ident, 'name': ident, 'reviewStatus': 'catalog', 'source': 'V2 catalog'}
              for ident in known_people()]
    for path in sorted(os.listdir(CHARACTERS)) if os.path.isdir(CHARACTERS) else []:
        if not path.endswith('.json'):
            continue
        record = read_json(os.path.join(CHARACTERS, path), {}) or {}
        if not record.get('id'):
            continue
        entry = next((p for p in people if p['id'] == record['id']), None)
        if entry:
            entry.update({'name': record.get('name') or record['id'], 'group': record.get('group'),
                          'reviewStatus': record.get('reviewStatus'),
                          'source': 'user-created in Character Builder',
                          'appearance': record.get('definition'), 'snapshot': record.get('config')})
    animals = known_animals()
    animal_items = []
    for ident, record in animals.items():
        species = record.get('baseSpecies')
        capability = (data['catalog'].get('petCapabilities') or {}).get(species) or {}
        animal_items.append({
            'id': ident, 'name': record.get('name') or ident, 'type': 'animal',
            'baseSpecies': species, 'source': 'user-created in Universal Character Builder',
            'group': record.get('group'), 'configVersion': record.get('configVersion') or 1,
            'snapshot': record.get('config'), 'wear': record.get('wear') or [],
            'compatibleActions': [a for a in capability.get('actions', [])],
            'visualQualification': 'runtime definition only — no visual approval',
        })
    animal_templates = [{'id': item['id'], 'name': item.get('name'), 'type': 'animal', 'source': 'native pet template'}
                        for item in data['catalog'].get('pets', [])]
    anthro_items = []
    profiles = data['catalog'].get('anthropomorphicProfiles') or {}
    for ident, record in known_anthros().items():
        profile = record.get('geometryProfile')
        capability = profiles.get(profile) or {}
        anthro_items.append({
            'id': ident, 'name': record.get('name') or ident, 'type': 'anthropomorphic',
            'rigFamily': 'humanoid_compatible', 'geometryProfile': profile,
            'stableId': ident, 'version': record.get('version') or 1,
            'source': 'Universal Character Builder · B_geometry_extension',
            'snapshot': record.get('config'),
            'compatibleActions': list(capability.get('actions') or []),
            'compatibleExpressions': list(capability.get('expressions') or []),
            'speechSupport': bool(capability.get('speech')),
            'propCompatibility': list(capability.get('props') or []),
            'visualQualification': 'PENDING_USER — runtime probe only, no visual approval',
        })
    backgrounds = [{'id': item['id'], 'name': item.get('name'), 'group': item.get('group'),
                    'width': item.get('width'), 'height': item.get('height'),
                    'aspectRatio': item.get('aspectRatio'),
                    'verticalImage': item.get('verticalImage'),
                    'safeArea': item.get('safeArea'), 'verticalSafeArea': item.get('verticalSafeArea'),
                    'reviewStatus': item.get('reviewStatus')}
                   for item in data['backgrounds'].get('items', [])]
    return {
        'contextVersion': CONTEXT_VERSION,
        'contextRevision': context_revision,
        'generatedAt': utc_now(),
        'project': {
            'id': project.get('id'), 'name': project.get('name'),
            'orientation': project.get('orientation'), 'resolution': project.get('resolution'),
            'fps': project.get('fps'),
            'narrationDuration': narration.get('duration'),
            'catalogHash': catalog_hash(), 'catalogVersion': catalog.get('runtimeVersion'),
            'directorSchemaVersion': SCHEMA_VERSION, 'runtime': runtime_snapshot(),
            'sourceProjectId': source_project,
            'handoff': {
                'schema': handoff.get('schema'),
                'revision': handoff_revision or None,
                'handoffAt': handoff.get('handoffAt'),
                'fingerprint': handoff_fingerprint or None,
            },
        },
        'narration': {
            'text': narration.get('text') or '\n'.join(s['text'] for s in narration.get('segments', [])),
            'textRole': narration.get('textRole') or 'current spoken text',
            'originalText': narration.get('originalText'),
            'originalTextRole': narration.get('originalTextRole') or 'immutable source script',
            'dialogueRevision': narration.get('dialogueRevision'),
            'duration': narration.get('duration'),
            'audio': {k: v for k, v in (narration.get('audio') or {}).items() if k != 'sha256'},
            'audioSha256': (narration.get('audio') or {}).get('sha256'),
            'segments': gap_contract['segments'],
            'gaps': gap_contract['gaps'],
            'gapDetails': gap_contract['gapDetails'],
            'leadIn': gap_contract['leadIn'],
            'tailPadding': gap_contract['tailPadding'],
            'gapPolicy': gap_contract['gapPolicy'],
            'subtitleCues': narration.get('subtitleCues', []),
            'timingPolicy': {
                'authoritativeFields': ['chunks[*].actual_start', 'chunks[*].actual_end'],
                'estimatedFieldsUsed': False,
            },
            'sourceTaskId': narration.get('taskId') or narration.get('sourceTaskId'),
            'handoffRevision': handoff_revision or None,
        },
        'dialogue': {
            'schema': dialogue_source.get('schema'), 'mode': dialogue_source.get('mode') or 'narration',
            'speakers': dialogue_source.get('speakers') or [],
            'narratorSpeakerId': dialogue_source.get('narratorSpeakerId') or '',
            'dialogueRevision': dialogue_source.get('dialogueRevision'),
            'audioRevision': dialogue_source.get('audioRevision') or None,
            'mergeFingerprint': dialogue_source.get('mergeFingerprint') or None,
            'modelFingerprints': dialogue_source.get('modelFingerprints') or {},
            'instanceBindings': dialogue_source.get('instanceBindings') or [],
            'speakingInstancePolicy': 'Plan dialogueSegments[].character must equal this segment instanceId. '
                                      'instanceId is not the character asset ID and not the voice ID.',
            'segments': [{
                'id': item.get('id'), 'speakerId': item.get('speakerId'),
                'speakerLabel': item.get('speakerLabel'), 'characterId': item.get('characterId') or None,
                'instanceId': item.get('instanceId'),
                'voiceProfileId': item.get('voiceProfileId'), 'text': item.get('text'),
                'actual_start': item.get('actual_start'), 'actual_end': item.get('actual_end'),
                'duration': item.get('duration'), 'pauseAfter': item.get('pauseAfter'),
                'speakingMode': item.get('speakingMode') or ('character' if item.get('characterId') else 'narrator'),
                'speakingCharacterId': item.get('characterId') or None,
                'speaking': bool(item.get('characterId')),
                'lipSyncClaim': item.get('lipSyncClaim') or 'none — no phoneme-level lip-sync; native speech animation only',
            } for item in gap_contract['segments']],
            'estimatedFieldsUsed': False,
            'policy': dialogue_source.get('policy') or
                      'speaker and character instance are distinct; narrator is off-screen; '
                      'speaking character requires a valid characterId binding; no phoneme lip-sync.',
        },
        'characters': {
            'count': len(people), 'items': people,
            'humanTemplates': [item for item in people if item.get('source') == 'V2 catalog'],
            'customHumans': [item for item in people if item.get('source') != 'V2 catalog'],
            'animalTemplates': animal_templates,
            'customAnimals': animal_items,
            'customAnthropomorphic': anthro_items,
            'snapshots': project.get('snapshots') or {},
            'note': 'Giữ nguyên characterId + snapshot của một nhân vật xuyên các scene. Animal dùng baseSpecies; anthropomorphic dùng geometryProfile + config snapshot. Chỉ action trong compatibleActions được phép.',
        },
        'characterCapabilities': data['catalog'].get('characterCapabilities') or {},
        'actionCompatibility': data['catalog'].get('actionCompatibility') or {},
        'petActions': {
            'groups': data['catalog'].get('petActionGroups') or list((data['catalog'].get('petActionsByGroup') or {}).keys()),
            'ids': pet_action_ids(data),
            'byGroup': data['catalog'].get('petActionsByGroup') or {},
            'expressions': data['catalog'].get('petExpressions') or [],
            'note': 'Khoá dog/cat/rabbit trong petActions là NHÓM loài, không phải action. Không dùng action người cho thú.',
        },
        'actions': {
            'count': len(actions), 'items': actions,
            'note': f'{len(library.get("combos", []))} combo / alias / variant được liệt kê riêng; '
                    f'không quảng bá {len(actions)} mục thành {len(actions)} chuyển động độc lập.',
            'combos': library.get('combos', []),
        },
        'expressions': library.get('expressions', []),
        'backgrounds': backgrounds,
        'props': library.get('props', []) + library.get('heldProps', []),
        'cameras': library.get('camera', {}),
        'transitions': [{'id': 'cut', 'productionReady': True},
                        {'id': 'fade', 'productionReady': False, 'reason': 'không có transition fade trong runtime 2D'}],
        'actionQualification': {
            'source': 'tools/m5_action_catalog.py',
            'sourceDigest': qualification['digest'],
            'counts': qualification['counts'].get('primaryQualification') or {},
            'policy': 'Runtime definition evidence is not visual sign-off. No action is '
                      'granted sign-off without an explicit review record.',
        },
        'actionReview': {
            'source': review_overlay['source'],
            'sha256': review_overlay['sha256'],
            'summary': review_overlay['summary'],
            'byAction': review_overlay['byAction'],
            'policy': 'Timeline duration measurements are timing evidence only; they never '
                      'grant visual approval or change defaultDuration.',
        },
        'constraints': {
            'noArbitraryCode': True, 'noPerVideoCoding': True, 'absoluteTimestamps': True,
            'audioStretch': False, 'autoSilence': False, 'talkingRequiresPlan': True,
        },
    }


def instructions_for(context):
    project = context['project']
    context_revision = context.get('contextRevision')
    action_items = (context.get('actions') or {}).get('items') or []
    production_ready = [item['id'] for item in action_items if item.get('productionReady')]
    visual_approved = [item['id'] for item in action_items
                       if item.get('visualStatus') == APPROVED_TIER]
    prop_unverified = [item['id'] for item in action_items
                       if item.get('prop') and not item.get('propInteractionVerified')]
    measured = [(item['id'], item['measuredDuration']['durationSeconds']['median'])
                for item in action_items if isinstance(item.get('measuredDuration'), dict)]
    measured.sort(key=lambda pair: pair[1])
    animal_assets = (context.get('characters') or {}).get('customAnimals') or []
    animal_line = ('Animal assets hợp lệ (stable ID → baseSpecies): '
                   + ', '.join(f'`{a["id"]}` → `{a.get("baseSpecies")}`' for a in animal_assets) + '.') \
        if animal_assets else 'Không có animal asset tùy biến trong project này.'
    lines = [
        '# AI Director Instructions',
        '',
        f"Schema: `{SCHEMA_VERSION}` · Project: `{project['id']}` · {project['orientation']} "
        f"{project['resolution']['width']}×{project['resolution']['height']} @ {project['fps']} FPS.",
        f"Catalog hash: `{project['catalogHash']}`. Narration duration: `{project['narrationDuration']}s`.",
        f"Context revision: `{context_revision}` · Handoff revision: `{project.get('handoff', {}).get('revision')}`.",
        'Thời lượng narration lấy từ `chunks[*].actual_start`/`actual_end`; `estimated_*` chỉ để lên kế hoạch.',
        '',
        'Bạn là đạo diễn. Trả về **một JSON object duy nhất**, không markdown, không HTML, không CSS, không JS.',
        'Chỉ dùng ID có trong `ai-director-context.json`. Không bịa action ID, character ID hay background ID.',
        '`actionQualification` là bằng chứng định nghĩa runtime, không phải nghiệm thu hình ảnh; '
        'không được tự nâng trạng thái nghiệm thu hình ảnh. `defaultDuration` là gợi ý theo số bước, không phải thời lượng đo được.',
        'Động vật nằm ở `characters.customAnimals` / `animalTemplates`; dùng stable ID làm `assetId`, '
        'runtime sẽ chuyển sang `baseSpecies + config snapshot`. Không truyền custom ID vào `species`.',
        '`petActions.groups` là nhóm loài (dog/cat/rabbit), KHÔNG phải action ID; action thú chỉ lấy từ '
        '`petActions.byGroup[nhóm]` / `petActions.ids`. Không dùng action người cho thú và ngược lại.',
        'Mood của thú chỉ lấy từ `petActions.expressions`; mọi action/cảm xúc đều giữ trạng thái PARTIAL '
        'cho đến khi có nghiệm thu hình ảnh riêng.',
        animal_line,
        'Anthropomorphic assets hợp lệ nằm ở `characters.customAnthropomorphic`; dùng stable ID làm '
        '`assetId` và giữ `geometryProfile` từ context. Chỉ dùng action/expression trong '
        '`compatibleActions`/`compatibleExpressions`; runtime là humanoid mở rộng geometry, không phải thú bốn chân.',
        '`characterCapabilities.types` cho biết type nào có factory thật. Chỉ type có `supported=true` '
        'và profile được runtime-probe mới được đưa vào plan; trạng thái thẩm mỹ vẫn là PENDING_USER.',
        '`actionCompatibility` mô tả characterType/rigFamily/species được phép của từng action; '
        'mảng rỗng nghĩa là "chưa khai báo", không phải "đã chứng minh là không có".',
        '`speakerId`, `voiceProfileId`, `characterId` và `instanceId` là bốn định danh riêng. '
        'Không suy luận người nói từ voice ID. Với dialogue, `dialogueSegments[].character` PHẢI bằng '
        '`instanceId` của segment đó; `instanceBindings` là nguồn chuẩn. Cùng asset cho hai instance '
        'được phép nhưng hai instance vẫn phải khác nhau.',
        '`narration.text` là current spoken text theo revision hiện hành; `narration.originalText` là '
        'kịch bản gốc bất biến, không được thay trong Director JSON. Mọi plan/compile/render phải cùng '
        '`contextRevision`, `dialogueRevision` và `audioRevision` với context hiện hành.',
        'Narrator ngoài hình nằm trên audio master nhưng KHÔNG kích hoạt miệng nhân vật. Gap/tail vẫn '
        'phải nằm trong scene phủ timeline. Không tự đổi voice, script hay actual timestamp.',
        '',
        '## Cấu trúc tối thiểu',
        '',
        '```json',
        '{',
        f'  "schemaVersion": "{SCHEMA_VERSION}",',
        f'  "projectId": "{project["id"]}",',
        f'  "catalogHash": "{project["catalogHash"]}",',
        f'  "contextRevision": "{context_revision or ""}",',
        '  "narrationRef": { "audioSha256": "...", "duration": 0 },',
        '  "totalDuration": 0,',
        f'  "orientation": "{project["orientation"]}",',
        '  "resolution": { "width": 0, "height": 0 },',
        '  "fps": 30,',
        '  "casting": [{ "instance": "con", "characterId": "u_...", "snapshotRef": "live" }],',
        '  "scenes": [{',
        '    "id": "s1", "start": 0, "end": 0, "background": "living-room",',
        '    "characters": [{ "instance": "con", "assetId": "u_...", "x": 480, "height": 740 }],',
        '    "dialogueSegments": [{ "segmentId": "seg_0", "character": "con", "talking": true }],',
        '    "actions": [{ "id": "a1", "at": 1.2, "character": "con", "action": "wave" }],',
        '    "expressions": [{ "at": 0, "character": "con", "expression": "happy" }],',
        '    "props": [{ "kind": "chair", "x": 640, "height": 760 }],',
        '    "cameraTracks": [{ "at": 0, "shot": "wide" }],',
        '    "transitions": [{ "at": 12.0, "type": "cut" }]',
        '  }]',
        '}',
        '```',
        '',
        '## Quy tắc bắt buộc',
        '',
        '- Mọi `start`, `end`, `at` là **giây tuyệt đối** tính từ đầu audio. Không cộng dồn duration để dời segment sau.',
        '- Dùng đúng 100% narration segment, mỗi segment một lần. Không cắt, kéo, tăng tốc hay chèn silence.',
        '- Giữ gap của TaoGiongDoc. Action phải nằm trong khoảng được phân bổ; nếu không vừa, báo lỗi thay vì tự thay thế.',
        '- `talking: true` mới cho native speech animation, chỉ khi `character` khớp instance đang nói; '
        'không tự động cho mọi nhân vật nói theo voice-over. Đây là nhép miệng theo thời lượng native, '
        'không phải phoneme-level lip-sync.',
        '- Voice-over độc lập với action: dùng `talking:false` cho nhân vật đang diễn trong lúc có narration; '
        'narrator spoken segment luôn giữ `talking:false`.',
        '- Action người nghe có thể chạy `together` với speech nếu khác instance và không xung đột kênh; '
        'action cùng instance đang nói chỉ được phép khi channel tương thích đã kiểm chứng, nếu không báo lỗi.',
        '- Nhiều nhân vật có thể diễn đồng thời nếu action không xung đột; tại một timestamp, '
        'mỗi instance chỉ được gán một action và phải nằm trọn trong scene được phân bổ.',
        '- Mọi scene phải được phủ liên tục từ 0 đến `totalDuration`; không được bỏ narration segment, '
        'không tự cắt action tại ranh giới scene. Scene có phần dư idle được phép kết thúc sớm hơn '
        'compile thô miễn là timeline cuối khớp audio.',
        '- `measuredDuration` chỉ áp dụng cho chính action đó; alias/variant/combo không kế thừa tự động. '
        'Prop và partner phải có trong `casting`/`props` thì mới dùng action yêu cầu chúng.',
        '- Cùng một `instance` ở nhiều scene phải giữ nguyên `characterId` và `snapshotRef`.',
        '- Chỉ `cut` được hỗ trợ. Không dùng fade/dissolve; không đưa HTML/CSS/JS hay đường dẫn file vào plan.',
        '- Phụ đề lấy subtitleCues đã import, không tự sinh từ duration của scene.',
        '',
        '## Catalog',
        '',
        f"- {len(action_items)} action entries gồm action thật, alias, variant và combo — "
        f"xem kỹ `kind`. productionReady (explicit visual approval): "
        f"{', '.join(production_ready) if production_ready else 'none'}. "
        'Runtime hay timing measurement không tự động cấp visual-approved.',
        '- Các action có prop chưa `interactionVerified`: '
        f"{', '.join(prop_unverified[:12]) if prop_unverified else 'none'}"
        f"{' …' if len(prop_unverified) > 12 else ''}.",
        '- `measuredDuration` là thời lượng timeline đo bằng browser thật, chỉ là bằng chứng timing; '
        '`defaultDuration` vẫn là gợi ý theo số bước. Không tự coi một action là visual-approved.',
        f"- Background: {', '.join(item['id'] for item in context['backgrounds'])}.",
        f"- Camera: {', '.join(str(value) for value in context['cameras'].get('shotValues', []) if isinstance(value, str))}.",
    ]
    return '\n'.join(lines) + '\n'


# ── Director Plan validation ───────────────────────────────────────────────

def _walk_strings(value, path='plan'):
    if isinstance(value, dict):
        for key, item in value.items():
            key_text = str(key)
            if re.fullmatch(r'(?:__proto__|prototype|constructor)', key_text, re.I):
                yield path + '.' + key_text, '__proto__'
            if re.search(r'(?:^|_)(?:html|css|js|javascript|code|eval|exec|shell)(?:$|_)', key_text, re.I):
                yield path + '.' + key_text, str(item)
            yield from _walk_strings(item, path + '.' + key_text)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _walk_strings(item, f'{path}[{index}]')
    elif isinstance(value, str):
        yield path, value


def validate_plan(project, plan):
    errors, warnings = [], []
    if not isinstance(plan, dict):
        return {'ok': False, 'errors': ['plan must be a JSON object'], 'warnings': warnings}
    for path, value in _walk_strings(plan):
        if FORBIDDEN_CODE.search(value) or FORBIDDEN_PATH.search(value):
            errors.append(f'{path}: arbitrary code or path traversal is not allowed')
        # M5.4: unsupported families must never reach a production plan.
        if path.endswith('characterType') and value not in ('human', 'animal', 'anthropomorphic'):
            errors.append(f'{path}: characterType {value!r} has no verified runtime')
        if path.endswith('rigFamily') and value not in ('humanoid', 'quadruped', 'humanoid_compatible'):
            errors.append(f'{path}: rigFamily {value!r} has no implemented runtime')
    if plan.get('schemaVersion') != SCHEMA_VERSION:
        errors.append(f'schemaVersion: expected {SCHEMA_VERSION!r}')
    if plan.get('projectId') != project.get('id'):
        errors.append('projectId: does not match the open project')
    if plan.get('catalogHash') != catalog_hash():
        errors.append('catalogHash: does not match the exported catalog')
    handoff = project.get('m5Handoff') if isinstance(project.get('m5Handoff'), dict) else {}
    fingerprint = str(handoff.get('fingerprint') or '')
    revision = int(handoff.get('revision') or 0)
    expected_revision = (
        f'{revision}:{fingerprint[:16]}' if revision and fingerprint
        else (fingerprint[:16] if fingerprint else None)
    )
    if expected_revision and 'contextRevision' in plan and plan.get('contextRevision') != expected_revision:
        errors.append('contextRevision: does not match the exported AI Context for this narration revision')
    narration = project.get('narration') or {}
    reference = plan.get('narrationRef') or {}
    if reference.get('audioSha256') != (narration.get('audio') or {}).get('sha256'):
        errors.append('narrationRef.audioSha256: does not match the imported audio')
    if abs(float(reference.get('duration') or 0) - float(narration.get('duration') or 0)) > FRAME:
        errors.append('narrationRef.duration: does not match the imported audio duration')
    if abs(float(plan.get('totalDuration') or 0) - float(narration.get('duration') or 0)) > FRAME:
        errors.append('totalDuration: must equal the narration duration exactly')
    if plan.get('orientation') != project.get('orientation'):
        errors.append('orientation: does not match the project')
    if plan.get('resolution') != project.get('resolution'):
        errors.append('resolution: does not match the project')
    if plan.get('fps') != project.get('fps'):
        errors.append('fps: does not match the project')

    data = load_catalogs()
    people = set(known_people())
    animals = known_animals()
    anthros = known_anthros()
    profiles = data['catalog'].get('anthropomorphicProfiles') or {}
    pet_ids = pet_action_ids(data)
    pet_expr_ids = set(data['catalog'].get('petExpressions') or [])
    capabilities = data['catalog'].get('petCapabilities') or {}
    action_ids = {item['id'] for item in data['library'].get('actions', [])}
    expression_ids = {item['id'] for item in data['library'].get('expressions', [])}
    background_ids = {item['id'] for item in data['backgrounds'].get('items', [])}
    prop_ids = {item['id'] for item in data['library'].get('props', [])}
    prop_ids |= {item['id'] for item in data['library'].get('heldProps', [])}
    prop_kinds = {item['kind'] for item in data['library'].get('props', [])}
    actions_meta = {item['id']: item for item in data['library'].get('actions', [])}
    shot_values = set(data['library'].get('camera', {}).get('shotValues', []))
    duration = float(narration.get('duration') or 0)
    segments = {item['id']: item for item in narration.get('segments', [])}
    dialogue_source = narration.get('dialogue') if isinstance(narration.get('dialogue'), dict) else {}
    instance_bindings = {}
    for item in dialogue_source.get('instanceBindings') or []:
        if isinstance(item, dict) and item.get('segmentId') in segments:
            instance_bindings[item['segmentId']] = item
    dialogue_revision = narration.get('dialogueRevision') or dialogue_source.get('dialogueRevision')
    if dialogue_revision is not None and plan.get('dialogueRevision') is not None \
            and str(plan.get('dialogueRevision')) != str(dialogue_revision):
        errors.append('dialogueRevision: stale plan does not match the current dialogue revision')
    if dialogue_revision and 'dialogueRevision' not in plan:
        warnings.append(f'dialogueRevision {dialogue_revision!r} is missing from the plan; legacy plans are still accepted')
    plan_audio_revision = plan.get('audioRevision')
    current_audio_revision = (narration.get('audio') or {}).get('revision')
    if plan_audio_revision is not None and plan_audio_revision != current_audio_revision:
        errors.append('audioRevision: stale plan does not match the imported audio revision')
    if dialogue_source.get('audioRevision') and dialogue_source.get('audioRevision') != current_audio_revision:
        errors.append('dialogue audioRevision: attached narration is stale; merge the current dialogue revision first')
    casting = {item.get('instance'): item for item in (plan.get('casting') or [])
               if isinstance(item, dict) and isinstance(item.get('instance'), str)}
    asset_kind = {instance: ('animal' if item.get('characterId') in animals
                             else 'anthropomorphic' if item.get('characterId') in anthros else 'human')
                  for instance, item in casting.items()}
    animal_species = {instance: animals[item['characterId']].get('baseSpecies')
                      for instance, item in casting.items() if item.get('characterId') in animals}
    anthro_profile = {instance: anthros[item['characterId']].get('geometryProfile')
                      for instance, item in casting.items() if item.get('characterId') in anthros}
    for instance, item in casting.items():
        if item.get('characterId') not in people and item.get('characterId') not in animals and item.get('characterId') not in anthros:
            errors.append(f'casting.{instance}.characterId: unknown character {item.get("characterId")!r}')
        if item.get('characterId') in anthros and anthro_profile[instance] not in profiles:
            errors.append(f'casting.{instance}.geometryProfile: unsupported profile {anthro_profile[instance]!r}')
    shared_assets = {}
    for instance, item in casting.items():
        shared_assets.setdefault(item.get('characterId'), set()).add(instance)
    for asset, instances_for_asset in shared_assets.items():
        if asset and len(instances_for_asset) > 1:
            warnings.append(f'casting: asset {asset!r} is shared by distinct instances '
                            f'{", ".join(sorted(instances_for_asset))}; keep speaking instance bindings distinct')
    scenes = plan.get('scenes')
    if not isinstance(scenes, list) or not scenes:
        errors.append('scenes: a non-empty array is required')
        return {'ok': False, 'errors': errors, 'warnings': warnings}
    seen_scenes, used_segments, continuity = set(), set(), {}
    last_end = 0.0
    for index, scene in enumerate(scenes):
        where = f'scenes[{index}]'
        if not isinstance(scene, dict):
            errors.append(f'{where}: must be an object'); continue
        sid = scene.get('id')
        if not isinstance(sid, str) or not SCENE_ID_RE.fullmatch(sid):
            errors.append(f'{where}.id: invalid scene id'); continue
        if sid in seen_scenes:
            errors.append(f'{where}.id: duplicate scene id {sid!r}')
        seen_scenes.add(sid)
        start, end = scene.get('start'), scene.get('end')
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)) or end <= start:
            errors.append(f'{where}: start/end must be numbers with end > start'); continue
        start, end = float(start), float(end)
        if start < -FRAME or end > duration + FRAME:
            errors.append(f'{where}: start/end outside narration duration {duration:.3f}s')
        if start + FRAME < last_end:
            errors.append(f'{where}: overlaps the previous scene (starts {start:.3f}s before {last_end:.3f}s)')
        elif start - last_end > 0.25:
            warnings.append(f'{where}: {start - last_end:.2f}s of the timeline has no scene')
        last_end = max(last_end, end)
        if scene.get('background') not in background_ids:
            errors.append(f'{where}.background: unknown background {scene.get("background")!r}')
        instances = set()
        for n, who in enumerate(scene.get('characters') or []):
            tag = f'{where}.characters[{n}]'
            if not isinstance(who, dict) or not isinstance(who.get('instance'), str):
                errors.append(f'{tag}: needs an instance name'); continue
            instance = who['instance']
            if instance in instances:
                errors.append(f'{tag}: duplicate instance {instance!r}')
            instances.add(instance)
            if who.get('assetId') not in people and who.get('assetId') not in animals and who.get('assetId') not in anthros:
                errors.append(f'{tag}.assetId: unknown character {who.get("assetId")!r}')
            if instance not in casting:
                errors.append(f'{tag}: instance missing from casting')
            prev = continuity.setdefault(instance, (who.get('assetId'), who.get('snapshotRef')))
            if prev != (who.get('assetId'), who.get('snapshotRef')):
                errors.append(f'{tag}: character continuity broken for {instance!r}')
            if not isinstance(who.get('x'), (int, float)) or not isinstance(who.get('height'), (int, float)):
                errors.append(f'{tag}: x and height are required numbers')
        for n, who in enumerate(scene.get('characters') or []):
            if isinstance(who, dict) and who.get('faces') and who['faces'] not in instances:
                warnings.append(f'{where}.characters[{n}].faces: {who["faces"]!r} is not declared in this scene')
        speaking = {}
        occupancy = {}
        for n, line in enumerate(scene.get('dialogueSegments') or []):
            tag = f'{where}.dialogueSegments[{n}]'
            if not isinstance(line, dict) or line.get('segmentId') not in segments:
                errors.append(f'{tag}.segmentId: unknown narration segment'); continue
            seg_id = line['segmentId']
            if seg_id in used_segments:
                errors.append(f'{tag}: segment {seg_id!r} referenced more than once')
            used_segments.add(seg_id)
            talking = line.get('talking', True)
            if not isinstance(talking, bool):
                errors.append(f'{tag}.talking: must be true (dialogue) or false (voice-over)')
                talking = True
            segment = segments[seg_id]
            binding = instance_bindings.get(seg_id)
            expected_instance = binding.get('instanceId') if binding else None
            if expected_instance and line.get('character') != expected_instance:
                errors.append(f'{tag}.character: expected speaking instance {expected_instance!r}; '
                              f'got {line.get("character")!r} (voice ID or asset ID is not an instance)')
            if binding and line.get('speakerId') and line['speakerId'] != binding.get('speakerId'):
                errors.append(f'{tag}.speakerId: wrong speaker binding for this segment')
            if binding and not binding.get('speaking'):
                if talking:
                    errors.append(f'{tag}.talking: narrator/off-screen segment must use talking:false')
            elif line.get('character') not in instances:
                errors.append(f'{tag}.character: character is not in this scene')
            if binding and binding.get('characterId') and expected_instance:
                bound_asset = next((who for who in (scene.get('characters') or [])
                                    if isinstance(who, dict) and who.get('instance') == expected_instance), None)
                if bound_asset and bound_asset.get('assetId') != binding['characterId']:
                    errors.append(f'{tag}.character: instance {expected_instance!r} must use character asset '
                                  f'{binding["characterId"]!r}, got {bound_asset.get("assetId")!r}')
            if segment['start'] + FRAME < start or segment['end'] - FRAME > end:
                errors.append(f'{tag}: segment time {segment["start"]:.3f}–{segment["end"]:.3f}s outside scene')
            # `talking:false` is narration only: no mouth cue, so it must not reserve the
            # rig.  This is what lets the same character act during its own narration.
            if talking and line.get('character') in instances:
                speaking.setdefault(line['character'], []).append((segment['start'], segment['end']))
        for n, item in enumerate(scene.get('actions') or []):
            tag = f'{where}.actions[{n}]'
            if not isinstance(item, dict):
                errors.append(f'{tag}: must be an object'); continue
            action = item.get('action')
            meta = actions_meta.get(action or {}, {})
            kind = asset_kind.get(item.get('character'), 'human')
            if kind == 'animal':
                species = animal_species.get(item.get('character'))
                allowed = set((capabilities.get(species) or {}).get('actions') or [])
                if action not in allowed:
                    errors.append(f'{tag}.action: {action!r} is not compatible with animal {species!r}')
                if action in action_ids:
                    errors.append(f'{tag}.action: human action {action!r} cannot be used on an animal')
            elif kind == 'anthropomorphic':
                profile = anthro_profile.get(item.get('character'))
                allowed = set((profiles.get(profile) or {}).get('actions') or [])
                if action not in allowed:
                    errors.append(f'{tag}.action: {action!r} is not runtime-verified for anthropomorphic {profile!r}')
                elif item.get('props') or (meta.get('prop') and _has_prop(scene, meta['prop'])):
                    allowed_props = set((profiles.get(profile) or {}).get('props') or [])
                    if meta.get('prop') not in allowed_props:
                        errors.append(f'{tag}.action: prop {meta.get("prop")!r} is not verified for anthropomorphic {profile!r}')
            else:
                if action not in action_ids:
                    errors.append(f'{tag}.action: unknown action {action!r}')
                if action in pet_ids:
                    errors.append(f'{tag}.action: pet-only action {action!r} cannot be used on a human')
            if item.get('character') not in instances:
                errors.append(f'{tag}.character: character is not in this scene')
            at = item.get('at')
            if not isinstance(at, (int, float)) or not start - FRAME <= at <= end + FRAME:
                errors.append(f'{tag}.at: outside scene bounds')
            if isinstance(at, (int, float)) and any(
                    a - FRAME <= at <= b + FRAME for a, b in speaking.get(item.get('character'), [])):
                errors.append(f'{tag}: action at {at:.3f}s overlaps {item.get("character")!r} speaking — '
                              'use another character or place it in a gap (actions appended after `say` shift later captions)')
            hint = float(meta.get('durationHint') or 1.4)
            finish = at + float(item.get('duration') or hint)
            if finish > end + 0.25:
                errors.append(f'{tag}: action ends {finish:.2f}s, after scene end {end:.2f}s — choose a shorter action or a wider scene')
            key = item.get('character')
            for other in occupancy.get(key, []):
                if at < other[1] and other[0] < finish:
                    errors.append(f'{tag}: action overlaps {other[2]} for {key!r}')
            occupancy.setdefault(key, []).append((at, finish, item.get('id') or tag))
            if meta.get('prop') and not _has_prop(scene, meta['prop']):
                errors.append(f'{tag}: action requires prop {meta["prop"]!r}, not present in the scene')
            if item.get('action') not in VERIFIED_ACTIONS:
                warnings.append(f'{tag}: {item.get("action")!r} is catalog-only, not production-ready')
            if item.get('action') in UNVERIFIED_INTERACTIONS:
                warnings.append(f'{tag}: visual quality of {item.get("action")!r} is PARTIAL')
            measured = m51_action_review()['byAction'].get(item.get('action'))
            if measured:
                span = measured['durationSeconds']
                warnings.append(
                    f'{tag}: M5.1 runtime measured {span["min"]:.2f}–{span["max"]:.2f}s '
                    f'({measured["measurementCount"]} browser runs, median {span["median"]:.2f}s); '
                    f'planned {float(item.get("duration") or hint):.2f}s; '
                    f'{measured["status"]} — definition/timing evidence only, no visual approval')
        for n, item in enumerate(scene.get('expressions') or []):
            tag = f'{where}.expressions[{n}]'
            if not isinstance(item, dict):
                errors.append(f'{tag}: must be an object'); continue
            expression = item.get('expression')
            kind = asset_kind.get(item.get('character'), 'human')
            if kind == 'animal':
                if expression not in pet_expr_ids:
                    errors.append(f'{tag}.expression: unknown pet expression {expression!r}')
            elif kind == 'anthropomorphic':
                allowed = set((profiles.get(anthro_profile.get(item.get('character'))) or {}).get('expressions') or [])
                if expression not in allowed:
                    errors.append(f'{tag}.expression: {expression!r} is not supported by anthropomorphic profile')
            elif expression not in expression_ids:
                errors.append(f'{tag}.expression: unknown expression {expression!r}')
            if item.get('character') not in instances:
                errors.append(f'{tag}.character: character is not in this scene')
            if not isinstance(item.get('at'), (int, float)) or not start - FRAME <= item['at'] <= end + FRAME:
                errors.append(f'{tag}.at: outside scene bounds')
        for n, item in enumerate(scene.get('props') or []):
            tag = f'{where}.props[{n}]'
            if not isinstance(item, dict):
                errors.append(f'{tag}: must be an object'); continue
            if item.get('kind') not in prop_kinds and item.get('id') not in prop_ids:
                errors.append(f'{tag}: unknown prop {item.get("kind") or item.get("id")!r}')
            if not isinstance(item.get('x'), (int, float)):
                errors.append(f'{tag}.x: required number')
        for n, item in enumerate(scene.get('cameraTracks') or []):
            tag = f'{where}.cameraTracks[{n}]'
            if not isinstance(item, dict):
                errors.append(f'{tag}: must be an object'); continue
            if item.get('shot') not in shot_values:
                errors.append(f'{tag}.shot: unsupported shot {item.get("shot")!r}')
            if not isinstance(item.get('at'), (int, float)) or not start - FRAME <= item['at'] <= end + FRAME:
                errors.append(f'{tag}.at: outside scene bounds')
        for n, item in enumerate(scene.get('transitions') or []):
            tag = f'{where}.transitions[{n}]'
            if not isinstance(item, dict) or item.get('type') not in SUPPORTED_TRANSITIONS:
                errors.append(f'{tag}.type: only {", ".join(sorted(SUPPORTED_TRANSITIONS))} is supported')
    missing = sorted(set(segments) - used_segments)
    if missing:
        errors.append('narration segments not used by any scene: ' + ', '.join(missing[:12]))
    if scenes and last_end < duration - 0.25:
        warnings.append(f'{duration - last_end:.2f}s of narration after the final scene has no scene')
    return {'ok': not errors, 'errors': errors, 'warnings': warnings,
            'info': {'scenes': len(scenes), 'segments': len(used_segments), 'catalogHash': catalog_hash()}}


def _has_prop(scene, prop):
    needed = str(prop).lower()
    for item in scene.get('props') or []:
        if str(item.get('kind') or item.get('id') or '').lower() == needed:
            return True
    for item in scene.get('characters') or []:
        holds = item.get('holds')
        values = list(holds.values()) if isinstance(holds, dict) else ([holds] if holds else [])
        if any(str(value).lower() == needed for value in values):
            return True
    return False


# ── Absolute-timeline compiler adapter ────────────────────────────────────

def ensure_build_env():
    env = os.environ.copy()
    env['PYTHONUTF8'] = '1'
    env['PYTHONIOENCODING'] = 'utf-8'
    if not env.get('CHROME'):
        for path in (r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                     r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'):
            if os.path.isfile(path):
                env['CHROME'] = path
                break
    if os.name == 'nt':
        for path in (r'C:\Program Files\Git\bin', r'C:\Program Files\Git\usr\bin'):
            if os.path.isdir(path):
                env['PATH'] = path + os.pathsep + env.get('PATH', '')
                break
    return env


def scene_identity(project_id, scene_id):
    return f'm4_{project_id}_{scene_id}'[:63]


def background_image(scene, orientation):
    data = load_catalogs()
    entry = next((item for item in data['backgrounds'].get('items', [])
                  if item['id'] == scene.get('background')), None)
    if not entry:
        return None
    image = entry.get('verticalImage') if orientation == 'vertical' and entry.get('verticalImage') else entry.get('image')
    return '../data/backgrounds/' + image


def estimate_duration(item, library):
    if item.get('kind') == 'speech':
        return item['end'] - item['at']
    if item.get('kind') == 'action':
        meta = next((a for a in library.get('actions', []) if a['id'] == item.get('action')), {})
        return max(0.2, float(item.get('duration') or meta.get('durationHint') or 1.4))
    return 0.25


def plan_events(project, plan, scene, scene_start):
    """Turn the Director Plan into absolute-time events for one scene."""
    events = []
    for line in scene.get('dialogueSegments') or []:
        segment = next(s for s in project['narration']['segments'] if s['id'] == line['segmentId'])
        events.append({'kind': 'speech', 'at': round(segment['start'] - scene_start, 6),
                       'end': round(segment['end'] - scene_start, 6), 'segment': segment,
                       'character': line['character'], 'talking': bool(line.get('talking'))})
    for item in scene.get('actions') or []:
        events.append(dict(item, kind='action', at=round(item['at'] - scene_start, 6)))
    for item in scene.get('expressions') or []:
        events.append(dict(item, kind='expression', at=round(item['at'] - scene_start, 6)))
    for item in scene.get('cameraTracks') or []:
        events.append(dict(item, kind='camera', at=round(item['at'] - scene_start, 6)))
    return sorted(events, key=lambda item: (item['at'], {'speech': 0, 'expression': 1, 'action': 2, 'camera': 3}[item['kind']]))


def make_scene_json(project, plan, scene, waits=None):
    """Build an ordinary Scene JSON; waits are indexed by event slot for re-timing."""
    library = load_catalogs()['library']
    ident = scene_identity(project['id'], scene['id'])
    resolution = plan['resolution']
    script = []
    wait_map = {}
    voiceovers = []
    events = plan_events(project, plan, scene, float(scene['start']))
    scene_instances = {item.get('instance') for item in (scene.get('characters') or [])
                       if isinstance(item, dict)}
    clock = 0.0
    index = 0
    slots = []
    while index < len(events):
        at = events[index]['at']
        if at > clock + 0.005:
            slot = f'w{len(wait_map)}'
            wait = round(max(0.0, at - clock), 4)
            if waits and slot in waits:
                wait = waits[slot]
            wait_map[slot] = wait
            # Chờ bằng đúng nhân vật sẽ diễn tiếp. Nếu dùng nhân vật vừa nói, runtime bắt lượt
            # đó đứng yên thêm 0,55s "về chỗ" + 0,1s stepGap trước khi nhận idle → không bao giờ
            # kéo được timestamp sớm lại (flooring ở 0.05s trong lần đo trước).
            upcoming = events[index]
            who = upcoming.get('character')
            if who not in scene_instances:
                who = scene['characters'][0]['instance']
            script.append({'who': who, 'do': [['idle', wait]]})
            slots.append(('wait', slot))
            clock = at
        group = []
        while index < len(events) and abs(events[index]['at'] - at) < 0.005:
            group.append(events[index]); index += 1
        # Chỉ `talking: true` mới là thoại của rig.  `talking: false` là voice-over:
        # audio + phụ đề đi trên master timeline, còn rig nhận động tác hoàn toàn độc lập.
        speech = next((item for item in group if item['kind'] == 'speech' and item.get('talking')), None)
        for item in group:
            if item['kind'] == 'speech' and not item.get('talking'):
                seg = item['segment']
                audio_source = seg.get('audioRef') or seg.get('audioName')
                voiceover = {
                    'id': seg['id'], 'at': round(item['at'], 6),
                    'dur': round(item['end'] - item['at'], 6),
                    'audio': os.path.relpath(audio_source, COMPOSITIONS).replace('\\', '/'),
                    'text': str(seg.get('text') or '').strip(),
                }
                # Off-screen narrator is not a rig instance: keep it only as a caption/audio
                # master event, never as a character turn.
                if item.get('character') in scene_instances:
                    voiceover['character'] = item['character']
                voiceovers.append(voiceover)
        actions = [item for item in group if item['kind'] == 'action']
        expressions = [item for item in group if item['kind'] == 'expression']
        cameras = [item for item in group if item['kind'] == 'camera']
        shot = cameras[0]['shot'] if cameras else None
        if speech:
            seg = speech['segment']
            audio_source = seg.get('audioRef') or seg.get('audioName')
            turn = {'who': speech['character'], 'say': str(seg.get('text') or '').strip(),
                    'audio': os.path.relpath(audio_source, COMPOSITIONS).replace('\\', '/'),
                    'mood': expressions[0]['expression'] if expressions else None,
                    'shot': shot or 'wide'}
            turn = {key: value for key, value in turn.items() if value is not None}
            # Một action trùng lời nói phải chạy SONG SONG (`together`) trên rig KHÁC. Nối sau `say`
            # làm câu dài thêm và đẩy mọi timestamp kế tiếp; validator sẽ chặn action cùng rig.
            together = [turn]
            for item in actions:
                if item['character'] == speech['character']:
                    continue
                steps = []
                offset = item['at'] - speech['at']
                if offset > 0.005:
                    steps.append(['idle', round(offset, 4)])
                steps.append(_action_steps(item))
                together.append({'who': item['character'], 'do': steps, 'shot': False})
            for item in expressions:
                if item['character'] == speech['character']:
                    continue
                together.append({'who': item['character'], 'mood': item['expression'], 'shot': False})
            script.append({'together': together} if len(together) > 1 else turn)
            slots.append(('event', 'speech:' + seg['id']))
            clock = max(clock, speech['end'])
        else:
            turns = []
            for item in actions:
                turn = {'who': item['character'], 'do': [_action_steps(item)]}
                # Leave paired interactions as a bare turn so scene.py can add the
                # partner's matching step; the camera is still carried by the
                # surrounding turns/tracks in the same scene.
                if not _needs_partner_autopair(item, library):
                    turn['shot'] = shot or 'wide'
                turns.append(turn)
                slots.append(('event', 'action:' + str(item.get('id'))))
                clock = max(clock, item['at'] + estimate_duration(item, library))
            for item in expressions:
                turns.append({'who': item['character'], 'mood': item['expression'], 'shot': shot or 'full'})
                slots.append(('event', 'expression:' + str(item.get('at'))))
                clock = max(clock, item['at'] + 0.9)
            if turns:
                script.append({'together': turns} if len(turns) > 1 else turns[0])
            elif cameras:
                turn = {'who': scene['characters'][0]['instance'], 'do': [['idle', 0.25]], 'shot': cameras[0]['shot']}
                script.append(turn)
                slots.append(('event', 'camera:' + str(cameras[0]['at'])))
                clock = max(clock, cameras[0]['at'] + 0.25)
    tail = float(scene['end']) - float(scene['start']) - clock
    if tail > 0.05:
        slot = f'w{len(wait_map)}'
        wait = waits[slot] if waits and slot in waits else round(tail, 4)
        wait_map[slot] = wait
        script.append({'who': scene['characters'][0]['instance'], 'do': [['idle', wait]]})
        slots.append(('wait', slot))
    image = background_image(scene, plan['orientation'])
    data = {
        'id': ident, 'seed': int(scene.get('seed') or 23),
        'width': int(resolution['width']), 'height': int(resolution['height']),
        'background': {'image': image, 'wallDark': scene.get('wallDark') or '#e9e4d8'},
        'characters': [_scene_character(item, plan) for item in scene['characters']],
        'props': [dict(item) for item in (scene.get('props') or [])],
        'script': script, 'voiceover': voiceovers,
        'camera': True, 'captions': bool(plan.get('captions', True)),
        # Director narration uses gaps as small as 0.58s between two lines spoken by the
        # same rig.  The runtime's default 0.1s stepGap plus its 0.55s speech settle
        # makes that physically impossible (minimum 0.75s), so compiled scenes use the
        # runtime's existing stepGap option.  This does not change the runtime, rig or
        # narration; retime_scene still measures and places every speech at its real time.
        'gap': 0, 'leadIn': 0, 'stepGap': 0,
    }
    return data, wait_map, slots


def _action_steps(item):
    action = item.get('action')
    args = item.get('args')
    if isinstance(args, list) and args:
        return [action] + list(args)
    return str(action)


_RUNTIME_COMBOS = None


def runtime_combos():
    """Read the native combo table shared by the runtime and the compiler.

    This is read-only.  The compiler needs it only to know which runtime step
    names a planned combo expands to, so compiled action evidence can be
    matched back to a Director action id.
    """
    global _RUNTIME_COMBOS
    if _RUNTIME_COMBOS is not None:
        return _RUNTIME_COMBOS
    table = {}
    try:
        text = open(os.path.join(GOC, 'runtime', 'combos.js'), encoding='utf-8').read()
        match = re.search(r'BEGIN COMBOS(.*?)END COMBOS', text, re.S)
        if match:
            block = match.group(1)
            start, end = block.find('{'), block.rfind('}')
            if start >= 0 and end > start:
                parsed = json.loads(block[start:end + 1])
                if isinstance(parsed, dict):
                    table = parsed
    except (OSError, ValueError):
        table = {}
    _RUNTIME_COMBOS = table
    return table


def _expand_combo(name, table, seen=None):
    seen = set(seen or ())
    if name not in table or name in seen:
        return [name]
    seen.add(name)
    out = []
    for raw in table[name].get('steps') or []:
        step = raw.get('step') if isinstance(raw, dict) else raw
        if isinstance(step, (list, tuple)) and step:
            child = str(step[0])
        elif isinstance(step, str):
            child = step
        else:
            continue
        if child in table:
            out.extend(_expand_combo(child, table, seen))
        elif child not in {'idle', 'mark', 'mood', 'express'}:
            out.append(child)
    return out or [name]


def _action_runtime_steps(item, library=None):
    """Runtime step names a planned action expands to on its own rig."""
    raw = _action_steps(item)
    names = list(raw) if isinstance(raw, (list, tuple)) else [raw]
    if not names:
        names = [item.get('action')]
    first = names[0]
    if isinstance(first, (list, tuple)) and first:
        first = first[0]
    first = str(first or '')
    library = library if library is not None else load_catalogs()['library']
    meta = next((a for a in library.get('actions', []) if a.get('id') == first), {})
    name = str(meta.get('action') or first)
    table = runtime_combos()
    if name in table:
        return _expand_combo(name, table)
    return [name]


# scene.py只对“裸步骤”回合自动补上对手动作（例如 handOver -> take）。给这些回合
# 附加 `shot` 会让 turn_code 返回 `{ turn: …, shot: … }`，自动配对条件就不再成立。
PARTNER_AUTO_STEPS = {
    'handOver', 'handOverPet', 'handOverBag', 'handshake',
    'highFive', 'hug', 'patShoulder', 'whisper', 'stroke',
}


def _needs_partner_autopair(item, library=None):
    """Whether scene.py must auto-add the partner's matching step for this action."""
    return any(str(name) in PARTNER_AUTO_STEPS
               for name in _action_runtime_steps(item, library))


def _action_targets(project, plan, scene, library=None):
    """One absolute/scene-relative target per planned action in one scene."""
    scene_start = float(scene.get('start') or 0)
    library = library if library is not None else load_catalogs()['library']
    targets = []
    for index, event in enumerate(plan_events(project, plan, scene, scene_start)):
        if event.get('kind') != 'action':
            continue
        relative_at = float(event.get('at') or 0)
        first = str(event.get('action') or '')
        meta = next((a for a in library.get('actions', []) if a.get('id') == first), {})
        hint = float(event.get('duration') or meta.get('durationHint') or 1.4)
        targets.append({
            'id': str(event.get('id') or f'{scene.get("id")}_a{index + 1}'),
            'action': first,
            'character': str(event.get('character') or ''),
            'relativeAt': relative_at,
            'absoluteAt': scene_start + relative_at,
            'plannedDuration': hint,
            'steps': _action_runtime_steps(event, library),
            'item': event,
        })
    return sorted(targets, key=lambda row: (row['relativeAt'], row['id']))


def _measure_action_steps(targets, timings):
    """Match compiled actionSteps to planned actions by rig + runtime name."""
    rows = [row for row in (timings.get('actionSteps') or []) if isinstance(row, dict)]
    cursor, found = {}, {}
    for target in targets:
        who, names = target['character'], set(target['steps'])
        for index in range(cursor.get(who, 0), len(rows)):
            row = rows[index]
            if str(row.get('who')) != who or str(row.get('name')) not in names:
                continue
            start = float(row.get('start') or 0)
            end = float(row.get('end') or (start + float(row.get('duration') or 0)))
            found[target['id']] = {
                'step': str(row.get('name')), 'start': start, 'end': end,
                'duration': round(max(0.0, end - start), 6), 'rowIndex': index,
            }
            cursor[who] = index + 1
            break
    return found


def _action_timing_rows(targets, measurements, scene):
    """Prove compiled action placement against the plan, in absolute time."""
    scene_start, scene_end = float(scene.get('start') or 0), float(scene.get('end') or 0)
    rows = []
    for target in targets:
        measured = measurements.get(target['id'])
        planned_end = target['absoluteAt'] + target['plannedDuration']
        if not measured:
            rows.append({
                'id': target['id'], 'character': target['character'], 'action': target['action'],
                'plannedStart': round(target['absoluteAt'], 6), 'actualStart': None,
                'plannedEnd': round(planned_end, 6), 'actualEnd': None,
                'deltaSeconds': None, 'deltaFrames': None,
                'status': 'MISSING', 'reasons': ['compiled action step not found'],
            })
            continue
        actual_start = scene_start + measured['start']
        actual_end = scene_start + measured['end']
        delta_seconds = measured['start'] - target['relativeAt']
        delta_frames = delta_seconds / FRAME
        beyond = actual_end > scene_end + FRAME + 1e-6
        reasons = []
        if abs(delta_frames) > 1.0 + 1e-9:
            reasons.append(f'start drift {delta_frames:.2f} frames')
        if beyond:
            reasons.append(f'action tail exceeds scene end by {actual_end - scene_end:.3f}s')
        rows.append({
            'id': target['id'], 'character': target['character'], 'action': target['action'],
            'plannedStart': round(target['absoluteAt'], 6), 'actualStart': round(actual_start, 6),
            'plannedEnd': round(planned_end, 6), 'actualEnd': round(actual_end, 6),
            'plannedDuration': round(target['plannedDuration'], 6),
            'actualDuration': measured['duration'],
            'durationSource': 'plan' if target['item'].get('duration') else 'scene library hint (not measured)',
            'deltaSeconds': round(delta_seconds, 6), 'deltaFrames': round(delta_frames, 3),
            'status': 'PASS' if not reasons else 'PARTIAL', 'reasons': reasons,
            'compiledStep': measured['step'],
        })
    return rows


def _scene_character(item, plan):
    result = {key: item[key] for key in ('name', 'id', 'species', 'x', 'height', 'faces', 'holds', 'holdsHidden', 'z', 'on')
              if key in item}
    result.setdefault('name', item.get('instance'))
    casting = next((c for c in plan.get('casting', []) if c.get('instance') == item.get('instance')), {})
    asset = casting.get('characterId')
    if asset in known_animals():
        result['animal'] = asset
        result.pop('id', None)
        result.pop('species', None)
    elif 'id' not in result and 'species' not in result and asset:
        result['id'] = asset
    return result


def apply_caption_style(html, style):
    if not style or '#caption' not in html:
        return html
    safe = {}
    for key in ('fontSize', 'color', 'background', 'maxWidth', 'position', 'bottom', 'top'):
        value = style.get(key)
        if isinstance(value, (str, int, float)) and not FORBIDDEN_CODE.search(str(value)) and len(str(value)) < 80:
            safe[key] = value
    if not safe:
        return html
    css = '#caption{' + ''.join(f'{re.sub("([A-Z])", r"-\\1", k).lower()}:{v}!important;'
                                for k, v in safe.items()) + '}'
    return html.replace('</style>', css + '\n</style>', 1)


def _text_key(value):
    """Compare caption text without source whitespace / line-wrap differences."""
    return ' '.join(str(value or '').split())


def retime_scene(project, plan, scene, out_dir, scene_json, wait_map, slots, rounds=4,
                 progress=None, log=None, cancelled=None, deadline=None):
    import v2_scene_build
    env = ensure_build_env()
    os.environ.update({key: env[key] for key in ('PYTHONUTF8', 'PYTHONIOENCODING', 'CHROME', 'PATH') if key in env})
    scene_file = os.path.join(COMPOSITIONS, scene_json['id'] + '.json')
    write_json(scene_file, scene_json)
    targets = [item for item in plan_events(project, plan, scene, float(scene['start'])) if item['kind'] == 'speech']
    action_targets = _action_targets(project, plan, scene)
    history, result = [], None
    for attempt in range(rounds):
        if cancelled and cancelled():
            return {'ok': False, 'cancelled': True, 'errors': ['cancelled'], 'history': history, 'build': result}
        if deadline and time.time() > deadline:
            return {'ok': False, 'timeout': True, 'errors': ['compile timeout'], 'history': history, 'build': result}
        if log:
            log(f'{scene["id"]}: dựng composition, lượt {attempt + 1}/{rounds}')
        result = v2_scene_build.build(scene_file, out_dir, project.get('snapshots') or {},
                                      {'captionStyle': plan.get('captionStyle') or {},
                                       'storyRules': {'allowUnverifiedInteractions': True}})
        if not result.get('ok'):
            return {'ok': False, 'errors': result.get('errors', [])[:20], 'history': history, 'build': result}
        html_path = os.path.join(out_dir, 'index.html')
        html = open(html_path, encoding='utf-8').read()
        styled = apply_caption_style(html, plan.get('captionStyle') or {})
        if styled != html:
            with open(html_path, 'w', encoding='utf-8', newline='\n') as handle:
                handle.write(styled)
        timings = read_json(os.path.join(out_dir, 'timings.json'), {}) or {}
        lines = timings.get('lines', [])
        measured_actions = _measure_action_steps(action_targets, timings)
        deltas = []
        for slot_index, (kind, name) in enumerate(slots):
            if kind != 'wait' or name not in wait_map:
                continue
            after = next((entry for entry in slots[slot_index + 1:] if entry[0] == 'event'), None)
            if not after:
                continue
            if after[1].startswith('action:'):
                # Absolute action starts are the authority here.  Earlier floats came
                # from estimating the preceding expression/action durations; the
                # compiled timeline reports the real start of each runtime step.
                action_id = after[1].split(':', 1)[1]
                target_item = next((item for item in action_targets if item['id'] == action_id), None)
                measured = measured_actions.get(action_id)
                if not target_item or not measured:
                    continue
                delta = target_item['relativeAt'] - measured['start']
                if abs(delta) > 0.002:
                    wait_map[name] = round(max(0.0, wait_map[name] + delta), 4)
                    deltas.append({'wait': name, 'action': action_id, 'delta': round(delta, 4)})
                continue
            if not after[1].startswith('speech:'):
                continue
            seg_id = after[1].split(':', 1)[1]
            target_item = next((item for item in targets if item['segment']['id'] == seg_id), None)
            target = target_item['at'] if target_item else None
            wanted = _text_key(target_item['segment'].get('text')) if target_item else None
            actual = next((line['start'] for line in lines if _text_key(line.get('text')) == wanted), None) if wanted else None
            if target is None or actual is None:
                continue
            delta = target - actual
            if abs(delta) > 0.002:
                wait_map[name] = round(max(0.0, wait_map[name] + delta), 4)
                deltas.append({'wait': name, 'delta': round(delta, 4)})
        history.append({'attempt': attempt + 1, 'duration': timings.get('duration'),
                        'lines': [{'start': line['start'], 'end': line['end'], 'text': line['text']} for line in lines],
                        'adjusted': deltas})
        if not deltas:
            break
        rebuilt, _, _ = make_scene_json(project, plan, scene, wait_map)
        write_json(scene_file, rebuilt)
    tail_target = float(scene['end']) - float(scene['start'])
    tail_wait = next((name for name in reversed(list(wait_map)) if True), None)
    last_wait = f'w{len(wait_map) - 1}'
    if tail_wait == last_wait and slots and slots[-1] == ('wait', last_wait):
        current = timings.get('duration') or 0
        delta = tail_target - current
        if abs(delta) > FRAME:
            wait_map[last_wait] = round(max(0.0, wait_map[last_wait] + delta), 4)
            rebuilt, _, _ = make_scene_json(project, plan, scene, wait_map)
            write_json(scene_file, rebuilt)
            result = v2_scene_build.build(scene_file, out_dir, project.get('snapshots') or {},
                                          {'captionStyle': plan.get('captionStyle') or {},
                                           'storyRules': {'allowUnverifiedInteractions': True}})
            html = open(html_path, encoding='utf-8').read()
            styled = apply_caption_style(html, plan.get('captionStyle') or {})
            if styled != html:
                with open(html_path, 'w', encoding='utf-8', newline='\n') as handle:
                    handle.write(styled)
    timings = read_json(os.path.join(out_dir, 'timings.json'), {}) or {}
    measured_actions = _measure_action_steps(action_targets, timings)
    action_timing = _action_timing_rows(action_targets, measured_actions, scene)
    return {'ok': bool(result.get('ok')), 'build': result, 'waits': wait_map, 'history': history,
            'slots': slots, 'sceneFile': os.path.relpath(scene_file, GOC).replace('\\', '/'),
            'composition': os.path.relpath(out_dir, GOC).replace('\\', '/'),
            'actionTargets': [{key: value for key, value in target.items() if key != 'item'}
                              for target in action_targets],
            'actionTiming': action_timing}


def compile_plan(project, plan, validate=True, progress=None, log=None, cancelled=None, deadline=None, mark=None):
    """Compile with real per-segment audio, without rewriting the narration record.

    The imported manifest can point every segment at the full narration file.
    Copying that file made every caption last the whole 45.98s and inflated the
    composition; each copy is therefore trimmed to the authoritative
    actual_start/actual_end span before scene.py sees it.
    """
    if validate:
        verdict = validate_plan(project, plan)
        if not verdict['ok']:
            return {'ok': False, 'errors': verdict['errors'], 'warnings': verdict['warnings']}
    total = len(plan.get('scenes') or [])
    segments = list((project.get('narration') or {}).get('segments') or [])
    # Work on copies: audioRef below is a compile input, not a narration edit.
    work = dict(project)
    narration = dict(project['narration'])
    work_segments = [dict(item) for item in segments]
    narration['segments'] = work_segments
    work['narration'] = narration

    os.makedirs(SCENE_AUDIO, exist_ok=True)
    for index, segment in enumerate(work_segments):
        if cancelled and cancelled():
            return {'ok': False, 'cancelled': True, 'errors': ['cancelled'], 'warnings': []}
        if deadline and time.time() > deadline:
            return {'ok': False, 'timeout': True, 'errors': ['compile timeout'], 'warnings': []}
        source = segment.get('audioRef')
        source_abs = source if (source and os.path.isabs(source)) else os.path.join(GOC, str(source or ''))
        if not source or not os.path.isfile(source_abs):
            return {'ok': False, 'errors': [f'{segment["id"]}: segment audio file is missing'], 'warnings': []}
        span = round(float(segment.get('end') or 0) - float(segment.get('start') or 0), 6)
        if span <= 0.05:
            return {'ok': False, 'errors': [f'{segment["id"]}: invalid actual segment span'], 'warnings': []}
        safe_segment = re.sub(r'[^A-Za-z0-9_.-]', '_', str(segment['id']))
        ext = os.path.splitext(source_abs)[1].lower() or '.mp3'
        target = os.path.join(SCENE_AUDIO, f'm4_{project["id"]}_{safe_segment}{ext}')
        try:
            source_duration = float(probe_audio(source_abs).get('duration') or 0)
        except (OSError, ValueError, TypeError):
            source_duration = 0.0
        if source_duration > span + 0.25:
            if log:
                log(f'{segment["id"]}: cắt audio thật {span:.3f}s từ actual_start/actual_end')
            command = ['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{float(segment["start"]):.6f}',
                       '-i', source_abs, '-t', f'{span:.6f}', '-vn', '-ac', '1', '-ar', '24000',
                       '-c:a', 'libmp3lame', '-b:a', '64k', target]
            done = run(command, timeout=300)
            if done.returncode != 0 or not os.path.isfile(target):
                return {'ok': False,
                        'errors': [f'{segment["id"]}: cannot trim segment audio: {done.stderr.strip()[:200]}'],
                        'warnings': []}
        elif os.path.realpath(source_abs) != os.path.realpath(target):
            shutil.copyfile(source_abs, target)
        segment['audioRef'] = target
        if progress:
            progress(min(10, round(10 * (index + 1) / max(1, len(work_segments)))),
                     {'phase': 'audio', 'currentSegment': str(segment['id'])})

    compiled, errors, warnings = [], [], []
    for index, scene in enumerate(plan['scenes']):
        if cancelled and cancelled():
            return {'ok': False, 'cancelled': True, 'errors': ['cancelled'], 'warnings': [], 'scenes': compiled}
        if deadline and time.time() > deadline:
            return {'ok': False, 'timeout': True, 'errors': ['compile timeout'], 'warnings': [], 'scenes': compiled}
        if log:
            log(f'scene {scene["id"]}: bắt đầu ({index + 1}/{total})')
        ident = scene_identity(project['id'], scene['id'])
        out_dir = os.path.join(COMPOSITIONS, ident)
        scene_json, waits, slots = make_scene_json(work, plan, scene)
        result = retime_scene(work, plan, scene, out_dir, scene_json, waits, slots,
                              progress=progress, log=log, cancelled=cancelled, deadline=deadline)
        if result.get('cancelled') or result.get('timeout'):
            return {'ok': False, 'cancelled': result.get('cancelled', False),
                    'timeout': result.get('timeout', False), 'errors': result.get('errors', []),
                    'warnings': [], 'scenes': compiled}
        if not result['ok']:
            errors.append(f'{scene["id"]}: ' + '; '.join(result.get('errors', [])[:3]))
            continue
        scene_warnings = list(result.get('warnings') or [])
        unresolved = [row for row in (result.get('actionTiming') or [])
                      if row.get('status') != 'PASS']
        if unresolved:
            scene_warnings.append(
                f'{scene["id"]}: {len(unresolved)} action(s) outside the one-frame target — '
                'see actionTiming in compile evidence')
        warnings.extend(scene_warnings)
        span = round(float(scene['end']) - float(scene['start']), 6)
        artifacts = composition_artifact_hashes(ident)
        composition_digest = hashlib.sha256(json.dumps(
            {key: artifacts[key] for key in ('index', 'timings', 'build')},
            sort_keys=True).encode('utf-8')).hexdigest()
        compiled.append({'id': scene['id'], 'compositionId': ident, 'start': scene['start'], 'end': scene['end'],
                         'duration': span, 'measuredDuration': (result.get('build') or {}).get('duration'),
                         'sceneJsonSha256': artifacts['sceneJson'],
                         'compositionSha256': composition_digest,
                         'warnings': scene_warnings,
                         **result})
        write_json(os.path.join(out_dir, 'm4-compile.json'),
                   {'projectId': project['id'], 'scene': scene, 'fingerprint': mark,
                    'compileVersion': COMPILE_VERSION, 'waits': result['waits'],
                    'history': result['history'], 'slots': result.get('slots') or [],
                    'actionTargets': result.get('actionTargets') or [],
                    'actionTiming': result.get('actionTiming') or [],
                    'sceneJsonSha256': artifacts['sceneJson'],
                    'compositionSha256': composition_digest, 'compiledAt': utc_now()})
        if log:
            log(f'scene {scene["id"]}: xong ({len(compiled)}/{total})')
        if progress:
            progress(min(85, round(10 + 75 * (index + 1) / max(1, total))),
                     {'phase': 'scenes', 'scenesDone': len(compiled), 'currentScene': str(scene['id']),
                      'totalScenes': total})
    if errors:
        return {'ok': False, 'errors': errors, 'warnings': warnings, 'scenes': compiled}
    if progress:
        progress(90, {'phase': 'sync'})
    return {'ok': True, 'scenes': compiled, 'warnings': warnings,
            'projectId': project['id'], 'revision': plan_revision(plan, mark),
            'duration': work['narration']['duration'], 'compiledAt': utc_now(),
            'fingerprint': mark, 'compileVersion': COMPILE_VERSION}


def audio_sync_report(project, plan, compiled):
    frame = FRAME
    rows, problems = [], []
    for segment in project['narration']['segments']:
        placement = None
        for scene in compiled or []:
            for item in (plan.get('scenes') or []):
                for line in item.get('dialogueSegments') or []:
                    if line.get('segmentId') != segment['id'] or item['id'] != scene['id']:
                        continue
                    timings = read_json(os.path.join(COMPOSITIONS, scene['compositionId'], 'timings.json'), {}) or {}
                    match = next((entry for entry in timings.get('lines', [])
                                  if _text_key(entry.get('text')) == _text_key(segment.get('text'))), None)
                    if match:
                        placement = {'scene': scene['id'], 'start': float(scene['start']) + float(match['start']),
                                     'end': float(scene['start']) + float(match['end'])}
        if not placement:
            problems.append(f'{segment["id"]}: no compiled caption line')
            continue
        delta_start = placement['start'] - segment['start']
        delta_end = placement['end'] - segment['end']
        rows.append({'segmentId': segment['id'], 'text': segment['text'],
                     'scene': placement['scene'], 'sourceStart': segment['start'], 'sourceEnd': segment['end'],
                     'compiledStart': round(placement['start'], 6), 'compiledEnd': round(placement['end'], 6),
                     'deltaStart': round(delta_start, 6), 'deltaEnd': round(delta_end, 6),
                     'framesStart': round(delta_start / frame), 'framesEnd': round(delta_end / frame),
                     'sourceFrameStart': round(segment['start'] / frame), 'compiledFrameStart': round(placement['start'] / frame),
                     'pass': abs(delta_start) <= frame + 0.005 and abs(delta_end) <= frame + 0.005})
        if not rows[-1]['pass']:
            problems.append(f'{segment["id"]}: start Δ{delta_start:.3f}s, end Δ{delta_end:.3f}s exceeds one frame')
    source_segments = project['narration']['segments']
    gaps = [{'after': earlier['id'],
             'declared': round(float(later['start']) - float(earlier['end']), 6),
             'compiled': round(row_later['compiledStart'] - row_earlier['compiledEnd'], 6)}
            for earlier, later, row_earlier, row_later in
            zip(source_segments, source_segments[1:], rows, rows[1:])]
    return {'status': 'PASS' if rows and not problems else 'PARTIAL', 'frameSeconds': frame,
            'rounding': ' timestamps kept in seconds; comparison rounds to nearest 30 FPS frame; no audio stretch ',
            'segments': rows, 'problems': problems, 'audio': project['narration']['audio'],
            'gaps': gaps}


def fingerprint(project, plan):
    digest = hashlib.sha256()
    payload = {'plan': plan, 'narration': project['narration'], 'snapshots': project.get('snapshots') or {},
               'runtime': runtime_snapshot(), 'adapter': ADAPTER_VERSION, 'catalogHash': catalog_hash()}
    digest.update(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode('utf-8'))
    return digest.hexdigest()


def plan_revision(plan, mark):
    """Human-readable identity shown by Director Studio and output listings."""
    return {
        'name': str((plan or {}).get('name') or ''),
        'contextRevision': str((plan or {}).get('contextRevision') or ''),
        'fingerprint': mark,
        'short': str(mark or '')[:12],
    }


def composition_artifact_paths(ident):
    """Files whose bytes define a compiled scene (excluding the report itself)."""
    base = os.path.join(COMPOSITIONS, ident)
    return {
        'sceneJson': os.path.join(COMPOSITIONS, ident + '.json'),
        'index': os.path.join(base, 'index.html'),
        'timings': os.path.join(base, 'timings.json'),
        'build': os.path.join(base, 'build.json'),
    }


def composition_artifact_hashes(ident):
    return {name: (sha256_file(path) if os.path.isfile(path) else None)
            for name, path in composition_artifact_paths(ident).items()}


def compile_scene_cache_valid(item, plan_scene, mark, project_id):
    """A cached scene is usable only when its real artifacts still match the plan."""
    if not isinstance(item, dict) or not isinstance(plan_scene, dict):
        return False
    ident = scene_identity(project_id or '', plan_scene.get('id') or '')
    if item.get('compositionId') != ident:
        return False
    for field, expected in (('start', plan_scene.get('start')), ('end', plan_scene.get('end'))):
        try:
            if abs(float(item.get(field) or 0) - float(expected or 0)) > FRAME:
                return False
        except (TypeError, ValueError):
            return False
    actual = composition_artifact_hashes(ident)
    if item.get('sceneJsonSha256') != actual['sceneJson'] or item.get('compositionSha256') != hashlib.sha256(
            json.dumps({key: actual[key] for key in ('index', 'timings', 'build')},
                       sort_keys=True).encode('utf-8')).hexdigest():
        return False
    scene_report = read_json(os.path.join(COMPOSITIONS, ident, 'm4-compile.json'), {}) or {}
    return (scene_report.get('fingerprint') == mark
            and scene_report.get('compileVersion') == COMPILE_VERSION)


def compile_cache_valid(cached, plan, mark):
    """Compile cache must be revision- and artifact-valid, not just a matching hash string."""
    if not isinstance(cached, dict) or not cached.get('ok'):
        return False
    if cached.get('compileVersion') != COMPILE_VERSION or cached.get('fingerprint') != mark:
        return False
    scenes = cached.get('scenes') or []
    planned = plan.get('scenes') or []
    if not scenes or len(scenes) != len(planned):
        return False
    project_id = plan.get('projectId') or cached.get('projectId')
    return all(compile_scene_cache_valid(item, item_plan, mark, project_id)
               for item, item_plan in zip(scenes, planned))


def render_output_rel(ident, mark):
    """Revision-scoped output: a new plan can never silently reuse the legacy MP4."""
    return f'v2/output/{ident}-director-v2-{str(mark)[:12]}.mp4'


def render_cache_valid(cached, mark):
    """Render cache must prove the exact MP4 bytes, not only a report fingerprint."""
    if not isinstance(cached, dict) or not cached.get('ok'):
        return False
    if cached.get('renderVersion') != RENDER_VERSION or cached.get('fingerprint') != mark:
        return False
    if cached.get('compileFingerprint') != mark or cached.get('outputRevision') != mark:
        return False
    output = cached.get('outputAbs') or os.path.join(GOC, str(cached.get('output') or ''))
    if not output or not os.path.isfile(output):
        return False
    actual_sha = sha256_file(output)
    actual_bytes = os.path.getsize(output)
    verify = cached.get('verify') or {}
    return bool(cached.get('outputSha256') == actual_sha
                and cached.get('outputBytes') == actual_bytes
                and verify.get('sha256') == actual_sha
                and verify.get('bytes') == actual_bytes
                and verify.get('path') == cached.get('output')
                and verify.get('ok'))


def render_output_status(ident):
    """What the download/UI layer may present as the current Director render."""
    project = load_project(ident)
    if project is None:
        return {'status': 'missing', 'reason': 'project not found'}
    dest = project_dir(ident)
    plan = read_json(os.path.join(dest, 'plan.json')) or {}
    compile_report = read_json(os.path.join(dest, 'compile.json')) or {}
    mark = fingerprint(project, plan) if plan else None
    cached = read_json(os.path.join(dest, 'render.json')) or {}
    result = {'status': 'missing', 'fingerprint': mark, 'revision': plan_revision(plan, mark)}
    if not mark:
        result['reason'] = 'no Director Plan'
        return result
    if not compile_cache_valid(compile_report, plan, mark):
        result['status'] = 'stale-compile'
        result['reason'] = 'compiled scenes no longer match the Director Plan'
        return result
    if not render_cache_valid(cached, mark):
        result['status'] = 'stale-render'
        result['reason'] = 'render report does not prove current MP4 bytes'
        return result
    result.update({
        'status': 'current',
        'output': cached.get('output'),
        'outputAbs': cached.get('outputAbs'),
        'sha256': cached.get('outputSha256'),
        'bytes': cached.get('outputBytes'),
        'renderedAt': cached.get('renderedAt'),
    })
    return result


# ── Project storage and Director API helpers ──────────────────────────────
TAO_ROOT = os.environ.get('TAO_AUDIO_ROOT', r'D:\TaoGiongDoc\CapCapTTS\data\audio')
SOURCE_ID_RE = re.compile(r'^[A-Za-z0-9_-]{1,40}$')
RENDER_DIR = os.path.join(GOC, 'v2', 'render', 'director')
DIRECTOR_JOBS = os.path.join(RENDER_DIR, 'jobs')


def project_file(ident):
    return os.path.join(PROJECTS, ident + '.json')


def project_dir(ident):
    return os.path.join(PROJECTS, ident)


def load_project(ident):
    project = read_json(project_file(ident))
    if not isinstance(project, dict):
        return None
    narration = read_json(os.path.join(project_dir(ident), 'narration.json'))
    if isinstance(narration, dict):
        project['narration'] = narration.get('narration') or narration
        project['narrationImport'] = {k: v for k, v in narration.items() if k != 'narration'}
    return project


def save_project(project):
    ident = project['id']
    write_json(project_file(ident), project)
    return project


def list_projects():
    items = []
    for path in sorted(glob.glob(os.path.join(PROJECTS, '*.json'))):
        project = read_json(path, {}) or {}
        ident = project.get('id')
        narration = read_json(os.path.join(project_dir(ident), 'narration.json'), {}) if ident else {}
        context = read_json(os.path.join(project_dir(ident), 'context.json'), {}) if ident else {}
        validation = read_json(os.path.join(project_dir(ident), 'validation.json'), {}) if ident else {}
        compile_report = read_json(os.path.join(project_dir(ident), 'compile.json'), {}) if ident else {}
        render = read_json(os.path.join(project_dir(ident), 'render.json'), {}) if ident else {}
        items.append({
            'id': ident, 'name': project.get('name'), 'orientation': project.get('orientation'),
            'resolution': project.get('resolution'), 'fps': project.get('fps'),
            'narrationDuration': (narration.get('narration') or {}).get('duration'),
            'contextReady': bool(context), 'validation': (validation.get('verdict') or {}).get('ok'),
            'compiled': bool(compile_report.get('ok')), 'rendered': bool(render.get('ok')),
            'updatedAt': project.get('updatedAt'),
        })
    return items


def create_project(payload):
    if not isinstance(payload, dict):
        return None, 'project must be an object'
    ident = payload.get('id')
    if not isinstance(ident, str) or not PROJECT_ID_RE.fullmatch(ident):
        return None, 'id: use lowercase letters, digits, _ or - (max 48)'
    if os.path.exists(project_file(ident)):
        return None, 'project already exists'
    orientation = payload.get('orientation') or 'landscape'
    if orientation not in ('landscape', 'vertical'):
        return None, 'orientation: landscape or vertical'
    resolution = payload.get('resolution') or ({'width': 1920, 'height': 1080} if orientation == 'landscape'
                                               else {'width': 1080, 'height': 1920})
    if not isinstance(resolution, dict) or resolution.get('width') not in (1920, 1080) or resolution.get('height') not in (1080, 1920):
        return None, 'resolution: 1920x1080 or 1080x1920'
    if (orientation == 'landscape') != (resolution['width'] > resolution['height']):
        return None, 'resolution does not match orientation'
    fps = int(payload.get('fps') or 30)
    if fps != 30:
        return None, 'fps: only 30 is supported by this adapter'
    project = {'id': ident, 'name': str(payload.get('name') or ident), 'orientation': orientation,
               'resolution': {'width': resolution['width'], 'height': resolution['height']},
               'fps': 30, 'snapshots': payload.get('snapshots') or {},
               'createdAt': utc_now(), 'updatedAt': utc_now(), 'version': 1}
    save_project(project)
    os.makedirs(project_dir(ident), exist_ok=True)
    return project, None


def list_sources():
    items = []
    if not os.path.isdir(TAO_ROOT):
        return items
    for name in sorted(os.listdir(TAO_ROOT)):
        folder = os.path.join(TAO_ROOT, name)
        manifest = os.path.join(folder, 'tts_task_manifest.json')
        audio = os.path.join(folder, 'final.mp3')
        srt = os.path.join(folder, 'final.srt')
        if not (os.path.isfile(manifest) and os.path.isfile(audio) and os.path.isfile(srt)):
            continue
        data = read_json(manifest, {}) or {}
        chunks = data.get('chunks') or []
        if not chunks:
            continue
        try:
            duration = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                            '-of', 'csv=p=0', audio], capture_output=True, text=True).stdout.strip())
        except (ValueError, OSError):
            duration = 0.0
        items.append({
            'id': name, 'duration': round(duration, 6), 'segments': len(chunks),
            'text': str(data.get('text') or '').strip()[:180],
            'lastEnd': chunks[-1].get('actual_end'),
            'sha256': sha256_file(audio),
        })
    return items


def format_srt(cues):
    lines = []
    for index, cue in enumerate(cues, 1):
        def stamp(value):
            ms = int(round(float(value) * 1000))
            h, ms = divmod(ms, 3600000)
            m, ms = divmod(ms, 60000)
            s, ms = divmod(ms, 1000)
            return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'
        lines.append(f"{index}\n{stamp(cue['start'])} --> {stamp(cue['end'])}\n{cue['text']}\n")
    return '\n'.join(lines)


def import_source(ident, source_id, max_segments=None):
    project = load_project(ident)
    if project is None:
        return None, 'project not found'
    if not isinstance(source_id, str) or not SOURCE_ID_RE.fullmatch(source_id):
        return None, 'sourceId: invalid task id'
    root = os.path.join(TAO_ROOT, source_id)
    manifest = read_json(os.path.join(root, 'tts_task_manifest.json'))
    if not isinstance(manifest, dict) or not manifest.get('chunks'):
        return None, 'TaoGiongDoc manifest not found or empty'
    srt_text = open(os.path.join(root, 'final.srt'), encoding='utf-8').read()
    chunks = list(manifest['chunks'])
    if max_segments is not None:
        if not isinstance(max_segments, int) or not 1 <= max_segments <= len(chunks):
            return None, f'maxSegments must be 1..{len(chunks)}'
        chunks = chunks[:max_segments]
    last = chunks[-1]
    original_duration = 0.0
    probe_original = probe_audio(os.path.join(root, 'final.mp3'))
    original_duration = probe_original['duration']
    full_last_end = float((manifest['chunks'][-1]).get('actual_end') or 0)
    tail = round(float(last.get('pause_after') or 0.12), 6)
    trim_end = round(float(last['actual_end']) + tail, 6)
    truncated = len(chunks) != len(manifest['chunks'])
    dest = project_dir(ident)
    audio_dir = os.path.join(dest, 'audio')
    os.makedirs(audio_dir, exist_ok=True)
    final_mp3 = os.path.join(audio_dir, 'final.mp3')
    if truncated:
        done = run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(root, 'final.mp3'),
                    '-t', f'{trim_end:.6f}', '-c', 'copy', final_mp3], timeout=300)
        if done.returncode != 0:
            return None, 'ffmpeg trim failed: ' + done.stderr.strip()[:400]
    else:
        import shutil
        shutil.copyfile(os.path.join(root, 'final.mp3'), final_mp3)
    audio_probe = probe_audio(final_mp3)
    segment_audio = {}
    for chunk in chunks:
        name = os.path.basename(str(chunk.get('audio_path') or '').replace('\\', '/'))
        source = os.path.join(root, name)
        if not os.path.isfile(source):
            return None, f'segment audio missing: {name}'
        target = os.path.join(audio_dir, f"{ident}_{name}")
        import shutil
        shutil.copyfile(source, target)
        segment_audio[str(chunk.get('index'))] = target
        segment_audio[name] = target
    sub_manifest = dict(manifest)
    sub_manifest['chunks'] = chunks
    cues = [cue for cue in parse_srt(srt_text) if cue['start'] < trim_end - 0.001]
    if len(cues) != len(chunks):
        return None, f'SRT has {len(cues)} cues in the selected span but the timeline has {len(chunks)} segments'
    srt_out = os.path.join(dest, 'subtitles.srt')
    with open(srt_out, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(format_srt(cues))
    narration = normalise_manifest(sub_manifest, audio_probe, format_srt(cues), segment_audio)
    narration['source'] = 'TaoGiongDoc ' + source_id
    narration['taskId'] = source_id
    narration['originalText'] = str(manifest.get('text') or '').strip()
    narration['audio']['originalDuration'] = original_duration
    narration['audio']['trimmedFrom'] = source_id if truncated else None
    record = {
        'sourceId': source_id, 'importedAt': utc_now(), 'maxSegments': max_segments,
        'truncated': truncated, 'trimEnd': trim_end, 'originalDuration': original_duration,
        'finalAudio': os.path.relpath(final_mp3, GOC).replace('\\', '/'),
        'subtitleFile': os.path.relpath(srt_out, GOC).replace('\\', '/'),
        'narration': narration,
    }
    write_json(os.path.join(dest, 'narration.json'), record)
    project['narration'] = narration
    project['narrationImport'] = {k: v for k, v in record.items() if k != 'narration'}
    project['updatedAt'] = utc_now()
    project['version'] = int(project.get('version') or 1) + 1
    save_project(project)
    return {'project': project, 'import': record}, None


def export_context(ident):
    project = load_project(ident)
    if project is None or not project.get('narration'):
        return None, 'project not found or narration not imported'
    context = context_for(project)
    instructions = instructions_for(context)
    dest = project_dir(ident)
    write_json(os.path.join(dest, 'context.json'), context)
    with open(os.path.join(dest, 'instructions.md'), 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(instructions)
    handoff = project.get('m5Handoff') if isinstance(project.get('m5Handoff'), dict) else {}
    return {'context': context, 'instructions': instructions,
            'contextRevision': context.get('contextRevision'),
            'handoffRevision': int(handoff.get('revision') or 0) or None,
            'contextFile': os.path.relpath(os.path.join(dest, 'context.json'), GOC).replace('\\', '/'),
            'instructionsFile': os.path.relpath(os.path.join(dest, 'instructions.md'), GOC).replace('\\', '/')}, None


def validate_project_plan(ident, plan, persist=True):
    project = load_project(ident)
    if project is None or not project.get('narration'):
        return None, 'project not found or narration not imported'
    verdict = validate_plan(project, plan)
    if persist:
        dest = project_dir(ident)
        write_json(os.path.join(dest, 'plan.json'), plan)
        write_json(os.path.join(dest, 'validation.json'),
                   {'verdict': verdict, 'schema': SCHEMA_VERSION, 'validatedAt': utc_now(),
                    'fingerprint': fingerprint(project, plan)})
    return verdict, None


def compile_project(ident, plan=None, progress=None, log=None, cancelled=None, timeout=900, force=False):
    project = load_project(ident)
    if project is None or not project.get('narration'):
        return None, 'project not found or narration not imported'
    dest = project_dir(ident)
    plan = plan if isinstance(plan, dict) else read_json(os.path.join(dest, 'plan.json'))
    if not isinstance(plan, dict):
        return None, 'no Director Plan saved — validate a plan first'
    # The HTTP handler reads `force` from the same JSON body it forwards as the
    # Director Plan.  Keep that control flag out of the persisted plan so the
    # render fingerprint still matches the validated plan.
    if 'force' in plan:
        plan = {key: value for key, value in plan.items() if key != 'force'}
    if cancelled and cancelled():
        return {'ok': False, 'cancelled': True, 'errors': ['cancelled'], 'warnings': []}, None
    verdict = validate_plan(project, plan)
    if not verdict['ok']:
        return {'ok': False, 'errors': verdict['errors'], 'warnings': verdict['warnings']}, None
    mark = fingerprint(project, plan)
    deadline = time.time() + max(30, int(timeout))
    cached = read_json(os.path.join(dest, 'compile.json'), {}) or {}
    if not force and compile_cache_valid(cached, plan, mark):
        sync = read_json(os.path.join(dest, 'sync.json'), {}) or {}
        if log:
            log('fingerprint và artifact unchanged — reusing the previous compile')
        if progress:
            progress(100, {'phase': 'done'})
        return {'ok': True, 'cached': True, 'scenes': cached.get('scenes') or [],
                'sync': sync, 'fingerprint': mark, 'revision': cached.get('revision') or plan_revision(plan, mark),
                'compileVersion': COMPILE_VERSION}, None
    if log:
        log(('force rebuild' if force else 'stale compile artifacts') + ' — compiling every scene again')
    result = compile_plan(project, plan, progress=progress, log=log, cancelled=cancelled,
                          deadline=deadline, mark=mark)
    if result.get('cancelled') or result.get('timeout'):
        return result, None
    result['fingerprint'] = mark
    result['revision'] = plan_revision(plan, mark)
    result['plan'] = plan
    result['compiledAt'] = utc_now()
    # A fresh compile makes any previously rendered MP4 stale, even at the same fingerprint.
    write_json(os.path.join(dest, 'render.json'),
               {'ok': False, 'fingerprint': mark, 'renderVersion': RENDER_VERSION,
                'errors': ['compiled scenes were rebuilt — render again'],
                'invalidatedAt': utc_now()})
    write_json(os.path.join(dest, 'compile.json'), result)
    if result.get('ok'):
        sync = audio_sync_report(project, plan, result['scenes'])
        write_json(os.path.join(dest, 'sync.json'), sync)
        result['sync'] = sync
        # Write again so the persisted report also carries the measured sync.
        write_json(os.path.join(dest, 'compile.json'), result)
        if log:
            log(f'compile xong {len(result["scenes"])} scene · audio sync {sync.get("status")}')
    if progress:
        progress(100, {'phase': 'done'})
    return result, None


def sync_report_for(ident):
    project = load_project(ident)
    dest = project_dir(ident)
    if project is None:
        return None, 'project not found'
    sync = read_json(os.path.join(dest, 'sync.json'))
    if sync is None:
        return None, 'compile the plan first'
    return {'sync': sync, 'narration': {'duration': (project.get('narration') or {}).get('duration')}}, None


def _stop_pid(pid):
    if not isinstance(pid, int) or pid <= 0 or pid == os.getpid():
        return
    try:
        if os.name == 'nt':
            subprocess.run(['taskkill', '/PID', str(pid), '/T', '/F'], capture_output=True, timeout=20)
        else:
            os.kill(pid, 15)
    except (OSError, subprocess.TimeoutExpired):
        pass


def _hyperframes_command(scene_rel, output_rel):
    if os.name == 'nt':
        return ('call "%HF_BAT%" && cd /d "%HF_ROOT%" && '
                'call npx.cmd --offline hyperframes@0.9.52 render "%HF_SCENE%" -o "%HF_OUTPUT%" --fps 30 --strict')
    return ['npx', '--offline', 'hyperframes@0.9.52', 'render', scene_rel,
            '-o', output_rel, '--fps', '30', '--strict']


def _run_render_command(command, env, log_file, progress=None, register=None, cancelled=None):
    with open(log_file, 'a', encoding='utf-8', errors='replace') as handle:
        handle.write('\n$ ' + str(command) + '\n')
        handle.flush()
        proc = subprocess.Popen(command, cwd=GOC, shell=(os.name == 'nt'), env=env,
                                stdout=handle, stderr=subprocess.STDOUT, text=True,
                                encoding='utf-8', errors='replace', bufsize=1)
        if register:
            register(proc)
        while True:
            code = proc.poll()
            if cancelled and cancelled():
                _stop_pid(proc.pid)
                proc.wait(timeout=15)
                return False, 'cancelled'
            if code is not None:
                return code == 0, f'exit {code}'
            time.sleep(0.25)


def _freeze_clip(source, output, source_frame, frames, log_file):
    """Clone one frame into a frame-exact pad so scene gaps survive the final concat."""
    duration = frames / 30.0
    command = ['ffmpeg', '-y', '-loglevel', 'error', '-i', source, '-vf',
               f'trim=start_frame={source_frame}:end_frame={source_frame + 1},'
               f'tpad=stop_mode=clone:stop_duration={duration:.6f},fps=30,format=yuv420p',
               '-frames:v', str(frames), '-an', '-c:v', 'libx264', '-preset', 'veryfast',
               '-crf', '18', '-pix_fmt', 'yuv420p', output]
    result = run(command, timeout=600)
    if result.returncode == 0 and os.path.isfile(output):
        with open(log_file, 'a', encoding='utf-8', errors='replace') as handle:
            handle.write(f'pad {os.path.basename(output)} ← {source_frame} × {frames} frames\n')
        return True, ''
    detail = result.stderr.strip()[:300]
    with open(log_file, 'a', encoding='utf-8', errors='replace') as handle:
        handle.write(f'pad failed for {output}: {detail}\n')
    return False, detail


def render_project(ident, plan=None, job_id=None, progress=None, log=None, register=None, cancelled=None, force=False):
    """Render each compiled scene, trim it to its planned span, concat, then mux real narration."""
    project = load_project(ident)
    if project is None or not project.get('narration'):
        return None, 'project not found or narration not imported'
    dest = project_dir(ident)
    compile_report = read_json(os.path.join(dest, 'compile.json'), {}) or {}
    plan = plan if isinstance(plan, dict) else read_json(os.path.join(dest, 'plan.json'))
    if not isinstance(plan, dict):
        return None, 'no Director Plan saved — validate and compile first'
    mark = fingerprint(project, plan)
    if not compile_cache_valid(compile_report, plan, mark):
        return None, 'compiled scenes are stale — recompile before rendering'
    sync = read_json(os.path.join(dest, 'sync.json'), {}) or {}
    if sync.get('status') != 'PASS':
        return None, 'audio sync is not PASS — rendering refused'
    scenes = compile_report.get('scenes') or []
    if not scenes:
        return None, 'no compiled scenes'
    narration = project['narration']
    video_dur = float(narration['duration'])
    out_dir = os.path.join(RENDER_DIR, ident, mark[:12])
    parts_dir = os.path.join(out_dir, 'parts')
    os.makedirs(parts_dir, exist_ok=True)
    log_file = os.path.join(out_dir, 'render.log')
    with open(log_file, 'w', encoding='utf-8', errors='replace') as handle:
        handle.write(f'M4 Director render · {ident} · {utc_now()}\nfingerprint {mark}\n')
    report_path = os.path.join(dest, 'render.json')
    cached = read_json(report_path, {}) or {}
    if not force and render_cache_valid(cached, mark):
        if log:
            log('render fingerprint + MP4 SHA-256 unchanged — reusing the previous render')
        if progress:
            progress(100, {'phase': 'done'})
        return {'ok': True, 'cached': True, 'output': cached['output'],
                'verify': cached.get('verify'), 'fingerprint': mark,
                'outputSha256': cached.get('outputSha256'), 'outputBytes': cached.get('outputBytes'),
                'revision': cached.get('revision'),
                'renderVersion': RENDER_VERSION}, None
    env = os.environ.copy()
    env.update({'HF_BAT': os.path.join(GOC, 'env-v2.bat'), 'HF_ROOT': GOC,
                'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8'})
    parts, part_frames, errors = [], [], []
    for index, scene in enumerate(scenes):
        if cancelled and cancelled():
            return None, 'cancelled'
        composition = scene['compositionId']
        span = round(float(scene['end']) - float(scene['start']), 6)
        frames = int(round(span * 30))
        part = os.path.join(parts_dir, f'{index + 1:02d}_{composition}.mp4')
        raw = os.path.join(parts_dir, f'{index + 1:02d}_{composition}_raw.mp4')
        if force or not os.path.isfile(part):
            scene_rel = os.path.relpath(os.path.join(COMPOSITIONS, composition), GOC).replace('\\', '/')
            raw_rel = os.path.relpath(raw, GOC).replace('\\', '/')
            scene_env = dict(env)
            scene_env.update({'HF_SCENE': scene_rel, 'HF_OUTPUT': raw_rel})
            if log:
                log(f'scene {scene["id"]} → rendering {span:.3f}s / {frames} frames')
            ok, detail = _run_render_command(_hyperframes_command(scene_rel, raw_rel), scene_env, log_file,
                                             register=register, cancelled=cancelled)
            if not ok:
                if detail == 'cancelled':
                    return None, 'cancelled'
                errors.append(f'{scene["id"]}: HyperFrames failed ({detail})')
                break
            if not os.path.isfile(raw):
                errors.append(f'{scene["id"]}: HyperFrames wrote no output')
                break
            cut = run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-vf', 'fps=30',
                       '-frames:v', str(frames), '-an', '-c:v', 'libx264', '-preset', 'veryfast',
                       '-crf', '18', '-pix_fmt', 'yuv420p', part], timeout=600)
            if cut.returncode != 0:
                errors.append(f'{scene["id"]}: ffmpeg trim failed: {cut.stderr.strip()[:300]}')
                break
        if not os.path.isfile(part):
            errors.append(f'{scene["id"]}: part missing')
            break
        parts.append(part)
        part_frames.append(frames)
        if log:
            log(f'scene {scene["id"]} → ready ({os.path.getsize(part)} bytes)')
        if progress:
            progress(min(85, round(10 + 75 * (index + 1) / len(scenes))),
                     {'phase': 'scenes', 'currentScene': str(scene['id']),
                      'scenesDone': index + 1, 'totalScenes': len(scenes)})
    if errors:
        result = {'ok': False, 'errors': errors, 'log': os.path.relpath(log_file, GOC).replace('\\', '/'),
                  'fingerprint': mark, 'parts': [os.path.relpath(p, GOC).replace('\\', '/') for p in parts]}
        write_json(report_path, result)
        return result, None
    # The compiled scenes live at absolute times.  Insert frame-exact frozen
    # pads for the gaps between them, and a tail pad to the narration duration;
    # otherwise concat would silently delete the silent gaps and drift audio.
    concat_items, timeline_scenes, gap_reports = [], [], []
    cursor_frame = 0
    for index, (scene, part, frames) in enumerate(zip(scenes, parts, part_frames)):
        if index:
            gap_frames = max(0, round((float(scene['start']) - float(scenes[index - 1]['end'])) * 30))
            if gap_frames:
                pad = os.path.join(parts_dir, f'gap_{index:02d}.mp4')
                ok, detail = _freeze_clip(parts[index - 1], pad, part_frames[index - 1] - 1,
                                          gap_frames, log_file)
                if not ok:
                    errors.append(f'{scene["id"]}: gap pad failed: {detail[:200]}')
                    break
                concat_items.append(pad)
                cursor_frame += gap_frames
                declared = float(scene['start']) - float(scenes[index - 1]['end'])
                rendered = gap_frames / 30.0
                gap_reports.append({'after': scenes[index - 1]['id'], 'before': scene['id'],
                                    'declared': round(declared, 6), 'rendered': round(rendered, 6),
                                    'frames': gap_frames, 'delta': round(rendered - declared, 6),
                                    'pass': abs(rendered - declared) <= FRAME + 1e-9})
        concat_items.append(part)
        rendered_start = cursor_frame / 30.0
        delta = rendered_start - float(scene['start'])
        timeline_scenes.append({'id': scene['id'], 'compiledStart': float(scene['start']),
                                'renderStart': round(rendered_start, 6), 'frame': cursor_frame,
                                'delta': round(delta, 6), 'pass': abs(delta) <= FRAME + 1e-9})
        cursor_frame += frames
    if errors:
        result = {'ok': False, 'errors': errors, 'log': os.path.relpath(log_file, GOC).replace('\\', '/'),
                  'fingerprint': mark, 'renderVersion': RENDER_VERSION}
        write_json(report_path, result)
        return result, None
    tail_frames = max(0, round(video_dur * 30) - cursor_frame)
    if tail_frames:
        pad = os.path.join(parts_dir, 'tail.mp4')
        ok, detail = _freeze_clip(parts[-1], pad, part_frames[-1] - 1, tail_frames, log_file)
        if not ok:
            errors.append(f'tail pad failed: {detail[:200]}')
        else:
            concat_items.append(pad)
            cursor_frame += tail_frames
    if errors:
        result = {'ok': False, 'errors': errors, 'log': os.path.relpath(log_file, GOC).replace('\\', '/'),
                  'fingerprint': mark, 'renderVersion': RENDER_VERSION}
        write_json(report_path, result)
        return result, None
    timeline = {'frameSeconds': FRAME, 'status': 'PASS' if all(
        item['pass'] for item in timeline_scenes + gap_reports) else 'PARTIAL',
        'scenes': timeline_scenes, 'gaps': gap_reports,
        'videoFrames': cursor_frame, 'videoDuration': round(cursor_frame / 30.0, 6),
        'narrationDuration': video_dur}
    joined = os.path.join(out_dir, 'joined.mp4')
    list_file = os.path.join(out_dir, 'concat.txt')
    with open(list_file, 'w', encoding='utf-8', newline='\n') as handle:
        for item in concat_items:
            handle.write("file '" + item.replace('\\', '/') + "'\n")
    concat = run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
                  '-i', list_file, '-c', 'copy', joined], timeout=600)
    if concat.returncode != 0:
        result = {'ok': False, 'errors': ['concat failed: ' + concat.stderr.strip()[:400]],
                  'fingerprint': mark, 'renderVersion': RENDER_VERSION}
        write_json(report_path, result)
        return result, None
    if progress:
        progress(88, {'phase': 'mux'})
    if log:
        log('ghép audio thật và kiểm tra MP4…')
    output_rel = ('evidence/m4-director-story.mp4' if ident == 'm4-story'
                  else render_output_rel(ident, mark))
    output = os.path.join(GOC, output_rel)
    os.makedirs(os.path.dirname(output), exist_ok=True)
    final_audio = os.path.join(dest, 'audio', 'final.mp3')
    mux = run(['ffmpeg', '-y', '-loglevel', 'error', '-i', joined, '-i', final_audio,
               '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
               '-t', f'{video_dur:.6f}', output], timeout=600)
    if mux.returncode != 0:
        result = {'ok': False, 'errors': ['audio mux failed: ' + mux.stderr.strip()[:400]],
                  'fingerprint': mark, 'renderVersion': RENDER_VERSION}
        write_json(report_path, result)
        return result, None
    probe_done = run(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', output])
    probe = json.loads(probe_done.stdout) if probe_done.returncode == 0 else {}
    video = next((s for s in probe.get('streams', []) if s.get('codec_type') == 'video'), {})
    audio = next((s for s in probe.get('streams', []) if s.get('codec_type') == 'audio'), {})
    measured = float((probe.get('format') or {}).get('duration') or 0)
    try:
        probed_frames = int(video.get('nb_frames') or 0)
    except (TypeError, ValueError):
        probed_frames = 0
    output_sha = sha256_file(output)
    output_bytes = os.path.getsize(output)
    verify = {'ok': bool(video and audio and abs(measured - video_dur) <= FRAME + 0.01
                         and timeline['status'] == 'PASS' and probed_frames == timeline['videoFrames']),
              'duration': round(measured, 6), 'expected': video_dur,
              'videoDuration': video.get('duration'), 'videoFrames': probed_frames,
              'fps': video.get('r_frame_rate'), 'width': video.get('width'), 'height': video.get('height'),
              'videoCodec': video.get('codec_name'), 'audioCodec': audio.get('codec_name'),
              'sampleRate': audio.get('sample_rate'), 'channels': audio.get('channels'),
              'sha256': output_sha, 'bytes': output_bytes, 'path': output_rel,
              'audioSha256': sha256_file(final_audio)}
    result = {'ok': verify['ok'], 'output': output_rel, 'outputAbs': output, 'verify': verify,
              'timeline': timeline, 'fingerprint': mark, 'renderVersion': RENDER_VERSION,
              'compileFingerprint': compile_report.get('fingerprint'),
              'compileVersion': compile_report.get('compileVersion'),
              'outputSha256': output_sha, 'outputBytes': output_bytes, 'outputRevision': mark,
              'revision': plan_revision(plan, mark),
              'scenes': [{'id': s['id'], 'part': os.path.relpath(p, GOC).replace('\\', '/')}
                         for s, p in zip(scenes, parts)],
              'log': os.path.relpath(log_file, GOC).replace('\\', '/'), 'renderedAt': utc_now()}
    write_json(report_path, result)
    if progress:
        progress(100, {'phase': 'done'})
    if log:
        log('render complete: ' + output_rel)
    return result, None


# ── Prototype CLI ──────────────────────────────────────────────────────────

def prototype(task_dir):
    narration = narration_from_task_dir(task_dir)
    project = {'id': 'm4proto', 'name': 'M4A absolute timeline prototype',
               'orientation': 'landscape', 'resolution': {'width': 1920, 'height': 1080},
               'fps': 30, 'narration': narration, 'snapshots': {}}
    end = narration['duration']
    scene = {
        'id': 's1', 'start': 0, 'end': round(end, 3), 'seed': 41, 'background': 'living-room',
        'characters': [{'instance': 'con', 'assetId': 'u_character_15f55ff6', 'x': 480, 'height': 740, 'faces': 'me'},
                       {'instance': 'me', 'assetId': 'mother', 'x': 1240, 'height': 760, 'faces': 'con'}],
        'dialogueSegments': [{'segmentId': seg['id'], 'character': 'con' if index % 2 == 0 else 'me', 'talking': True}
                             for index, seg in enumerate(narration['segments'])],
        'actions': [{'id': 'a1', 'at': 3.83, 'character': 'con', 'action': 'nod'}],
        'expressions': [{'at': 0, 'character': 'con', 'expression': 'happy'}],
        'props': [], 'cameraTracks': [{'at': 0, 'shot': 'wide'}], 'transitions': [],
    }
    plan = {
        'schemaVersion': SCHEMA_VERSION, 'projectId': project['id'], 'catalogHash': catalog_hash(),
        'narrationRef': {'audioSha256': narration['audio']['sha256'], 'duration': narration['duration']},
        'totalDuration': narration['duration'], 'orientation': 'landscape',
        'resolution': project['resolution'], 'fps': 30,
        'casting': [{'instance': 'con', 'characterId': 'u_character_15f55ff6', 'snapshotRef': 'live'},
                    {'instance': 'me', 'characterId': 'mother', 'snapshotRef': 'live'}],
        'scenes': [scene], 'captions': True,
    }
    verdict = validate_plan(project, plan)
    print('VALIDATE', 'PASS' if verdict['ok'] else 'FAIL', verdict['errors'][:5], verdict['warnings'][:5])
    if not verdict['ok']:
        return 1
    built = compile_plan(project, plan)
    print('COMPILE', 'PASS' if built['ok'] else 'FAIL', built.get('errors', [])[:5])
    if not built['ok']:
        return 1
    report = audio_sync_report(project, plan, built['scenes'])
    print(json.dumps(report, ensure_ascii=False, indent=2)[:6000])
    out_dir = os.path.join(GOC, 'tmp', 'm4-absolute-prototype.json')
    write_json(out_dir, {'project': {'id': project['id'], 'narration': narration},
                         'plan': plan, 'compile': built, 'sync': report})
    print('saved', out_dir)
    return 0 if report['status'] == 'PASS' else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command')
    item = sub.add_parser('prototype')
    item.add_argument('--task', required=True)
    args = parser.parse_args()
    if args.command == 'prototype':
        return prototype(args.task)
    parser.print_help()
    return 2


if __name__ == '__main__':
    sys.exit(main())

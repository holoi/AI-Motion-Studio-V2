#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Milestone 5D - action catalog recovery and qualification.

Read-only normaliser for the existing review catalog, the runtime action
definitions, the action documentation and the V2 Director data layer.  It does
not rewrite actions, runtime, rig, SVG, GSAP or any QA evidence from M0-M4.

    python tools/m5_action_catalog.py report [--out evidence/m5-action-catalog.json]
    python tools/m5_action_catalog.py report --check
    python tools/m5_action_catalog.py context [--out <file>]

Nothing is evaluated: JSON is parsed with json.load, JavaScript/Python sources
are read as text and inspected with regular expressions, and the COMBOS table
is read only from its plain-JSON block in runtime/combos.js.
"""

import argparse
import collections
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_VERSION = 'm5-action-catalog/1'
CONTEXT_VERSION = 'm5-action-context/1'
DEFAULT_REPORT = os.path.join(ROOT, 'evidence', 'm5-action-catalog.json')
VISUAL_APPROVAL_FILE = os.path.join(ROOT, 'v2', 'data', 'director', 'visual-approvals.json')

SOURCE_FILES = {
    'action_catalog': 'tools/action-catalog.json',
    'actions_html': 'tools/actions.html',
    'actions_sh': 'tools/actions.sh',
    'runtime_index': 'runtime/index.js',
    'runtime_rig_svg': 'runtime/rig-svg.js',
    'runtime_rig_thu': 'runtime/rig-thu.js',
    'runtime_combos': 'runtime/combos.js',
    'skill': 'SKILL.md',
    'doc_actions': 'references/actions.md',
    'qa_runtime_catalog': 'docs/qa/runtime-catalog.json',
    'v2_catalog': 'v2/data/catalog.json',
    'v2_scene_library': 'v2/data/scene-library.json',
    'v2_catalog_js': 'tools/v2_catalog.js',
    'v2_scene_data': 'tools/v2_scene_data.py',
    'v2_director': 'tools/v2_director.py',
    'm51_action_review': 'docs/qa/m5-1-action-review.json',
    'visual_approvals': 'v2/data/director/visual-approvals.json',
}

TIER_ORDER = ('unsupported', 'catalog-only', 'runtime-verified',
              'visual-pending', 'visual-approved')
KNOWN_ENTRY_KEYS = {
    'label', 'steps', 'items', 'itemsHidden', 'pet', 'petOnFloor', 'wear',
    'species', 'person', 'personSteps', 'personGap', 'personScale',
    'personItems', 'personItemsHidden', 'personAt', 'personFront',
    'wearPerson', 'stand', 'scale',
}
IDENT = r'[A-Za-z_$][A-Za-z0-9_$]*'
QUOTED_JS = re.compile(r"'([^']+)'")
METHOD_RE = re.compile(r'^  (?!(?:static|constructor|if|for|while|switch|catch)\b)('
                       + IDENT + r')\s*\(([^\n]*?)\)\s*\{', re.M)

STATUS_DEFINITIONS = {
    'unsupported': 'A step action has no definition in the runtime sources.',
    'catalog-only': 'The label/library record exists only in a catalog/QA layer, '
                    'not as a runtime action name (steps may still work).',
    'runtime-verified': 'A method, public list entry or COMBO definition for the '
                        'action was found in the runtime sources. Definition-level '
                        'only - not a visual acceptance.',
    'visual-pending': 'A review record exists but is pending, or the Director layer '
                      'says the action is not visually accepted. Never granted '
                      'automatically.',
    'visual-approved': 'Only a validated record in v2/data/director/visual-approvals.json '
                       'can set this. Runtime, catalog, QA and policy text never do.',
}


# ---------------------------------------------------------------- source I/O

def path_of(key):
    return os.path.join(ROOT, *SOURCE_FILES[key].split('/'))


def read_text(key):
    try:
        with open(path_of(key), encoding='utf-8') as handle:
            return handle.read()
    except (OSError, UnicodeError):
        return None


def read_json(key, default=None):
    try:
        with open(path_of(key), encoding='utf-8') as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return default


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def source_manifest():
    rows = []
    for key in sorted(SOURCE_FILES):
        relative = SOURCE_FILES[key]
        path = os.path.join(ROOT, *relative.split('/'))
        if os.path.isfile(path):
            with open(path, 'rb') as handle:
                raw = handle.read()
            rows.append({'key': key, 'path': relative, 'present': True,
                         'bytes': len(raw), 'sha256': sha256_bytes(raw)})
        else:
            rows.append({'key': key, 'path': relative, 'present': False,
                         'bytes': None, 'sha256': None})
    digest = sha256_bytes(json.dumps(rows, sort_keys=True, ensure_ascii=False).encode('utf-8'))
    return rows, digest


def runtime_measurements():
    """Real browser timeline durations from the preserved M5.1 review evidence.

    These are definition/timing measurements only.  They must never set visual
    approval or replace the step-count `durationHint` in the scene library.
    """
    path = path_of('m51_action_review')
    try:
        with open(path, 'rb') as handle:
            raw = handle.read()
    except OSError:
        return {}, None
    digest = sha256_bytes(raw)
    try:
        report = json.loads(raw.decode('utf-8'))
    except (ValueError, UnicodeDecodeError):
        return {}, digest
    matrix = {row.get('action'): row for row in report.get('reviewMatrix', [])
              if isinstance(row, dict) and row.get('action')}
    grouped = {}
    for row in report.get('measurements', []) or []:
        if not isinstance(row, dict) or not row.get('action'):
            continue
        value = row.get('durationSeconds')
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            continue
        item = grouped.setdefault(row['action'], {
            'durations': [], 'characters': set(), 'variants': set(), 'methods': set(),
            'requirements': {},
        })
        item['durations'].append(float(value))
        for key, field in (('characters', 'characterId'), ('variants', 'variant'), ('methods', 'method')):
            if row.get(field):
                item[key].add(str(row[field]))
        if row.get('requirements'):
            item['requirements'] = row['requirements']
    out = {}
    for action, item in grouped.items():
        values = sorted(item['durations'])
        meta = matrix.get(action) or {}
        evidence = meta.get('runtimeMethodEvidence') or {}
        out[action] = {
            'source': SOURCE_FILES['m51_action_review'],
            'sha256': digest,
            'measurementCount': len(values),
            'durationSeconds': {
                'min': values[0], 'max': values[-1], 'median': values[len(values) // 2],
            },
            'characters': sorted(item['characters']),
            'variants': sorted(item['variants']),
            'methods': sorted(item['methods']),
            'status': meta.get('status') or 'visual-pending',
            'qualification': evidence.get('qualification') or 'runtime-verified',
            'requirements': item['requirements'],
            'visualApproved': False,
        }
    return out, digest


# ------------------------------------------------------------ JS/JSON parsing

def js_string_names(text):
    return [match.group(1) for match in QUOTED_JS.finditer(text or '')]


def js_array_names(block, symptoms=None, symptom_exclusions=None):
    clean = re.sub(r'//[^\n]*', '', block or '')
    names = []
    for part in clean.split(','):
        part = part.strip()
        if not part:
            continue
        if part.startswith('...SYMPTOMS') and symptoms is not None:
            names.extend(name for name in symptoms
                         if name not in (symptom_exclusions or set()))
            continue
        found = QUOTED_JS.search(part)
        if found:
            names.append(found.group(1))
    return names


def split_top_level(text):
    parts, buffer = [], []
    depth, quote = 0, None
    for char in text or '':
        if quote:
            buffer.append(char)
            if char == quote and (len(buffer) < 2 or buffer[-2] != '\\'):
                quote = None
            continue
        if char in "'\"`":
            quote = char
            buffer.append(char)
            continue
        if char in '([{':
            depth += 1
        elif char in ')]}':
            depth = max(0, depth - 1)
        if char == ',' and depth == 0:
            parts.append(''.join(buffer))
            buffer = []
        else:
            buffer.append(char)
    parts.append(''.join(buffer))
    return parts


def safe_literal(raw):
    """Parse a tiny JS literal without evaluating code; unknown stays unknown."""
    if raw is None:
        return None, False
    value = raw.strip()
    if value in ('null', 'undefined'):
        return None, value == 'null'
    if value == 'true':
        return True, True
    if value == 'false':
        return False, True
    if re.fullmatch(r'-?\d+(?:\.\d+)?', value):
        return (float(value) if '.' in value else int(value)), True
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1], True
    return None, False


def parse_signature(raw):
    params = []
    for part in split_top_level(raw):
        text = part.strip()
        if not text:
            continue
        match = re.match(r'^(' + IDENT + r'|\{[^}]*\})\s*=\s*(.*)$', text, re.S)
        if match:
            name, default_raw = match.group(1).strip(), match.group(2).strip() or None
        elif text.startswith('...'):
            name, default_raw = text, None
        else:
            name, default_raw = text, None
        literal, known = safe_literal(default_raw)
        params.append({
            'name': name,
            'isOptionsObject': name.startswith('{') or name.startswith('...'),
            'options': re.findall(r'\b(' + IDENT + r')\s*=', name) if name.startswith('{') else [],
            'required': default_raw is None and not name.startswith('{') and not name.startswith('...'),
            'defaultRaw': default_raw,
            'defaultLiteral': literal,
            'defaultLiteralKnown': known,
        })
    return params


def parse_methods(text, source):
    if not text:
        return {}
    lines = text.splitlines()
    result = {}
    for match in METHOD_RE.finditer(text):
        name, signature = match.group(1), match.group(2).strip()
        line = text.count('\n', 0, match.start()) + 1
        doc_lines = []
        index = line - 2
        while index >= 0 and len(doc_lines) < 12:
            stripped = lines[index].strip()
            if stripped.startswith(('*', '/**', '//')):
                doc_lines.append(stripped)
                index -= 1
            elif not stripped:
                break
            else:
                break
        result[name] = {
            'name': name,
            'source': source,
            'line': line,
            'signatureRaw': signature,
            'parameters': parse_signature(signature),
            'precedingComment': '\n'.join(reversed(doc_lines)) or None,
        }
    return result


def parse_combos(text):
    if not text:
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
        value = json.loads(block[start:end + 1])
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


def parse_runtime():
    svg_text = read_text('runtime_rig_svg') or ''
    thu_text = read_text('runtime_rig_thu') or ''
    index_text = read_text('runtime_index') or ''
    combos = parse_combos(read_text('runtime_combos'))

    person_groups = {}
    for key in ('DONG_TAC', 'DI_NGANG', 'STANCE', 'EXCHANGE', 'WITH_ITEM'):
        match = re.search(r'static\s+' + key + r'\s*=\s*\[(.*?)\]', svg_text, re.S)
        person_groups[key] = js_array_names(match.group(1)) if match else []
    for match in re.finditer(r'\.(DONG_TAC|DI_NGANG|STANCE|EXCHANGE|WITH_ITEM)\.push\(([^\n]*)\)', svg_text):
        person_groups.setdefault(match.group(1), []).extend(js_string_names(match.group(2)))

    symptoms_match = re.search(r'const SYMPTOMS\s*=\s*\[(.*?)\]', thu_text, re.S)
    symptoms = js_array_names(symptoms_match.group(1)) if symptoms_match else []
    pet_groups = {}
    pet_match = re.search(r'static DONG_TAC\s*=\s*\{(.*?)\n  \};', thu_text, re.S)
    pet_block = pet_match.group(1) if pet_match else ''
    for species_match in re.finditer(r'(dog|cat|rabbit)\s*:\s*\[(.*?)\]', pet_block, re.S):
        block = species_match.group(2)
        excluded = set(re.findall(r"name\s*!==\s*'([^']+)'", block))
        names = js_array_names(block, symptoms, excluded)
        pet_groups.setdefault(species_match.group(1), {})['DONG_TAC'] = names
    for match in re.finditer(r'DONG_TAC\.(dog|cat|rabbit)\.push\(([^\n]*)\)', thu_text):
        pet_groups.setdefault(match.group(1), {}).setdefault('DONG_TAC', []).extend(
            js_string_names(match.group(2)))
    for key in ('STANCE', 'WITH_WEAR'):
        match = re.search(r'static\s+' + key + r'\s*=\s*\[(.*?)\]', thu_text, re.S)
        names = js_array_names(match.group(1)) if match else []
        if key == 'STANCE':
            for species in pet_groups:
                pet_groups[species][key] = list(names)
        else:
            for match_push in re.finditer(r'DONG_TAC\[kind\]\.push\(([^\n]*)\)', thu_text):
                names.extend(js_string_names(match_push.group(1)))
            for species in pet_groups:
                pet_groups[species][key] = list(dict.fromkeys(names))

    species_kinds = {}
    for match in re.finditer(r'^  (dog|cat|rabbit):\s*\{', thu_text, re.M):
        species_kinds[match.group(1)] = match.group(1)
    for match in re.finditer(r'LOAI\.(\w+)\s*=\s*\{([^\n]*)', thu_text):
        line = match.group(2)
        explicit = re.search(r"loai:\s*'(\w+)'", line)
        inherited = re.search(r'\.\.\.LOAI\.(\w+)', line)
        kind = explicit.group(1) if explicit else (
            species_kinds.get(inherited.group(1)) if inherited else None)
        if kind in ('dog', 'cat', 'rabbit'):
            species_kinds[match.group(1)] = kind

    pair_groups = {}
    for key in ('SPEECH_STEPS', 'PAIR_SYNC', 'PAIR_39A', 'LOOK_KEEP'):
        match = re.search(r'const\s+' + key + r'\s*=\s*\[(.*?)\]', index_text, re.S)
        pair_groups[key] = js_array_names(match.group(1)) if match else []
    pair_groups['PAIR_SYNC'] = list(dict.fromkeys(
        pair_groups['PAIR_SYNC'] + pair_groups.get('PAIR_39A', [])))
    pair_groups.pop('PAIR_39A', None)

    return {
        'personGroups': person_groups,
        'petGroups': pet_groups,
        'speciesKinds': species_kinds,
        'personMethods': parse_methods(svg_text, 'runtime/rig-svg.js'),
        'petMethods': parse_methods(thu_text, 'runtime/rig-thu.js'),
        'combos': combos,
        'pairs': pair_groups,
        'personActionNames': list(dict.fromkeys(
            name for group in person_groups.values() for name in group)),
        'petActionNamesBySpecies': {
            species: list(dict.fromkeys(
                group['DONG_TAC'] + group.get('STANCE', []) + group.get('WITH_WEAR', [])))
            for species, group in pet_groups.items()},
    }


# ----------------------------------------------------------- documentation

def parse_doc_tables(text):
    """Read the four-column action tables; keep raw cells and unknown values."""
    if not text:
        return []
    scope = None
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith('## '):
            heading = line[3:].strip()
            scope = ('people' if heading.startswith('People') else
                     'pets' if heading.startswith('Pets') else
                     'combos' if heading.startswith('Combos') else None)
            continue
        if line.startswith('**Dogs**'):
            scope = 'dog'
            continue
        if line.startswith('**Cats**'):
            scope = 'cat'
            continue
        if line.startswith('**Rabbit**'):
            scope = 'rabbit'
            continue
        if scope in (None, 'combos', 'pets') or not line.lstrip().startswith('|'):
            continue
        cells = [cell.strip().replace('\\|', '|')
                 for cell in re.split(r'(?<!\\)\|', line.strip().strip('|'))]
        if len(cells) < 4 or set(''.join(cells)) <= set('-: '):
            continue
        names = re.findall(r'`(' + IDENT + r')`', cells[0])
        if not names:
            continue
        arg_cell, description, duration_cell = cells[1], cells[2], cells[3]
        arg_parts = [part.strip() for part in re.split(r'\s+/\s+', arg_cell)]
        duration_parts = [part.strip() for part in re.split(r'\s+/\s+', duration_cell)]
        aligned = (len(names) > 1 and len(arg_parts) == len(names)
                   and len(duration_parts) == len(names))
        lowered = description.lower()
        requires = []
        for match in re.finditer(r"(?:needs?|throws without|with a held)\s+([^.;]+)", lowered):
            requires.append(match.group(1).strip()[:120])
        for match in re.finditer(r"items:\s*\{\s*[LR]\s*:\s*'([^']+)'", description):
            requires.append('held:' + match.group(1))
        paired = []
        if 'together' in lowered:
            paired = [name for name in re.findall(r'`(' + IDENT + r')`', description)
                      if name in ('together', 'highFive', 'hug', 'patShoulder', 'whisper',
                                  'hearWhisper', 'handOverBag', 'takeBag', 'inject',
                                  'examine', 'listen', 'takeTemp', 'givePill', 'pullToy',
                                  'tugOfWar', 'offerHand', 'offerCheek', 'fetch', 'throwBall')]
        for index, name in enumerate(names):
            arguments = arg_parts[index] if aligned else arg_cell
            duration = duration_parts[index] if aligned else (duration_cell or None)
            argument_source = re.sub(r'[`*]', '', arguments).strip()
            if argument_source in ('', '—', '-'):
                argument_source = ''
            else:
                argument_source = argument_source.strip('()')
            rows.append({
                'name': name,
                'scope': scope,
                'line': number,
                'argumentsRaw': arguments,
                'documentedParameters': parse_signature(argument_source),
                'descriptionRaw': description,
                'durationRaw': duration,
                'durationUnknown': duration is None or duration == '',
                'stanceDeclared': ('**stance**' in lowered or 'held pose' in lowered
                                   or 'held state' in lowered),
                'heldState': ('held state' in lowered or 'held pose' in lowered
                              or 'stays that way' in lowered),
                'endsHidden': 'ends hidden' in lowered,
                'endsStanding': 'ends standing' in lowered,
                'endsSeated': 'stays seated' in lowered or 'ends seated' in lowered,
                'endsLying': 'ends lying' in lowered or 'stays lying' in lowered,
                'requires': list(dict.fromkeys(requires)),
                'pairedWith': list(dict.fromkeys(paired)),
                'repeatableParameters': [p for p in ('times', 'wraps', 'hold', 'count',
                                                     'bites', 'turns', 'peeks', 'strokes',
                                                     'steps', 'buoc')
                                         if re.search(r'\b' + p + r'\b', arguments, re.I)],
                'sharedArguments': not aligned,
                'sharedDuration': not aligned,
                'sharedDescription': len(names) > 1,
            })
    return rows


def doc_records(rows, domain, species=None):
    index = collections.defaultdict(list)
    for row in rows:
        index[(row['scope'], row['name'])].append(row)
    return index


def find_doc(index, domain, name, species=None):
    if domain == 'people':
        candidates = index.get(('people', name), [])
    else:
        scopes = [species] if species in ('dog', 'cat', 'rabbit') else []
        scopes.extend(['dog', 'cat', 'rabbit'])
        candidates = []
        for scope in scopes:
            candidates.extend(index.get((scope, name), []))
    return candidates[0] if candidates else None


# ---------------------------------------------------------- Director metadata

def parse_director(text):
    verified = {}
    unverified = set()
    caveat = None
    if text:
        block = re.search(r'VERIFIED_ACTIONS\s*=\s*\{(.*?)\}', text, re.S)
        if block:
            verified = dict(re.findall(r"'([^']+)'\s*:\s*'([^']*)'", block.group(1)))
        block = re.search(r'UNVERIFIED_INTERACTIONS\s*=\s*\{([^}]*)\}', text, re.S)
        if block:
            unverified = set(re.findall(r"'([^']+)'", block.group(1)))
        match = re.search(r'# Runtime checks recorded[^\n]*\n#[^\n]*', text)
        caveat = match.group(0).strip() if match else None
    return {'verified': verified, 'unverified': sorted(unverified), 'caveat': caveat}


def load_visual_approvals():
    """Valid, explicit user approval records.  No free-text inference.

    An earlier normaliser scanned every source file for the phrase
    `visual-approved`; a policy note or a report title could therefore promote
    all 243 catalog rows at once.  Approval now comes only from a dedicated
    registry with an approver, a timestamp and an explicit decision.
    """
    raw = read_json('visual_approvals', {}) or {}
    if not isinstance(raw, dict) or raw.get('schemaVersion') not in (None, 'm5-visual-approvals/1'):
        return []
    records = []
    for index, item in enumerate(raw.get('records') or []):
        if not isinstance(item, dict) or item.get('explicit') is not True:
            continue
        approver = str(item.get('approvedBy') or '').strip()
        decision = str(item.get('decision') or item.get('status') or '').strip().lower()
        if not approver or decision not in ('approved', 'visual-approved'):
            continue
        if not str(item.get('approvedAt') or '').strip():
            continue
        targets = []
        for key in ('actionId', 'action', 'label'):
            value = item.get(key)
            if isinstance(value, str) and value.strip():
                targets.append(value.strip())
            elif isinstance(value, list):
                targets.extend(str(part).strip() for part in value
                               if isinstance(part, str) and part.strip())
        if not targets:
            continue
        records.append({
            'registryIndex': index,
            'source': SOURCE_FILES['visual_approvals'],
            'targets': sorted(set(targets)),
            'approvedBy': approver,
            'approvedAt': str(item.get('approvedAt')).strip(),
            'decision': decision,
            'note': str(item.get('note') or '')[:240],
        })
    return records


def approval_for_entry(entry, approvals):
    """Approvals are per catalog entry; no global 'one phrase approves all' path."""
    targets = {str(entry.get('id') or ''), str(entry.get('label') or ''),
               str(entry.get('primaryAction') or '')}
    for name in entry.get('stepNames') or []:
        if isinstance(name, str) and name:
            targets.add(name)
    targets.discard('')
    return [record for record in approvals
            if any(target in targets for target in record['targets'])]


# ------------------------------------------------------------------ normalise

def step_names(steps):
    names, pauses = [], []
    for step in steps or []:
        if isinstance(step, str):
            names.append(step)
        elif isinstance(step, list) and step and isinstance(step[0], str):
            names.append(step[0])
        elif isinstance(step, (int, float)) and not isinstance(step, bool):
            pauses.append(step)
            names.append(None)
        else:
            names.append(None)
    return names, pauses


def prop_kinds(value):
    if not isinstance(value, dict):
        return []
    result = []
    for item in value.values():
        if isinstance(item, dict):
            item = item.get('kind')
        if isinstance(item, str) and item:
            result.append(item)
    return result


def method_record(runtime, domain, name):
    table = runtime['personMethods'] if domain == 'people' else runtime['petMethods']
    return table.get(name)


def runtime_listing(runtime, domain, name, qa, v2):
    listed = []
    if domain == 'people':
        for group, names in runtime['personGroups'].items():
            if name in names:
                listed.append('runtime/rig-svg.js:' + group)
    else:
        for species, groups in runtime['petGroups'].items():
            for group, names in groups.items():
                if name in names:
                    listed.append('runtime/rig-thu.js:' + species + ':' + group)
    qa_names = set(qa.get('personActions') or [])
    for names in (qa.get('petActions') or {}).values():
        qa_names.update(names or [])
    qa_names.update((qa.get('combos') or {}).keys())
    v2_names = set(v2.get('personActions') or [])
    v2_names.update((v2.get('combos') or []))
    return {
        'listedIn': listed,
        'qaRuntimeCatalogListed': name in qa_names,
        'v2CatalogListed': name in v2_names,
        'comboDefinition': name in runtime['combos'],
        'qaAndV2AreSnapshotsOnly': True,
    }


def action_record(runtime, qa, v2, doc_index, domain, name, species=None):
    listing = runtime_listing(runtime, domain, name, qa, v2)
    method = method_record(runtime, domain, name)
    if not method and name in runtime['combos']:
        combo = runtime['combos'][name]
        method = {'name': name, 'source': 'runtime/combos.js', 'line': None,
                  'signatureRaw': ', '.join(combo.get('params') or []),
                  'parameters': [{'name': param, 'isOptionsObject': False, 'options': [],
                                  'required': True, 'defaultRaw': None,
                                  'defaultLiteral': None, 'defaultLiteralKnown': False}
                                 for param in combo.get('params') or []],
                  'precedingComment': combo.get('about')}
    doc = find_doc(doc_index, domain, name, species)
    evidence = bool(method or listing['listedIn'] or listing['comboDefinition'])
    return {
        'name': name,
        'runtime': {
            'methodFound': bool(method),
            'method': method,
            'listedIn': listing['listedIn'],
            'qaRuntimeCatalogListed': listing['qaRuntimeCatalogListed'],
            'v2CatalogListed': listing['v2CatalogListed'],
            'comboDefinition': listing['comboDefinition'],
            'definitionEvidence': evidence,
            'evidenceKinds': ([ 'method' ] if method else []) +
                             (['public-list'] if listing['listedIn'] else []) +
                             (['combo'] if listing['comboDefinition'] else []),
        },
        'documentation': doc,
        'qualification': 'runtime-verified' if evidence else 'catalog-only',
    }


def stance_record(action_records, doc_index, domain, name):
    found = []
    for record in action_records:
        if record['runtime']['methodFound']:
            found.append(record)
    doc = find_doc(doc_index, domain, name) if name else None
    declared = bool(doc and (doc['stanceDeclared'] or doc['heldState']))
    held = declared or (name in (
        ('sitDown', 'standUp', 'face', 'hideItem', 'showItem', 'phoneDown',
         'kneel', 'ride', 'getOff', 'lookAt', 'putOnGloves')
        if domain == 'people' else
        ('sitDown', 'standUp', 'face', 'lieDown', 'sleep', 'goIn', 'comeOut', 'flop')))
    transitions = {
        'sitDown': ('standing', 'seated'), 'standUp': ('seated', 'standing'),
        'kneel': ('standing', 'kneeling'), 'ride': ('standing', 'riding'),
        'getOff': ('riding', 'standing'), 'lieDown': ('standing', 'lying'),
        'sleep': ('standing', 'lying'), 'goIn': ('standing', 'in carrier'),
        'comeOut': ('in carrier', 'standing'), 'flop': ('standing', 'lying'),
        'sit': ('standing', 'standing'), 'turn': ('current', 'current'),
        'walk': ('current', 'current'), 'enter': ('outside frame', 'species rest pose'),
        'exit': ('current', 'hidden'), 'walkAway': ('current', 'hidden'),
    }
    start, end = transitions.get(name, (None, None))
    if not doc and not declared:
        start, end = None, None
    return {
        'held': held,
        'startStance': start,
        'endStance': end if end or (doc and (doc['endsHidden'] or doc['endsSeated'] or doc['endsLying'])) else None,
        'endsHidden': bool(doc and doc['endsHidden']) or end == 'hidden',
        'endsSeated': bool(doc and doc['endsSeated']) or end == 'seated',
        'endsLying': bool(doc and doc['endsLying']) or end == 'lying',
        'source': 'references/actions.md + runtime STANCE lists' if doc or held else None,
        'note': 'Only documented transitions are filled in; unknown stances stay null.',
    }


def normalize_entry(raw, domain, index, ctx):
    runtime, qa, v2, library, doc_index = (
        ctx['runtime'], ctx['qa'], ctx['v2'], ctx['library'], ctx['doc_index'])
    label = raw.get('label')
    steps = raw.get('steps') or []
    names, pauses = step_names(steps)
    ordered_names = list(dict.fromkeys(name for name in names if name))
    species = raw.get('species')
    kind = runtime['speciesKinds'].get(species) if species else None
    library_record = ctx['library_by_label'].get((domain, label)) if domain == 'people' else None
    primary = names[0] if names else None

    actions = [action_record(runtime, qa, v2, doc_index, domain, name, kind)
               for name in ordered_names]
    unsupported = [record['name'] for record in actions
                   if not record['runtime']['definitionEvidence']]
    partner_names, _ = step_names(raw.get('personSteps') or [])
    partner_actions = [action_record(runtime, qa, v2, doc_index, 'people', name)
                       for name in dict.fromkeys(n for n in partner_names if n)]

    hint = library_record.get('durationHint') if library_record else None
    hint_formula = None
    if library_record:
        hint_formula = round(1.2 + 0.18 * max(1, len(library_record.get('steps') or [])), 2)
    numeric_docs = []
    for record in actions:
        doc = record['documentation']
        if doc and doc['durationRaw']:
            value = doc['durationRaw'].strip()
            if re.fullmatch(r'~?\s*\d+(?:\.\d+)?\s*s?', value):
                numeric_docs.append({'action': record['name'], 'raw': value,
                                     'seconds': float(re.findall(r'\d+(?:\.\d+)?', value)[0])})
    conflicts = [{'action': item['action'], 'documentedSeconds': item['seconds'],
                  'libraryHint': hint, 'documentedRaw': item['raw']}
                 for item in numeric_docs
                 if hint is not None and abs(item['seconds'] - float(hint)) > 0.2]

    review_status = library_record.get('reviewStatus') if library_record else None
    director_key = library_record.get('action') if library_record else primary
    measured = None
    candidates = [label, primary, director_key] + ordered_names
    for candidate in candidates:
        if candidate and candidate in ctx['measured_actions']:
            measured = ctx['measured_actions'][candidate]
            break
    verification = ctx['director']['verified'].get(director_key)
    visual_warning = bool(library_record and
                          library_record.get('id') in ctx['director']['unverified'])
    library_status = 'in-ai-context' if library_record else 'catalog-only'
    entry_approvals = approval_for_entry(
        {'id': '{}:{}'.format(domain, index), 'label': label,
         'primaryAction': primary, 'stepNames': ordered_names}, ctx['approvals'])
    approval = bool(entry_approvals)
    if approval:
        visual_status = 'visual-approved'
    elif library_record and (review_status == 'pending-runtime-check' or visual_warning
                             or (verification and 'not visually accepted' in verification)):
        visual_status = 'visual-pending'
    else:
        visual_status = 'unknown'

    label_runtime = action_record(runtime, qa, v2, doc_index, domain, label, kind)
    label_is_runtime = label_runtime['runtime']['definitionEvidence']
    steps_verified = bool(ordered_names) and not unsupported
    tiers = []
    if unsupported:
        tiers.append('unsupported')
    if not label_is_runtime or library_status == 'catalog-only':
        tiers.append('catalog-only')
    if steps_verified:
        tiers.append('runtime-verified')
    if visual_status in ('visual-pending', 'visual-approved'):
        tiers.append(visual_status)
    tiers = [tier for tier in TIER_ORDER if tier in tiers]
    primary_tier = next((tier for tier in
                         ('unsupported', 'visual-approved', 'visual-pending',
                          'runtime-verified', 'catalog-only') if tier in tiers), 'catalog-only')

    held_props = prop_kinds(raw.get('items')) + prop_kinds(raw.get('personItems'))
    compatible_props = sorted({prop for record in actions
                               for prop in ctx['prop_compatibility'].get(record['name'], [])})
    repeatable = sorted({param for record in actions for doc in [record['documentation']]
                         if doc for param in doc['repeatableParameters']})
    parameters = []
    seen_params = set()
    for record in actions:
        for param in record['runtime']['method'].get('parameters', []) if record['runtime']['method'] else []:
            key = (record['name'], param['name'])
            if key not in seen_params:
                seen_params.add(key)
                parameters.append(dict(param, action=record['name'], source='runtime method'))

    return {
        'id': domain + ':' + str(index),
        'domain': domain,
        'index': index,
        'label': label,
        'raw': raw,
        'unknownFields': sorted(set(raw.keys()) - KNOWN_ENTRY_KEYS),
        'steps': steps,
        'stepNames': names,
        'stepPausesSeconds': pauses,
        'primaryAction': primary,
        'species': species,
        'speciesKind': kind,
        'demo': {
            'items': raw.get('items'),
            'itemsHidden': raw.get('itemsHidden'),
            'heldProps': held_props,
            'pet': raw.get('pet'),
            'petOnFloor': raw.get('petOnFloor'),
            'wear': raw.get('wear'),
            'wearPerson': raw.get('wearPerson'),
            'person': raw.get('person'),
            'personSteps': raw.get('personSteps'),
            'personGap': raw.get('personGap'),
            'personScale': raw.get('personScale'),
            'personAt': raw.get('personAt'),
            'personFront': raw.get('personFront'),
            'personItems': raw.get('personItems'),
            'personItemsHidden': raw.get('personItemsHidden'),
            'stand': raw.get('stand'),
            'scale': raw.get('scale'),
            'partnerActions': [{'name': record['name'],
                                'runtime': record['runtime']}
                               for record in partner_actions],
        },
        'actions': actions,
        'parameters': parameters,
        'duration': {
            'documentedRaw': [record['documentation']['durationRaw'] for record in actions
                              if record['documentation'] and record['documentation']['durationRaw']],
            'documentedSeconds': numeric_docs,
            'libraryHint': hint,
            'libraryHintFormula': hint_formula,
            'libraryHintMatchesFormula': (hint == hint_formula) if hint is not None else None,
            'defaultDurationSource': ('tools/v2_scene_data.py:164 (1.2 + 0.18 * max(1, len(steps))), '
                                      'exported as defaultDuration by tools/v2_director.py:288')
                                     if hint is not None else None,
            'defaultDurationIsMeasured': False,
            'demoPausesSeconds': pauses,
            'conflicts': conflicts,
        },
        'measuredDuration': measured,
        'loop': {
            'value': False,
            'source': 'tools/v2_director.py context_for(): loop = False (hard-coded)',
            'declaredInRuntime': False,
            'note': 'Actions are finite GSAP timelines; repeated beats are parameters, not loops.',
            'repeatableParameters': repeatable,
        },
        'stance': stance_record(actions, doc_index, domain, primary),
        'compatibility': {
            'runtimeGroups': sorted({group for record in actions
                                     for group in record['runtime']['listedIn']}),
            'pairedActions': sorted({name for record in actions
                                     for doc in [record['documentation']] if doc
                                     for name in doc['pairedWith']}),
            'sequencePairs': sorted({name for record in actions
                                     for name in ctx['runtime']['pairs'].get('PAIR_SYNC', [])
                                     if name in [record['name']]}),
            'compatibleProps': compatible_props,
            'requires': sorted({item for record in actions
                                for doc in [record['documentation']] if doc
                                for item in doc['requires']}),
            'propInteractionVerified': bool(library_record and
                                            library_record.get('interactionVerified')),
        },
        'review': {
            'libraryStatus': library_status,
            'libraryReviewStatus': review_status,
            'directorVerification': verification,
            'directorCaveat': ctx['director']['caveat'],
            'visualWarning': visual_warning,
            'visualStatus': visual_status,
            'explicitVisualApprovalRecords': entry_approvals,
            'productionReady': 'visual-approved' in tiers,
        },
        'qualifications': tiers,
        'primaryQualification': primary_tier,
        'runtimeStepStatus': 'runtime-verified' if steps_verified else (
            'unsupported' if unsupported else 'catalog-only'),
        'unsupportedSteps': unsupported,
    }


# ----------------------------------------------------------- inconsistencies

def collect_inconsistencies(ctx, entries):
    out = []
    library = ctx['library']
    actions = library.get('actions') or []
    hints = [item.get('durationHint') for item in actions]
    formula_ok = all(
        item.get('durationHint') == round(1.2 + 0.18 * max(1, len(item.get('steps') or [])), 2)
        for item in actions)
    out.append({
        'code': 'DEFAULT_DURATION_HINT_IS_STEP_COUNT_FORMULA',
        'severity': 'high',
        'countWith138': hints.count(1.38),
        'totalLibraryActions': len(actions),
        'allMatchFormula': formula_ok,
        'evidence': ['tools/v2_scene_data.py:164',
                     'tools/v2_director.py:288 (exports durationHint as defaultDuration)',
                     'v2/data/scene-library.json'],
        'note': ('defaultDuration=1.38 is 1.2 + 0.18 x 1 for a one-step demo row. '
                 'It is a step-count hint, not a measured runtime duration; '
                 'do not present it as action length or verification.'),
    })
    conflicts = [{'entryId': entry['id'], 'label': entry['label'],
                  'conflicts': entry['duration']['conflicts']}
                 for entry in entries if entry['duration']['conflicts']]
    out.append({
        'code': 'DURATION_HINT_DIVERGES_FROM_DOCUMENTED_SECONDS',
        'severity': 'medium', 'count': len(conflicts), 'examples': conflicts[:12],
        'note': 'Documented seconds are approximate (references/actions.md); compared only '
                'where the documentation gives a plain number.',
    })
    pending = [item.get('id') for item in actions
               if item.get('reviewStatus') == 'pending-runtime-check']
    out.append({
        'code': 'REVIEW_STATUS_PENDING_FOR_ALL_LIBRARY_ACTIONS',
        'severity': 'high', 'count': len(pending), 'ids': pending,
        'note': 'No visual approval is inferred; tools/v2_director.py also states that '
                'the five M3.1 proofs are technical checks only.',
    })
    out.append({
        'code': 'V2_PET_ACTIONS_KEYS_ARE_SPECIES_NOT_ACTIONS',
        'severity': 'low',
        'value': ctx['v2'].get('petActions'),
        'note': 'v2/data/catalog.json counts.petActions = 3 lists dog/cat/rabbit keys; '
                'docs/qa/runtime-catalog.json holds the per-species action lists.',
    })
    unknown_duration = [{'name': row['name'], 'scope': row['scope'], 'line': row['line']}
                        for row in ctx['doc_rows'] if row['durationUnknown']]
    out.append({
        'code': 'DOCUMENTED_DURATION_EMPTY_PRESERVED_AS_NULL',
        'severity': 'low', 'count': len(unknown_duration), 'rows': unknown_duration,
        'note': 'Empty duration cells in references/actions.md are kept as null, not guessed.',
    })
    catalog_only_labels = [entry['id'] for entry in entries
                           if entry['review']['libraryStatus'] == 'catalog-only']
    out.append({
        'code': 'REVIEW_CATALOG_ROWS_ABSENT_FROM_AI_CONTEXT_LIBRARY',
        'severity': 'low', 'count': len(catalog_only_labels),
        'examples': catalog_only_labels[:12],
        'note': 'Pet demo rows and label variants live in tools/action-catalog.json but have '
                'no scene-library action id, so tools/v2_director.py does not export them.',
    })
    not_in_public_list = []
    for name in sorted(ctx['action_name_union']):
        for domain in ('people', 'pet'):
            method = method_record(ctx['runtime'], domain, name)
            if method and not runtime_listing(ctx['runtime'], domain, name,
                                              ctx['qa'], ctx['v2'])['qaRuntimeCatalogListed']:
                not_in_public_list.append({'name': name, 'domain': domain,
                                           'methodSource': method['source'],
                                           'methodLine': method['line']})
                break
    out.append({
        'code': 'RUNTIME_METHOD_MISSING_FROM_PUBLIC_LIST_SNAPSHOT',
        'severity': 'info', 'count': len(not_in_public_list),
        'names': not_in_public_list,
        'note': 'sequence() dispatches to rig[name] directly; a method can work without being '
                'in list(). Snapshot membership is reported separately as QA evidence.',
    })
    unsupported = [{'entryId': entry['id'], 'steps': entry['unsupportedSteps']}
                   for entry in entries if entry['unsupportedSteps']]
    out.append({
        'code': 'CATALOG_STEP_WITHOUT_RUNTIME_DEFINITION',
        'severity': 'high' if unsupported else 'info', 'count': len(unsupported),
        'entries': unsupported,
        'note': 'Zero means every step name in the demo catalog was found in runtime '
                'methods, public lists or COMBOS - it does not mean visual verification.',
    })
    unknown_fields = sorted({field for entry in entries for field in entry['unknownFields']})
    out.append({
        'code': 'UNKNOWN_CATALOG_FIELDS_PRESERVED',
        'severity': 'info', 'fields': unknown_fields,
        'note': 'Unknown keys and null values are passed through unchanged in each raw record.',
    })
    return out


# ------------------------------------------------------------------ building

def build_ctx():
    texts = {key: read_text(key) for key in SOURCE_FILES}
    catalog = read_json('action_catalog', {}) or {}
    qa = read_json('qa_runtime_catalog', {}) or {}
    v2 = read_json('v2_catalog', {}) or {}
    library = read_json('v2_scene_library', {}) or {}
    runtime = parse_runtime()
    doc_rows = parse_doc_tables(texts.get('doc_actions'))
    director = parse_director(texts.get('v2_director'))
    approvals = load_visual_approvals()
    measured_actions, measured_sha256 = runtime_measurements()
    prop_compatibility = collections.defaultdict(list)
    for group in ('props', 'heldProps'):
        for item in library.get(group) or []:
            for name in item.get('compatibleActions') or []:
                prop_compatibility[name].append(item.get('id'))
    ctx = {
        'texts': texts, 'catalog': catalog, 'qa': qa, 'v2': v2, 'library': library,
        'runtime': runtime, 'doc_rows': doc_rows,
        'doc_index': doc_records(doc_rows, 'people'),
        'director': director, 'approvals': approvals,
        'measured_actions': measured_actions, 'measured_sha256': measured_sha256,
        'prop_compatibility': dict(prop_compatibility),
        'library_by_label': {('people', item.get('id')): item
                             for item in library.get('actions') or []},
    }
    names = set()
    for domain in ('people', 'pets'):
        for row in catalog.get(domain) or []:
            for name in step_names(row.get('steps') or [])[0]:
                if name:
                    names.add(name)
    names.update(runtime['personActionNames'])
    names.update(runtime['combos'].keys())
    for group in runtime['petActionNamesBySpecies'].values():
        names.update(group)
    ctx['action_name_union'] = sorted(names)
    return ctx


def build_report():
    ctx = build_ctx()
    entries = []
    for domain in ('people', 'pets'):
        for index, row in enumerate(ctx['catalog'].get(domain) or []):
            entries.append(normalize_entry(row, domain, index, ctx))
    manifest, manifest_digest = source_manifest()

    tier_counts = {tier: sum(tier in entry['qualifications'] for entry in entries)
                   for tier in TIER_ORDER}
    primary_counts = collections.Counter(entry['primaryQualification'] for entry in entries)
    runtime_counts = collections.Counter(entry['runtimeStepStatus'] for entry in entries)
    visual_counts = collections.Counter(entry['review']['visualStatus'] for entry in entries)
    library_counts = collections.Counter(entry['review']['libraryStatus'] for entry in entries)

    report = {
        'tool': 'tools/m5_action_catalog.py',
        'schemaVersion': SCHEMA_VERSION,
        'purpose': 'Read-only recovery and qualification of the action catalog; no runtime, '
                   'rig, SVG, GSAP or evidence from M0-M4 is rewritten.',
        'statusDefinitions': STATUS_DEFINITIONS,
        'counts': {
            'catalogPeopleRows': len(ctx['catalog'].get('people') or []),
            'catalogPetRows': len(ctx['catalog'].get('pets') or []),
            'catalogRows': len(entries),
            'sceneLibraryActions': len(ctx['library'].get('actions') or []),
            'runtimePersonDefinitionNames': len(ctx['runtime']['personActionNames']),
            'runtimePetDefinitionNamesBySpecies': {
                species: len(names) for species, names in
                ctx['runtime']['petActionNamesBySpecies'].items()},
            'runtimeMethodNames': {
                'person': len(ctx['runtime']['personMethods']),
                'pet': len(ctx['runtime']['petMethods'])},
            'runtimeCombos': len(ctx['runtime']['combos']),
            'runtimeMeasuredActions': len(ctx['measured_actions']),
            'runtimeMeasurementEvidenceSha256': ctx['measured_sha256'],
            'documentedActionRows': len(ctx['doc_rows']),
            'uniqueStepNames': len(ctx['action_name_union']),
            'primaryQualification': {tier: primary_counts.get(tier, 0) for tier in TIER_ORDER},
            'qualificationTiersOverlapping': tier_counts,
            'runtimeStepStatus': dict(runtime_counts),
            'visualStatus': dict(visual_counts),
            'libraryStatus': dict(library_counts),
            'visualApprovedEntries': tier_counts['visual-approved'],
            'explicitVisualApprovalRecords': len(ctx['approvals']),
        },
        'claims': {
            'allCatalogRowsVerified': False,
            'allPeopleRowsVisualApproved': False,
            'note': ('Definitions found in runtime sources are reported as definition-level '
                     'evidence only. No visual approval is granted by this tool.'),
        },
        'sources': manifest,
        'sourceManifestDigest': manifest_digest,
        'runtimeSnapshot': {
            'version': (ctx['v2'].get('runtimeVersion') or
                        (ctx['qa'].get('version'))),
            'personGroups': ctx['runtime']['personGroups'],
            'petGroups': ctx['runtime']['petGroups'],
            'petSpeciesKinds': ctx['runtime']['speciesKinds'],
            'pairSync': ctx['runtime']['pairs'],
            'combos': {name: {'params': value.get('params'),
                              'about': value.get('about'),
                              'steps': value.get('steps')}
                       for name, value in ctx['runtime']['combos'].items()},
            'qaSnapshotCounts': {
                'personActionCount': ctx['qa'].get('personActionCount'),
                'petActionCounts': ctx['qa'].get('petActionCounts'),
                'actionCatalog': ctx['qa'].get('actionCatalog'),
            },
            'v2CatalogCounts': ctx['v2'].get('counts'),
        },
        'reviewPolicy': {
            'directorVerifiedActions': ctx['director']['verified'],
            'directorUnverifiedInteractions': ctx['director']['unverified'],
            'directorCaveat': ctx['director']['caveat'],
            'visualApprovalRecords': ctx['approvals'],
        },
        'inconsistencies': sorted(collect_inconsistencies(ctx, entries),
                                  key=lambda item: item['code']),
        'entries': entries,
    }
    return report


def build_context(report):
    entries = report['entries']
    actions = []
    for entry in entries:
        primary = next((record for record in entry['actions']
                        if record['name'] == entry['primaryAction']), None)
        method = primary['runtime']['method'] if primary else None
        actions.append({
            'id': entry['id'],
            'label': entry['label'],
            'domain': entry['domain'],
            'runtimeAction': entry['primaryAction'],
            'kind': (entry['species'] or entry['domain']),
            'steps': entry['steps'],
            'parameters': entry['parameters'],
            'runtimeSignature': method['signatureRaw'] if method else None,
            'duration': entry['duration'],
            'measuredDuration': entry.get('measuredDuration'),
            'loop': entry['loop'],
            'stance': entry['stance'],
            'props': {'held': entry['demo']['heldProps'],
                      'compatible': entry['compatibility']['compatibleProps'],
                      'interactionVerified': entry['compatibility']['propInteractionVerified']},
            'compatibility': entry['compatibility'],
            'review': entry['review'],
            'qualifications': entry['qualifications'],
            'primaryQualification': entry['primaryQualification'],
            'productionReady': entry['review']['productionReady'],
            'verification': (entry['review']['directorVerification'] or
                             'runtime definition found; no visual acceptance record'
                             if entry['runtimeStepStatus'] == 'runtime-verified' else
                             'catalog only - not visually accepted'),
        })
    canonical = json.dumps(report['entries'], sort_keys=True, ensure_ascii=False).encode('utf-8')
    return {
        'contextVersion': CONTEXT_VERSION,
        'generatedBy': 'tools/m5_action_catalog.py context',
        'source': 'normalised single source: tools/m5_action_catalog.py',
        'sourceManifestDigest': report['sourceManifestDigest'],
        'normalizedEntriesSha256': sha256_bytes(canonical),
        'counts': report['counts'],
        'actions': actions,
        'combos': report['runtimeSnapshot']['combos'],
        'warnings': [
            'Definition-level runtime evidence is not visual approval.',
            'defaultDuration is a step-count hint (1.38 for one step), not a measured duration.',
            'No entry is marked visual-approved without an explicit approval record.',
        ],
        'note': ('Mirrors the shape used by tools/v2_director.py context_for(); '
                 'productionReady is true only for explicit visual approval.'),
    }


# ---------------------------------------------------------------- output/CLI

def atomic_write_json(path, payload):
    directory = os.path.dirname(os.path.abspath(path)) or '.'
    os.makedirs(directory, exist_ok=True)
    temp = os.path.join(directory, os.path.basename(path) + '.tmp.' + str(os.getpid()))
    try:
        with open(temp, 'w', encoding='utf-8', newline='\n') as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write('\n')
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.remove(temp)


def emit(payload):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except (AttributeError, OSError, ValueError):
        pass
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def display_path(path):
    path = os.path.abspath(path)
    try:
        return os.path.relpath(path, ROOT)
    except ValueError:
        return path


def command_report(args):
    report = build_report()
    target = os.path.abspath(args.out or DEFAULT_REPORT)
    if args.check:
        try:
            with open(target, encoding='utf-8') as handle:
                existing = json.load(handle)
        except (OSError, ValueError):
            print('check: report missing or invalid: ' + display_path(target))
            return 2
        ok = existing == report
        print('check: ' + ('MATCH' if ok else 'MISMATCH') + ' ' + display_path(target))
        return 0 if ok else 2
    atomic_write_json(target, report)
    counts = report['counts']
    print('rows={catalogRows} people={catalogPeopleRows} pets={catalogPetRows} '
          'runtimeSteps={runtimeStepStatus} primary={primaryQualification} '
          'visualApproved={visualApprovedEntries}'.format(**{
              'catalogRows': counts['catalogRows'],
              'catalogPeopleRows': counts['catalogPeopleRows'],
              'catalogPetRows': counts['catalogPetRows'],
              'runtimeStepStatus': counts['runtimeStepStatus'],
              'primaryQualification': counts['primaryQualification'],
              'visualApprovedEntries': counts['visualApprovedEntries'],
          }))
    print('wrote ' + display_path(target))
    return 0


def command_context(args):
    context = build_context(build_report())
    if args.out:
        target = os.path.abspath(args.out)
        atomic_write_json(target, context)
        print('wrote ' + display_path(target))
    else:
        emit(context)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    sub = parser.add_subparsers(dest='command')
    report = sub.add_parser('report', help='build the normalised catalog report')
    report.add_argument('--out', default=None, help='output JSON path (default: evidence/m5-action-catalog.json)')
    report.add_argument('--check', action='store_true', help='compare with the report on disk, do not write')
    context = sub.add_parser('context', help='emit an AI-context-shaped JSON')
    context.add_argument('--out', default=None, help='write JSON instead of printing it')
    args = parser.parse_args(argv)
    if args.command == 'report':
        return command_report(args)
    if args.command == 'context':
        return command_context(args)
    parser.print_help()
    return 1


if __name__ == '__main__':
    raise SystemExit(main())

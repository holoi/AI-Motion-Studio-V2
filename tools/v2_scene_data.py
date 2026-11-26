#!/usr/bin/env python3
"""Milestone 3 — sinh dữ liệu thư viện Scene/Prop/Action từ catalog runtime có sẵn.

Không định nghĩa action hay prop mới: mọi id lấy từ `v2/data/catalog.json` và
`tools/action-catalog.json` (đều do `VGCharacter.list()` / demo sheet của upstream tạo).
Thumbnail prop là icon SVG tóm tắt do dự án vẽ, không phải ảnh chụp runtime.
Output: v2/data/scene-library.json, v2/data/prop-thumbs/<kind>.svg
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'v2', 'data')

GROUP_RULES = [
    ('Đứng / nghỉ', r'^(idle|fidget|shrug|crossArms|handsOnHips|yawnStretch|salute|okSign|shush)$'),
    ('Đi bộ / vào cảnh', r'walk|march|stroll|stepInPlace|hurry|enter|exit|comeOut|goIn'),
    ('Ngồi / đứng dậy', r'sit|stand|kneel|ride|getOff'),
    ('Trò chuyện', r'speak|say|explain|call|introduce|callOut|whisper|hearWhisper|greet|notify'),
    ('Lắng nghe / suy nghĩ', r'listen|ponder|lookAround|scratchHead|headInHands|checkWatch'),
    ('Chỉ / giải thích', r'point|present|show|readChart|holdSign|showSize|finger|beckon'),
    ('Gật đầu / lắc đầu', r'^(nod|shake)$'),
    ('Vẫy / chào', r'wave|clap|highFive|salute|bow|wai|thumbsUp|fingerHeart|vSign'),
    ('Cảm xúc', r'express|worry|laugh|cheer|relief|startle|cry|facepalm|embarrass|relief'),
    ('Đạo cụ / tương tác', r'drink|write|typing|pay|handOver|take|carry|give|pour|stamp|phone|hold|leash|unleash|wash|putOn|takeOff'),
]

PROP_META = {
    'chair': ('furniture', {'seat': [0.5, 0.58]}, ['sitDown', 'sit', 'standUp']),
    'stool': ('furniture', {'seat': [0.5, 0.55]}, ['sitDown', 'sit', 'standUp']),
    'table': ('furniture', {'top': [0.5, 0.32]}, ['write', 'drink', 'readChart']),
    'counter': ('furniture', {'top': [0.5, 0.32]}, ['payByQR', 'payByCard', 'wipeCounter']),
    'paystand': ('furniture', {'reader': [0.5, 0.6]}, ['payByQR', 'payByCard']),
    'plant': ('static', {'base': [0.5, 1]}, []),
    'tree': ('static', {'base': [0.5, 1]}, []),
    'lamp': ('static', {'base': [0.5, 1]}, []),
    'floorlamp': ('static', {'base': [0.5, 1]}, []),
    'tv': ('static', {'base': [0.5, 1]}, []),
    'bowl': ('static', {'base': [0.5, 1]}, ['pourDrink']),
    'scale': ('static', {'base': [0.5, 1]}, ['weigh']),
    'carrier': ('animated', {'base': [0.5, 1], 'door': [0.8, 0.5]}, ['leash', 'unleash']),
    'scooter': ('animated', {'seat': [0.5, 0.62]}, ['ride', 'getOff']),
    'laptop': ('static', {'base': [0.5, 1]}, ['typing']),
    'monitor': ('static', {'base': [0.5, 1]}, []),
    'xray': ('animated', {'screen': [0.5, 0.45]}, ['showXray']),
}

HELD = {
    'cup': ['drink', 'pourDrink', 'hideItem', 'showItem', 'handOver'],
    'clipboard': ['write', 'readChart', 'showItem'],
    'phone': ['call', 'notify', 'tapPhone', 'showPhone', 'takeSelfie'],
    'syringe': ['inject'], 'pills': ['givePill'], 'leash': ['leash', 'unleash'],
    'bag': ['handOverBag', 'takeBag'], 'card': ['payByCard', 'giveChange'],
    'stampcard': ['stampCard'], 'cash': ['giveChange', 'takeChange'],
}

EXPRESSION_LABELS = {
    'happy': 'Vui', 'sad': 'Buồn', 'surprised': 'Bất ngờ', 'angry': 'Tức giận',
    'thinking': 'Suy nghĩ', 'laughing': 'Cười', 'worried': 'Lo lắng',
    'confused': 'Bối rối', 'tired': 'Mệt', 'crying': 'Khóc',
    'embarrassed': 'Ngại', 'sleepy': 'Buồn ngủ',
}

THUMB_SHAPES = {
    'chair': '<rect x="34" y="42" width="52" height="46" rx="6" fill="#c98a5e"/><rect x="30" y="12" width="60" height="34" rx="7" fill="#a86a48"/><path d="M38 88v22M82 88v22" stroke="#8b5e43" stroke-width="9"/>',
    'stool': '<ellipse cx="60" cy="46" rx="32" ry="12" fill="#c98a5e"/><path d="M36 52v48M84 52v48" stroke="#8b5e43" stroke-width="9"/>',
    'table': '<rect x="12" y="42" width="96" height="14" rx="6" fill="#b07c56"/><path d="M22 56v44M98 56v44" stroke="#8b5e43" stroke-width="9"/>',
    'counter': '<rect x="10" y="36" width="100" height="56" rx="6" fill="#c9ad8c"/><path d="M60 36v56" stroke="#a88a6a" stroke-width="4"/>',
    'paystand': '<rect x="42" y="28" width="36" height="52" rx="6" fill="#2f9e8f"/><rect x="48" y="34" width="24" height="30" fill="#dff5ed"/><path d="M60 80v20" stroke="#277367" stroke-width="8"/>',
    'plant': '<path d="M42 92h36l-6-38H48z" fill="#c9765f"/><path d="M60 54c-26-30-4-48 0-52 6 20 26 34 0 52z" fill="#5aa070"/>',
    'tree': '<path d="M54 100h12V58H54z" fill="#8b6049"/><circle cx="60" cy="42" r="30" fill="#4f9d6b"/>',
    'lamp': '<rect x="52" y="40" width="16" height="52" fill="#6b7c86"/><path d="M32 40h56l-12-22H44z" fill="#f1dfbd"/><rect x="42" y="92" width="36" height="8" rx="4" fill="#6b7c86"/>',
    'floorlamp': '<path d="M56 96V44h8v52z" fill="#8a6a54"/><path d="M32 44h56L76 14H44z" fill="#f1dfbd"/><rect x="40" y="96" width="40" height="7" rx="3" fill="#8a6a54"/>',
    'tv': '<rect x="14" y="26" width="92" height="58" rx="7" fill="#2b2f36"/><rect x="20" y="32" width="80" height="46" fill="#6fb4c5"/><path d="M54 84v14M40 98h40" stroke="#2b2f36" stroke-width="6"/>',
    'bowl': '<path d="M22 50h76q-6 38-38 38T22 50z" fill="#d9534f"/><ellipse cx="60" cy="50" rx="38" ry="10" fill="#f0a09a"/>',
    'scale': '<rect x="32" y="22" width="56" height="76" rx="8" fill="#c9d1d9"/><rect x="38" y="30" width="44" height="22" rx="4" fill="#e8f3f6"/><path d="M38 58h44" stroke="#8fa3ad" stroke-width="4"/>',
    'carrier': '<rect x="26" y="42" width="68" height="50" rx="8" fill="#4fa3c7"/><path d="M46 42V28h28v14" fill="none" stroke="#3d7d97" stroke-width="7"/><path d="M60 44v48" stroke="#d7f0f7" stroke-width="4"/>',
    'scooter': '<circle cx="30" cy="88" r="12" fill="#39434a"/><circle cx="92" cy="88" r="12" fill="#39434a"/><path d="M30 88h50L94 46H76L64 78" fill="none" stroke="#2f9e8f" stroke-width="8"/><path d="M72 38h26" stroke="#39434a" stroke-width="7"/>',
    'laptop': '<path d="M24 34h72v48H24z" fill="#b8bfc8"/><path d="M14 88h92l-6 10H20z" fill="#8f9aa5"/>',
    'monitor': '<rect x="18" y="24" width="84" height="58" rx="6" fill="#2b2f36"/><rect x="24" y="30" width="72" height="46" fill="#9bc6d3"/><path d="M60 82v14M44 98h32" stroke="#2b2f36" stroke-width="6"/>',
    'xray': '<rect x="26" y="16" width="68" height="76" rx="5" fill="#e9eef1"/><rect x="34" y="24" width="52" height="52" fill="#9fc3cf"/><path d="M40 70l44-40" stroke="#fff" stroke-width="6"/>',
    'cup': '<path d="M34 38h52l-8 50H42z" fill="#f2f5f6"/><path d="M86 48q18 4 4 24" fill="none" stroke="#f2f5f6" stroke-width="7"/>',
    'clipboard': '<rect x="32" y="22" width="56" height="72" rx="5" fill="#c98a5e"/><rect x="40" y="34" width="40" height="50" fill="#f3efe4"/><rect x="50" y="16" width="20" height="10" rx="3" fill="#8b5e43"/>',
    'phone': '<rect x="40" y="18" width="40" height="80" rx="8" fill="#2b2f36"/><rect x="44" y="26" width="32" height="62" rx="3" fill="#9ed7e7"/>',
    'syringe': '<path d="M30 74l46-46M70 42l14 14" stroke="#c9d1d9" stroke-width="10"/><path d="M28 76l-12 12" stroke="#6faebe" stroke-width="7"/>',
    'pills': '<circle cx="46" cy="60" r="16" fill="#e07070"/><circle cx="74" cy="60" r="16" fill="#f0d7a0"/><path d="M46 44v32M58 60h16" stroke="#fff" stroke-width="4"/>',
    'leash': '<path d="M32 34q60 0 30 34t14 34" fill="none" stroke="#8b5e43" stroke-width="6"/><rect x="24" y="24" width="16" height="16" rx="4" fill="#c98a5e"/>',
    'bag': '<path d="M30 46h60l-6 52H36z" fill="#a86a48"/><path d="M46 46V34q14-16 28 0v12" fill="none" stroke="#8b5e43" stroke-width="7"/>',
    'card': '<rect x="26" y="38" width="68" height="46" rx="6" fill="#4fa3c7"/><rect x="34" y="48" width="20" height="14" rx="2" fill="#f1dfbd"/>',
    'stampcard': '<rect x="32" y="24" width="56" height="72" rx="5" fill="#f2dfae"/><circle cx="60" cy="52" r="12" fill="none" stroke="#c46b5c" stroke-width="5"/>',
    'cash': '<rect x="20" y="40" width="80" height="44" rx="5" fill="#8fc39a"/><circle cx="60" cy="62" r="12" fill="none" stroke="#5d9a6d" stroke-width="4"/>',
}


def group_of(label):
    for name, pattern in GROUP_RULES:
        if re.search(pattern, label, re.I):
            return name
    return 'Khác'


def thumb(kind):
    body = THUMB_SHAPES.get(kind, '<circle cx="60" cy="60" r="34" fill="#45c6b2"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="120" height="120">'
            '<rect width="120" height="120" rx="16" fill="#162935"/>'
            '<rect y="96" width="120" height="24" fill="#0d1a22"/>' + body + '</svg>\n')


def main():
    catalog = json.load(open(os.path.join(DATA, 'catalog.json'), encoding='utf-8'))
    demo = json.load(open(os.path.join(ROOT, 'tools', 'action-catalog.json'), encoding='utf-8'))
    demo_people = {row['label']: row for row in demo.get('people', [])}

    props = []
    for kind in catalog['props']:
        category, anchors, compatible = PROP_META.get(kind, ('static', {'base': [0.5, 1]}, []))
        props.append({
            'id': kind, 'kind': kind,
            'name': kind[0].upper() + kind[1:],
            'thumbnail': f'/v2/data/prop-thumbs/{kind}.svg',
            'category': category,
            'scale': 1.0,
            'anchors': anchors,
            'compatibleActions': compatible,
            'interactionVerified': False,
            'sceneField': 'props[]' if kind in PROP_META else 'character.holds',
            'version': 1,
            'license': 'MIT (upstream runtime, character-skill-build 0.81.0)',
            'reviewStatus': 'pending-runtime-check',
        })
    held = []
    for kind, compatible in HELD.items():
        held.append({
            'id': 'held-' + kind, 'kind': kind, 'name': kind,
            'thumbnail': f'/v2/data/prop-thumbs/{kind}.svg',
            'category': 'held', 'scale': 1.0, 'anchors': {'hand': 'R'},
            'compatibleActions': compatible, 'interactionVerified': False,
            'sceneField': 'characters[].holds', 'version': 1,
            'license': 'MIT (upstream runtime, character-skill-build 0.81.0)',
            'reviewStatus': 'pending-runtime-check',
        })

    actions = []
    for row in catalog['demoRows']:
        label = row['label']
        steps = row.get('steps') or []
        first = steps[0] if steps and isinstance(steps[0], (str, list)) else ''
        action_id = first[0] if isinstance(first, list) and first else (first if isinstance(first, str) else label)
        detail = demo_people.get(label, {})
        item = detail.get('items') or {}
        held_kind = None
        for hand in ('R', 'L'):
            value = item.get(hand)
            if isinstance(value, dict): value = value.get('kind')
            if value: held_kind = value; break
        actions.append({
            'id': label,
            'action': action_id,
            'kind': row.get('kind', 'action'),
            'group': group_of(label),
            'thumbnail': None,
            'steps': steps,
            'stance': detail.get('stand') or '.runtime-default',
            'prop': held_kind,
            'durationHint': round(1.2 + 0.18 * max(1, len(steps)), 2),
            'version': 1,
            'license': 'MIT (upstream runtime, character-skill-build 0.81.0)',
            'reviewStatus': 'pending-runtime-check',
        })

    library = {
        'generatedBy': 'tools/v2_scene_data.py',
        'runtimeVersion': catalog.get('runtimeVersion'),
        'upstream': catalog.get('upstream'),
        'counts': {'props': len(props), 'held': len(held), 'actions': len(actions),
                   'expressions': len(catalog['expressions']), 'combos': len(catalog['combos'])},
        'speedLimits': {'min': 0.5, 'max': 2.0, 'note': 'Hệ số nhân độ dài action (giây) trong steps; không đổi runtime.'},
        'camera': {
            'shotValues': ['face', 'chest', 'full', 'wide', False],
            'presets': [
                {'id': 'wide', 'label': 'Toàn cảnh', 'shot': 'wide'},
                {'id': 'full', 'label': 'Toàn thân', 'shot': 'full'},
                {'id': 'chest', 'label': 'Trung cảnh', 'shot': 'chest'},
                {'id': 'face', 'label': 'Cận cảnh', 'shot': 'face'},
            ],
            'limitNote': '2D: shot chỉ nhận face/chest/full/wide/false hoặc danh sách tên nhân vật; 3D: dùng set.view (pitch -8…15, yaw ±60, lens >= 400, distance > 50, blur 0…30).',
        },
        'props': props,
        'heldProps': held,
        'actions': actions,
        'expressions': [{'id': e, 'name': EXPRESSION_LABELS.get(e, e), 'group': 'Cảm xúc',
                         'reviewStatus': 'runtime-supported', 'version': 1} for e in catalog['expressions']],
        'combos': catalog['combos'],
    }
    thumbs = os.path.join(DATA, 'prop-thumbs')
    os.makedirs(thumbs, exist_ok=True)
    for kind in sorted(THUMB_SHAPES):
        with open(os.path.join(thumbs, kind + '.svg'), 'w', encoding='utf-8') as f:
            f.write(thumb(kind))
    with open(os.path.join(DATA, 'scene-library.json'), 'w', encoding='utf-8') as f:
        json.dump(library, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(f'[v2_scene_data] {len(props)} props · {len(held)} held · {len(actions)} actions · {len(catalog["expressions"])} moods')


if __name__ == '__main__':
    main()

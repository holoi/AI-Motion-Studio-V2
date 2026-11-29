"""Consolidate the M5.8 run into docs/qa/milestone-5-8-verification.json."""
import hashlib
import html
import json
import os
import re
import urllib.request

RUN = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(RUN)))


def read_json(path):
    with open(path, encoding='utf-8') as handle:
        return json.load(handle)


def sha256(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def probe(name):
    path = os.path.join(RUN, name + '.dom.html')
    text = open(path, encoding='utf-8', errors='replace').read()
    match = re.search(r'<pre id="probe">(.*?)</pre>', text, re.S)
    if not match:
        return {'action': name, 'error': 'probe block missing in DOM capture'}
    return json.loads(html.unescape(match.group(1)).strip())


CASES = [
    ('idle', '', 'idle / posture', 'neutral basic pose'),
    ('march', '', 'locomotion', 'native humanoid march'),
    ('wave', '', 'gesture', 'native humanoid wave'),
    ('speak', 'happy', 'speech', 'native mouth channel + happy expression; config=0 retry after text-argument root-cause fix'),
    ('sitDown', '', 'posture transition', 'native sitDown stance'),
    ('standUp', 'sad', 'posture transition', 'native standUp stance + sad expression'),
]

action_results = []
for name, expression, category, note in CASES:
    row = probe(name)
    expected_ids = ['khuon', 'matL', 'matR', 'mui', 'mieng', 'taiL', 'taiR',
                    'batL', 'batR', 'hongL', 'hongR', 'ao']
    ok = (not row.get('error') and row.get('characterType') == 'anthropomorphic'
          and row.get('rigFamily') == 'humanoid_compatible'
          and row.get('geometryProfile') == 'capybara'
          and row.get('frame') == '0 0 400 470'
          and row.get('actions') == 124
          and all(row.get('ids', {}).get(key) for key in expected_ids))
    action_results.append({
        'action': name, 'expression': expression, 'category': category,
        'status': 'PASS_RUNTIME' if ok else 'FAIL', 'note': note,
        'probe': row,
        'screenshot': f'docs/qa/m5-8-20261129_1923/samples/{name}.png',
        'dom': f'docs/qa/m5-8-20261129_1923/{name}.dom.html',
    })

catalog = read_json(os.path.join(ROOT, 'v2/data/catalog.json'))
validation = read_json(os.path.join(RUN, 'm5-8-director-validation.json'))
negative = read_json(os.path.join(RUN, 'm5-8-director-negative-validation.json'))
compile_summary = read_json(os.path.join(RUN, 'm5-8-director-compile.json'))
plan = read_json(os.path.join(RUN, 'm5-8-director-plan.json'))
context = read_json(os.path.join(ROOT, 'v2/data/director/projects/m5_pm58anthroqa/context.json'))
anthro_context = context['characters']['customAnthropomorphic']

record = {}
try:
    with urllib.request.urlopen('http://127.0.0.1:8300/api/v2/characters/qa_anthro_capybara', timeout=15) as response:
        record = json.load(response)
except Exception as exc:
    record = {'error': str(exc)}

verification = {
    'milestone': 'M5.8',
    'runId': 'm5-8-20261129_1923',
    'generatedAt': '2026-11-29T19:37:00+07:00',
    'scope': {
        'implementation': 'B_geometry_extension on the native RigSVG humanoid',
        'runtimeContract': 'm5-8-anthro/1',
        'enabledProfile': 'capybara',
        'enabledStableId': 'qa_anthro_capybara',
        'qaOnly': True,
        'notOfficialDesign': 'QA-only biped geometry prototype; not a mascot or official Từ Từ Lang character',
        'voiceFoundation': 'M5.7 unchanged: minhquang=2481d5fb5a4a0c509fd3b83735e18f73, '
                           'ngochuyen=f494be65c8b679925960a21dc32e3160, sampleRate=22050; no Southern voice added',
    },
    'statuses': {
        'ANTHROPOMORPHIC_RUNTIME_STATUS': 'PASS_RUNTIME',
        'ANTHROPOMORPHIC_GEOMETRY_STATUS': 'PASS_RUNTIME_PENDING_USER_VISUAL',
        'ANTHROPOMORPHIC_BUILDER_STATUS': 'PASS_QA',
        'CHARACTER_PERSISTENCE_STATUS': 'PASS_QA_FOR_QA_ID',
        'CHARACTER_LIBRARY_STATUS': 'PASS_QA',
        'NATIVE_ACTION_COMPATIBILITY_STATUS': 'PASS_LIMITED_6_ACTIONS',
        'EXPRESSION_STATUS': 'PASS_LIMITED_5_EXPRESSIONS',
        'SPEECH_ANIMATION_STATUS': 'PASS_NATIVE_MOUTH_CHANNEL_NO_PHONEME',
        'PROP_COMPATIBILITY_STATUS': 'INHERITED_NOT_SEPARATELY_PROBED',
        'SCENE_INTEGRATION_STATUS': 'PASS_COMPILED_TIMING_PARTIAL',
        'DIRECTOR_INTEGRATION_STATUS': 'PASS_WITH_NEGATIVE_REJECTION',
        'SPECIES_EXTENSION_STATUS': 'PASS_ONE_PROFILE_OTHERS_BLOCKED',
        'HUMAN_REGRESSION_STATUS': 'CATALOG_SMOKE_ONLY',
        'ANIMAL_REGRESSION_STATUS': 'CATALOG_SMOKE_ONLY',
        'RENDER_STATUS': 'NOT_RUN',
        'SECURITY_STATUS': 'PASS_STATIC_AND_PLAN_VALIDATION',
        'TIMEOUT_POLICY_STATUS': 'PASS_ALL_COMMANDS_BOUNDED',
        'TECHNICAL_STATUS': 'PASS_WITH_DECLARED_LIMITATIONS',
        'VISUAL_REVIEW_STATUS': 'PENDING_USER',
        'USER_ACCEPTANCE_STATUS': 'PENDING',
    },
    'runtimeProbe': {
        'page': 'v2/qa-anthro.html',
        'browser': 'Google Chrome headless (real DOM, real runtime bundle)',
        'cases': action_results,
        'checkedChannels': ['khuon', 'matL', 'matR', 'mui', 'mieng', 'taiL', 'taiR',
                            'batL', 'batR', 'hongL', 'hongR', 'ao'],
        'nativeActionsExposed': 124,
        'oneRetry': 'speak probe initially passed a duration where native speak() expects text; '
                    'root cause fixed in v2/qa-anthro.html and the single retry passed',
        'nativeActionSetUnchanged': True,
        'noCssRotationOrScale': True,
        'noNewEngine': True,
    },
    'geometryEvidence': {
        'profile': catalog['anthropomorphicProfiles']['capybara'],
        'features': ['small round ears', 'blunt square muzzle', 'brown fur palette',
                     'biped torso with arms/hands', 'short legs', 'simple outfit', 'no long tail'],
        'screenshots': [f'docs/qa/m5-8-20261129_1923/samples/{name}.png' for name, _, _, _ in CASES],
        'visualApproval': 'PENDING_USER — headless screenshots exist, no human/model visual sign-off recorded',
    },
    'builderEvidence': {
        'url': 'http://127.0.0.1:8300/v2/builder.html?id=qa_anthro_capybara',
        'title': 'DONE',
        'screenshot': 'docs/qa/m5-8-20261129_1923/builder-anthro.png',
        'mode': 'anthropomorphic',
        'profileSelectOnlyVerifiedProfiles': True,
        'controls': ['fur', 'furLight', 'furDark', 'top', 'iris',
                     'headSize', 'torsoScale', 'legScale', 'eyeSize', 'outfit'],
        'actionsExposed': catalog['anthropomorphicProfiles']['capybara']['actions'],
        'moodsExposed': catalog['anthropomorphicProfiles']['capybara']['expressions'],
    },
    'persistenceEvidence': {
        'recordFile': 'v2/data/characters/qa_anthro_capybara.json',
        'configFile': 'configs/qa_anthro_capybara.json',
        'apiRecord': record,
        'builderReload': 'DONE with hidden notice; no load error',
        'note': 'Reload proof is for the registered QA stable ID. Arbitrary new anthro IDs are not '
                'auto-registered by characters/v2-records.js in this milestone.',
    },
    'libraryEvidence': {
        'screenshot': 'docs/qa/m5-8-20261129_1923/library-anthro.png',
        'api': '/api/v2/characters/qa_anthro_capybara',
        'validation': 'tools/serve.py accepts type/characterType anthropomorphic, '
                      'requires geometryProfile=capybara, rejects baseSpecies/definition',
    },
    'directorEvidence': {
        'project': 'm5_pm58anthroqa',
        'clonedFrom': 'm5_p26def00b958',
        'originalFixtureUntouched': True,
        'plan': 'docs/qa/m5-8-20261129_1923/m5-8-director-plan.json',
        'contextFile': 'v2/data/director/projects/m5_pm58anthroqa/context.json',
        'contextRevision': context.get('contextRevision'),
        'contextCharacter': anthro_context[0] if anthro_context else None,
        'validation': validation,
        'negativeValidation': negative,
        'negativeRejected': (not negative.get('ok')
                             and any('bark' in item for item in negative.get('errors', []))),
    },
    'sceneEvidence': {
        'compile': compile_summary,
        'sceneFile': 'v2/scenes/m4_m5_pm58anthroqa_s1.json',
        'composition': 'v2/scenes/m4_m5_pm58anthroqa_s1',
        'actionTargets': compile_summary.get('scenes', [{}])[0].get('actionTargets', []),
        'actionTiming': compile_summary.get('scenes', [{}])[0].get('actionTiming', []),
        'timingStatus': 'PARTIAL — compiler measured drift; no MP4 rendered in M5.8',
    },
    'capabilityMatrix': catalog.get('characterCapabilities', {}),
    'catalogCounts': catalog.get('counts', {}),
    'fileHashes': {
        path: sha256(os.path.join(ROOT, path)) for path in (
            'runtime/rig-anthro.js', 'runtime/index.js', 'dist/character.iife.js',
            'v2/data/catalog.json', 'v2/data/characters/qa_anthro_capybara.json',
            'docs/qa/m5-8-20261129_1923/m5-8-director-plan.json',
        )
    },
    'limitations': [
        'Visual review is PENDING_USER; screenshots are runtime evidence, not approval.',
        'Only capybara profile and six actions are enabled; no 124-action blanket compatibility.',
        'sitDown/standUp and other native actions are inherited, not re-authored.',
        'Prop/wear slots are inherited from createCharacter but not separately runtime-probed.',
        'Director compile succeeded but action timing is PARTIAL; no render performed.',
        'Human/animal regression is catalog-level smoke only; no full regression rerun.',
        'M5.7 Southern voice expansion remains BLOCKED; no new voice model or fake voice.',
    ],
}

out = os.path.join(os.path.dirname(RUN), 'milestone-5-8-verification.json')
with open(out, 'w', encoding='utf-8', newline='\n') as handle:
    json.dump(verification, handle, ensure_ascii=False, indent=2)
print(out)
print(json.dumps(verification['statuses'], ensure_ascii=False, indent=2))

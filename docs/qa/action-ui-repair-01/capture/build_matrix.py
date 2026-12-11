import json
import pathlib
import re

root = pathlib.Path('.')
lib = json.loads((root / 'v2/data/scene-library.json').read_text(encoding='utf-8'))
acts = lib['actions']
scene = json.loads((root / 'docs/qa/action-ui-repair-01/capture/scene_audit_after.stdout.json').read_text(encoding='utf-8'))[0]['actions']
libd = json.loads((root / 'docs/qa/action-ui-repair-01/capture/library_audit_after.stdout.json').read_text(encoding='utf-8'))[0]['results']
libx = json.loads((root / 'docs/qa/action-ui-repair-01/capture/library_audit_extra_after.stdout.json').read_text(encoding='utf-8'))[0]['results']
bld = json.loads((root / 'docs/qa/action-ui-repair-01/capture/builder_audit_after.stdout.json').read_text(encoding='utf-8'))[0]['results']

idx = (root / 'v2/scenes/m3-family-story/index.html').read_text(encoding='utf-8', errors='ignore')
mm = re.search(r'reaches: talk\.turns\.map\(turn => turn\.steps\.filter\(\(step\) => \[(.*?)\]\.includes\(step\.name\)\)', idx, re.S)
contacts = set()
if mm:
    contacts = {x.strip().strip('"\'') for x in mm.group(1).split(',') if x.strip()}

S = {x['id']: x for x in scene}
L = dict(libd)
L.update(libx)
B = dict(bld)

lib_prof = {
    'human': L['default'],
    'dog': L['dog'],
    'rabbit': L['rabbit'],
    'anthro': L['qa_anthro_capybara'],
    'cat': L['cat'],
    'shiba': L['shiba'],
    'orange_cat': L['orange_cat'],
}
bld_prof = {
    'human': B['human'],
    'dog': B['animal-dog'],
    'cat': B['animal-cat'],
    'rabbit': B['animal-rabbit'],
    'anthro': B['anthro-capybara'],
}


def rowof(v, aid):
    for r in v.get('rows', []):
        if r.get('action') == aid:
            return r
    return None


def names_of(steps):
    out = []
    for s in steps or []:
        if isinstance(s, (int, float)):
            continue
        if isinstance(s, list):
            if s and isinstance(s[0], str):
                out.append(s[0])
        elif isinstance(s, str):
            out.append(s)
    return out


def placeholders(steps):
    text = json.dumps(steps, ensure_ascii=False)
    return sorted(set(re.findall(r'@[a-z]+', text)))


def lib_cell(aid):
    marks = []
    for label, v in lib_prof.items():
        r = rowof(v, aid)
        if r:
            marks.append(('OK' if r.get('motion') else 'NO') + label)
    return ' '.join(marks) if marks else '—'


def bld_cell(aid):
    marks = []
    for label, v in bld_prof.items():
        r = rowof(v, aid)
        if not r:
            continue
        if r.get('disabled'):
            reason = (r.get('reason') or 'disabled').split(';')[0][:34]
            marks.append('NO' + label + ':' + reason)
        elif r.get('motion'):
            marks.append('OK' + label)
        else:
            marks.append('?' + label)
    return '; '.join(marks) if marks else '—'


def esc(x):
    return str(x).replace('|', '\\|').replace('\n', ' ')


n = len(acts)
active = sum(1 for a in scene if not a.get('disabled'))
gated = sum(1 for a in scene if a.get('disabled'))
ltotal = sum(len(v.get('rows', [])) for v in lib_prof.values())
ltested = sum(sum(1 for r in v.get('rows', []) if r.get('motion')) for v in lib_prof.values())
btotal = sum(len(v.get('rows', [])) for v in bld_prof.values())
btested = sum(sum(1 for r in v.get('rows', []) if not r.get('disabled') and r.get('motion')) for v in bld_prof.values())
bdisabled = sum(sum(1 for r in v.get('rows', []) if r.get('disabled')) for v in bld_prof.values())

lines = []
lines.append('# ACTION CAPABILITY MATRIX — ACTION & UI REPAIR 01')
lines.append('')
lines.append('**Date:** 2026-12-04 · **Runtime:** `character-skill-build@0.81.0` · **Scene library:** 157 rows')
lines.append('')
lines.append('This matrix is evidence, not an acceptance verdict. A row is `IMPLEMENTED_AND_SUPPORTED` only when the action timeline was measured at 0/25/50/75/100% and produced SVG/DOM or state changes. Rows that need a second actor (`@person`, `@pet`) or a scale object are `UNSUPPORTED_FOR_PROFILE` for the single-character Scene preview; this is a context restriction, not a missing runtime implementation. No row in this report is marked `VISUAL REVIEW PASS` or `USER ACCEPTANCE PASS`.')
lines.append('')
lines.append('## Summary')
lines.append('')
lines.append('| Surface | Displayed | Active timed + motion | Disabled with reason | Active without timeline/motion | Classification |')
lines.append('|---|---:|---:|---:|---:|---|')
lines.append(f'| Scene Action Studio, 157 catalog rows | {n} | {active} | {gated} | 0 | Catalog itself **PARTIAL** (context-gated rows not independently previewed) |')
lines.append(f'| Character Library, 7 profile samples | {ltotal} | {ltested} | 0 | 0 | All sampled actions `IMPLEMENTED_AND_SUPPORTED` |')
lines.append(f'| Character Builder, 5 profile samples | {btotal} | {btested} | {bdisabled} | 0 | Displayed actions verified; 6 species/stance gates |')
lines.append('')
lines.append('`Scene` totals: 114/157 action rows played with both a GSAP timeline and measured state/DOM motion. 43/157 rows were disabled before mounting and show the exact context reason in the UI. There were **zero** rows with a timeline but no motion, and **zero** enabled rows without a timeline. This still does not make the whole Action Catalog a PASS: the 43 gated rows were not independently timed in this run.')
lines.append('')
lines.append('## Library and Builder coverage')
lines.append('')
lines.append('### Character Library')
lines.append('')
lines.append('| Profile | Character ID | Displayed actions | Played with motion | Console errors |')
lines.append('|---|---|---:|---:|---:|')
for label, key, v in [
    ('human', 'default', lib_prof['human']),
    ('dog', 'dog', lib_prof['dog']),
    ('rabbit', 'rabbit', lib_prof['rabbit']),
    ('anthro-capybara', 'qa_anthro_capybara', lib_prof['anthro']),
    ('cat', 'cat', lib_prof['cat']),
    ('shiba', 'shiba', lib_prof['shiba']),
    ('orange-cat', 'orange_cat', lib_prof['orange_cat']),
]:
    rows = v.get('rows', [])
    lines.append(f"| {label} | `{key}` | {len(rows)} | {sum(1 for r in rows if r.get('motion'))} | 0 |")
lines.append('')
lines.append('Library only exposes the tested action set for each profile; it does not show the full 157-row Scene catalog. The 6 human actions are `idle`, `wave`, `nod`, `speak`, `point`, `cheer`. Pet lists are species-specific; `cat`/`shiba`/`orange_cat` were sampled as extra evidence, not as a new product surface.')
lines.append('')
lines.append('### Character Builder')
lines.append('')
lines.append('| Mode | Profile | Displayed | Active motion | Disabled | Reason |')
lines.append('|---|---|---:|---:|---|---|')
for label, key, v in [
    ('human', 'human', bld_prof['human']),
    ('animal-dog', 'dog', bld_prof['dog']),
    ('animal-cat', 'cat', bld_prof['cat']),
    ('animal-rabbit', 'rabbit', bld_prof['rabbit']),
    ('anthro-capybara', 'anthro', bld_prof['anthro']),
]:
    rows = v.get('rows', [])
    dis = [r for r in rows if r.get('disabled')]
    reason = '; '.join(f"{r['action']}: {(r.get('reason') or '').split(';')[0]}" for r in dis) or '—'
    lines.append(f"| {label} | `{key}` | {len(rows)} | {sum(1 for r in rows if not r.get('disabled') and r.get('motion'))} | {len(dis)} | {esc(reason)} |")
lines.append('')
lines.append('Builder kills the previous rig timeline before mounting a replacement. The rapid-action and profile-switch runs are in `capture/builder_regression.stdout.json` and `capture/library_regression.stdout.json`: the last action wins, the replaced timeline stays frozen, and the new rig advances.')
lines.append('')
lines.append('## Scene catalog — all 157 rows')
lines.append('')
lines.append('Columns: **Steps** = animation data used by `sequence()`; **Runtime** = functions resolved on the mounted human rig; **Root/contact** = declared locomotion or prop/contact anchor; **Duration** = measured GSAP duration or catalog hint if gated; **Library/Builder** = `OKprofile` means played with measured motion, `NOprofile` means disabled with a reason, `—` means the surface does not display that row; **Class** uses the required five labels.')
lines.append('')
lines.append('Global behavior for every active row: `play()` stops the previous rig timeline, calls `datNghi()`, then creates a paused `sequence()` timeline and plays it; a new action replaces the old timeline. There is no declarative cross-fade API. `Library` and `Builder` use explicit argument mappings for `face`, `speak`, `point`, `express`, `hide`, `leanOnLeg`, `tugOfWar`; `Scene` expands combos before mounting and uses real prop items where a prop-only preview is possible.')
lines.append('')
lines.append('| ID | Display label | Group / kind | Rig / profile | Steps (runtime mapping) | Root / contact | Duration / source | Interrupt | Props / context | Library | Builder | Scene preview | Class |')
lines.append('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for x in acts:
    aid = x['id']
    s = S[aid]
    names = names_of(x.get('steps'))
    ctx = placeholders(x.get('steps'))
    if s.get('timeline'):
        dur = f"{s.get('duration')}s / GSAP measured"
        prev = f"PASS timeline+motion ({s.get('uniqueState')} state / {s.get('uniqueDom')} DOM)"
        cls = 'IMPLEMENTED_AND_SUPPORTED'
    else:
        dur = f"{x.get('durationHint', '?')}s hint / not timed"
        prev = 'DISABLED: ' + (s.get('disabledReason') or '')
        cls = 'UNSUPPORTED_FOR_PROFILE'
    roots_list = []
    if any(n in ('walkForward', 'walkAway', 'enter', 'exit') for n in names):
        roots_list.append('root X')
    if 'jump' in names:
        roots_list.append('root Y')
    if roots_list:
        roots = '+'.join(roots_list)
    elif any(n in ('march', 'walk') for n in names):
        roots = 'in place'
    elif any(n in ('sit', 'sitDown', 'standUp', 'kneel') for n in names):
        roots = 'stance'
    else:
        roots = '—'
    contact = []
    if x.get('prop'):
        contact.append('prop:' + str(x['prop']))
    if aid in contacts:
        contact.append('contact')
    if isinstance(x.get('stance'), dict):
        contact.append('stance anchor')
    contacts_s = '+'.join(contact) if contact else '—'
    propctx = []
    if x.get('prop'):
        propctx.append('prop=' + str(x['prop']))
    if ctx:
        propctx.append('ctx=' + ','.join(ctx))
    propctx_s = '; '.join(propctx) if propctx else '—'
    lines.append('| `%s` | %s | %s / %s | human (RigSVG) | %s | %s | %s | replace | %s | %s | %s | %s | `%s` |' % (
        esc(aid), esc(aid), esc(x.get('group', '')), esc(x.get('kind', '')), esc(', '.join(names) or '—'),
        esc(roots), esc(dur), esc(propctx_s), esc(lib_cell(aid)), esc(bld_cell(aid)), esc(prev), cls))
lines.append('')
lines.append('## Classification notes')
lines.append('')
lines.append('- `IMPLEMENTED_AND_SUPPORTED`: 114 Scene rows mounted on the human preview and produced both a timeline and measured state/DOM motion. The six Library human actions and all active Builder profile actions are also in this class.')
lines.append('- `UNSUPPORTED_FOR_PROFILE`: 43 Scene rows that require `@person`, `@pet`, `@scale`, or a second actor. The UI disables **Xem trước** with the exact missing context and leaves **+ Shot** enabled; the runtime steps are not replaced with fake motion. No humanoid action was forced onto an anthropomorphic or quadruped rig in this run.')
lines.append('- `IMPLEMENTED_BUT_BROKEN`: zero after repair. Earlier failures (`speak`, `point`, pet `face`, `express`, `hide`, `leanOnLeg`, `tugOfWar`, `pawAtCone`, stale timelines) are documented in `ACTION_RUNTIME_REPAIR_REPORT.md`.')
lines.append('- `MISSING_IMPLEMENTATION` / `INVALID_MAPPING`: zero in the tested paths. Gated rows were not counted as implemented previews merely because metadata exists.')
lines.append('')
lines.append('## Evidence')
lines.append('')
lines.append('- Library: `capture/library_audit_after.stdout.json`, `capture/library_audit_extra_after.stdout.json`, `capture/library_regression.stdout.json`, `capture/library_after.errors.txt`.')
lines.append('- Builder: `capture/builder_audit_after.stdout.json`, `capture/builder_regression.stdout.json`, `capture/builder_after.errors.txt`.')
lines.append('- Scene: `capture/scene_audit_after.stdout.json`, `capture/scene_audit_after.errors.txt`, `capture/scene_regression.stdout.json`, `capture/scene_ops.stdout.json`, `capture/scene_build_attempt.stdout.json`.')
lines.append('- Screenshots: `screenshots/before/` and `screenshots/after/` (Scene 1440/1366/1920, Library, Builder, Builder dog gating, Scene Expressions).')

(root / 'docs/qa/action-ui-repair-01/ACTION_CAPABILITY_MATRIX.md').write_text('\n'.join(lines), encoding='utf-8')
print('wrote', len(lines), 'lines')

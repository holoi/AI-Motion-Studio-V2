"""C2-B2D.1 final import-time Path.home isolation tests (ASCII-only runner)."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
OUT = HERE / "TEST_LOGS" / "path_home_import_tests.json"
results = []


def run(name, code, env_extra=None):
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for k in ("AMS_PATH_MODE", "AMS_QA_ROOT", "AMS_QA_RUN_ID"):
        env.pop(k, None)
    if env_extra:
        env.update(env_extra)
    r = subprocess.run(
        [sys.executable, "-c", code], cwd=str(ROOT),
        capture_output=True, text=True, env=env, timeout=120,
    )
    results.append({
        "name": name, "rc": r.returncode,
        "stdout": r.stdout[-4000:], "stderr": r.stderr[-4000:],
    })
    print(name, r.returncode)


QA = r'''
import os, sys, json, pathlib
from pathlib import Path
root=Path.cwd()
calls=[]
real=pathlib.Path.home
def fake():
    calls.append('HOME_CALLED')
    return Path(os.environ['TMP_HOME'])
pathlib.Path.home = staticmethod(fake)
try:
    os.environ['AMS_PATH_MODE']='qa'
    os.environ['AMS_QA_ROOT']=os.environ['TMP_QA']
    os.environ['AMS_QA_RUN_ID']='run1'
    sys.path.insert(0,str(root/'modules'/'voice'/'backend'))
    sys.path.insert(0,str(root/'tools'))
    import types
    for mod in ['faster_whisper']:
        if mod not in sys.modules: sys.modules[mod]=types.ModuleType(mod)
    import main
    import asyncio
    async def fake_sizes(repo, files):
        calls.append('HF_SIZES')
        return {f:1 for f in files}
    main._get_file_sizes = fake_sizes
    cat = asyncio.run(main._build_catalog())
    defs = main._resource_defs()
    vieneu = [d for d in defs if d['id']=='vieneu'][0]['local_dir']
    print('RESULT='+json.dumps({
        'home_calls':len([c for c in calls if c=='HOME_CALLED']),
        'sizes_calls':len([c for c in calls if c=='HF_SIZES']),
        'mode':main.VOICE_PATHS.get('mode'),
        'vieneu_local_dir':vieneu,
        'vieneu_uses_user_home':('.cache' in vieneu.replace('\\','/').lower()),
        'catalog_count':len(cat),
        'ok':True,
    }, ensure_ascii=True))
except Exception as e:
    print('RESULT='+json.dumps({'ok':False,'error':str(e),'home_calls':len([c for c in calls if c=='HOME_CALLED'])}, ensure_ascii=True))
finally:
    pathlib.Path.home = staticmethod(real)
'''

with tempfile.TemporaryDirectory() as td:
    qa = Path(td) / "qa"
    qa.mkdir()
    home = Path(td) / "home"
    home.mkdir()
    run("qa_import_no_path_home", QA, {"TMP_QA": str(qa), "TMP_HOME": str(home)})

DEV = r'''
import os, sys, json
from pathlib import Path
root=Path.cwd()
for k in ('AMS_PATH_MODE','AMS_QA_ROOT','AMS_QA_RUN_ID'): os.environ.pop(k,None)
sys.path.insert(0,str(root/'modules'/'voice'/'backend'))
sys.path.insert(0,str(root/'tools'))
import types
for mod in ['faster_whisper']:
    if mod not in sys.modules: sys.modules[mod]=types.ModuleType(mod)
import main
defs=main._resource_defs()
v=[d for d in defs if d['id']=='vieneu'][0]
labels=[d['label'] for d in defs]
print('RESULT='+json.dumps({
    'ok':True,
    'n_defs':len(defs),
    'vieneu_local_dir':v['local_dir'],
    'vieneu_has_dot_cache':('.cache' in v['local_dir'].replace('\\','/').lower()),
    'labels':labels,
    'vieneu_rdef_local':str(main._get_rdef_local_dir('vieneu')),
    'piper_rdef_local':str(main._get_rdef_local_dir('piper')),
    'f5_rdef_local':str(main._get_rdef_local_dir('f5_voices')),
}, ensure_ascii=True))
'''
run("dev_resource_defs_resolve", DEV)

OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print("WROTE", OUT)

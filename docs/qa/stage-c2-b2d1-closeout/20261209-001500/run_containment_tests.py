"""C2-B2D.1 canonical QA containment tests (ASCII-only runner)."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
OUT = HERE / "TEST_LOGS" / "canonical_containment_tests.json"
results = []


def run(name, code, env_extra=None):
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for k in ("AMS_PATH_MODE", "AMS_QA_ROOT", "AMS_QA_RUN_ID",
              "AMS_QA_ALLOW_WORKER_START", "V2_VOICE_PORT"):
        env.pop(k, None)
    if env_extra:
        env.update(env_extra)
    r = subprocess.run(
        [sys.executable, "-c", code], cwd=str(ROOT),
        capture_output=True, text=True, env=env, timeout=60,
    )
    results.append({
        "name": name, "rc": r.returncode,
        "stdout": r.stdout[-3000:], "stderr": r.stderr[-2000:],
    })
    print(name, r.returncode)


BASE = r'''
import os, sys, json
from pathlib import Path
root=Path.cwd()
sys.path.insert(0,str(root/'tools'))
import m5_voice_service as svc
try:
    paths=svc._paths_or_raise()
    ok, reason = svc._qa_start_allowed(paths, int(os.environ.get('V2_VOICE_PORT','18131')))
    print('RESULT='+json.dumps({'ok':ok,'reason':reason,'mode':paths.get('mode')}))
except Exception as e:
    print('RESULT='+json.dumps({'ok':False,'error':str(e),'type':type(e).__name__}))
'''

with tempfile.TemporaryDirectory() as td:
    qa = Path(td) / "qa"
    qa.mkdir()
    env = {
        "AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa),
        "AMS_QA_RUN_ID": "run1", "AMS_QA_ALLOW_WORKER_START": "1",
        "V2_VOICE_PORT": "18131",
    }
    run("valid_qa_containment", BASE, env)

with tempfile.TemporaryDirectory() as td:
    basep = Path(td)
    qa = basep / "qa"
    qa.mkdir()
    code = r'''
import os, json, sys
from pathlib import Path
root=Path.cwd(); sys.path.insert(0,str(root/'tools'))
import m5_voice_service as svc
parent=r'%P%'
child=r'%C%'
print('RESULT='+json.dumps({'contained':svc._is_contained(child,parent)}))
'''.replace("%P%", str(qa / "run1")).replace(
        "%C%", str(basep / "qa1" / "run1" / "x")
    )
    run("sibling_prefix_blocked", code, {})

with tempfile.TemporaryDirectory() as td:
    qa = Path(td) / "qa"
    qa.mkdir()
    env = {
        "AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa),
        "AMS_QA_RUN_ID": "../evil", "AMS_QA_ALLOW_WORKER_START": "1",
        "V2_VOICE_PORT": "18131",
    }
    run("traversal_run_id_rejected", BASE, env)

with tempfile.TemporaryDirectory() as td:
    qa = Path(td) / "qa"
    qa.mkdir()
    env = {
        "AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa),
        "AMS_QA_RUN_ID": "run1", "AMS_QA_ALLOW_WORKER_START": "0",
        "V2_VOICE_PORT": "18131",
    }
    run("missing_allow_flag_blocked", BASE, env)

with tempfile.TemporaryDirectory() as td:
    qa = Path(td) / "qa"
    qa.mkdir()
    env = {
        "AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa),
        "AMS_QA_RUN_ID": "run1", "AMS_QA_ALLOW_WORKER_START": "1",
        "V2_VOICE_PORT": "8130",
    }
    run("default_port_blocked", BASE, env)

env = {
    "AMS_PATH_MODE": "qa", "AMS_QA_ROOT": r"C:\nope\does-not-exist",
    "AMS_QA_RUN_ID": "run1", "AMS_QA_ALLOW_WORKER_START": "1",
    "V2_VOICE_PORT": "18131",
}
run("invalid_root_rejected", BASE, env)

code = r'''
import json, sys
from pathlib import Path
root=Path.cwd(); sys.path.insert(0,str(root/'tools'))
import m5_voice_service as svc
print('RESULT='+json.dumps({
    'external_contained': svc._is_contained(r'C:\QA\run1_evil\custom', r'C:\QA\run1'),
    'traversal_contained': svc._is_contained(r'C:\QA\run1\..\run2', r'C:\QA\run1'),
}))
'''
run("absolute_external_and_traversal_commonpath", code, {})

code = r'''
import json, sys
from pathlib import Path
root=Path.cwd(); sys.path.insert(0,str(root/'tools'))
import m5_voice_service as svc
print('RESULT='+json.dumps({
    'cross_drive_contained': svc._is_contained(r'D:\QA\run1\x', r'C:\QA\run1'),
    'same_drive_sibling_contained': svc._is_contained(r'C:\QA\run1_evil\x', r'C:\QA\run1'),
}))
'''
run("cross_drive_rejected", code, {})

# Direct production-path tests: monkeypatch the backend config probe output so
# _qa_start_allowed's own canonical containment check is exercised.
PROD = r'''
import json, os, sys, tempfile
from pathlib import Path
root=Path.cwd(); sys.path.insert(0,str(root/'tools'))
import m5_voice_service as svc
qa=Path(os.environ['TMP_QA'])
os.environ.update({'AMS_PATH_MODE':'qa','AMS_QA_ROOT':str(qa),
                   'AMS_QA_RUN_ID':'run1','AMS_QA_ALLOW_WORKER_START':'1',
                   'V2_VOICE_PORT':'18131'})
paths=svc._paths_or_raise()
qa_run=os.path.realpath(os.path.join(str(qa),'run1'))
keys=['custom_dict_dir','output_dir','cache_dir','hf_cache_dir','logs_dir','trash_dir','settings_file']
valid={k:os.path.join(qa_run,'x',k) for k in keys}
class Fake:
    returncode=0; stderr=''
    def __init__(self,paths): self.stdout=json.dumps({'mode':'qa','paths':paths})+'\n'
orig=svc.subprocess.run
out={}
try:
    for name, mutate in [
        ('production_valid_contained', {}),
        ('production_sibling_prefix_rejected', {'cache_dir': qa_run+'_evil'}),
        ('production_external_absolute_rejected', {'cache_dir': r'C:\External\run1'}),
        ('production_cross_drive_rejected', {'cache_dir': r'D:\QA\run1'}),
    ]:
        p=dict(valid); p.update(mutate)
        svc.subprocess.run=lambda *a, **k: Fake(p)
        ok,reason=svc._qa_start_allowed(paths, 18131)
        out[name]={'ok':ok,'reason':reason}
finally:
    svc.subprocess.run=orig
print('RESULT='+json.dumps(out))
'''

with tempfile.TemporaryDirectory() as td:
    qa = Path(td) / "qa"
    qa.mkdir()
    run("production_containment_matrix", PROD, {"TMP_QA": str(qa)})

OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print("WROTE", OUT)

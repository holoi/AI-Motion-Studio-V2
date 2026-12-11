import hashlib, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BACKEND = REPO / "modules" / "voice" / "backend"
TOOLS = REPO / "tools"


def _run(code, env_extra=None, timeout=60):
    env = os.environ.copy()
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    env.pop('AMS_PATH_MODE', None); env.pop('AMS_QA_ROOT', None); env.pop('AMS_QA_RUN_ID', None)
    if env_extra: env.update(env_extra)
    return subprocess.run([sys.executable, '-c', code], cwd=str(REPO), capture_output=True, text=True, env=env, timeout=timeout)


class C2B2CConsolidatedTests(unittest.TestCase):
    def test_import_config_no_side_effect_in_qa(self):
        with tempfile.TemporaryDirectory() as td:
            qa = Path(td) / 'qa'; qa.mkdir()
            code = r"""
import os, json, sys
from pathlib import Path
sys.path.insert(0, r'{backend}')
sys.path.insert(0, r'{tools}')
import config
qr = Path(os.environ['AMS_QA_ROOT']) / os.environ['AMS_QA_RUN_ID']
checks = {
 'custom_dict': (qr/'modules'/'voice'/'data'/'custom_dict').exists(),
 'output': (qr/'modules'/'voice'/'data'/'audio').exists(),
 'cache': (qr/'modules'/'voice'/'data'/'cache').exists(),
 'hf': (qr/'modules'/'voice'/'data'/'huggingface').exists(),
 'trash': (qr/'modules'/'voice'/'data'/'trash').exists(),
 'logs': (qr/'modules'/'voice'/'logs').exists(),
 'settings': (qr/'modules'/'voice'/'data'/'settings.json').exists(),
}
print(json.dumps(checks))
""".replace('{backend}', str(BACKEND)).replace('{tools}', str(TOOLS))
            r = _run(code, {'AMS_PATH_MODE':'qa','AMS_QA_ROOT':str(qa),'AMS_QA_RUN_ID':'run1'})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            checks = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertTrue(all(v is False for v in checks.values()), checks)

    def test_ensure_runtime_paths_creates_only_inside_qa(self):
        with tempfile.TemporaryDirectory() as td:
            qa = Path(td) / 'qa'; qa.mkdir()
            code = r"""
import os, json, sys
from pathlib import Path
sys.path.insert(0, r'{backend}')
sys.path.insert(0, r'{tools}')
import config
config.ensure_runtime_paths()
qr = Path(os.environ['AMS_QA_ROOT']) / os.environ['AMS_QA_RUN_ID']
checks = {
 'custom_dict': (qr/'modules'/'voice'/'data'/'custom_dict').exists(),
 'output': (qr/'modules'/'voice'/'data'/'audio').exists(),
 'cache': (qr/'modules'/'voice'/'data'/'cache').exists(),
 'hf': (qr/'modules'/'voice'/'data'/'huggingface').exists(),
 'trash': (qr/'modules'/'voice'/'data'/'trash').exists(),
 'logs': (qr/'modules'/'voice'/'logs').exists(),
 'settings_parent': (qr/'modules'/'voice'/'data').exists(),
}
print(json.dumps(checks))
""".replace('{backend}', str(BACKEND)).replace('{tools}', str(TOOLS))
            r = _run(code, {'AMS_PATH_MODE':'qa','AMS_QA_ROOT':str(qa),'AMS_QA_RUN_ID':'run1'})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            checks = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertTrue(all(v is True for v in checks.values()), checks)

    def test_invalid_qa_config_fails_closed(self):
        code = r"""
import os, json, sys
from pathlib import Path
sys.path.insert(0, r'{backend}')
sys.path.insert(0, r'{tools}')
try:
    import config
    print(json.dumps({'raised':False}))
except Exception as e:
    print(json.dumps({'raised':True,'type':type(e).__name__}))
""".replace('{backend}', str(BACKEND)).replace('{tools}', str(TOOLS))
        r = _run(code, {'AMS_PATH_MODE':'qa'})  # missing root/run
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        obj = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertTrue(obj['raised'])

    def test_registry_qa_routing_no_prod_touch(self):
        with tempfile.TemporaryDirectory() as td:
            qa = Path(td) / 'qa'; qa.mkdir()
            code = r"""
import os, json, sys, hashlib
from pathlib import Path
root=Path.cwd()
prod = root/'modules'/'voice'/'registry'/'voices.json'
prod_before = hashlib.sha256(prod.read_bytes()).hexdigest() if prod.exists() else None
sys.path.insert(0, r'{tools}')
for m in list(sys.modules):
    if m=='m5_voice_registry': del sys.modules[m]
import m5_voice_registry as vr
qr = Path(os.environ['AMS_QA_ROOT']) / os.environ['AMS_QA_RUN_ID']
reg = Path(vr.REGISTRY_FILE)
in_qa = str(reg.resolve()).startswith(str(qr.resolve()))
vr._atomic(str(reg), {'schema':'m5-voice-registry/1','voices':[]})
prod_after = hashlib.sha256(prod.read_bytes()).hexdigest() if prod.exists() else None
print(json.dumps({'in_qa':in_qa,'qa_exists':reg.exists(),'prod_unchanged':prod_before==prod_after}))
""".replace('{tools}', str(TOOLS))
            r = _run(code, {'AMS_PATH_MODE':'qa','AMS_QA_ROOT':str(qa),'AMS_QA_RUN_ID':'run1'})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            obj = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertTrue(obj['in_qa'])
            self.assertTrue(obj['qa_exists'])
            self.assertTrue(obj['prod_unchanged'])

    def test_no_hardcoded_dict_mkdir_in_main(self):
        s = (REPO / 'modules/voice/backend/main.py').read_text(encoding='utf-8')
        self.assertNotIn("CUSTOM_DICT_DIR.mkdir(parents=True, exist_ok=True)", s)
        self.assertIn("ensure_runtime_paths()", s)
        self.assertIn("ensure_runtime_paths", (REPO/'modules/voice/backend/main.py').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()

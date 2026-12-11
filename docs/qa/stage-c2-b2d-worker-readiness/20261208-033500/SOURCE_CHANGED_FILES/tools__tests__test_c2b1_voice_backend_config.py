import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = REPO_ROOT / "tools"

# NOTE: do not import modules/voice/backend/config.py at module import time in this
# test process, because config.py applies dev side effects on import by design.
# All config import/side-effect assertions run in isolated subprocesses.


def snapshot_tree(root: Path):
    if not root.exists():
        return {"exists": False, "isDir": False, "entries": []}
    if root.is_file():
        b = root.read_bytes()
        return {"exists": True, "isDir": False, "size": len(b), "sha256": __import__("hashlib").sha256(b).hexdigest()}
    entries = []
    for p in sorted(root.rglob("*")):
        try:
            st = p.stat()
            entries.append({
                "path": p.relative_to(root).as_posix(),
                "isDir": p.is_dir(),
                "size": (None if p.is_dir() else st.st_size),
                "mtimeNs": st.st_mtime_ns,
            })
        except OSError as e:
            entries.append({"path": p.relative_to(root).as_posix(), "error": str(e)})
    return {"exists": True, "isDir": True, "entries": entries}


def _run_config_probe(env_overrides, code_body, cwd=None):
    """Run python snippet in subprocess with controlled env; backend on sys.path."""
    env = os.environ.copy()
    for k in ("AMS_PATH_MODE", "AMS_QA_ROOT", "AMS_QA_RUN_ID"):
        env.pop(k, None)
    env.update(env_overrides)
    code = r"""
import json, os, sys, traceback
from pathlib import Path
repo = Path(sys.argv[1])
backend = repo / 'modules' / 'voice' / 'backend'
sys.path.insert(0, str(backend))
sys.path.insert(0, str(repo / 'tools'))
""" + code_body
    proc = subprocess.run([sys.executable, "-c", code, str(REPO_ROOT)], capture_output=True, text=True, env=env, cwd=str(cwd or REPO_ROOT), timeout=30)
    return proc


def _run_import_probe(env_overrides, cwd=None):
    body = r"""
try:
    import config
    out = {
        'ok': True,
        'mode': getattr(config, 'VOICE_MODE', None),
        'data_dir': str(config.DATA_DIR),
        'output_dir': str(config.OUTPUT_DIR),
        'custom_dict_dir': str(config.CUSTOM_DICT_DIR),
        'settings_file': str(config.SETTINGS_FILE),
        'cache_dir': str(config._VOICE_PATHS.get('cache_dir')),
        'hf_cache_dir': str(config._VOICE_PATHS.get('hf_cache_dir')),
        'logs_dir': str(config._VOICE_PATHS.get('logs_dir')),
        'trash_dir': str(config._VOICE_PATHS.get('trash_dir')),
        'resource_dir': str(config.RESOURCE_DIR),
        'hf_home': os.environ.get('HF_HOME'),
        'hf_hub_cache': os.environ.get('HUGGINGFACE_HUB_CACHE'),
    }
except Exception as e:
    out = {'ok': False, 'error': str(e), 'type': type(e).__name__}
print(json.dumps(out, ensure_ascii=False))
"""
    return _run_config_probe(env_overrides, body, cwd=cwd)


def _run_resolve_probe(env_overrides, cwd=None):
    # Import config in a QA env so import-time side effects (if any) land in QA temp root,
    # then call resolve_voice_backend_paths() for the requested env and also prove resolve() itself makes no mkdir calls.
    body = r"""
import os, json, sys, traceback
from pathlib import Path
try:
    import config
    real_makedirs = os.makedirs
    real_mkdir = Path.mkdir
    side_effect_calls = []
    def fake_makedirs(*a, **k):
        side_effect_calls.append(('makedirs', str(a[0])))
        return real_makedirs(*a, **k)
    def fake_mkdir(self, *a, **k):
        side_effect_calls.append(('mkdir', str(self)))
        return real_mkdir(self, *a, **k)
    os.makedirs = fake_makedirs
    Path.mkdir = fake_mkdir
    paths = config.resolve_voice_backend_paths(env=dict(os.environ), project_root=repo)
    out = {'ok': True, 'paths': paths, 'side_effect_calls': side_effect_calls}
except Exception as e:
    out = {'ok': False, 'error': str(e), 'type': type(e).__name__, 'trace': traceback.format_exc(limit=3)}
print(json.dumps(out, ensure_ascii=False))
"""
    # The caller passes the env to resolve; but import happens under same env.
    # For pure resolve tests we pass QA env in env_overrides so import is safe.
    return _run_config_probe(env_overrides, body, cwd=cwd)


def _parse_last_json(stdout):
    lines = [l for l in stdout.strip().splitlines() if l.strip()]
    return json.loads(lines[-1])


class C2B1VoiceBackendConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repo_root = REPO_ROOT
        cls.prod_data = cls.repo_root / "modules" / "voice" / "data"

    def setUp(self):
        self.prod_before = snapshot_tree(self.prod_data)
        for k in ("AMS_PATH_MODE", "AMS_QA_ROOT", "AMS_QA_RUN_ID"):
            os.environ.pop(k, None)

    def tearDown(self):
        for k in ("AMS_PATH_MODE", "AMS_QA_ROOT", "AMS_QA_RUN_ID"):
            os.environ.pop(k, None)
        self.assertEqual(self.prod_before, snapshot_tree(self.prod_data), "production modules/voice/data changed")

    def test_T01_development_compatibility_pure(self):
        # Import config under a QA temp env to avoid dev import side effects on production.
        # Then call resolve_voice_backend_paths with dev env to verify default compatibility.
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            env = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_import_guard"}
            proc = _run_config_probe(env, r"""
try:
    import config
    paths = config.resolve_voice_backend_paths(env={}, project_root=repo)
    out = {'ok': True, 'paths': paths}
except Exception as e:
    out = {'ok': False, 'error': str(e), 'type': type(e).__name__}
print(json.dumps(out, ensure_ascii=False))
""")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        out = _parse_last_json(proc.stdout)
        self.assertTrue(out['ok'], out)
        p = out['paths']
        self.assertEqual(p["mode"], "development")
        self.assertEqual(Path(p["data_dir"]), (self.repo_root / "modules/voice/data").resolve())
        self.assertEqual(Path(p["output_dir"]), (self.repo_root / "modules/voice/data/audio").resolve())
        self.assertEqual(Path(p["custom_dict_dir"]), (self.repo_root / "modules/voice/data/custom_dict").resolve())
        self.assertEqual(Path(p["settings_file"]), (self.repo_root / "modules/voice/data/settings.json").resolve())
        self.assertEqual(Path(p["cache_dir"]), (self.repo_root / "modules/voice/data/cache").resolve())
        self.assertEqual(Path(p["hf_cache_dir"]), (self.repo_root / "modules/voice/data/huggingface").resolve())
        self.assertEqual(Path(p["logs_dir"]), (self.repo_root / "modules/voice/logs").resolve())
        self.assertEqual(Path(p["resource_dir"]), (self.repo_root / "modules/voice/models").resolve())
        self.assertIsNone(p["qa_root"])

    def test_T02_qa_path_resolution_no_side_effect(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            env = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_c2b1_001"}
            # Probe: import config (may do QA-contained side effects by design), then wrap resolve() and assert no mkdir/makedirs during resolve.
            proc = _run_resolve_probe(env)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            out = _parse_last_json(proc.stdout)
            self.assertTrue(out['ok'], out)
            p = out['paths']
            self.assertEqual(p["mode"], "qa")
            qa_run = (qa_root / "run_c2b1_001").resolve()
            for key in ("data_dir", "output_dir", "custom_dict_dir", "settings_file", "cache_dir", "hf_cache_dir", "logs_dir", "trash_dir"):
                self.assertTrue(Path(p[key]).resolve().is_relative_to(qa_run), key)
            self.assertTrue(Path(p["resource_dir"]).resolve().is_relative_to(self.repo_root.resolve()))
            # resolve() itself must not create dirs
            self.assertEqual(out.get('side_effect_calls'), [])

    def test_T03_qa_missing_env_fail_closed(self):
        bads = [
            {"AMS_PATH_MODE": "qa"},
            {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": "C:/tmp"},
            {"AMS_PATH_MODE": "qa", "AMS_QA_RUN_ID": "r1"},
            {"AMS_QA_ROOT": str(Path(tempfile.gettempdir())), "AMS_QA_RUN_ID": "r1"},  # partial without mode
            {"AMS_PATH_MODE": "development", "AMS_QA_ROOT": str(Path(tempfile.gettempdir())), "AMS_QA_RUN_ID": "r1"},
        ]
        for env in bads:
            with self.subTest(env=env):
                proc = _run_resolve_probe(env)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                out = _parse_last_json(proc.stdout)
                self.assertFalse(out['ok'])
                self.assertIn('VoiceBackendPathError', out['type'])

    def test_T04_invalid_qa_root_or_run_id_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            bads = [
                {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": "relative/path", "AMS_QA_RUN_ID": "r1"},
                {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(self.repo_root), "AMS_QA_RUN_ID": "r1"},
                {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root / "missing"), "AMS_QA_RUN_ID": "r1"},
                {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "../bad"},
                {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": ".."},
                {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "a/b"},
                {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "C:bad"},
                {"AMS_PATH_MODE": "wat", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "r1"},
            ]
            for env in bads:
                with self.subTest(env=env):
                    proc = _run_resolve_probe(env)
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    out = _parse_last_json(proc.stdout)
                    self.assertFalse(out['ok'])
                    self.assertIn('VoiceBackendPathError', out['type'])

    def test_T05_qa_import_no_side_effect_then_explicit_init_only_in_qa_root(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            outside = Path(td) / "outside"
            outside.mkdir()
            env = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_c2b1_imp"}
            proc = _run_config_probe(env, r"""
try:
    import config
    out = {
        'ok': True,
        'mode': getattr(config, 'VOICE_MODE', None),
        'data_dir': str(config.DATA_DIR),
        'output_dir': str(config.OUTPUT_DIR),
        'custom_dict_dir': str(config.CUSTOM_DICT_DIR),
        'settings_file': str(config.SETTINGS_FILE),
        'cache_dir': str(config._VOICE_PATHS.get('cache_dir')),
        'hf_cache_dir': str(config._VOICE_PATHS.get('hf_cache_dir')),
        'logs_dir': str(config._VOICE_PATHS.get('logs_dir')),
        'trash_dir': str(config._VOICE_PATHS.get('trash_dir')),
        'resource_dir': str(config.RESOURCE_DIR),
        'hf_home': os.environ.get('HF_HOME'),
        'hf_hub_cache': os.environ.get('HUGGINGFACE_HUB_CACHE'),
    }
    qr = Path(os.environ['AMS_QA_ROOT']) / os.environ['AMS_QA_RUN_ID']
    out['before'] = {
        'custom_dict': (qr / 'modules/voice/data/custom_dict').exists(),
        'output': (qr / 'modules/voice/data/audio').exists(),
        'cache': (qr / 'modules/voice/data/cache').exists(),
        'hf': (qr / 'modules/voice/data/huggingface/hub').exists(),
        'logs': (qr / 'modules/voice/logs').exists(),
        'trash': (qr / 'modules/voice/data/trash').exists(),
        'settings': (qr / 'modules/voice/data/settings.json').exists(),
    }
    config.ensure_runtime_paths()
    out['after'] = {
        'custom_dict': (qr / 'modules/voice/data/custom_dict').exists(),
        'output': (qr / 'modules/voice/data/audio').exists(),
        'cache': (qr / 'modules/voice/data/cache').exists(),
        'hf': (qr / 'modules/voice/data/huggingface/hub').exists(),
        'logs': (qr / 'modules/voice/logs').exists(),
        'trash': (qr / 'modules/voice/data/trash').exists(),
    }
    out['hf_home_after'] = os.environ.get('HF_HOME')
    out['hf_hub_cache_after'] = os.environ.get('HUGGINGFACE_HUB_CACHE')
except Exception as e:
    out = {'ok': False, 'error': str(e), 'type': type(e).__name__}
print(json.dumps(out, ensure_ascii=False))
""")
            self.assertEqual(proc.returncode, 0, proc.stdout + "\n" + proc.stderr)
            out = _parse_last_json(proc.stdout)
            self.assertTrue(out["ok"], out)
            self.assertEqual(out["mode"], "qa")
            qa_run = (qa_root / "run_c2b1_imp").resolve()
            for k in ("data_dir", "output_dir", "custom_dict_dir", "settings_file", "cache_dir", "hf_cache_dir", "logs_dir", "trash_dir"):
                self.assertTrue(Path(out[k]).resolve().is_relative_to(qa_run), (k, out[k]))
            # import must NOT create dirs/files (new contract)
            self.assertTrue(all(v is False for v in out['before'].values()), out['before'])
            # explicit init creates only inside QA root
            self.assertTrue(all(v is True for v in out['after'].values()), out['after'])
            # nothing outside
            self.assertEqual(list(outside.iterdir()), [])

    def test_T06_invalid_import_no_production_side_effect(self):
        before = snapshot_tree(self.prod_data)
        bad_envs = [
            {"AMS_PATH_MODE": "qa"},
            {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": "relative", "AMS_QA_RUN_ID": "r1"},
            {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(self.repo_root), "AMS_QA_RUN_ID": "r1"},
        ]
        for env in bad_envs:
            with self.subTest(env=env):
                proc = _run_import_probe(env)
                # import fails closed; probe captures exception as JSON (exit 0 from probe script)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                out = _parse_last_json(proc.stdout)
                self.assertFalse(out.get('ok'), out)
                self.assertIn('VoiceBackendPathError', out.get('type', ''))
                self.assertEqual(before, snapshot_tree(self.prod_data))

    def test_T07_settings_and_cache_not_production_in_qa(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            env = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_c2b1_cache"}
            proc = _run_config_probe(env, r"""
try:
    import config
    out = {
        'ok': True,
        'settings_file': str(config.SETTINGS_FILE),
        'cache_dir': str(config._VOICE_PATHS.get('cache_dir')),
        'hf_cache_dir': str(config._VOICE_PATHS.get('hf_cache_dir')),
        'output_dir': str(config.OUTPUT_DIR),
        'custom_dict_dir': str(config.CUSTOM_DICT_DIR),
        'hf_home_before': os.environ.get('HF_HOME'),
        'hf_hub_cache_before': os.environ.get('HUGGINGFACE_HUB_CACHE'),
    }
    # import must not set HF env by side effect in new contract
    config.ensure_runtime_paths()
    out['hf_home_after'] = os.environ.get('HF_HOME')
    out['hf_hub_cache_after'] = os.environ.get('HUGGINGFACE_HUB_CACHE')
except Exception as e:
    out = {'ok': False, 'error': str(e), 'type': type(e).__name__}
print(json.dumps(out, ensure_ascii=False))
""")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            out = _parse_last_json(proc.stdout)
            self.assertTrue(out.get('ok'), out)
            prod_data = str((self.repo_root / "modules/voice/data").resolve()).lower()
            self.assertFalse(out["settings_file"].lower().startswith(prod_data))
            self.assertFalse(out["cache_dir"].lower().startswith(prod_data))
            self.assertFalse(out["hf_cache_dir"].lower().startswith(prod_data))
            self.assertFalse(out["output_dir"].lower().startswith(prod_data))
            self.assertFalse(out["custom_dict_dir"].lower().startswith(prod_data))
            # new contract: HF env not forced by import; explicit init sets QA-scoped HF cache
            self.assertIn("run_c2b1_cache", (out["hf_home_after"] or "").lower())
            self.assertIn("run_c2b1_cache", (out["hf_hub_cache_after"] or "").lower())

    def test_T08_resolve_pure_no_side_effect(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            env = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_pure"}
            proc = _run_resolve_probe(env)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            out = _parse_last_json(proc.stdout)
            self.assertTrue(out['ok'], out)
            # resolve() call itself made no mkdir/makedirs
            self.assertEqual(out.get('side_effect_calls'), [])

    def test_T09_c2a_worker_start_block_still_intact(self):
        # Import service only (no side effects) and assert block remains.
        from_path = str(TOOLS_DIR)
        code = r"""
import json, os, sys
from pathlib import Path
repo = Path(sys.argv[1])
sys.path.insert(0, str(repo/'tools'))
import m5_voice_service as svc
out = {'block': svc.QA_WORKER_START_BLOCKED}
print(json.dumps(out))
"""
        proc = subprocess.run([sys.executable, '-c', code, str(REPO_ROOT)], capture_output=True, text=True, timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        out = _parse_last_json(proc.stdout)
        self.assertEqual(out['block'], 'QA_WORKER_START_BLOCKED_UNTIL_BACKEND_ISOLATION')

        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            env = os.environ.copy()
            for k in ("AMS_PATH_MODE", "AMS_QA_ROOT", "AMS_QA_RUN_ID"):
                env.pop(k, None)
            env.update({"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_c2a_guard"})
            # call start() in subprocess to avoid mutating test process env in confusing ways
            code2 = r"""
import json, os, sys, io
from pathlib import Path
from unittest import mock
repo = Path(sys.argv[1])
sys.path.insert(0, str(repo/'tools'))
import m5_voice_service as svc
buf = io.StringIO()
with mock.patch('m5_voice_service.subprocess.Popen') as popen, \
     mock.patch('m5_voice_service.subprocess.run') as srun, \
     mock.patch('m5_voice_service.health') as health:
    with mock.patch('sys.stdout', buf):
        rc = svc.start()
out = json.loads(buf.getvalue().strip())
out['rc'] = rc
out['popen_called'] = popen.called
out['health_called'] = health.called
out['run_called'] = srun.called
print(json.dumps(out))
"""
            proc2 = subprocess.run([sys.executable, '-c', code2, str(REPO_ROOT)], capture_output=True, text=True, env=env, timeout=30)
            self.assertEqual(proc2.returncode, 0, proc2.stdout + proc2.stderr)
            out2 = _parse_last_json(proc2.stdout)
            self.assertEqual(out2['rc'], 0)
            self.assertEqual(out2['status'], 'blocked')
            self.assertEqual(out2['code'], 'QA_WORKER_START_BLOCKED_UNTIL_BACKEND_ISOLATION')
            self.assertFalse(out2['popen_called'])
            self.assertFalse(out2['health_called'])
            self.assertFalse(out2['run_called'])


if __name__ == "__main__":
    unittest.main()

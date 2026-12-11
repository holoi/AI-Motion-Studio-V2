import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOOLS_DIR = Path(__file__).resolve().parents[1]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import m5_voice_service as svc  # noqa: E402
import m5_voice_proxy as proxy  # noqa: E402


def snapshot_tree(root: Path):
    if not root.exists():
        return {"exists": False, "isDir": False, "entries": []}
    if root.is_file():
        b = root.read_bytes()
        return {
            "exists": True,
            "isDir": False,
            "size": len(b),
            "sha256": __import__("hashlib").sha256(b).hexdigest(),
        }
    entries = []
    for p in sorted(root.rglob("*")):
        try:
            st = p.stat()
            entries.append(
                {
                    "path": p.relative_to(root).as_posix(),
                    "isDir": p.is_dir(),
                    "size": (None if p.is_dir() else st.st_size),
                    "mtimeNs": st.st_mtime_ns,
                }
            )
        except OSError as e:
            entries.append({"path": p.relative_to(root).as_posix(), "error": str(e)})
    return {"exists": True, "isDir": True, "entries": entries}


class FakeHandler:
    def __init__(self, body=b"", content_type="application/json"):
        self.headers = {"Content-Length": str(len(body)), "Content-Type": content_type}
        self.rfile = io.BytesIO(body)
        self.wfile = io.BytesIO()
        self.sent = {}

    def _tra(self, code, payload):
        self.sent = {"code": code, "payload": payload}
        return self.sent

    def send_response(self, code):
        self.sent["code"] = code

    def send_header(self, k, v):
        self.sent.setdefault("headers", {})[k] = v

    def end_headers(self):
        pass


class C2AVoiceServicePathsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repo_root = Path(__file__).resolve().parents[2]
        cls.prod_run = cls.repo_root / "run"

    def setUp(self):
        self.prod_before = snapshot_tree(self.prod_run)
        # Ensure QA env vars do not leak between tests.
        for k in ("AMS_PATH_MODE", "AMS_QA_ROOT", "AMS_QA_RUN_ID", "V2_VOICE_PORT"):
            os.environ.pop(k, None)

    def tearDown(self):
        for k in ("AMS_PATH_MODE", "AMS_QA_ROOT", "AMS_QA_RUN_ID"):
            os.environ.pop(k, None)
        self.assertEqual(self.prod_before, snapshot_tree(self.prod_run), "production run/ changed")

    def test_T01_development_compatibility(self):
        paths = svc.resolve_service_paths(env={})
        self.assertEqual(paths["mode"], "development")
        self.assertEqual(Path(paths["state_file"]), (self.repo_root / "run" / "voice-service.json").resolve())
        self.assertEqual(Path(paths["log_file"]), (self.repo_root / "run" / "voice.log").resolve())
        self.assertEqual(paths["run_dir"], str((self.repo_root / "run").resolve()))
        self.assertEqual(svc.DEFAULT_PORT, 8130)
        self.assertIsNone(paths["qa_root"])

    def test_T02_qa_path_resolution_no_create(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            before = snapshot_tree(qa_root)
            env = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_c2a_001"}
            paths = svc.resolve_service_paths(env=env, project_root=str(self.repo_root))
            self.assertEqual(paths["mode"], "qa")
            qa_run = (qa_root / "run_c2a_001").resolve()
            self.assertTrue(Path(paths["state_file"]).resolve().is_relative_to(qa_run))
            self.assertTrue(Path(paths["log_file"]).resolve().is_relative_to(qa_run))
            self.assertNotEqual(Path(paths["state_file"]).resolve(), (self.repo_root / "run" / "voice-service.json").resolve())
            self.assertNotEqual(Path(paths["log_file"]).resolve(), (self.repo_root / "run" / "voice.log").resolve())
            # Resolve must not create run dir/files.
            self.assertEqual(before, snapshot_tree(qa_root))
            self.assertFalse((qa_root / "run_c2a_001").exists())

    def test_T03_qa_state_write_read(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            env = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_c2a_state"}
            payload = {"pid": 123, "port": 8130, "marker": "c2a"}
            svc.write_state(payload, env=env)
            paths = svc.resolve_service_paths(env=env, project_root=str(self.repo_root))
            self.assertTrue(Path(paths["state_file"]).exists())
            got = svc.read_state(env=env)
            self.assertEqual(got["marker"], "c2a")
            self.assertTrue(Path(paths["state_file"]).resolve().is_relative_to(qa_root.resolve()))

    def test_T04_qa_log_append(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            env = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_c2a_log"}
            svc.append_log("line1", env=env)
            svc.append_log("line2", env=env)
            paths = svc.resolve_service_paths(env=env, project_root=str(self.repo_root))
            content = Path(paths["log_file"]).read_text(encoding="utf-8")
            self.assertIn("line1", content)
            self.assertIn("line2", content)
            self.assertTrue(Path(paths["log_file"]).resolve().is_relative_to(qa_root.resolve()))

    def test_T05_invalid_qa_config_fail_closed(self):
        bads = [
            {"AMS_PATH_MODE": "qa"},  # missing root/run
            {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": "relative", "AMS_QA_RUN_ID": "r1"},
            {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(self.repo_root), "AMS_QA_RUN_ID": "r1"},  # inside project
            {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(Path(tempfile.gettempdir()) / "nope_missing_qa_root_zz"), "AMS_QA_RUN_ID": "r1"},
            {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(Path(tempfile.gettempdir())), "AMS_QA_RUN_ID": "../bad"},
            {"AMS_PATH_MODE": "wat"},
            {"AMS_QA_ROOT": str(Path(tempfile.gettempdir())), "AMS_QA_RUN_ID": "r1"},  # partial without mode
            {"AMS_PATH_MODE": "development", "AMS_QA_ROOT": str(Path(tempfile.gettempdir())), "AMS_QA_RUN_ID": "r1"},
        ]
        for env in bads:
            with self.subTest(env=env):
                with self.assertRaises(svc.VoiceServicePathError):
                    svc.resolve_service_paths(env=env, project_root=str(self.repo_root))
                # Also fail closed at command entry points (no side effects).
                with mock.patch.dict(os.environ, env, clear=False):
                    with mock.patch("m5_voice_service.subprocess.Popen") as popen, \
                         mock.patch("m5_voice_service.subprocess.run") as srun, \
                         mock.patch("m5_voice_service.health") as health:
                        buf = io.StringIO()
                        with mock.patch("sys.stdout", buf):
                            rc = svc.start()
                        out = json.loads(buf.getvalue().strip())
                        self.assertEqual(rc, 2)
                        self.assertEqual(out.get("code"), "INVALID_PATH_CONFIG")
                        popen.assert_not_called()
                        health.assert_not_called()
                        # stop should also fail closed
                        buf2 = io.StringIO()
                        with mock.patch("sys.stdout", buf2):
                            rc2 = svc.stop()
                        out2 = json.loads(buf2.getvalue().strip())
                        self.assertEqual(rc2, 2)
                        self.assertEqual(out2.get("code"), "INVALID_PATH_CONFIG")
                        srun.assert_not_called()

    def test_T06_qa_start_blocked(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            env = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_c2a_start"}
            with mock.patch.dict(os.environ, env, clear=False):
                with mock.patch("m5_voice_service.subprocess.Popen") as popen, \
                     mock.patch("m5_voice_service.subprocess.run") as srun, \
                     mock.patch("m5_voice_service.health") as health, \
                     mock.patch("m5_voice_service.port_open", return_value=False), \
                     mock.patch("m5_voice_service.preflight", return_value=[]):
                    buf = io.StringIO()
                    with mock.patch("sys.stdout", buf):
                        rc = svc.start()
            out = json.loads(buf.getvalue().strip())
            self.assertEqual(rc, 0)
            self.assertEqual(out["status"], "blocked")
            self.assertEqual(out["code"], svc.QA_WORKER_START_BLOCKED)
            popen.assert_not_called()
            health.assert_not_called()
            srun.assert_not_called()
            # No QA run files should be required/created by start block.
            self.assertFalse((qa_root / "run_c2a_start").exists())

    def test_T07_qa_stop_without_state_is_noop(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            env = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_c2a_stop"}
            with mock.patch.dict(os.environ, env, clear=False):
                with mock.patch("m5_voice_service.subprocess.run") as srun:
                    buf = io.StringIO()
                    with mock.patch("sys.stdout", buf):
                        rc = svc.stop()
            out = json.loads(buf.getvalue().strip())
            self.assertEqual(rc, 0)
            self.assertEqual(out["status"], "nothing-to-stop")
            self.assertEqual(out["mode"], "qa")
            srun.assert_not_called()
            self.assertFalse((qa_root / "run_c2a_stop").exists())

    def test_T08_qa_proxy_isolation(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            env = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_c2a_proxy"}
            handler = FakeHandler()
            with mock.patch.dict(os.environ, env, clear=False):
                with mock.patch("m5_voice_proxy.urllib.request.urlopen") as urlopen:
                    res = proxy.handle(handler, "/v2/api/voice/tts/health", "", "GET")
            self.assertEqual(res["code"], 503)
            self.assertEqual(res["payload"]["code"], proxy.QA_PROXY_BLOCKED)
            urlopen.assert_not_called()
            self.assertFalse((qa_root / "run_c2a_proxy").exists())

    def test_T09_development_proxy_compatibility(self):
        # Dev mode should resolve port fallback the same as before.
        for k in ("AMS_PATH_MODE", "AMS_QA_ROOT", "AMS_QA_RUN_ID"):
            os.environ.pop(k, None)
        with mock.patch("m5_voice_proxy.m5_voice_service.read_state", return_value=None):
            with mock.patch.dict(os.environ, {"V2_VOICE_PORT": "8130"}, clear=False):
                port = proxy._port()
        self.assertEqual(port, 8130)

        # handle() in dev mode with mocked urlopen should proxy, not blocked.
        handler = FakeHandler(body=b"{}")
        fake_resp = mock.MagicMock()
        fake_resp.read.return_value = b'{"ok":true}'
        fake_resp.status = 200
        fake_resp.headers = {"Content-Type": "application/json"}
        fake_resp.__enter__.return_value = fake_resp
        fake_resp.__exit__.return_value = False
        for k in ("AMS_PATH_MODE", "AMS_QA_ROOT", "AMS_QA_RUN_ID"):
            os.environ.pop(k, None)
        with mock.patch.dict(os.environ, {"V2_VOICE_PORT": "8130"}, clear=False):
            with mock.patch("m5_voice_proxy.m5_voice_service.read_state", return_value=None):
                with mock.patch("m5_voice_proxy.urllib.request.urlopen", return_value=fake_resp) as urlopen:
                    proxy.handle(handler, "/v2/api/voice/tts/health", "", "GET")
        called_url = urlopen.call_args[0][0].full_url
        self.assertIn("127.0.0.1:8130/tts/health", called_url)

    def test_T10_import_safety(self):
        # Modules already imported; defaults should be dev paths (no QA side effects).
        self.assertTrue(str(svc.STATE).endswith(os.path.join("run", "voice-service.json")))
        self.assertTrue(str(svc.LOG).endswith(os.path.join("run", "voice.log")))
        self.assertEqual(svc.RUN_DIR, str((self.repo_root / "run").resolve()))

    def test_T11_production_snapshot_unchanged(self):
        # Actual assertion is also in tearDown; explicit check here.
        self.assertEqual(self.prod_before, snapshot_tree(self.prod_run))

    def test_T12_qa_run_separation(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            env1 = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_a"}
            env2 = {"AMS_PATH_MODE": "qa", "AMS_QA_ROOT": str(qa_root), "AMS_QA_RUN_ID": "run_b"}
            p1 = svc.resolve_service_paths(env=env1, project_root=str(self.repo_root))
            p2 = svc.resolve_service_paths(env=env2, project_root=str(self.repo_root))
            self.assertNotEqual(p1["state_file"], p2["state_file"])
            self.assertNotEqual(p1["log_file"], p2["log_file"])
            svc.write_state({"run": "a"}, env=env1)
            svc.write_state({"run": "b"}, env=env2)
            self.assertEqual(svc.read_state(env=env1)["run"], "a")
            self.assertEqual(svc.read_state(env=env2)["run"], "b")
            self.assertTrue(Path(p1["state_file"]).resolve().is_relative_to((qa_root / "run_a").resolve()))
            self.assertTrue(Path(p2["state_file"]).resolve().is_relative_to((qa_root / "run_b").resolve()))


if __name__ == "__main__":
    unittest.main()

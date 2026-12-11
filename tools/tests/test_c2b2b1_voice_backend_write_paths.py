import ast
import json
import logging
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = REPO_ROOT / "modules" / "voice" / "backend"
TOOLS_DIR = REPO_ROOT / "tools"
for path in (BACKEND_DIR, TOOLS_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from backend_paths import (  # noqa: E402
    BackendWritePathError,
    LazyRotatingFileHandler,
    resolve_backend_write_paths,
)

MAIN_SOURCE = (BACKEND_DIR / "main.py").read_text(encoding="utf-8")
BACKEND_PATHS_SOURCE = (BACKEND_DIR / "backend_paths.py").read_text(encoding="utf-8")
MAIN_TREE = ast.parse(MAIN_SOURCE)


def _dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = _dotted(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    return ""


def _find_function(name):
    for node in ast.walk(MAIN_TREE):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return node
    return None


def _snapshot(root):
    if not root.exists():
        return {"exists": False}
    if root.is_file():
        data = root.read_bytes()
        return {"exists": True, "file": True, "size": len(data)}
    return {
        "exists": True,
        "file": False,
        "entries": sorted(
            (p.relative_to(root).as_posix(), p.is_dir(), p.stat().st_size, p.stat().st_mtime_ns)
            for p in root.rglob("*")
        ),
    }


class C2B2B1VoiceBackendWritePathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prod_logs = REPO_ROOT / "modules" / "voice" / "logs"
        cls.prod_cache = REPO_ROOT / "modules" / "voice" / "data" / "cache"

    def _dev_paths(self):
        return resolve_backend_write_paths({
            "mode": "development",
            "project_root": str(REPO_ROOT),
        })

    def _qa_paths(self, qa_root: Path, run_id="run_b2b1"):
        return resolve_backend_write_paths({
            "mode": "qa",
            "project_root": str(REPO_ROOT),
            "qa_root": str(qa_root),
            "run_id": run_id,
        })

    def test_T01_development_log_dir_compatibility(self):
        paths = self._dev_paths()
        expected = (REPO_ROOT / "modules" / "voice" / "logs").resolve()
        self.assertEqual(Path(paths["log_dir"]).resolve(), expected)
        self.assertEqual(paths["mode"], "development")

    def test_T02_qa_log_dir_inside_run_root(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            paths = self._qa_paths(qa_root, "run_c2b2b1_log")
            qa_run = (qa_root / "run_c2b2b1_log").resolve()
            self.assertEqual(paths["mode"], "qa")
            self.assertTrue(Path(paths["log_dir"]).resolve().is_relative_to(qa_run))
            self.assertFalse(Path(paths["log_dir"]).resolve().is_relative_to(REPO_ROOT.resolve()))

    def test_T03_import_time_no_log_mutation(self):
        self.assertNotIn("LOG_DIR.mkdir", MAIN_SOURCE)
        self.assertNotIn("from logging.handlers import RotatingFileHandler", MAIN_SOURCE)
        self.assertIn("LazyRotatingFileHandler(", MAIN_SOURCE)
        self.assertIn('kwargs["delay"] = True', BACKEND_PATHS_SOURCE)

        before = _snapshot(self.prod_logs)
        before_cache = _snapshot(self.prod_cache)
        code = (
            "import sys; "
            f"sys.path.insert(0, {str(BACKEND_DIR)!r}); "
            f"sys.path.insert(0, {str(TOOLS_DIR)!r}); "
            "import backend_paths"
        )
        proc = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(before, _snapshot(self.prod_logs))
        self.assertEqual(before_cache, _snapshot(self.prod_cache))

    def test_T04_lazy_log_directory_created_on_first_emit(self):
        with tempfile.TemporaryDirectory() as td:
            log_dir = Path(td) / "logs"
            log_file = log_dir / "backend.log"
            handler = LazyRotatingFileHandler(
                str(log_file), maxBytes=1024, backupCount=1, encoding="utf-8")
            handler.setFormatter(logging.Formatter("%(message)s"))
            try:
                self.assertFalse(log_dir.exists())
                self.assertIsNone(handler.stream)
                handler.emit(logging.LogRecord(
                    "test", logging.INFO, __file__, 1, "first line", (), None))
                self.assertTrue(log_file.exists())
                self.assertIn("first line", log_file.read_text(encoding="utf-8"))
            finally:
                handler.close()

    def test_T05_qa_invalid_config_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            bad = [
                {"mode": "qa", "project_root": str(REPO_ROOT)},
                {"mode": "qa", "project_root": str(REPO_ROOT),
                 "qa_root": str(qa_root)},
                {"mode": "qa", "project_root": str(REPO_ROOT),
                 "run_id": "r1"},
                {"mode": "qa", "project_root": str(REPO_ROOT),
                 "qa_root": "relative", "run_id": "r1"},
                {"mode": "qa", "project_root": str(REPO_ROOT),
                 "qa_root": str(qa_root / "missing"), "run_id": "r1"},
                {"mode": "qa", "project_root": str(REPO_ROOT),
                 "qa_root": str(REPO_ROOT), "run_id": "r1"},
                {"mode": "wat", "project_root": str(REPO_ROOT)},
                {"mode": "development", "project_root": str(REPO_ROOT),
                 "qa_root": str(qa_root), "run_id": "r1"},
                {"mode": "development"},
                {},
            ]
            for config in bad:
                with self.subTest(config=config):
                    with self.assertRaises(BackendWritePathError):
                        resolve_backend_write_paths(config)

    def test_T06_qa_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            for run_id in ("..", "../escape", "..\\escape", "a/b", "a\\b", ".", "", "C:bad", "\\\\server\\share"):
                with self.subTest(run_id=run_id):
                    with self.assertRaises(BackendWritePathError):
                        resolve_backend_write_paths({
                            "mode": "qa",
                            "project_root": str(REPO_ROOT),
                            "qa_root": str(qa_root),
                            "run_id": run_id,
                        })

    def test_T07_preview_cleanup_dev_path_compatibility(self):
        paths = self._dev_paths()
        expected = (
            REPO_ROOT / "modules" / "voice" / "data" / "cache"
            / "m4-preview-cleanup-record.json"
        ).resolve()
        self.assertEqual(Path(paths["preview_cleanup_record_file"]).resolve(), expected)

    def test_T08_preview_cleanup_qa_path_inside_run_root(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            paths = self._qa_paths(qa_root, "run_c2b2b1_record")
            qa_run = (qa_root / "run_c2b2b1_record").resolve()
            record = Path(paths["preview_cleanup_record_file"]).resolve()
            self.assertTrue(record.is_relative_to(qa_run))
            self.assertEqual(record.name, "m4-preview-cleanup-record.json")
            self.assertFalse(record.is_relative_to(
                (REPO_ROOT / "modules" / "voice" / "data" / "cache").resolve()))

    def test_T09_preview_record_uses_one_resolver(self):
        self.assertNotIn("m4-preview-cleanup-record.json", MAIN_SOURCE)
        self.assertEqual(MAIN_SOURCE.count("PREVIEW_CLEANUP_RECORD ="), 1)
        self.assertEqual(MAIN_SOURCE.count("PREVIEW_CLEANUP_RECORD,"), 1)
        function = _find_function("preview_tts")
        self.assertIsNotNone(function)
        calls = [
            node for node in ast.walk(function)
            if isinstance(node, ast.Call)
            and _dotted(node.func) == "m4_storage_lifecycle.preview_apply"
        ]
        self.assertEqual(len(calls), 1)
        self.assertIsInstance(calls[0].args[2], ast.Name)
        self.assertEqual(calls[0].args[2].id, "PREVIEW_CLEANUP_RECORD")

    def test_T10_qa_has_no_production_fallback(self):
        self.assertEqual(MAIN_SOURCE.count("LOG_DIR ="), 1)
        self.assertNotIn("LOG_DIR.mkdir", MAIN_SOURCE)
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            paths = self._qa_paths(qa_root, "run_c2b2b1_fallback")
            prod_logs = (REPO_ROOT / "modules" / "voice" / "logs").resolve()
            prod_cache = (REPO_ROOT / "modules" / "voice" / "data" / "cache").resolve()
            self.assertFalse(Path(paths["log_dir"]).resolve().is_relative_to(prod_logs))
            self.assertFalse(Path(paths["preview_cleanup_record_file"]).resolve().is_relative_to(prod_cache))

    def test_T11_existing_preview_lifecycle_preserved(self):
        function = _find_function("preview_tts")
        self.assertIsNotNone(function)
        called = {
            _dotted(node.func)
            for node in ast.walk(function)
            if isinstance(node, ast.Call)
        }
        self.assertIn("m4_storage_lifecycle.preview_plan", called)
        self.assertIn("m4_storage_lifecycle.preview_apply", called)

    def test_T12_existing_path_manager_tests(self):
        proc = subprocess.run(
            [sys.executable, "-m", "unittest", "tools.tests.test_path_manager"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + "\n" + proc.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)

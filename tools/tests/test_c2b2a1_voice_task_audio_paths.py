import ast
import json
import os
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = REPO_ROOT / "modules" / "voice" / "backend"
TOOLS_DIR = REPO_ROOT / "tools"
for path in (BACKEND_DIR, TOOLS_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from backend_paths import (  # noqa: E402
    BackendWritePathError,
    TaskPathError,
    resolve_audio_path,
    resolve_backend_write_paths,
    resolve_task_dir,
    resolve_task_file,
)

MAIN_SOURCE = (BACKEND_DIR / "main.py").read_text(encoding="utf-8")
MAIN_TREE = ast.parse(MAIN_SOURCE)


def _new_task_id() -> str:
    return uuid.uuid4().hex[:12]


def _dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = _dotted(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    return ""


def _function(name):
    for node in ast.walk(MAIN_TREE):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return node
    return None


def _snapshot(root: Path):
    if not root.exists():
        return {"exists": False}
    return {
        "exists": True,
        "entries": sorted(
            (p.relative_to(root).as_posix(), p.is_dir(), p.stat().st_size)
            for p in root.rglob("*")
        ),
    }


class C2B2A1TaskAudioPathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prod_audio = (REPO_ROOT / "modules" / "voice" / "data" / "audio").resolve()

    def _dev_paths(self):
        return resolve_backend_write_paths({
            "mode": "development",
            "project_root": str(REPO_ROOT),
        })

    def _qa_paths(self, qa_root: Path, run_id="run_b2a1"):
        return resolve_backend_write_paths({
            "mode": "qa",
            "project_root": str(REPO_ROOT),
            "qa_root": str(qa_root),
            "run_id": run_id,
        })

    def test_T01_development_task_path_compatibility(self):
        paths = self._dev_paths()
        root = Path(paths["task_audio_root"]).resolve()
        self.assertEqual(root, self.prod_audio)
        task_id = _new_task_id()
        task = resolve_task_dir(root, task_id)
        self.assertEqual(task, root / task_id)
        self.assertTrue(str(task).startswith(str(root.resolve())))
        self.assertFalse(task.exists())

    def test_T02_qa_task_path_containment(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            paths = self._qa_paths(qa_root, "run_b2a1_task")
            qa_run = (qa_root / "run_b2a1_task").resolve()
            root = Path(paths["task_audio_root"]).resolve()
            task = resolve_task_dir(root, _new_task_id())
            self.assertTrue(root.is_relative_to(qa_run))
            self.assertTrue(task.is_relative_to(qa_run))
            self.assertFalse(root.is_relative_to(self.prod_audio))
            self.assertFalse(task.exists())

    def test_T03_development_audio_path_compatibility(self):
        root = Path(self._dev_paths()["task_audio_root"]).resolve()
        task_id = _new_task_id()
        resolved = resolve_audio_path(root, f"{task_id}/final.mp3")
        self.assertEqual(resolved, root / task_id / "final.mp3")
        self.assertFalse(resolved.exists())

    def test_T04_qa_audio_path_containment(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            paths = self._qa_paths(qa_root, "run_b2a1_audio")
            qa_run = (qa_root / "run_b2a1_audio").resolve()
            root = Path(paths["task_audio_root"]).resolve()
            task_id = _new_task_id()
            resolved = resolve_audio_path(root, f"{task_id}/chunk_0.wav")
            self.assertTrue(resolved.is_relative_to(qa_run))
            self.assertFalse(resolved.is_relative_to(self.prod_audio))
            self.assertFalse(resolved.exists())

    def test_T05_task_id_traversal_rejected(self):
        root = self.prod_audio
        bad = [
            "..", "../escape", "..\\escape", "/abs", "C:/abs", "C:\\abs",
            "\\\\server\\share", "0123456789ab/../escape", "0123456789AB",
            "0123456789a", "0123456789abc", "", "0123456789ab ",
        ]
        for task_id in bad:
            with self.subTest(task_id=task_id):
                with self.assertRaises(TaskPathError):
                    resolve_task_dir(root, task_id)

    def test_T06_filename_traversal_rejected(self):
        root = self.prod_audio
        task_id = _new_task_id()
        bad = [
            "..", "../escape", "a/b", "a\\b", "/abs", "C:/abs", "C:\\abs",
            "\\\\server\\share", ".", "", "foo\x00bar", "foo/../bar",
        ]
        for filename in bad:
            with self.subTest(filename=filename):
                with self.assertRaises(TaskPathError):
                    resolve_task_file(root, task_id, filename)

    def test_T07_absolute_and_unc_audio_paths_rejected(self):
        root = self.prod_audio
        bad = [
            "/etc/passwd", "C:/Windows/win.ini", "C:\\Windows\\win.ini",
            "\\\\server\\share\\file.wav", "//server/share/file.wav",
            "../outside.wav", "task/../../outside.wav", "task//file.wav",
            "task/./file.wav",
        ]
        for value in bad:
            with self.subTest(value=value):
                with self.assertRaises(TaskPathError):
                    resolve_audio_path(root, value)

    def test_T08_invalid_qa_config_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            bad = [
                {"mode": "qa", "project_root": str(REPO_ROOT)},
                {"mode": "qa", "project_root": str(REPO_ROOT), "qa_root": str(qa_root)},
                {"mode": "qa", "project_root": str(REPO_ROOT), "run_id": "r1"},
                {"mode": "qa", "project_root": str(REPO_ROOT), "qa_root": "relative", "run_id": "r1"},
                {"mode": "qa", "project_root": str(REPO_ROOT), "qa_root": str(qa_root / "missing"), "run_id": "r1"},
                {"mode": "qa", "project_root": str(REPO_ROOT), "qa_root": str(REPO_ROOT), "run_id": "r1"},
                {"mode": "wat", "project_root": str(REPO_ROOT)},
                {"mode": "development", "project_root": str(REPO_ROOT), "qa_root": str(qa_root), "run_id": "r1"},
                {"mode": "qa", "project_root": str(REPO_ROOT), "qa_root": str(qa_root), "run_id": "../bad"},
                {},
            ]
            for config in bad:
                with self.subTest(config=config):
                    with self.assertRaises(BackendWritePathError):
                        resolve_backend_write_paths(config)

    def test_T09_no_production_fallback(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            paths = self._qa_paths(qa_root, "run_b2a1_fallback")
            root = Path(paths["task_audio_root"]).resolve()
            self.assertFalse(root.is_relative_to(self.prod_audio))
            with self.assertRaises(BackendWritePathError):
                self._qa_paths(qa_root, "../escape")
            overridden = resolve_backend_write_paths({
                "mode": "qa",
                "project_root": str(REPO_ROOT),
                "qa_root": str(qa_root),
                "run_id": "run_b2a1_fallback",
                "task_audio_root": str(self.prod_audio),
            })
            self.assertFalse(
                Path(overridden["task_audio_root"]).resolve().is_relative_to(self.prod_audio))

    def test_T10_path_resolution_creates_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / "qa"
            qa_root.mkdir()
            before = _snapshot(qa_root)
            paths = self._qa_paths(qa_root, "run_b2a1_no_write")
            root = Path(paths["task_audio_root"])
            task_id = _new_task_id()
            resolve_task_dir(root, task_id)
            resolve_task_file(root, task_id, "final.srt")
            resolve_audio_path(root, f"{task_id}/chunk_0.wav")
            self.assertEqual(before, _snapshot(qa_root))
            self.assertFalse((qa_root / "run_b2a1_no_write").exists())

    def test_T11_canonical_containment_rejects_symlink_escape(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            audio_root = base / "audio"
            outside = base / "outside"
            audio_root.mkdir()
            outside.mkdir()
            task_id = _new_task_id()
            link = audio_root / task_id
            created = None
            if hasattr(os, "symlink"):
                try:
                    os.symlink(str(outside), str(link), target_is_directory=True)
                    created = "symlink"
                except (OSError, NotImplementedError):
                    created = None
            if created is None:
                proc = subprocess.run(
                    ["cmd", "/c", "mklink", "/J", str(link), str(outside)],
                    capture_output=True,
                    text=True,
                )
                if proc.returncode == 0:
                    created = "junction"
            if created is None:
                self.skipTest("SKIPPED_ENVIRONMENT_LIMITATION: cannot create symlink or junction")
            self.assertTrue(link.exists())
            self.assertEqual(link.resolve(), outside.resolve())
            with self.assertRaises(TaskPathError):
                resolve_task_dir(audio_root, task_id)
            self.assertEqual([], list(outside.iterdir()))

    def test_T12_regression_b2b1_and_path_manager(self):
        for module in ("tools.tests.test_c2b2b1_voice_backend_write_paths", "tools.tests.test_path_manager"):
            with self.subTest(module=module):
                proc = subprocess.run(
                    [sys.executable, "-m", "unittest", module],
                    cwd=str(REPO_ROOT),
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                self.assertEqual(proc.returncode, 0, proc.stdout + "\n" + proc.stderr)

    def test_static_routing_audit(self):
        self.assertIn('TASK_AUDIO_ROOT = Path(_BACKEND_WRITE_PATHS["task_audio_root"])', MAIN_SOURCE)
        self.assertNotIn("OUTPUT_DIR / path", MAIN_SOURCE)
        self.assertNotIn("relative_to(OUTPUT_DIR", MAIN_SOURCE)
        self.assertNotIn("OUTPUT_DIR / task_id", MAIN_SOURCE)

        task_path = _function("task_path")
        self.assertIsNotNone(task_path)
        task_calls = [_dotted(node.func) for node in ast.walk(task_path) if isinstance(node, ast.Call)]
        self.assertIn("resolve_task_dir", task_calls)

        task_dir = _function("task_dir")
        self.assertIsNotNone(task_dir)
        task_dir_calls = [_dotted(node.func) for node in ast.walk(task_dir) if isinstance(node, ast.Call)]
        self.assertIn("task_path", task_dir_calls)

        load_meta = _function("_load_segments_meta")
        self.assertIsNotNone(load_meta)
        load_calls = [_dotted(node.func) for node in ast.walk(load_meta) if isinstance(node, ast.Call)]
        self.assertIn("task_path", load_calls)

        download = _function("download_file")
        self.assertIsNotNone(download)
        download_calls = [_dotted(node.func) for node in ast.walk(download) if isinstance(node, ast.Call)]
        self.assertIn("resolve_audio_path", download_calls)
        self.assertIn("resolve_task_file", download_calls)
        self.assertIn("chunk_path_obj.is_relative_to(td)", MAIN_SOURCE)
        self.assertGreaterEqual(MAIN_SOURCE.count("_task_id_or_400("), 7)


if __name__ == "__main__":
    unittest.main(verbosity=2)

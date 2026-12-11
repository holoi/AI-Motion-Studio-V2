import ast
import os
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = REPO_ROOT / "modules" / "voice" / "backend"
TOOLS_DIR = REPO_ROOT / "tools"
for path in (BACKEND_DIR, TOOLS_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from backend_paths import TaskPathError, resolve_audio_path, resolve_task_dir  # noqa: E402

MAIN_SOURCE = (BACKEND_DIR / "main.py").read_text(encoding="utf-8")
MAIN_TREE = ast.parse(MAIN_SOURCE)
HELPER_NODE = next(
    node for node in ast.walk(MAIN_TREE)
    if isinstance(node, ast.FunctionDef) and node.name == "_chunk_audio_path"
)
HELPER_SOURCE = ast.get_source_segment(MAIN_SOURCE, HELPER_NODE)


class HTTPException(Exception):
    def __init__(self, status_code, detail):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def load_helper(root: Path):
    namespace = {
        "Path": Path,
        "HTTPException": HTTPException,
        "TaskPathError": TaskPathError,
        "resolve_audio_path": resolve_audio_path,
        "TASK_AUDIO_ROOT": Path(root),
        "task_path": lambda task_id: resolve_task_dir(root, task_id),
        "parse_qs": parse_qs,
        "urlsplit": urlsplit,
    }
    exec(HELPER_SOURCE, namespace)
    return namespace["_chunk_audio_path"]


class MergeChunkPathContainmentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "audio"
        self.root.mkdir()
        self.task_id = uuid.uuid4().hex[:12]
        self.task = self.root / self.task_id
        self.task.mkdir()
        self.chunk = self.task / "chunk_0.wav"
        self.chunk.write_bytes(b"RIFF-test")
        self.helper = load_helper(self.root)

    def _rejects(self, value):
        with self.assertRaises(HTTPException):
            self.helper(self.task_id, value)

    def test_static_merge_containment_marker_exists(self):
        self.assertIn("chunk_path_obj.is_relative_to(td)", MAIN_SOURCE)

    def test_valid_download_query_path_is_accepted(self):
        resolved = self.helper(self.task_id, f"/tts/download_file?path={self.task_id}/chunk_0.wav")
        self.assertEqual(resolved, self.chunk.resolve())

    def test_valid_relative_manifest_path_is_accepted(self):
        resolved = self.helper(self.task_id, f"{self.task_id}/chunk_0.wav")
        self.assertEqual(resolved, self.chunk.resolve())

    def test_traversal_is_rejected(self):
        other = self.root / (uuid.uuid4().hex[:12])
        other.mkdir()
        outside = other / "chunk_0.wav"
        outside.write_bytes(b"RIFF-outside")
        self._rejects(f"?path={self.task_id}/../{other.name}/chunk_0.wav")
        self._rejects(f"?path={self.task_id}/..%2F{other.name}%2Fchunk_0.wav")

    def test_absolute_drive_and_unc_paths_are_rejected(self):
        for value in ("C:/Windows/win.ini", "C:\\Windows\\win.ini", "/etc/passwd",
                      "\\\\server\\share\\chunk.wav", "//server/share/chunk.wav"):
            with self.subTest(value=value):
                self._rejects(value)

    def test_sibling_prefix_is_rejected(self):
        other = self.root / (uuid.uuid4().hex[:12])
        other.mkdir()
        (other / "chunk_0.wav").write_bytes(b"RIFF-sibling")
        self._rejects(f"?path={other.name}/chunk_0.wav")
        self._rejects(f"?path={self.task_id}_evil/chunk_0.wav")

    def test_missing_chunk_is_rejected(self):
        self._rejects(f"{self.task_id}/missing.wav")

    def test_directory_is_rejected(self):
        (self.task / "folder.wav").mkdir()
        self._rejects(f"{self.task_id}/folder.wav")

    def test_multiple_path_query_values_are_rejected(self):
        self._rejects(
            f"/tts/download_file?path={self.task_id}/chunk_0.wav"
            f"&path={self.task_id}/missing.wav"
        )

    def test_symlinked_file_escape_is_rejected(self):
        outside = Path(self.tmp.name) / "outside.wav"
        outside.write_bytes(b"RIFF-outside")
        link = self.task / "linked.wav"
        try:
            os.symlink(str(outside), str(link))
        except (OSError, NotImplementedError):
            self.skipTest("SKIPPED_ENVIRONMENT_LIMITATION: cannot create file symlink")
        self._rejects(f"{self.task_id}/linked.wav")

    def test_junction_or_symlink_task_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            audio = base / "audio"
            outside = base / "outside"
            audio.mkdir()
            outside.mkdir()
            task_id = uuid.uuid4().hex[:12]
            link = audio / task_id
            created = None
            try:
                os.symlink(str(outside), str(link), target_is_directory=True)
                created = "symlink"
            except (OSError, NotImplementedError):
                proc = subprocess.run(
                    ["cmd", "/c", "mklink", "/J", str(link), str(outside)],
                    capture_output=True,
                    text=True,
                )
                if proc.returncode == 0:
                    created = "junction"
            if created is None:
                self.skipTest("SKIPPED_ENVIRONMENT_LIMITATION: cannot create symlink or junction")
            helper = load_helper(audio)
            with self.assertRaises(HTTPException):
                helper(task_id, f"{task_id}/chunk_0.wav")
            self.assertEqual([], list(outside.iterdir()))


if __name__ == "__main__":
    unittest.main(verbosity=2)

from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend_cpu"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from config import FFMPEG_DIR, OUTPUT_DIR, PIPER_DIR, PROJECT_ROOT  # noqa: E402
from tts_engine import PiperEngine  # noqa: E402


class IndependentRuntimeTests(unittest.TestCase):
    def test_runtime_paths_stay_inside_project(self):
        root = PROJECT_ROOT.resolve()
        for path in (PIPER_DIR, FFMPEG_DIR, OUTPUT_DIR):
            self.assertTrue(path.resolve().is_relative_to(root), path)

    def test_internal_ffmpeg_exists(self):
        self.assertTrue((FFMPEG_DIR / "ffmpeg.exe").is_file())
        self.assertTrue((FFMPEG_DIR / "ffprobe.exe").is_file())

    def test_preferred_voices_are_ready_and_only_local(self):
        engine = PiperEngine()
        voices = engine.list_voices(include_rate=True)
        self.assertEqual([item["id"] for item in voices], ["minhquang", "ngochuyen"])
        for voice_id in ("minhquang", "ngochuyen"):
            status = engine.voice_status(voice_id)
            self.assertTrue(status["ready"], status)
            self.assertTrue(Path(status["model_path"]).resolve().is_relative_to(ROOT.resolve()))
            self.assertTrue(Path(status["config_path"]).resolve().is_relative_to(ROOT.resolve()))


if __name__ == "__main__":
    unittest.main()

import json
import tempfile
import unittest
from pathlib import Path

from taogiongdoc.storage import directory_size, list_tasks, move_task, safe_task_path
from taogiongdoc.subtitles import build_srt


class SubtitleTests(unittest.TestCase):
    def setUp(self):
        self.segments = [
            {"text": "Xin chào Việt Nam.", "speed": 1.0, "pause_after": 0.5, "speech_duration": 2.0},
            {"text": "Đây là phụ đề thử nghiệm.", "speed": 1.0, "pause_after": 0.8, "speech_duration": 3.0},
        ]

    def test_estimated_srt_utf8_and_order(self):
        result = build_srt(self.segments, actual=False)
        self.assertIn("Xin chào Việt Nam.", result.content)
        self.assertIn("00:00:00,000 -->", result.content)
        self.assertEqual(result.cue_count, 2)
        self.assertEqual(result.timing, "estimated")

    def test_actual_srt_uses_speech_then_pause(self):
        result = build_srt(self.segments, actual=True)
        self.assertIn("00:00:00,000 --> 00:00:02,000", result.content)
        self.assertIn("00:00:02,500 --> 00:00:05,500", result.content)
        self.assertAlmostEqual(result.duration, 6.3)

    def test_split_is_labelled_estimated(self):
        long = [{"text": "Một câu phụ đề dài " * 20, "speed": 1, "pause_after": 0, "speech_duration": 10}]
        result = build_srt(long, actual=True, split_long=True, max_line_chars=20, max_lines=2)
        self.assertGreater(result.cue_count, 1)
        self.assertEqual(result.timing, "actual-segment-subcue-estimated")


class StorageTests(unittest.TestCase):
    def test_id_validation_and_trash_restore(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "audio"
            trash = Path(temp) / "trash"
            task = root / "012345abcdef"
            task.mkdir(parents=True)
            (task / "chunk_0.wav").write_bytes(b"wave")
            (task / "tts_task_manifest.json").write_text(json.dumps({
                "task_id": task.name, "voice_id": "minhquang", "status": "done", "chunks": [{}]
            }), encoding="utf-8")
            self.assertEqual(directory_size(task), sum(p.stat().st_size for p in task.iterdir()))
            self.assertEqual(len(list_tasks(root, "active")), 1)
            move_task(root, trash, task.name)
            self.assertFalse(task.exists())
            self.assertEqual(len(list_tasks(trash, "trash")), 1)
            move_task(trash, root, task.name)
            self.assertTrue(task.exists())
            with self.assertRaises(ValueError):
                safe_task_path(root, "../../models")


if __name__ == "__main__":
    unittest.main()

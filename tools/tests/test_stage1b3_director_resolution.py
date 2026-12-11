import os
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import v2_director as director  # noqa: E402


class DirectorResolutionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.original_projects = director.PROJECTS
        director.PROJECTS = self.tmp.name
        self.addCleanup(self._restore_projects)

    def _restore_projects(self):
        director.PROJECTS = self.original_projects

    def _create(self, ident, orientation, width, height, fps=30):
        return director.create_project({
            'id': ident,
            'orientation': orientation,
            'resolution': {'width': width, 'height': height},
            'fps': fps,
        })

    def test_landscape_1280x720_is_accepted(self):
        project, error = self._create('s1b3_landscape_720p', 'landscape', 1280, 720)
        self.assertIsNone(error)
        self.assertEqual(project['resolution'], {'width': 1280, 'height': 720})
        self.assertTrue(os.path.isfile(director.project_file('s1b3_landscape_720p')))

    def test_existing_supported_resolutions_remain(self):
        portrait, portrait_error = self._create('s1b3_portrait_1080p', 'vertical', 1080, 1920)
        landscape, landscape_error = self._create('s1b3_landscape_1080p', 'landscape', 1920, 1080)
        self.assertIsNone(portrait_error)
        self.assertIsNone(landscape_error)
        self.assertEqual(portrait['resolution'], {'width': 1080, 'height': 1920})
        self.assertEqual(landscape['resolution'], {'width': 1920, 'height': 1080})

    def test_1280x720_vertical_is_rejected(self):
        project, error = self._create('s1b3_vertical_720p', 'vertical', 1280, 720)
        self.assertIsNone(project)
        self.assertIn('orientation', error)
        self.assertFalse(os.path.exists(director.project_file('s1b3_vertical_720p')))

    def test_other_landscape_resolution_is_rejected(self):
        project, error = self._create('s1b3_landscape_1440p', 'landscape', 2560, 1440)
        self.assertIsNone(project)
        self.assertIn('resolution', error)

    def test_non_30_fps_is_rejected(self):
        project, error = self._create('s1b3_landscape_60fps', 'landscape', 1280, 720, fps=60)
        self.assertIsNone(project)
        self.assertIn('fps', error)

    def test_malformed_resolution_is_rejected_without_exception(self):
        project, error = director.create_project({
            'id': 's1b3_malformed_resolution',
            'orientation': 'landscape',
            'resolution': {'width': [1280], 'height': 720},
            'fps': 30,
        })
        self.assertIsNone(project)
        self.assertIn('resolution', error)


if __name__ == '__main__':
    unittest.main()

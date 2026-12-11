import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from path_manager import PathManager, _validate_run_id  # noqa: E402


def _snapshot_tree(root: Path):
    items = []
    if not root.exists():
        return items
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        try:
            st = p.stat()
            items.append((rel, p.is_dir(), st.st_size, st.st_mtime_ns))
        except OSError:
            items.append((rel, p.is_dir(), None, None))
    return items


class PathManagerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repo_root = Path(__file__).resolve().parents[2]

    def expected_dev_mutable(self, root: Path):
        return {
            "projects_root": root / "v2" / "projects",
            "projects_trash_root": root / "v2" / "projects" / ".trash",
            "director_projects_root": root / "v2" / "data" / "director" / "projects",
            "scene_compositions_root": root / "v2" / "scenes",
            "scene_audio_root": root / "v2" / "scenes" / "audio",
            "render_root": root / "v2" / "render",
            "render_director_root": root / "v2" / "render" / "director",
            "render_jobs_root": root / "v2" / "render" / "jobs",
            "output_root": root / "v2" / "output",
            "voice_data_root": root / "modules" / "voice" / "data",
            "voice_audio_root": root / "modules" / "voice" / "data" / "audio",
            "voice_trash_root": root / "modules" / "voice" / "data" / "trash",
            "voice_preview_cache_root": root / "modules" / "voice" / "data" / "audio" / "_preview",
            "voice_cache_root": root / "modules" / "voice" / "data" / "cache",
            "voice_hf_cache_root": root / "modules" / "voice" / "data" / "huggingface",
            "voice_custom_dict_root": root / "modules" / "voice" / "data" / "custom_dict",
            "voice_settings_file": root / "modules" / "voice" / "data" / "settings.json",
            "voice_registry_file": root / "modules" / "voice" / "registry" / "voices.json",
            "voice_logs_root": root / "modules" / "voice" / "logs",
            "run_root": root / "run",
            "voice_worker_state_file": root / "run" / "voice-service.json",
            "voice_worker_log_file": root / "run" / "voice.log",
            "projects_lock_file": root / "v2" / "projects" / ".m5-projects.lock",
        }

    def expected_immutable(self, root: Path):
        return {
            "source_project_root": root,
            "source_characters_dir": root / "characters",
            "source_runtime_dir": root / "runtime",
            "source_actions_dir": root / "actions",
            "source_presets_dir": root / "presets",
            "source_scenes_dir": root / "v2" / "scenes",
            "source_configs_dir": root / "configs",
            "source_static_configs_dir": root / "v2" / "data",
            "source_voice_models_dir": root / "modules" / "voice" / "models",
            "source_voice_module_dir": root / "modules" / "voice",
            "source_vendor_dir": root / "vendor",
            "source_tools_dir": root / "tools",
        }

    def assert_no_fs_mutation(self, roots, before):
        for root in roots:
            self.assertEqual(before[str(root)], _snapshot_tree(root))

    def test_import_safety_no_side_effects(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            project = tmp / "proj"
            qa = tmp / "qa"
            project.mkdir()
            qa.mkdir()
            before_project = _snapshot_tree(project)
            before_qa = _snapshot_tree(qa)
            code = (
                "import sys; sys.path.insert(0, r'%s'); "
                "import path_manager; print(path_manager.SCHEMA_VERSION)"
                % (str(TOOLS_DIR))
            )
            r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("ams-path-manager/1", r.stdout)
            self.assertEqual(before_project, _snapshot_tree(project))
            self.assertEqual(before_qa, _snapshot_tree(qa))

    def test_default_root_resolution_matches_current_structure(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            before = _snapshot_tree(tmp)
            pm = PathManager.for_development(str(self.repo_root))
            self.assertEqual(pm.roots.mode, "development")
            for key, expected in self.expected_dev_mutable(self.repo_root).items():
                self.assertEqual(Path(pm.get(key)), expected.resolve(), key)
            for key, expected in self.expected_immutable(self.repo_root).items():
                self.assertEqual(Path(pm.get(key)), expected.resolve(), key)
            self.assertEqual(Path(pm.get("projects_root")), (self.repo_root / "v2" / "projects").resolve())
            self.assertEqual(Path(pm.get("scene_compositions_root")), (self.repo_root / "v2" / "scenes").resolve())
            self.assertEqual(Path(pm.get("voice_audio_root")), (self.repo_root / "modules" / "voice" / "data" / "audio").resolve())
            self.assertEqual(before, _snapshot_tree(tmp))

    def test_different_drive_compatibility(self):
        samples = [Path(r"C:\AMS-Test"), Path(r"D:\AMS-Test"), Path(r"E:\AMS-Test")]
        for root in samples:
            pm = PathManager.for_development(str(root))
            self.assertEqual(Path(pm.get("projects_root")), (root / "v2" / "projects").resolve())
            self.assertEqual(Path(pm.get("output_root")), (root / "v2" / "output").resolve())
            self.assertEqual(Path(pm.get("voice_data_root")), (root / "modules" / "voice" / "data").resolve())
            self.assertTrue(str(pm.get("projects_root")).lower().startswith(str(root.resolve()).lower()))

    def test_working_directory_independence(self):
        with tempfile.TemporaryDirectory() as td:
            cwd1 = Path(td) / "a"
            cwd2 = Path(td) / "b"
            cwd1.mkdir()
            cwd2.mkdir()
            old = os.getcwd()
            try:
                os.chdir(cwd1)
                p1 = PathManager.for_development(str(self.repo_root)).describe()
                os.chdir(cwd2)
                p2 = PathManager.for_development(str(self.repo_root)).describe()
            finally:
                os.chdir(old)
            self.assertEqual(p1, p2)

    def test_qa_root_containment(self):
        with tempfile.TemporaryDirectory() as td:
            qa_base = Path(td) / "qa-root"
            qa_base.mkdir()
            before_qa = _snapshot_tree(qa_base)
            before_repo = _snapshot_tree(self.repo_root / "docs" / "qa" / "stage-c1-path-manager")
            pm = PathManager.for_qa(str(self.repo_root), str(qa_base), "run_20261206_100000")
            qa_run = (qa_base / "run_20261206_100000").resolve()
            for key, value in pm.roots.mutable.items():
                vp = Path(value)
                self.assertEqual(os.path.commonpath([str(vp), str(qa_run)]), str(qa_run), key)
            for key, value in pm.roots.immutable.items():
                self.assertTrue(Path(value).is_relative_to(self.repo_root.resolve()), key)
            self.assert_no_fs_mutation([qa_base, self.repo_root / "docs" / "qa" / "stage-c1-path-manager"], {
                str(qa_base): before_qa,
                str(self.repo_root / "docs" / "qa" / "stage-c1-path-manager"): before_repo,
            })

    def test_run_id_validation(self):
        bad = ["..", "../escape", "..\\escape", "/abs", "C:/abs", "C:\\abs", "\\\\server\\share", "", "a/b", "a\\b", ".", "foo..bar/../x", " name", "name "]
        for run_id in bad:
            with self.assertRaises(ValueError, msg=repr(run_id)):
                _validate_run_id(run_id)
        for run_id in ["run_001", "20261206-100000", "qa.run-01", "A1_b-2.c"]:
            self.assertEqual(_validate_run_id(run_id), run_id)

    def test_production_root_separation(self):
        with tempfile.TemporaryDirectory() as td:
            qa_base = Path(td) / "qa"
            qa_base.mkdir()
            pm = PathManager.for_qa(str(self.repo_root), str(qa_base), "case1")
            dev = PathManager.for_development(str(self.repo_root))
            for key, qa_value in pm.roots.mutable.items():
                prod = Path(dev.get(key)).resolve()
                qa = Path(qa_value).resolve()
                self.assertNotEqual(qa, prod, key)
                # Different drives => commonpath raises ValueError, which means no containment.
                try:
                    common_qa_prod = os.path.commonpath([str(qa), str(prod)])
                except ValueError:
                    common_qa_prod = None
                try:
                    common_prod_qa = os.path.commonpath([str(prod), str(qa)])
                except ValueError:
                    common_prod_qa = None
                self.assertNotEqual(common_qa_prod, str(prod), key)
                self.assertNotEqual(common_prod_qa, str(qa), key)

    def test_symlink_canonical_path_safety(self):
        if not hasattr(os, "symlink"):
            self.skipTest("SKIPPED_ENVIRONMENT_LIMITATION: os.symlink unavailable")
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            real_qa = base / "real_qa"
            outside = base / "outside"
            real_qa.mkdir()
            outside.mkdir()
            link = base / "qa_link"
            try:
                os.symlink(str(real_qa), str(link), target_is_directory=True)
            except (OSError, NotImplementedError) as e:
                self.skipTest(f"SKIPPED_ENVIRONMENT_LIMITATION: cannot create symlink ({e})")
            pm = PathManager.for_qa(str(self.repo_root), str(link), "run1")
            qa_run = Path(pm.get("projects_root")).resolve()
            self.assertTrue(str(qa_run).startswith(str(real_qa.resolve())))
            with self.assertRaises(ValueError):
                PathManager.for_qa(str(self.repo_root), str(link), "../outside")

    def test_fail_closed_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as td:
            qa_base = Path(td) / "qa"
            qa_base.mkdir()
            with self.assertRaises(ValueError):
                PathManager.for_qa(str(self.repo_root), "", "run1")
            with self.assertRaises(ValueError):
                PathManager.for_qa(str(self.repo_root), str(qa_base), "../x")
            with self.assertRaises(ValueError):
                PathManager.for_qa("", str(qa_base), "run1")
            with self.assertRaises(ValueError):
                PathManager.for_qa(str(self.repo_root), str(self.repo_root / "tmp_qa"), "run1")

    def test_no_filesystem_mutation_during_resolution_and_validation(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            qa_base = base / "qa"
            qa_base.mkdir()
            watch = [qa_base, base]
            before = {str(p): _snapshot_tree(p) for p in watch}
            pm = PathManager.for_qa(str(self.repo_root), str(qa_base), "run_immutable")
            pm.validate_layout()
            pm.assert_isolated()
            pm.describe()
            for key in list(pm.roots.mutable.keys())[:5]:
                pm.get(key)
            self.assert_no_fs_mutation(watch, before)
            self.assertFalse((qa_base / "run_immutable").exists())


if __name__ == "__main__":
    unittest.main()

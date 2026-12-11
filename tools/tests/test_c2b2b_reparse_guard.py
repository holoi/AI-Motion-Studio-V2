import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
STORAGE_DIR = REPO / "modules" / "voice" / "taogiongdoc"
if str(STORAGE_DIR) not in sys.path:
    sys.path.insert(0, str(STORAGE_DIR))

import storage  # noqa: E402


def _mklink_junction(link: Path, target: Path):
    # Real Windows junction
    proc = subprocess.run(
        ["cmd.exe", "/c", "mklink", "/J", str(link), str(target)],
        capture_output=True, text=True
    )
    return proc


def _can_create_symlink(tmp: Path):
    a = tmp / "sl_target"
    b = tmp / "sl_link"
    a.mkdir()
    try:
        b.symlink_to(a, target_is_directory=True)
        ok = b.exists() or b.is_symlink()
        try:
            if b.is_symlink():
                b.unlink()
            elif b.exists():
                b.rmdir()
        except Exception:
            pass
        return ok, None
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"
    finally:
        try:
            if a.exists():
                shutil.rmtree(a)
        except Exception:
            pass


def _remove_link_or_dir(path: Path):
    if not path.exists() and not path.is_symlink():
        return
    # junction/symlink: remove link itself, never rmtree target
    try:
        if path.is_symlink() or (hasattr(path, 'is_junction') and path.is_junction()):
            # On Windows junctions, rmdir/unlink removes the reparse point.
            try:
                path.unlink()
            except Exception:
                os.rmdir(path)
            return
    except Exception:
        pass
    # also detect reparse attr
    try:
        st = os.lstat(path)
        attrs = getattr(st, 'st_file_attributes', 0)
        if attrs & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0):
            try:
                path.unlink()
            except Exception:
                os.rmdir(path)
            return
    except Exception:
        pass
    if path.is_dir():
        shutil.rmtree(path)
    else:
        path.unlink()


class ReparseGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmpbase = Path(tempfile.mkdtemp(prefix='c2b2b_reparse_'))
        self.addCleanup(self._cleanup)

    def _cleanup(self):
        # remove links/junctions first
        if not self.tmpbase.exists():
            return
        for p in sorted(self.tmpbase.rglob('*'), key=lambda x: len(str(x)), reverse=True):
            try:
                if p.is_symlink() or (hasattr(p, 'is_junction') and p.is_junction()):
                    _remove_link_or_dir(p)
                    continue
                try:
                    st = os.lstat(p)
                    attrs = getattr(st, 'st_file_attributes', 0)
                    if attrs & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0):
                        _remove_link_or_dir(p)
                except Exception:
                    pass
            except Exception:
                pass
        shutil.rmtree(self.tmpbase, ignore_errors=True)

    def test_A_normal_directory(self):
        root = self.tmpbase / 'trash'; root.mkdir()
        tid = 'aaaa1111bbbb'
        d = root / tid; d.mkdir()
        (d / 'sentinel.txt').write_text('OK', encoding='utf-8')
        (d / 'tts_task_manifest.json').write_text(json.dumps({'task_id': tid, 'display_name': 'ok'}), encoding='utf-8')
        got = storage.safe_task_path(root, tid)
        self.assertEqual(got.parent, root.resolve())
        self.assertEqual(got.name, tid)
        self.assertTrue(got.is_dir())
        items = storage.list_tasks(root, 'trash')
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['task_id'], tid)
        # sentinel unchanged
        self.assertEqual((d / 'sentinel.txt').read_text(encoding='utf-8'), 'OK')

    def test_B_junction_sibling_rejected_and_no_wrong_target_delete_move(self):
        root = self.tmpbase / 'trash'; root.mkdir()
        a = 'aaaa2222bbbb'  # junction
        b = 'bbbb2222cccc'  # real
        bdir = root / b; bdir.mkdir()
        (bdir / 'sentinel.txt').write_text('B_SENTINEL', encoding='utf-8')
        (bdir / 'tts_task_manifest.json').write_text('{"task_id":"%s"}' % b, encoding='utf-8')
        aj = root / a
        proc = _mklink_junction(aj, bdir)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(aj.exists())

        # safe_task_path must reject A
        with self.assertRaises(ValueError):
            storage.safe_task_path(root, a)
        # B still accepted
        got_b = storage.safe_task_path(root, b)
        self.assertEqual(got_b.name, b)

        # list_tasks must not expose A
        items = storage.list_tasks(root, 'trash')
        ids = [i['task_id'] for i in items]
        self.assertIn(b, ids)
        self.assertNotIn(a, ids)

        # permanent-delete style operation must not rmtree B when asked to delete A
        real_rmtree = shutil.rmtree
        calls = []
        def spy_rmtree(path, *args, **kwargs):
            calls.append(str(Path(path).resolve()))
            return real_rmtree(path, *args, **kwargs)
        with mock.patch('shutil.rmtree', side_effect=spy_rmtree):
            with self.assertRaises(ValueError):
                # emulate safe_task_path + rmtree
                target = storage.safe_task_path(root, a)
                shutil.rmtree(target)
        # B must be intact
        self.assertTrue((bdir / 'sentinel.txt').exists())
        self.assertEqual((bdir / 'sentinel.txt').read_text(encoding='utf-8'), 'B_SENTINEL')
        # no rmtree called on B
        b_resolved = str(bdir.resolve())
        self.assertNotIn(b_resolved, calls)

        # restore/move source junction must be rejected and not move B
        dst = self.tmpbase / 'active'; dst.mkdir()
        real_move = shutil.move
        move_calls = []
        def spy_move(src, dstp, *args, **kwargs):
            move_calls.append((str(Path(src).resolve()), str(dstp)))
            return real_move(src, dstp, *args, **kwargs)
        with mock.patch('shutil.move', side_effect=spy_move):
            with self.assertRaises(ValueError):
                storage.move_task(root, dst, a)
        self.assertTrue((bdir / 'sentinel.txt').exists())
        self.assertFalse((dst / a).exists())
        self.assertFalse((dst / b).exists())
        # no move of B
        for src_c, _ in move_calls:
            self.assertNotEqual(src_c, b_resolved)

        # cleanup-select-A must not delete B
        calls2 = []
        def spy_rmtree2(path, *args, **kwargs):
            calls2.append(str(Path(path).resolve()))
            return real_rmtree(path, *args, **kwargs)
        with mock.patch('shutil.rmtree', side_effect=spy_rmtree2):
            # simulate cleanup selected task id A
            try:
                target = storage.safe_task_path(root, a)
                shutil.rmtree(target)
            except ValueError:
                pass
        self.assertTrue((bdir / 'sentinel.txt').exists())
        self.assertNotIn(b_resolved, calls2)

    def test_C_junction_outside_root_rejected(self):
        root = self.tmpbase / 'trash'; root.mkdir()
        outside = self.tmpbase / 'outside'; outside.mkdir()
        (outside / 'sentinel.txt').write_text('OUTSIDE', encoding='utf-8')
        a = 'cccc3333dddd'
        aj = root / a
        proc = _mklink_junction(aj, outside)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        with self.assertRaises(ValueError):
            storage.safe_task_path(root, a)
        self.assertTrue((outside / 'sentinel.txt').exists())
        self.assertEqual((outside / 'sentinel.txt').read_text('utf-8'), 'OUTSIDE')

    def test_D_symlink_sibling_and_outside(self):
        root = self.tmpbase / 'trash'; root.mkdir()
        probe = self.tmpbase / 'permprobe'
        probe.mkdir(exist_ok=True)
        can, reason = _can_create_symlink(probe)
        if not can:
            self.skipTest(f"symlink not creatable in this environment: {reason}")
        # sibling
        b = 'dddd4444eeee'
        bdir = root / b; bdir.mkdir(); (bdir/'sentinel.txt').write_text('B', encoding='utf-8')
        a = 'eeee5555ffff'
        al = root / a
        al.symlink_to(bdir, target_is_directory=True)
        with self.assertRaises(ValueError):
            storage.safe_task_path(root, a)
        self.assertTrue((bdir/'sentinel.txt').exists())
        # outside
        outside = self.tmpbase / 'outside2'; outside.mkdir(); (outside/'s.txt').write_text('X', encoding='utf-8')
        a2 = 'ffff6666aaaa'
        al2 = root / a2
        al2.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(ValueError):
            storage.safe_task_path(root, a2)
        self.assertTrue((outside/'s.txt').exists())

    def test_E_destination_nonexistent_allowed_existing_junction_rejected(self):
        src = self.tmpbase / 'src'; dst = self.tmpbase / 'dst'
        src.mkdir(); dst.mkdir()
        tid = 'a1b2c3d4e5f6'
        sdir = src / tid; sdir.mkdir(); (sdir/'sentinel.txt').write_text('S', encoding='utf-8')
        # destination not existing is allowed
        moved = storage.move_task(src, dst, tid)
        self.assertTrue((dst/tid/'sentinel.txt').exists())
        # now destination exists as junction -> must be rejected
        src2 = self.tmpbase / 'src2'; dst2 = self.tmpbase / 'dst2'; src2.mkdir(); dst2.mkdir()
        tid2 = 'b2c3d4e5f6a1'
        s2 = src2/tid2; s2.mkdir(); (s2/'sentinel.txt').write_text('S2', encoding='utf-8')
        outside = self.tmpbase / 'outside3'; outside.mkdir(); (outside/'keep.txt').write_text('KEEP', encoding='utf-8')
        dj = dst2 / tid2
        proc = _mklink_junction(dj, outside)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        with self.assertRaises((ValueError, FileExistsError)):
            storage.move_task(src2, dst2, tid2)
        # source should remain (move must not happen)
        self.assertTrue((s2/'sentinel.txt').exists())
        self.assertTrue((outside/'keep.txt').exists())

    def test_F_cleanup_all_does_not_duplicate_or_delete_wrong_target_via_junction(self):
        root = self.tmpbase / 'trash'; root.mkdir()
        a = '112233445566'  # junction
        b = '223344556677'  # real
        bdir = root / b; bdir.mkdir(); (bdir/'sentinel.txt').write_text('B', encoding='utf-8')
        aj = root / a
        proc = _mklink_junction(aj, bdir)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

        # emulate cleanup all: iterate dirs, validate, collect targets
        targets = []
        invalid = []
        for task_dir in root.iterdir():
            if not task_dir.is_dir() and not (hasattr(task_dir,'is_junction') and task_dir.is_junction()):
                # include junctions too (is_dir() may be true) - but we must detect
                pass
            try:
                tid = storage.valid_task_id(task_dir.name)
            except ValueError:
                continue
            try:
                targets.append(storage.safe_task_path(root, tid))
            except ValueError:
                invalid.append(tid)
        # A must be invalid; B valid once
        self.assertIn(a, invalid)
        self.assertEqual([t.name for t in targets], [b])
        self.assertEqual(len(targets), 1)

        # executing cleanup on selected safe targets should delete B only once and never via A
        deleted = []
        real_rmtree = shutil.rmtree
        def spy(path, *a, **k):
            deleted.append(str(Path(path).resolve()))
            return real_rmtree(path, *a, **k)
        with mock.patch('shutil.rmtree', side_effect=spy):
            for item in targets:
                shutil.rmtree(item)
        self.assertEqual(deleted.count(str(bdir.resolve())), 1)
        self.assertFalse(bdir.exists())
        # junction A may remain as dangling/broken reparse point after B is deleted.
        # Critical assertion: only B was passed to rmtree once; A was never resolved/deleted as B.
        self.assertTrue((root/a).exists() or not (root/a).exists())  # no crash / state is observable
        # and B is gone
        self.assertFalse(bdir.exists())

    def test_G_restore_move_task_real(self):
        src = self.tmpbase / 'src'; dst = self.tmpbase / 'dst'; src.mkdir(); dst.mkdir()
        # normal
        tid='aa11bb22cc33'
        s=src/tid; s.mkdir(); (s/'sentinel.txt').write_text('OK', encoding='utf-8')
        storage.move_task(src,dst,tid)
        self.assertTrue((dst/tid/'sentinel.txt').exists())
        self.assertFalse(s.exists())

        # junction sibling source rejected
        src2 = self.tmpbase/'src2'; dst2=self.tmpbase/'dst2'; src2.mkdir(); dst2.mkdir()
        a='bb22cc33dd44'; b='cc33dd44ee55'
        bdir=src2/b; bdir.mkdir(); (bdir/'sentinel.txt').write_text('BSAFE', encoding='utf-8')
        aj=src2/a
        proc=_mklink_junction(aj,bdir)
        self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
        with self.assertRaises(ValueError):
            storage.move_task(src2,dst2,a)
        # B remains at source with sentinel intact
        self.assertTrue((bdir/'sentinel.txt').exists())
        self.assertEqual((bdir/'sentinel.txt').read_text(encoding='utf-8'),'BSAFE')
        # no destination created as A from B content
        self.assertFalse((dst2/a).exists())


if __name__ == '__main__':
    unittest.main()

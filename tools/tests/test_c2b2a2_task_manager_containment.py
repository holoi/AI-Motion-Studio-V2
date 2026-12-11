import json
import os
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BACKEND = REPO / "modules" / "voice" / "backend"
TOOLS = REPO / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))


def _run_py(code: str, env_extra: dict, args=None, timeout=60):
    env = os.environ.copy()
    env.update(env_extra)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    cmd = [sys.executable, "-c", code] + (args or [])
    r = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True, env=env, timeout=timeout)
    return r


def _qa_env(qa_root: Path, run_id="run1"):
    return {
        "AMS_PATH_MODE": "qa",
        "AMS_QA_ROOT": str(qa_root),
        "AMS_QA_RUN_ID": run_id,
        "PYTHONPATH": os.pathsep.join([str(BACKEND), str(TOOLS), os.environ.get("PYTHONPATH", "")]),
    }


def _snapshot(root: Path):
    items = []
    if not root.exists():
        return items
    for p in sorted(root.rglob("*")):
        try:
            st = p.stat()
            items.append((p.relative_to(root).as_posix(), p.is_dir(), st.st_size))
        except OSError:
            items.append((p.relative_to(root).as_posix(), p.is_dir(), None))
    return items


IMPORT_SHIM = r"""
import sys, types, os, json, asyncio
for mod in ['onnxruntime','numpy','soundfile','pydub','piper','piper.config','tts_quality_checker']:
    if mod not in sys.modules:
        m = types.ModuleType(mod)
        if mod == 'numpy':
            m.ndarray = object
            m.zeros = lambda *a, **k: None
            m.array = lambda *a, **k: None
        if mod == 'pydub':
            class _Seg:
                @staticmethod
                def from_wav(*a,**k): return _Seg()
                @staticmethod
                def from_file(*a,**k): return _Seg()
                @staticmethod
                def silent(*a,**k): return _Seg()
                def export(self,*a,**k): return None
                def __add__(self,o): return self
                def __len__(self): return 0
                def set_frame_rate(self,*a,**k): return self
                def set_channels(self,*a,**k): return self
                def set_sample_width(self,*a,**k): return self
                def __getitem__(self,k): return self
                @property
                def raw_data(self): return b''
                @property
                def frame_rate(self): return 22050
                def _spawn(self,*a,**k): return self
            m.AudioSegment = _Seg
        if mod == 'piper':
            m.PiperVoice = object
            m.PiperConfig = object
        if mod == 'piper.config':
            class _Enum:
                ESPEAK='espeak'
            m.PhonemeType = _Enum
            m.SynthesisConfig = object
        if mod == 'tts_quality_checker':
            m._WAV_RE = __import__('re').compile(r'^chunk_(\d+)\.wav$')
        sys.modules[mod] = m
sys.path.insert(0, r'{backend}')
sys.path.insert(0, r'{tools}')
""".replace('{backend}', str(BACKEND)).replace('{tools}', str(TOOLS))


class TaskManagerContainmentTests(unittest.TestCase):
    def test_dev_path_compat_valid_task(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / 'qa'; qa_root.mkdir()
            code = IMPORT_SHIM + r"""
import asyncio, os
from pathlib import Path
from config import OUTPUT_DIR
from tts_engine import TaskManager
async def main():
    tm = TaskManager()
    tid = '0123456789ab'
    p = tm._manifest_path(tid)
    expected = (Path(OUTPUT_DIR) / tid / 'tts_task_manifest.json').resolve()
    print(str(p.resolve() == expected))
    print(p.name)
asyncio.run(main())
"""
            r = _run_py(code, _qa_env(qa_root))
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            self.assertIn('True', r.stdout)
            self.assertIn('tts_task_manifest.json', r.stdout)

    def test_qa_manifest_path_under_qa_run_root(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / 'qa'; qa_root.mkdir()
            code = IMPORT_SHIM + r"""
import asyncio, os
from pathlib import Path
from config import OUTPUT_DIR
from tts_engine import TaskManager
async def main():
    tm = TaskManager()
    tid = '0123456789ab'
    p = tm._manifest_path(tid).resolve()
    qa_run = (Path(os.environ['AMS_QA_ROOT']) / os.environ['AMS_QA_RUN_ID']).resolve()
    out = Path(OUTPUT_DIR).resolve()
    print(str(out).startswith(str(qa_run)))
    print(str(p).startswith(str(qa_run)))
    print(out.name)
asyncio.run(main())
"""
            r = _run_py(code, _qa_env(qa_root))
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            lines = [l.strip() for l in r.stdout.splitlines() if l.strip()]
            self.assertEqual(lines[:3], ['True','True','audio'])

    def test_invalid_task_ids_rejected_no_state_mutation(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / 'qa'; qa_root.mkdir()
            bad = ['../x','..\\x','/abs','C:\\x','\\\\srv\\share\\x','a/../../b','ABCDEF123456','short','','0123456789ab/../x']
            code = IMPORT_SHIM + r"""
import asyncio, json, sys
from tts_engine import TaskManager
bad = json.loads(sys.argv[1])
async def main():
    tm = TaskManager()
    tm._tasks['0123456789ab'] = {'task_id':'0123456789ab','chunks':[]}
    before = json.dumps(tm._tasks, sort_keys=True)
    results = {}
    for tid in bad:
        for op_name in ['_manifest_path','get','update','update_chunk','set_chunk_audio','set_chunk_audio_with_quality','set_chunk_error','recalc_progress','set_chunks','reset']:
            try:
                if op_name == '_manifest_path': tm._manifest_path(tid)
                elif op_name == 'get': await tm.get(tid)
                elif op_name == 'update': await tm.update(tid, status='x')
                elif op_name == 'update_chunk': await tm.update_chunk(tid, 0, status='x')
                elif op_name == 'set_chunk_audio': await tm.set_chunk_audio(tid, 0, 'p', 1.0)
                elif op_name == 'set_chunk_audio_with_quality': await tm.set_chunk_audio_with_quality(tid, 0, 'p', 1.0, {'status':'ok','issues':[],'metrics':{},'can_export':True,'should_recommend_retry':False})
                elif op_name == 'set_chunk_error': await tm.set_chunk_error(tid, 0, 'e')
                elif op_name == 'recalc_progress': await tm.recalc_progress(tid)
                elif op_name == 'set_chunks': await tm.set_chunks(tid, [])
                elif op_name == 'reset': await tm.reset(tid)
                results.setdefault(tid, {})[op_name] = 'NO_ERROR'
            except Exception as e:
                results.setdefault(tid, {})[op_name] = type(e).__name__
    after = json.dumps(tm._tasks, sort_keys=True)
    print(json.dumps({'state_unchanged':before==after,'results':results}))
asyncio.run(main())
"""
            r = _run_py(code, _qa_env(qa_root), args=[json.dumps(bad)])
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            payload = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertTrue(payload['state_unchanged'])
            for tid, ops in payload['results'].items():
                for op, res in ops.items():
                    self.assertIn(res, ('TaskPathError','ValueError'), (tid, op, res))

    def test_invalid_id_no_fs_side_effects(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / 'qa'; qa_root.mkdir()
            outside = Path(td) / 'outside'; outside.mkdir()
            (outside / 'keep.txt').write_text('x', encoding='utf-8')
            before = _snapshot(outside)
            code = IMPORT_SHIM + r"""
import asyncio
from tts_engine import TaskManager
async def main():
    tm = TaskManager()
    bad = '../outside/0123456789ab'
    for fn in ['get','update','reset','set_chunks']:
        try:
            if fn=='get': await tm.get(bad)
            elif fn=='update': await tm.update(bad, status='x')
            elif fn=='reset': await tm.reset(bad)
            elif fn=='set_chunks': await tm.set_chunks(bad, [])
        except Exception:
            pass
    print('ok')
asyncio.run(main())
"""
            r = _run_py(code, _qa_env(qa_root))
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            self.assertEqual(before, _snapshot(outside))

    def test_valid_create_get_update_persist_under_qa_root(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / 'qa'; qa_root.mkdir()
            code = IMPORT_SHIM + r"""
import asyncio, os, json
from pathlib import Path
from config import OUTPUT_DIR
from tts_engine import TaskManager
async def main():
    tm = TaskManager()
    tid = await tm.create('hello','piper','v1')
    t = await tm.get(tid)
    await tm.update(tid, status='processing')
    t2 = await tm.get(tid)
    manifest = (Path(OUTPUT_DIR) / tid / 'tts_task_manifest.json')
    qa_run = (Path(os.environ['AMS_QA_ROOT']) / os.environ['AMS_QA_RUN_ID']).resolve()
    print(tid)
    print(manifest.exists())
    print(str(manifest.resolve()).startswith(str(qa_run)))
    print(t2['status'])
asyncio.run(main())
"""
            r = _run_py(code, _qa_env(qa_root))
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            lines = [l.strip() for l in r.stdout.splitlines() if l.strip()]
            self.assertRegex(lines[0], r'^[0-9a-f]{12}$')
            self.assertEqual(lines[1], 'True')
            self.assertEqual(lines[2], 'True')
            self.assertEqual(lines[3], 'processing')

    def test_restore_wav_backslash_traversal_not_accepted(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / 'qa'; qa_root.mkdir()
            code = IMPORT_SHIM + r"""
import asyncio, os, json
from pathlib import Path
from config import OUTPUT_DIR
from tts_engine import TaskManager
async def main():
    tm = TaskManager()
    tid = '0123456789ab'
    task_dir = Path(OUTPUT_DIR) / tid
    task_dir.mkdir(parents=True, exist_ok=True)
    outside = Path(OUTPUT_DIR) / 'outside.wav'
    outside.write_bytes(b'RIFFxxxx')
    manifest = {'schema_version':1,'task_id':tid,'status':'paused','chunks':[{'status':'done','audio_path':'/tts/download_file?path=0123456789ab/..\\outside.wav','duration':1.0,'pause_after':0.0}]}
    (task_dir / 'tts_task_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    restored = await tm.get(tid)
    chunk = restored['chunks'][0]
    print(chunk['status'])
    print(chunk.get('audio_path'))
    print(outside.exists())
asyncio.run(main())
"""
            r = _run_py(code, _qa_env(qa_root))
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            lines = [l.strip() for l in r.stdout.splitlines() if l.strip()]
            self.assertEqual(lines[0], 'pending')
            self.assertEqual(lines[1], 'None')
            self.assertEqual(lines[2], 'True')

    def test_symlink_escape_rejected_if_possible(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / 'qa'; qa_root.mkdir()
            outside = Path(td) / 'outside'; outside.mkdir()
            (outside / 'tts_task_manifest.json').write_text('{"task_id":"0123456789ab","chunks":[]}', encoding='utf-8')
            code = IMPORT_SHIM + r"""
import asyncio, os, subprocess
from pathlib import Path
from config import OUTPUT_DIR
from tts_engine import TaskManager
outside = Path(os.environ['TEST_OUTSIDE'])
async def main():
    tm = TaskManager()
    tid = '0123456789ab'
    task_dir = Path(OUTPUT_DIR) / tid
    task_dir.parent.mkdir(parents=True, exist_ok=True)
    created = False
    try:
        p = subprocess.run(['cmd','/c','mklink','/J',str(task_dir),str(outside)], capture_output=True, text=True)
        created = p.returncode == 0 and task_dir.exists()
    except Exception:
        created = False
    if not created:
        try:
            task_dir.symlink_to(outside, target_is_directory=True)
            created = task_dir.exists()
        except Exception:
            created = False
    if not created:
        print('SKIP_NO_LINK')
        return
    try:
        tm._manifest_path(tid)
        print('NO_ERROR')
    except Exception as e:
        print(type(e).__name__)
asyncio.run(main())
"""
            env = _qa_env(qa_root); env['TEST_OUTSIDE'] = str(outside)
            r = _run_py(code, env)
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            out = r.stdout.strip().splitlines()[-1]
            self.assertIn(out, ('TaskPathError','SKIP_NO_LINK'))


if __name__ == '__main__':
    unittest.main()

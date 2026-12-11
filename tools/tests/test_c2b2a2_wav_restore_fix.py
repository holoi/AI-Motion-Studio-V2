import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BACKEND = REPO / "modules" / "voice" / "backend"
TOOLS = REPO / "tools"


def _run_py(code: str, env_extra: dict, args=None, timeout=60):
    env = os.environ.copy()
    env.update(env_extra)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    cmd = [sys.executable, "-c", code] + (args or [])
    return subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True, env=env, timeout=timeout)


def _qa_env(qa_root: Path, run_id="run1"):
    return {
        "AMS_PATH_MODE": "qa",
        "AMS_QA_ROOT": str(qa_root),
        "AMS_QA_RUN_ID": run_id,
        "PYTHONPATH": os.pathsep.join([str(BACKEND), str(TOOLS), os.environ.get("PYTHONPATH", "" )]),
    }


IMPORT_SHIM = r"""
import sys, types, os, json, asyncio
for mod in ['onnxruntime','numpy','soundfile','pydub','piper','piper.config','tts_quality_checker']:
    if mod not in sys.modules:
        m = types.ModuleType(mod)
        if mod == 'numpy':
            m.ndarray = object; m.zeros=lambda *a,**k:None; m.array=lambda *a,**k:None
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
            m.AudioSegment=_Seg
        if mod == 'piper':
            m.PiperVoice=object; m.PiperConfig=object
        if mod == 'piper.config':
            class _E: ESPEAK='espeak'
            m.PhonemeType=_E; m.SynthesisConfig=object
        if mod=='tts_quality_checker':
            m._WAV_RE=__import__('re').compile(r'^chunk_(\d+)\.wav$')
        sys.modules[mod]=m
sys.path.insert(0, r'{backend}')
sys.path.insert(0, r'{tools}')
""".replace('{backend}', str(BACKEND)).replace('{tools}', str(TOOLS))


class WavRestoreFixTests(unittest.TestCase):
    def test_valid_current_format_and_plain_basename_policy(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / 'qa'; qa_root.mkdir()
            code = IMPORT_SHIM + r"""
import asyncio, json, os
from pathlib import Path
from config import OUTPUT_DIR
from tts_engine import TaskManager
async def main():
    tm = TaskManager()
    tid='0123456789ab'
    td = Path(OUTPUT_DIR)/tid
    td.mkdir(parents=True, exist_ok=True)
    (td/'chunk_0.wav').write_bytes(b'RIFF legit')
    # valid producer format
    manifest={'schema_version':2,'task_id':tid,'status':'paused','chunks':[{'status':'done','audio_path':f'/tts/download_file?path={tid}/chunk_0.wav','duration':1.0,'pause_after':0.0,'pause_baked_in':False,'speech_duration':1.0}]}
    (td/'tts_task_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    restored = await tm.get(tid)
    # plain basename (legacy? not producer-verified) must NOT be accepted as done reference
    manifest2={'schema_version':2,'task_id':tid,'status':'paused','chunks':[{'status':'done','audio_path':'chunk_0.wav','duration':1.0,'pause_after':0.0,'pause_baked_in':False,'speech_duration':1.0}]}
    (td/'tts_task_manifest.json').write_text(json.dumps(manifest2), encoding='utf-8')
    tm._tasks.pop(tid,None)
    restored2 = await tm.get(tid)
    print(json.dumps({
        'valid': restored['chunks'][0],
        'plain': restored2['chunks'][0],
    }))
asyncio.run(main())
"""
            r = _run_py(code, _qa_env(qa_root))
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            obj = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertEqual(obj['valid']['status'], 'done')
            self.assertIn('/tts/download_file?path=0123456789ab/chunk_0.wav', obj['valid']['audio_path'])
            # plain basename is not an evidenced producer format -> fail closed (missing)
            self.assertEqual(obj['plain']['status'], 'pending')
            self.assertIsNone(obj['plain']['audio_path'])

    def test_invalid_references_rejected_no_alias(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / 'qa'; qa_root.mkdir()
            code = IMPORT_SHIM + r"""
import asyncio, json
from pathlib import Path
from config import OUTPUT_DIR
from tts_engine import TaskManager
async def main():
    tm = TaskManager()
    tid='0123456789ab'
    td = Path(OUTPUT_DIR)/tid
    td.mkdir(parents=True, exist_ok=True)
    (td/'chunk_0.wav').write_bytes(b'RIFF legit')
    outside = Path(OUTPUT_DIR).parent/'outside'
    outside.mkdir(parents=True, exist_ok=True)
    (outside/'chunk_0.wav').write_bytes(b'RIFF outside')
    sib = Path(OUTPUT_DIR)/'bbbbbbbbbbbb'
    sib.mkdir(parents=True, exist_ok=True)
    (sib/'chunk_0.wav').write_bytes(b'RIFF sib')
    cases = {
        'traversal_forward': f'/tts/download_file?path={tid}/../outside/chunk_0.wav',
        'traversal_backslash': f'/tts/download_file?path={tid}/..\\outside\\chunk_0.wav',
        'absolute_posix': '/etc/passwd',
        'absolute_windows': str((outside/'chunk_0.wav').resolve()),
        'unc': '\\\\server\\share\\chunk_0.wav',
        'sibling_task': f'/tts/download_file?path=bbbbbbbbbbbb/chunk_0.wav',
        'sibling_traversal': f'/tts/download_file?path={tid}/../bbbbbbbbbbbb/chunk_0.wav',
        'query_traversal': f'/tts/download_file?path={tid}%2F..%2Foutside%2Fchunk_0.wav',
        'double_query': f'/tts/download_file?path={tid}/chunk_0.wav&path={tid}/../outside/chunk_0.wav',
        'empty': '',
        'malformed_scheme': f'file:///tts/download_file?path={tid}/chunk_0.wav',
        'wrong_endpoint': f'/tts/other?path={tid}/chunk_0.wav',
    }
    results={}
    for name, audio_path in cases.items():
        manifest={'schema_version':2,'task_id':tid,'status':'paused','chunks':[{'status':'done','audio_path':audio_path,'duration':1.0,'pause_after':0.0,'pause_baked_in':False,'speech_duration':1.0}]}
        (td/'tts_task_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
        tm._tasks.pop(tid,None)
        restored = await tm.get(tid)
        ch=restored['chunks'][0]
        results[name]={'status':ch.get('status'),'audio_path':ch.get('audio_path')}
    print(json.dumps(results))
asyncio.run(main())
"""
            r = _run_py(code, _qa_env(qa_root))
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            results = json.loads(r.stdout.strip().splitlines()[-1])
            for name, obj in results.items():
                self.assertEqual(obj['status'], 'pending', name)
                self.assertIsNone(obj['audio_path'], name)

    def test_basename_alias_regression_task_a_internal_file_not_used(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / 'qa'; qa_root.mkdir()
            code = IMPORT_SHIM + r"""
import asyncio, json
from pathlib import Path
from config import OUTPUT_DIR
from tts_engine import TaskManager
async def main():
    tm = TaskManager()
    tid='0123456789ab'
    td = Path(OUTPUT_DIR)/tid
    td.mkdir(parents=True, exist_ok=True)
    (td/'chunk_0.wav').write_bytes(b'RIFF legit')  # same basename exists inside task
    outside = Path(OUTPUT_DIR).parent/'outside'
    outside.mkdir(parents=True, exist_ok=True)
    (outside/'chunk_0.wav').write_bytes(b'RIFF outside')
    # malicious/traversal reference should NOT alias to internal file
    manifest={'schema_version':2,'task_id':tid,'status':'paused','chunks':[{'status':'done','audio_path':f'/tts/download_file?path={tid}/../outside/chunk_0.wav','duration':1.0,'pause_after':0.0,'pause_baked_in':False,'speech_duration':1.0}]}
    (td/'tts_task_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    restored = await tm.get(tid)
    ch=restored['chunks'][0]
    print(json.dumps({'status':ch.get('status'),'audio_path':ch.get('audio_path'),'internal_bytes':(td/'chunk_0.wav').read_bytes().decode(),'outside_bytes':(outside/'chunk_0.wav').read_bytes().decode()}))
asyncio.run(main())
"""
            r = _run_py(code, _qa_env(qa_root))
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            obj = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertEqual(obj['status'], 'pending')
            self.assertIsNone(obj['audio_path'])
            self.assertEqual(obj['internal_bytes'], 'RIFF legit')
            self.assertEqual(obj['outside_bytes'], 'RIFF outside')

    def test_query_percent_encoded_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td) / 'qa'; qa_root.mkdir()
            code = IMPORT_SHIM + r"""
import asyncio, json
from pathlib import Path
from config import OUTPUT_DIR
from tts_engine import TaskManager
async def main():
    tm = TaskManager()
    tid='0123456789ab'
    td = Path(OUTPUT_DIR)/tid
    td.mkdir(parents=True, exist_ok=True)
    (td/'chunk_0.wav').write_bytes(b'RIFF legit')
    outside = Path(OUTPUT_DIR).parent/'outside'
    outside.mkdir(parents=True, exist_ok=True)
    (outside/'chunk_0.wav').write_bytes(b'RIFF outside')
    # encoded traversal in query value
    manifest={'schema_version':2,'task_id':tid,'status':'paused','chunks':[{'status':'done','audio_path':'/tts/download_file?path=0123456789ab%2f..%2foutside%2fchunk_0.wav','duration':1.0,'pause_after':0.0,'pause_baked_in':False,'speech_duration':1.0}]}
    (td/'tts_task_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    restored = await tm.get(tid)
    ch=restored['chunks'][0]
    print(json.dumps({'status':ch.get('status'),'audio_path':ch.get('audio_path')}))
asyncio.run(main())
"""
            r = _run_py(code, _qa_env(qa_root))
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            obj = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertEqual(obj['status'], 'pending')
            self.assertIsNone(obj['audio_path'])


if __name__ == '__main__':
    unittest.main()

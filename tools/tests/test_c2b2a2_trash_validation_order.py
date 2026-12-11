import ast
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MAIN = REPO / 'modules' / 'voice' / 'backend' / 'main.py'


class TrashValidationOrderTests(unittest.TestCase):
    def test_trash_validates_before_task_manager_get_static(self):
        src = MAIN.read_text(encoding='utf-8')
        tree = ast.parse(src)
        fn = None
        for node in ast.walk(tree):
            if isinstance(node, (ast.AsyncFunctionDef, ast.FunctionDef)) and node.name == 'trash_library_task':
                fn = node
                break
        self.assertIsNotNone(fn, 'trash_library_task not found')
        calls = []
        class V(ast.NodeVisitor):
            def visit_Call(self, node):
                name = None
                if isinstance(node.func, ast.Attribute):
                    if isinstance(node.func.value, ast.Name) and node.func.value.id == 'task_manager' and node.func.attr == 'get':
                        name = 'task_manager.get'
                    elif isinstance(node.func.value, ast.Name) and node.func.value.id == 'task_manager' and node.func.attr == 'reset':
                        name = 'task_manager.reset'
                elif isinstance(node.func, ast.Name):
                    if node.func.id == '_task_id_or_400':
                        name = '_task_id_or_400'
                    elif node.func.id == 'move_task':
                        name = 'move_task'
                if name:
                    calls.append((node.lineno, name))
                self.generic_visit(node)
        V().visit(fn)
        names = [n for _,n in calls]
        self.assertIn('_task_id_or_400', names)
        self.assertIn('task_manager.get', names)
        self.assertIn('move_task', names)
        self.assertLess(names.index('_task_id_or_400'), names.index('task_manager.get'))
        self.assertLess(names.index('task_manager.get'), names.index('move_task'))
        self.assertLess(names.index('move_task'), names.index('task_manager.reset'))

    def test_trash_invalid_id_rejected_before_task_manager_get_runtime_seam(self):
        code = r'''
import sys, types, asyncio, json, os
for mod in ['onnxruntime','numpy','soundfile','pydub','piper','piper.config','tts_quality_checker']:
    if mod not in sys.modules:
        m=types.ModuleType(mod)
        if mod == 'numpy':
            m.ndarray = object; m.zeros=lambda *a,**k:None; m.array=lambda *a,**k:None
        if mod=='pydub':
            class S:
                @staticmethod
                def from_wav(*a,**k): return S()
                @staticmethod
                def from_file(*a,**k): return S()
                @staticmethod
                def silent(*a,**k): return S()
                def export(self,*a,**k): return None
                def __add__(self,o): return self
            m.AudioSegment=S
        if mod == 'piper':
            m.PiperVoice = object
            m.PiperConfig = object
        if mod == 'piper.config':
            class _E: ESPEAK='espeak'
            m.PhonemeType=_E; m.SynthesisConfig=object
        if mod=='tts_quality_checker':
            m._WAV_RE=__import__('re').compile(r'^chunk_(\d+)\.wav$')
        sys.modules[mod]=m
backend=r'BACKEND'
tools=r'TOOLS'
from pathlib import Path as _Path; voice_root=str(_Path(backend).parent)
sys.path.insert(0, backend); sys.path.insert(0, tools); sys.path.insert(0, voice_root)
from tts_engine import TaskManager
from backend_paths import resolve_task_dir
from taogiongdoc.storage import move_task

async def main():
    tm = TaskManager()
    called={'get':0,'reset':0}
    real_get = tm.get
    real_reset = tm.reset
    async def tracked_get(task_id):
        called['get']+=1
        return await real_get(task_id)
    async def tracked_reset(task_id):
        called['reset']+=1
        return await real_reset(task_id)
    tm.get = tracked_get; tm.reset = tracked_reset
    async def trash_like_endpoint(task_id):
        # mirrors fixed endpoint order
        try:
            resolve_task_dir(__import__('config').OUTPUT_DIR, task_id)
        except Exception as exc:
            raise ValueError(str(exc))
        task = await tm.get(task_id)
        _, target = move_task(__import__('config').OUTPUT_DIR, __import__('config').OUTPUT_DIR.parent/'trash', task_id)
        await tm.reset(task_id)
        return target
    bad='../../etc/passwd'
    try:
        await trash_like_endpoint(bad)
        print(json.dumps({'raised':False,'called':called}))
    except Exception as e:
        print(json.dumps({'raised':True,'type':type(e).__name__,'called':called}))
asyncio.run(main())
'''
        code = code.replace('BACKEND', str(REPO/'modules'/'voice'/'backend')).replace('TOOLS', str(REPO/'tools'))
        with tempfile.TemporaryDirectory() as td:
            qa_root = Path(td)/'qa'; qa_root.mkdir()
            env = os.environ.copy()
            env.update({'AMS_PATH_MODE':'qa','AMS_QA_ROOT':str(qa_root),'AMS_QA_RUN_ID':'run1','PYTHONDONTWRITEBYTECODE':'1'})
            r = subprocess.run([sys.executable,'-c',code], cwd=str(REPO), capture_output=True, text=True, env=env, timeout=60)
            self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
            payload = json.loads(r.stdout.strip().splitlines()[-1])
            self.assertTrue(payload['raised'])
            self.assertEqual(payload['called']['get'], 0)
            self.assertEqual(payload['called']['reset'], 0)


if __name__ == '__main__':
    unittest.main()

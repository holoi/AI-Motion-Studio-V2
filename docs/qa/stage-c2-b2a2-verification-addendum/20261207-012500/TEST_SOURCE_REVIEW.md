# C2-B2A2 Test Source Review

Read-only review of actual test files used by C2-B2A2 implementation evidence.

## Files
- `tools/tests/test_c2b2a2_task_manager_containment.py` (13034 bytes)
- `tools/tests/test_c2b2a2_trash_validation_order.py` (5672 bytes)

## What tests actually do
- Both tests use temp QA root (`AMS_PATH_MODE=qa`, temp `AMS_QA_ROOT`, `AMS_QA_RUN_ID=run1`).
- Both run in subprocess (`sys.executable -c`) with `PYTHONDONTWRITEBYTECODE=1` and controlled PYTHONPATH.
- Heavy deps (`onnxruntime`, `pydub`, `piper`, `numpy`, etc.) are stubbed so `tts_engine` can import without loading models.
- No `main.py` import. No worker start. No port 8130. No TTS generation. No production path.

## Containment test assertions (real)
- T1 valid 12-hex ID resolves manifest under OUTPUT_DIR and name is `tts_task_manifest.json`.
- T2 QA manifest/output resolve under temp QA run root (not production).
- T3 invalid IDs (`../x`, `..\x`, absolute, drive, UNC, mixed traversal, uppercase, short, empty) rejected for all TaskManager public methods; in-memory state unchanged.
- T4 invalid ID causes no filesystem side effects in an outside temp dir.
- T5 valid create/get/update persists manifest under QA root; status update persists.
- T6 restore with backslash traversal in `audio_path` is not accepted: chunk becomes pending, audio_path None; outside file still exists untouched.
- T7 symlink/junction escape: creates junction/symlink when possible; expects TaskPathError. Allows `SKIP_NO_LINK` only when link cannot be created.

## Trash validation-order assertions (real)
- TR1 static AST: `trash_library_task` contains `_task_id_or_400` before `task_manager.get` before `move_task` before `task_manager.reset`.
- TR2 runtime seam: emulates fixed endpoint order (validate/resolve task_id, then get, then move_task, then reset) using real TaskManager/move_task with QA temp env; invalid id raises before tracked get/reset (call counts remain 0).
- Limitation: TR2 is an endpoint-order seam, not importing/executing FastAPI route from main.py (avoids side effects).

## Evidence mismatch noted
- TR2 seam validates order using `resolve_task_dir` + same move_task call pattern; actual endpoint uses `_task_id_or_400()` (which also validates via TaskManager path contract). Function names differ but validation-before-get ordering is equivalent for the tested invalid-id case.

## Real source excerpts

### tools/tests/test_c2b2a2_task_manager_containment.py (selected)
```python
1: import json
2: import os
3: import stat
4: import subprocess
5: import sys
6: import tempfile
7: import textwrap
8: import unittest
9: from pathlib import Path
10: 
11: REPO = Path(__file__).resolve().parents[2]
12: BACKEND = REPO / "modules" / "voice" / "backend"
13: TOOLS = REPO / "tools"
14: if str(TOOLS) not in sys.path:
15:     sys.path.insert(0, str(TOOLS))
16: 
17: 
18: def _run_py(code: str, env_extra: dict, args=None, timeout=60):
19:     env = os.environ.copy()
20:     env.update(env_extra)
21:     env["PYTHONDONTWRITEBYTECODE"] = "1"
22:     cmd = [sys.executable, "-c", code] + (args or [])
23:     r = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True, env=env, timeout=timeout)
24:     return r
25: 
26: 
27: def _qa_env(qa_root: Path, run_id="run1"):
28:     return {
29:         "AMS_PATH_MODE": "qa",
30:         "AMS_QA_ROOT": str(qa_root),
31:         "AMS_QA_RUN_ID": run_id,
32:         "PYTHONPATH": os.pathsep.join([str(BACKEND), str(TOOLS), os.environ.get("PYTHONPATH", "")]),
33:     }
34: 
35: 
36: def _snapshot(root: Path):
37:     items = []
38:     if not root.exists():
39:         return items
40:     for p in sorted(root.rglob("*")):
41:         try:
42:             st = p.stat()
43:             items.append((p.relative_to(root).as_posix(), p.is_dir(), st.st_size))
44:         except OSError:
45:             items.append((p.relative_to(root).as_posix(), p.is_dir(), None))
46:     return items
47: 
48: 
49: IMPORT_SHIM = r"""
50: import sys, types, os, json, asyncio
51: for mod in ['onnxruntime','numpy','soundfile','pydub','piper','piper.config','tts_quality_checker']:
52:     if mod not in sys.modules:
53:         m = types.ModuleType(mod)
54:         if mod == 'numpy':
55:             m.ndarray = object
56:             m.zeros = lambda *a, **k: None
57:             m.array = lambda *a, **k: None
58:         if mod == 'pydub':
59:             class _Seg:
60:                 @staticmethod
61:                 def from_wav(*a,**k): return _Seg()
62:                 @staticmethod
63:                 def from_file(*a,**k): return _Seg()
64:                 @staticmethod
65:                 def silent(*a,**k): return _Seg()
66:                 def export(self,*a,**k): return None
67:                 def __add__(self,o): return self
68:                 def __len__(self): return 0
69:                 def set_frame_rate(self,*a,**k): return self
70:                 def set_channels(self,*a,**k): return self
71:                 def set_sample_width(self,*a,**k): return self
72:                 def __getitem__(self,k): return self
73:                 @property
74:                 def raw_data(self): return b''
75:                 @property
76:                 def frame_rate(self): return 22050
77:                 def _spawn(self,*a,**k): return self
78:             m.AudioSegment = _Seg
79:         if mod == 'piper':
80:             m.PiperVoice = object
81:             m.PiperConfig = object
82:         if mod == 'piper.config':
83:             class _Enum:
84:                 ESPEAK='espeak'
85:             m.PhonemeType = _Enum
86:             m.SynthesisConfig = object
87:         if mod == 'tts_quality_checker':
88:             m._WAV_RE = __import__('re').compile(r'^chunk_(\d+)\.wav$')
89:         sys.modules[mod] = m
90: sys.path.insert(0, r'{backend}')
91: sys.path.insert(0, r'{tools}')
92: """.replace('{backend}', str(BACKEND)).replace('{tools}', str(TOOLS))
93: 
94: 
95: class TaskManagerContainmentTests(unittest.TestCase):
96:     def test_dev_path_compat_valid_task(self):
97:         with tempfile.TemporaryDirectory() as td:
98:             qa_root = Path(td) / 'qa'; qa_root.mkdir()
99:             code = IMPORT_SHIM + r"""
100: import asyncio, os
101: from pathlib import Path
102: from config import OUTPUT_DIR
103: from tts_engine import TaskManager
104: async def main():
105:     tm = TaskManager()
106:     tid = '0123456789ab'
107:     p = tm._manifest_path(tid)
108:     expected = (Path(OUTPUT_DIR) / tid / 'tts_task_manifest.json').resolve()
109:     print(str(p.resolve() == expected))
110:     print(p.name)
111: asyncio.run(main())
112: """
113:             r = _run_py(code, _qa_env(qa_root))
114:             self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
115:             self.assertIn('True', r.stdout)
116:             self.assertIn('tts_task_manifest.json', r.stdout)
117: 
118:     def test_qa_manifest_path_under_qa_run_root(self):
119:         with tempfile.TemporaryDirectory() as td:
120:             qa_root = Path(td) / 'qa'; qa_root.mkdir()
```
```python
170:                 results.setdefault(tid, {})[op_name] = type(e).__name__
171:     after = json.dumps(tm._tasks, sort_keys=True)
172:     print(json.dumps({'state_unchanged':before==after,'results':results}))
173: asyncio.run(main())
174: """
175:             r = _run_py(code, _qa_env(qa_root), args=[json.dumps(bad)])
176:             self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
177:             payload = json.loads(r.stdout.strip().splitlines()[-1])
178:             self.assertTrue(payload['state_unchanged'])
179:             for tid, ops in payload['results'].items():
180:                 for op, res in ops.items():
181:                     self.assertIn(res, ('TaskPathError','ValueError'), (tid, op, res))
182: 
183:     def test_invalid_id_no_fs_side_effects(self):
184:         with tempfile.TemporaryDirectory() as td:
185:             qa_root = Path(td) / 'qa'; qa_root.mkdir()
186:             outside = Path(td) / 'outside'; outside.mkdir()
187:             (outside / 'keep.txt').write_text('x', encoding='utf-8')
188:             before = _snapshot(outside)
189:             code = IMPORT_SHIM + r"""
190: import asyncio
191: from tts_engine import TaskManager
192: async def main():
193:     tm = TaskManager()
194:     bad = '../outside/0123456789ab'
195:     for fn in ['get','update','reset','set_chunks']:
196:         try:
197:             if fn=='get': await tm.get(bad)
198:             elif fn=='update': await tm.update(bad, status='x')
199:             elif fn=='reset': await tm.reset(bad)
200:             elif fn=='set_chunks': await tm.set_chunks(bad, [])
201:         except Exception:
202:             pass
203:     print('ok')
204: asyncio.run(main())
205: """
206:             r = _run_py(code, _qa_env(qa_root))
207:             self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
208:             self.assertEqual(before, _snapshot(outside))
209: 
210:     def test_valid_create_get_update_persist_under_qa_root(self):
211:         with tempfile.TemporaryDirectory() as td:
212:             qa_root = Path(td) / 'qa'; qa_root.mkdir()
213:             code = IMPORT_SHIM + r"""
214: import asyncio, os, json
215: from pathlib import Path
216: from config import OUTPUT_DIR
217: from tts_engine import TaskManager
218: async def main():
219:     tm = TaskManager()
220:     tid = await tm.create('hello','piper','v1')
221:     t = await tm.get(tid)
222:     await tm.update(tid, status='processing')
223:     t2 = await tm.get(tid)
224:     manifest = (Path(OUTPUT_DIR) / tid / 'tts_task_manifest.json')
225:     qa_run = (Path(os.environ['AMS_QA_ROOT']) / os.environ['AMS_QA_RUN_ID']).resolve()
226:     print(tid)
227:     print(manifest.exists())
228:     print(str(manifest.resolve()).startswith(str(qa_run)))
229:     print(t2['status'])
230: asyncio.run(main())
231: """
232:             r = _run_py(code, _qa_env(qa_root))
233:             self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
234:             lines = [l.strip() for l in r.stdout.splitlines() if l.strip()]
235:             self.assertRegex(lines[0], r'^[0-9a-f]{12}$')
236:             self.assertEqual(lines[1], 'True')
237:             self.assertEqual(lines[2], 'True')
238:             self.assertEqual(lines[3], 'processing')
239: 
240:     def test_restore_wav_backslash_traversal_not_accepted(self):
241:         with tempfile.TemporaryDirectory() as td:
242:             qa_root = Path(td) / 'qa'; qa_root.mkdir()
243:             code = IMPORT_SHIM + r"""
244: import asyncio, os, json
245: from pathlib import Path
246: from config import OUTPUT_DIR
247: from tts_engine import TaskManager
248: async def main():
249:     tm = TaskManager()
250:     tid = '0123456789ab'
251:     task_dir = Path(OUTPUT_DIR) / tid
252:     task_dir.mkdir(parents=True, exist_ok=True)
253:     outside = Path(OUTPUT_DIR) / 'outside.wav'
254:     outside.write_bytes(b'RIFFxxxx')
255:     manifest = {'schema_version':1,'task_id':tid,'status':'paused','chunks':[{'status':'done','audio_path':'/tts/download_file?path=0123456789ab/..\\outside.wav','duration':1.0,'pause_after':0.0}]}
256:     (task_dir / 'tts_task_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
257:     restored = await tm.get(tid)
258:     chunk = restored['chunks'][0]
259:     print(chunk['status'])
260:     print(chunk.get('audio_path'))
261:     print(outside.exists())
262: asyncio.run(main())
263: """
264:             r = _run_py(code, _qa_env(qa_root))
265:             self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
266:             lines = [l.strip() for l in r.stdout.splitlines() if l.strip()]
267:             self.assertEqual(lines[0], 'pending')
268:             self.assertEqual(lines[1], 'None')
269:             self.assertEqual(lines[2], 'True')
270: 
271:     def test_symlink_escape_rejected_if_possible(self):
272:         with tempfile.TemporaryDirectory() as td:
273:             qa_root = Path(td) / 'qa'; qa_root.mkdir()
274:             outside = Path(td) / 'outside'; outside.mkdir()
275:             (outside / 'tts_task_manifest.json').write_text('{"task_id":"0123456789ab","chunks":[]}', encoding='utf-8')
276:             code = IMPORT_SHIM + r"""
277: import asyncio, os, subprocess
278: from pathlib import Path
279: from config import OUTPUT_DIR
280: from tts_engine import TaskManager
281: outside = Path(os.environ['TEST_OUTSIDE'])
282: async def main():
283:     tm = TaskManager()
284:     tid = '0123456789ab'
285:     task_dir = Path(OUTPUT_DIR) / tid
286:     task_dir.parent.mkdir(parents=True, exist_ok=True)
287:     created = False
288:     try:
289:         p = subprocess.run(['cmd','/c','mklink','/J',str(task_dir),str(outside)], capture_output=True, text=True)
290:         created = p.returncode == 0 and task_dir.exists()
```

### tools/tests/test_c2b2a2_trash_validation_order.py (full)
```python
1: import ast
2: import json
3: import os
4: import subprocess
5: import sys
6: import tempfile
7: import unittest
8: from pathlib import Path
9: 
10: REPO = Path(__file__).resolve().parents[2]
11: MAIN = REPO / 'modules' / 'voice' / 'backend' / 'main.py'
12: 
13: 
14: class TrashValidationOrderTests(unittest.TestCase):
15:     def test_trash_validates_before_task_manager_get_static(self):
16:         src = MAIN.read_text(encoding='utf-8')
17:         tree = ast.parse(src)
18:         fn = None
19:         for node in ast.walk(tree):
20:             if isinstance(node, (ast.AsyncFunctionDef, ast.FunctionDef)) and node.name == 'trash_library_task':
21:                 fn = node
22:                 break
23:         self.assertIsNotNone(fn, 'trash_library_task not found')
24:         calls = []
25:         class V(ast.NodeVisitor):
26:             def visit_Call(self, node):
27:                 name = None
28:                 if isinstance(node.func, ast.Attribute):
29:                     if isinstance(node.func.value, ast.Name) and node.func.value.id == 'task_manager' and node.func.attr == 'get':
30:                         name = 'task_manager.get'
31:                     elif isinstance(node.func.value, ast.Name) and node.func.value.id == 'task_manager' and node.func.attr == 'reset':
32:                         name = 'task_manager.reset'
33:                 elif isinstance(node.func, ast.Name):
34:                     if node.func.id == '_task_id_or_400':
35:                         name = '_task_id_or_400'
36:                     elif node.func.id == 'move_task':
37:                         name = 'move_task'
38:                 if name:
39:                     calls.append((node.lineno, name))
40:                 self.generic_visit(node)
41:         V().visit(fn)
42:         names = [n for _,n in calls]
43:         self.assertIn('_task_id_or_400', names)
44:         self.assertIn('task_manager.get', names)
45:         self.assertIn('move_task', names)
46:         self.assertLess(names.index('_task_id_or_400'), names.index('task_manager.get'))
47:         self.assertLess(names.index('task_manager.get'), names.index('move_task'))
48:         self.assertLess(names.index('move_task'), names.index('task_manager.reset'))
49: 
50:     def test_trash_invalid_id_rejected_before_task_manager_get_runtime_seam(self):
51:         code = r'''
52: import sys, types, asyncio, json, os
53: for mod in ['onnxruntime','numpy','soundfile','pydub','piper','piper.config','tts_quality_checker']:
54:     if mod not in sys.modules:
55:         m=types.ModuleType(mod)
56:         if mod == 'numpy':
57:             m.ndarray = object; m.zeros=lambda *a,**k:None; m.array=lambda *a,**k:None
58:         if mod=='pydub':
59:             class S:
60:                 @staticmethod
61:                 def from_wav(*a,**k): return S()
62:                 @staticmethod
63:                 def from_file(*a,**k): return S()
64:                 @staticmethod
65:                 def silent(*a,**k): return S()
66:                 def export(self,*a,**k): return None
67:                 def __add__(self,o): return self
68:             m.AudioSegment=S
69:         if mod == 'piper':
70:             m.PiperVoice = object
71:             m.PiperConfig = object
72:         if mod == 'piper.config':
73:             class _E: ESPEAK='espeak'
74:             m.PhonemeType=_E; m.SynthesisConfig=object
75:         if mod=='tts_quality_checker':
76:             m._WAV_RE=__import__('re').compile(r'^chunk_(\d+)\.wav$')
77:         sys.modules[mod]=m
78: backend=r'BACKEND'
79: tools=r'TOOLS'
80: from pathlib import Path as _Path; voice_root=str(_Path(backend).parent)
81: sys.path.insert(0, backend); sys.path.insert(0, tools); sys.path.insert(0, voice_root)
82: from tts_engine import TaskManager
83: from backend_paths import resolve_task_dir
84: from taogiongdoc.storage import move_task
85: 
86: async def main():
87:     tm = TaskManager()
88:     called={'get':0,'reset':0}
89:     real_get = tm.get
90:     real_reset = tm.reset
91:     async def tracked_get(task_id):
92:         called['get']+=1
93:         return await real_get(task_id)
94:     async def tracked_reset(task_id):
95:         called['reset']+=1
96:         return await real_reset(task_id)
97:     tm.get = tracked_get; tm.reset = tracked_reset
98:     async def trash_like_endpoint(task_id):
99:         # mirrors fixed endpoint order
100:         try:
101:             resolve_task_dir(__import__('config').OUTPUT_DIR, task_id)
102:         except Exception as exc:
103:             raise ValueError(str(exc))
104:         task = await tm.get(task_id)
105:         _, target = move_task(__import__('config').OUTPUT_DIR, __import__('config').OUTPUT_DIR.parent/'trash', task_id)
106:         await tm.reset(task_id)
107:         return target
108:     bad='../../etc/passwd'
109:     try:
110:         await trash_like_endpoint(bad)
111:         print(json.dumps({'raised':False,'called':called}))
112:     except Exception as e:
113:         print(json.dumps({'raised':True,'type':type(e).__name__,'called':called}))
114: asyncio.run(main())
115: '''
116:         code = code.replace('BACKEND', str(REPO/'modules'/'voice'/'backend')).replace('TOOLS', str(REPO/'tools'))
117:         with tempfile.TemporaryDirectory() as td:
118:             qa_root = Path(td)/'qa'; qa_root.mkdir()
119:             env = os.environ.copy()
120:             env.update({'AMS_PATH_MODE':'qa','AMS_QA_ROOT':str(qa_root),'AMS_QA_RUN_ID':'run1','PYTHONDONTWRITEBYTECODE':'1'})
121:             r = subprocess.run([sys.executable,'-c',code], cwd=str(REPO), capture_output=True, text=True, env=env, timeout=60)
122:             self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
123:             payload = json.loads(r.stdout.strip().splitlines()[-1])
124:             self.assertTrue(payload['raised'])
125:             self.assertEqual(payload['called']['get'], 0)
126:             self.assertEqual(payload['called']['reset'], 0)
127: 
128: 
129: if __name__ == '__main__':
130:     unittest.main()
```
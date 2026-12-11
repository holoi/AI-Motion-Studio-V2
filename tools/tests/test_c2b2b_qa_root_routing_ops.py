import json, os, subprocess, sys, tempfile, unittest, shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BACKEND = REPO / "modules" / "voice" / "backend"
TOOLS = REPO / "tools"

STUBS = r"""
import sys, types
for mod in ['onnxruntime','numpy','soundfile','pydub','piper','piper.config','tts_quality_checker','faster_whisper','ctranslate2','huggingface_hub','aiohttp','aiofiles','multipart','python_multipart']:
    if mod not in sys.modules: sys.modules[mod]=types.ModuleType(mod)
pydub=sys.modules['pydub']
class _Seg:
    @staticmethod
    def silent(*a,**k): return _Seg()
    @staticmethod
    def from_wav(*a,**k): return _Seg()
    @staticmethod
    def from_file(*a,**k): return _Seg()
    def export(self,*a,**k): return None
    def __add__(self,o): return self
    def __len__(self): return 0
    def __getitem__(self,k): return self
    def set_frame_rate(self,*a,**k): return self
    def set_channels(self,*a,**k): return self
    def set_sample_width(self,*a,**k): return self
    @property
    def raw_data(self): return b''
    @property
    def frame_rate(self): return 22050
    @property
    def dBFS(self): return -20
    def apply_gain(self,*a,**k): return self
    def _spawn(self,*a,**k): return self
pydub.AudioSegment=_Seg
pydub_silence=types.ModuleType('pydub.silence')
pydub_silence.detect_silence=lambda *a,**k: []
sys.modules['pydub.silence']=pydub_silence
pydub.silence=pydub_silence
qc=sys.modules.get('tts_quality_checker') or types.ModuleType('tts_quality_checker')
qc.evaluate_segment_quality=lambda *a,**k:{'status':'ok','issues':[],'metrics':{},'can_export':True,'should_recommend_retry':False}
qc._WAV_RE=__import__('re').compile(r'^chunk_(\d+)\.wav$')
sys.modules['tts_quality_checker']=qc
piper_mod=sys.modules.get('piper') or types.ModuleType('piper')
piper_mod.PiperVoice=object; piper_mod.PiperConfig=object
sys.modules['piper']=piper_mod
piper_cfg=sys.modules.get('piper.config') or types.ModuleType('piper.config')
class _PT: ESPEAK='espeak'
piper_cfg.PhonemeType=_PT; piper_cfg.SynthesisConfig=object
sys.modules['piper.config']=piper_cfg
for mod in ['fastapi','fastapi.responses','fastapi.middleware.cors','fastapi.staticfiles','pydantic']:
    if mod not in sys.modules: sys.modules[mod]=types.ModuleType(mod)
fastapi=sys.modules['fastapi']
class HTTPException(Exception):
    def __init__(self,status_code=500,detail=None): self.status_code=status_code; self.detail=detail
class FastAPI:
    def __init__(self,*a,**k): pass
    def middleware(self,*a,**k):
        def d(fn): return fn
        return d
    def add_middleware(self,*a,**k): return None
    def on_event(self,*a,**k):
        def d(fn): return fn
        return d
    def _route(self,*a,**k):
        def d(fn): return fn
        return d
    get=post=put=patch=delete=options=_route
    def mount(self,*a,**k): pass
fastapi.FastAPI=FastAPI; fastapi.HTTPException=HTTPException; fastapi.Query=lambda *a,**k:None; fastapi.Form=lambda *a,**k:None; fastapi.File=lambda *a,**k:None; fastapi.UploadFile=object
sys.modules['fastapi.responses'].FileResponse=object; sys.modules['fastapi.responses'].Response=object; sys.modules['fastapi.responses'].JSONResponse=object
sys.modules['fastapi.middleware.cors'].CORSMiddleware=object
sys.modules['fastapi.staticfiles'].StaticFiles=object
class BaseModel:
    def __init_subclass__(cls, **kw): pass
sys.modules['pydantic'].BaseModel=BaseModel
sys.modules['huggingface_hub'].HfApi=object
sys.modules['aiofiles'].open=lambda *a,**k: None
"""


def _run(code, env_extra, timeout=60):
    env=os.environ.copy(); env.update(env_extra); env['PYTHONDONTWRITEBYTECODE']='1'
    return subprocess.run([sys.executable,'-c',code], cwd=str(REPO), capture_output=True, text=True, env=env, timeout=timeout)


class QARootRoutingOpsTests(unittest.TestCase):
    def test_trash_cache_ops_use_qa_roots_and_keep_prod_sentinels(self):
        with tempfile.TemporaryDirectory() as td:
            td=Path(td)
            qa_root = td/'qa'; qa_root.mkdir()
            prod = td/'prod'
            prod_trash = prod/'data'/'trash'/'tasks'; prod_trash.mkdir(parents=True)
            prod_cache = prod/'data'/'cache'/'audio'; prod_cache.mkdir(parents=True)
            (prod_trash/'sentinel_task').mkdir(); (prod_trash/'sentinel_task'/'keep.txt').write_text('prod',encoding='utf-8')
            (prod_cache/'sentinel.bin').write_bytes(b'PROD')
            code = STUBS + r"""
import os, json, sys, asyncio, shutil
from pathlib import Path
sys.path.insert(0, r'{backend}')
sys.path.insert(0, r'{tools}')
import main
from taogiongdoc.storage import safe_task_path, move_task, write_display_name

qr = Path(os.environ['AMS_QA_ROOT']) / os.environ['AMS_QA_RUN_ID']
qa_trash = main.TRASH_DIR
qa_cache = main.CACHE_DIR
qa_audio_cache = main.AUDIO_CACHE_DIR
qa_out = main.OUTPUT_DIR
# assert qa roots
assert str(qa_trash.resolve()).startswith(str(qr.resolve()))
assert str(qa_audio_cache.resolve()).startswith(str(qr.resolve()))
assert qa_trash.name == 'tasks'
assert qa_audio_cache.name == 'audio'

# prepare QA active task
task_id='a1b2c3d4e5f6'
task_dir = qa_out / task_id
task_dir.mkdir(parents=True, exist_ok=True)
(task_dir/'final.mp3').write_bytes(b'qa-audio')
(task_dir/'tts_task_manifest.json').write_text('{"task_id":"%s"}'%task_id, encoding='utf-8')

# prepare QA trash task for restore
trash_id='b1b2c3d4e5f6'
trash_task = qa_trash / trash_id
trash_task.mkdir(parents=True, exist_ok=True)
(trash_task/'final.mp3').write_bytes(b'qa-trash')
(trash_task/'tts_task_manifest.json').write_text('{"task_id":"%s"}'%trash_id, encoding='utf-8')

# prepare QA audio cache
qa_audio_cache.mkdir(parents=True, exist_ok=True)
(qa_audio_cache/'cached.wav').write_bytes(b'qa-cache')
# also create non-audio sibling under cache root to ensure cleanup targets audio cache dir only
(qa_cache/'other.bin').write_bytes(b'keep-cache-root')

# storage snapshot reflects QA dirs only
snap = main._storage_snapshot()
res = {
 'snap_trash_ge_1': snap['trash_bytes'] > 0,
 'snap_cache_ge_1': snap['cache_bytes'] > 0,
 'snap_audio_bytes_ge_0': snap['audio_bytes'] >= 0,
 'snap_safe_cleanup_ge_trash': snap['safe_cleanup_bytes'] >= snap['trash_bytes'],
}
# move active -> trash (QA)
move_task(qa_out, qa_trash, task_id)
res['trashed_exists_in_qa_trash'] = (qa_trash/task_id).exists()
res['trashed_removed_from_qa_active'] = not (qa_out/task_id).exists()
# restore trash -> active (QA)
move_task(qa_trash, qa_out, trash_id)
res['restored_exists_in_qa_active'] = (qa_out/trash_id).exists()
res['restored_removed_from_qa_trash'] = not (qa_trash/trash_id).exists()
# restore should not overwrite existing
try:
    # create conflict
    (qa_trash/trash_id).mkdir(parents=True, exist_ok=True)
    (qa_out/trash_id/'marker.txt').write_text('x',encoding='utf-8')
    move_task(qa_trash, qa_out, trash_id)
    res['restore_overwrite_blocked']=False
except FileExistsError:
    res['restore_overwrite_blocked']=True
# permanent delete only QA trash
# put task back in trash
if (qa_out/task_id).exists():
    move_task(qa_out, qa_trash, task_id)
# delete via safe_task_path+rmtree pattern as endpoint does
target = safe_task_path(qa_trash, task_id)
assert target.exists()
shutil.rmtree(target)
res['perm_deleted_qa_trash'] = not (qa_trash/task_id).exists()
# cleanup audio cache: only qa_audio_cache files
# simulate cleanup_storage audio_cache branch behavior
candidates=[]
cache_audio = main.AUDIO_CACHE_DIR
if cache_audio.exists():
    candidates.extend(item for item in cache_audio.rglob('*') if item.is_file())
for item in candidates: item.unlink()
res['qa_audio_cache_file_deleted'] = not (qa_audio_cache/'cached.wav').exists()
res['qa_cache_root_other_kept'] = (qa_cache/'other.bin').exists()
# snapshot after cleanup
snap2 = main._storage_snapshot()
res['snap2_cache_counts_root'] = snap2['cache_bytes'] == (qa_cache/'other.bin').stat().st_size
print(json.dumps(res))
""".replace('{backend}', str(BACKEND)).replace('{tools}', str(TOOLS))
            env={
                'AMS_PATH_MODE':'qa','AMS_QA_ROOT':str(qa_root),'AMS_QA_RUN_ID':'run1',
                'PYTHONPATH': os.pathsep.join([str(BACKEND), str(TOOLS)]),
            }
            r=_run(code, env)
            self.assertEqual(r.returncode,0,r.stdout+'\n'+r.stderr)
            obj=json.loads([l for l in r.stdout.splitlines() if l.strip()][-1])
            self.assertTrue(obj['snap_trash_ge_1'])
            self.assertTrue(obj['snap_cache_ge_1'])
            self.assertTrue(obj['trashed_exists_in_qa_trash'])
            self.assertTrue(obj['trashed_removed_from_qa_active'])
            self.assertTrue(obj['restored_exists_in_qa_active'])
            self.assertTrue(obj['restored_removed_from_qa_trash'])
            self.assertTrue(obj['restore_overwrite_blocked'])
            self.assertTrue(obj['perm_deleted_qa_trash'])
            self.assertTrue(obj['qa_audio_cache_file_deleted'])
            self.assertTrue(obj['qa_cache_root_other_kept'])
            self.assertTrue(obj['snap2_cache_counts_root'])
            # production sentinels untouched
            self.assertEqual((prod_trash/'sentinel_task'/'keep.txt').read_text(encoding='utf-8'),'prod')
            self.assertEqual((prod_cache/'sentinel.bin').read_bytes(), b'PROD')

if __name__=='__main__':
    unittest.main()

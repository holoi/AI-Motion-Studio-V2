import importlib.util
import io
import sys
import types
from pathlib import Path

from pydub import AudioSegment
from pydub.generators import Sine


def load_main():
    root = Path(__file__).resolve().parents[2]
    # stub heavy deps not needed for trim helpers
    for mod in [
        'piper', 'piper.voice', 'faster_whisper', 'edge_tts', 'vieneu',
        'vietnormalizer', 'vietnormalizer.normalizer',
    ]:
        if mod not in sys.modules:
            sys.modules[mod] = types.ModuleType(mod)
    # minimal piper.voice stub
    pv = sys.modules.get('piper.voice')
    if pv is not None and not hasattr(pv, 'PiperVoice'):
        class _PV: pass
        pv.PiperVoice = _PV
        pv.SynthesisConfig = object
    # stub fastapi/pydantic/aiohttp/aiofiles/requests/huggingface_hub used at import
    for mod in ['fastapi','fastapi.responses','fastapi.middleware.cors','fastapi.staticfiles','aiohttp','aiofiles','huggingface_hub']:
        if mod not in sys.modules:
            sys.modules[mod] = types.ModuleType(mod)
    # minimal symbols
    fastapi = sys.modules['fastapi']
    if not hasattr(fastapi,'FastAPI'):
        class _X:
            def __init__(self,*a,**k): pass
            def add_middleware(self,*a,**k): pass
            def middleware(self,*a,**k): return lambda f:f
            def on_event(self,*a,**k): return lambda f:f
            def get(self,*a,**k): return lambda f:f
            def post(self,*a,**k): return lambda f:f
            def put(self,*a,**k): return lambda f:f
            def patch(self,*a,**k): return lambda f:f
            def delete(self,*a,**k): return lambda f:f
            def mount(self,*a,**k): pass
        fastapi.FastAPI = _X
        fastapi.HTTPException = Exception
        fastapi.Query = lambda *a,**k: None
        fastapi.Form = lambda *a,**k: None
        fastapi.File = lambda *a,**k: None
        fastapi.UploadFile = object
    resp = sys.modules['fastapi.responses']
    for n in ['FileResponse','Response','JSONResponse','StreamingResponse']:
        if not hasattr(resp,n): setattr(resp,n, object)
    cors = sys.modules['fastapi.middleware.cors']
    if not hasattr(cors,'CORSMiddleware'): cors.CORSMiddleware = object
    static = sys.modules['fastapi.staticfiles']
    if not hasattr(static,'StaticFiles'): static.StaticFiles = object
    hf = sys.modules['huggingface_hub']
    if not hasattr(hf,'HfApi'): hf.HfApi = object
    # pydantic
    if 'pydantic' not in sys.modules:
        pm = types.ModuleType('pydantic')
        class _BM:
            def __init__(self, **kw):
                for k,v in kw.items(): setattr(self,k,v)
        pm.BaseModel = _BM
        sys.modules['pydantic'] = pm
    # ensure backend imports
    backend = root / 'modules' / 'voice' / 'backend'
    sys.path.insert(0, str(backend))
    sys.path.insert(0, str(root / 'tools'))
    # import config first to set env defaults
    spec = importlib.util.spec_from_file_location('voice_backend_main_stage1b3', backend / 'main.py')
    mod = importlib.util.module_from_spec(spec)
    # avoid executing app startup side effects by not running; but spec loader executes module
    # Instead import functions by source-exec of selected defs.
    src = (backend / 'main.py').read_text(encoding='utf-8')
    # extract only helper defs
    import ast, textwrap
    tree = ast.parse(src)
    wanted = {'_trim_trailing_silence', '_export_chunk_audio', '_segment_audio_key'}
    parts = []
    # also need imports used
    prelude = """
import json, hashlib
from pathlib import Path
from pydub import AudioSegment
from pydub.silence import detect_silence
from config import (
    TTS_TRAILING_SILENCE_TRIM_ENABLED, TTS_TRAILING_SILENCE_TRIM_DB,
    TTS_TRAILING_SILENCE_MIN_MS, TTS_TRAILING_SILENCE_PAD_MS,
    TTS_TRAILING_SILENCE_MIN_SPEECH_MS, TTS_TRIM_VERSION,
)
def _load_pause_config():
    return {"enabled": True, "pauses": {".": 0.4, ",": 0.2, ";": 0.3, ":": 0.3, "?": 0.4, "!": 0.4, "linebreak": 0.6}}
"""
    parts.append(prelude)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in wanted:
            parts.append(ast.get_source_segment(src, node))
    ns = {}
    exec('\n\n'.join(parts), ns)
    return ns


def make_tone_with_trailing_silence(tone_ms=800, trail_ms=600, sr=22050):
    tone = Sine(440).to_audio_segment(duration=tone_ms).apply_gain(-6).set_frame_rate(sr).set_channels(1)
    sil = AudioSegment.silent(duration=trail_ms, frame_rate=sr).set_channels(1)
    return tone + sil


def test_trim_reduces_trailing_silence_keeps_pad():
    ns = load_main()
    audio = make_tone_with_trailing_silence(800, 600)
    processed, info = ns['_trim_trailing_silence'](audio)
    assert info['enabled'] is True
    assert info['trimmed'] is True
    assert info['detected_trailing_ms'] >= 550
    # keep ~120ms pad, so trimmed amount should be around 480ms
    assert 350 <= info['trimmed_ms'] <= 560
    assert abs(len(processed) - (len(audio) - info['trimmed_ms'])) <= 5
    # processed should still end near silence pad but be much shorter
    assert len(processed) < len(audio) - 300
    assert len(processed) >= 850  # tone + pad


def test_no_trim_when_no_trailing_silence():
    ns = load_main()
    audio = Sine(440).to_audio_segment(duration=700).apply_gain(-6).set_frame_rate(22050).set_channels(1)
    processed, info = ns['_trim_trailing_silence'](audio)
    assert info['trimmed'] is False
    assert len(processed) == len(audio)


def test_no_trim_when_trailing_shorter_than_pad_plus_min():
    ns = load_main()
    audio = make_tone_with_trailing_silence(800, 180)  # less than pad+min
    processed, info = ns['_trim_trailing_silence'](audio)
    assert info['trimmed'] is False
    assert info['reason'] == 'trailing_silence_below_threshold'
    assert len(processed) == len(audio)


def test_all_silence_fallback():
    ns = load_main()
    audio = AudioSegment.silent(duration=1000, frame_rate=22050).set_channels(1)
    processed, info = ns['_trim_trailing_silence'](audio)
    assert info['trimmed'] is False
    assert info['reason'] == 'all_silence'
    assert len(processed) == len(audio)


def test_export_keeps_raw_and_trimmed(tmp_path):
    ns = load_main()
    audio = make_tone_with_trailing_silence(800, 600)
    processed, merge_name, raw_name, info = ns['_export_chunk_audio'](audio, tmp_path, 0)
    raw = tmp_path / raw_name
    merged = tmp_path / merge_name
    assert raw.exists()
    assert merged.exists()
    assert raw_name == 'chunk_0.raw.wav'
    assert merge_name == 'chunk_0.wav'
    raw_seg = AudioSegment.from_file(raw)
    merged_seg = AudioSegment.from_file(merged)
    assert abs(len(raw_seg) - len(audio)) < 30
    assert len(merged_seg) < len(raw_seg) - 200
    assert info['trimmed'] is True


def test_cache_key_changes_when_trim_policy_changes():
    ns = load_main()
    k1 = ns['_segment_audio_key']('xin chao', 'minhquang', 1.0)
    k2 = ns['_segment_audio_key']('xin chao', 'minhquang', 1.0)
    assert k1 == k2
    # change trim policy constant in config module and verify key changes
    import config as voice_config
    old = voice_config.TTS_TRAILING_SILENCE_TRIM_DB
    try:
        voice_config.TTS_TRAILING_SILENCE_TRIM_DB = old - 5
        k3 = ns['_segment_audio_key']('xin chao', 'minhquang', 1.0)
    finally:
        voice_config.TTS_TRAILING_SILENCE_TRIM_DB = old
    assert k1 != k3

import os
import re
import stat
import sys
import csv
import asyncio
import time
import io
import shutil
import json
import hashlib
import logging
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from contextlib import asynccontextmanager
from urllib.parse import parse_qs, urlsplit

from fastapi import FastAPI, HTTPException, Query, Form, File, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pydub import AudioSegment
from pydub.silence import detect_silence

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parent.parent
TOOLS_DIR = WORKSPACE_ROOT / "tools"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
import m5_voice_registry
import m4_storage_lifecycle
from taogiongdoc import STYLE_PRESETS, analyze_script, validate_timeline
from taogiongdoc.storage import (
    directory_size, list_tasks, move_task, safe_task_path, task_summary,
    valid_task_id, write_display_name,
)
from taogiongdoc.subtitles import build_srt

import aiohttp
import aiofiles
from huggingface_hub import HfApi

from config import (
    OUTPUT_DIR, CUSTOM_DICT_DIR, PIPER_DIR, FFMPEG_DIR, FFMPEG_EXECUTABLE,
    FFPROBE_EXECUTABLE, PREVIEW_CACHE_MAX_BYTES, PREVIEW_CACHE_MAX_AGE_SECONDS,
    PREVIEW_CACHE_MAX_FILES, MAX_TEXT_LENGTH,
    MAX_PLAN_TEXT_LENGTH, MAX_PLAN_SEGMENTS, MAX_SEGMENT_LENGTH,
    get_resource_dir, set_resource_dir, get_default_resource_dir, get_voices_dir,
    get_use_mirror, set_use_mirror, setup_hf_env, ensure_runtime_paths, VOICE_PATHS,
)
from backend_paths import (
    LazyRotatingFileHandler, TaskPathError, resolve_audio_path,
    resolve_backend_write_paths, resolve_task_dir, resolve_task_file,
)
from tts_quality_checker import evaluate_segment_quality
from tts_engine import (
    PiperEngine, VieneuEngine, TaskManager,
    chunk_text_sentences, merge_audio_segments,
    normalize_vietnamese, invalidate_normalizer_cache, clean_text,
    _chunk_hybrid, get_chunk_config,
)

_BACKEND_WRITE_PATHS = resolve_backend_write_paths(VOICE_PATHS)
TASK_AUDIO_ROOT = Path(_BACKEND_WRITE_PATHS["task_audio_root"])
LOG_DIR = Path(_BACKEND_WRITE_PATHS["log_dir"])
PREVIEW_CLEANUP_RECORD = Path(_BACKEND_WRITE_PATHS["preview_cleanup_record_file"])
logger = logging.getLogger("taogiongdoc")
if not logger.handlers:
    logger.setLevel(logging.INFO)
    handler = LazyRotatingFileHandler(LOG_DIR / "backend.log", maxBytes=5_000_000, backupCount=3, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)


def _public_generation_error(exc: Exception) -> str:
    if isinstance(exc, MemoryError):
        return "Không đủ RAM để tổng hợp đoạn này"
    if isinstance(exc, PermissionError):
        return "Không thể ghi file audio; hãy kiểm tra quyền ghi thư mục data"
    if isinstance(exc, FileNotFoundError):
        return "Thiếu model, cấu hình giọng hoặc công cụ FFmpeg nội bộ"
    if isinstance(exc, ValueError):
        message = str(exc).strip()
        if message and len(message) <= 240:
            return message
    return "Piper không thể tổng hợp đoạn audio; xem logs/backend.log để biết chi tiết"


def _worker_count(name: str, default: int) -> int:
    try:
        return max(1, int(os.environ.get(name, default)))
    except ValueError:
        return default


PIPER_EXECUTOR = ThreadPoolExecutor(max_workers=_worker_count("PIPER_WORKERS", min(4, os.cpu_count() or 1)))
AUDIO_IO_EXECUTOR = ThreadPoolExecutor(max_workers=_worker_count("AUDIO_IO_WORKERS", 2))


def _synthesize_one(piper_engine, vieneu_engine, text: str, voice_mode: str, voice_id: str, speed: float = 1.0, normalize_audio: bool = True):
    if voice_mode in ("medium", "vieneu", "turbo"):
        if not voice_id or voice_id == "banmai":
            voice_id = "Adam"
        audio = vieneu_engine.synthesize(text, voice_id, speed=speed)
    else:
        audio = piper_engine.synthesize(text, voice_id, speed=speed)
    if normalize_audio:
        target = -20
        if audio.dBFS != float('-inf'):
            change = target - audio.dBFS
            audio = audio.apply_gain(change)
    return audio


PAUSE_FILE = CUSTOM_DICT_DIR / "_pause.json"
PAUSE_DEFAULTS = {"enabled": True, "pauses": {".": 0.4, ",": 0.2, ";": 0.3, ":": 0.3, "?": 0.4, "!": 0.4, "linebreak": 0.6}}
SPEED_PRESETS = {"very_slow": 0.80, "slow": 0.90, "natural": 1.00, "fast": 1.10, "very_fast": 1.20}
PAUSE_PRESETS = {
    "short": {",": 0.12, ".": 0.25, "linebreak": 0.40},
    "normal": {",": 0.25, ".": 0.50, "linebreak": 0.80},
    "long": {",": 0.40, ".": 0.80, "linebreak": 1.30},
    "very_long": {",": 0.60, ".": 1.20, "linebreak": 2.00},
}
def _resolve_voice_runtime_dir(key: str, legacy: Path, *, qa_suffix: str = "") -> Path:
    # Development keeps the exact legacy path. QA uses config-resolved PathManager root.
    # Fail closed on missing/invalid QA config; never fall back to production.
    mode = str(VOICE_PATHS.get("mode") or "").strip().lower()
    if mode == "qa":
        raw = VOICE_PATHS.get(key)
        if not isinstance(raw, str) or not raw.strip():
            raise RuntimeError(f"Missing QA voice path config: {key}")
        base = Path(raw)
        if not base.is_absolute():
            raise RuntimeError(f"QA voice path must be absolute: {key}")
        resolved = (base / qa_suffix) if qa_suffix else base
        # Canonical containment under QA run root when available.
        qa_root = VOICE_PATHS.get("qa_root")
        run_id = VOICE_PATHS.get("run_id")
        if qa_root and run_id:
            qa_run = (Path(str(qa_root)) / str(run_id)).resolve()
            rr = resolved.resolve()
            if os.path.commonpath([str(rr), str(qa_run)]) != str(qa_run):
                raise RuntimeError(f"QA voice path escapes QA run root: {key}")
        return resolved
    if mode in ("development", "dev", ""):
        return legacy
    raise RuntimeError(f"Invalid voice path mode: {mode}")

# Trash: QA -> <voice_trash_root>/tasks (inside QA run root). Dev keeps legacy production path.
TRASH_DIR = _resolve_voice_runtime_dir("trash_dir", PROJECT_ROOT / "data" / "trash" / "tasks", qa_suffix="tasks")
# Cache: QA -> voice_cache_root (for snapshot) and voice_cache_root/audio (for audio-cache cleanup). Dev keeps legacy.
CACHE_DIR = _resolve_voice_runtime_dir("cache_dir", PROJECT_ROOT / "data" / "cache")
AUDIO_CACHE_DIR = _resolve_voice_runtime_dir("cache_dir", PROJECT_ROOT / "data" / "cache" / "audio", qa_suffix="audio")
PREVIEW_DIR = OUTPUT_DIR / "_preview"
TASK_MUTATION_LOCK = asyncio.Lock()
BUSY_TASKS: set[str] = set()


def _merge_pause_config(cfg: dict) -> dict:
    enabled = bool(cfg.get("enabled", True))
    pauses = dict(PAUSE_DEFAULTS["pauses"])
    pauses.update(cfg.get("pauses", {}))
    valid_keys = {".", ",", ";", ":", "?", "!", "linebreak"}
    validated_pauses = {k: max(0, float(v)) for k, v in pauses.items() if k in valid_keys}
    return {"enabled": enabled, "pauses": validated_pauses}


def _load_pause_config() -> dict:
    if PAUSE_FILE.exists():
        try:
            cfg = json.loads(PAUSE_FILE.read_text(encoding="utf-8"))
            if isinstance(cfg, dict) and "pauses" in cfg:
                pauses = cfg["pauses"]
                for k, v in PAUSE_DEFAULTS["pauses"].items():
                    if k not in pauses:
                        pauses[k] = v
                return _merge_pause_config(cfg)
        except Exception:
            pass
    return dict(PAUSE_DEFAULTS)


def _save_pause_config(cfg: dict):
    PAUSE_FILE.parent.mkdir(parents=True, exist_ok=True)
    merged = _merge_pause_config(cfg)
    PAUSE_FILE.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")


CUSTOM_PAUSE_RE = re.compile(r'\[(\d+(?:\.\d+)?)\s*s\]', re.IGNORECASE)

def normalize_with_pause_protection(text: str) -> str:
    parts = CUSTOM_PAUSE_RE.split(text)
    result = []
    for i, part in enumerate(parts):
        if i % 2 == 0:
            if part.strip():
                result.append(normalize_vietnamese(part))
            else:
                result.append(part)
        else:
            result.append(f'[{part}s]')
    return ''.join(result)


def synthesize_with_pauses(piper_engine, vieneu_engine, voice_mode: str, text: str, voice_id: str, pause_cfg: dict, speed: float = 1.0, normalize_audio: bool = True):
    def _synth(t, vid):
        return _synthesize_one(piper_engine, vieneu_engine, t, voice_mode, vid, speed=speed, normalize_audio=normalize_audio)

    marker_parts = CUSTOM_PAUSE_RE.split(text)
    result = AudioSegment.silent(duration=0)
    for mi, mp in enumerate(marker_parts):
        if mi % 2 == 0:
            t = mp.strip()
            if not t:
                continue
            pauses = pause_cfg.get("pauses", {})
            _PAUSE_CHARS = {".", ",", ";", ":", "?", "!"}
            chars = "".join(re.escape(c) for c in pauses if c in _PAUSE_CHARS and pauses.get(c, 0) > 0)
            pause_re = re.compile(f"([{chars}])") if chars and pause_cfg.get("enabled", True) else None
            if not pause_re:
                result += _synth(t, voice_id)
            else:
                parts = [p for p in pause_re.split(t) if p.strip()]
                if not parts:
                    result += _synth(t, voice_id)
                else:
                    merged = []
                    for p in parts:
                        if p in pauses and merged and merged[-1] in pauses and merged[-1] == p:
                            continue
                        merged.append(p)
                    j = 0
                    while j < len(merged):
                        part = merged[j]
                        if part in pauses and pauses[part] > 0:
                            result += AudioSegment.silent(duration=int(pauses[part] * 1000))
                            j += 1
                            continue
                        if part.strip():
                            result += _synth(part, voice_id)
                        j += 1
                        if j < len(merged) and merged[j] in pauses and pauses[merged[j]] > 0:
                            result += AudioSegment.silent(duration=int(pauses[merged[j]] * 1000))
                            j += 1
        else:
            try:
                result += AudioSegment.silent(duration=int(float(mp) * 1000))
            except ValueError:
                pass
    if len(result) == 0:
        return _synth(text.strip() or " ", voice_id)
    return result


piper_engine = PiperEngine()
vieneu_engine = VieneuEngine()
task_manager = TaskManager()

_load_lock = asyncio.Lock()
_load_state = {
    "turbo": {"loaded": False, "loading": False, "progress": 0, "message": "", "error": False},
}

class LoadModelRequest(BaseModel):
    model: str





@asynccontextmanager
async def lifespan(app: FastAPI):
    # C2-B2C: apply config side effects at runtime startup only (never at import).
    ensure_runtime_paths()
    yield


app = FastAPI(title="CapCap TTS (CPU)", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_no_cache_header(request, call_next):
    response = await call_next(request)
    path = request.url.path.lower()
    if path.endswith((".js", ".css", ".html")) or path in ("/", "/index.html"):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response


@app.post("/tts/load_model")
async def load_model(req: LoadModelRequest):
    if req.model in ("turbo", "vieneu", "medium"):
        # QA: do not load VieNeu from implicit/home cache paths; Piper smoke only.
        if str(VOICE_PATHS.get("mode") or "").strip().lower() == "qa":
            raise HTTPException(403, "QA mode: VieNeu load blocked (use existing Piper model only)")
        if vieneu_engine._model is not None:
            _load_state["turbo"] = {"loaded": True, "loading": False, "progress": 100, "message": "Already loaded", "error": False}
            return {"status": "already_loaded"}
        async with _load_lock:
            if _load_state["turbo"]["loading"]:
                return {"status": "already_loading"}
            _load_state["turbo"] = {"loaded": False, "loading": True, "progress": 20, "message": "Loading VieNeu ONNX models...", "error": False}
        async def _load_turbo_bg():
            loop = asyncio.get_running_loop()
            def _cb(msg, pct):
                _load_state["turbo"] = {"loaded": False, "loading": True, "progress": pct, "message": msg, "error": False}
            try:
                await loop.run_in_executor(None, vieneu_engine.load, _cb)
                _load_state["turbo"] = {"loaded": True, "loading": False, "progress": 100, "message": "Loaded", "error": False}
            except Exception as e:
                _load_state["turbo"] = {"loaded": False, "loading": False, "progress": 0, "message": f"Error: {e}", "error": True}
        asyncio.create_task(_load_turbo_bg())
        return {"status": "loading"}
    raise HTTPException(400, "Model must be 'turbo'")


def _task_id_or_400(task_id: str) -> str:
    try:
        return valid_task_id(task_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


def task_path(task_id: str) -> Path:
    return resolve_task_dir(TASK_AUDIO_ROOT, task_id)


def task_dir(task_id: str) -> Path:
    d = task_path(task_id)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _chunk_audio_path(task_id: str, audio_path: str) -> Path:
    """Resolve a manifest chunk path inside its own task directory only."""
    raw = str(audio_path or "").strip()
    if not raw:
        raise HTTPException(400, "Chunk audio path is missing")
    if "?" in raw:
        values = parse_qs(urlsplit(raw).query, keep_blank_values=True).get("path") or []
        if len(values) != 1:
            raise HTTPException(400, "Duong dan chunk khong hop le")
        raw = values[0]
    try:
        chunk_path_obj = resolve_audio_path(TASK_AUDIO_ROOT, raw)
    except TaskPathError as exc:
        raise HTTPException(400, "Duong dan chunk khong hop le") from exc
    try:
        td = task_path(task_id)
    except TaskPathError as exc:
        raise HTTPException(400, "Duong dan task khong hop le") from exc
    if not chunk_path_obj.is_relative_to(td):
        raise HTTPException(400, "Duong dan chunk nam ngoai task")
    try:
        rel = chunk_path_obj.relative_to(TASK_AUDIO_ROOT.resolve())
    except ValueError as exc:
        raise HTTPException(400, "Duong dan chunk nam ngoai vung audio") from exc
    if not rel.parts or rel.parts[0] != task_id:
        raise HTTPException(400, "Duong dan chunk khong thuoc task")
    if not chunk_path_obj.is_file():
        raise HTTPException(400, "Khong tim thay file audio cua chunk")
    return chunk_path_obj


class TTSRequest(BaseModel):
    text: str
    voice_mode: str = "low"
    voice_id: str = next(iter(PiperEngine.PREFERRED_VOICES), "")
    output_format: str = "mp3"
    normalize: bool = False
    clean: bool = False
    normalize_audio: bool = True
    speed: float = 1.0
    segments: list[dict] | None = None
    split_segments: bool = True
    split_mode: str = "default"


class TTSPlanRequest(BaseModel):
    source_text: str
    segments: list[dict]
    voice_mode: str = "low"
    voice_id: str = next(iter(PiperEngine.PREFERRED_VOICES), "")
    output_format: str = "mp3"
    normalize: bool = False
    clean: bool = False
    normalize_audio: bool = True
    speed: float = 1.0


class ChunkRegenRequest(BaseModel):
    task_id: str
    chunk_index: int
    text: str | None = None
    voice_id: str | None = None
    speed: float | None = None
    pause_after: float | None = None
    emotion: str | None = None


class NarrationAnalyzeRequest(BaseModel):
    text: str
    style: str = "suy_ngam"
    voice_id: str = next(iter(PiperEngine.PREFERRED_VOICES), "")


@app.get("/narration/profiles")
async def narration_profiles():
    voices = {}
    for item in m5_voice_registry.profiles():
        status = piper_engine.voice_status(item.get("voiceId"))
        voices[item["voiceId"]] = {
            "label": item.get("displayName") or item["voiceId"],
            "engine": item.get("engine") or "piper",
            "sample_rate": item.get("sampleRate"),
            "region": item.get("region") or "DIALECT_UNVERIFIED",
            "license_status": item.get("licenseStatus") or "UNVERIFIED",
            "model_fingerprint": item.get("modelFingerprint") or "",
            "ready": bool(status.get("ready")),
        }
    return {
        "styles": STYLE_PRESETS,
        "voices": voices,
        "native_controls": ["speed/length_scale", "noise_scale", "noise_w_scale"],
        "unsupported_native_controls": ["emotion", "prosody", "word emphasis", "pitch contour"],
        "speed_presets": SPEED_PRESETS,
        "pause_presets": PAUSE_PRESETS,
        "limits": {
            "single_generate_characters": MAX_TEXT_LENGTH,
            "plan_characters": MAX_PLAN_TEXT_LENGTH,
            "plan_segments": MAX_PLAN_SEGMENTS,
            "segment_characters": MAX_SEGMENT_LENGTH,
        },
    }


@app.post("/narration/analyze")
async def narration_analyze(req: NarrationAnalyzeRequest):
    try:
        m5_voice_registry.validate_selection(req.voice_id)
        return analyze_script(req.text, style=req.style, voice_id=req.voice_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


class MergeRequest(BaseModel):
    task_id: str
    output_format: str = "mp3"
    fade_edges: bool = True
    volume_match: bool = True
    crossfade: bool = True
    compressor: bool = True


class PauseConfigBody(BaseModel):
    config: dict


class SegmentSettingsRequest(BaseModel):
    indices: list[int] | None = None
    speed: float | None = None
    pause_after: float | None = None
    voice_id: str | None = None
    emotion: str | None = None


class SrtExportRequest(BaseModel):
    segments: list[dict] | None = None
    task_id: str | None = None
    timing: str = "estimated"
    split_long: bool = False
    max_line_chars: int = 42
    max_lines: int = 2
    cue_texts: list[str] | None = None


class RenameTaskRequest(BaseModel):
    display_name: str


class CleanupRequest(BaseModel):
    action: str = "preflight"
    categories: list[str] = []
    task_ids: list[str] = []
    confirm: bool = False


class DictEntry(BaseModel):
    key: str
    value: str


@app.get("/tts/voices")
async def list_voices():
    preset = piper_engine.list_voices(include_rate=True)
    vieneu_voices = vieneu_engine.list_voices() if vieneu_engine._loaded else []
    return {"low": preset, "turbo": vieneu_voices, "medium": vieneu_voices, "high": []}

@app.get("/tts/model_status")
async def model_status():
    is_loaded = bool(vieneu_engine._loaded and vieneu_engine._model is not None)
    _load_state["turbo"]["loaded"] = is_loaded
    piper_voices = {voice_id: piper_engine.voice_status(voice_id) for voice_id in piper_engine.PREFERRED_VOICES}
    piper_ready = all(item["ready"] for item in piper_voices.values())
    return {
        "mode": "cpu",
        "gpu": {"available": False, "name": "", "vram_gb": 0, "cuda_version": ""},
        "turbo": dict(_load_state["turbo"]),
        "f5": {"loaded": False, "loading": False, "progress": 0, "message": "GPU only", "error": False},
        "omnivoice": {"loaded": False, "loading": False, "progress": 0, "message": "GPU only", "error": False},
        "models": {
            "low": {"loaded": any(item["loaded"] for item in piper_voices.values()), "ready": piper_ready, "name": "Piper (22kHz)"},
            "turbo": {"loaded": is_loaded, "name": "VieNeu-TTS (48kHz ONNX)"},
            "medium": {"loaded": is_loaded, "name": "VieNeu-TTS (48kHz ONNX)"}
        },
        "voices": piper_voices,
        "runtime": {
            "python": sys.executable,
            "project_root": str(PROJECT_ROOT),
            "piper_dir": str(PIPER_DIR),
            "ffmpeg": str(FFMPEG_EXECUTABLE),
            "output_dir": str(OUTPUT_DIR),
        },
    }


@app.get("/tts/health")
async def health():
    statuses = {voice_id: piper_engine.voice_status(voice_id) for voice_id in piper_engine.PREFERRED_VOICES}
    ready = all(item["ready"] for item in statuses.values()) and FFMPEG_EXECUTABLE.is_file() and FFPROBE_EXECUTABLE.is_file()
    return {"status": "ok" if ready else "degraded", "ready": ready, "voices": statuses, "ffmpeg": FFMPEG_EXECUTABLE.is_file(), "ffprobe": FFPROBE_EXECUTABLE.is_file()}


@app.get("/tts/voice_audio/{engine}/{voice_id}")
async def voice_audio(engine: str, voice_id: str):
    vdir = get_voices_dir()
    for ext in (".wav", ".mp3"):
        p = vdir / f"{voice_id}{ext}"
        if p.exists():
            return FileResponse(str(p), media_type="audio/mpeg" if p.suffix == ".mp3" else "audio/wav")
    raise HTTPException(404, "Audio not found")


@app.post("/tts/preview")
async def preview_tts(req: TTSRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(400, "Text is empty")

    if req.voice_mode in ("turbo", "vieneu") and not vieneu_engine._loaded:
        raise HTTPException(400, "VieNeu-TTS model not loaded. Load it first via Resources -> Load Models.")
    if req.clean:
        text = clean_text(text)
    if req.normalize:
        text = normalize_with_pause_protection(text)

    preview_text = text[:100]
    sentences = chunk_text_sentences(preview_text)
    preview_text = sentences[0] if sentences else preview_text[:80]

    voice_id = req.voice_id or next(iter(PiperEngine.PREFERRED_VOICES), "")

    try:
        pause_cfg = _load_pause_config()
        loop = asyncio.get_running_loop()
        def _do():
            return synthesize_with_pauses(piper_engine, vieneu_engine, req.voice_mode, preview_text, voice_id, pause_cfg, speed=req.speed)
        audio = await loop.run_in_executor(PIPER_EXECUTOR, _do)
    except ValueError as e:
        raise HTTPException(404, str(e))

    preview_dir = OUTPUT_DIR / "_preview"
    preview_dir.mkdir(parents=True, exist_ok=True)
    preview_filename = f"preview_{time.time_ns()}.wav"
    preview_path = preview_dir / preview_filename
    audio.export(str(preview_path), format="wav")
    # Maintenance 04 — bounded LRU retention. The file just written is protected;
    # lock/reparse checks and a bounded record keep this safe to run on every preview.
    try:
        plan = m4_storage_lifecycle.preview_plan(
            preview_dir, PREVIEW_CACHE_MAX_BYTES, PREVIEW_CACHE_MAX_AGE_SECONDS,
            protected=[preview_filename], max_files=PREVIEW_CACHE_MAX_FILES)
        if plan['selected']:
            m4_storage_lifecycle.preview_apply(
                preview_dir, plan, PREVIEW_CLEANUP_RECORD,
                max_files=PREVIEW_CACHE_MAX_FILES)
    except Exception as exc:
        logger.warning("preview retention skipped: %s: %s", type(exc).__name__, exc)
    return {
        "audio_url": f"/tts/download_file?path=_preview/{preview_filename}",
        "duration": round(len(audio) / 1000, 2),
    }


@app.post("/tts/generate")
async def generate_tts(req: TTSRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(400, "Text is empty")
    if len(text) > MAX_TEXT_LENGTH:
        raise HTTPException(400, f"Text exceeds {MAX_TEXT_LENGTH} characters")
    if req.voice_mode == "low":
        requested_voices = {req.voice_id}
        requested_voices.update(str(item.get("voice_id") or req.voice_id) for item in (req.segments or []))
        for voice_id in requested_voices:
            status = piper_engine.voice_status(voice_id)
            if not status["ready"]:
                raise HTTPException(400, status["error"] or f"Không thể sử dụng giọng {voice_id}")

    task_id = await task_manager.create(
        text=text, voice_mode=req.voice_mode, voice_id=req.voice_id,
        output_format=req.output_format or "mp3", normalize=req.normalize,
        clean=req.clean, normalize_audio=req.normalize_audio, speed=req.speed,
        planned_segments=req.segments,
        split_segments=req.split_segments, split_mode=req.split_mode if req.split_segments else "default",
    )

    asyncio.create_task(_run_generation(task_id))
    return {"task_id": task_id}


def _validate_plan(source_text: str, segments: list[dict]) -> list[dict]:
    if not source_text:
        raise HTTPException(400, "Kịch bản trống")
    if len(source_text) > MAX_PLAN_TEXT_LENGTH:
        raise HTTPException(
            400,
            f"Kịch bản có {len(source_text)} ký tự, vượt giới hạn kế hoạch {MAX_PLAN_TEXT_LENGTH} ký tự. "
            "Hãy chia thành nhiều phần; nội dung sẽ không bị tự động cắt.",
        )
    if not segments:
        raise HTTPException(400, "Timeline phải có ít nhất một segment")
    if len(segments) > MAX_PLAN_SEGMENTS:
        raise HTTPException(
            400,
            f"Timeline có {len(segments)} segment, vượt giới hạn {MAX_PLAN_SEGMENTS}. "
            "Hãy gộp các đoạn ngắn hoặc chia kịch bản thành nhiều phần.",
        )

    normalized: list[dict] = []
    for expected_index, raw in enumerate(segments):
        text = str(raw.get("text", ""))
        if not text:
            raise HTTPException(400, f"Segment {expected_index + 1} không có nội dung")
        if len(text) > MAX_SEGMENT_LENGTH:
            raise HTTPException(
                400,
                f"Segment {expected_index + 1} có {len(text)} ký tự, vượt giới hạn {MAX_SEGMENT_LENGTH} ký tự",
            )
        item = dict(raw)
        item["index"] = expected_index
        item["text"] = text
        normalized.append(item)

    reconstructed = "".join(item["text"] for item in normalized)
    if reconstructed != source_text:
        raise HTTPException(
            400,
            "Timeline không bảo toàn chính xác 100% kịch bản hoặc đã sai thứ tự; hãy phân tích lại timeline.",
        )
    return normalized


@app.post("/tts/generate-plan")
async def generate_tts_plan(req: TTSPlanRequest):
    # This endpoint deliberately has independent limits. The 5,000-character
    # /tts/generate contract remains the safety boundary for one-off requests.
    source_text = req.source_text
    segments = _validate_plan(source_text, req.segments)
    if req.voice_mode == "low":
        requested_voices = {req.voice_id}
        requested_voices.update(str(item.get("voice_id") or req.voice_id) for item in segments)
        for voice_id in requested_voices:
            status = piper_engine.voice_status(voice_id)
            if not status["ready"]:
                raise HTTPException(400, status["error"] or f"Không thể sử dụng giọng {voice_id}")

    task_id = await task_manager.create(
        text=source_text,
        voice_mode=req.voice_mode,
        voice_id=req.voice_id,
        output_format=req.output_format or "mp3",
        normalize=req.normalize,
        clean=req.clean,
        normalize_audio=req.normalize_audio,
        speed=req.speed,
        planned_segments=segments,
        split_segments=False,
        split_mode="timeline",
    )
    await task_manager.update(
        task_id,
        pipeline="timeline_plan",
        plan_limits={
            "characters": MAX_PLAN_TEXT_LENGTH,
            "segments": MAX_PLAN_SEGMENTS,
            "segment_characters": MAX_SEGMENT_LENGTH,
        },
    )
    asyncio.create_task(_run_generation(task_id))
    return {
        "task_id": task_id,
        "pipeline": "timeline_plan",
        "characters": len(source_text),
        "segments": len(segments),
    }


def _pause_config_hash() -> str:
    encoded = json.dumps(_load_pause_config(), ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _segment_audio_key(text: str, voice_id: str, speed: float) -> str:
    # pause_after is intentionally excluded. Segment WAVs contain speech only;
    # inter-segment silence is applied when merging.
    from config import (
        TTS_TRAILING_SILENCE_TRIM_ENABLED, TTS_TRAILING_SILENCE_TRIM_DB,
        TTS_TRAILING_SILENCE_MIN_MS, TTS_TRAILING_SILENCE_PAD_MS,
        TTS_TRAILING_SILENCE_MIN_SPEECH_MS, TTS_TRIM_VERSION,
    )
    pause_hash = _pause_config_hash() if '_pause_config_hash' in globals() else hashlib.sha256(json.dumps(_load_pause_config(), sort_keys=True, ensure_ascii=True).encode('utf-8')).hexdigest()[:16]
    payload = json.dumps({
        "schema": 3, "text": text, "voice_id": voice_id, "speed": speed,
        "punctuation_pause": pause_hash,
        "trim": {
            "v": TTS_TRIM_VERSION,
            "enabled": bool(TTS_TRAILING_SILENCE_TRIM_ENABLED),
            "db": float(TTS_TRAILING_SILENCE_TRIM_DB),
            "min_ms": int(TTS_TRAILING_SILENCE_MIN_MS),
            "pad_ms": int(TTS_TRAILING_SILENCE_PAD_MS),
            "min_speech_ms": int(TTS_TRAILING_SILENCE_MIN_SPEECH_MS),
        },
    }, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _trim_trailing_silence(audio):
    # Return (processed_audio, info). Conservative trailing-silence trim with safety pad.
    # Original audio is not modified by caller. Falls back to original on ambiguity/error.
    from config import (
        TTS_TRAILING_SILENCE_TRIM_ENABLED, TTS_TRAILING_SILENCE_TRIM_DB,
        TTS_TRAILING_SILENCE_MIN_MS, TTS_TRAILING_SILENCE_PAD_MS,
        TTS_TRAILING_SILENCE_MIN_SPEECH_MS, TTS_TRIM_VERSION,
    )
    info = {
        "enabled": bool(TTS_TRAILING_SILENCE_TRIM_ENABLED),
        "version": TTS_TRIM_VERSION,
        "threshold_db": float(TTS_TRAILING_SILENCE_TRIM_DB),
        "min_silence_ms": int(TTS_TRAILING_SILENCE_MIN_MS),
        "pad_ms": int(TTS_TRAILING_SILENCE_PAD_MS),
        "min_speech_ms": int(TTS_TRAILING_SILENCE_MIN_SPEECH_MS),
        "original_duration_ms": len(audio),
        "trimmed": False,
        "trimmed_ms": 0,
        "reason": "disabled" if not TTS_TRAILING_SILENCE_TRIM_ENABLED else "no_trailing_silence",
    }
    if not TTS_TRAILING_SILENCE_TRIM_ENABLED:
        return audio, info
    try:
        if len(audio) <= 0:
            info["reason"] = "empty_audio"
            return audio, info
        if audio.dBFS == float('-inf'):
            info["reason"] = "all_silence"
            return audio, info
        silences = detect_silence(audio, min_silence_len=max(50, int(TTS_TRAILING_SILENCE_MIN_MS)), silence_thresh=float(TTS_TRAILING_SILENCE_TRIM_DB), seek_step=10)
        if not silences:
            return audio, info
        last_start, last_end = silences[-1]
        if last_end < len(audio) - 30:
            info["reason"] = "no_trailing_silence_at_end"
            return audio, info
        trailing_ms = len(audio) - last_start
        pad_ms = max(0, int(TTS_TRAILING_SILENCE_PAD_MS))
        min_silence_ms = max(0, int(TTS_TRAILING_SILENCE_MIN_MS))
        if trailing_ms < (pad_ms + min_silence_ms):
            info["reason"] = "trailing_silence_below_threshold"
            info["detected_trailing_ms"] = int(trailing_ms)
            return audio, info
        cut_ms = last_start + pad_ms
        min_speech_ms = max(1, int(TTS_TRAILING_SILENCE_MIN_SPEECH_MS))
        if cut_ms < min_speech_ms:
            info["reason"] = "would_overtrim"
            info["detected_trailing_ms"] = int(trailing_ms)
            return audio, info
        if cut_ms >= len(audio):
            info["reason"] = "pad_covers_end"
            info["detected_trailing_ms"] = int(trailing_ms)
            return audio, info
        trimmed = audio[:cut_ms]
        if len(trimmed) <= 0 or trimmed.dBFS == float('-inf'):
            info["reason"] = "trim_result_invalid"
            return audio, info
        info.update({
            "trimmed": True,
            "trimmed_ms": int(len(audio) - len(trimmed)),
            "detected_trailing_ms": int(trailing_ms),
            "speech_end_ms": int(last_start),
            "processed_duration_ms": len(trimmed),
            "reason": "trimmed_trailing_silence",
        })
        return trimmed, info
    except Exception as e:
        info["reason"] = "error_fallback_original"
        info["error"] = str(e)
        return audio, info


def _export_chunk_audio(spoken, td: Path, chunk_index: int):
    # Export original WAV + processed (possibly trimmed) WAV.
    # Returns (processed_audio, merge_filename, raw_filename, trim_info).
    raw_filename = f"chunk_{chunk_index}.raw.wav"
    merge_filename = f"chunk_{chunk_index}.wav"
    raw_path = td / raw_filename
    merge_path = td / merge_filename
    spoken.export(str(raw_path), format="wav")
    processed, trim_info = _trim_trailing_silence(spoken)
    processed.export(str(merge_path), format="wav")
    return processed, merge_filename, raw_filename, trim_info


async def _run_generation(task_id: str, resume: bool = False):
    task = await task_manager.get(task_id)
    if not task:
        return
    text = task["text"]
    voice_id = task["voice_id"]
    output_format = task["output_format"]
    do_normalize = task.get("normalize")
    do_clean = task.get("clean")
    split_mode = task.get("split_mode", "default")

    current_index = None
    try:
        await task_manager.update(task_id, status="processing", progress=0, stage="resuming" if resume else "splitting", error=None)
        planned = task.get("planned_segments") or []
        if do_clean and not planned:
            text = clean_text(text)
        if resume and task.get("chunks"):
            chunks_data = task["chunks"]
        else:
            if planned:
                validation = validate_timeline(text, planned)
                if not validation["valid"]:
                    raise ValueError("Timeline làm thay đổi, thiếu hoặc đảo thứ tự nội dung kịch bản")
                chunks_data = []
                for i, item in enumerate(planned):
                    chunk_text = str(item.get("text", ""))
                    generation_text = clean_text(chunk_text) if do_clean else chunk_text
                    if do_normalize:
                        generation_text = normalize_with_pause_protection(generation_text)
                    chunk_voice = str(item.get("voice_id") or voice_id)
                    chunk_speed = max(0.8, min(1.2, float(item.get("speed", task.get("speed", 1.0)))))
                    chunk_pause = max(0.0, min(3.0, float(item.get("pause_after", 0.0))))
                    chunks_data.append({"index": i, "text": chunk_text, "gen_text": generation_text, "new_paragraph": False, "status": "pending", "audio_path": None, "error": None, "voice_id": chunk_voice, "emotion": item.get("emotion", "tu_nhien"), "speed": chunk_speed, "pause_after": chunk_pause, "pause_baked_in": False, "audio_key": _segment_audio_key(chunk_text, chunk_voice, chunk_speed), "estimated_start": item.get("estimated_start"), "estimated_end": item.get("estimated_end")})
            else:
                cfg = get_chunk_config("low")
                chunks = _chunk_hybrid(text, min_chars=cfg["min_chars"], target_chars=cfg["target_chars"], max_chars=cfg["max_chars"], hard_max_chars=cfg["hard_max"])
                chunks_data = []
                for i, chunk_text in enumerate(chunks):
                    speed = max(0.8, min(1.2, float(task.get("speed", 1.0))))
                    chunks_data.append({"index": i, "text": chunk_text, "gen_text": normalize_with_pause_protection(chunk_text) if do_normalize else chunk_text, "new_paragraph": False, "status": "pending", "audio_path": None, "error": None, "voice_id": voice_id, "emotion": "tu_nhien", "speed": speed, "pause_after": 0.0, "pause_baked_in": False, "audio_key": _segment_audio_key(chunk_text, voice_id, speed)})
            if not chunks_data:
                await task_manager.update(task_id, status="error", error="No text to process")
                return
            await task_manager.set_chunks(task_id, chunks_data)

        await task_manager.update(task_id, status="processing", progress=5, stage="generating")
        loop = asyncio.get_running_loop()
        pause_cfg = _load_pause_config()

        norm_audio = task.get("normalize_audio", True)
        vmode = task.get("voice_mode", "low")
        cache_skipped = 0
        failed_indices: list[int] = []
        for i, chunk in enumerate(chunks_data):
            current_index = i
            existing = task_dir(task_id) / f"chunk_{i}.wav"
            expected_key = _segment_audio_key(chunk.get("text", ""), chunk.get("voice_id", voice_id), float(chunk.get("speed", 1.0)))
            compatible_cache = chunk.get("audio_key") == expected_key or bool(chunk.get("pause_baked_in"))
            if resume and chunk.get("status") == "done" and compatible_cache and existing.exists() and existing.stat().st_size > 0:
                cache_skipped += 1
                continue
            if not compatible_cache:
                chunk["audio_key"] = expected_key
            await task_manager.update_chunk(task_id, i, status="generating", error=None)
            try:
                def _synth_one(c=chunk, index=i):
                    spoken = synthesize_with_pauses(piper_engine, vieneu_engine, vmode, c["gen_text"], c.get("voice_id", voice_id), pause_cfg, speed=float(c.get("speed", 1.0)), normalize_audio=norm_audio)
                    quality = evaluate_segment_quality(c["text"], None, None, spoken)
                    processed, filename, raw_filename, trim_info = _export_chunk_audio(spoken, task_dir(task_id), index)
                    chunk_dur = round(len(processed) / 1000, 3)
                    return index, filename, raw_filename, chunk_dur, quality, trim_info
                completed_index, chunk_filename, raw_filename, chunk_dur, quality, trim_info = await loop.run_in_executor(PIPER_EXECUTOR, _synth_one)
                await task_manager.set_chunk_audio_with_quality(
                    task_id,
                    completed_index,
                    f"/tts/download_file?path={task_id}/{chunk_filename}",
                    duration=chunk_dur,
                    quality=quality,
                )
                await task_manager.update_chunk(
                    task_id, completed_index,
                    speech_duration=chunk_dur,
                    pause_baked_in=False,
                    raw_audio_path=f"/tts/download_file?path={task_id}/{raw_filename}",
                    trim_info=trim_info,
                )
                if quality.get("status") == "failed":
                    failed_indices.append(completed_index)
            except Exception as chunk_exc:
                logger.exception("Segment generation failed task_id=%s chunk_index=%s", task_id, i)
                reason = _public_generation_error(chunk_exc)
                await task_manager.set_chunk_error(task_id, i, f"Không thể tạo WAV đoạn {i + 1}: {reason}")
                failed_indices.append(i)
            await task_manager.recalc_progress(task_id)

        await _save_segments_meta(task_id)
        if failed_indices:
            failed_labels = ", ".join(str(index + 1) for index in failed_indices[:12])
            suffix = "..." if len(failed_indices) > 12 else ""
            await task_manager.update(
                task_id,
                status="partial",
                stage="partial",
                cache_skipped=cache_skipped,
                error=(
                    f"{len(failed_indices)} segment lỗi ({failed_labels}{suffix}). "
                    "Các WAV đã hoàn thành được giữ nguyên; có thể bấm Resume để thử lại."
                ),
            )
        else:
            await task_manager.update(
                task_id,
                status="chunks_done",
                progress=85,
                stage="chunks_done",
                cache_skipped=cache_skipped,
                error=None,
            )

    except Exception as e:
        logger.exception("Generation failed task_id=%s chunk_index=%s", task_id, current_index)
        reason = _public_generation_error(e)
        message = f"Không thể tạo WAV đoạn {current_index + 1}: {reason}" if current_index is not None else reason
        if current_index is not None:
            await task_manager.set_chunk_error(task_id, current_index, message)
        await task_manager.update(task_id, status="error", stage="failed", error=message)


@app.post("/tts/resume/{task_id}")
async def resume_task(task_id: str):
    task_id = _task_id_or_400(task_id)
    task = await task_manager.get(task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    if task.get("status") == "processing":
        return {"task_id": task_id, "status": "already_processing"}
    asyncio.create_task(_run_generation(task_id, resume=True))
    return {"task_id": task_id, "status": "resuming"}


@app.get("/tts/status/{task_id}")
async def get_status(task_id: str):
    task_id = _task_id_or_400(task_id)
    task = await task_manager.get(task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    task_chunks = task.get("chunks", [])
    summary = {
        "total": len(task_chunks),
        "done": sum(1 for c in task_chunks if c.get("status") == "done"),
        "generating": sum(1 for c in task_chunks if c.get("status") == "generating"),
        "pending": sum(1 for c in task_chunks if c.get("status") == "pending"),
        "failed": sum(1 for c in task_chunks if c.get("status") == "error"),
        "cache_skipped": int(task.get("cache_skipped", 0)),
    }
    summary["remaining"] = summary["pending"] + summary["generating"] + summary["failed"]
    return {
        "task_id": task["task_id"], "status": task["status"],
        "text": task.get("text", ""), "voice_id": task.get("voice_id"), "voice_mode": task.get("voice_mode", "low"),
        "progress": task["progress"], "stage": task["stage"],
        "audio_url": task.get("audio_url"), "duration": task.get("duration"),
        "error": task.get("error"),
        "pipeline": task.get("pipeline", "single_generate"),
        "summary": summary,
        "can_resume": task.get("status") in ("paused", "partial", "error"),
        "chunks": [
            {
                "index": c["index"], "text": c["text"],
                "gen_text": c.get("gen_text", c["text"]),
                "status": c["status"], "audio_url": c["audio_path"],
                "duration": c.get("duration", 0), "error": c.get("error"),
                "speech_duration": c.get("speech_duration", c.get("duration", 0)),
                "pause_baked_in": bool(c.get("pause_baked_in", False)),
                "warning": c.get("warning", False),
                "issues": c.get("issues", []),
                "can_export": c.get("can_export", True),
                "should_recommend_retry": c.get("should_recommend_retry", False),
                "voice_id": c.get("voice_id", task.get("voice_id")),
                "emotion": c.get("emotion", "tu_nhien"),
                "speed": c.get("speed", task.get("speed", 1.0)),
                "pause_after": c.get("pause_after", 0.0),
                "estimated_start": c.get("estimated_start"),
                "estimated_end": c.get("estimated_end"),
                "actual_start": c.get("actual_start"),
                "actual_end": c.get("actual_end"),
            }
            for c in task_chunks
        ],
    }


@app.post("/tts/regenerate_chunk")
async def regenerate_chunk(req: ChunkRegenRequest):
    req.task_id = _task_id_or_400(req.task_id)
    task = await task_manager.get(req.task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    if req.chunk_index < 0 or req.chunk_index >= len(task["chunks"]):
        raise HTTPException(400, "Invalid chunk index")
    if req.task_id in BUSY_TASKS or task.get("status") in {"processing", "merging"}:
        raise HTTPException(409, "Task dang duoc xu ly; hay thu lai sau")

    chunk = task["chunks"][req.chunk_index]
    chunk_text = req.text if req.text is not None else chunk["text"]
    chunk_gen_text = chunk_text
    if task.get("normalize"):
        chunk_gen_text = normalize_with_pause_protection(chunk_text)
    voice_id = req.voice_id or chunk.get("voice_id") or task["voice_id"]
    speed = max(0.8, min(1.2, float(req.speed if req.speed is not None else chunk.get("speed", task.get("speed", 1.0)))))
    pause_after = max(0.0, min(3.0, float(req.pause_after if req.pause_after is not None else chunk.get("pause_after", 0.0))))
    emotion = req.emotion or chunk.get("emotion", "tu_nhien")

    speech_unchanged = (
        chunk_text == chunk.get("text")
        and voice_id == (chunk.get("voice_id") or task["voice_id"])
        and abs(speed - float(chunk.get("speed", task.get("speed", 1.0)))) < 0.0001
    )
    old_pause = float(chunk.get("pause_after", 0.0) or 0.0)
    if speech_unchanged and chunk.get("status") == "done" and chunk.get("audio_path"):
        chunk_path = task_dir(req.task_id) / f"chunk_{req.chunk_index}.wav"
        speech_duration = float(chunk.get("speech_duration", chunk.get("duration", 0)) or 0)
        if chunk.get("pause_baked_in") and chunk_path.is_file():
            # One-time safe migration for an old manifest: trim only the known
            # tail pause, without invoking Piper or discarding the WAV.
            audio = await asyncio.get_running_loop().run_in_executor(AUDIO_IO_EXECUTOR, AudioSegment.from_file, str(chunk_path))
            trim_ms = min(len(audio), max(0, int(old_pause * 1000)))
            spoken = audio[:-trim_ms] if trim_ms else audio
            await asyncio.get_running_loop().run_in_executor(AUDIO_IO_EXECUTOR, spoken.export, str(chunk_path), "wav")
            speech_duration = round(len(spoken) / 1000, 3)
        await task_manager.update_chunk(
            req.task_id, req.chunk_index, pause_after=pause_after, emotion=emotion,
            pause_baked_in=False, duration=speech_duration, speech_duration=speech_duration,
            audio_key=_segment_audio_key(chunk_text, voice_id, speed),
        )
        await task_manager.update(req.task_id, status="chunks_done", stage="merge_required", audio_url=None)
        await _save_segments_meta(req.task_id)
        return {
            "chunk_index": req.chunk_index, "status": "done", "audio_url": chunk.get("audio_path"),
            "voice_id": voice_id, "speed": speed, "pause_after": pause_after,
            "emotion": emotion, "reused_audio": True, "merge_required": True,
        }

    await task_manager.update_chunk(req.task_id, req.chunk_index, status="generating", text=chunk_text, gen_text=chunk_gen_text, voice_id=voice_id, speed=speed, pause_after=pause_after, emotion=emotion, audio_path=None, pause_baked_in=False, audio_key=_segment_audio_key(chunk_text, voice_id, speed))

    BUSY_TASKS.add(req.task_id)
    try:
        pause_cfg = _load_pause_config()
        na = task.get("normalize_audio", True)
        loop = asyncio.get_running_loop()
        vmode = task.get("voice_mode", "low")
        def _do(t=chunk_gen_text, vid=voice_id, pc=pause_cfg, s=speed, n_audio=na):
            spoken = synthesize_with_pauses(piper_engine, vieneu_engine, vmode, t, vid, pc, speed=s, normalize_audio=n_audio)
            quality = evaluate_segment_quality(chunk_text, None, None, spoken)
            return spoken, quality
        seg, quality = await loop.run_in_executor(PIPER_EXECUTOR, _do)

        td = task_dir(req.task_id)
        processed, chunk_filename, raw_filename, trim_info = _export_chunk_audio(seg, td, req.chunk_index)
        chunk_dur = round(len(processed) / 1000, 3)
        await task_manager.set_chunk_audio_with_quality(req.task_id, req.chunk_index, f"/tts/download_file?path={req.task_id}/{chunk_filename}", duration=chunk_dur, quality=quality)
        await task_manager.update_chunk(req.task_id, req.chunk_index, speech_duration=chunk_dur, pause_baked_in=False, raw_audio_path=f"/tts/download_file?path={req.task_id}/{raw_filename}", trim_info=trim_info)
        await task_manager.recalc_progress(req.task_id)

        qs = quality["status"]
        return {"chunk_index": req.chunk_index, "status": "done" if qs != "failed" else "error", "audio_url": f"/tts/download_file?path={req.task_id}/{chunk_filename}", "quality_status": qs, "issues": quality["issues"], "voice_id": voice_id, "speed": speed, "pause_after": pause_after, "emotion": emotion}
    except Exception as e:
        await task_manager.set_chunk_error(req.task_id, req.chunk_index, str(e))
        raise HTTPException(500, str(e))
    finally:
        BUSY_TASKS.discard(req.task_id)


@app.patch("/tts/tasks/{task_id}/segments/settings")
async def update_segment_settings(task_id: str, req: SegmentSettingsRequest):
    task_id = _task_id_or_400(task_id)
    task = await task_manager.get(task_id)
    if not task:
        raise HTTPException(404, "Khong tim thay task")
    if task_id in BUSY_TASKS or task.get("status") in {"processing", "merging"}:
        raise HTTPException(409, "Task dang Generate; hay doi hoan tat hoac tam dung")
    chunks = task.get("chunks", [])
    indices = req.indices if req.indices is not None else list(range(len(chunks)))
    if any(index < 0 or index >= len(chunks) for index in indices):
        raise HTTPException(400, "Danh sach segment khong hop le")
    if req.voice_id:
        status = piper_engine.voice_status(req.voice_id)
        if not status["ready"]:
            raise HTTPException(400, status["error"] or "Khong the su dung giong da chon")

    invalidated: list[int] = []
    pause_only: list[int] = []
    for index in indices:
        chunk = chunks[index]
        old_key = (
            _segment_audio_key(str(chunk.get("text", "")), str(chunk.get("voice_id") or task.get("voice_id")), float(chunk.get("speed", task.get("speed", 1.0))))
            if chunk.get("pause_baked_in")
            else chunk.get("audio_key") or ""
        )
        if req.speed is not None:
            chunk["speed"] = max(0.8, min(1.2, float(req.speed)))
        if req.pause_after is not None:
            chunk["pause_after"] = max(0.0, min(3.0, float(req.pause_after)))
        if req.voice_id is not None:
            chunk["voice_id"] = req.voice_id
        if req.emotion is not None:
            chunk["emotion"] = req.emotion
        new_key = _segment_audio_key(str(chunk.get("text", "")), str(chunk.get("voice_id") or task.get("voice_id")), float(chunk.get("speed", 1.0)))
        chunk["audio_key"] = new_key
        if new_key != old_key:
            chunk.update(status="pending", audio_path=None, duration=0, speech_duration=0, error=None, pause_baked_in=False)
            invalidated.append(index)
        else:
            pause_only.append(index)
    await task_manager.set_chunks(task_id, chunks)
    await task_manager.update(task_id, status="chunks_done" if not invalidated else "paused", stage="settings_changed", audio_url=None)
    await _save_segments_meta(task_id)
    return {
        "task_id": task_id,
        "updated": indices,
        "invalidated": invalidated,
        "speech_reused": pause_only,
        "merge_required": True,
    }


@app.post("/tts/merge")
async def merge_chunks(req: MergeRequest):
    req.task_id = _task_id_or_400(req.task_id)
    task = await task_manager.get(req.task_id)
    if not task:
        raise HTTPException(404, "Task not found")

    chunks = task["chunks"]
    if not chunks:
        raise HTTPException(400, "No chunks to merge")

    for c in chunks:
        if c["status"] != "done":
            raise HTTPException(400, f"Chunk {c['index']} is not done yet")
        if not c.get("can_export", True):
            raise HTTPException(400, f"Chunk {c['index']} failed quality check and cannot be exported")

    if req.task_id in BUSY_TASKS or task.get("status") in {"processing", "merging"}:
        raise HTTPException(409, "Task dang duoc xu ly; hay thu lai sau")
    BUSY_TASKS.add(req.task_id)
    await task_manager.update(req.task_id, status="merging", stage="merging", error=None)

    output_format = req.output_format or "mp3"
    loop = asyncio.get_running_loop()
    td = task_dir(req.task_id)
    total_dur = 0

    def _load_post(filepath):
        seg = AudioSegment.from_file(filepath)
        if req.fade_edges:
            return seg.fade_in(8).fade_out(12)
        return seg

    chunk_paths = []
    merge_inputs: list[tuple[str, float]] = []
    try:
        for c in chunks:
            chunk_path_obj = _chunk_audio_path(req.task_id, c.get("audio_path"))
            chunk_path = str(chunk_path_obj)
            chunk_paths.append(chunk_path)
            merge_inputs.append((chunk_path, 0.0 if c.get("pause_baked_in") else max(0.0, min(3.0, float(c.get("pause_after", 0) or 0)))))
    except HTTPException:
        await task_manager.update(req.task_id, status="chunks_done", stage="merge_failed",
                                  error="Duong dan audio cua chunk khong hop le")
        BUSY_TASKS.discard(req.task_id)
        raise

    srt_lines = []
    for idx, c in enumerate(chunks):
        speech_dur = float(c.get("speech_duration", c.get("duration", 0)) or 0)
        pause_dur = (
            max(0.0, float(c.get("duration", 0) or 0) - speech_dur)
            if c.get("pause_baked_in")
            else max(0.0, min(3.0, float(c.get("pause_after", 0) or 0)))
        )

        start_ms = int(total_dur * 1000)
        end_ms = int((total_dur + speech_dur) * 1000)
        def _ms2srt(ms):
            h, rem = divmod(ms, 3600000)
            m, rem = divmod(rem, 60000)
            s, ms = divmod(rem, 1000)
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
        txt = c["text"].strip().replace("\n", " ")
        srt_lines.append(f"{idx + 1}")
        srt_lines.append(f"{_ms2srt(start_ms)} --> {_ms2srt(end_ms)}")
        srt_lines.append(txt)
        srt_lines.append("")
        c["actual_start"] = round(total_dur, 3)
        c["actual_end"] = round(total_dur + speech_dur, 3)
        total_dur += speech_dur + pause_dur

    await task_manager.set_chunks(req.task_id, chunks)

    output_format = output_format if output_format in ("mp3", "wav") else "mp3"
    output_filename = f"final.{output_format}"
    # Large plans are concatenated by the project-local FFmpeg. This keeps WAV
    # data on disk instead of loading every segment into process memory.
    streaming_merge = len(chunks) > 40 or sum(Path(p).stat().st_size for p in chunk_paths) > 64 * 1024 * 1024
    if streaming_merge:
        ffmpeg = FFMPEG_EXECUTABLE
        if not ffmpeg.is_file():
            raise HTTPException(500, "Không tìm thấy FFmpeg nội bộ để ghép kế hoạch dài")
        concat_file = td / "concat.txt"
        concat_lines = []
        silence_files: dict[int, Path] = {}
        for path, pause_seconds in merge_inputs:
            escaped = Path(path).resolve().as_posix().replace("'", "'\\''")
            concat_lines.append(f"file '{escaped}'")
            pause_ms = int(round(pause_seconds * 1000))
            if pause_ms > 0:
                silence_path = silence_files.get(pause_ms)
                if silence_path is None:
                    silence_path = td / f"_silence_{pause_ms}ms.wav"
                    if not silence_path.exists():
                        AudioSegment.silent(duration=pause_ms, frame_rate=22050).set_channels(1).export(str(silence_path), format="wav")
                    silence_files[pause_ms] = silence_path
                silence_escaped = silence_path.resolve().as_posix().replace("'", "'\\''")
                concat_lines.append(f"file '{silence_escaped}'")
        concat_file.write_text("\n".join(concat_lines), encoding="utf-8")

        def _stream_outputs():
            audio_filter = "acompressor=threshold=-20dB:ratio=2:attack=5:release=50" if req.compressor else "anull"
            wav_cmd = [
                str(ffmpeg), "-y", "-hide_banner", "-loglevel", "error",
                "-f", "concat", "-safe", "0", "-i", str(concat_file),
                "-af", audio_filter, "-ar", "22050", "-ac", "1", "-c:a", "pcm_s16le", str(td / "final.wav"),
            ]
            wav_result = subprocess.run(wav_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if wav_result.returncode != 0:
                raise RuntimeError(f"FFmpeg WAV: {wav_result.stderr[-500:]}")
            mp3_cmd = [
                str(ffmpeg), "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(td / "final.wav"), "-ar", "44100", "-ac", "1", "-b:a", "320k", str(td / "final.mp3"),
            ]
            mp3_result = subprocess.run(mp3_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if mp3_result.returncode != 0:
                raise RuntimeError(f"FFmpeg MP3: {mp3_result.stderr[-500:]}")
            (td / "final.srt").write_text("\n".join(srt_lines), encoding="utf-8")

        try:
            await loop.run_in_executor(AUDIO_IO_EXECUTOR, _stream_outputs)
        except Exception as exc:
            logger.exception("Streaming merge failed task_id=%s", req.task_id)
            await task_manager.update(req.task_id, status="chunks_done", stage="merge_failed", error=_public_generation_error(exc))
            BUSY_TASKS.discard(req.task_id)
            raise HTTPException(500, f"Lỗi ghép audio kế hoạch dài: {_public_generation_error(exc)}") from exc
        duration = round(total_dur, 2)
        merge_mode = "streaming_ffmpeg"
    else:
        segments = await asyncio.gather(*[
            loop.run_in_executor(AUDIO_IO_EXECUTOR, _load_post, path) for path in chunk_paths
        ])
        for index, (_, pause_seconds) in enumerate(merge_inputs):
            if pause_seconds > 0:
                segments[index] += AudioSegment.silent(duration=int(round(pause_seconds * 1000)), frame_rate=segments[index].frame_rate)

        # Small plans retain edge fades, volume matching and crossfade.
        def _finalize(segs):
            if req.volume_match and len(segs) > 1:
                finite = [s.dBFS for s in segs if s.dBFS != float("-inf")]
                if finite:
                    avg_db = sum(finite) / len(finite)
                    segs = [s.apply_gain(avg_db - s.dBFS) if s.dBFS != float("-inf") else s for s in segs]
            # Explicit pauses define the exact timeline, so do not overlap them.
            cf_ms = 50 if req.crossfade and not any(pause for _, pause in merge_inputs) else 0
            merged_audio = merge_audio_segments(segs, crossfade_ms=cf_ms)
            if req.compressor:
                merged_audio = merged_audio.compress_dynamic_range(threshold=-20, ratio=2.0, attack=5, release=50)
            return merged_audio
        merged = await loop.run_in_executor(AUDIO_IO_EXECUTOR, _finalize, segments)

        def _write_outputs():
            merged.export(str(td / "final.wav"), format="wav")
            merged.set_frame_rate(44100).export(str(td / "final.mp3"), format="mp3", bitrate="320k")
            (td / "final.srt").write_text("\n".join(srt_lines), encoding="utf-8")
        try:
            await loop.run_in_executor(AUDIO_IO_EXECUTOR, _write_outputs)
        except Exception as exc:
            logger.exception("Merge failed task_id=%s", req.task_id)
            await task_manager.update(req.task_id, status="chunks_done", stage="merge_failed", error=_public_generation_error(exc))
            BUSY_TASKS.discard(req.task_id)
            raise HTTPException(500, f"Loi ghep audio: {_public_generation_error(exc)}") from exc
        duration = round(len(merged) / 1000, 2)
        merge_mode = "in_memory"

    await task_manager.update(
        req.task_id, status="done", progress=100, stage="done",
        audio_url=f"/tts/download_file?path={req.task_id}/{output_filename}",
        duration=duration, merge_mode=merge_mode, done_at=asyncio.get_running_loop().time(),
    )

    await _save_history(req.task_id)
    BUSY_TASKS.discard(req.task_id)

    return {"audio_url": f"/tts/download_file?path={req.task_id}/{output_filename}", "wav_url": f"/tts/download_file?path={req.task_id}/final.wav", "mp3_url": f"/tts/download_file?path={req.task_id}/final.mp3", "duration": duration, "merge_mode": merge_mode}


# ─── Segment metadata (for on-the-fly SRT generation) ───

async def _save_segments_meta(task_id: str):
    import json
    td = task_dir(task_id)
    task = await task_manager.get(task_id)
    if task and task.get("chunks"):
        segments = [{
            "text": c.get("text", ""),
            "duration": c.get("duration", 0),
            "speech_duration": c.get("speech_duration", c.get("duration", 0)),
            "pause_after": c.get("pause_after", 0),
            "speed": c.get("speed", 1.0),
        } for c in task["chunks"]]
        (td / "segments.json").write_text(json.dumps(segments, ensure_ascii=False), encoding="utf-8")

def _load_segments_meta(task_id: str) -> list[dict]:
    import json
    meta_path = task_path(task_id) / "segments.json"
    if not meta_path.exists():
        return []
    try:
        return json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception:
        return []


@app.get("/tts/download_file")
async def download_file(path: str = Query(...), format: str = Query("")):
    try:
        file_path = resolve_audio_path(TASK_AUDIO_ROOT, path)
    except TaskPathError as exc:
        raise HTTPException(400, "Duong dan file khong hop le") from exc
    if not file_path.exists():
        raise HTTPException(404, "File not found")

    target_fmt = format.lower() if format else ""
    if target_fmt == "srt":
        task_id = path.replace("\\", "/").split("/", 1)[0]
        try:
            srt_path = resolve_task_file(TASK_AUDIO_ROOT, task_id, "final.srt")
            segs = _load_segments_meta(task_id)
        except TaskPathError as exc:
            raise HTTPException(404, "SRT file not found") from exc
        if srt_path.exists():
            return FileResponse(str(srt_path), media_type="text/plain", headers={"Content-Disposition": 'attachment; filename="subtitles.srt"'})
        if segs:
            srt_lines = []
            cum_ms = 0
            for idx, s in enumerate(segs):
                dur_ms = int(s.get("duration", 0) * 1000)
                if dur_ms <= 0:
                    continue
                def _ms2srt(ms):
                    h, rem = divmod(ms, 3600000)
                    m, rem = divmod(rem, 60000)
                    s, ms = divmod(rem, 1000)
                    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
                srt_lines.append(str(idx + 1))
                srt_lines.append(f"{_ms2srt(cum_ms)} --> {_ms2srt(cum_ms + dur_ms)}")
                srt_lines.append(s.get("text", f"Segment {idx + 1}"))
                srt_lines.append("")
                cum_ms += dur_ms
            content = "\n".join(srt_lines)
            return Response(content=content, media_type="text/plain", headers={"Content-Disposition": 'attachment; filename="subtitles.srt"'})
        raise HTTPException(404, "SRT file not found")

    src_fmt = file_path.suffix.lstrip(".")
    if not target_fmt or (target_fmt == "mp3_320" and src_fmt == "mp3"):
        # Serve original file (already 320k or no conversion needed)
        media_type = "audio/mpeg" if src_fmt == "mp3" else "audio/wav"
        return FileResponse(str(file_path), media_type=media_type)

    # Format conversion
    if target_fmt not in ("mp3", "mp3_320", "wav"):
        target_fmt = "mp3"
    loop = asyncio.get_running_loop()
    audio = await loop.run_in_executor(None, AudioSegment.from_file, str(file_path))
    buf = io.BytesIO()
    if target_fmt == "mp3_320":
        await loop.run_in_executor(None, lambda: audio.export(buf, format="mp3", bitrate="320k"))
    elif target_fmt == "mp3":
        await loop.run_in_executor(None, lambda: audio.export(buf, format="mp3", bitrate="128k"))
    else:
        await loop.run_in_executor(None, lambda: audio.export(buf, format=target_fmt))
    buf.seek(0)
    media_type = "audio/mpeg" if target_fmt in ("mp3", "mp3_320") else "audio/wav"
    return Response(content=buf.read(), media_type=media_type)


async def _srt_result(req: SrtExportRequest):
    actual = req.timing == "actual"
    segments = req.segments or []
    if req.task_id:
        try:
            valid_task_id(req.task_id)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        task = await task_manager.get(req.task_id)
        if not task:
            raise HTTPException(404, "Khong tim thay task")
        segments = task.get("chunks", [])
    if actual and not req.task_id:
        raise HTTPException(400, "SRT theo audio that can task_id")
    try:
        return build_srt(
            segments,
            actual=actual,
            split_long=req.split_long,
            max_line_chars=req.max_line_chars,
            max_lines=req.max_lines,
            cue_texts=req.cue_texts,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/tts/srt/preview")
async def preview_srt(req: SrtExportRequest):
    result = await _srt_result(req)
    return {
        "content": result.content,
        "cue_count": result.cue_count,
        "duration": round(result.duration, 3),
        "timing": result.timing,
        "label": "SRT uoc tinh - chua dong bo audio" if result.timing.startswith("estimated") else "SRT theo thoi luong WAV tung segment",
    }


@app.post("/tts/srt/export")
async def export_srt(req: SrtExportRequest):
    result = await _srt_result(req)
    if req.task_id and req.timing == "actual":
        (task_dir(req.task_id) / "final.srt").write_text(result.content, encoding="utf-8")
    filename = f"subtitles_{req.timing}.srt"
    return Response(
        content=result.content.encode("utf-8"),
        media_type="application/x-subrip; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-SRT-Timing": result.timing,
            "X-SRT-Cues": str(result.cue_count),
        },
    )


@app.post("/tts/reset/{task_id}")
async def reset_task(task_id: str):
    task_id = _task_id_or_400(task_id)
    task = await task_manager.get(task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    td = task_path(task_id)
    preserved = {}
    if td.exists():
        for name in ("final.mp3", "final.wav", "final.srt"):
            fp = td / name
            if fp.exists():
                preserved[name] = fp.read_bytes()
        for f in td.iterdir():
            if f.name.startswith("chunk_"):
                f.unlink()
    await task_manager.reset(task_id)
    return {"status": "reset", "preserved_files": list(preserved.keys())}


# ─── Resource Download ───

_hf_api = None

def _get_hf_api():
    """Lazily initialize Hugging Face API client.

    Must not run at import/catalog/health/readiness time. Created only when a
    real HF metadata/download operation is requested.
    """
    global _hf_api
    if _hf_api is None:
        _hf_api = HfApi()
    return _hf_api

_dl_state = {}
_dl_lock = asyncio.Lock()
def get_hf_url(path: str, repo: str) -> str:
    base = "https://hf-mirror.com" if get_use_mirror() else "https://huggingface.co"
    return f"{base}/{repo}/resolve/main/{path}"

HF_URL = "https://huggingface.co/{repo}/resolve/main/{path}"

_PIPER_VOICES = [
    "adam1", "banmai", "chieuthanh", "cuc", "duyoryx3175", "lacphi",
    "maiphuong", "manhdung", "minhkhang", "minhquang", "minhthu",
    "mytam2", "mytam2794", "ngochuyen", "ngochuyennew", "ngocngan3701",
    "phuongtrang", "taian2", "taian4", "thanhphuong2", "thientam",
    "tranthanh3870", "vi_VN-vais1000-medium", "vietthao3886", "yannew",
]

def _resource_defs():
    """Build resource defs lazily/mode-aware.

    QA: never touch Path.home() or user-home HF cache; use QA-resolved paths only.
    Dev: preserve existing defaults.
    """
    mode = str(VOICE_PATHS.get("mode") or "").strip().lower()
    if mode == "qa":
        vieneu_local = str(get_resource_dir() / "huggingface" / "hub")
        f5_local = str(get_voices_dir())
    else:
        vieneu_local = str(Path.home() / ".cache" / "huggingface" / "hub")
        # dev keeps existing get_voices_dir() side effect/behavior
        f5_local = str(get_voices_dir())
    return [
        {
            "id": "vieneu",
            "label": "VieNeu-TTS Model (Medium-Low · 48kHz ONNX)",
            "desc": "VieNeu v3 Turbo weights + MOSS Audio Tokenizer (~330MB)",
            "repo_id": "pnnbao-ump/VieNeu-TTS-v3-Turbo",
            "files": ["vieneu_models"],
            "local_dir": vieneu_local,
        },
        {
            "id": "piper",
            "label": "Piper Voices (Low · CPU)",
            "repo_url": "https://huggingface.co/Hacht/CapCapResource/tree/main/piper-new",
            "repo_id": "Hacht/CapCapResource",
            "files": ["piper-new/voices.json", "piper-new/config.json"] + [f"piper-new/{v}.onnx" for v in _PIPER_VOICES],
            "local_dir": str(PIPER_DIR),
        },
        {
            "id": "f5_voices",
            "label": "Voice References",
            "desc": "Sample audio references for voice cloning (VieNeu, F5, OmniVoice)",
            "repo_url": "https://huggingface.co/Hacht/CapCapResource/tree/main/f5_voice",
            "repo_id": "Hacht/CapCapResource",
            "files": [f"f5_voice/{f}" for f in [
                "ai_hanh.mp3", "foxy.mp3", "lan.wav", "liam.mp3", "mai.mp3",
                "ngan_le.mp3", "ngan_nguyen.mp3", "nhat.mp3", "nhu.mp3",
                "nhung.mp3", "ninh_don.mp3", "phuong.mp3", "quynh_anh.mp3",
                "tham.mp3", "trieu_duong.mp3", "trung_caha.mp3", "tung.mp3",
            ]] + ["f5_voice/voices.json"],
            "local_dir": f5_local,
        },
    ]

_RESOURCE_DEFS = _resource_defs()

def _local_path(local_dir: Path, repo_path: str) -> Path:
    parts = Path(repo_path).parts
    if parts[0] in ("piper", "piper-new", "f5_voice"):
        return local_dir / Path(*parts[1:])
    return local_dir / Path(repo_path)

async def _get_file_sizes(repo_id, paths):
    loop = asyncio.get_running_loop()
    def _fetch():
        try:
            infos = _get_hf_api().get_paths_info(repo_id, paths)
            return {i.path: i.size for i in infos if i}
        except Exception:
            return {}
    return await loop.run_in_executor(None, _fetch)



def _get_rdef_local_dir(rid: str) -> Path:
    """Get the target local directory for a resource definition."""
    mode = str(VOICE_PATHS.get("mode") or "").strip().lower()
    rdef = next((r for r in _RESOURCE_DEFS if r["id"] == rid), None)
    if not rdef:
        return get_resource_dir()
    if rid == "vieneu":
        # Resolve through config/resource dir (QA never uses home cache).
        return get_resource_dir() / "huggingface" / "hub"
    if rid == "f5_voices":
        return get_voices_dir()
    local = Path(rdef["local_dir"])
    if mode == "qa":
        # Never return a user-home/external path in QA; confine to QA run root or shared read-only resource root.
        qa_root = VOICE_PATHS.get("qa_root")
        run_id = VOICE_PATHS.get("run_id")
        if qa_root and run_id:
            qrun = (Path(str(qa_root)) / str(run_id)).resolve()
            try:
                lp = local.resolve()
                if os.path.commonpath([str(lp), str(qrun)]) == str(qrun):
                    return local
            except Exception:
                pass
        resource_root = Path(get_resource_dir()).resolve()
        try:
            lp = local.resolve()
            if os.path.commonpath([str(lp), str(resource_root)]) == str(resource_root):
                return local
        except Exception:
            pass
        return get_resource_dir()
    return local

def _local_path(local_dir: Path, repo_path: str) -> Path:
    parts = Path(repo_path).parts
    if parts[0] in ("piper", "piper-new", "f5_voice"):
        return local_dir / Path(*parts[1:])
    return local_dir / Path(repo_path)

async def _get_file_sizes(repo_id, paths):
    loop = asyncio.get_running_loop()
    def _fetch():
        try:
            infos = _get_hf_api().get_paths_info(repo_id, paths)
            return {i.path: i.size for i in infos if i}
        except Exception:
            return {}
    return await loop.run_in_executor(None, _fetch)



def _get_rdef_local_dir(rid: str) -> Path:
    rdir = get_resource_dir()
    if rid == "piper":
        p_new = rdir / "piper-new"
        if p_new.exists() and any(p_new.glob("*.onnx")):
            return p_new
        return rdir / "piper"
    elif rid in ("f5", "omnivoice"):
        return rdir / "f5"
    elif rid == "f5_voices":
        return rdir / "f5" / "f5_voice"
    elif rid == "vieneu":
        return rdir / "huggingface" / "hub"
    return rdir / rid

def _is_vieneu_downloaded() -> bool:
    """Check if VieNeu-TTS model weights are present in allowed sources.

    QA mode: never inspect user-home HF cache; only inspect QA-allowed/read-only
    resource roots resolved by config. Dev keeps existing behavior.
    """
    mode = str(VOICE_PATHS.get("mode") or "").strip().lower()
    if mode == "qa":
        # QA: read-only allowed sources only (no Path.home, no network/download).
        candidates = [get_resource_dir() / "huggingface" / "hub"]
        for c in candidates:
            try:
                if not c.exists():
                    continue
                v3_dir = c / "models--pnnbao-ump--VieNeu-TTS-v3-Turbo"
                moss_dir = c / "models--OpenMOSS-Team--MOSS-Audio-Tokenizer-Nano-ONNX"
                if v3_dir.exists() and any(v3_dir.rglob("*.onnx")) and moss_dir.exists() and any(moss_dir.rglob("*.onnx")):
                    return True
            except Exception:
                # fail-closed/unknown -> treat as not downloaded
                continue
        return False

    cache = Path.home() / ".cache" / "huggingface" / "hub"
    for sub in cache.glob("models--pnnbao-ump--VieNeu-TTS-v3-Turbo*"):
        # ONNX weights are in a sub-directory, e.g. onnx_update/
        if any(sub.rglob("*.onnx")):
            return True
    # Also accept the new MOSS tokenizer cache as the 'downloaded' signal
    # (the tokenizer is the primary download target of the pre-download button)
    for sub in cache.glob("models--OpenMOSS-Team--MOSS-Audio-Tokenizer-Nano-ONNX*"):
        if any(sub.rglob("*.onnx")):
            return True
    # Fallback: check legacy known local paths
    local_candidates = [
        Path.home() / ".vieneu" / "weights" / "vieneu-turbo-cpu-latest",
        get_resource_dir() / "huggingface" / "hub",
    ]
    for c in local_candidates:
        v3_dir = c / "models--pnnbao-ump--VieNeu-TTS-v3-Turbo"
        moss_dir = c / "models--OpenMOSS-Team--MOSS-Audio-Tokenizer-Nano-ONNX"
        if v3_dir.exists() and any(v3_dir.rglob("*.onnx")) and moss_dir.exists() and any(moss_dir.rglob("*.onnx")):
            return True
    return False

async def _build_catalog():
    result = []
    mode = str(VOICE_PATHS.get("mode") or "").strip().lower()
    for rdef in _RESOURCE_DEFS:
        rid = rdef["id"]
        if rid == "vieneu":
            downloaded = _is_vieneu_downloaded()
            async with _dl_lock:
                dl_info = _dl_state.get(rid, {"status": "done" if downloaded else "none", "progress": 100 if downloaded else 0, "current_file": "", "error": ""})
            qa_note = "QA: local-only status; no home-cache/network check" if mode == "qa" else ""
            target_dir = str(_get_rdef_local_dir("vieneu")) if mode != "qa" else "QA_READ_ONLY_NOT_VERIFIED"
            result.append({
                "id": rid,
                "label": rdef["label"],
                "desc": (rdef["desc"] + (f" [{qa_note}]" if qa_note else "")),
                "repo_url": "https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo",
                "target_dir": target_dir,
                "total_files": 2,
                "existing_files": 2 if downloaded else 0,
                "total_size_mb": 330.0,
                "downloaded": downloaded,
                "status": dl_info["status"],
                "progress": dl_info["progress"],
                "current_file": dl_info["current_file"],
                "error": dl_info.get("error", ""),
            })
            continue

        # QA: offline/local-only catalog. No HfApi/network metadata calls.
        if mode == "qa":
            local_dir = _get_rdef_local_dir(rid)
            existing = 0
            for fp in rdef["files"]:
                try:
                    if _local_path(local_dir, fp).exists():
                        existing += 1
                except Exception:
                    pass
            async with _dl_lock:
                dl_info = _dl_state.get(rid, {"status":"none","progress":0,"current_file":"","error":""})
            result.append({
                "id": rid, "label": rdef["label"], "desc": rdef.get("desc", ""),
                "repo_url": rdef.get("repo_url", f"https://huggingface.co/{rdef['repo_id']}"),
                "target_dir": str(local_dir),
                "total_files": len(rdef["files"]), "existing_files": existing,
                "total_size_mb": None,
                "size_unverified": True,
                "downloaded": existing == len(rdef["files"]),
                "status": dl_info["status"], "progress": dl_info["progress"],
                "current_file": dl_info["current_file"], "error": dl_info.get("error",""),
            })
            continue

        sizes = await _get_file_sizes(rdef["repo_id"], rdef["files"])
        total_size = sum(sizes.values())
        size_mb = total_size / (1024 * 1024)
        local_dir = _get_rdef_local_dir(rid)
        existing = sum(1 for fp in rdef["files"] if _local_path(local_dir, fp).exists())
        async with _dl_lock:
            dl_info = _dl_state.get(rid, {"status":"none","progress":0,"current_file":"","error":""})
        result.append({
            "id": rid, "label": rdef["label"], "desc": rdef.get("desc", ""),
            "repo_url": rdef.get("repo_url", f"https://huggingface.co/{rdef['repo_id']}"),
            "target_dir": str(local_dir),
            "total_files": len(rdef["files"]), "existing_files": existing,
            "total_size_mb": round(size_mb, 1),
            "downloaded": existing == len(rdef["files"]),
            "status": dl_info["status"], "progress": dl_info["progress"],
            "current_file": dl_info["current_file"], "error": dl_info.get("error",""),
        })
    return result

async def _download_resource(rid: str):
    """Background task: download all files for a resource."""
    if rid == "vieneu":
        async with _dl_lock:
            _dl_state["vieneu"] = {"status": "downloading", "progress": 10, "current_file": "Downloading VieNeu-TTS models from HuggingFace...", "error": ""}
        try:
            loop = asyncio.get_running_loop()
            def _do_dl():
                from huggingface_hub import snapshot_download
                setup_hf_env()
                cdir = str(get_resource_dir() / "huggingface" / "hub")
                snapshot_download(
                    "pnnbao-ump/VieNeu-TTS-v3-Turbo",
                    cache_dir=cdir,
                    allow_patterns=[
                        "onnx_update/*",
                        "config.json",
                        "tokenizer.json",
                        "denoiser.onnx",
                        "speaker_encoder.onnx",
                    ]
                )
                snapshot_download(
                    "OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX",
                    cache_dir=cdir,
                )
            await loop.run_in_executor(None, _do_dl)
            async with _dl_lock:
                _dl_state["vieneu"] = {"status": "done", "progress": 100, "current_file": "", "error": ""}
        except Exception as e:
            async with _dl_lock:
                _dl_state["vieneu"] = {"status": "error", "progress": 0, "current_file": "", "error": str(e)}
        return

    rdef = next((r for r in _RESOURCE_DEFS if r["id"] == rid), None)
    if not rdef:
        return
    local_dir = _get_rdef_local_dir(rid)
    repo_id = rdef["repo_id"]
    files = rdef["files"]
    sizes = await _get_file_sizes(repo_id, files)
    total_bytes = sum(sizes.values())
    downloaded_bytes = sum(sizes.get(fp,0) for fp in files if _local_path(local_dir, fp).exists())
    async with _dl_lock:
        _dl_state[rid] = {"status":"downloading","progress":0,"current_file":"","error":""}
    try:
        for fp in files:
            target = _local_path(local_dir, fp)
            if target.exists():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            url = get_hf_url(fp, repo_id)
            async with _dl_lock:
                _dl_state[rid]["current_file"] = fp
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    resp.raise_for_status()
                    async with aiofiles.open(str(target), "wb") as f:
                        while True:
                            chunk = await resp.content.read(65536)
                            if not chunk:
                                break
                            await f.write(chunk)
                            if total_bytes > 0:
                                async with _dl_lock:
                                    _dl_state[rid]["progress"] = int(downloaded_bytes * 100 / total_bytes)
        async with _dl_lock:
            _dl_state[rid] = {"status":"done","progress":100,"current_file":"","error":""}
    except Exception as e:
        async with _dl_lock:
            _dl_state[rid] = {"status":"error","progress":0,"current_file":"","error":str(e)}


# ─── Storage Settings ───

class SettingsRequest(BaseModel):
    resource_dir: str | None = None
    use_mirror: bool | None = None

@app.get("/tts/settings")
async def get_settings():
    return {
        "resource_dir": str(get_resource_dir()),
        "default_resource_dir": str(get_default_resource_dir()),
        "use_mirror": get_use_mirror(),
    }

@app.post("/tts/settings")
async def update_settings(req: SettingsRequest):
    if req.use_mirror is not None:
        set_use_mirror(req.use_mirror)
    if req.resource_dir:
        try:
            new_dir = set_resource_dir(req.resource_dir)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        os.environ["HF_HOME"] = str(new_dir / "huggingface")
        piper_engine._models_dir = PIPER_DIR
        piper_engine._meta = piper_engine._load_meta()
    return {
        "status": "updated",
        "resource_dir": str(get_resource_dir()),
        "default_resource_dir": str(get_default_resource_dir()),
        "use_mirror": get_use_mirror(),
    }

@app.post("/tts/open_resource_folder")
async def open_resource_folder(req: dict):
    rid = req.get("resource_id", "")
    try:
        local_dir = _get_rdef_local_dir(rid)
    except Exception as exc:
        if str(VOICE_PATHS.get("mode") or "").strip().lower() == "qa":
            raise HTTPException(404, "QA resource folder is unavailable") from exc
        raise
    mode = str(VOICE_PATHS.get("mode") or "").strip().lower()
    if mode == "qa":
        # QA: never create production/resource dirs; never fallback.
        if not local_dir.exists() or not local_dir.is_dir():
            raise HTTPException(404, "QA resource folder is unavailable")
    else:
        local_dir.mkdir(parents=True, exist_ok=True)
    if not local_dir.exists() or not local_dir.is_dir():
        raise HTTPException(404, "Khong tim thay thu muc")
    import sys, subprocess
    if sys.platform == "win32":
        os.startfile(str(local_dir))
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(local_dir)])
    else:
        subprocess.Popen(["xdg-open", str(local_dir)])
    return {"status": "opened", "path": str(local_dir)}

@app.post("/tts/open_folder")
async def open_folder(req: dict = None):
    # C2-B2E: never mkdir/open an arbitrary/prod path in QA. Open only resolved resource dir.
    p = get_resource_dir()
    mode = str(VOICE_PATHS.get("mode") or "").strip().lower()
    if mode == "qa":
        qa_root = VOICE_PATHS.get("qa_root")
        run_id = VOICE_PATHS.get("run_id")
        if not qa_root or not run_id:
            raise HTTPException(400, "QA voice config invalid; open_folder blocked")
        # In QA, resource dir is shared read-only model source; allow opening only if it exists.
        # Never create it and never fallback to production.
        if not p.exists() or not p.is_dir():
            raise HTTPException(404, "QA resource folder is unavailable")
    else:
        p.mkdir(parents=True, exist_ok=True)
    if not p.exists() or not p.is_dir():
        raise HTTPException(404, "Khong tim thay thu muc")
    import sys, subprocess
    if sys.platform == "win32":
        os.startfile(str(p))
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(p)])
    else:
        subprocess.Popen(["xdg-open", str(p)])
    return {"status": "opened", "path": str(p)}

@app.get("/tts/resource_catalog")
async def resource_catalog():
    return await _build_catalog()

class StartDownloadRequest(BaseModel):
    resource_id: str

@app.post("/tts/start_download")
async def start_download(req: StartDownloadRequest):
    # C2-B2D: QA must not download/mutate shared model source or production cache.
    mode = str(VOICE_PATHS.get("mode") or "").strip().lower()
    if mode == "qa":
        raise HTTPException(403, "QA mode: model download is blocked (read-only shared model source)")
    rid = req.resource_id
    rdef = next((r for r in _RESOURCE_DEFS if r["id"] == rid), None)
    if not rdef:
        raise HTTPException(400, f"Unknown resource: {rid}")
    async with _dl_lock:
        if _dl_state.get(rid, {}).get("status") == "downloading":
            return {"status":"already_downloading"}
    asyncio.create_task(_download_resource(rid))
    return {"status":"started"}

@app.get("/tts/download_progress")
async def download_progress():
    async with _dl_lock:
        return dict(_dl_state)





# Dictionary endpoints (no import-time mkdir; paths resolved by config/PathManager).


def _read_csv(filename: str) -> list[dict]:
    path = CUSTOM_DICT_DIR / filename
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _write_csv(filename: str, fieldnames: list[str], rows: list[dict]):
    path = CUSTOM_DICT_DIR / filename
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def _get_csv_fieldnames(filename: str) -> list[str]:
    if filename == "acronyms.csv":
        return ["acronym", "transliteration"]
    return ["original", "transliteration"]


def _key_col(filename: str) -> str:
    return "acronym" if filename == "acronyms.csv" else "original"


async def _list_dict(filename: str) -> list[dict]:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, _read_csv, filename)


async def _save_dict(filename: str, key: str, value: str) -> list[dict]:
    loop = asyncio.get_running_loop()
    key_col = _key_col(filename)
    val_col = "transliteration"

    def _do():
        rows = _read_csv(filename)
        existing = None
        for r in rows:
            if r.get(key_col, "").strip().lower() == key.strip().lower():
                existing = r
                break
        if existing:
            existing[val_col] = value.strip()
        else:
            rows.append({key_col: key.strip(), val_col: value.strip()})
        _write_csv(filename, _get_csv_fieldnames(filename), rows)
        return rows

    rows = await loop.run_in_executor(None, _do)
    invalidate_normalizer_cache()
    return rows


async def _delete_dict(filename: str, key: str) -> list[dict]:
    loop = asyncio.get_running_loop()
    key_col = _key_col(filename)

    def _do():
        rows = _read_csv(filename)
        rows = [r for r in rows if r.get(key_col, "").strip().lower() != key.strip().lower()]
        _write_csv(filename, _get_csv_fieldnames(filename), rows)
        return rows

    rows = await loop.run_in_executor(None, _do)
    invalidate_normalizer_cache()
    return rows


@app.get("/tts/dict/acronyms")
async def get_acronyms():
    rows = await _list_dict("acronyms.csv")
    return {"entries": [{"key": r["acronym"], "value": r["transliteration"]} for r in rows]}


@app.post("/tts/dict/acronyms")
async def save_acronym(entry: DictEntry):
    rows = await _save_dict("acronyms.csv", entry.key, entry.value)
    return {"entries": [{"key": r["acronym"], "value": r["transliteration"]} for r in rows]}


@app.delete("/tts/dict/acronyms")
async def delete_acronym(key: str = Query(...)):
    rows = await _delete_dict("acronyms.csv", key)
    return {"entries": [{"key": r["acronym"], "value": r["transliteration"]} for r in rows]}


@app.get("/tts/dict/words")
async def get_words():
    rows = await _list_dict("non-vietnamese-words.csv")
    return {"entries": [{"key": r["original"], "value": r["transliteration"]} for r in rows]}


@app.post("/tts/dict/words")
async def save_word(entry: DictEntry):
    rows = await _save_dict("non-vietnamese-words.csv", entry.key, entry.value)
    return {"entries": [{"key": r["original"], "value": r["transliteration"]} for r in rows]}


@app.delete("/tts/dict/words")
async def delete_word(key: str = Query(...)):
    rows = await _delete_dict("non-vietnamese-words.csv", key)
    return {"entries": [{"key": r["original"], "value": r["transliteration"]} for r in rows]}


@app.get("/tts/pause_config")
async def get_pause_config():
    return _load_pause_config()


@app.post("/tts/pause_config")
async def save_pause_config(body: PauseConfigBody):
    _save_pause_config(body.config)
    return _load_pause_config()


# History
HISTORY_FILE = CUSTOM_DICT_DIR / "_history.json"
MAX_HISTORY = 30


async def _save_history(task_id: str):
    task = await task_manager.get(task_id)
    if not task or task.get("status") != "done":
        return
    import time as _time
    entry = {
        "id": task_id, "timestamp": _time.time(),
        "text": task["text"][:200], "voice_mode": task["voice_mode"],
        "voice_id": task["voice_id"], "audio_url": task.get("audio_url", ""),
        "duration": task.get("duration", 0), "output_format": task.get("output_format", "mp3"),
    }
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    history = []
    if HISTORY_FILE.exists():
        try:
            history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    history = [h for h in history if h.get("id") != task_id]
    history.insert(0, entry)
    history = history[:MAX_HISTORY]
    HISTORY_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")


@app.get("/tts/history")
async def get_history():
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return []


@app.delete("/tts/history/{history_id}")
async def delete_history(history_id: str):
    history = []
    if HISTORY_FILE.exists():
        try:
            history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    history = [h for h in history if h.get("id") != history_id]
    HISTORY_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"status": "deleted"}


@app.delete("/tts/history")
async def clear_history():
    HISTORY_FILE.write_text("[]", encoding="utf-8")
    return {"status": "cleared"}


def _task_is_busy(task: dict | None) -> bool:
    if not task:
        return False
    if str(task.get("task_id", "")) in BUSY_TASKS:
        return True
    if task.get("status") in {"processing", "merging"}:
        return True
    return any(chunk.get("status") == "generating" for chunk in task.get("chunks", []))


def _storage_snapshot() -> dict:
    active_bytes = directory_size(OUTPUT_DIR)
    preview_bytes = directory_size(PREVIEW_DIR)
    trash_bytes = directory_size(TRASH_DIR)
    cache_bytes = directory_size(CACHE_DIR)
    # Shared immutable model source root (not a QA cleanup target).
    model_bytes = directory_size(PROJECT_ROOT / "TTS_Resource")
    safe_cleanup = preview_bytes + directory_size(AUDIO_CACHE_DIR) + trash_bytes
    return {
        "audio_bytes": max(0, active_bytes - preview_bytes),
        "preview_bytes": preview_bytes,
        "cache_bytes": cache_bytes,
        "trash_bytes": trash_bytes,
        "model_bytes": model_bytes,
        "safe_cleanup_bytes": safe_cleanup,
    }


@app.get("/tts/library")
async def audio_library():
    try:
        return {
            "active": list_tasks(OUTPUT_DIR, "active"),
            "trash": list_tasks(TRASH_DIR, "trash"),
            "storage": _storage_snapshot(),
        }
    except Exception as exc:
        logger.exception("Unable to read audio library")
        raise HTTPException(500, "Khong the doc thu vien du lieu; xem backend log de biet chi tiet") from exc


@app.patch("/tts/library/{task_id}/name")
async def rename_library_task(task_id: str, req: RenameTaskRequest):
    try:
        path = safe_task_path(OUTPUT_DIR, task_id)
        write_display_name(path, req.display_name)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(404, "Khong tim thay task") from exc
    task = await task_manager.get(task_id)
    if task:
        await task_manager.update(task_id, display_name=req.display_name.strip()[:120])
    return task_summary(path, "active")


@app.post("/tts/library/{task_id}/trash")
async def trash_library_task(task_id: str):
    # Validate/contain task_id before any TaskManager manifest read/restore side effect.
    try:
        task_id = _task_id_or_400(task_id)
    except HTTPException:
        raise
    # Preflight real directory entry (reject symlink/junction/reparse) before task_manager.get().
    try:
        safe_task_path(OUTPUT_DIR, task_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    task = await task_manager.get(task_id)
    if _task_is_busy(task):
        raise HTTPException(409, "Khong the xoa task dang Generate, ghep hoac regenerate")
    async with TASK_MUTATION_LOCK:
        try:
            _, target = move_task(OUTPUT_DIR, TRASH_DIR, task_id)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        except FileNotFoundError as exc:
            raise HTTPException(404, "Khong tim thay task") from exc
        except FileExistsError as exc:
            raise HTTPException(409, "Task da co trong thung rac") from exc
        await task_manager.reset(task_id)
    return {"status": "trashed", "task_id": task_id, "size": directory_size(target)}


@app.post("/tts/library/{task_id}/open-folder")
async def open_library_task_folder(task_id: str):
    try:
        target = safe_task_path(OUTPUT_DIR, task_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if not target.is_dir():
        raise HTTPException(404, "Khong tim thay task")
    if os.name != "nt" or not hasattr(os, "startfile"):
        raise HTTPException(501, "Mo thu muc chi ho tro launcher Windows")
    os.startfile(str(target))
    return {"status": "opened"}


@app.post("/tts/library/{task_id}/restore")
async def restore_library_task(task_id: str):
    async with TASK_MUTATION_LOCK:
        try:
            _, target = move_task(TRASH_DIR, OUTPUT_DIR, task_id)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        except FileNotFoundError as exc:
            raise HTTPException(404, "Khong tim thay task trong thung rac") from exc
        except FileExistsError as exc:
            raise HTTPException(409, "Task dang ton tai trong thu vien") from exc
    return {"status": "restored", "task": task_summary(target, "active")}


@app.delete("/tts/library/{task_id}/permanent")
async def permanently_delete_library_task(task_id: str, confirm: bool = Query(False)):
    if not confirm:
        raise HTTPException(400, "Can xac nhan xoa vinh vien")
    async with TASK_MUTATION_LOCK:
        try:
            target = safe_task_path(TRASH_DIR, task_id)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        if not target.is_dir():
            raise HTTPException(404, "Task khong nam trong thung rac")
        before = directory_size(target)
        shutil.rmtree(target)
    return {"status": "deleted_permanently", "task_id": task_id, "freed_bytes": before}


@app.post("/tts/library/cleanup")
async def cleanup_storage(req: CleanupRequest):
    allowed = {"previews", "audio_cache", "trash"}
    categories = set(req.categories) & allowed
    candidates: list[Path] = []
    if "previews" in categories and PREVIEW_DIR.exists():
        candidates.extend(item for item in PREVIEW_DIR.iterdir() if item.is_file())
    cache_audio = AUDIO_CACHE_DIR
    if "audio_cache" in categories and cache_audio.exists():
        candidates.extend(item for item in cache_audio.rglob("*") if item.is_file())
    trash_targets: list[Path] = []
    if "trash" in categories:
        # When task_ids explicitly provided: validate each (fail-closed) and reject unsafe entries.
        # When cleaning all: enumerate names but skip unsafe/non-canonical entries (never resolve/delete target).
        if req.task_ids:
            ids = req.task_ids
            strict = True
        else:
            ids = [item.name for item in TRASH_DIR.iterdir()] if TRASH_DIR.exists() else []
            strict = False
        for task_id in ids:
            try:
                valid_task_id(task_id)
            except ValueError as exc:
                if strict:
                    raise HTTPException(400, str(exc)) from exc
                continue
            try:
                path = safe_task_path(TRASH_DIR, task_id)
            except ValueError as exc:
                if strict:
                    raise HTTPException(400, str(exc)) from exc
                continue
            # Only real existing directories; safe_task_path already rejects reparse/symlink/junction.
            try:
                st = os.lstat(path)
            except OSError:
                continue
            if not path.is_dir() or path.is_symlink():
                if strict:
                    raise HTTPException(400, "Duong dan task khong an toan")
                continue
            # Extra guard: reject reparse-point attribute even if surfaced oddly.
            attrs = getattr(st, "st_file_attributes", 0)
            if attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
                if strict:
                    raise HTTPException(400, "Duong dan task khong an toan")
                continue
            trash_targets.append(path)
    reclaimable = sum(item.stat().st_size for item in candidates if item.is_file()) + sum(directory_size(item) for item in trash_targets)
    if req.action != "execute":
        return {"action": "preflight", "reclaimable_bytes": reclaimable, "files": len(candidates), "tasks": len(trash_targets)}
    if not req.confirm:
        raise HTTPException(400, "Can xac nhan truoc khi don dep")
    before = _storage_snapshot()
    async with TASK_MUTATION_LOCK:
        for item in candidates:
            if item.is_file():
                item.unlink()
        for item in trash_targets:
            shutil.rmtree(item)
    after = _storage_snapshot()
    actual = sum(before[key] - after[key] for key in ("preview_bytes", "trash_bytes") if before[key] >= after[key])
    if "audio_cache" in categories:
        actual += max(0, before["cache_bytes"] - after["cache_bytes"])
    return {"action": "executed", "estimated_bytes": reclaimable, "freed_bytes": actual, "storage": after}


# V2 integration: the voice worker is API-only.  The user-facing UI is always
# the V2 shell; no TaoGiongDoc frontend is copied, mounted or exposed here.


if __name__ == "__main__":
    try:
        import uvicorn
        port = int(os.environ.get("V2_VOICE_PORT", "8130"))
        uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
    except Exception as e:
        import traceback
        with open(DATA_DIR / "worker-error.log", "w", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        print(f"\nFATAL: {e}\nSee modules/voice/data/worker-error.log for details.")
        raise


# Voice cloning endpoints from the source project are deliberately not copied.
# V2 exposes only the two prepared Piper voices and no cloning API.


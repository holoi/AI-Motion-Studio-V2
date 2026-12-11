"""V2-local voice runtime configuration.

Copied from TaoGiongDoc backend_cpu/config.py.  The only intentional changes are
root resolution (V2 module root instead of the external project) and FFmpeg
resolution through V2 configuration/PATH.  Timings, limits and algorithms stay
with the copied runtime.

C2-B1 path foundation: resolve voice-backend config-owned paths via PathManager.
- Development default remains identical (same paths, same import-time behavior).
- QA mode is explicit opt-in (AMS_PATH_MODE=qa + AMS_QA_ROOT + AMS_QA_RUN_ID).
- Invalid/partial QA config fails closed BEFORE any mkdir/write/env side effect.
- Resolve is pure (no mkdir/write). Side effects happen only after successful
  validation and only inside the resolved target root.
"""

import json
import os
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
VOICE_ROOT = Path(__file__).resolve().parent.parent

QA_WORKER_START_BLOCKED = "QA_WORKER_START_BLOCKED_UNTIL_BACKEND_ISOLATION"


class VoiceBackendPathError(ValueError):
    """Invalid/unsafe voice backend path config. Fail closed before side effects."""


def _import_path_manager():
    try:
        from path_manager import PathManager  # type: ignore
        return PathManager
    except Exception:
        tools_dir = PROJECT_ROOT / "tools"
        if str(tools_dir) not in sys.path:
            sys.path.insert(0, tools_dir)
        from path_manager import PathManager  # type: ignore
        return PathManager


def _norm_mode_env(env=None):
    env = os.environ if env is None else env
    mode_raw = (env.get("AMS_PATH_MODE") or "").strip()
    qa_root = (env.get("AMS_QA_ROOT") or "").strip()
    run_id = (env.get("AMS_QA_RUN_ID") or "").strip()
    return mode_raw, qa_root, run_id


def resolve_voice_backend_paths(env=None, project_root=None):
    """Resolve config-owned backend paths. PURE: no mkdir, no writes, no env mutation."""
    env = os.environ if env is None else env
    project_root = PROJECT_ROOT if project_root is None else Path(project_root).resolve()
    mode_raw, qa_root, run_id = _norm_mode_env(env)
    has_qa = bool(qa_root or run_id)

    # Shared immutable roots
    voice_root = project_root / "modules" / "voice"
    resource_dir = voice_root / "models"
    tools_dir = voice_root / "tools"
    piper_dir = resource_dir / "piper"

    if not mode_raw:
        if has_qa:
            raise VoiceBackendPathError("partial QA path config without AMS_PATH_MODE=qa")
        data_dir = voice_root / "data"
        return {
            "mode": "development",
            "source": "default",
            "project_root": str(project_root),
            "voice_root": str(voice_root),
            "resource_dir": str(resource_dir),
            "tools_dir": str(tools_dir),
            "piper_dir": str(piper_dir),
            "data_dir": str(data_dir),
            "custom_dict_dir": str(data_dir / "custom_dict"),
            "output_dir": str(data_dir / "audio"),
            "settings_file": str(data_dir / "settings.json"),
            "cache_dir": str(data_dir / "cache"),
            "hf_cache_dir": str(data_dir / "huggingface"),
            "logs_dir": str(voice_root / "logs"),
            "trash_dir": str(data_dir / "trash"),
            "qa_root": None,
            "run_id": None,
        }

    mode = mode_raw.lower()
    if mode in ("development", "dev"):
        if has_qa:
            raise VoiceBackendPathError("QA path config is not allowed when AMS_PATH_MODE=development")
        data_dir = voice_root / "data"
        return {
            "mode": "development",
            "source": "explicit-development",
            "project_root": str(project_root),
            "voice_root": str(voice_root),
            "resource_dir": str(resource_dir),
            "tools_dir": str(tools_dir),
            "piper_dir": str(piper_dir),
            "data_dir": str(data_dir),
            "custom_dict_dir": str(data_dir / "custom_dict"),
            "output_dir": str(data_dir / "audio"),
            "settings_file": str(data_dir / "settings.json"),
            "cache_dir": str(data_dir / "cache"),
            "hf_cache_dir": str(data_dir / "huggingface"),
            "logs_dir": str(voice_root / "logs"),
            "trash_dir": str(data_dir / "trash"),
            "qa_root": None,
            "run_id": None,
        }

    if mode != "qa":
        raise VoiceBackendPathError(f"invalid AMS_PATH_MODE: {mode_raw!r}")
    if not qa_root or not run_id:
        raise VoiceBackendPathError("AMS_PATH_MODE=qa requires AMS_QA_ROOT and AMS_QA_RUN_ID")
    if not os.path.isabs(qa_root):
        raise VoiceBackendPathError("AMS_QA_ROOT must be an absolute path")
    if not os.path.isdir(qa_root):
        raise VoiceBackendPathError("AMS_QA_ROOT must exist and be a directory")

    PathManager = _import_path_manager()
    try:
        pm = PathManager.for_qa(str(project_root), qa_root, run_id)
    except Exception as e:
        raise VoiceBackendPathError(f"invalid QA path config: {e}") from e

    data_dir = Path(pm.get("voice_data_root"))
    return {
        "mode": "qa",
        "source": "qa",
        "project_root": pm.get("source_project_root"),
        "voice_root": pm.get("source_voice_module_dir"),
        "resource_dir": pm.get("source_voice_models_dir"),
        "tools_dir": str(Path(pm.get("source_voice_module_dir")) / "tools"),
        "piper_dir": str(Path(pm.get("source_voice_models_dir")) / "piper"),
        "data_dir": str(data_dir),
        "custom_dict_dir": pm.get("voice_custom_dict_root"),
        "output_dir": pm.get("voice_audio_root"),
        "settings_file": pm.get("voice_settings_file"),
        "cache_dir": pm.get("voice_cache_root"),
        "hf_cache_dir": pm.get("voice_hf_cache_root"),
        "logs_dir": pm.get("voice_logs_root"),
        "trash_dir": pm.get("voice_trash_root"),
        "qa_root": str(pm.roots.qa_root),
        "run_id": pm.roots.run_id,
    }


# Resolve paths first (fail closed before side effects).
try:
    _VOICE_PATHS = resolve_voice_backend_paths(env=os.environ, project_root=PROJECT_ROOT)
except VoiceBackendPathError:
    raise
except Exception as _e:
    raise VoiceBackendPathError(f"invalid voice backend path config: {_e}") from _e

VOICE_MODE = _VOICE_PATHS["mode"]
VOICE_RUN_ID = _VOICE_PATHS["run_id"]
VOICE_QA_ROOT = _VOICE_PATHS["qa_root"]
VOICE_PATHS = dict(_VOICE_PATHS)

DATA_DIR = Path(_VOICE_PATHS["data_dir"])
RESOURCE_DIR = Path(_VOICE_PATHS["resource_dir"])
TOOLS_DIR = Path(_VOICE_PATHS["tools_dir"])
CUSTOM_DICT_DIR = Path(_VOICE_PATHS["custom_dict_dir"])
OUTPUT_DIR = Path(_VOICE_PATHS["output_dir"])
# Maintenance 04 — preview cache retention (env overridable, no scattered literals).
PREVIEW_CACHE_MAX_BYTES = int(os.environ.get("V2_PREVIEW_CACHE_MAX_BYTES", str(32 * 1024 * 1024)))
PREVIEW_CACHE_MAX_AGE_SECONDS = int(os.environ.get("V2_PREVIEW_CACHE_MAX_AGE_SECONDS", str(24 * 3600)))
PREVIEW_CACHE_MAX_FILES = int(os.environ.get("V2_PREVIEW_CACHE_MAX_FILES", "50"))

SETTINGS_FILE = Path(_VOICE_PATHS["settings_file"])


def _ensure_config_side_effects(paths=None):
    """Apply config-owned side effects AFTER validation.
    Dev: preserves existing behavior (mkdir custom_dict/output + setup_hf_env).
    QA: may create only inside validated QA run root; never production.
    """
    paths = _VOICE_PATHS if paths is None else paths
    if paths["mode"] == "qa":
        qa_root = paths.get("qa_root")
        if not qa_root or not os.path.isdir(qa_root):
            raise VoiceBackendPathError("AMS_QA_ROOT must exist and be a directory")
        qa_run = Path(qa_root) / str(paths["run_id"])
        qr = os.path.realpath(str(qa_run))
        for key in ("custom_dict_dir", "output_dir", "cache_dir", "hf_cache_dir", "logs_dir", "trash_dir"):
            p = Path(paths[key])
            pr = os.path.realpath(str(p))
            if os.path.commonpath([pr, qr]) != qr:
                raise VoiceBackendPathError(f"QA side effect path escapes QA run root: {key}")
            p.mkdir(parents=True, exist_ok=True)
        sp = Path(paths["settings_file"])
        pr = os.path.realpath(str(sp.parent))
        if os.path.commonpath([pr, qr]) != qr:
            raise VoiceBackendPathError("QA settings path escapes QA run root")
        sp.parent.mkdir(parents=True, exist_ok=True)
    else:
        # Development: preserve existing side effects.
        Path(paths["custom_dict_dir"]).mkdir(parents=True, exist_ok=True)
        Path(paths["output_dir"]).mkdir(parents=True, exist_ok=True)


def _env_path(key: str, default: str = "") -> Path:
    return Path(os.environ.get(key, default)) if os.environ.get(key) else Path(default)


def get_default_resource_dir() -> Path:
    return Path(_VOICE_PATHS["resource_dir"])


def get_resource_dir() -> Path:
    p = Path(_VOICE_PATHS["resource_dir"])
    # Shared model source root. In QA do not create/mutate; fail-closed if missing.
    if str(_VOICE_PATHS.get("mode")) == "qa":
        if not p.exists() or not p.is_dir():
            raise VoiceBackendPathError("QA resource_dir unavailable (read-only model source)")
        return p
    p.mkdir(parents=True, exist_ok=True)
    return p


def set_resource_dir(new_path: str) -> Path:
    requested = Path(new_path.strip()) if new_path.strip() else Path(_VOICE_PATHS["resource_dir"])
    if not requested.is_absolute():
        requested = VOICE_ROOT / requested
    p = requested.resolve()
    expected = Path(_VOICE_PATHS["resource_dir"]).resolve()
    if p != expected:
        raise ValueError("Voice module ch? d?ng th? m?c models n?i b? c?a V2")
    if str(_VOICE_PATHS.get("mode")) == "qa":
        # QA: never create/mutate shared model source. Settings stay in QA settings file.
        if not p.exists() or not p.is_dir():
            raise VoiceBackendPathError("QA resource_dir unavailable (read-only model source)")
    else:
        p.mkdir(parents=True, exist_ok=True)
    cfg = {}
    if SETTINGS_FILE.exists():
        try:
            cfg = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    cfg["resource_dir"] = "models"
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    return p

PIPER_DIR = Path(_VOICE_PATHS["piper_dir"])


def _resolve_tool(name: str) -> Path:
    configured_dir = os.environ.get("V2_FFMPEG_DIR", "").strip()
    configured_exe = os.environ.get(f"V2_{name.upper()}", "").strip()
    candidates = []
    if configured_exe:
        candidates.append(Path(configured_exe))
    if configured_dir:
        candidates.append(Path(configured_dir) / (name + ".exe"))
        candidates.append(Path(configured_dir) / name)
    found = shutil.which(name)
    if found:
        candidates.append(Path(found))
    candidates.append(VOICE_ROOT / "tools" / "ffmpeg" / "bin" / (name + ".exe"))
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return candidates[0] if candidates else Path(name)


FFMPEG_EXECUTABLE = _resolve_tool("ffmpeg")
FFPROBE_EXECUTABLE = _resolve_tool("ffprobe")
FFMPEG_DIR = FFMPEG_EXECUTABLE.parent


# Safety limits copied unchanged from TaoGiongDoc.  Long scripts must use the
# validated timeline-plan endpoint; one unscheduled request stays small.
MAX_TEXT_LENGTH = 5000
MAX_PLAN_TEXT_LENGTH = 50000
MAX_PLAN_SEGMENTS = 300
MAX_SEGMENT_LENGTH = 1000
PIPER_SAMPLE_RATE = 22050
CROSS_FADE_MS = 50

# Stage 1B.3: conservative trailing-silence handling for TTS chunk timing.
# Raw synthesized WAV is kept; trimmed derivative is used for merge/render when enabled.
TTS_TRAILING_SILENCE_TRIM_ENABLED = True
TTS_TRAILING_SILENCE_TRIM_DB = -35.0          # silence threshold (dBFS)
TTS_TRAILING_SILENCE_MIN_MS = 120              # only trim when trailing silence exceeds pad + this
TTS_TRAILING_SILENCE_PAD_MS = 120              # keep safety pad to avoid clipping Vietnamese finals
TTS_TRAILING_SILENCE_MIN_SPEECH_MS = 200       # never trim below this speech length
TTS_TRIM_VERSION = "trim-v1"                   # cache invalidation key when trim policy changes


def get_voices_dir() -> Path:
    p = get_resource_dir() / "f5" / "f5_voice"
    if str(_VOICE_PATHS.get("mode")) == "qa":
        # QA must not create/mutate shared model source.
        return p
    p.mkdir(parents=True, exist_ok=True)
    return p


def get_use_mirror() -> bool:
    if SETTINGS_FILE.exists():
        try:
            cfg = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            return bool(cfg.get("use_mirror", False))
        except Exception:
            pass
    return False


def set_use_mirror(val: bool) -> bool:
    cfg = {}
    if SETTINGS_FILE.exists():
        try:
            cfg = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    cfg["use_mirror"] = bool(val)
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    if val:
        os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
    else:
        os.environ.pop("HF_ENDPOINT", None)
    return bool(val)


def setup_hf_env():
    hf_dir = Path(_VOICE_PATHS["hf_cache_dir"])
    hf_hub = hf_dir / "hub"
    mode = str(_VOICE_PATHS.get("mode"))
    if mode == "qa":
        qa_root = _VOICE_PATHS.get("qa_root")
        run_id = _VOICE_PATHS.get("run_id")
        if not qa_root or not run_id:
            raise VoiceBackendPathError("QA hf cache config invalid")
        qr = os.path.realpath(str(Path(str(qa_root)) / str(run_id)))
        pr = os.path.realpath(str(hf_dir))
        if os.path.commonpath([pr, qr]) != qr:
            raise VoiceBackendPathError("QA hf cache escapes QA run root")
    hf_hub.mkdir(parents=True, exist_ok=True)
    os.environ["HF_HOME"] = str(hf_dir)
    os.environ["HUGGINGFACE_HUB_CACHE"] = str(hf_hub)
    if get_use_mirror():
        os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
    else:
        os.environ.pop("HF_ENDPOINT", None)


def ensure_runtime_paths(paths: dict | None = None) -> dict:
    """Explicitly apply config side effects (mkdir/env). Call from runtime entrypoints, not import."""
    p = _VOICE_PATHS if paths is None else paths
    _ensure_config_side_effects(p)
    setup_hf_env()
    return p


# NOTE: import must stay side-effect free (C2-B2C). Runtime entrypoints call ensure_runtime_paths().


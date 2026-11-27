"""V2-local voice runtime configuration.

Copied from TaoGiongDoc backend_cpu/config.py.  The only intentional changes are
root resolution (V2 module root instead of the external project) and FFmpeg
resolution through V2 configuration/PATH.  Timings, limits and algorithms stay
with the copied runtime.
"""

import json
import os
import shutil
from pathlib import Path

VOICE_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = VOICE_ROOT / "data"
RESOURCE_DIR = VOICE_ROOT / "models"
TOOLS_DIR = VOICE_ROOT / "tools"
CUSTOM_DICT_DIR = DATA_DIR / "custom_dict"
OUTPUT_DIR = DATA_DIR / "audio"
CUSTOM_DICT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SETTINGS_FILE = DATA_DIR / "settings.json"


def _env_path(key: str, default: str = "") -> Path:
    return Path(os.environ.get(key, default)) if os.environ.get(key) else Path(default)


def get_default_resource_dir() -> Path:
    return RESOURCE_DIR


def get_resource_dir() -> Path:
    p = RESOURCE_DIR
    p.mkdir(parents=True, exist_ok=True)
    return p


def set_resource_dir(new_path: str) -> Path:
    requested = Path(new_path.strip()) if new_path.strip() else RESOURCE_DIR
    if not requested.is_absolute():
        requested = VOICE_ROOT / requested
    p = requested.resolve()
    if p != RESOURCE_DIR.resolve():
        raise ValueError("Voice module chỉ sử dụng thư mục models nội bộ của V2")
    p.mkdir(parents=True, exist_ok=True)
    cfg = {}
    if SETTINGS_FILE.exists():
        try:
            cfg = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    cfg["resource_dir"] = "models"
    SETTINGS_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    return p


PIPER_DIR = RESOURCE_DIR / "piper"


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


def get_voices_dir() -> Path:
    p = get_resource_dir() / "f5" / "f5_voice"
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
    SETTINGS_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    if val:
        os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
    else:
        os.environ.pop("HF_ENDPOINT", None)
    return bool(val)


def setup_hf_env():
    hf_dir = DATA_DIR / "huggingface"
    hf_hub = hf_dir / "hub"
    hf_hub.mkdir(parents=True, exist_ok=True)
    os.environ["HF_HOME"] = str(hf_dir)
    os.environ["HUGGINGFACE_HUB_CACHE"] = str(hf_hub)
    if get_use_mirror():
        os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
    else:
        os.environ.pop("HF_ENDPOINT", None)


setup_hf_env()

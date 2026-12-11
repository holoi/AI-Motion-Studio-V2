"""Pure path resolution and containment for the voice backend.

The resolver is side-effect free: it creates no directory, opens no file, and
does not mutate the environment. Callers must resolve first and only create
directories when they actually write.

Development keeps the legacy locations:
- logs: modules/voice/logs
- preview cleanup record: modules/voice/data/cache/m4-preview-cleanup-record.json
- task audio: modules/voice/data/audio

QA moves all of them under <qa_root>/<run_id>/ through PathManager and fails
closed on invalid input. There is no production fallback.
"""

from __future__ import annotations

import os
import re
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Mapping

WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
TOOLS_DIR = WORKSPACE_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from m4_storage_lifecycle import PREVIEW_RECORD  # noqa: E402
from path_manager import PathManager  # noqa: E402


class BackendWritePathError(ValueError):
    """Invalid write-path configuration. Fail closed before any side effect."""


class TaskPathError(ValueError):
    """Invalid task ID, filename, or audio path. Never resolve outside its root."""


# Mirrors taogiongdoc.storage.TASK_ID_RE; task IDs are generated with
# uuid.uuid4().hex[:12]. Keep this contract exact rather than widening it.
_TASK_ID_RE = re.compile(r"^[0-9a-f]{12}$")


def _is_within(path: Path, root: Path) -> bool:
    try:
        child = os.path.normcase(os.path.realpath(str(path)))
        parent = os.path.normcase(os.path.realpath(str(root)))
        return os.path.commonpath([child, parent]) == parent
    except ValueError:
        return False


def _validate_task_id(task_id: str) -> str:
    if not isinstance(task_id, str) or not _TASK_ID_RE.fullmatch(task_id):
        raise TaskPathError("Task ID khong hop le")
    return task_id


def _validate_relative_path(value: str, label: str = "path") -> str:
    if not isinstance(value, str) or not value.strip():
        raise TaskPathError(f"{label} is required")
    raw = value.strip()
    if "\x00" in raw:
        raise TaskPathError(f"{label} contains a NUL byte")
    if os.path.isabs(raw) or raw.startswith(("\\\\", "//")):
        raise TaskPathError(f"{label} must be relative")
    if len(raw) >= 2 and raw[1] == ":" and raw[0].isalpha():
        raise TaskPathError(f"{label} must not be drive-qualified")
    normalized = raw.replace("\\", "/")
    if any(part in ("", ".", "..") for part in normalized.split("/")):
        raise TaskPathError(f"{label} contains an unsafe path segment")
    return normalized


def _contained_path(root: str | Path, relative: str) -> Path:
    root_path = Path(root).resolve()
    target = (root_path / relative).resolve()
    if not _is_within(target, root_path):
        raise TaskPathError(f"path escapes root: {target}")
    return target


def resolve_task_dir(audio_root: str | Path, task_id: str) -> Path:
    """Resolve a task directory without creating it."""
    _validate_task_id(task_id)
    return _contained_path(audio_root, task_id)


def resolve_task_file(audio_root: str | Path, task_id: str, filename: str) -> Path:
    """Resolve one file directly inside a task directory without creating it."""
    _validate_task_id(task_id)
    normalized = _validate_relative_path(filename, "filename")
    if "/" in normalized:
        raise TaskPathError("filename must be a single path segment")
    return _contained_path(audio_root, f"{task_id}/{normalized}")


def resolve_audio_path(audio_root: str | Path, relative_path: str) -> Path:
    """Resolve a relative audio path and prove canonical containment."""
    normalized = _validate_relative_path(relative_path)
    return _contained_path(audio_root, normalized)


def resolve_backend_write_paths(paths: Mapping[str, object]) -> dict:
    """Resolve LOG_DIR and the preview cleanup record path. No filesystem writes."""
    if not isinstance(paths, Mapping):
        raise BackendWritePathError("path mapping is required")

    mode = str(paths.get("mode") or "").strip().lower()
    project_root = str(paths.get("project_root") or "").strip()
    if not project_root:
        raise BackendWritePathError("project_root is required")

    try:
        if mode in ("development", "dev"):
            if paths.get("qa_root") or paths.get("run_id"):
                raise BackendWritePathError(
                    "QA path config is not allowed in development mode")
            pm = PathManager.for_development(project_root)
        elif mode == "qa":
            qa_root = str(paths.get("qa_root") or "").strip()
            run_id = str(paths.get("run_id") or "").strip()
            if not qa_root or not run_id:
                raise BackendWritePathError(
                    "QA mode requires qa_root and run_id")
            if not os.path.isabs(qa_root):
                raise BackendWritePathError("qa_root must be absolute")
            if not os.path.isdir(qa_root):
                raise BackendWritePathError(
                    "qa_root must exist and be a directory")
            pm = PathManager.for_qa(project_root, qa_root, run_id)
        else:
            raise BackendWritePathError(f"invalid path mode: {mode!r}")
    except BackendWritePathError:
        raise
    except Exception as exc:
        raise BackendWritePathError(f"invalid write-path config: {exc}") from exc

    log_dir = Path(pm.get("voice_logs_root"))
    record_file = Path(pm.get("voice_cache_root")) / PREVIEW_RECORD
    task_audio_root = Path(pm.get("voice_audio_root"))

    if pm.roots.mode == PathManager.MODE_QA:
        qa_run_root = Path(pm.roots.qa_root) / str(pm.roots.run_id)
        for label, target in (
            ("log_dir", log_dir),
            ("preview_cleanup_record_file", record_file),
            ("task_audio_root", task_audio_root),
        ):
            if not _is_within(target, qa_run_root):
                raise BackendWritePathError(
                    f"QA {label} escapes QA run root: {target}")

    return {
        "mode": pm.roots.mode,
        "project_root": pm.roots.project_root,
        "qa_root": pm.roots.qa_root,
        "run_id": pm.roots.run_id,
        "log_dir": str(log_dir),
        "preview_cleanup_record_file": str(record_file),
        "task_audio_root": str(task_audio_root),
    }


class LazyRotatingFileHandler(RotatingFileHandler):
    """RotatingFileHandler that opens its file and creates its directory only on first emit."""

    def __init__(self, filename, **kwargs):
        kwargs["delay"] = True
        super().__init__(filename, **kwargs)

    def emit(self, record):
        if self.stream is None:
            Path(self.baseFilename).parent.mkdir(parents=True, exist_ok=True)
        super().emit(record)

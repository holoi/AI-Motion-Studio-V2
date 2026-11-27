"""Safe, ID-based storage helpers for TaoGiongDoc task data."""

from __future__ import annotations

import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path


TASK_ID_RE = re.compile(r"^[0-9a-f]{12}$")


def valid_task_id(task_id: str) -> str:
    if not TASK_ID_RE.fullmatch(task_id or ""):
        raise ValueError("Task ID khong hop le")
    return task_id


def directory_size(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(item.stat().st_size for item in path.rglob("*") if item.is_file())


def safe_task_path(root: Path, task_id: str) -> Path:
    valid_task_id(task_id)
    root = root.resolve()
    candidate = (root / task_id).resolve()
    if candidate.parent != root:
        raise ValueError("Duong dan task khong an toan")
    return candidate


def read_manifest(task_dir: Path) -> dict:
    path = task_dir / "tts_task_manifest.json"
    if not path.is_file():
        return {}
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}


def task_summary(task_dir: Path, location: str) -> dict:
    manifest = read_manifest(task_dir)
    chunks = manifest.get("chunks", [])
    files = {}
    for name in ("final.wav", "final.mp3", "final.srt"):
        file = task_dir / name
        if file.is_file():
            files[name] = {"size": file.stat().st_size, "url": f"/tts/download_file?path={task_dir.name}/{name}" if location == "active" else None}
    created = manifest.get("created_at")
    if not created:
        created = datetime.fromtimestamp(task_dir.stat().st_ctime, timezone.utc).isoformat()
    elif isinstance(created, (int, float)):
        created = datetime.fromtimestamp(created, timezone.utc).isoformat()
    return {
        "task_id": task_dir.name,
        "display_name": manifest.get("display_name") or f"Task {task_dir.name}",
        "voice_id": manifest.get("voice_id"),
        "created_at": created,
        "segments": len(chunks),
        "duration": manifest.get("duration"),
        "status": manifest.get("status", "unknown"),
        "size": directory_size(task_dir),
        "files": files,
        "location": location,
        "can_resume": manifest.get("status") in {"paused", "partial", "error", "chunks_done"},
    }


def list_tasks(root: Path, location: str) -> list[dict]:
    if not root.exists():
        return []
    tasks = [task_summary(item, location) for item in root.iterdir() if item.is_dir() and TASK_ID_RE.fullmatch(item.name)]
    return sorted(tasks, key=lambda item: item["created_at"], reverse=True)


def move_task(source_root: Path, target_root: Path, task_id: str) -> tuple[Path, Path]:
    source = safe_task_path(source_root, task_id)
    target = safe_task_path(target_root, task_id)
    if not source.is_dir():
        raise FileNotFoundError(task_id)
    if target.exists():
        raise FileExistsError(task_id)
    target_root.mkdir(parents=True, exist_ok=True)
    shutil.move(str(source), str(target))
    return source, target


def write_display_name(task_dir: Path, display_name: str) -> None:
    manifest = read_manifest(task_dir)
    if not manifest:
        raise FileNotFoundError("Manifest khong ton tai")
    manifest["display_name"] = display_name.strip()[:120] or f"Task {task_dir.name}"
    temp = task_dir / "tts_task_manifest.tmp"
    temp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(task_dir / "tts_task_manifest.json")

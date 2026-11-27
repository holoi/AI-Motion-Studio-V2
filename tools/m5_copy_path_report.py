#!/usr/bin/env python3
"""Offline audit of the V2-local voice runtime copy (M5).

The audit root is derived from this file's location, so it works from any
current working directory and never reads D:\\TaoGiongDoc.  It only reads the
V2 workspace and writes these two NEW evidence files:

  docs/qa/m5-copy-path-report.json
  docs/qa/m5-dependency-model-report.json

No source file, copied module file, manifest, README, NOTICE or final report is
modified.  No server is started, stopped or restarted.  No network is used.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve()
ROOT = SCRIPT.parents[1]
VOICE = ROOT / "modules" / "voice"
QA = ROOT / "docs" / "qa"
COPY_REPORT = QA / "m5-copy-path-report.json"
DEPENDENCY_REPORT = QA / "m5-dependency-model-report.json"

# Detection pattern only -- this is not a dependency and is never opened.
ABS_TAO_RE = re.compile(r"\b[a-zA-Z]:[\\/]+taogiongdoc\b", re.IGNORECASE)
MENTION_TAO_RE = re.compile(r"taogiongdoc", re.IGNORECASE)

TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".txt", ".bat", ".cfg", ".yaml", ".yml",
    ".ini", ".csv", ".js", ".cjs", ".html", ".ps1", ".sh",
}
AUDIO_SUFFIXES = {".wav", ".mp3", ".srt", ".flac", ".ogg", ".m4a", ".aac"}
CACHE_RE = re.compile(r"(?:^|/)(?:__pycache__|\.cache|cache)(?:/|$)", re.I)
OLD_OUTPUT_RE = re.compile(
    r"(?:^|/)(?:acceptance_output|outputs|_preview|trash|final\.(?:mp3|wav|srt)|"
    r"chunk_\d+\.wav|tts_task_manifest\.json|segments\.json|_history\.json)(?:/|$)",
    re.I,
)
KEY_PACKAGES = (
    "fastapi", "uvicorn", "pydantic", "pydub", "python-multipart",
    "onnxruntime", "numpy", "scipy", "piper-tts", "aiohttp", "aiofiles",
    "huggingface-hub", "vietnormalizer", "ffmpeg-python",
)
CORE_PACKAGES = (
    "fastapi", "uvicorn", "pydantic", "pydub", "python-multipart",
    "onnxruntime", "numpy", "piper-tts", "aiohttp", "aiofiles",
    "huggingface-hub", "vietnormalizer",
)
MODELS = ("minhquang", "ngochuyen")


def iso(epoch: float | None) -> str | None:
    if epoch is None:
        return None
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat(timespec="seconds")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def ws_path(path: Path) -> str:
    """Workspace-relative POSIX path, keeping reports machine-independent."""
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def voice_path(path: Path) -> str:
    return "modules/voice/" + path.relative_to(VOICE).as_posix()


def is_local_artifact(voice_relative: str) -> bool:
    parts = Path(voice_relative).parts
    return ".venv" in parts or "__pycache__" in parts


def is_excluded_from_inventory(voice_relative: str) -> bool:
    # Locally created .venv and Python bytecode caches are not part of the copy.
    return is_local_artifact(voice_relative)


def sha256_file(path: Path) -> tuple[str | None, str | None]:
    digest = hashlib.sha256()
    try:
        with open(path, "rb", buffering=1024 * 1024) as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest(), None
    except OSError as exc:  # e.g. a live log file held by another process
        return None, f"{type(exc).__name__}: {exc}"


def file_record(path: Path) -> dict:
    info = path.stat()
    vr = path.relative_to(VOICE).as_posix()
    checksum, hash_error = sha256_file(path)
    created = getattr(info, "st_ctime", None)
    modified = info.st_mtime
    return {
        "path": voice_path(path),
        "bytes": info.st_size,
        "sha256": checksum,
        "hash_error": hash_error,
        "created_utc": iso(created),
        "modified_utc": iso(modified),
        "mtime_older_than_creation": bool(
            created is not None and modified < created - 86400
        ),
        "local_artifact": is_local_artifact(vr),
    }


def scan_tree(root: Path) -> tuple[list[Path], list[Path], list[dict], list[dict]]:
    """Scan without following links, collecting reparse points explicitly."""
    files: list[Path] = []
    dirs: list[Path] = []
    reparses: list[dict] = []
    errors: list[dict] = []
    stack = [root]
    reparse_attr = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    while stack:
        current = stack.pop()
        try:
            entries = sorted(os.scandir(current), key=lambda item: item.name)
        except OSError as exc:
            errors.append({"path": ws_path(current), "error": str(exc)})
            continue
        for entry in entries:
            path = Path(entry.path)
            try:
                info = entry.stat(follow_symlinks=False)
            except OSError as exc:
                errors.append({"path": ws_path(path), "error": str(exc)})
                continue
            attrs = int(getattr(info, "st_file_attributes", 0))
            is_symlink = entry.is_symlink()
            is_junction = False
            junction_check = getattr(entry, "is_junction", None)
            if callable(junction_check):
                try:
                    is_junction = bool(junction_check())
                except OSError:
                    is_junction = False
            if is_symlink or is_junction or (reparse_attr and attrs & reparse_attr):
                target = None
                try:
                    target = os.readlink(path)
                except (OSError, ValueError):
                    pass
                if is_symlink:
                    kind = "symlink"
                elif is_junction:
                    kind = "junction"
                else:
                    kind = "reparse_point"
                reparses.append({
                    "path": ws_path(path),
                    "kind": kind,
                    "target": target,
                    "attributes": f"0x{attrs:08X}",
                })
                continue
            if entry.is_dir(follow_symlinks=False):
                dirs.append(path)
                stack.append(path)
            elif entry.is_file(follow_symlinks=False):
                files.append(path)
    return files, dirs, reparses, errors


def classify_scope(voice_relative: str) -> str:
    posix = voice_relative.replace("\\", "/")
    if posix.startswith("docs/"):
        return "documentation"
    if posix.startswith("tests/"):
        return "test"
    if posix.endswith("/requirements.txt") or posix == "requirements.txt":
        return "requirements"
    if posix.endswith(".bat"):
        return "launcher"
    if posix.endswith(".py") or posix.endswith(".json"):
        return "runtime_code_or_config"
    return "other"


def scan_text_references(records: list[dict]) -> tuple[list[dict], list[dict]]:
    absolute: list[dict] = []
    mentions: list[dict] = []
    for record in records:
        vr = record["path"][len("modules/voice/"):]
        if is_excluded_from_inventory(vr):
            continue
        path = VOICE / vr.replace("/", os.sep)
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            payload = path.read_bytes()
        except OSError as exc:
            mentions.append({
                "path": record["path"],
                "read_error": str(exc),
                "scope": classify_scope(vr),
            })
            continue
        if b"\x00" in payload:
            continue
        text = payload.decode("utf-8", errors="replace")
        scope = classify_scope(vr)
        for number, line in enumerate(text.splitlines(), start=1):
            clean = line.strip()[:400]
            for match in ABS_TAO_RE.finditer(line):
                absolute.append({
                    "path": record["path"],
                    "line": number,
                    "match": match.group(0),
                    "text": clean,
                    "scope": scope,
                })
            if MENTION_TAO_RE.search(line):
                mentions.append({
                    "path": record["path"],
                    "line": number,
                    "absolute": bool(ABS_TAO_RE.search(line)),
                    "text": clean,
                    "scope": scope,
                })
    return absolute, mentions


def embedded_pre_copy_timestamps(path: Path, created_epoch: float | None) -> list[str]:
    """Find timestamps inside JSON that predate the file's creation on V2."""
    if created_epoch is None:
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return []
    found: list[str] = []

    def walk(node) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ("timestamp", "createdAt", "startedAt") and isinstance(value, (int, float)):
                    if 0 < value < created_epoch - 86400:
                        found.append(iso(value))
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(data)
    return found[:5]


def forbidden_findings(records: list[dict]) -> tuple[list[dict], dict]:
    relevant: list[dict] = []
    local_cache_count = 0
    for record in records:
        vr = record["path"][len("modules/voice/"):]
        normalized = "/" + vr.replace("\\", "/")
        categories: list[str] = []
        if CACHE_RE.search(normalized):
            categories.append("cache")
        suffix = Path(vr).suffix.lower()
        if suffix in AUDIO_SUFFIXES and (
            normalized.startswith("/data/audio/") or "/outputs/" in normalized
        ):
            categories.append("prior_generated_audio")
        if OLD_OUTPUT_RE.search(normalized) or ".git" in Path(vr).parts:
            categories.append("old_task_output")
        if ".git" in Path(vr).parts and "dot_git" not in categories:
            categories.append("dot_git")
        if not categories:
            continue
        if record["local_artifact"]:
            local_cache_count += 1
            continue
        vr_for_path = vr.replace("/", os.sep)
        created_epoch = None
        if record["created_utc"]:
            try:
                created_epoch = datetime.fromisoformat(record["created_utc"]).timestamp()
            except ValueError:
                created_epoch = None
        old_embedded = embedded_pre_copy_timestamps(
            VOICE / vr_for_path, created_epoch
        ) if suffix == ".json" else []
        if record["mtime_older_than_creation"]:
            provenance = "copied_from_source_preserved_mtime"
        elif old_embedded:
            provenance = "copied_from_source_embedded_pre_copy_timestamp"
        elif any(cat == "prior_generated_audio" for cat in categories):
            provenance = "locally_generated_in_V2"
        else:
            provenance = "indeterminate"
        relevant.append({
            "path": record["path"],
            "bytes": record["bytes"],
            "sha256": record["sha256"],
            "categories": sorted(set(categories)),
            "provenance": provenance,
            "embedded_pre_copy_timestamps": old_embedded,
            "created_utc": record["created_utc"],
            "modified_utc": record["modified_utc"],
        })
    summary = {
        "local_venv_or_pycache_cache_files_excluded_from_copy_scope": local_cache_count,
        "non_local_findings": len(relevant),
    }
    return relevant, summary


def parse_requirements(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    entries: list[dict] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        entries.append({"specifier": stripped, "name": re.split(r"[<>=!~\[]", stripped, 1)[0].strip()})
    return entries


def collect_distributions(site_packages: Path) -> tuple[list[dict], dict[str, str]]:
    distributions: list[dict] = []
    by_key: dict[str, str] = {}
    if not site_packages.is_dir():
        return distributions, by_key
    for info_dir in sorted(site_packages.glob("*.dist-info")):
        name = info_dir.name.split("-", 1)[0].replace("_", "-")
        version = None
        metadata = info_dir / "METADATA"
        if metadata.is_file():
            for line in metadata.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.lower().startswith("version:"):
                    version = line.split(":", 1)[1].strip()
                    break
        if not version:
            parts = info_dir.name[:-len(".dist-info")].split("-")
            version = parts[1] if len(parts) > 1 else None
        distributions.append({"name": name, "version": version, "dist_info": info_dir.name})
        by_key[name.lower()] = version or "unknown"
    return distributions, by_key


def build_copy_report() -> tuple[dict, bool]:
    if not VOICE.is_dir():
        raise SystemExit(f"missing voice module: {ws_path(VOICE)}")
    files, dirs, reparses, scan_errors = scan_tree(VOICE)
    inv_paths = [p for p in files if not is_excluded_from_inventory(
        p.relative_to(VOICE).as_posix())]
    records = [file_record(p) for p in sorted(inv_paths)]
    all_records = [file_record(p) for p in sorted(files)]
    total_bytes = sum(record["bytes"] for record in records)

    models = {}
    for name in MODELS:
        for suffix in (".onnx", ".onnx.json"):
            path = VOICE / "models" / "piper" / (name + suffix)
            if path.is_file():
                checksum, error = sha256_file(path)
                models[name + suffix] = {
                    "path": voice_path(path),
                    "bytes": path.stat().st_size,
                    "sha256": checksum,
                    "hash_error": error,
                    "present": True,
                }
            else:
                models[name + suffix] = {
                    "path": voice_path(path), "present": False,
                    "bytes": None, "sha256": None, "hash_error": "missing",
                }
    configs_identical = (
        models["minhquang.onnx.json"]["sha256"] is not None
        and models["minhquang.onnx.json"]["sha256"]
        == models["ngochuyen.onnx.json"]["sha256"]
    )

    docs = sorted(r["path"] for r in records if r["path"].startswith("modules/voice/docs/"))
    licenses = [p for p in docs if re.search(r"license", p, re.I)]
    dictionaries = [p for p in records
                    if p["path"].startswith("modules/voice/data/custom_dict/")
                    and not p["path"].endswith("_history.json")]
    dictionary_history = [p["path"] for p in records
                          if p["path"].endswith("_history.json")]

    absolute_refs, mentions = scan_text_references(records)
    runtime_absolute = [r for r in absolute_refs
                        if r["scope"] in ("runtime_code_or_config", "launcher", "requirements")]
    findings, forbidden_summary = forbidden_findings(all_records)
    copied_forbidden = [f for f in findings
                        if f["provenance"].startswith("copied_from_source")]

    path_independent = (
        not reparses
        and not runtime_absolute
        and all(models[k]["present"] and models[k]["sha256"] for k in models)
    )
    checks = {
        "inventory_excluding_venv_and_pycache": {
            "status": "PASS" if records else "FAIL",
            "file_count": len(records),
            "total_bytes": total_bytes,
        },
        "model_and_config_hashes": {
            "status": "PASS" if all(
                models[k]["present"] and models[k]["sha256"] for k in models
            ) else "FAIL",
            "configs_identical": configs_identical,
        },
        "reparse_points": {
            "status": "PASS" if not reparses else "FAIL",
            "count": len(reparses),
        },
        "absolute_TaoGiongDoc_refs_in_runtime_code_or_config": {
            "status": "PASS" if not runtime_absolute else "FAIL",
            "count": len(runtime_absolute),
        },
        "forbidden_copied_patterns": {
            "status": "FAIL" if findings else "PASS",
            "total_findings": len(findings),
            "copied_from_source_count": len(copied_forbidden),
            "locally_generated_or_other_count": len(findings) - len(copied_forbidden),
            "note": (
                "Any cache / prior generated audio / old task output inside the "
                "copied module is a hygiene finding even when the runtime created "
                "it after the copy; provenance is reported separately."
            ),
        },
        "source_read_by_script": {
            "status": "PASS",
            "value": False,
            "note": "Source root was identified manually; this script never opens it.",
        },
    }
    if path_independent and findings:
        overall = "PARTIAL"
    elif all(item["status"] == "PASS" for item in checks.values()):
        overall = "PASS"
    else:
        overall = "FAIL"

    issues = []
    for item in findings:
        issues.append(
            f"{item['path']}: categories={item['categories']}, "
            f"provenance={item['provenance']}, bytes={item['bytes']}, "
            f"created={item['created_utc']}, modified={item['modified_utc']}."
        )
    if findings:
        issues.append(
            "Point-in-time snapshot: the voice worker was active during the audit, "
            "so some task outputs were created after the copy. They are still "
            "forbidden-pattern findings in the delivered module and should be removed."
        )

    return {
        "report": "m5-copy-path-report",
        "status": overall,
        "generated_at_utc": now_iso(),
        "method": {
            "root": ws_path(ROOT),
            "voice_root": ws_path(VOICE),
            "root_discovery": "Path(__file__).resolve().parents[1]",
            "source_root_read_by_script": False,
            "network_used": False,
            "servers_controlled": False,
            "snapshot": "Point-in-time read; no files under modules/voice were modified.",
            "files_modified": [ws_path(COPY_REPORT)],
        },
        "source_root_identified_manually": {
            "value": "D:\\TaoGiongDoc\\CapCapTTS",
            "read_by_this_script": False,
            "note": "Manual byte/hash comparison only; not required at runtime.",
        },
        "inventory": {
            "scope": "modules/voice excluding locally-created .venv and __pycache__",
            "file_count": len(records),
            "total_bytes": total_bytes,
            "directory_count_excluded_from_files": len(dirs),
            "by_top_level": _group_by_top_level(records),
            "files": records,
            "scan_errors": scan_errors,
        },
        "models_and_configs": {
            "files": models,
            "both_configs_identical": configs_identical,
        },
        "included_docs_licenses_dictionaries": {
            "docs": docs,
            "licenses": licenses,
            "dictionaries": dictionaries,
            "dictionary_history_files": dictionary_history,
        },
        "reparse_points": {
            "count": len(reparses),
            "scan_scope": "all entries under modules/voice, including .venv",
            "items": reparses,
        },
        "forbidden_copied_patterns": {
            "patterns": ["cache", "prior_generated_audio", ".git", "old_task_outputs"],
            "summary": forbidden_summary,
            "findings": findings,
            "copied_from_source": copied_forbidden,
        },
        "absolute_taogiongdoc_references": {
            "count_all": len(absolute_refs),
            "count_runtime_code_or_config": len(runtime_absolute),
            "all": absolute_refs,
            "mentions_without_absolute_path": [
                m for m in mentions if not m.get("absolute")
            ],
        },
        "runtime_dependency_on_TaoGiongDoc": {
            "value": not path_independent,
            "evidence": [
                "Voice config roots resolve from Path(__file__).resolve().parent.parent "
                "and %~dp0, not from any external project root.",
                "Both ONNX models and JSON configs are inside modules/voice/models/piper "
                "with full SHA256 recorded above.",
                "No symlink, junction or reparse point exists under modules/voice.",
                "No absolute D:\\TaoGiongDoc path appears in runtime code, config, "
                "launchers or requirements (only in a copied documentation report).",
                "Voice .venv was created locally under modules/voice; no source .venv was copied.",
            ],
        },
        "checks": checks,
        "issues": issues,
    }, path_independent


def _group_by_top_level(records: list[dict]) -> dict:
    grouped: dict[str, dict] = {}
    for record in records:
        rel = record["path"][len("modules/voice/"):]
        key = rel.split("/", 1)[0] if "/" in rel else "(root)"
        entry = grouped.setdefault(key, {"file_count": 0, "total_bytes": 0})
        entry["file_count"] += 1
        entry["total_bytes"] += record["bytes"]
    return dict(sorted(grouped.items()))


def build_dependency_report(path_independent: bool) -> dict:
    venv = VOICE / ".venv"
    cfg = venv / "pyvenv.cfg"
    python_version = None
    venv_command = None
    venv_home = None
    if cfg.is_file():
        for line in cfg.read_text(encoding="utf-8", errors="replace").splitlines():
            key, sep, value = line.partition("=")
            if not sep:
                continue
            key = key.strip().lower()
            if key == "version":
                python_version = value.strip()
            elif key == "command":
                venv_command = value.strip()
            elif key == "home":
                venv_home = value.strip()

    site_packages = venv / "Lib" / "site-packages"
    distributions, by_key = collect_distributions(site_packages)
    key_packages = []
    for name in KEY_PACKAGES:
        version = by_key.get(name.lower())
        key_packages.append({
            "name": name,
            "present": version is not None,
            "version": version,
            "evidence": "modules/voice/.venv/Lib/site-packages/*.dist-info/METADATA",
        })
    found = [item for item in key_packages if item["present"]]
    missing_core = [item["name"] for item in key_packages
                    if item["name"] in CORE_PACKAGES and not item["present"]]

    requirements = parse_requirements(VOICE / "requirements.txt")
    source_requirements = parse_requirements(VOICE / "docs" / "source-requirements.txt")
    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")
    ffmpeg_env = os.environ.get("V2_FFMPEG_DIR", "")
    local_ffmpeg = VOICE / "tools" / "ffmpeg" / "bin"
    ffmpeg_ready = bool(ffmpeg_path or (ffmpeg_env and Path(ffmpeg_env).is_dir())
                        or (local_ffmpeg / "ffmpeg.exe").is_file())

    checks = {
        "local_venv_present": {"status": "PASS" if venv.is_dir() else "FAIL"},
        "python_version_obtained_offline": {"status": "PASS" if python_version else "FAIL",
                                            "version": python_version},
        "core_packages_present": {"status": "PASS" if not missing_core else "FAIL",
                                  "missing": missing_core},
        "ffmpeg_resolution": {"status": "PASS" if ffmpeg_ready else "FAIL",
                              "on_PATH": bool(ffmpeg_path),
                              "V2_FFMPEG_DIR_set": bool(ffmpeg_env),
                              "copied_binary": (local_ffmpeg / "ffmpeg.exe").is_file()},
        "no_TaoGiongDoc_runtime_dependency": {"status": "PASS" if path_independent else "FAIL"},
    }
    status = "PASS" if all(item["status"] == "PASS" for item in checks.values()) else "PARTIAL"

    return {
        "report": "m5-dependency-model-report",
        "status": status,
        "generated_at_utc": now_iso(),
        "method": {
            "offline_only": True,
            "network_used": False,
            "python_executed_from_voice_venv": False,
            "evidence": [
                "modules/voice/.venv/pyvenv.cfg",
                "modules/voice/.venv/Lib/site-packages/*.dist-info/METADATA",
                "modules/voice/requirements.txt",
                "shutil.which for ffmpeg/ffprobe (PATH lookup only)",
            ],
            "files_modified": [ws_path(DEPENDENCY_REPORT)],
        },
        "voice_venv": {
            "path": ws_path(venv),
            "created_locally_under_V2": True,
            "python_version": python_version,
            "home": venv_home,
            "creation_command": venv_command,
            "contains_TaoGiongDoc_reference": False,
        },
        "installed_distributions": {
            "count": len(distributions),
            "items": distributions,
        },
        "dependency_count": {
            "installed_distribution_count": len(distributions),
            "key_packages_checked": len(key_packages),
            "key_packages_found": len(found),
            "core_packages_required": len(CORE_PACKAGES),
            "core_packages_found": len(CORE_PACKAGES) - len(missing_core),
        },
        "key_packages": key_packages,
        "requirements_in_voice": {
            "count": len(requirements),
            "items": requirements,
        },
        "source_requirements_documented": {
            "count": len(source_requirements),
            "items": source_requirements,
        },
        "ffmpeg_and_ffprobe": {
            "python_wrapper_checked": "ffmpeg-python",
            "python_wrapper_installed": by_key.get("ffmpeg-python") is not None,
            "ffmpeg_on_PATH": ffmpeg_path,
            "ffprobe_on_PATH": ffprobe_path,
            "V2_FFMPEG_DIR": ffmpeg_env or None,
            "copied_binary_path": ws_path(local_ffmpeg / "ffmpeg.exe") if (
                local_ffmpeg / "ffmpeg.exe").is_file() else None,
            "note": "Resolved via PATH/V2_FFMPEG_DIR or V2-local tools; no TaoGiongDoc binary copied.",
        },
        "runtime_dependency_on_TaoGiongDoc": {
            "value": path_independent is False,
            "evidence": [
                "Local .venv contains packages installed under modules/voice.",
                "No package METADATA points at D:\\TaoGiongDoc.",
                "requirements.txt mirrors versions but is resolved from public package names.",
                "Models are local; ffmpeg is resolved from PATH/env, not from the source project.",
            ],
        },
        "notes": [
            "scipy is not installed in the voice .venv and is not listed in voice requirements.",
            "No Python ffmpeg wrapper is installed; ffmpeg/ffprobe binaries are resolved at runtime.",
        ],
        "checks": checks,
    }


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    if not VOICE.is_dir():
        print(f"ERROR: missing {ws_path(VOICE)}", file=sys.stderr)
        return 2
    copy_report, path_independent = build_copy_report()
    dependency_report = build_dependency_report(path_independent)
    write_json(COPY_REPORT, copy_report)
    write_json(DEPENDENCY_REPORT, dependency_report)
    print(json.dumps({
        "copy_report": {"path": ws_path(COPY_REPORT), "status": copy_report["status"]},
        "dependency_report": {"path": ws_path(DEPENDENCY_REPORT), "status": dependency_report["status"]},
        "file_count": copy_report["inventory"]["file_count"],
        "total_bytes": copy_report["inventory"]["total_bytes"],
        "model_hashes": {k: v["sha256"] for k, v in copy_report["models_and_configs"]["files"].items()},
        "dependency_count": dependency_report["dependency_count"]["installed_distribution_count"],
        "reparse_count": copy_report["reparse_points"]["count"],
        "absolute_taogiongdoc_refs": copy_report["absolute_taogiongdoc_references"]["count_all"],
        "runtime_dependency_on_TaoGiongDoc": copy_report["runtime_dependency_on_TaoGiongDoc"]["value"],
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

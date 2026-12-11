#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Path Manager foundation (Stage C1) - pure path resolution and validation.

This module resolves canonical project/QA paths and validates layout isolation.
It is intentionally side-effect free:

- No directory/file creation.
- No file writes, deletes, moves.
- No process launches.
- No network.
- No environment-variable driven runtime wiring.
- No import-time filesystem mutation.

C1 is NOT integrated into runtime modules. Existing modules still use their
current path logic until later integration stages.
"""

from __future__ import annotations

from dataclasses import dataclass
import os
import posixpath
import re
from typing import Dict, Mapping, Tuple

SCHEMA_VERSION = "ams-path-manager/1"
DEFAULT_VOICE_PORT = 8130

# run_id is a single safe path segment. No separators, no dots-only, no drive/UNC.
_RUN_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")


def _is_unc(path: str) -> bool:
    return path.startswith("\\\\") or path.startswith("//")


def _is_abs_or_drive(path: str) -> bool:
    # Reject absolute paths and drive-qualified/UNC forms for run_id / relative roots.
    if not path:
        return False
    if os.path.isabs(path):
        return True
    if _is_unc(path):
        return True
    # Windows drive letter like C:foo or C:\foo
    if len(path) >= 2 and path[1] == ":" and path[0].isalpha():
        return True
    return False


def _norm_abs(path: str, *, label: str) -> str:
    if not isinstance(path, str) or not path.strip():
        raise ValueError(f"{label} must be a non-empty path")
    raw = path.strip()
    if not _is_abs_or_drive(raw):
        # We require explicit absolute roots to avoid cwd dependence.
        raise ValueError(f"{label} must be an absolute path: {raw!r}")
    # normpath collapses .. segments; realpath resolves symlinks for containment.
    normalized = os.path.normpath(os.path.abspath(raw))
    real = os.path.realpath(normalized)
    return real


def _join(root: str, *parts: str) -> str:
    # Join then normalize/realpath to a canonical absolute path.
    return os.path.realpath(os.path.normpath(os.path.join(root, *parts)))


def _is_within(path: str, parent: str) -> bool:
    """True when path is the same as or a descendant of parent.

    Uses realpath + commonpath semantics; never string-prefix matching.
    """
    try:
        common = os.path.commonpath([path, parent])
    except ValueError:
        # Different drives on Windows.
        return False
    return common == parent


def _validate_run_id(run_id: str) -> str:
    if not isinstance(run_id, str) or not run_id:
        raise ValueError("run_id is required")
    if run_id in {".", ".."}:
        raise ValueError(f"run_id is not allowed: {run_id!r}")
    if "/" in run_id or "\\" in run_id:
        raise ValueError("run_id must be a single path segment")
    if _is_abs_or_drive(run_id):
        raise ValueError("run_id must not be an absolute or drive-qualified path")
    # Reject any traversal-like segment or hidden weirdness.
    if ".." in run_id.split("/"):
        raise ValueError("run_id must not contain traversal segments")
    if not _RUN_ID_RE.fullmatch(run_id):
        raise ValueError(
            "run_id must match [A-Za-z0-9][A-Za-z0-9._-]{0,127} (single segment)"
        )
    # Extra guard: normalize as posix segment; must remain unchanged.
    if posixpath.normpath(run_id) != run_id:
        raise ValueError("run_id normalizes to a different value")
    return run_id


@dataclass(frozen=True)
class PathRoots:
    """Resolved roots for one layout.

    immutable roots are read-only source assets (always resolved from project
    source root). mutable roots are writable data locations that must be
    isolated under the QA run root when in QA mode.
    """

    mode: str  # "development" | "qa"
    schema_version: str
    project_root: str
    qa_root: str | None
    run_id: str | None
    immutable: Mapping[str, str]
    mutable: Mapping[str, str]

    def as_dict(self) -> Dict[str, object]:
        return {
            "schemaVersion": self.schema_version,
            "mode": self.mode,
            "projectRoot": self.project_root,
            "qaRoot": self.qa_root,
            "runId": self.run_id,
            "immutable": dict(self.immutable),
            "mutable": dict(self.mutable),
        }

    def all_paths(self) -> Dict[str, str]:
        merged: Dict[str, str] = {}
        merged.update(self.immutable)
        merged.update(self.mutable)
        return merged


class PathManager:
    """Pure path resolver/validator. No filesystem mutation, no runtime wiring."""

    MODE_DEVELOPMENT = "development"
    MODE_QA = "qa"

    # Relative paths as currently used by production modules (repo-root based).
    # These are the compatibility contract for development mode.
    _IMMUTABLE_REL: Dict[str, Tuple[str, ...]] = {
        "source_project_root": (),
        "source_characters_dir": ("characters",),
        "source_runtime_dir": ("runtime",),
        "source_actions_dir": ("actions",),
        "source_presets_dir": ("presets",),
        "source_scenes_dir": ("v2", "scenes"),  # scene source/templates live here today
        "source_configs_dir": ("configs",),
        "source_static_configs_dir": ("v2", "data"),
        "source_voice_models_dir": ("modules", "voice", "models"),
        "source_voice_module_dir": ("modules", "voice"),
        "source_vendor_dir": ("vendor",),
        "source_tools_dir": ("tools",),
    }

    # Mutable roots that are currently fixed to production locations.
    _MUTABLE_REL_DEFAULT: Dict[str, Tuple[str, ...]] = {
        # user/project data
        "projects_root": ("v2", "projects"),
        "projects_trash_root": ("v2", "projects", ".trash"),
        "director_projects_root": ("v2", "data", "director", "projects"),
        # scene/composition generated data (same physical dirs today; modeled separately)
        "scene_compositions_root": ("v2", "scenes"),
        "scene_audio_root": ("v2", "scenes", "audio"),
        # render
        "render_root": ("v2", "render"),
        "render_director_root": ("v2", "render", "director"),
        "render_jobs_root": ("v2", "render", "jobs"),
        "output_root": ("v2", "output"),
        # voice mutable/runtime data
        "voice_data_root": ("modules", "voice", "data"),
        "voice_audio_root": ("modules", "voice", "data", "audio"),
        "voice_trash_root": ("modules", "voice", "data", "trash"),
        "voice_preview_cache_root": ("modules", "voice", "data", "audio", "_preview"),
        "voice_cache_root": ("modules", "voice", "data", "cache"),
        "voice_hf_cache_root": ("modules", "voice", "data", "huggingface"),
        "voice_custom_dict_root": ("modules", "voice", "data", "custom_dict"),
        "voice_settings_file": ("modules", "voice", "data", "settings.json"),
        "voice_registry_file": ("modules", "voice", "registry", "voices.json"),
        "voice_logs_root": ("modules", "voice", "logs"),
        # runtime / temp
        "run_root": ("run",),
        "voice_worker_state_file": ("run", "voice-service.json"),
        "voice_worker_log_file": ("run", "voice.log"),
        "projects_lock_file": ("v2", "projects", ".m5-projects.lock"),
    }

    # For QA mode, mutable paths are remapped under <qa_root>/<run_id>/...
    # The relative layout keeps the same semantic shape to ease future integration.
    _MUTABLE_REL_QA: Dict[str, Tuple[str, ...]] = {
        "projects_root": ("v2", "projects"),
        "projects_trash_root": ("v2", "projects", ".trash"),
        "director_projects_root": ("v2", "data", "director", "projects"),
        "scene_compositions_root": ("v2", "scenes"),
        "scene_audio_root": ("v2", "scenes", "audio"),
        "render_root": ("v2", "render"),
        "render_director_root": ("v2", "render", "director"),
        "render_jobs_root": ("v2", "render", "jobs"),
        "output_root": ("v2", "output"),
        "voice_data_root": ("modules", "voice", "data"),
        "voice_audio_root": ("modules", "voice", "data", "audio"),
        "voice_trash_root": ("modules", "voice", "data", "trash"),
        "voice_preview_cache_root": ("modules", "voice", "data", "audio", "_preview"),
        "voice_cache_root": ("modules", "voice", "data", "cache"),
        "voice_hf_cache_root": ("modules", "voice", "data", "huggingface"),
        "voice_custom_dict_root": ("modules", "voice", "data", "custom_dict"),
        "voice_settings_file": ("modules", "voice", "data", "settings.json"),
        "voice_registry_file": ("modules", "voice", "registry", "voices.json"),
        "voice_logs_root": ("modules", "voice", "logs"),
        "run_root": ("run",),
        "voice_worker_state_file": ("run", "voice-service.json"),
        "voice_worker_log_file": ("run", "voice.log"),
        "projects_lock_file": ("v2", "projects", ".m5-projects.lock"),
    }

    # Keys that are "source" roots but physically colocated with generated files today.
    # We expose them as immutable read roots; QA mutable writes go to scene_compositions_root.
    # This makes the split explicit without moving data.
    _COLOCATED_SOURCE_READ = {
        "source_scenes_dir": "scene_compositions_root",
    }

    def __init__(self, roots: PathRoots):
        self._roots = roots

    @property
    def roots(self) -> PathRoots:
        return self._roots

    # ---- constructors ----
    @classmethod
    def for_development(cls, project_root: str) -> "PathManager":
        """Resolve default/current production-compatible paths from project root."""
        project = _norm_abs(project_root, label="project_root")
        immutable = {
            name: _join(project, *parts)
            for name, parts in cls._IMMUTABLE_REL.items()
        }
        mutable = {
            name: _join(project, *parts)
            for name, parts in cls._MUTABLE_REL_DEFAULT.items()
        }
        roots = PathRoots(
            mode=cls.MODE_DEVELOPMENT,
            schema_version=SCHEMA_VERSION,
            project_root=project,
            qa_root=None,
            run_id=None,
            immutable=immutable,
            mutable=mutable,
        )
        pm = cls(roots)
        pm.validate_layout()
        return pm

    @classmethod
    def for_qa(cls, project_root: str, qa_root: str, run_id: str) -> "PathManager":
        """Resolve a QA-isolated layout.

        Mutable roots are placed under <qa_root>/<run_id>/...
        Immutable/source roots stay under project_root.
        Fails closed on invalid input or overlap.
        """
        project = _norm_abs(project_root, label="project_root")
        qa_base = _norm_abs(qa_root, label="qa_root")
        safe_run_id = _validate_run_id(run_id)
        qa_run_root = _join(qa_base, safe_run_id)

        # Fail closed: qa run root must be inside qa_base (defends symlink escape).
        if not _is_within(qa_run_root, qa_base):
            raise ValueError("qa run root escapes qa_root")
        # Also require it is not the same as qa_base root itself.
        if os.path.commonpath([qa_run_root, qa_base]) == qa_run_root == qa_base:
            raise ValueError("qa run root must not equal qa_root")

        immutable = {
            name: _join(project, *parts)
            for name, parts in cls._IMMUTABLE_REL.items()
        }
        mutable = {
            name: _join(qa_run_root, *parts)
            for name, parts in cls._MUTABLE_REL_QA.items()
        }

        roots = PathRoots(
            mode=cls.MODE_QA,
            schema_version=SCHEMA_VERSION,
            project_root=project,
            qa_root=qa_base,
            run_id=safe_run_id,
            immutable=immutable,
            mutable=mutable,
        )
        pm = cls(roots)
        pm.validate_layout()
        pm.assert_isolated()
        return pm

    # ---- accessors ----
    def get(self, key: str) -> str:
        if key in self._roots.mutable:
            return self._roots.mutable[key]
        if key in self._roots.immutable:
            return self._roots.immutable[key]
        raise KeyError(f"unknown path key: {key}")

    def describe(self) -> Dict[str, object]:
        return self._roots.as_dict()

    # ---- validation ----
    def validate_layout(self) -> None:
        """Validate internal consistency of the resolved layout.

        No filesystem mutation. Raises ValueError on invalid layout.
        """
        roots = self._roots
        if roots.mode not in {self.MODE_DEVELOPMENT, self.MODE_QA}:
            raise ValueError(f"unsupported mode: {roots.mode!r}")
        if not roots.project_root:
            raise ValueError("project_root is required")

        all_items = list(roots.immutable.items()) + list(roots.mutable.items())
        if not roots.immutable or not roots.mutable:
            raise ValueError("layout must contain immutable and mutable roots")

        seen: Dict[str, str] = {}
        for key, value in all_items:
            if not isinstance(key, str) or not key:
                raise ValueError("path key must be non-empty string")
            if not isinstance(value, str) or not value:
                raise ValueError(f"path value missing for {key}")
            if not os.path.isabs(value):
                raise ValueError(f"path must be absolute: {key}={value!r}")
            norm = os.path.normpath(value)
            real = os.path.realpath(norm)
            if value != real:
                raise ValueError(f"path must be canonical realpath: {key}")
            # No duplicate key with different meaning; same value is allowed only
            # when explicitly intended by the default layout (e.g. colocated roots).
            prev = seen.get(key)
            if prev is not None and prev != value:
                raise ValueError(f"duplicate key: {key}")
            seen[key] = value

        # Immutable roots must stay under project root.
        for key, value in roots.immutable.items():
            if not _is_within(value, roots.project_root):
                raise ValueError(f"immutable root escapes project_root: {key}")

        if roots.mode == self.MODE_DEVELOPMENT:
            if roots.qa_root is not None or roots.run_id is not None:
                raise ValueError("development layout must not define qa_root/run_id")
            # Development mutable roots must be under project root (current contract).
            for key, value in roots.mutable.items():
                if not _is_within(value, roots.project_root):
                    raise ValueError(f"development mutable root escapes project_root: {key}")
            return

        # QA mode
        if not roots.qa_root or not roots.run_id:
            raise ValueError("qa layout requires qa_root and run_id")
        _validate_run_id(roots.run_id)
        qa_base = roots.qa_root
        qa_run_root = _join(qa_base, roots.run_id)
        if not _is_within(qa_run_root, qa_base) or qa_run_root == qa_base:
            raise ValueError("qa run root must be contained within qa_root")

        # Mutable QA roots must be contained within qa run root.
        for key, value in roots.mutable.items():
            if not _is_within(value, qa_run_root):
                raise ValueError(f"qa mutable root escapes qa run root: {key}")

        # Mutable QA roots must not be the project root itself.
        for key, value in roots.mutable.items():
            if value == roots.project_root:
                raise ValueError(f"qa mutable root equals project root: {key}")

    def assert_isolated(self) -> None:
        """Assert QA mutable roots do not overlap production mutable roots.

        Raises ValueError (fail closed) when isolation cannot be proven.
        """
        roots = self._roots
        if roots.mode != self.MODE_QA:
            raise ValueError("assert_isolated is only valid for qa layout")
        if not roots.qa_root or not roots.run_id:
            raise ValueError("qa layout requires qa_root and run_id")

        qa_run_root = _join(roots.qa_root, roots.run_id)
        production = {
            name: _join(roots.project_root, *parts)
            for name, parts in self._MUTABLE_REL_DEFAULT.items()
        }

        for key, qa_value in roots.mutable.items():
            prod_value = production.get(key)
            if prod_value is None:
                raise ValueError(f"unknown mutable key in isolation check: {key}")
            # QA path must not be inside production path and not equal.
            if _is_within(qa_value, prod_value):
                raise ValueError(
                    f"qa mutable root overlaps production root: {key}: {qa_value}"
                )
            # Production path must not be inside QA path either (weird mount/symlink).
            if _is_within(prod_value, qa_value):
                raise ValueError(
                    f"production root is inside qa mutable root: {key}: {prod_value}"
                )
            # QA path must not be inside project root's default mutable location by containment.
            if _is_within(qa_value, roots.project_root) and _is_within(qa_value, prod_value):
                raise ValueError(f"qa mutable root is not isolated: {key}")

        # The QA run root itself must not be within project root OR, if it is within
        # project root (explicitly allowed only when not overlapping mutable roots),
        # we fail closed because this is unsafe for this project.
        if _is_within(qa_run_root, roots.project_root):
            # Allowing QA root inside repo is dangerous; fail closed.
            raise ValueError("qa_root/run_id must not resolve inside project_root")

        # Also ensure qa run root does not overlap any production mutable root.
        for key, prod_value in production.items():
            if _is_within(qa_run_root, prod_value) or _is_within(prod_value, qa_run_root):
                raise ValueError(
                    f"qa run root overlaps production mutable root: {key}"
                )


def default_development_layout(project_root: str) -> Dict[str, object]:
    """Convenience helper: return development layout as plain dict."""
    return PathManager.for_development(project_root).describe()


def qa_layout(project_root: str, qa_root: str, run_id: str) -> Dict[str, object]:
    """Convenience helper: return validated QA layout as plain dict."""
    return PathManager.for_qa(project_root, qa_root, run_id).describe()

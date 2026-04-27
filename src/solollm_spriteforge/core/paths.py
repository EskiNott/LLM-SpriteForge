from __future__ import annotations

import re
from pathlib import Path, PurePosixPath

from .errors import UnsafePathError
from .limits import ALLOWED_OUTPUT_EXTENSIONS

SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")
WINDOWS_DRIVE_RE = re.compile(r"^[A-Za-z]:")


def is_safe_name(name: str) -> bool:
    return bool(SAFE_NAME_RE.fullmatch(name or ""))


def normalize_relative_path(path: str) -> str:
    text = str(path).strip().replace("\\", "/")
    if not text:
        raise UnsafePathError("path must not be empty")
    if text.startswith("/") or text.startswith("~") or WINDOWS_DRIVE_RE.match(text):
        raise UnsafePathError(f"path must be relative and inside the project: {path}")
    pure = PurePosixPath(text)
    if any(part in {"", ".", ".."} for part in pure.parts):
        raise UnsafePathError(f"path must not contain traversal segments: {path}")
    return pure.as_posix()


def assert_safe_relative_path(
    path: str,
    *,
    allowed_extensions: set[str] | None = None,
) -> str:
    normalized = normalize_relative_path(path)
    suffix = PurePosixPath(normalized).suffix.lower()
    allowed = allowed_extensions if allowed_extensions is not None else ALLOWED_OUTPUT_EXTENSIONS
    if allowed and suffix not in allowed:
        allowed_text = ", ".join(sorted(allowed))
        raise UnsafePathError(f"path extension must be one of {allowed_text}: {path}")
    return normalized


def resolve_inside(project_root: str | Path, relative_path: str) -> Path:
    normalized = normalize_relative_path(relative_path)
    root = Path(project_root).resolve()
    target = (root / normalized).resolve()
    try:
        target.relative_to(root)
    except ValueError as exc:
        raise UnsafePathError(f"path escapes project root: {relative_path}") from exc
    return target


def ensure_parent_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def to_project_relative(path: str | Path, project_root: str | Path) -> str:
    root = Path(project_root).resolve()
    target = Path(path).resolve()
    try:
        return target.relative_to(root).as_posix()
    except ValueError:
        return target.as_posix()


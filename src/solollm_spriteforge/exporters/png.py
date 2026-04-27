from __future__ import annotations

from pathlib import Path

from PIL import Image

from solollm_spriteforge.core.errors import RenderError
from solollm_spriteforge.core.paths import ensure_parent_dir


def write_png(image: Image.Image, output_path: str | Path, *, overwrite: bool = True) -> Path:
    path = Path(output_path)
    if path.exists() and not overwrite:
        raise RenderError(f"output already exists: {path}")
    ensure_parent_dir(path)
    rgba = image.convert("RGBA")
    rgba.save(path, format="PNG")
    return path


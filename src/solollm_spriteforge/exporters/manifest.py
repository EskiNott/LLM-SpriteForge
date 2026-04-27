from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from solollm_spriteforge.core.paths import ensure_parent_dir


def build_asset_manifest(
    *,
    name: str,
    asset_type: str,
    image: str,
    width: int,
    height: int,
    seed: int,
    recipe: str | None = None,
    frame_width: int | None = None,
    frame_height: int | None = None,
    frames: int = 1,
    fps: int | None = None,
    loop: bool | None = None,
) -> dict[str, Any]:
    manifest: dict[str, Any] = {
        "schema_version": "0.1",
        "name": name,
        "type": asset_type,
        "image": image,
        "width": width,
        "height": height,
        "frame_width": frame_width or width,
        "frame_height": frame_height or height,
        "frames": frames,
        "seed": seed,
    }
    if fps is not None:
        manifest["fps"] = fps
    if loop is not None:
        manifest["loop"] = loop
    if recipe:
        manifest["recipe"] = recipe
    return manifest


def write_json_manifest(path: str | Path, manifest: dict[str, Any]) -> Path:
    target = Path(path)
    ensure_parent_dir(target)
    target.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target


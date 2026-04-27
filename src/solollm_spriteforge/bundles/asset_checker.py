from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image

from solollm_spriteforge.core.errors import AssetCheckError


def check_png_asset(path: str | Path) -> dict[str, Any]:
    asset_path = Path(path)
    if not asset_path.exists():
        raise AssetCheckError(f"agent-provided asset does not exist: {asset_path}")
    try:
        with Image.open(asset_path) as image:
            image.verify()
        with Image.open(asset_path) as image:
            rgba = image.convert("RGBA")
            alpha = rgba.getchannel("A")
            transparent = alpha.getextrema()[0] < 255
            return {
                "format": "png",
                "width": rgba.width,
                "height": rgba.height,
                "mode": rgba.mode,
                "transparent": transparent,
            }
    except OSError as exc:
        raise AssetCheckError(f"asset is not a readable PNG: {asset_path}") from exc


from __future__ import annotations

from typing import Any


def create_recipe_template(asset_type: str, name: str) -> dict[str, Any]:
    base: dict[str, Any] = {
        "asset": {
            "type": asset_type,
            "name": name,
            "size": 64 if asset_type != "ui" else [128, 48],
            "style": "pixel_fantasy",
            "transparent": asset_type != "tile",
            "seed": 1001,
        },
        "palette": {
            "outline": "#101018",
            "base": "#6fb6ff",
            "highlight": "#ffffff",
            "shadow": "#243044",
        },
        "layers": [{"kind": default_kind(asset_type)}],
        "export": {
            "path": f"assets/{asset_type}/{name}.png",
            "scale": 1,
            "manifest": True,
        },
    }
    if asset_type == "fx":
        base["animation"] = {"frames": 8, "fps": 12, "loop": True}
    return base


def default_kind(asset_type: str) -> str:
    return {
        "item_icon": "potion",
        "tile": "grass",
        "ui": "button",
        "fx": "fire",
        "character": "tiny_hero",
        "texture": "noise",
    }.get(asset_type, "potion")


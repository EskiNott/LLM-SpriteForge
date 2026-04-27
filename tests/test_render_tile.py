from __future__ import annotations

from pathlib import Path

import yaml
from PIL import Image

from solollm_spriteforge.renderers.registry import render_recipe


def test_tile_renders_nontransparent(tmp_path: Path) -> None:
    recipe = tmp_path / "grass.yaml"
    recipe.write_text(
        yaml.safe_dump(
            {
                "asset": {
                    "type": "tile",
                    "name": "grass_tile",
                    "size": 16,
                    "style": "pixel",
                    "transparent": False,
                    "seed": 7,
                },
                "palette": {"base": "#3b7f3a"},
                "layers": [{"kind": "grass"}],
                "export": {"path": "assets/tiles/grass_tile.png", "scale": 2},
            }
        ),
        encoding="utf-8",
    )
    result = render_recipe(recipe, project_root=tmp_path)
    with Image.open(result.output_path) as image:
        assert image.mode == "RGBA"
        assert image.size == (32, 32)
        assert image.getchannel("A").getextrema() == (255, 255)


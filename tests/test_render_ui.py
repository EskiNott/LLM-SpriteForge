from __future__ import annotations

from pathlib import Path

import yaml
from PIL import Image

from solollm_spriteforge.renderers.registry import render_recipe


def test_ui_button_renders(tmp_path: Path) -> None:
    recipe = tmp_path / "button.yaml"
    recipe.write_text(
        yaml.safe_dump(
            {
                "asset": {
                    "type": "ui",
                    "name": "button",
                    "size": [96, 32],
                    "style": "pixel",
                    "transparent": True,
                    "seed": 3,
                },
                "palette": {"base": "#6d86b8", "outline": "#101018"},
                "layers": [{"kind": "button", "state": "pressed"}],
                "export": {"path": "assets/ui/button.png"},
            }
        ),
        encoding="utf-8",
    )
    result = render_recipe(recipe, project_root=tmp_path)
    with Image.open(result.output_path) as image:
        assert image.size == (96, 32)
        assert image.mode == "RGBA"


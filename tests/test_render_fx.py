from __future__ import annotations

import json
from pathlib import Path

import yaml
from PIL import Image

from solollm_spriteforge.renderers.registry import render_recipe


def test_fx_spritesheet_manifest(tmp_path: Path) -> None:
    recipe = tmp_path / "fire.yaml"
    recipe.write_text(
        yaml.safe_dump(
            {
                "asset": {
                    "type": "fx",
                    "name": "fire_loop",
                    "size": 32,
                    "style": "pixel",
                    "transparent": True,
                    "seed": 9,
                },
                "palette": {"base": "#e84b2a", "highlight": "#ffe66d"},
                "layers": [{"kind": "fire"}],
                "animation": {"frames": 4, "fps": 12, "loop": True},
                "export": {"path": "assets/fx/fire_loop.png", "manifest": True},
            }
        ),
        encoding="utf-8",
    )
    result = render_recipe(recipe, project_root=tmp_path)
    with Image.open(result.output_path) as image:
        assert image.size == (128, 32)
    manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
    assert manifest["frames"] == 4
    assert manifest["frame_width"] == 32


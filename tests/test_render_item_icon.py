from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
import yaml
from PIL import Image

from solollm_spriteforge.core.errors import RecipeValidationError
from solollm_spriteforge.renderers.registry import render_recipe


def _write_recipe(tmp_path: Path, output: str) -> Path:
    data = {
        "asset": {
            "type": "item_icon",
            "name": "test_coin",
            "size": 32,
            "style": "pixel",
            "transparent": True,
            "seed": 42,
        },
        "palette": {"outline": "#101018", "gold": "#f2c14e"},
        "layers": [{"kind": "coin"}],
        "export": {"path": output, "manifest": True},
    }
    path = tmp_path / "coin.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def test_item_icon_renders_rgba_and_is_deterministic(tmp_path) -> None:
    recipe = _write_recipe(tmp_path, "assets/items/test_coin.png")
    first = render_recipe(recipe, project_root=tmp_path)
    first_hash = hashlib.sha256(first.output_path.read_bytes()).hexdigest()
    second = render_recipe(recipe, project_root=tmp_path)
    second_hash = hashlib.sha256(second.output_path.read_bytes()).hexdigest()
    assert first_hash == second_hash
    with Image.open(first.output_path) as image:
        assert image.mode == "RGBA"
        assert image.size == (32, 32)


def test_magic_anvil_hammer_renders_512_rgba_and_is_deterministic() -> None:
    first = render_recipe("examples/recipes/magic_anvil_hammer.yaml")
    first_hash = hashlib.sha256(first.output_path.read_bytes()).hexdigest()
    second = render_recipe("examples/recipes/magic_anvil_hammer.yaml")
    second_hash = hashlib.sha256(second.output_path.read_bytes()).hexdigest()
    assert first_hash == second_hash
    assert first.output_path.exists()
    with Image.open(first.output_path) as image:
        assert image.mode == "RGBA"
        assert image.size == (512, 512)
        assert image.getchannel("A").getextrema()[0] == 0


def test_unknown_item_icon_kind_does_not_fallback_to_potion(tmp_path: Path) -> None:
    recipe = tmp_path / "unknown.yaml"
    recipe.write_text(
        yaml.safe_dump(
            {
                "asset": {
                    "type": "item_icon",
                    "name": "battle_axe",
                    "size": 64,
                    "style": "pixel",
                    "transparent": True,
                    "seed": 12,
                },
                "palette": {"outline": "#101018", "base": "#c0cad2"},
                "layers": [{"kind": "axe"}],
                "export": {"path": "assets/items/battle_axe.png"},
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(RecipeValidationError, match="does not declare a supported visual kind"):
        render_recipe(recipe, project_root=tmp_path)

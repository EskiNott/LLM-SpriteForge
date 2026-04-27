from __future__ import annotations

import pytest
import yaml

from solollm_spriteforge.core.errors import RecipeValidationError
from solollm_spriteforge.recipes.loader import validate_recipe


def test_valid_recipe_loads() -> None:
    recipe = validate_recipe("examples/recipes/red_potion.yaml")
    assert recipe.asset.name == "red_potion"
    assert recipe.asset.type == "item_icon"


def test_invalid_color_is_rejected(tmp_path) -> None:
    data = {
        "asset": {
            "type": "item_icon",
            "name": "bad_color",
            "size": 32,
            "style": "pixel",
            "transparent": True,
            "seed": 1,
        },
        "palette": {"base": "red"},
        "layers": [{"kind": "coin"}],
        "export": {"path": "assets/items/bad_color.png"},
    }
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(RecipeValidationError):
        validate_recipe(path)


def test_unknown_item_icon_kind_is_rejected_during_validation(tmp_path) -> None:
    data = {
        "asset": {
            "type": "item_icon",
            "name": "battle_axe",
            "size": 64,
            "style": "pixel",
            "transparent": True,
            "seed": 1,
        },
        "palette": {"base": "#c0cad2"},
        "layers": [{"kind": "axe"}],
        "export": {"path": "assets/items/battle_axe.png"},
    }
    path = tmp_path / "battle_axe.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(RecipeValidationError, match="does not declare a supported visual kind"):
        validate_recipe(path)

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from solollm_spriteforge.core.errors import RecipeValidationError

from .capabilities import validate_recipe_capabilities
from .models import AssetRecipe


def _format_validation_error(error: ValidationError) -> str:
    lines: list[str] = []
    for item in error.errors():
        loc = ".".join(str(part) for part in item.get("loc", ()))
        lines.append(f"- {loc}: {item.get('msg')}")
    return "\n".join(lines)


def load_recipe_data(path: str | Path) -> dict[str, Any]:
    recipe_path = Path(path)
    try:
        text = recipe_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RecipeValidationError(f"could not read recipe: {recipe_path}") from exc
    try:
        if recipe_path.suffix.lower() == ".json":
            data = json.loads(text)
        else:
            data = yaml.safe_load(text)
    except (json.JSONDecodeError, yaml.YAMLError) as exc:
        raise RecipeValidationError(f"could not parse recipe: {recipe_path}") from exc
    if not isinstance(data, dict):
        raise RecipeValidationError(f"recipe must be a mapping: {recipe_path}")
    return data


def load_recipe(path: str | Path) -> AssetRecipe:
    data = load_recipe_data(path)
    try:
        recipe = AssetRecipe.model_validate(data)
    except ValidationError as exc:
        detail = _format_validation_error(exc)
        raise RecipeValidationError(f"recipe validation failed: {path}\n{detail}") from exc
    validate_recipe_capabilities(
        recipe.asset.type,
        recipe.asset.name,
        [layer.kind for layer in recipe.layers],
    )
    return recipe


def validate_recipe(path: str | Path) -> AssetRecipe:
    return load_recipe(path)

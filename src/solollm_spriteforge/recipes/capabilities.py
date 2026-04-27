from __future__ import annotations

from solollm_spriteforge.core.errors import RecipeValidationError

ITEM_KIND_ALIASES = {
    "bottle": "potion",
    "liquid": "potion",
    "potion": "potion",
    "coin": "coin",
    "gem": "gem",
    "key": "key",
    "iron_key": "key",
    "scroll": "scroll",
    "sword_icon": "sword_icon",
    "shield_icon": "shield_icon",
    "pickup_icon": "pickup_icon",
    "anvil_hammer": "anvil_hammer",
}

ITEM_NAME_HINTS = {
    "coin": "coin",
    "gem": "gem",
    "key": "key",
    "potion": "potion",
    "scroll": "scroll",
    "sword": "sword_icon",
    "shield": "shield_icon",
    "anvil": "anvil_hammer",
}


def resolve_item_icon_kind(layer_kinds: list[str], asset_name: str) -> str:
    candidates = [*layer_kinds, asset_name]
    for candidate in candidates:
        lowered = candidate.lower()
        if lowered in ITEM_KIND_ALIASES:
            return ITEM_KIND_ALIASES[lowered]
    lowered_name = asset_name.lower()
    for hint, kind in ITEM_NAME_HINTS.items():
        if hint in lowered_name:
            return kind
    supported = ", ".join(sorted(set(ITEM_KIND_ALIASES.values())))
    raise RecipeValidationError(
        f"item_icon recipe {asset_name!r} does not declare a supported visual kind. "
        f"Add one of these layer kinds: {supported}."
    )


def validate_recipe_capabilities(asset_type: str, asset_name: str, layer_kinds: list[str]) -> None:
    if asset_type == "item_icon":
        resolve_item_icon_kind(layer_kinds, asset_name)

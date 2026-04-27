from __future__ import annotations

import re
from typing import Iterable

from .errors import RecipeValidationError

HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def parse_color(value: str, alpha: int | None = None) -> tuple[int, int, int, int]:
    if not isinstance(value, str) or not HEX_RE.fullmatch(value):
        raise RecipeValidationError(f"invalid color {value!r}; expected #RRGGBB or #RRGGBBAA")
    raw = value.lstrip("#")
    r = int(raw[0:2], 16)
    g = int(raw[2:4], 16)
    b = int(raw[4:6], 16)
    a = int(raw[6:8], 16) if len(raw) == 8 else 255
    if alpha is not None:
        a = alpha
    return r, g, b, a


def validate_palette(palette: dict[str, str]) -> None:
    for key, value in palette.items():
        if not key or not isinstance(key, str):
            raise RecipeValidationError("palette keys must be non-empty strings")
        parse_color(value)


def first_color(
    palette: dict[str, str],
    keys: Iterable[str],
    fallback: str,
    *,
    alpha: int | None = None,
) -> tuple[int, int, int, int]:
    for key in keys:
        if key in palette:
            return parse_color(palette[key], alpha=alpha)
    return parse_color(fallback, alpha=alpha)


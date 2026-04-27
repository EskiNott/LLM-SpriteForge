from __future__ import annotations

from PIL import Image


def size_tuple(value: int | tuple[int, int] | list[int]) -> tuple[int, int]:
    if isinstance(value, int):
        return value, value
    return int(value[0]), int(value[1])


def new_canvas(
    size: int | tuple[int, int] | list[int],
    *,
    transparent: bool = True,
    background: tuple[int, int, int, int] | None = None,
) -> Image.Image:
    width, height = size_tuple(size)
    if background is None:
        background = (0, 0, 0, 0) if transparent else (0, 0, 0, 255)
    return Image.new("RGBA", (width, height), background)


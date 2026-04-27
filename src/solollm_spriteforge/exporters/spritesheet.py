from __future__ import annotations

from math import ceil
from typing import Literal

from PIL import Image


def make_spritesheet(
    frames: list[Image.Image],
    *,
    layout: Literal["horizontal", "vertical", "grid"] = "horizontal",
    columns: int | None = None,
) -> Image.Image:
    if not frames:
        raise ValueError("at least one frame is required")
    width, height = frames[0].size
    rgba_frames = [frame.convert("RGBA") for frame in frames]
    if layout == "vertical":
        sheet = Image.new("RGBA", (width, height * len(rgba_frames)), (0, 0, 0, 0))
        for index, frame in enumerate(rgba_frames):
            sheet.alpha_composite(frame, (0, index * height))
        return sheet
    if layout == "grid":
        cols = columns or ceil(len(rgba_frames) ** 0.5)
        rows = ceil(len(rgba_frames) / cols)
        sheet = Image.new("RGBA", (width * cols, height * rows), (0, 0, 0, 0))
        for index, frame in enumerate(rgba_frames):
            x = (index % cols) * width
            y = (index // cols) * height
            sheet.alpha_composite(frame, (x, y))
        return sheet
    sheet = Image.new("RGBA", (width * len(rgba_frames), height), (0, 0, 0, 0))
    for index, frame in enumerate(rgba_frames):
        sheet.alpha_composite(frame, (index * width, 0))
    return sheet


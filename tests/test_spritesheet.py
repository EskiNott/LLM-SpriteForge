from __future__ import annotations

from PIL import Image

from solollm_spriteforge.exporters.spritesheet import make_spritesheet


def test_horizontal_spritesheet() -> None:
    frames = [
        Image.new("RGBA", (8, 8), (255, 0, 0, 255)),
        Image.new("RGBA", (8, 8), (0, 255, 0, 255)),
    ]
    sheet = make_spritesheet(frames)
    assert sheet.size == (16, 8)


from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from solollm_spriteforge.core.paths import ensure_parent_dir


def create_preview_sheet(
    assets: list[dict[str, Any]],
    *,
    output_path: str | Path,
    project_root: str | Path = ".",
    thumb_size: int = 96,
    columns: int = 4,
) -> Path:
    project = Path(project_root).resolve()
    rows = max(1, (len(assets) + columns - 1) // columns)
    cell_w = thumb_size + 56
    cell_h = thumb_size + 46
    sheet = Image.new("RGBA", (columns * cell_w, rows * cell_h), (28, 31, 38, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for index, asset in enumerate(assets):
        col = index % columns
        row = index // columns
        x = col * cell_w
        y = row * cell_h
        draw.rectangle((x + 5, y + 5, x + cell_w - 6, y + cell_h - 6), outline=(86, 94, 108, 255))
        image_path = Path(asset.get("absolute_path") or project / asset["path"])
        try:
            with Image.open(image_path) as source:
                thumb = source.convert("RGBA")
                thumb.thumbnail((thumb_size, thumb_size), Image.Resampling.NEAREST)
                tx = x + (cell_w - thumb.width) // 2
                ty = y + 10 + (thumb_size - thumb.height) // 2
                sheet.alpha_composite(thumb, (tx, ty))
        except OSError:
            draw.rectangle((x + 28, y + 24, x + 124, y + 92), fill=(80, 38, 38, 255))
            draw.text((x + 36, y + 50), "missing", fill=(255, 210, 210, 255), font=font)
        label = str(asset.get("name") or Path(asset.get("path", "asset")).stem)
        category = str(asset.get("category") or asset.get("type") or "")
        if len(label) > 20:
            label = label[:17] + "..."
        draw.text((x + 10, y + thumb_size + 14), label, fill=(235, 239, 245, 255), font=font)
        draw.text((x + 10, y + thumb_size + 28), category, fill=(158, 169, 184, 255), font=font)

    target = Path(output_path)
    ensure_parent_dir(target)
    sheet.save(target, format="PNG")
    return target


from __future__ import annotations

from PIL import Image, ImageDraw

from solollm_spriteforge.core.canvas import new_canvas
from solollm_spriteforge.core.colors import first_color
from solollm_spriteforge.core.random import seeded_random
from solollm_spriteforge.recipes.models import AssetRecipe

from .base import Renderer


class TileRenderer(Renderer):
    def render(self, recipe: AssetRecipe) -> Image.Image:
        width, height = recipe.size
        rng = seeded_random(recipe.asset.seed)
        kind = _tile_kind(recipe)
        palette = recipe.palette
        base = _base_color(kind, palette)
        image = new_canvas((width, height), transparent=False, background=base)
        draw = ImageDraw.Draw(image, "RGBA")
        if kind == "water":
            _draw_water(draw, recipe, rng)
        elif kind == "stone":
            _draw_stone(draw, recipe, rng)
        elif kind == "lava":
            _draw_lava(draw, recipe, rng)
        elif kind == "wood":
            _draw_wood(draw, recipe, rng)
        else:
            _draw_ground(draw, recipe, rng, kind)
        return image


def _tile_kind(recipe: AssetRecipe) -> str:
    supported = {"grass", "dirt", "stone", "water", "lava", "wood", "snow", "sand", "wall", "floor"}
    for layer in recipe.layers:
        if layer.kind in supported:
            return layer.kind
    for kind in supported:
        if kind in recipe.asset.name:
            return kind
    return "grass"


def _base_color(kind: str, palette: dict[str, str]) -> tuple[int, int, int, int]:
    defaults = {
        "grass": "#3b7f3a",
        "dirt": "#6a4930",
        "stone": "#72757d",
        "water": "#2e73b8",
        "lava": "#d64b25",
        "wood": "#7a5130",
        "snow": "#cbdced",
        "sand": "#caa96a",
        "wall": "#555760",
        "floor": "#676b6c",
    }
    return first_color(palette, ["base", kind], defaults.get(kind, "#3b7f3a"))


def _draw_ground(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, rng, kind: str) -> None:
    w, h = recipe.size
    p = recipe.palette
    detail = first_color(p, ["detail"], "#66a85a")
    shadow = first_color(p, ["shadow"], "#24452b")
    for _ in range(max(10, (w * h) // 64)):
        x = rng.randrange(0, w)
        y = rng.randrange(0, h)
        size = rng.choice([1, 1, 2, max(1, w // 16)])
        color = detail if rng.random() > 0.35 else shadow
        if kind == "snow":
            color = first_color(p, ["detail"], "#f3fbff") if rng.random() > 0.4 else first_color(p, ["shadow"], "#9fb4c8")
        if kind == "sand":
            color = first_color(p, ["detail"], "#e0c783") if rng.random() > 0.4 else first_color(p, ["shadow"], "#9b7944")
        draw.rectangle((x, y, min(w - 1, x + size), min(h - 1, y + size)), fill=color)


def _draw_stone(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, rng) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#4a4d55")
    light = first_color(p, ["highlight", "detail"], "#9a9da5")
    shadow = first_color(p, ["shadow"], "#53565f")
    cell = max(4, w // 4)
    for y in range(0, h, cell):
        offset = 0 if (y // cell) % 2 == 0 else cell // 2
        for x in range(-offset, w, cell):
            rect = (x, y, x + cell + rng.randint(-1, 1), y + cell)
            draw.rectangle(rect, outline=outline, width=1)
            if rng.random() > 0.5:
                draw.line((rect[0] + 1, rect[1] + 1, rect[2] - 1, rect[1] + 1), fill=light)
            if rng.random() > 0.4:
                draw.line((rect[0] + 1, rect[3] - 1, rect[2] - 1, rect[3] - 1), fill=shadow)


def _draw_water(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, rng) -> None:
    w, h = recipe.size
    p = recipe.palette
    light = first_color(p, ["highlight", "foam"], "#68c5ff")
    dark = first_color(p, ["shadow"], "#185082")
    for y in range(2, h, max(4, h // 5)):
        shift = rng.randint(0, max(1, w // 6))
        draw.arc((shift - w // 3, y - 3, shift + w // 2, y + 5), 0, 180, fill=light, width=1)
        draw.arc((shift + w // 3, y + 1, shift + w, y + 9), 180, 360, fill=dark, width=1)


def _draw_lava(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, rng) -> None:
    w, h = recipe.size
    p = recipe.palette
    glow = first_color(p, ["highlight", "glow"], "#ffd45a")
    dark = first_color(p, ["shadow"], "#6d1c15")
    for _ in range(max(6, w // 2)):
        x = rng.randrange(0, w)
        y = rng.randrange(0, h)
        length = rng.randint(max(2, w // 8), max(3, w // 3))
        draw.line((x, y, min(w, x + length), max(0, y + rng.randint(-2, 2))), fill=glow, width=1)
    for _ in range(max(4, w // 3)):
        x = rng.randrange(0, w)
        y = rng.randrange(0, h)
        draw.rectangle((x, y, min(w - 1, x + 2), min(h - 1, y + 2)), fill=dark)


def _draw_wood(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, rng) -> None:
    w, h = recipe.size
    p = recipe.palette
    line = first_color(p, ["detail"], "#9b6a3a")
    shadow = first_color(p, ["shadow"], "#56341e")
    plank_h = max(4, h // 4)
    for y in range(0, h, plank_h):
        draw.line((0, y, w, y), fill=shadow, width=1)
        for _ in range(3):
            yy = y + rng.randint(1, max(1, plank_h - 1))
            draw.line((0, yy, w, yy + rng.randint(-1, 1)), fill=line, width=1)


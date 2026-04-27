from __future__ import annotations

from PIL import Image, ImageDraw

from solollm_spriteforge.core.canvas import new_canvas
from solollm_spriteforge.core.colors import first_color
from solollm_spriteforge.core.random import seeded_random
from solollm_spriteforge.recipes.models import AssetRecipe

from .base import Renderer


class CharacterRenderer(Renderer):
    def render(self, recipe: AssetRecipe) -> Image.Image:
        w, h = recipe.size
        image = new_canvas((w, h), transparent=True)
        draw = ImageDraw.Draw(image, "RGBA")
        p = recipe.palette
        outline = first_color(p, ["outline"], "#101018")
        base = first_color(p, ["base"], "#5b7fd6")
        skin = first_color(p, ["skin", "highlight"], "#f0c090")
        shadow = first_color(p, ["shadow"], "#243044")
        draw.ellipse((w * 0.36, h * 0.12, w * 0.64, h * 0.38), fill=outline)
        draw.ellipse((w * 0.39, h * 0.15, w * 0.61, h * 0.35), fill=skin)
        draw.rectangle((w * 0.30, h * 0.38, w * 0.70, h * 0.72), fill=outline)
        draw.rectangle((w * 0.34, h * 0.40, w * 0.66, h * 0.70), fill=base)
        draw.rectangle((w * 0.26, h * 0.72, w * 0.45, h * 0.88), fill=outline)
        draw.rectangle((w * 0.55, h * 0.72, w * 0.74, h * 0.88), fill=outline)
        draw.rectangle((w * 0.31, h * 0.72, w * 0.43, h * 0.84), fill=shadow)
        draw.rectangle((w * 0.57, h * 0.72, w * 0.69, h * 0.84), fill=shadow)
        return image


class TextureRenderer(Renderer):
    def render(self, recipe: AssetRecipe) -> Image.Image:
        w, h = recipe.size
        rng = seeded_random(recipe.asset.seed)
        base = first_color(recipe.palette, ["base"], "#5a6670")
        light = first_color(recipe.palette, ["highlight", "detail"], "#87949f")
        dark = first_color(recipe.palette, ["shadow"], "#36414a")
        image = new_canvas((w, h), transparent=False, background=base)
        draw = ImageDraw.Draw(image, "RGBA")
        for _ in range(max(16, (w * h) // 32)):
            x = rng.randrange(0, w)
            y = rng.randrange(0, h)
            size = rng.choice([1, 1, 2, 3])
            color = light if rng.random() > 0.5 else dark
            draw.rectangle((x, y, min(w - 1, x + size), min(h - 1, y + size)), fill=color)
        return image


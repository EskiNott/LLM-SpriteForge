from __future__ import annotations

import math

from PIL import Image, ImageDraw

from solollm_spriteforge.core.canvas import new_canvas
from solollm_spriteforge.core.colors import first_color
from solollm_spriteforge.core.random import seeded_random
from solollm_spriteforge.exporters.spritesheet import make_spritesheet
from solollm_spriteforge.recipes.models import AssetRecipe

from .base import Renderer


class FXRenderer(Renderer):
    def render(self, recipe: AssetRecipe) -> Image.Image:
        frames = [_render_frame(recipe, index) for index in range(recipe.frames)]
        if len(frames) == 1:
            return frames[0]
        return make_spritesheet(frames, layout="horizontal")


def _fx_kind(recipe: AssetRecipe) -> str:
    supported = {"fire", "explosion", "magic_circle", "sparkle", "slash", "impact_ring"}
    for layer in recipe.layers:
        if layer.kind in supported:
            return layer.kind
    for kind in supported:
        if kind in recipe.asset.name:
            return kind
    return "fire"


def _render_frame(recipe: AssetRecipe, frame_index: int) -> Image.Image:
    width, height = recipe.size
    image = new_canvas((width, height), transparent=True)
    draw = ImageDraw.Draw(image, "RGBA")
    rng = seeded_random(recipe.asset.seed + frame_index * 7919)
    kind = _fx_kind(recipe)
    if kind == "explosion":
        _draw_explosion(draw, recipe, frame_index, rng)
    elif kind == "magic_circle":
        _draw_magic_circle(draw, recipe, frame_index)
    elif kind == "sparkle":
        _draw_sparkle(draw, recipe, rng)
    elif kind == "slash":
        _draw_slash(draw, recipe)
    elif kind == "impact_ring":
        _draw_impact_ring(draw, recipe, frame_index)
    else:
        _draw_fire(draw, recipe, frame_index, rng)
    return image


def _draw_fire(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, frame_index: int, rng) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#3a1010", alpha=220)
    red = first_color(p, ["base", "fire"], "#e84b2a", alpha=230)
    orange = first_color(p, ["orange"], "#ff9a32", alpha=235)
    yellow = first_color(p, ["highlight"], "#ffe66d", alpha=240)
    wobble = math.sin(frame_index * 0.9) * w * 0.05
    outer = [(w * 0.50 + wobble, h * 0.08), (w * 0.80, h * 0.58), (w * 0.62, h * 0.88), (w * 0.36, h * 0.88), (w * 0.18, h * 0.58)]
    draw.polygon(outer, fill=outline)
    mid = [(w * 0.50 + wobble, h * 0.15), (w * 0.72, h * 0.60), (w * 0.58, h * 0.82), (w * 0.38, h * 0.82), (w * 0.26, h * 0.60)]
    draw.polygon(mid, fill=red)
    inner = [(w * 0.52 - wobble * 0.5, h * 0.30), (w * 0.62, h * 0.62), (w * 0.51, h * 0.78), (w * 0.40, h * 0.64)]
    draw.polygon(inner, fill=orange)
    core = [(w * 0.50, h * 0.45), (w * 0.56, h * 0.66), (w * 0.46, h * 0.76), (w * 0.42, h * 0.62)]
    draw.polygon(core, fill=yellow)
    for _ in range(2):
        x = rng.randint(int(w * 0.28), int(w * 0.72))
        y = rng.randint(int(h * 0.22), int(h * 0.75))
        draw.rectangle((x, y, x + 1, y + 2), fill=yellow)


def _draw_explosion(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, frame_index: int, rng) -> None:
    w, h = recipe.size
    p = recipe.palette
    red = first_color(p, ["base"], "#e24a2e", alpha=220)
    orange = first_color(p, ["orange"], "#ffa23a", alpha=230)
    yellow = first_color(p, ["highlight"], "#fff07a", alpha=230)
    radius = min(w, h) * (0.25 + frame_index / max(1, recipe.frames) * 0.35)
    cx, cy = w * 0.5, h * 0.5
    points = []
    for i in range(14):
        angle = math.tau * i / 14
        r = radius * (0.65 + rng.random() * 0.45)
        points.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
    draw.polygon(points, fill=red)
    draw.ellipse((cx - radius * 0.55, cy - radius * 0.55, cx + radius * 0.55, cy + radius * 0.55), fill=orange)
    draw.ellipse((cx - radius * 0.25, cy - radius * 0.25, cx + radius * 0.25, cy + radius * 0.25), fill=yellow)


def _draw_magic_circle(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, frame_index: int) -> None:
    w, h = recipe.size
    p = recipe.palette
    color = first_color(p, ["base"], "#7cf7ff", alpha=210)
    highlight = first_color(p, ["highlight"], "#ffffff", alpha=230)
    pad = max(4, min(w, h) // 8)
    draw.ellipse((pad, pad, w - pad, h - pad), outline=color, width=max(1, w // 24))
    angle = frame_index * 11
    for i in range(6):
        theta = math.radians(angle + i * 60)
        x = w * 0.5 + math.cos(theta) * w * 0.28
        y = h * 0.5 + math.sin(theta) * h * 0.28
        draw.rectangle((x - 1, y - 1, x + 1, y + 1), fill=highlight)


def _draw_sparkle(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, rng) -> None:
    w, h = recipe.size
    color = first_color(recipe.palette, ["highlight", "base"], "#fff6a5", alpha=230)
    for _ in range(8):
        x = rng.randint(int(w * 0.15), int(w * 0.85))
        y = rng.randint(int(h * 0.15), int(h * 0.85))
        r = rng.randint(2, max(3, w // 8))
        draw.line((x - r, y, x + r, y), fill=color, width=1)
        draw.line((x, y - r, x, y + r), fill=color, width=1)


def _draw_slash(draw: ImageDraw.ImageDraw, recipe: AssetRecipe) -> None:
    w, h = recipe.size
    color = first_color(recipe.palette, ["base"], "#dff6ff", alpha=220)
    outline = first_color(recipe.palette, ["outline"], "#314d70", alpha=180)
    draw.arc((w * 0.08, h * 0.02, w * 0.95, h * 0.90), 205, 330, fill=outline, width=max(3, w // 8))
    draw.arc((w * 0.12, h * 0.06, w * 0.90, h * 0.84), 205, 330, fill=color, width=max(2, w // 12))


def _draw_impact_ring(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, frame_index: int) -> None:
    w, h = recipe.size
    color = first_color(recipe.palette, ["base"], "#ffffff", alpha=180)
    radius = min(w, h) * (0.20 + frame_index / max(1, recipe.frames) * 0.35)
    cx, cy = w * 0.5, h * 0.5
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=color, width=max(1, w // 18))


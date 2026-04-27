from __future__ import annotations

from PIL import Image, ImageDraw

from solollm_spriteforge.core.canvas import new_canvas
from solollm_spriteforge.core.colors import first_color
from solollm_spriteforge.recipes.models import AssetRecipe

from .base import Renderer


class UIRenderer(Renderer):
    def render(self, recipe: AssetRecipe) -> Image.Image:
        width, height = recipe.size
        image = new_canvas((width, height), transparent=recipe.asset.transparent)
        draw = ImageDraw.Draw(image, "RGBA")
        kind = _ui_kind(recipe)
        if kind in {"health_bar", "mana_bar", "progress_bar"}:
            _draw_bar(draw, recipe, kind)
        elif kind == "panel":
            _draw_panel(draw, recipe)
        elif kind in {"frame", "slot"}:
            _draw_slot(draw, recipe)
        else:
            _draw_button(draw, recipe)
        return image


def _ui_kind(recipe: AssetRecipe) -> str:
    supported = {"button", "panel", "frame", "slot", "health_bar", "mana_bar", "progress_bar"}
    for layer in recipe.layers:
        if layer.kind in supported:
            return layer.kind
    for kind in supported:
        if kind in recipe.asset.name:
            return kind
    return "button"


def _state(recipe: AssetRecipe, default: str = "idle") -> str:
    for layer in recipe.layers:
        value = layer.option("state")
        if value:
            return str(value)
    return default


def _part(recipe: AssetRecipe, default: str = "full") -> str:
    for layer in recipe.layers:
        value = layer.option("part")
        if value:
            return str(value)
    return default


def _draw_button(draw: ImageDraw.ImageDraw, recipe: AssetRecipe) -> None:
    w, h = recipe.size
    p = recipe.palette
    state = _state(recipe)
    outline = first_color(p, ["outline"], "#101018")
    fill = first_color(p, ["base", "button"], "#6d86b8")
    highlight = first_color(p, ["highlight"], "#c8dcff")
    shadow = first_color(p, ["shadow"], "#2d3d5e")
    if state == "pressed":
        fill, shadow = shadow, fill
    if state == "disabled":
        fill = first_color(p, ["disabled"], "#777b82")
        highlight = first_color(p, ["disabled_highlight"], "#a4a7aa")
    radius = max(3, min(w, h) // 8)
    border = max(2, min(w, h) // 16)
    outer = (1, 1, w - 2, h - 2)
    inner = (border, border, w - border - 1, h - border - 1)
    draw.rounded_rectangle(outer, radius=radius, fill=outline)
    draw.rounded_rectangle(inner, radius=max(2, radius - border), fill=fill)
    draw.line((border * 2, border * 2, w - border * 2, border * 2), fill=highlight, width=max(1, border // 2))
    draw.line((border * 2, h - border * 2, w - border * 2, h - border * 2), fill=shadow, width=max(1, border // 2))


def _draw_bar(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, kind: str) -> None:
    w, h = recipe.size
    p = recipe.palette
    part = _part(recipe)
    outline = first_color(p, ["outline"], "#101018")
    empty = first_color(p, ["empty", "shadow"], "#283041")
    fill_defaults = {
        "health_bar": "#d64b4b",
        "mana_bar": "#4b75d6",
        "progress_bar": "#5ac86d",
    }
    fill = first_color(p, ["fill", "base"], fill_defaults.get(kind, "#d64b4b"))
    highlight = first_color(p, ["highlight"], "#ffffff", alpha=120)
    border = max(2, min(w, h) // 8)
    outer = (1, 1, w - 2, h - 2)
    inner = (border, border, w - border - 1, h - border - 1)
    if part in {"frame", "full"}:
        draw.rounded_rectangle(outer, radius=max(2, h // 5), fill=outline)
    if part in {"empty", "full"}:
        draw.rounded_rectangle(inner, radius=max(1, h // 7), fill=empty)
    if part in {"fill", "full"}:
        fill_rect = (inner[0], inner[1], int(inner[0] + (inner[2] - inner[0]) * 0.72), inner[3])
        draw.rounded_rectangle(fill_rect, radius=max(1, h // 7), fill=fill)
        draw.rectangle((fill_rect[0] + 2, fill_rect[1] + 2, fill_rect[2] - 2, fill_rect[1] + max(2, h // 5)), fill=highlight)


def _draw_panel(draw: ImageDraw.ImageDraw, recipe: AssetRecipe) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#101018")
    fill = first_color(p, ["base", "panel"], "#39475e")
    inner = first_color(p, ["inner"], "#4f6079")
    border = max(3, min(w, h) // 18)
    draw.rounded_rectangle((1, 1, w - 2, h - 2), radius=max(4, min(w, h) // 12), fill=outline)
    draw.rounded_rectangle((border, border, w - border - 1, h - border - 1), radius=max(3, min(w, h) // 16), fill=fill)
    draw.rectangle((border * 2, border * 2, w - border * 2, h - border * 2), outline=inner, width=max(1, border // 2))


def _draw_slot(draw: ImageDraw.ImageDraw, recipe: AssetRecipe) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#101018")
    fill = first_color(p, ["base"], "#202631")
    bevel = first_color(p, ["highlight"], "#596275")
    border = max(2, min(w, h) // 10)
    draw.rectangle((1, 1, w - 2, h - 2), fill=outline)
    draw.rectangle((border, border, w - border - 1, h - border - 1), fill=fill)
    draw.line((border, border, w - border - 1, border), fill=bevel, width=1)
    draw.line((border, border, border, h - border - 1), fill=bevel, width=1)


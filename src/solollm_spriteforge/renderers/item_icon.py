from __future__ import annotations

from PIL import Image, ImageDraw

from solollm_spriteforge.core.canvas import new_canvas
from solollm_spriteforge.core.colors import first_color
from solollm_spriteforge.core.errors import RecipeValidationError, UnsupportedAssetTypeError
from solollm_spriteforge.core.random import seeded_random
from solollm_spriteforge.recipes.capabilities import resolve_item_icon_kind
from solollm_spriteforge.recipes.models import AssetRecipe

from .base import Renderer


class ItemIconRenderer(Renderer):
    def render(self, recipe: AssetRecipe) -> Image.Image:
        width, height = recipe.size
        image = new_canvas((width, height), transparent=True)
        draw = ImageDraw.Draw(image, "RGBA")
        rng = seeded_random(recipe.asset.seed)
        kind = _item_kind(recipe)
        if kind in {"coin", "pickup_icon"}:
            _draw_coin(draw, recipe, rng)
        elif kind == "gem":
            _draw_gem(draw, recipe, rng)
        elif kind in {"key", "iron_key"}:
            _draw_key(draw, recipe)
        elif kind == "scroll":
            _draw_scroll(draw, recipe)
        elif kind == "sword_icon":
            _draw_sword(draw, recipe)
        elif kind == "shield_icon":
            _draw_shield(draw, recipe)
        elif kind == "anvil_hammer":
            _draw_anvil_hammer(draw, recipe, rng)
        else:
            _draw_potion(draw, recipe, rng)
        return image


def _item_kind(recipe: AssetRecipe) -> str:
    try:
        return resolve_item_icon_kind([layer.kind for layer in recipe.layers], recipe.asset.name)
    except RecipeValidationError as exc:
        raise UnsupportedAssetTypeError(str(exc)) from exc


def _draw_potion(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, rng) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#101018")
    glass = first_color(p, ["glass", "base"], "#9ee8ff", alpha=210)
    liquid = first_color(p, ["liquid", "base"], "#d84cff", alpha=235)
    highlight = first_color(p, ["highlight"], "#ffffff", alpha=220)
    shadow = first_color(p, ["shadow"], "#33334f", alpha=130)
    ow = max(2, w // 32)

    neck = (w * 0.38, h * 0.12, w * 0.62, h * 0.35)
    body = (w * 0.20, h * 0.28, w * 0.80, h * 0.86)
    cork = (w * 0.36, h * 0.07, w * 0.64, h * 0.18)
    draw.rounded_rectangle(cork, radius=max(1, w // 14), fill=outline)
    draw.rounded_rectangle(
        (cork[0] + ow, cork[1] + ow, cork[2] - ow, cork[3] - ow),
        radius=max(1, w // 18),
        fill=first_color(p, ["cork"], "#c79a5a"),
    )
    draw.rounded_rectangle(neck, radius=max(1, w // 12), fill=outline)
    draw.rounded_rectangle(
        (neck[0] + ow, neck[1] + ow, neck[2] - ow, neck[3] + h * 0.03),
        radius=max(1, w // 16),
        fill=glass,
    )
    draw.ellipse(body, fill=outline)
    inner = (body[0] + ow, body[1] + ow, body[2] - ow, body[3] - ow)
    draw.ellipse(inner, fill=glass)

    fill_ratio = 0.62
    for layer in recipe.layers:
        if layer.kind == "liquid":
            fill_ratio = float(layer.option("fill_ratio", fill_ratio))
    liquid_top = inner[3] - (inner[3] - inner[1]) * max(0.05, min(fill_ratio, 0.95))
    draw.pieslice((inner[0], liquid_top - h * 0.08, inner[2], inner[3]), 0, 180, fill=liquid)
    draw.rectangle((inner[0], liquid_top, inner[2], inner[3] - h * 0.12), fill=liquid)
    draw.pieslice((inner[0], inner[1], inner[2], inner[3]), 0, 180, fill=(0, 0, 0, 0))
    draw.arc(inner, 0, 360, fill=outline, width=ow)
    draw.ellipse((w * 0.34, h * 0.37, w * 0.45, h * 0.50), fill=highlight)
    draw.rectangle((w * 0.58, h * 0.62, w * 0.67, h * 0.74), fill=shadow)
    for _ in range(3):
        sx = rng.randint(int(w * 0.40), int(w * 0.62))
        sy = rng.randint(int(h * 0.50), int(h * 0.72))
        draw.rectangle((sx, sy, sx + max(1, w // 32), sy + max(1, h // 32)), fill=highlight)


def _draw_coin(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, rng) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#101018")
    gold = first_color(p, ["gold", "base"], "#f2c14e")
    shadow = first_color(p, ["shadow"], "#a86f22")
    highlight = first_color(p, ["highlight"], "#fff3a8")
    ow = max(2, w // 24)
    box = (w * 0.17, h * 0.17, w * 0.83, h * 0.83)
    draw.ellipse(box, fill=outline)
    draw.ellipse((box[0] + ow, box[1] + ow, box[2] - ow, box[3] - ow), fill=gold)
    draw.arc((w * 0.28, h * 0.27, w * 0.74, h * 0.74), 25, 205, fill=highlight, width=ow)
    draw.arc((w * 0.25, h * 0.26, w * 0.76, h * 0.78), 205, 25, fill=shadow, width=ow)
    for _ in range(4):
        sx = rng.randint(int(w * 0.32), int(w * 0.66))
        sy = rng.randint(int(h * 0.30), int(h * 0.66))
        draw.rectangle((sx, sy, sx + 1, sy + 1), fill=highlight)


def _draw_gem(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, rng) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#101018")
    base = first_color(p, ["gem", "base"], "#21d09f")
    dark = first_color(p, ["shadow"], "#116d68")
    light = first_color(p, ["highlight"], "#c8fff0")
    poly = [(w * 0.50, h * 0.12), (w * 0.82, h * 0.40), (w * 0.62, h * 0.86), (w * 0.38, h * 0.86), (w * 0.18, h * 0.40)]
    draw.polygon(poly, fill=outline)
    inner = [(w * 0.50, h * 0.18), (w * 0.74, h * 0.42), (w * 0.58, h * 0.78), (w * 0.42, h * 0.78), (w * 0.26, h * 0.42)]
    draw.polygon(inner, fill=base)
    draw.polygon([(w * 0.50, h * 0.18), (w * 0.74, h * 0.42), (w * 0.50, h * 0.45)], fill=light)
    draw.polygon([(w * 0.50, h * 0.45), (w * 0.58, h * 0.78), (w * 0.42, h * 0.78)], fill=dark)
    for _ in range(2):
        sx = rng.randint(int(w * 0.36), int(w * 0.60))
        sy = rng.randint(int(h * 0.26), int(h * 0.42))
        draw.rectangle((sx, sy, sx + max(1, w // 28), sy + max(1, h // 28)), fill=light)


def _draw_key(draw: ImageDraw.ImageDraw, recipe: AssetRecipe) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#101018")
    metal = first_color(p, ["metal", "base"], "#c8d0d8")
    shadow = first_color(p, ["shadow"], "#66717c")
    ow = max(2, w // 30)
    draw.ellipse((w * 0.16, h * 0.22, w * 0.48, h * 0.54), fill=outline)
    draw.ellipse((w * 0.16 + ow, h * 0.22 + ow, w * 0.48 - ow, h * 0.54 - ow), fill=metal)
    draw.ellipse((w * 0.25, h * 0.31, w * 0.39, h * 0.45), fill=(0, 0, 0, 0), outline=outline, width=ow)
    draw.rectangle((w * 0.42, h * 0.35, w * 0.80, h * 0.47), fill=outline)
    draw.rectangle((w * 0.42, h * 0.35 + ow, w * 0.80, h * 0.47 - ow), fill=metal)
    draw.rectangle((w * 0.72, h * 0.47, w * 0.82, h * 0.64), fill=outline)
    draw.rectangle((w * 0.58, h * 0.47, w * 0.68, h * 0.58), fill=outline)
    draw.rectangle((w * 0.72 + ow, h * 0.47, w * 0.82 - ow, h * 0.60), fill=shadow)


def _draw_scroll(draw: ImageDraw.ImageDraw, recipe: AssetRecipe) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#101018")
    paper = first_color(p, ["paper", "base"], "#e8d59a")
    shadow = first_color(p, ["shadow"], "#b89553")
    ow = max(2, w // 30)
    draw.rounded_rectangle((w * 0.20, h * 0.22, w * 0.80, h * 0.78), radius=w // 10, fill=outline)
    draw.rounded_rectangle((w * 0.20 + ow, h * 0.22 + ow, w * 0.80 - ow, h * 0.78 - ow), radius=w // 12, fill=paper)
    draw.line((w * 0.32, h * 0.40, w * 0.68, h * 0.40), fill=shadow, width=ow)
    draw.line((w * 0.32, h * 0.54, w * 0.62, h * 0.54), fill=shadow, width=ow)


def _draw_sword(draw: ImageDraw.ImageDraw, recipe: AssetRecipe) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#101018")
    blade = first_color(p, ["metal", "base"], "#dce8ef")
    handle = first_color(p, ["handle"], "#7b4a2e")
    gold = first_color(p, ["gold"], "#d6a037")
    draw.polygon([(w * 0.56, h * 0.10), (w * 0.70, h * 0.24), (w * 0.37, h * 0.66), (w * 0.29, h * 0.58)], fill=outline)
    draw.polygon([(w * 0.56, h * 0.16), (w * 0.64, h * 0.24), (w * 0.36, h * 0.60), (w * 0.32, h * 0.56)], fill=blade)
    draw.rectangle((w * 0.26, h * 0.61, w * 0.51, h * 0.70), fill=gold)
    draw.rectangle((w * 0.20, h * 0.70, w * 0.36, h * 0.84), fill=outline)
    draw.rectangle((w * 0.23, h * 0.70, w * 0.33, h * 0.81), fill=handle)


def _draw_shield(draw: ImageDraw.ImageDraw, recipe: AssetRecipe) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#101018")
    base = first_color(p, ["base"], "#4379d6")
    highlight = first_color(p, ["highlight"], "#a4c8ff")
    shadow = first_color(p, ["shadow"], "#223b80")
    outer = [(w * 0.50, h * 0.10), (w * 0.80, h * 0.24), (w * 0.72, h * 0.68), (w * 0.50, h * 0.88), (w * 0.28, h * 0.68), (w * 0.20, h * 0.24)]
    inner = [(w * 0.50, h * 0.17), (w * 0.72, h * 0.28), (w * 0.66, h * 0.64), (w * 0.50, h * 0.79), (w * 0.34, h * 0.64), (w * 0.28, h * 0.28)]
    draw.polygon(outer, fill=outline)
    draw.polygon(inner, fill=base)
    draw.polygon([(w * 0.50, h * 0.17), (w * 0.72, h * 0.28), (w * 0.50, h * 0.38)], fill=highlight)
    draw.polygon([(w * 0.50, h * 0.38), (w * 0.66, h * 0.64), (w * 0.50, h * 0.79)], fill=shadow)


def _draw_anvil_hammer(draw: ImageDraw.ImageDraw, recipe: AssetRecipe, rng) -> None:
    w, h = recipe.size
    p = recipe.palette
    outline = first_color(p, ["outline"], "#101018")
    metal = first_color(p, ["metal", "base"], "#7f8a96")
    metal_light = first_color(p, ["metal_light", "highlight"], "#d4edf7")
    metal_mid = first_color(p, ["metal_mid"], "#a5b4c0")
    metal_shadow = first_color(p, ["metal_shadow", "shadow"], "#3d4654")
    magic = first_color(p, ["magic", "glow"], "#63dcff", alpha=175)
    magic_core = first_color(p, ["magic_core"], "#d7f7ff", alpha=230)
    rune = first_color(p, ["rune"], "#9b7cff", alpha=220)
    handle = first_color(p, ["handle"], "#6f432b")
    handle_light = first_color(p, ["handle_light"], "#b77946")
    ow = max(4, w // 34)

    _draw_anvil_glow(draw, recipe, magic, magic_core, rng)

    # Classic anvil silhouette: pointed horn, flat face, squared heel, narrow waist, wide foot.
    horn_outer = [
        (w * 0.08, h * 0.48),
        (w * 0.25, h * 0.36),
        (w * 0.39, h * 0.40),
        (w * 0.35, h * 0.53),
        (w * 0.18, h * 0.58),
    ]
    heel_outer = [
        (w * 0.68, h * 0.37),
        (w * 0.86, h * 0.39),
        (w * 0.95, h * 0.50),
        (w * 0.84, h * 0.60),
        (w * 0.70, h * 0.54),
    ]
    face_outer = [
        (w * 0.30, h * 0.34),
        (w * 0.73, h * 0.34),
        (w * 0.82, h * 0.45),
        (w * 0.73, h * 0.56),
        (w * 0.31, h * 0.56),
        (w * 0.24, h * 0.48),
    ]
    waist_outer = [
        (w * 0.36, h * 0.56),
        (w * 0.69, h * 0.56),
        (w * 0.63, h * 0.77),
        (w * 0.43, h * 0.77),
    ]
    foot_outer = [
        (w * 0.19, h * 0.76),
        (w * 0.83, h * 0.76),
        (w * 0.91, h * 0.89),
        (w * 0.10, h * 0.89),
    ]
    for poly in (horn_outer, heel_outer, face_outer, waist_outer, foot_outer):
        draw.polygon(poly, fill=outline)

    draw.polygon(
        [
            (w * 0.13, h * 0.49),
            (w * 0.26, h * 0.41),
            (w * 0.35, h * 0.43),
            (w * 0.32, h * 0.50),
            (w * 0.20, h * 0.54),
        ],
        fill=metal_mid,
    )
    draw.polygon(
        [
            (w * 0.71, h * 0.41),
            (w * 0.83, h * 0.43),
            (w * 0.89, h * 0.50),
            (w * 0.82, h * 0.55),
            (w * 0.72, h * 0.51),
        ],
        fill=metal_mid,
    )
    draw.polygon(
        [
            (w * 0.33, h * 0.38),
            (w * 0.70, h * 0.38),
            (w * 0.76, h * 0.45),
            (w * 0.70, h * 0.52),
            (w * 0.33, h * 0.52),
            (w * 0.29, h * 0.48),
        ],
        fill=metal,
    )
    draw.line(
        (w * 0.35, h * 0.40, w * 0.68, h * 0.40),
        fill=metal_light,
        width=max(3, ow // 2),
    )
    draw.rectangle(
        (w * 0.63, h * 0.43, w * 0.69, h * 0.49),
        fill=outline,
    )
    draw.polygon(
        [
            (w * 0.39, h * 0.59),
            (w * 0.66, h * 0.59),
            (w * 0.61, h * 0.73),
            (w * 0.45, h * 0.73),
        ],
        fill=metal_shadow,
    )
    draw.polygon(
        [
            (w * 0.25, h * 0.80),
            (w * 0.78, h * 0.80),
            (w * 0.83, h * 0.85),
            (w * 0.17, h * 0.85),
        ],
        fill=metal_mid,
    )
    draw.line(
        (w * 0.28, h * 0.82, w * 0.75, h * 0.82),
        fill=metal_light,
        width=max(3, ow // 2),
    )

    _draw_hammer_on_anvil(draw, recipe, outline, metal, metal_light, metal_shadow, handle, handle_light)
    _draw_magic_runes(draw, recipe, rune, magic_core)

    for _ in range(14):
        sx = rng.randint(int(w * 0.14), int(w * 0.86))
        sy = rng.randint(int(h * 0.16), int(h * 0.82))
        size = rng.choice([max(2, w // 128), max(3, w // 96)])
        draw.rectangle((sx, sy, sx + size, sy + size), fill=magic_core)


def _draw_anvil_glow(
    draw: ImageDraw.ImageDraw,
    recipe: AssetRecipe,
    magic: tuple[int, int, int, int],
    magic_core: tuple[int, int, int, int],
    rng,
) -> None:
    w, h = recipe.size
    glow_box = (w * 0.15, h * 0.20, w * 0.88, h * 0.90)
    draw.ellipse(glow_box, outline=magic, width=max(2, w // 48))
    for index in range(3):
        pad = w * (0.09 + index * 0.025)
        draw.arc(
            (glow_box[0] + pad, glow_box[1] + pad, glow_box[2] - pad, glow_box[3] - pad),
            200 + index * 24,
            330 + index * 18,
            fill=magic,
            width=max(2, w // 72),
        )
    for _ in range(8):
        x = rng.randint(int(w * 0.20), int(w * 0.82))
        y = rng.randint(int(h * 0.18), int(h * 0.74))
        arm = rng.randint(max(4, w // 80), max(8, w // 48))
        draw.line((x - arm, y, x + arm, y), fill=magic_core, width=max(1, w // 160))
        draw.line((x, y - arm, x, y + arm), fill=magic_core, width=max(1, w // 160))


def _draw_hammer_on_anvil(
    draw: ImageDraw.ImageDraw,
    recipe: AssetRecipe,
    outline: tuple[int, int, int, int],
    metal: tuple[int, int, int, int],
    metal_light: tuple[int, int, int, int],
    metal_shadow: tuple[int, int, int, int],
    handle: tuple[int, int, int, int],
    handle_light: tuple[int, int, int, int],
) -> None:
    w, h = recipe.size
    ow = max(4, w // 34)

    # A readable hammer resting on top: wooden handle left, steel head right.
    handle_outer = (w * 0.22, h * 0.25, w * 0.68, h * 0.34)
    handle_inner = (
        handle_outer[0] + ow,
        handle_outer[1] + max(2, ow // 2),
        handle_outer[2] - ow,
        handle_outer[3] - max(2, ow // 2),
    )
    draw.rectangle(handle_outer, fill=outline)
    draw.rectangle(handle_inner, fill=handle)
    draw.line(
        (handle_inner[0] + ow, h * 0.28, handle_inner[2] - ow, h * 0.28),
        fill=handle_light,
        width=max(2, ow // 3),
    )

    head_outer = (w * 0.61, h * 0.17, w * 0.86, h * 0.41)
    head_inner = (
        head_outer[0] + ow,
        head_outer[1] + ow,
        head_outer[2] - ow,
        head_outer[3] - ow,
    )
    draw.rectangle(head_outer, fill=outline)
    draw.rectangle(head_inner, fill=metal)
    draw.rectangle(
        (head_inner[0] + ow, head_inner[1] + ow, head_inner[2] - ow, head_inner[1] + ow * 2),
        fill=metal_light,
    )
    draw.rectangle(
        (head_inner[0] + ow, head_inner[3] - ow * 2, head_inner[2] - ow, head_inner[3] - ow),
        fill=metal_shadow,
    )
    draw.rectangle(
        (w * 0.58, h * 0.24, w * 0.64, h * 0.34),
        fill=outline,
    )
    draw.rectangle(
        (w * 0.59, h * 0.26, w * 0.63, h * 0.32),
        fill=metal_shadow,
    )


def _draw_magic_runes(
    draw: ImageDraw.ImageDraw,
    recipe: AssetRecipe,
    rune: tuple[int, int, int, int],
    magic_core: tuple[int, int, int, int],
) -> None:
    w, h = recipe.size
    stroke = max(2, w // 96)
    runes = [
        (w * 0.43, h * 0.42),
        (w * 0.53, h * 0.42),
        (w * 0.63, h * 0.42),
        (w * 0.48, h * 0.61),
        (w * 0.58, h * 0.61),
    ]
    for index, (x, y) in enumerate(runes):
        size = max(10, w // 32)
        if index % 2 == 0:
            draw.line((x - size, y, x, y - size, x + size, y), fill=rune, width=stroke)
            draw.line((x, y - size, x, y + size), fill=magic_core, width=max(1, stroke - 1))
        else:
            draw.rectangle((x - size, y - size, x + size, y + size), outline=rune, width=stroke)
            draw.line((x - size, y + size, x + size, y - size), fill=magic_core, width=stroke)

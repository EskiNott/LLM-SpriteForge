from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from solollm_spriteforge.core.errors import RenderError, SpriteForgeError, UnsupportedAssetTypeError
from solollm_spriteforge.core.paths import resolve_inside, to_project_relative
from solollm_spriteforge.exporters.manifest import build_asset_manifest, write_json_manifest
from solollm_spriteforge.exporters.png import write_png
from solollm_spriteforge.recipes.loader import load_recipe
from solollm_spriteforge.recipes.models import AssetRecipe

from .base import Renderer
from .fx import FXRenderer
from .item_icon import ItemIconRenderer
from .simple import CharacterRenderer, TextureRenderer
from .tile import TileRenderer
from .ui import UIRenderer


@dataclass(frozen=True)
class RenderResult:
    output_path: Path
    manifest_path: Path | None
    manifest: dict | None
    width: int
    height: int


REGISTRY: dict[str, Renderer] = {
    "item_icon": ItemIconRenderer(),
    "tile": TileRenderer(),
    "ui": UIRenderer(),
    "fx": FXRenderer(),
    "character": CharacterRenderer(),
    "texture": TextureRenderer(),
}


def get_renderer(asset_type: str) -> Renderer:
    try:
        return REGISTRY[asset_type]
    except KeyError as exc:
        raise UnsupportedAssetTypeError(
            f"unsupported asset type {asset_type!r}; supported renderer types are "
            f"{', '.join(sorted(REGISTRY))}"
        ) from exc


def render_recipe(
    recipe_or_path: str | Path | AssetRecipe,
    *,
    project_root: str | Path | None = None,
    overwrite: bool = True,
) -> RenderResult:
    root = Path(project_root or ".").resolve()
    recipe_path: Path | None = None
    if isinstance(recipe_or_path, AssetRecipe):
        recipe = recipe_or_path
    else:
        recipe_path = Path(recipe_or_path)
        recipe = load_recipe(recipe_path)

    renderer = get_renderer(recipe.asset.type)
    try:
        image = renderer.render(recipe).convert("RGBA")
    except SpriteForgeError:
        raise
    except Exception as exc:  # pragma: no cover - defensive wrapping
        raise RenderError(f"render failed for {recipe.asset.name}: {exc}") from exc

    frame_width = recipe.size[0]
    frame_height = recipe.size[1]
    if recipe.export.scale != 1:
        scaled_size = (image.width * recipe.export.scale, image.height * recipe.export.scale)
        image = image.resize(scaled_size, Image.Resampling.NEAREST)
        frame_width *= recipe.export.scale
        frame_height *= recipe.export.scale

    output_path = resolve_inside(root, recipe.export.path)
    write_png(image, output_path, overwrite=overwrite)

    manifest_path: Path | None = None
    manifest: dict | None = None
    if recipe.export.manifest:
        recipe_ref = None
        if recipe_path is not None:
            recipe_ref = to_project_relative(recipe_path, root)
        manifest = build_asset_manifest(
            name=recipe.asset.name,
            asset_type=recipe.asset.type,
            image=recipe.export.path,
            width=image.width,
            height=image.height,
            frame_width=frame_width,
            frame_height=frame_height,
            frames=recipe.frames,
            fps=recipe.fps if recipe.animation else None,
            loop=recipe.loop if recipe.animation else None,
            seed=recipe.asset.seed,
            recipe=recipe_ref,
        )
        manifest_path = output_path.with_suffix(".json")
        write_json_manifest(manifest_path, manifest)

    return RenderResult(
        output_path=output_path,
        manifest_path=manifest_path,
        manifest=manifest,
        width=image.width,
        height=image.height,
    )

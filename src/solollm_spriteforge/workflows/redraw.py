from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PIL import Image

from solollm_spriteforge.core.errors import BundleError
from solollm_spriteforge.core.paths import resolve_inside, to_project_relative

BEST_EFFORT_REDRAW_MODE = "best_effort_redraw_no_source_pixels"


def get_redraw_workflow() -> dict[str, Any]:
    return {
        "name": "screenshot_asset_best_effort_redraw",
        "manifest_mode": BEST_EFFORT_REDRAW_MODE,
        "principle": (
            "Use screenshots as reference only. Do not deliver crops, masks, erases, "
            "inpainted source pixels, or source-pixel cutouts as final game assets."
        ),
        "required_outputs": [
            "assets/redrawn/*.png",
            "best_effort_redraw_manifest.json",
            "recomposed preview",
            "source-vs-redraw comparison",
            "contact sheet",
        ],
        "mandatory_steps": [
            "Identify background, characters/enemies, props, FX, HUD, icons, panels, bars, buttons, and overlays.",
            "Identify runtime text and numbers; do not bake them into reusable art.",
            "Redraw independent assets without using source pixels as final asset pixels.",
            "Preserve silhouette, proportions, layout, and perspective before polish.",
            "Keep the background backplate complete; put holes, shadows, glows, and vignettes in overlays.",
            "Compose a preview scene from the redrawn layers.",
            "Generate a source-vs-redraw comparison.",
            "Generate a contact sheet for all assets.",
            "Validate and package the bundle.",
            "Inspect comparison/contact sheet and fix obvious misses before returning.",
        ],
        "quality_gate": [
            "no_source_pixel_reuse_declared",
            "recognizable_silhouette",
            "separate_layer_ownership",
            "no_baked_runtime_text",
            "complete_background_backplate",
            "preview_parity",
            "contact_sheet_review",
        ],
    }


def validate_redraw_bundle(
    bundle_or_manifest: str | Path,
    *,
    project_root: str | Path = ".",
) -> dict[str, Any]:
    root = Path(project_root).resolve()
    manifest_path = _find_manifest(Path(bundle_or_manifest), root)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    warnings: list[str] = []

    mode = manifest.get("mode")
    if mode != BEST_EFFORT_REDRAW_MODE:
        raise BundleError(
            f"redraw manifest mode must be {BEST_EFFORT_REDRAW_MODE!r}; got {mode!r}"
        )

    assets = manifest.get("assets")
    if not isinstance(assets, list) or not assets:
        raise BundleError("redraw manifest must include a non-empty assets list")
    previews = manifest.get("previews")
    if not isinstance(previews, list) or not previews:
        raise BundleError("redraw manifest must include previews")

    asset_infos = [_check_png_asset_entry(asset, root) for asset in assets]
    preview_infos = [_check_png_path(path, root, "preview") for path in previews]

    preview_names = [str(path).lower() for path in previews]
    if not any("source" in name and ("redraw" in name or "comparison" in name) for name in preview_names):
        raise BundleError("redraw bundle must include a source-vs-redraw comparison preview")
    if not any("contact" in name or "sheet" in name for name in preview_names):
        raise BundleError("redraw bundle must include a contact sheet preview")
    if not any("preview" in name for name in preview_names):
        raise BundleError("redraw bundle must include a recomposed preview image")

    categories = {str(asset.get("kind", "")) for asset in assets if isinstance(asset, dict)}
    if "background" in categories:
        _warn_if_background_has_large_transparent_hole(asset_infos, warnings)
    else:
        warnings.append("no asset with kind='background' found")

    if not any(kind in categories for kind in {"enemy_sprite", "character"}):
        warnings.append("no enemy_sprite/character asset found")
    if not any(kind.startswith("ui_") or kind in {"ui_icon", "ui_panel", "ui_bar"} for kind in categories):
        warnings.append("no UI assets found")

    warnings.append(
        "no-source-pixel reuse cannot be proven automatically; this validator checks declared mode, "
        "bundle structure, PNG readability, previews, and obvious background-alpha holes"
    )
    return {
        "ok": True,
        "manifest_path": to_project_relative(manifest_path, root),
        "mode": mode,
        "asset_count": len(asset_infos),
        "preview_count": len(preview_infos),
        "warnings": warnings,
    }


def _find_manifest(path: Path, root: Path) -> Path:
    candidate = path if path.is_absolute() else (root / path)
    candidate = candidate.resolve()
    if candidate.is_dir():
        matches = sorted(candidate.glob("manifests/*best_effort_redraw_manifest.json"))
        if not matches:
            matches = sorted(candidate.glob("manifests/*.json"))
        if not matches:
            raise BundleError(f"no redraw manifest found in {candidate}")
        return matches[0].resolve()
    if not candidate.exists():
        raise BundleError(f"redraw manifest does not exist: {candidate}")
    return candidate


def _check_png_asset_entry(asset: Any, root: Path) -> dict[str, Any]:
    if not isinstance(asset, dict):
        raise BundleError("asset entries must be objects")
    path = asset.get("path")
    if not isinstance(path, str):
        raise BundleError("asset entry must include a string path")
    info = _check_png_path(path, root, "asset")
    return {**asset, **info}


def _check_png_path(path: str, root: Path, label: str) -> dict[str, Any]:
    target = resolve_inside(root, path)
    if not target.exists():
        raise BundleError(f"{label} PNG does not exist: {path}")
    try:
        with Image.open(target) as image:
            rgba = image.convert("RGBA")
            return {
                "path": path,
                "width": rgba.width,
                "height": rgba.height,
                "alpha_min": rgba.getchannel("A").getextrema()[0],
            }
    except OSError as exc:
        raise BundleError(f"{label} is not a readable PNG: {path}") from exc


def _warn_if_background_has_large_transparent_hole(
    asset_infos: list[dict[str, Any]],
    warnings: list[str],
) -> None:
    for asset in asset_infos:
        if asset.get("kind") != "background":
            continue
        alpha_min = int(asset.get("alpha_min", 255))
        if alpha_min < 255:
            warnings.append(
                f"background asset has transparency and may contain a hole: {asset.get('path')}"
            )

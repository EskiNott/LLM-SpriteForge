from __future__ import annotations

from pathlib import Path
from typing import Any

from solollm_spriteforge.bundles.package import package_bundle
from solollm_spriteforge.plans.loader import validate_extraction_plan
from solollm_spriteforge.plans.runner import render_plan
from solollm_spriteforge.recipes.loader import validate_recipe
from solollm_spriteforge.recipes.templates import create_recipe_template
from solollm_spriteforge.renderers.registry import render_recipe
from solollm_spriteforge.workflows.redraw import get_redraw_workflow, validate_redraw_bundle


def validate_recipe_tool(path: str) -> dict[str, Any]:
    recipe = validate_recipe(path)
    return {"ok": True, "name": recipe.asset.name, "type": recipe.asset.type}


def render_asset_tool(path: str, project_root: str = ".") -> dict[str, Any]:
    result = render_recipe(path, project_root=project_root)
    return {
        "ok": True,
        "output_path": str(result.output_path),
        "manifest_path": str(result.manifest_path) if result.manifest_path else None,
    }


def create_recipe_template_tool(asset_type: str, name: str) -> dict[str, Any]:
    return {"ok": True, "recipe": create_recipe_template(asset_type, name)}


def validate_extraction_plan_tool(path: str) -> dict[str, Any]:
    plan = validate_extraction_plan(path)
    return {"ok": True, "image_type": plan.image_type, "elements": len(plan.elements)}


def render_extraction_plan_tool(path: str, project_root: str = ".") -> dict[str, Any]:
    result = render_plan(path, project_root=project_root)
    return {
        "ok": True,
        "rendered_assets": [str(path) for path in result.rendered_assets],
        "checked_assets": [str(path) for path in result.checked_assets],
        "report_path": str(result.report_path),
        "warnings": result.warnings,
    }


def package_asset_bundle_tool(bundle_root: str, project_root: str = ".") -> dict[str, Any]:
    result = package_bundle(Path(bundle_root), project_root=project_root)
    return {
        "ok": True,
        "bundle_manifest_path": str(result.bundle_manifest_path),
        "extraction_report_path": str(result.extraction_report_path),
        "preview_sheet_path": str(result.preview_sheet_path),
        "asset_count": result.asset_count,
        "warnings": result.warnings,
    }


def get_redraw_workflow_tool() -> dict[str, Any]:
    """Return the mandatory workflow for screenshot-to-asset best-effort redraw tasks."""
    return {"ok": True, "workflow": get_redraw_workflow()}


def validate_redraw_bundle_tool(bundle_or_manifest: str, project_root: str = ".") -> dict[str, Any]:
    """Validate that a best-effort redraw bundle follows the Agent workflow contract."""
    result = validate_redraw_bundle(bundle_or_manifest, project_root=project_root)
    return result

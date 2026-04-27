from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from solollm_spriteforge.bundles.asset_checker import check_png_asset
from solollm_spriteforge.bundles.reports import build_extraction_report, write_report
from solollm_spriteforge.core.errors import AssetCheckError, BundleError
from solollm_spriteforge.core.paths import resolve_inside, to_project_relative
from solollm_spriteforge.plans.loader import load_extraction_plan
from solollm_spriteforge.renderers.registry import RenderResult, render_recipe


@dataclass(frozen=True)
class PlanRunResult:
    rendered_assets: list[Path]
    checked_assets: list[Path]
    report_path: Path
    warnings: list[str]


def render_plan(
    plan_path: str | Path,
    *,
    project_root: str | Path | None = None,
    overwrite: bool = True,
) -> PlanRunResult:
    root = Path(project_root or ".").resolve()
    plan_file = Path(plan_path)
    if not plan_file.is_absolute():
        plan_file = root / plan_file
    plan = load_extraction_plan(plan_file)
    rendered: list[Path] = []
    checked: list[Path] = []
    report_elements: list[dict] = []
    warnings: list[str] = []

    for element in plan.elements:
        output_paths: list[str] = []
        for output in element.outputs:
            if output.kind == "recipe_rendered_asset":
                if output.recipe is None:
                    continue
                result: RenderResult = render_recipe(
                    resolve_inside(root, output.recipe),
                    project_root=root,
                    overwrite=overwrite,
                )
                rendered.append(result.output_path)
                if output.path and result.output_path != resolve_inside(root, output.path):
                    warnings.append(
                        f"rendered recipe path differs from plan output for {element.id}: "
                        f"{to_project_relative(result.output_path, root)} != {output.path}"
                    )
                if output.path:
                    output_paths.append(output.path)
            elif output.kind == "agent_provided_asset":
                if output.path is None:
                    continue
                asset_path = resolve_inside(root, output.path)
                try:
                    check_png_asset(asset_path)
                    checked.append(asset_path)
                except AssetCheckError as exc:
                    if output.required:
                        raise BundleError(str(exc)) from exc
                    warnings.append(str(exc))
                output_paths.append(output.path)
        report_elements.append(
            {
                "id": element.id,
                "category": element.category,
                "name": element.name,
                "outputs": output_paths,
                "requirements": element.requirements,
            }
        )

    report = build_extraction_report(
        source_plan=to_project_relative(plan_file, root),
        image_type=plan.image_type,
        elements=report_elements,
        warnings=warnings,
    )
    report_path = resolve_inside(root, plan.bundle_outputs.extraction_report)
    write_report(report_path, report)
    _copy_plan_to_bundle(plan_file, root, plan.bundle_outputs.extraction_report)
    return PlanRunResult(
        rendered_assets=rendered,
        checked_assets=checked,
        report_path=report_path,
        warnings=warnings,
    )


def _copy_plan_to_bundle(plan_file: Path, root: Path, report_path: str) -> None:
    parts = Path(report_path).parts
    if "manifests" not in parts:
        return
    manifest_index = parts.index("manifests")
    bundle_rel = Path(*parts[:manifest_index]) if manifest_index else Path(".")
    target = (root / bundle_rel / "extraction_plan.json").resolve()
    if target == plan_file.resolve():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(plan_file, target)


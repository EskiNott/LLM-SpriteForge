from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from solollm_spriteforge.core.errors import AssetCheckError, BundleError
from solollm_spriteforge.core.paths import resolve_inside, to_project_relative
from solollm_spriteforge.plans.loader import load_extraction_plan
from solollm_spriteforge.plans.models import Element, ExtractionPlan, PlanOutput

from .asset_checker import check_png_asset
from .manifest import build_bundle_manifest, write_bundle_manifest
from .preview import create_bundle_preview
from .reports import build_extraction_report, write_report


@dataclass(frozen=True)
class BundleResult:
    bundle_manifest_path: Path
    extraction_report_path: Path
    preview_sheet_path: Path
    asset_count: int
    warnings: list[str]


def package_bundle(
    bundle_root: str | Path,
    *,
    plan_path: str | Path | None = None,
    project_root: str | Path | None = None,
) -> BundleResult:
    root = Path(project_root or ".").resolve()
    bundle_path = Path(bundle_root)
    bundle_abs = bundle_path if bundle_path.is_absolute() else (root / bundle_path)
    plan_file = _find_plan(bundle_abs, root, plan_path)
    if plan_file:
        plan = load_extraction_plan(plan_file)
        assets, report_elements, warnings = _assets_from_plan(plan, root)
        source_plan = to_project_relative(plan_file, root)
        outputs = plan.bundle_outputs
        report_path = resolve_inside(root, outputs.extraction_report)
        manifest_path = resolve_inside(root, outputs.asset_bundle_manifest)
        preview_path = resolve_inside(root, outputs.preview_sheet)
    else:
        assets, report_elements, warnings = _assets_from_directory(bundle_abs, root)
        source_plan = None
        report_path = bundle_abs / "manifests" / "extraction_report.json"
        manifest_path = bundle_abs / "manifests" / "asset_bundle_manifest.json"
        preview_path = bundle_abs / "previews" / "extracted_contact_sheet.png"

    report = build_extraction_report(
        source_plan=source_plan or "",
        image_type=plan.image_type if plan_file else "directory_bundle",
        elements=report_elements,
        warnings=warnings,
    )
    write_report(report_path, report)
    preview_rel = to_project_relative(preview_path, root)
    manifest = build_bundle_manifest(
        bundle_name=bundle_abs.name,
        source_plan=source_plan,
        assets=[_strip_absolute(asset) for asset in assets],
        previews=[preview_rel],
        warnings=warnings,
    )
    write_bundle_manifest(manifest_path, manifest)
    create_bundle_preview(assets, output_path=preview_path, project_root=root)
    return BundleResult(
        bundle_manifest_path=manifest_path,
        extraction_report_path=report_path,
        preview_sheet_path=preview_path,
        asset_count=len(assets),
        warnings=warnings,
    )


def _find_plan(bundle_abs: Path, root: Path, plan_path: str | Path | None) -> Path | None:
    if plan_path:
        candidate = Path(plan_path)
        return candidate if candidate.is_absolute() else root / candidate
    candidates = [
        bundle_abs / "extraction_plan.json",
        *sorted(bundle_abs.glob("*.plan.json")),
        root / "examples" / "extraction_plans" / f"{bundle_abs.name}.plan.json",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def _assets_from_plan(
    plan: ExtractionPlan,
    root: Path,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]:
    assets: list[dict[str, Any]] = []
    report_elements: list[dict[str, Any]] = []
    warnings: list[str] = []
    for element in plan.elements:
        output_paths: list[str] = []
        for index, output in enumerate(element.outputs):
            if output.kind == "external_reference":
                continue
            if not output.path:
                continue
            asset = _check_output(element, output, index, root, warnings)
            assets.append(asset)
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
    return assets, report_elements, warnings


def _check_output(
    element: Element,
    output: PlanOutput,
    index: int,
    root: Path,
    warnings: list[str],
) -> dict[str, Any]:
    assert output.path is not None
    path = resolve_inside(root, output.path)
    try:
        info = check_png_asset(path)
    except AssetCheckError as exc:
        if output.required:
            raise BundleError(str(exc)) from exc
        warnings.append(str(exc))
        info = {"format": "png", "width": 0, "height": 0, "transparent": bool(output.transparent)}
    return {
        "id": f"{element.id}_{index}",
        "element_id": element.id,
        "name": element.name if not output.state else f"{element.name}_{output.state}",
        "category": element.category,
        "kind": output.kind,
        "path": output.path,
        "absolute_path": path,
        "format": info["format"],
        "width": info["width"],
        "height": info["height"],
        "transparent": output.transparent if output.transparent is not None else info["transparent"],
        "required": output.required,
        **({"state": output.state} if output.state else {}),
    }


def _assets_from_directory(
    bundle_abs: Path,
    root: Path,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]:
    assets: list[dict[str, Any]] = []
    warnings: list[str] = []
    for index, path in enumerate(sorted((bundle_abs / "assets").rglob("*.png"))):
        info = check_png_asset(path)
        rel = to_project_relative(path, root)
        assets.append(
            {
                "id": f"asset_{index}",
                "element_id": "",
                "name": path.stem,
                "category": path.parent.name,
                "kind": "agent_provided_asset",
                "path": rel,
                "absolute_path": path,
                "format": "png",
                "width": info["width"],
                "height": info["height"],
                "transparent": info["transparent"],
                "required": True,
            }
        )
    report_elements = [
        {
            "id": asset["id"],
            "category": asset["category"],
            "name": asset["name"],
            "outputs": [asset["path"]],
            "requirements": [],
        }
        for asset in assets
    ]
    return assets, report_elements, warnings


def _strip_absolute(asset: dict[str, Any]) -> dict[str, Any]:
    clean = dict(asset)
    clean.pop("absolute_path", None)
    return clean


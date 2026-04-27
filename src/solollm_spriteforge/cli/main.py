from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer
import yaml
from rich.console import Console

from solollm_spriteforge.bundles.package import package_bundle as package_bundle_api
from solollm_spriteforge.core.errors import SpriteForgeError
from solollm_spriteforge.exporters.preview_sheet import create_preview_sheet
from solollm_spriteforge.plans.loader import validate_extraction_plan as validate_plan_api
from solollm_spriteforge.plans.runner import render_plan as render_plan_api
from solollm_spriteforge.recipes.loader import validate_recipe as validate_recipe_api
from solollm_spriteforge.recipes.templates import create_recipe_template
from solollm_spriteforge.renderers.registry import render_recipe as render_recipe_api
from solollm_spriteforge.version import __version__
from solollm_spriteforge.workflows.redraw import (
    get_redraw_workflow as get_redraw_workflow_api,
    validate_redraw_bundle as validate_redraw_bundle_api,
)

app = typer.Typer(
    name="spriteforge",
    help="SoloLLM SpriteForge: recipe-first and Agent-guided PNG game asset tooling.",
    no_args_is_help=True,
)
console = Console()


def _handle_error(exc: Exception) -> None:
    if isinstance(exc, SpriteForgeError):
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(1) from exc
    raise exc


def _version_callback(value: bool) -> None:
    if value:
        console.print(__version__)
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option("--version", callback=_version_callback, help="Show version and exit."),
    ] = False,
) -> None:
    _ = version


@app.command()
def validate(recipe: Annotated[Path, typer.Argument(help="YAML or JSON asset recipe.")]) -> None:
    """Validate an asset recipe."""
    try:
        result = validate_recipe_api(recipe)
    except Exception as exc:
        _handle_error(exc)
    console.print(f"[green]OK[/green] recipe {recipe} ({result.asset.type}:{result.asset.name})")


@app.command()
def render(
    recipe: Annotated[Path, typer.Argument(help="YAML or JSON asset recipe.")],
    project_root: Annotated[Path, typer.Option("--project-root", help="Project root for outputs.")] = Path("."),
    no_overwrite: Annotated[bool, typer.Option("--no-overwrite", help="Fail if outputs already exist.")] = False,
) -> None:
    """Render one asset recipe."""
    try:
        result = render_recipe_api(recipe, project_root=project_root, overwrite=not no_overwrite)
    except Exception as exc:
        _handle_error(exc)
    console.print(f"[green]Rendered[/green] {result.output_path}")
    if result.manifest_path:
        console.print(f"[green]Manifest[/green] {result.manifest_path}")


@app.command()
def batch(
    recipes_dir: Annotated[Path, typer.Argument(help="Directory containing recipe files.")],
    project_root: Annotated[Path, typer.Option("--project-root", help="Project root for outputs.")] = Path("."),
    no_overwrite: Annotated[bool, typer.Option("--no-overwrite", help="Fail if outputs already exist.")] = False,
) -> None:
    """Render all recipes in a directory."""
    files = sorted(
        [
            *recipes_dir.glob("*.yaml"),
            *recipes_dir.glob("*.yml"),
            *recipes_dir.glob("*.json"),
        ]
    )
    if not files:
        console.print(f"[yellow]No recipes found in {recipes_dir}[/yellow]")
        return
    rendered = 0
    for recipe in files:
        try:
            result = render_recipe_api(recipe, project_root=project_root, overwrite=not no_overwrite)
        except Exception as exc:
            _handle_error(exc)
        rendered += 1
        console.print(f"[green]Rendered[/green] {result.output_path}")
    console.print(f"[green]Done[/green] {rendered} recipe(s)")


@app.command()
def preview(
    recipe: Annotated[Path, typer.Argument(help="Recipe to render and preview.")],
    output: Annotated[Path | None, typer.Option("--output", "-o", help="Preview PNG path.")] = None,
    project_root: Annotated[Path, typer.Option("--project-root", help="Project root for outputs.")] = Path("."),
) -> None:
    """Render a recipe and generate a one-item contact sheet."""
    try:
        result = render_recipe_api(recipe, project_root=project_root, overwrite=True)
        asset = validate_recipe_api(recipe)
        out = output or Path("previews") / f"{asset.asset.name}_preview.png"
        preview_path = project_root / out if not out.is_absolute() else out
        create_preview_sheet(
            [
                {
                    "path": asset.export.path,
                    "absolute_path": result.output_path,
                    "name": asset.asset.name,
                    "category": asset.asset.type,
                }
            ],
            output_path=preview_path,
            project_root=project_root,
        )
    except Exception as exc:
        _handle_error(exc)
    console.print(f"[green]Preview[/green] {preview_path}")


@app.command("init-recipe")
def init_recipe(
    asset_type: Annotated[str, typer.Argument(help="Asset type, e.g. item_icon, tile, ui, fx.")],
    name: Annotated[str, typer.Argument(help="Safe asset name.")],
    output: Annotated[Path | None, typer.Option("--output", "-o", help="Where to write the recipe.")] = None,
) -> None:
    """Create a starter recipe template."""
    data = create_recipe_template(asset_type, name)
    text = yaml.safe_dump(data, sort_keys=False)
    if output is None:
        output = Path("recipes/generated") / f"{name}.yaml"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    console.print(f"[green]Recipe[/green] {output}")


@app.command("validate-extraction-plan")
def validate_extraction_plan(
    plan: Annotated[Path, typer.Argument(help="Agent-authored extraction plan JSON.")],
) -> None:
    """Validate an Agent extraction plan."""
    try:
        result = validate_plan_api(plan)
    except Exception as exc:
        _handle_error(exc)
    console.print(f"[green]OK[/green] plan {plan} ({len(result.elements)} element(s))")


@app.command("render-plan")
def render_plan(
    plan: Annotated[Path, typer.Argument(help="Agent-authored extraction plan JSON.")],
    project_root: Annotated[Path, typer.Option("--project-root", help="Project root for outputs.")] = Path("."),
    no_overwrite: Annotated[bool, typer.Option("--no-overwrite", help="Fail if outputs already exist.")] = False,
) -> None:
    """Render recipe outputs and check agent-provided PNGs from a plan."""
    try:
        result = render_plan_api(plan, project_root=project_root, overwrite=not no_overwrite)
    except Exception as exc:
        _handle_error(exc)
    console.print(
        f"[green]Plan rendered[/green] {len(result.rendered_assets)} rendered, "
        f"{len(result.checked_assets)} checked"
    )
    console.print(f"[green]Report[/green] {result.report_path}")


@app.command("package-bundle")
def package_bundle(
    bundle_root: Annotated[Path, typer.Argument(help="Bundle root directory.")],
    plan: Annotated[Path | None, typer.Option("--plan", help="Optional extraction plan path.")] = None,
    project_root: Annotated[Path, typer.Option("--project-root", help="Project root for outputs.")] = Path("."),
) -> None:
    """Generate bundle manifest, extraction report, and preview sheet."""
    try:
        result = package_bundle_api(bundle_root, plan_path=plan, project_root=project_root)
    except Exception as exc:
        _handle_error(exc)
    console.print(f"[green]Bundle[/green] {result.bundle_manifest_path}")
    console.print(f"[green]Report[/green] {result.extraction_report_path}")
    console.print(f"[green]Preview[/green] {result.preview_sheet_path}")


@app.command("preview-bundle")
def preview_bundle(
    bundle_manifest: Annotated[Path, typer.Argument(help="Asset bundle manifest JSON.")],
    output: Annotated[Path | None, typer.Option("--output", "-o", help="Preview PNG path.")] = None,
    project_root: Annotated[Path, typer.Option("--project-root", help="Project root for outputs.")] = Path("."),
) -> None:
    """Create a preview sheet from an existing bundle manifest."""
    try:
        manifest = json.loads(bundle_manifest.read_text(encoding="utf-8"))
        assets = manifest.get("assets", [])
        preview_path = output or Path(manifest.get("previews", ["previews/bundle_preview.png"])[0])
        if not preview_path.is_absolute():
            preview_path = project_root / preview_path
        create_preview_sheet(assets, output_path=preview_path, project_root=project_root)
    except Exception as exc:
        _handle_error(exc)
    console.print(f"[green]Preview[/green] {preview_path}")


@app.command("redraw-workflow")
def redraw_workflow(
    json_output: Annotated[
        bool,
        typer.Option("--json", help="Print the workflow contract as JSON."),
    ] = False,
) -> None:
    """Show the screenshot best-effort redraw workflow contract for Agents."""
    workflow = get_redraw_workflow_api()
    if json_output:
        console.print(json.dumps(workflow, indent=2))
        return
    console.print("[green]Best-effort redraw workflow[/green]")
    console.print(f"Mode: {workflow['manifest_mode']}")
    console.print(workflow["principle"])
    console.print("Required outputs:")
    for item in workflow["required_outputs"]:
        console.print(f"- {item}")
    console.print("Quality gate:")
    for item in workflow["quality_gate"]:
        console.print(f"- {item}")


@app.command("validate-redraw-bundle")
def validate_redraw_bundle(
    bundle_or_manifest: Annotated[
        Path,
        typer.Argument(help="Best-effort redraw bundle root or manifest JSON."),
    ],
    project_root: Annotated[Path, typer.Option("--project-root", help="Project root.")] = Path("."),
) -> None:
    """Validate a best-effort redraw bundle contract."""
    try:
        result = validate_redraw_bundle_api(bundle_or_manifest, project_root=project_root)
    except Exception as exc:
        _handle_error(exc)
    console.print(f"[green]OK[/green] redraw bundle {result['manifest_path']}")
    console.print(f"[green]Assets[/green] {result['asset_count']}")
    console.print(f"[green]Previews[/green] {result['preview_count']}")
    for warning in result["warnings"]:
        console.print(f"[yellow]Warning[/yellow] {warning}")

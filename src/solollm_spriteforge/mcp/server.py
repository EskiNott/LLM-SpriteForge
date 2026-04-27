from __future__ import annotations

from .tools import (
    create_recipe_template_tool,
    get_redraw_workflow_tool,
    package_asset_bundle_tool,
    render_asset_tool,
    render_extraction_plan_tool,
    validate_extraction_plan_tool,
    validate_recipe_tool,
    validate_redraw_bundle_tool,
)


def create_server():
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise RuntimeError("Install with the mcp extra: pip install -e .[mcp]") from exc

    server = FastMCP("solollm-spriteforge")

    server.tool(name="validate_recipe")(validate_recipe_tool)
    server.tool(name="render_asset")(render_asset_tool)
    server.tool(name="create_recipe_template")(create_recipe_template_tool)
    server.tool(name="validate_extraction_plan")(validate_extraction_plan_tool)
    server.tool(name="render_extraction_plan")(render_extraction_plan_tool)
    server.tool(name="package_asset_bundle")(package_asset_bundle_tool)
    server.tool(name="get_redraw_workflow")(get_redraw_workflow_tool)
    server.tool(name="validate_redraw_bundle")(validate_redraw_bundle_tool)
    return server


def main() -> None:
    create_server().run()


if __name__ == "__main__":
    main()

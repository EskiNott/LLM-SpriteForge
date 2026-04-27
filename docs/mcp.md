# MCP

Install the optional dependency:

```bash
pip install -e .[mcp]
python -m solollm_spriteforge.mcp.server
```

Tools:

- `validate_recipe`
- `render_asset`
- `create_recipe_template`
- `validate_extraction_plan`
- `render_extraction_plan`
- `package_asset_bundle`
- `get_redraw_workflow`
- `validate_redraw_bundle`

No image analysis tools are exposed. The MCP server cannot segment screenshots, remove backgrounds, OCR text, inpaint screenshots, redraw source art, or convert a composed mockup into clean game assets. Uploaded images should be treated as visual reference for the Agent, not as direct extraction input for SpriteForge.

For screenshot-to-asset requests, Agents should call `get_redraw_workflow` first. Before returning a best-effort redraw bundle, call `validate_redraw_bundle`.

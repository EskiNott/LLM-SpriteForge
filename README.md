# LLM SpriteForge

[中文说明](README_zh.md)

> **AI-generated project notice**
>
> This repository was generated entirely by AI, including code, examples, tests, docs, and README files. Treat it as an AI-generated prototype and review it before serious use.

LLM SpriteForge lets you ask an Agent to create small, isolated 2D game assets and get local PNG files back.

```text
You:   "Please draw me a 64x64 pixel-art red potion icon."
Agent: uses SpriteForge locally and returns a PNG.
```

You do not need to write YAML, recipes, manifests, or CLI commands during normal use. Those are implementation details for the Agent.

## Preview

| Magic anvil | Potion | Grass tile | UI button | Fire FX |
|---|---|---|---|---|
| <img src="docs/assets/readme/magic_anvil_hammer.png" width="128" alt="Magic anvil and hammer"> | <img src="docs/assets/readme/red_potion.png" width="96" alt="Red potion"> | <img src="docs/assets/readme/grass_tile.png" width="96" alt="Grass tile"> | <img src="docs/assets/readme/fantasy_button.png" width="160" alt="Fantasy button"> | <img src="docs/assets/readme/fire_fx.png" width="240" alt="Fire FX spritesheet"> |

## What It Is

LLM SpriteForge is a local rendering tool used by an AI Agent. The intended flow is:

1. You describe the asset you want.
2. The Agent writes a structured SpriteForge recipe.
3. SpriteForge validates and renders a clean PNG asset from that recipe.

The important part: SpriteForge is for creating original, isolated assets. It is not a screenshot-ripping pipeline.

It is useful when you want small, reproducible game assets such as:

- item icons
- tiles
- UI buttons and bars
- simple effects
- tiny characters or textures
- preview sheets and asset bundle manifests

## Important Limits

SpriteForge is not an AI image model and it is not an automatic asset extractor.

It does **not**:

- turn full screenshots into clean game-ready sprites
- remove backgrounds from characters or props
- erase UI text from buttons
- segment layered objects from a finished scene
- OCR or understand uploaded images by itself
- call cloud image APIs

If a user uploads a screenshot, the screenshot should be treated as reference material only. The Agent may inspect it, identify useful design targets, and then create new clean assets from recipes. Rectangular crops from screenshots are reference crops, not production-ready game assets.

Cropping, masking, background erasing, and inpainting are also not redraw workflows. They may be useful for annotation or temporary reference sheets, but they must not be presented as rebuilt game assets. High-fidelity screenshot decomposition requires a real redraw step by an artist, a dedicated image-generation model, or another external art pipeline; SpriteForge can package the resulting clean PNG files, but it cannot create that kind of redraw by itself.

When no external art pipeline is available, Agents should follow the best-effort redraw workflow: redraw independent assets from reference without source pixels, build a recomposed preview, compare it with the source, and fix obvious shape/layout errors before returning. See [Redraw Workflow](docs/redraw-workflow.md).

## Getting Started

This is the intended user flow from zero to first image.

### 1. Install the local tool

Clone the repository and install it in editable mode:

```bash
git clone https://github.com/EskiNott/LLM-SpriteForge.git
cd LLM-SpriteForge
pip install -e .[dev,mcp]
```

Use Python 3.11 or newer.

If your shell has trouble with extras, use quotes:

```bash
pip install -e ".[dev,mcp]"
```

### 2. Add SpriteForge to your Agent editor

Add SpriteForge as an MCP server in your Agent editor:

```json
{
  "mcpServers": {
    "spriteforge": {
      "command": "python",
      "args": ["-m", "solollm_spriteforge.mcp.server"],
      "cwd": "PATH_TO_YOUR/LLM-SpriteForge"
    }
  }
}
```

Replace `PATH_TO_YOUR/LLM-SpriteForge` with the folder where you cloned this repository.

Example on Windows:

```json
{
  "mcpServers": {
    "spriteforge": {
      "command": "python",
      "args": ["-m", "solollm_spriteforge.mcp.server"],
      "cwd": "F:\\Desktop\\LLM-SpriteForge"
    }
  }
}
```

Restart your Agent editor after changing MCP settings.

### 3. Ask the Agent to draw an asset

Use normal language:

```text
Please draw me a 64x64 pixel-art red potion icon.
```

Other examples:

```text
Please draw a 2D pixel-art magic anvil with a hammer on top.
Please make a dark forest grass tile for a top-down RPG.
Please create a fantasy UI button with idle and pressed states.
Please create a looping pixel-art fire effect spritesheet.
```

The Agent should return a PNG image. It may also return a manifest JSON file.

### 4. Find the generated files

By default, rendered assets are written under:

```text
examples/generated/assets/
```

For example:

```text
examples/generated/assets/items/red_potion.png
examples/generated/assets/items/red_potion.json
```

The `.png` file is the game asset. The `.json` file is metadata for game workflows.

## What The Agent Can Call

When connected through MCP, SpriteForge exposes these tools:

- `validate_recipe`
- `render_asset`
- `create_recipe_template`
- `validate_extraction_plan`
- `render_extraction_plan`
- `package_asset_bundle`
- `get_redraw_workflow`
- `validate_redraw_bundle`

Suggested Agent instruction:

```text
When the user asks for a game asset, use SpriteForge behind the scenes.
Do not ask the user to write recipes.
Create the recipe yourself, validate it, render it, and return the PNG.
For uploaded screenshots, treat the image as reference only.
Do not return rectangular screenshot crops as game-ready assets.
If the user wants assets from a screenshot, recreate them as clean recipe-rendered assets, or clearly explain that real extraction requires manual cleanup, segmentation, or a dedicated image-editing workflow.
Do not call crop, mask, erase, or inpaint output a redraw.
If high-fidelity redraw is required, use an actual redraw/image-generation/art pipeline first, then let SpriteForge validate and package the clean PNG outputs.
If no external art pipeline is available and the user still wants usable assets, create a best-effort redraw bundle with mode best_effort_redraw_no_source_pixels.
The bundle must include redrawn PNGs, a manifest, a recomposed preview, a source-vs-redraw comparison, and a contact sheet.
Before returning, inspect the comparison and fix obvious silhouette, proportion, layout, runtime-text, and background-hole problems.
Call `validate_redraw_bundle` before returning a best-effort redraw bundle.
SpriteForge must not be used for image understanding, OCR, segmentation, background removal, inpainting, or screenshot ripping.
```

## Manual Commands

You do not need these in normal Agent usage, but they are useful for testing.

Render one example:

```bash
spriteforge render examples/recipes/magic_anvil_hammer.yaml
```

Render all examples:

```bash
spriteforge batch examples/recipes/
```

Run an example extraction plan:

```bash
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

Show and validate the screenshot redraw workflow:

```bash
spriteforge redraw-workflow
spriteforge validate-redraw-bundle path/to/best_effort_redraw_bundle/
```

## Python API

```python
from solollm_spriteforge import render_recipe

result = render_recipe("examples/recipes/magic_anvil_hammer.yaml")
print(result.output_path)
```

## Supported Asset Families

- `item_icon`: potion, coin, gem, key, scroll, sword, shield, pickup icon, magic anvil + hammer
- `tile`: grass, dirt, stone, water, lava, wood, snow, sand, wall, floor
- `ui`: button, panel, frame, slot, health bar, mana bar, progress bar
- `fx`: fire, explosion, magic circle, sparkle, slash, impact ring
- lightweight `character` and `texture` renderers

## Development

```bash
pip install -e .[dev,mcp]
pytest
python -m ruff check src tests
```

## License

MIT. See [LICENSE](LICENSE).

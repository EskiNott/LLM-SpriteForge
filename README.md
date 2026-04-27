# LLM SpriteForge

[中文说明](README_zh.md)

> **AI-generated project notice**
>
> This repository was generated entirely by AI, including code, examples, tests, docs, and README files. Treat it as an AI-generated prototype and review it before serious use.

LLM SpriteForge lets you ask an Agent to draw simple 2D game assets and get local PNG files back.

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

LLM SpriteForge is a local tool used by an AI Agent. The Agent turns your natural-language request into a structured asset description, then SpriteForge renders that description into PNG assets.

It is useful when you want small, reproducible game assets such as:

- item icons
- tiles
- UI buttons and bars
- simple effects
- tiny characters or textures
- preview sheets and asset bundle manifests

SpriteForge is not an AI image model. It does not understand uploaded images by itself, segment screenshots, OCR text, remove backgrounds, or call cloud image APIs. The Agent makes those decisions.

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

### 5. Use it with uploaded screenshots

You can also ask an Agent to plan reusable assets from a screenshot:

```text
Please turn this game screenshot into reusable UI buttons, health bars, icons, and a preview bundle.
```

The Agent is responsible for visual reasoning. SpriteForge only validates the plan, renders recipe-based assets, checks provided PNG files, and packages the bundle.

## What The Agent Can Call

When connected through MCP, SpriteForge exposes these tools:

- `validate_recipe`
- `render_asset`
- `create_recipe_template`
- `validate_extraction_plan`
- `render_extraction_plan`
- `package_asset_bundle`

Suggested Agent instruction:

```text
When the user asks for a game asset, use SpriteForge behind the scenes.
Do not ask the user to write recipes.
Create the recipe yourself, validate it, render it, and return the PNG.
For uploaded screenshots, inspect the image yourself and write an extraction plan.
SpriteForge must not be used for image understanding, OCR, segmentation, or background removal.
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


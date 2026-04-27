# LLM SpriteForge

[中文说明](README_zh.md)

> **AI-generated project notice**
>
> This project was generated entirely by AI, including the initial codebase, examples, tests, documentation, and README files. Review and test it before production use.

LLM SpriteForge is a local PNG game asset toolchain for AI Agents.

The intended user experience is simple:

```text
User: "Please draw me a 2D pixel-art magic anvil with a hammer on top."
Agent: writes a SpriteForge recipe, renders it locally, returns PNG + manifest.
```

The user asks in natural language. The Agent handles the recipe. SpriteForge validates and renders the deterministic output.

## Example Outputs

These examples were rendered from recipes in this repository.

| Magic anvil | Potion | Grass tile | UI button | Fire FX |
|---|---|---|---|---|
| <img src="docs/assets/readme/magic_anvil_hammer.png" width="128" alt="Magic anvil and hammer"> | <img src="docs/assets/readme/red_potion.png" width="96" alt="Red potion"> | <img src="docs/assets/readme/grass_tile.png" width="96" alt="Grass tile"> | <img src="docs/assets/readme/fantasy_button.png" width="160" alt="Fantasy button"> | <img src="docs/assets/readme/fire_fx.png" width="240" alt="Fire FX spritesheet"> |

## What This Project Does

- Lets an Agent turn natural-language art requests into editable YAML/JSON recipes.
- Renders recipe-based PNG assets locally with deterministic seeds.
- Generates manifests and preview sheets for game workflows.
- Validates paths, schemas, asset kinds, and Agent-authored extraction plans.
- Packages recipe-rendered assets and Agent-provided PNGs into asset bundles.

SpriteForge is not an AI image model. It does not call cloud APIs, segment screenshots, OCR text, remove backgrounds, or understand uploaded images. Those decisions belong to the Agent.

## Getting Started: Generate Your First Image With An Agent

This section is written for the actual user flow: you ask an Agent to draw something, and the Agent uses SpriteForge in the background.

### 1. Prepare the local tool

```bash
git clone https://github.com/EskiNott/LLM-SpriteForge.git
cd LLM-SpriteForge
pip install -e .[dev,mcp]
```

Use Python 3.11 or newer.

If your shell has trouble with extras, quote the package spec instead:

```bash
pip install -e ".[dev,mcp]"
```

### 2. Add SpriteForge to your Agent editor

Add this MCP server configuration to your Agent editor:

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

Replace `PATH_TO_YOUR/LLM-SpriteForge` with your local project path.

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

Restart your Agent editor after changing the MCP configuration.

### 3. Ask the Agent to draw something

Use a normal natural-language request:

```text
Please draw me a 64x64 pixel-art red potion icon.
```

Or:

```text
Please draw me a 2D pixel-art magic anvil with a hammer on top.
```

You should not need to ask for YAML, recipes, manifests, or CLI commands. The Agent should handle that.

### 4. Get the generated files

The Agent should return the generated PNG to you. By default, rendered files are written under:

```text
examples/generated/assets/
```

For example:

```text
examples/generated/assets/items/magic_anvil_hammer.png
examples/generated/assets/items/magic_anvil_hammer.json
```

The `.png` is the image asset. The `.json` is the asset manifest.

### 5. For uploaded screenshots

You can also ask the Agent to plan reusable assets from an uploaded game screenshot:

```text
Please turn this game screenshot into reusable UI buttons, health bars, icons, and a preview bundle.
```

The Agent must inspect the image and decide what to extract. SpriteForge only validates, renders, checks PNG files, and packages the final bundle.

### 6. If you are not using an Agent editor

You can still test the renderer manually:

```bash
spriteforge render examples/recipes/magic_anvil_hammer.yaml
```

## Use With An Agent Editor

Connect SpriteForge as an MCP server:

```json
{
  "mcpServers": {
    "spriteforge": {
      "command": "python",
      "args": ["-m", "solollm_spriteforge.mcp.server"],
      "cwd": "F:\\Desktop\\SoloLLM SpriteForge"
    }
  }
}
```

Available MCP tools:

- `validate_recipe`
- `render_asset`
- `create_recipe_template`
- `validate_extraction_plan`
- `render_extraction_plan`
- `package_asset_bundle`

Suggested Agent instruction:

```text
When the user asks for a game asset, create a SpriteForge recipe behind the scenes,
validate it, render it, and return the PNG. Do not ask the user to write recipes.
For uploaded images, inspect the image yourself, write an extraction plan, then use
SpriteForge only for validation, recipe rendering, PNG checks, and bundle packaging.
```

## Common Workflows

### 1. Natural language to PNG

User prompt:

```text
Please draw me a 64x64 pixel-art red potion icon.
```

Agent action:

```text
create recipe -> validate_recipe -> render_asset -> return PNG
```

Manual equivalent:

```bash
spriteforge validate examples/recipes/red_potion.yaml
spriteforge render examples/recipes/red_potion.yaml
```

### 2. Batch render recipes

```bash
spriteforge batch examples/recipes/
```

### 3. Uploaded image to asset bundle

User prompt:

```text
Please turn this game screenshot into reusable UI buttons, bars, icons, and a preview bundle.
```

Agent action:

```text
inspect image -> write extraction_plan.json -> render-plan -> package-bundle
```

Manual equivalent:

```bash
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

## Python API

```python
from solollm_spriteforge import render_recipe
from solollm_spriteforge.plans import render_plan, validate_extraction_plan
from solollm_spriteforge.bundles import package_bundle

asset = render_recipe("examples/recipes/magic_anvil_hammer.yaml")
print(asset.output_path)

plan = validate_extraction_plan("examples/extraction_plans/mock_scene.plan.json")
run = render_plan("examples/extraction_plans/mock_scene.plan.json")
bundle = package_bundle("examples/agent_outputs/mock_scene/")
```

## Supported Asset Families

- `item_icon`: potion, coin, gem, key, scroll, sword, shield, pickup icon, magic anvil + hammer
- `tile`: grass, dirt, stone, water, lava, wood, snow, sand, wall, floor
- `ui`: button, panel, frame, slot, health bar, mana bar, progress bar
- `fx`: fire, explosion, magic circle, sparkle, slash, impact ring
- lightweight `character` and `texture` renderers

## Project Layout

```text
src/solollm_spriteforge/   Python package
examples/recipes/          Example asset recipes
examples/extraction_plans/ Example Agent extraction plans
docs/                      Documentation
skills/procedural-game-art ChatGPT/Codex skill draft
tests/                     Pytest suite
```

## Development

```bash
pip install -e .[dev,mcp]
pytest
python -m ruff check src tests
```

## License

MIT. See [LICENSE](LICENSE).

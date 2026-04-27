# SoloLLM SpriteForge

[中文说明](README_zh.md)

> **AI-generated project notice**
>
> This project was generated entirely by AI, including the initial codebase, examples, tests, documentation, and this README. Please review, test, and adapt it before using it in production.

SoloLLM SpriteForge is a tiny local toolchain for the simplest LLM art workflow:

```text
User says "draw me a ..." -> Agent writes a recipe -> SpriteForge renders PNG + manifest.
```

The user should not need to know what a recipe is. In the intended workflow, the Agent hides that part: it turns the user's natural-language request into a structured recipe, calls SpriteForge, then returns the generated PNG. SpriteForge does the boring deterministic work: validate paths and schemas, render recipe-based PNGs, check Agent-provided PNGs, write manifests, and build preview sheets.

It is **not** an automatic image segmentation or image understanding library. SpriteForge does not look at an uploaded image and figure out what to cut out. That is the LLM/Agent's job.

## Example Outputs

These PNGs are rendered from the example recipes in this repository.

| Item icon | Potion | Tile | UI | FX spritesheet |
|---|---|---|---|---|
| <img src="docs/assets/readme/magic_anvil_hammer.png" width="128" alt="Magic anvil and hammer"> | <img src="docs/assets/readme/red_potion.png" width="96" alt="Red potion"> | <img src="docs/assets/readme/grass_tile.png" width="96" alt="Grass tile"> | <img src="docs/assets/readme/fantasy_button.png" width="160" alt="Fantasy button"> | <img src="docs/assets/readme/fire_fx.png" width="240" alt="Fire FX spritesheet"> |

## Quickest Use

In an Agent editor with SpriteForge connected, the user-facing workflow should be this simple:

```text
Please draw me a 2D pixel-art magic anvil with a hammer on top.
```

The Agent should then:

```text
1. Write a SpriteForge recipe.
2. Validate it.
3. Render it with SpriteForge.
4. Return the PNG and manifest.
```

If you are using the project manually without an Agent integration, run the same final render step yourself:

```bash
pip install -e .[dev,mcp]
spriteforge render examples/recipes/magic_anvil_hammer.yaml
```

## What It Is For

- Let users request game art in natural language.
- Let an LLM/Agent turn those requests into editable YAML/JSON recipes behind the scenes.
- Render those recipes into reproducible 2D PNG game assets.
- Let an Agent inspect uploaded screenshots or references and write extraction plans.
- Package recipe-rendered assets and Agent-provided PNGs into game-ready bundles.
- Produce manifests and preview sheets for review or game-engine import.

## What It Does Not Do

- It does not understand images by itself.
- It does not segment screenshots automatically.
- It does not remove text, backgrounds, shadows, or baked lighting.
- It does not call cloud image models or LLM APIs.
- It does not replace an art director or visual Agent.

## Install

```bash
pip install -e .[dev,mcp]
```

If `spriteforge` is not on your PATH on Windows, use the full script path or add your Python `Scripts` directory to PATH.

## Usage 1: Agent Natural Language -> PNG

This is the main intended use. The user says:

```text
Please draw me a 64x64 pixel-art red potion icon.
```

The Agent uses SpriteForge internally. If you need to run the generated recipe by hand, use:

```bash
spriteforge validate examples/recipes/magic_anvil_hammer.yaml
spriteforge render examples/recipes/magic_anvil_hammer.yaml
```

Render all example recipes:

```bash
spriteforge batch examples/recipes/
```

For uploaded images, the user can say:

```text
Please turn this game screenshot into reusable UI buttons, bars, icons, and a preview bundle.
```

The Agent visually inspects the image and writes an extraction plan. SpriteForge then handles the deterministic part:

```bash
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

## Usage 2: Python API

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

## Usage 3: MCP for Agent Editors

SpriteForge includes an optional MCP server so Agent editors can call it as a tool provider.

Example MCP configuration:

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

Exposed MCP tools:

- `validate_recipe`
- `render_asset`
- `create_recipe_template`
- `validate_extraction_plan`
- `render_extraction_plan`
- `package_asset_bundle`

Recommended Agent rule:

```text
Use SpriteForge for deterministic local PNG game asset workflows.
For normal users, accept natural-language requests like "draw me a ...".
Behind the scenes, create an asset recipe, validate it, then render it.
For uploaded images, perform visual reasoning yourself, write an extraction plan,
validate it, render recipe-based assets, check Agent-provided PNGs, and package the bundle.
Do not ask SpriteForge to segment images, OCR text, remove backgrounds, or analyze pixels.
```

## Usage 4: ChatGPT/Codex Skill Draft

The draft skill lives in:

```text
skills/procedural-game-art/
```

Use it as a workflow guide for Agents that need to generate recipes, validate plans, render assets, and package bundles.

## Recipe Example

```yaml
asset:
  type: item_icon
  name: magic_anvil_hammer
  size: 512
  style: pixel_fantasy
  transparent: true
  seed: 7401
palette:
  outline: "#101018"
  metal: "#7f8a96"
  magic: "#63dcff"
  rune: "#9b7cff"
layers:
  - kind: anvil_hammer
  - kind: magic_runes
  - kind: hammer
export:
  path: examples/generated/assets/items/magic_anvil_hammer.png
  scale: 1
  manifest: true
```

## Supported Asset Families

- `item_icon`: potion, coin, gem, key, scroll, sword, shield, pickup icon, magic anvil + hammer
- `tile`: grass, dirt, stone, water, lava, wood, snow, sand, wall, floor
- `ui`: button, panel, frame, slot, health bar, mana bar, progress bar
- `fx`: fire, explosion, magic circle, sparkle, slash, impact ring
- lightweight `character` and `texture` renderers

## Acceptance Commands

```bash
pip install -e .[dev,mcp]
pytest
spriteforge --help
spriteforge batch examples/recipes/
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

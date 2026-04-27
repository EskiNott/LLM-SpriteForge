# SoloLLM SpriteForge

[中文说明](README_zh.md)

> **AI-generated project notice**
>
> This project was generated entirely by AI, including the initial codebase, examples, tests, documentation, and this README. Please review, test, and adapt it before using it in production.

SoloLLM SpriteForge is a lightweight, local-first PNG game asset toolkit for indie developers and AI Agents.

It is **recipe-first** and **Agent-guided**: an Agent describes assets with structured recipes or extraction plans, and the local Python toolchain validates, renders, checks, previews, and packages the results.

It is **not** an automatic image segmentation or image understanding library. Uploaded-image reasoning, element selection, text removal decisions, background cleanup decisions, and asset decomposition plans belong to the Agent. SpriteForge only handles deterministic engineering work.

## What It Is For

- Generate reproducible 2D PNG game assets from editable recipes.
- Render item icons, tiles, UI elements, effects, simple characters, and textures.
- Let an Agent turn user requests into structured asset recipes.
- Let an Agent inspect uploaded screenshots or reference images and write extraction plans.
- Package recipe-rendered assets and Agent-provided PNGs into game-ready bundles.
- Produce manifests and preview contact sheets that can be reviewed or imported into a game workflow.

## What It Does Not Do

- It does not understand images by itself.
- It does not segment screenshots automatically.
- It does not remove text, backgrounds, shadows, or baked lighting.
- It does not call cloud image models or LLM APIs.
- It does not replace an art director or visual Agent.

## Installation

```bash
pip install -e .[dev,mcp]
```

If `spriteforge` is not on your PATH on Windows, use the full script path or add your Python `Scripts` directory to PATH.

## Usage 1: CLI

Validate and render one recipe:

```bash
spriteforge validate examples/recipes/magic_anvil_hammer.yaml
spriteforge render examples/recipes/magic_anvil_hammer.yaml
```

Render all example recipes:

```bash
spriteforge batch examples/recipes/
```

Validate and run an Agent extraction plan:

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
For text requests, create an asset recipe, validate it, then render it.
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


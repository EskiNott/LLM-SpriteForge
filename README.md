# SoloLLM SpriteForge

SoloLLM SpriteForge is a lightweight recipe-first and agent-guided PNG game asset toolkit for indie developers.

It does not automatically segment or understand uploaded images. Instead, a capable Agent performs visual reasoning and writes extraction plans. The local Python toolchain validates those plans, renders recipe-based assets, checks agent-provided PNG files, and packages everything into game-ready bundles.

## Install

```bash
pip install -e .[dev,mcp]
```

## Quick Start

```bash
spriteforge --help
spriteforge validate examples/recipes/red_potion.yaml
spriteforge render examples/recipes/red_potion.yaml
spriteforge batch examples/recipes/
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

## Recipe Example

```yaml
asset:
  type: item_icon
  name: red_potion
  size: 64
  style: pixel_fantasy
  transparent: true
  seed: 1234
palette:
  outline: "#101018"
  glass: "#9ee8ff"
  liquid: "#d84cff"
  highlight: "#ffffff"
layers:
  - kind: bottle
    shape: round
  - kind: liquid
    fill_ratio: 0.65
  - kind: highlights
export:
  path: examples/generated/assets/items/red_potion.png
  scale: 1
  manifest: true
```

## Extraction Plans

Extraction plans are written by an Agent after it has inspected a user image. SpriteForge only validates the plan, renders recipe assets, checks provided PNG files, and writes reports.

```bash
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

Agent-provided assets are PNG files that the Agent or user has already produced. The toolkit checks that they exist and can be opened by Pillow; it does not repair, segment, OCR, inpaint, or remove backgrounds.

## Supported Assets

- `item_icon`: potion, coin, gem, key, scroll, sword, shield, pickup icon, magic anvil + hammer
- `tile`: grass, dirt, stone, water, lava, wood, snow, sand, wall, floor
- `ui`: button, panel, frame, slot, health bar, mana bar, progress bar
- `fx`: fire, explosion, magic circle, sparkle, slash, impact ring
- lightweight `character` and `texture` recipes are accepted for future extension

## MCP

The optional MCP server exposes deterministic tooling only:

- `validate_recipe`
- `render_asset`
- `create_recipe_template`
- `validate_extraction_plan`
- `render_extraction_plan`
- `package_asset_bundle`

It intentionally does not expose image analysis, segmentation, OCR, background removal, or text removal.

## ChatGPT Skill

The draft skill lives in `skills/procedural-game-art/`. It describes the Agent-side workflow for creating recipes, writing extraction plans, calling the local renderer, and packaging bundles.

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

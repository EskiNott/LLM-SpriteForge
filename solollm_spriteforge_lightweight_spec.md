# SoloLLM SpriteForge 轻量版项目规格文档

> **面向单个 LLM / Agent 的轻量级、Recipe-first、Agent-guided 独立游戏 PNG 素材工具链。**
>
> SoloLLM SpriteForge 让 Agent 用结构化 recipe 和 extraction plan 描述游戏美术素材，再由本地 Python 工具链完成校验、确定性渲染、manifest 生成、preview sheet 和 bundle 打包。
>
> **重要定位：本项目不是自动图片拆分库。上传图片的视觉理解、元素识别、拆分判断、文字移除、光照净化、素材泛化和状态变体设计，都由具备视觉能力的 Agent 完成。本项目只规定输入输出规范，并处理确定性、轻量、可测试的工程部分。**

---

## 0. 给 Coding Agent 的任务说明

请根据本文档实现一个轻量开源项目：**SoloLLM SpriteForge**。

### 0.1 项目边界

Python 工具链负责：

1. 读取和校验 asset recipe。
2. 根据 recipe 渲染 PNG。
3. 生成单个 asset manifest。
4. 读取和校验 Agent 输出的 extraction plan。
5. 根据 extraction plan 渲染 recipe-based assets。
6. 接收并校验 agent-provided assets 是否存在、是否是可读 PNG。
7. 生成 extraction report。
8. 生成 asset bundle manifest。
9. 生成 preview contact sheet。
10. 提供 CLI、轻量 MCP 工具和 ChatGPT Skill 草案。

Agent 负责：

1. 根据文字需求生成 recipe。
2. 根据上传图片进行视觉理解。
3. 判断应该拆出哪些元素。
4. 判断哪些资产需要去文字、去背景、去 baked lighting、泛化或重绘。
5. 决定哪些资产用 recipe 重新生成，哪些资产作为 agent-provided PNG 提供。
6. 输出 extraction plan。

Python 工具链不负责：

1. 自动识别图片内容。
2. 自动语义分割。
3. 自动 OCR。
4. 自动抠图。
5. 自动修图或 inpainting。
6. 自动去除文字。
7. 自动去除光照。
8. 调用云端图像模型或 LLM API。

### 0.2 完整项目必须完成

```text
1. 可安装 Python 包
2. 可运行 CLI
3. recipe validation
4. path safety validation
5. item_icon renderer
6. tile renderer
7. ui renderer
8. fx renderer
9. spritesheet exporter
10. manifest exporter
11. extraction plan validation
12. render-plan 工作流
13. package-bundle 工作流
14. preview sheet 生成
15. 至少 10 个 example recipes
16. 至少 3 个 example extraction plans
17. pytest 测试
18. MCP server 初版
19. ChatGPT Skill 目录草案
20. README 和 docs
```

### 0.3 完整项目不做

```text
1. 多 Agent 调度系统
2. Stable Diffusion / Midjourney / DALL·E 接入
3. 云服务依赖
4. OpenCV / PyTorch / scikit-image 等重型 CV 依赖
5. 自动语义分割
6. 自动背景移除
7. 自动 OCR / 自动文字移除
8. 自动 baked lighting 移除
9. 完整 Godot / Unity 插件
10. 复杂骨骼动画系统
```

### 0.4 完整验收命令

```bash
pip install -e .[dev,mcp]
pytest
spriteforge --help
spriteforge batch examples/recipes/
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

以上命令成功，并生成 PNG、manifest、bundle manifest 和 preview sheet，则项目通过。

---

## 1. 项目名称

正式名称：**SoloLLM SpriteForge**

副标题：**A Lightweight Recipe-first and Agent-guided PNG Game Asset Toolkit for Indie Developers**

中文定位：**面向单个 LLM / Agent 的轻量级游戏 PNG 素材生成与打包工具链**

CLI 命令：

```bash
spriteforge
solollm-spriteforge
```

---

## 2. 一句话介绍

SoloLLM SpriteForge 让 Agent 用结构化 recipe 和 extraction plan 描述游戏美术资产，再由本地轻量 Python 工具链稳定生成 PNG、spritesheet、manifest、preview sheet 和可接入游戏项目的 asset bundle。

---

## 3. 项目核心定位

SoloLLM SpriteForge 不是普通 AI 绘图工具，也不是自动图片拆分工具，而是一个适合单个 LLM / Agent 使用的轻量工程化工具链。

它有两个入口：

```text
1. Text-to-Recipe-to-Asset
   用户描述素材，Agent 生成 recipe，本地 renderer 输出 PNG。

2. Image-to-Agent-Plan-to-Bundle
   用户上传图片，Agent 负责看图、拆分规划和资产处理，本地工具链只校验 plan、渲染 recipe assets、收集 agent assets、生成 bundle。
```

核心差异：

```text
普通 AI 绘图：输出一次性图片，难以复现和修改。

自动 CV 拆图工具：试图用程序自动识别和分割图片，依赖复杂模型。

SoloLLM SpriteForge：
- Agent 负责理解和决策。
- Python 负责规范、校验、渲染、打包。
- 资产以 recipe、PNG、manifest 和 plan 的形式进入游戏工作流。
```

---

## 4. 核心目标

1. 让 Agent 能用自然语言生成结构化 asset recipe。
2. 让本地 renderer 根据 recipe 稳定输出 PNG。
3. 让素材生成过程可复现、可审计、可修改、可进 Git。
4. 支持常见独立游戏素材：item icon、tile、UI、FX、简单角色、简单纹理。
5. 支持 Agent 对上传图片输出 extraction plan。
6. 支持 recipe-rendered assets 和 agent-provided assets 混合打包。
7. 输出 manifest、extraction report、asset bundle manifest 和 preview sheet。
8. 默认本地运行，不依赖云服务。
9. 保持项目轻量，不引入重型 CV / ML 依赖。

---

## 5. 非目标

1. 不实现自动图片理解。
2. 不实现自动抠图。
3. 不实现自动 OCR。
4. 不实现自动去文字。
5. 不实现自动去 baked lighting。
6. 不做完整游戏编辑器。
7. 不做多 Agent 框架。
8. 不接入大型图像生成模型。
9. 不承诺能从任意真实截图自动拆出干净素材。

---

## 6. 目标用户

1. 独立游戏开发者。
2. Game jam 开发者。
3. 使用 LLM 辅助制作游戏素材的个人开发者。
4. Godot / Unity / Pygame / Love2D / RPG Maker / Tiled 用户。
5. 想把 Agent 生成的素材规范化、可复现、可打包的人。

典型场景：

```text
用户：生成一套 16x16 森林地牢 tiles。
Agent：写出多个 tile recipes。
SpriteForge：渲染 PNG、manifest 和 preview sheet。
```

```text
用户：我上传了一张游戏 UI 截图，帮我拆成按钮、血条、背景和图标。
Agent：看图后输出 extraction_plan.json，并提供必要的处理后 PNG 或 recipe。
SpriteForge：校验 plan，渲染 recipe assets，收集 agent assets，生成 bundle。
```

---

## 7. 核心理念

### 7.1 Recipe First

Agent 优先输出可编辑 recipe，而不是只输出一次性图片。

示例：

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
    outline_width: 2
  - kind: liquid
    fill_ratio: 0.65
  - kind: highlights
    intensity: 0.8

export:
  path: assets/items/red_potion.png
  scale: 1
  manifest: true
```

### 7.2 Deterministic Where Possible

同一个 recipe、同一个 seed、同一个 renderer 版本，应生成相同 PNG。

要求：

1. renderer 使用 recipe seed 初始化随机数。
2. manifest 输出稳定字段顺序。
3. PNG 不写入时间戳类 metadata。
4. preview sheet 不参与严格 hash 测试。

### 7.3 Agent-guided Decomposition

上传图片由 Agent 负责理解。

Agent 输出：

1. extraction plan。
2. recipe-based assets 的 recipe。
3. agent-provided assets 的 PNG。
4. 每个资产的用途、状态、类别和清理要求说明。

Python 工具链只处理这些结构化结果。

---

## 8. 总体架构

```text
User / Agent
    |
    | text request / uploaded image / processed PNG
    v
Agent Reasoning
    |
    | asset recipe / extraction plan / agent-provided PNG
    v
SpriteForge Core
    |
    | validate recipe
    | validate plan
    | render recipe assets
    | check agent assets
    v
Exporters
    |
    | PNG
    | spritesheet
    | asset manifest
    | extraction report
    | bundle manifest
    | preview sheet
```

---

## 9. 技术栈

必选：

```text
Python 3.11+
Pillow
PyYAML
Pydantic
Typer
rich
pytest
```

可选：

```text
mcp
ruff
mypy
```

不建议引入：

```text
OpenCV
scikit-image
PyTorch
TensorFlow
OCR libraries
background removal libraries
segmentation libraries
```

---

## 10. 仓库结构

```text
solollm-spriteforge/
  README.md
  LICENSE
  pyproject.toml
  .gitignore

  src/
    solollm_spriteforge/
      __init__.py
      version.py

      cli/
        main.py

      core/
        errors.py
        colors.py
        random.py
        canvas.py
        paths.py
        limits.py

      recipes/
        models.py
        loader.py
        validator.py
        templates.py

      renderers/
        registry.py
        base.py
        item_icon.py
        tile.py
        ui.py
        fx.py

      exporters/
        png.py
        spritesheet.py
        manifest.py
        preview_sheet.py

      plans/
        models.py
        loader.py
        validator.py
        runner.py

      bundles/
        asset_checker.py
        manifest.py
        package.py
        preview.py
        reports.py

      mcp/
        server.py
        tools.py

  schemas/
    asset_recipe.schema.json
    extraction_plan.schema.json
    asset_manifest.schema.json
    asset_bundle_manifest.schema.json

  examples/
    recipes/
      red_potion.yaml
      gold_coin.yaml
      emerald_gem.yaml
      iron_key.yaml
      grass_tile.yaml
      stone_tile.yaml
      water_tile.yaml
      fire_fx.yaml
      fantasy_button.yaml
      hp_bar.yaml
    extraction_plans/
      mock_scene.plan.json
      mock_ui.plan.json
      mock_enemy.plan.json
    agent_outputs/
      mock_scene/
      mock_ui/
      mock_enemy/

  skills/
    procedural-game-art/
      SKILL.md
      agents/
        openai.yaml
      scripts/
        render_asset.py
        validate_recipe.py
        batch_render.py
        validate_extraction_plan.py
        render_plan.py
        package_bundle.py
      references/
        recipe_format.md
        extraction_plan_format.md
        supported_assets.md
        troubleshooting.md

  docs/
    architecture.md
    recipe-format.md
    extraction-plan-format.md
    cli.md
    mcp.md
    skill.md
    acceptance.md

  tests/
    test_recipe_validation.py
    test_path_safety.py
    test_render_item_icon.py
    test_render_tile.py
    test_render_ui.py
    test_render_fx.py
    test_spritesheet.py
    test_manifest.py
    test_extraction_plan_validation.py
    test_bundle_manifest.py
    test_preview_sheet.py
    test_cli.py
```

---

## 11. Asset Recipe 格式

### 11.1 顶层字段

```yaml
asset:
  type: item_icon | tile | ui | fx | character | texture
  name: string
  size: integer | [width, height]
  style: string
  transparent: boolean
  seed: integer

source:
  inferred_from: text | uploaded_image | existing_recipe | agent_plan
  source_plan: optional string
  source_element_id: optional string

palette:
  key: color

layers:
  - kind: string
    ...

animation:
  frames: integer
  fps: integer
  loop: boolean

export:
  path: string
  scale: integer
  format: png
  manifest: boolean
```

### 11.2 Recipe 规则

1. 必须能用 YAML 或 JSON 表达。
2. 必须能被 Pydantic 校验。
3. `asset.type` 必须是受支持类型。
4. `asset.name` 必须是安全文件名风格。
5. `asset.size` 必须在合理范围内。
6. `asset.seed` 用于确定性输出。
7. `export.path` 必须是项目内相对路径。
8. 不允许 recipe 包含 Python 代码或 shell 命令。

---

## 12. 支持的素材类型

### 12.1 item_icon

支持：

```text
coin
gem
potion
key
scroll
sword_icon
shield_icon
skill_icon
pickup_icon
```

要求：

1. 透明背景。
2. 主体居中。
3. 有清晰轮廓。
4. 适合游戏 UI 使用。

### 12.2 tile

支持：

```text
grass
dirt
stone
water
lava
wood
snow
sand
wall
floor
```

要求：

1. 支持 16x16、32x32、64x64。
2. 默认非透明。
3. 同 seed 输出稳定。

### 12.3 ui

支持：

```text
button
panel
frame
slot
health_bar
mana_bar
progress_bar
```

规则：

1. 默认不带文字。
2. button 支持 idle、hover、pressed、disabled。
3. bar 支持 frame、empty、fill。

### 12.4 fx

支持：

```text
fire
explosion
magic_circle
sparkle
slash
impact_ring
```

要求：

1. 支持单帧 PNG。
2. 支持 horizontal spritesheet。
3. manifest 记录帧信息。

### 12.5 character / texture

完整项目只需要简单支持：

```text
character: tiny_hero, simple_enemy
texture: noise, stone_noise, wood, magic_energy
```

---

## 13. Extraction Plan 格式

Agent 对上传图片的处理结果必须写成 `extraction_plan.json`。

### 13.1 示例

```json
{
  "version": "0.1",
  "image_type": "mixed_scene",
  "source_images": [
    {
      "id": "source_001",
      "path": "uploads/mock_scene.png",
      "role": "reference"
    }
  ],
  "notes": [
    "Visual analysis and decomposition decisions were made by the Agent."
  ],
  "elements": [
    {
      "id": "bg_001",
      "category": "background",
      "name": "scene_bg_clean",
      "source_reference": {
        "image_id": "source_001",
        "bbox": [0, 0, 1280, 720],
        "bbox_is_advisory": true
      },
      "requirements": [
        "remove_ui",
        "remove_characters",
        "remove_props",
        "neutral_lighting"
      ],
      "outputs": [
        {
          "kind": "agent_provided_asset",
          "path": "assets/extracted/backgrounds/scene_bg_clean.png",
          "format": "png",
          "transparent": false,
          "required": true
        }
      ]
    },
    {
      "id": "button_001",
      "category": "ui_button",
      "name": "fantasy_button",
      "requirements": [
        "remove_text",
        "generate_pressed_state"
      ],
      "outputs": [
        {
          "kind": "recipe_rendered_asset",
          "recipe": "recipes/extracted/fantasy_button_idle.yaml",
          "path": "assets/extracted/ui/buttons/fantasy_button_idle.png",
          "state": "idle",
          "required": true
        },
        {
          "kind": "recipe_rendered_asset",
          "recipe": "recipes/extracted/fantasy_button_pressed.yaml",
          "path": "assets/extracted/ui/buttons/fantasy_button_pressed.png",
          "state": "pressed",
          "required": true
        }
      ]
    }
  ],
  "bundle_outputs": {
    "extraction_report": "manifests/extraction_report.json",
    "asset_bundle_manifest": "manifests/asset_bundle_manifest.json",
    "preview_sheet": "previews/extracted_contact_sheet.png"
  }
}
```

### 13.2 Element category

```text
background
tile
tileset_candidate
enemy
character
prop
pickup
ui_button
ui_panel
ui_bar
ui_icon
fx
decoration
texture
unknown
```

### 13.3 Output kind

```text
recipe_rendered_asset
agent_provided_asset
external_reference
```

含义：

```text
recipe_rendered_asset:
  本地 renderer 根据 recipe 生成。

agent_provided_asset:
  Agent 或用户已经提供处理后的 PNG，本地只检查和打包。

external_reference:
  只记录参考，不复制、不渲染。
```

### 13.4 requirements 字段

`requirements` 是 Agent 对资产的处理说明，供 report 和人工检查使用。

推荐值：

```text
remove_text
remove_background
remove_ui
remove_characters
remove_props
remove_shadow
neutral_lighting
transparent_background
center_subject
make_loopable
generate_icon_version
generate_hover_state
generate_pressed_state
generate_disabled_state
generate_lit_unlit_states
generate_bar_layers
```

Python 工具链不执行这些图像处理要求，只记录和校验对应 outputs 是否存在。

---

## 14. Agent 图片拆分输出规则

这些规则约束 Agent 的输出，不要求 Python 自动实现。

### 14.1 background

背景输出应：

1. 不包含 UI。
2. 不包含角色或敌人。
3. 不包含可单独复用的道具。
4. 尽量中性光照。
5. 必要时提供 loopable 版本。

推荐路径：

```text
assets/extracted/backgrounds/scene_bg_clean.png
assets/extracted/backgrounds/scene_bg_loopable.png
```

### 14.2 enemy / character

输出应：

1. 透明背景。
2. 无场景残留。
3. 尽量无接触阴影。
4. 可选 icon / damaged / outline 版本。

推荐路径：

```text
assets/extracted/enemies/bat_enemy.png
assets/extracted/enemies/bat_enemy_icon.png
```

### 14.3 ui_button

按钮必须：

1. 不带文字。
2. 至少有 idle 和 pressed。
3. 推荐有 hover 和 disabled。

推荐路径：

```text
assets/extracted/ui/buttons/button_idle.png
assets/extracted/ui/buttons/button_hover.png
assets/extracted/ui/buttons/button_pressed.png
assets/extracted/ui/buttons/button_disabled.png
```

### 14.4 ui_bar

血条 / 蓝条 / 进度条必须拆成：

```text
assets/extracted/ui/bars/hp_bar_frame.png
assets/extracted/ui/bars/hp_bar_empty.png
assets/extracted/ui/bars/hp_bar_fill.png
```

要求：

1. 不带文字或数字。
2. fill 层可被引擎裁切或缩放。
3. 不能只输出完整血条。

### 14.5 prop with states

火把、门、宝箱、开关等可切换物体应提供状态版本。

示例：

```text
assets/extracted/props/torch_lit.png
assets/extracted/props/torch_unlit.png
assets/extracted/props/chest_closed.png
assets/extracted/props/chest_open.png
```

### 14.6 fx

特效可输出单帧或 spritesheet：

```text
assets/extracted/fx/fire_single.png
assets/extracted/fx/fire_loop.png
assets/extracted/fx/fire_loop.json
```

---

## 15. 输出目录规范

```text
assets/
  items/
  tiles/
  ui/
  fx/
  characters/
  textures/
  extracted/

recipes/
  generated/
  extracted/

plans/

manifests/

previews/
```

---

## 16. Manifest 规范

### 16.1 Asset manifest

```json
{
  "schema_version": "0.1",
  "name": "fire_loop",
  "type": "fx",
  "image": "assets/fx/fire_loop.png",
  "width": 512,
  "height": 64,
  "frame_width": 64,
  "frame_height": 64,
  "frames": 8,
  "fps": 12,
  "loop": true,
  "seed": 5001,
  "recipe": "recipes/generated/fire_loop.yaml"
}
```

### 16.2 Extraction report

```json
{
  "schema_version": "0.1",
  "source_plan": "plans/extraction_plan.json",
  "image_type": "mixed_scene",
  "elements": [
    {
      "id": "bg_001",
      "category": "background",
      "name": "scene_bg_clean",
      "outputs": [
        "assets/extracted/backgrounds/scene_bg_clean.png"
      ],
      "requirements": [
        "remove_ui",
        "remove_characters",
        "neutral_lighting"
      ]
    }
  ],
  "warnings": []
}
```

### 16.3 Asset bundle manifest

```json
{
  "schema_version": "0.1",
  "bundle_name": "mock_scene_assets",
  "source_plan": "plans/extraction_plan.json",
  "assets": [
    {
      "id": "bg_001_main",
      "element_id": "bg_001",
      "name": "scene_bg_clean",
      "category": "background",
      "kind": "agent_provided_asset",
      "path": "assets/extracted/backgrounds/scene_bg_clean.png",
      "format": "png",
      "width": 1280,
      "height": 720,
      "transparent": false,
      "required": true
    }
  ],
  "previews": [
    "previews/extracted_contact_sheet.png"
  ],
  "warnings": []
}
```

---

## 17. Python API

### 17.1 渲染 recipe

```python
from solollm_spriteforge import render_recipe

result = render_recipe("examples/recipes/red_potion.yaml")
print(result.output_path)
print(result.manifest_path)
```

### 17.2 处理 extraction plan

```python
from solollm_spriteforge.plans import validate_extraction_plan
from solollm_spriteforge.bundles import render_plan, package_bundle

plan = validate_extraction_plan("examples/extraction_plans/mock_scene.plan.json")

result = render_plan(
    plan_path="examples/extraction_plans/mock_scene.plan.json",
    project_root="."
)

bundle = package_bundle(
    bundle_root="examples/agent_outputs/mock_scene"
)
```

---

## 18. CLI

### 18.1 Recipe commands

```bash
spriteforge validate examples/recipes/red_potion.yaml
spriteforge render examples/recipes/red_potion.yaml
spriteforge batch examples/recipes/
spriteforge preview examples/recipes/red_potion.yaml
spriteforge init-recipe item_icon red_potion
```

### 18.2 Plan / bundle commands

```bash
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
spriteforge preview-bundle manifests/asset_bundle_manifest.json
```

### 18.3 CLI 行为

`validate`：校验 recipe。

`render`：校验并渲染单个 recipe。

`batch`：批量渲染目录下 recipes。

`init-recipe`：生成模板 recipe。

`validate-extraction-plan`：校验 Agent 输出的 plan，不做图片分析。

`render-plan`：执行 plan 中的 recipe-rendered assets，并检查 agent-provided assets。

`package-bundle`：生成 bundle manifest 和 preview sheet。

`preview-bundle`：根据 bundle manifest 生成 contact sheet。

---

## 19. MCP Server

MCP Server 只暴露轻量、安全、确定的工具。

### 19.1 Tools

```text
validate_recipe
render_asset
create_recipe_template
validate_extraction_plan
render_extraction_plan
package_asset_bundle
```

### 19.2 明确不提供

```text
analyze_image
auto_extract_image
auto_remove_background
auto_remove_text
auto_segment_image
```

### 19.3 MCP 规则

1. MCP 不分析图片像素。
2. 上传图片相关任务必须由调用方 Agent 先输出 extraction plan。
3. MCP 只校验、渲染、检查、打包。
4. 所有输出路径必须在 project root 内。
5. 错误返回结构化 JSON。

---

## 20. ChatGPT Skill

### 20.1 Skill 名称

```text
procedural-game-art
```

### 20.2 Skill 作用

当用户请求生成、修改、批量导出游戏 PNG 素材，或上传图片要求拆分游戏素材时，ChatGPT 使用该 Skill：

1. 文字需求：生成 recipe，调用 renderer。
2. 上传图片：由 ChatGPT / Agent 视觉理解图片，输出 extraction plan。
3. 对 recipe-based assets 调用本地渲染脚本。
4. 对 agent-provided assets 进行校验和打包。
5. 返回 PNG、manifest、preview sheet 或 bundle。

### 20.3 Skill 目录

```text
procedural-game-art/
  SKILL.md
  agents/
    openai.yaml
  scripts/
    render_asset.py
    validate_recipe.py
    batch_render.py
    validate_extraction_plan.py
    render_plan.py
    package_bundle.py
  references/
    recipe_format.md
    extraction_plan_format.md
    supported_assets.md
    troubleshooting.md
```

### 20.4 SKILL.md 草案

```markdown
---
name: procedural-game-art
description: Generate, modify, validate, render, and package procedural PNG game assets for indie game workflows. Use this when the user asks for item icons, tiles, UI elements, bars, spritesheets, effects, or when the user uploads reference images or screenshots and wants the model to plan reusable game assets. Visual understanding and decomposition decisions are made by the Agent; the local toolchain validates plans, renders recipe-based assets, checks agent-provided assets, and packages final bundles.
---

# Procedural Game Art

Use this skill to turn natural-language game art requests or uploaded images into editable asset recipes, extraction plans, rendered PNG assets, manifests, and bundles.

## Text workflow

1. Identify asset type.
2. Create or update recipe.
3. Validate recipe.
4. Render asset.
5. Return PNG and manifest.

## Uploaded image workflow

1. Use Agent visual understanding to inspect the image.
2. Decide extractable elements.
3. Create extraction plan.
4. Decide which assets are recipe-rendered and which are agent-provided.
5. Validate the plan.
6. Render recipe-based assets.
7. Package all assets into a bundle.

## Rules

- Local Python scripts do not perform semantic segmentation, OCR, inpainting, or automatic background removal.
- UI buttons must not include text.
- Bars should be split into frame, empty, and fill.
- Backgrounds should not include UI, enemies, characters, or reusable props.
- Use recipe edits when feasible, because they are reproducible.
```

---

## 21. Renderer 要求

每个 renderer 必须：

1. 接收已校验 recipe。
2. 使用 seed。
3. 输出 RGBA PNG。
4. 输出 manifest。
5. 不写出 project root 外。
6. 抛出清晰错误。

像素风建议：

1. 小尺寸使用整数坐标。
2. 先画 outline，再画主体。
3. 高光和阴影保持风格化。
4. 图标留出安全边距。

---

## 22. Exporter 要求

### 22.1 PNG exporter

输出 RGBA PNG。

### 22.2 Spritesheet exporter

支持：

```text
horizontal
vertical
grid
```

### 22.3 Manifest exporter

输出 asset manifest。

### 22.4 Preview sheet exporter

生成 contact sheet，展示资产缩略图、名称、类别和状态。

### 22.5 Bundle exporter

生成：

```text
manifests/asset_bundle_manifest.json
manifests/extraction_report.json
previews/extracted_contact_sheet.png
```

---

## 23. pyproject.toml

```toml
[project]
name = "solollm-spriteforge"
version = "0.1.0"
description = "A lightweight recipe-first and agent-guided PNG game asset toolkit for indie developers"
readme = "README.md"
requires-python = ">=3.11"
license = {text = "MIT"}
dependencies = [
  "Pillow>=10.0.0",
  "PyYAML>=6.0.0",
  "pydantic>=2.0.0",
  "typer>=0.12.0",
  "rich>=13.0.0"
]

[project.optional-dependencies]
dev = [
  "pytest>=8.0.0",
  "ruff>=0.5.0",
  "mypy>=1.10.0"
]
mcp = [
  "mcp>=1.0.0"
]

[project.scripts]
spriteforge = "solollm_spriteforge.cli.main:app"
solollm-spriteforge = "solollm_spriteforge.cli.main:app"
```

---

## 24. 错误处理

必须定义：

```python
class SpriteForgeError(Exception):
    pass

class RecipeValidationError(SpriteForgeError):
    pass

class ExtractionPlanValidationError(SpriteForgeError):
    pass

class UnsafePathError(SpriteForgeError):
    pass

class UnsupportedAssetTypeError(SpriteForgeError):
    pass

class RenderError(SpriteForgeError):
    pass

class AssetCheckError(SpriteForgeError):
    pass

class BundleError(SpriteForgeError):
    pass
```

错误信息应清晰告诉 Agent 如何修复。

示例：

```text
Extraction plan validation failed: examples/extraction_plans/bad.plan.json
- elements[1].outputs[0].kind must be recipe_rendered_asset, agent_provided_asset, or external_reference
- elements[1].outputs[0].path must be a relative path inside the project
```

---

## 25. 路径与尺寸限制

默认限制：

```yaml
limits:
  max_width: 2048
  max_height: 2048
  max_frames: 128
  max_batch_files: 200
  allowed_output_extensions:
    - .png
    - .json
    - .yaml
    - .yml
```

路径规则：

1. 输出路径必须是项目内相对路径。
2. 禁止 `..` 路径穿越。
3. 默认不覆盖已有文件，除非指定 `--overwrite`。
4. 工具链不修改用户上传的原始图片。

---

## 26. README 必须包含

1. 项目名称。
2. 一句话介绍。
3. 明确说明本项目不是自动图片拆分库。
4. 安装方式。
5. CLI 快速开始。
6. Recipe 示例。
7. Extraction plan 示例。
8. Agent-provided assets 说明。
9. MCP 使用方式。
10. ChatGPT Skill 使用方式。
11. 支持的素材类型。
12. 验收命令。

README 开头建议：

```markdown
# SoloLLM SpriteForge

SoloLLM SpriteForge is a lightweight recipe-first and agent-guided PNG game asset toolkit for indie developers.

It does not automatically segment or understand uploaded images. Instead, a capable Agent performs visual reasoning and writes extraction plans. The local Python toolchain validates those plans, renders recipe-based assets, checks agent-provided PNG files, and packages everything into game-ready bundles.
```

---

## 27. 开发里程碑

### Milestone 0：项目初始化

交付：

1. repo skeleton。
2. pyproject.toml。
3. README 初版。
4. CLI app。
5. 基础测试可运行。

验收：

```bash
pip install -e .[dev]
pytest
spriteforge --help
```

### Milestone 1：Recipe 系统

交付：

1. Pydantic recipe model。
2. YAML / JSON loader。
3. recipe validator。
4. path safety validator。
5. example recipes。

验收：

```bash
spriteforge validate examples/recipes/red_potion.yaml
```

### Milestone 2：基础渲染

交付：

1. item_icon renderer。
2. tile renderer。
3. PNG exporter。
4. asset manifest exporter。
5. CLI render。

验收：

```bash
spriteforge render examples/recipes/red_potion.yaml
spriteforge render examples/recipes/grass_tile.yaml
```

### Milestone 3：UI、FX、spritesheet

交付：

1. UI renderer。
2. FX renderer。
3. spritesheet exporter。
4. animation manifest。

验收：

```bash
spriteforge render examples/recipes/fantasy_button.yaml
spriteforge render examples/recipes/fire_fx.yaml
```

### Milestone 4：Batch 与模板

交付：

1. batch render。
2. init-recipe。
3. preview command。
4. docs/recipe-format.md。

验收：

```bash
spriteforge batch examples/recipes/
spriteforge init-recipe item_icon test_potion
```

### Milestone 5：Extraction plan 与 bundle

交付：

1. extraction plan model。
2. validate-extraction-plan。
3. render-plan。
4. agent-provided asset checker。
5. extraction report。
6. asset bundle manifest。
7. preview sheet。

验收：

```bash
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

### Milestone 6：MCP 和 Skill

交付：

1. MCP server。
2. validate_recipe tool。
3. render_asset tool。
4. validate_extraction_plan tool。
5. render_extraction_plan tool。
6. package_asset_bundle tool。
7. ChatGPT Skill 目录。

---

## 28. 验收标准

### 28.1 安装验收

```bash
pip install -e .[dev,mcp]
```

要求：

```text
[ ] 安装无报错
[ ] spriteforge 命令可用
[ ] Python import solollm_spriteforge 成功
```

### 28.2 CLI 验收

```bash
spriteforge --help
spriteforge validate examples/recipes/red_potion.yaml
spriteforge render examples/recipes/red_potion.yaml
spriteforge batch examples/recipes/
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

要求：

```text
[ ] help 正常显示
[ ] validate 能识别合法 recipe
[ ] render 输出 PNG 和 manifest
[ ] batch 能处理 example recipes
[ ] validate-extraction-plan 能校验 plan
[ ] render-plan 能渲染 recipe assets 并检查 agent assets
[ ] package-bundle 能生成 bundle manifest 和 preview sheet
```

### 28.3 Recipe 验收

```text
[ ] 支持 YAML
[ ] 支持 JSON
[ ] asset.type 受 enum 限制
[ ] asset.size 受范围限制
[ ] export.path 受路径限制
[ ] 非法颜色会被拒绝
[ ] 错误信息可读
```

### 28.4 PNG 输出验收

```text
[ ] 输出文件存在
[ ] 输出文件是 PNG
[ ] 图像 mode 是 RGBA
[ ] 尺寸符合 recipe
[ ] 同 recipe + seed 输出稳定
[ ] manifest 路径与实际文件一致
```

### 28.5 Renderer 验收

item_icon：

```text
[ ] potion / coin / gem / key 至少可渲染
[ ] 透明背景
[ ] 主体居中
```

tile：

```text
[ ] grass / stone / water 至少可渲染
[ ] 支持 16 / 32 / 64
[ ] 默认非透明
```

ui：

```text
[ ] button 可渲染 idle / pressed
[ ] health_bar 可渲染 frame / empty / fill
[ ] 默认不带文字
```

fx：

```text
[ ] fire 至少可渲染
[ ] 支持 spritesheet
[ ] manifest 包含帧信息
```

### 28.6 Extraction plan 验收

```text
[ ] extraction plan 通过 schema validation
[ ] 每个 element 有 id / category / outputs
[ ] 每个 output 有 kind / path
[ ] recipe_rendered_asset 有 recipe
[ ] agent_provided_asset 文件存在时可被检查
[ ] 工具链不做图片分析
[ ] 工具链不做自动抠图
[ ] 工具链不做自动文字移除
```

### 28.7 Bundle 验收

```text
[ ] 生成 extraction_report.json
[ ] 生成 asset_bundle_manifest.json
[ ] 生成 preview sheet
[ ] bundle manifest 记录所有资产
[ ] preview sheet 能展示缩略图和名称
```

### 28.8 测试验收

```bash
pytest
```

测试覆盖：

```text
[ ] recipe validation
[ ] path safety
[ ] item icon rendering
[ ] tile rendering
[ ] UI rendering
[ ] FX spritesheet rendering
[ ] manifest output
[ ] extraction plan validation
[ ] bundle manifest output
[ ] preview sheet generation
[ ] CLI commands
```

---

## 29. 示例 Prompt

### 29.1 生成道具

```text
你是 SoloLLM SpriteForge 的 recipe 生成器。请为一个 64x64 像素风红色药水图标生成 YAML recipe。要求透明背景、深色描边、高光明显、适合 RPG 背包 UI。
```

### 29.2 生成 tiles

```text
请生成 16x16 像素风森林地牢 tile recipes，包括 grass、stone、water。风格低饱和、偏暗、适合俯视角 RPG。
```

### 29.3 上传图片拆分

```text
我上传了一张游戏界面截图。请你作为视觉 Agent 分析图片，把可复用素材规划成 extraction_plan.json。按钮不能带文字，血条必须拆成 frame / empty / fill，背景不能包含 UI 和角色。需要你自己判断哪些素材应该用 recipe 重画，哪些素材应该作为 agent_provided_asset 提供。
```

---

## 30. 最重要的实现原则

```text
1. Recipe first
2. Agent-guided, not CV-heavy
3. Lightweight by default
4. Deterministic where Python renders
5. Local-first
6. Game-ready output contract
7. Python does not perform image understanding
8. Agent owns visual decisions
9. UI text-free by default
10. Bars split into frame / empty / fill
11. Toggle props have state variants when planned by Agent
12. CLI、MCP、Skill reuse the same schema and core functions
```

---

## 31. 完整项目完成定义

完整项目满足以下条件即算完成：

```text
[ ] pip install -e .[dev,mcp] 成功
[ ] pytest 全部通过
[ ] spriteforge --help 可用
[ ] spriteforge validate 可用
[ ] spriteforge render 可用
[ ] spriteforge batch 可用
[ ] spriteforge validate-extraction-plan 可用
[ ] spriteforge render-plan 可用
[ ] spriteforge package-bundle 可用
[ ] 至少 10 个 example recipes
[ ] 至少 3 个 example extraction plans
[ ] 至少生成 item_icon、tile、ui、fx 四类 PNG
[ ] fire_fx 能输出 spritesheet + manifest
[ ] extraction plan 能声明 background、button、bar、prop、enemy 或合理子集
[ ] bundle manifest 能记录 recipe_rendered_asset 和 agent_provided_asset
[ ] preview sheet 能展示 bundle 资产
[ ] 所有输出路径受安全限制
[ ] 同 seed 输出稳定
[ ] MCP server 有核心 tools
[ ] ChatGPT Skill 目录存在
[ ] README 能让新用户 5 分钟跑通示例
```

如果以上清单全部通过，则 SoloLLM SpriteForge 轻量版交付完成。


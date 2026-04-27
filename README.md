# SoloLLM SpriteForge

> **AI-generated project notice / AI 生成声明**
>
> This project was generated entirely by AI, including the initial codebase, examples, tests, documentation, and this README. Please review, test, and adapt it before using it in production.
>
> 本项目完全由 AI 生成，包括初始代码、示例、测试、文档和本 README。用于生产环境前，请自行审查、测试并按需调整。

## English

SoloLLM SpriteForge is a lightweight, local-first PNG game asset toolkit for indie developers and AI Agents.

It is **recipe-first** and **Agent-guided**: an Agent describes assets with structured recipes or extraction plans, and the local Python toolchain validates, renders, checks, previews, and packages the results.

It is **not** an automatic image segmentation or image understanding library. Uploaded-image reasoning, element selection, text removal decisions, background cleanup decisions, and asset decomposition plans belong to the Agent. SpriteForge only handles deterministic engineering work.

### What It Is For

- Generate reproducible 2D PNG game assets from editable recipes.
- Render item icons, tiles, UI elements, effects, simple characters, and textures.
- Let an Agent turn user requests into structured asset recipes.
- Let an Agent inspect uploaded screenshots or reference images and write extraction plans.
- Package recipe-rendered assets and Agent-provided PNGs into game-ready bundles.
- Produce manifests and preview contact sheets that can be reviewed or imported into a game workflow.

### What It Does Not Do

- It does not understand images by itself.
- It does not segment screenshots automatically.
- It does not remove text, backgrounds, shadows, or baked lighting.
- It does not call cloud image models or LLM APIs.
- It does not replace an art director or visual Agent.

### Installation

```bash
pip install -e .[dev,mcp]
```

If `spriteforge` is not on your PATH on Windows, use the full script path or add your Python `Scripts` directory to PATH.

### Usage 1: CLI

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

### Usage 2: Python API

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

### Usage 3: MCP for Agent Editors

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

### Usage 4: ChatGPT/Codex Skill Draft

The draft skill lives in:

```text
skills/procedural-game-art/
```

Use it as a workflow guide for Agents that need to generate recipes, validate plans, render assets, and package bundles.

### Recipe Example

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

### Supported Asset Families

- `item_icon`: potion, coin, gem, key, scroll, sword, shield, pickup icon, magic anvil + hammer
- `tile`: grass, dirt, stone, water, lava, wood, snow, sand, wall, floor
- `ui`: button, panel, frame, slot, health bar, mana bar, progress bar
- `fx`: fire, explosion, magic circle, sparkle, slash, impact ring
- lightweight `character` and `texture` renderers

### Acceptance Commands

```bash
pip install -e .[dev,mcp]
pytest
spriteforge --help
spriteforge batch examples/recipes/
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

---

## 中文

SoloLLM SpriteForge 是一个面向独立游戏开发者和 AI Agent 的轻量级、本地优先 PNG 游戏素材工具链。

它的核心方式是 **Recipe-first** 和 **Agent-guided**：Agent 用结构化 recipe 或 extraction plan 描述素材，本地 Python 工具链负责校验、渲染、检查、预览和打包。

它 **不是** 自动图片拆分库，也 **不是** 自动看图工具。上传图片的视觉理解、元素判断、文字移除决策、背景清理决策、素材拆分规划，都由 Agent 负责。SpriteForge 只处理确定性、轻量、可测试的工程部分。

### 项目用途

- 用可编辑 recipe 生成可复现的 2D PNG 游戏素材。
- 渲染物品图标、tile、UI、特效、简单角色和纹理。
- 让 Agent 把用户的自然语言需求转换成结构化素材 recipe。
- 让 Agent 查看截图或参考图后输出 extraction plan。
- 把 recipe 渲染资产和 Agent 提供的 PNG 一起打包成游戏可用 bundle。
- 生成 manifest 和 preview contact sheet，方便检查或接入游戏项目。

### 本项目不做什么

- 不自动理解图片。
- 不自动拆分截图。
- 不自动移除文字、背景、阴影或 baked lighting。
- 不调用云端图像模型或 LLM API。
- 不替代美术判断或视觉 Agent。

### 安装

```bash
pip install -e .[dev,mcp]
```

如果 Windows 上 `spriteforge` 不在 PATH，可以使用完整脚本路径，或把 Python 的 `Scripts` 目录加入 PATH。

### 用法一：CLI 命令行

校验并渲染单个 recipe：

```bash
spriteforge validate examples/recipes/magic_anvil_hammer.yaml
spriteforge render examples/recipes/magic_anvil_hammer.yaml
```

批量渲染示例 recipes：

```bash
spriteforge batch examples/recipes/
```

校验并执行 Agent 生成的 extraction plan：

```bash
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

### 用法二：Python API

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

### 用法三：接入 Agent 编辑器的 MCP 工具

SpriteForge 提供可选 MCP server，Agent 编辑器可以把它作为本地工具提供者。

示例 MCP 配置：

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

暴露给 Agent 的 MCP 工具：

- `validate_recipe`
- `render_asset`
- `create_recipe_template`
- `validate_extraction_plan`
- `render_extraction_plan`
- `package_asset_bundle`

推荐写进 Agent 系统提示的规则：

```text
使用 SpriteForge 处理确定性的本地 PNG 游戏素材流程。
文字需求：先生成 asset recipe，再校验，然后渲染。
上传图片需求：Agent 自己做视觉理解，写 extraction plan，
再校验 plan、渲染 recipe-based assets、检查 Agent-provided PNG，并打包 bundle。
不要要求 SpriteForge 自动分割图片、OCR、去背景或分析像素语义。
```

### 用法四：ChatGPT/Codex Skill 草案

Skill 草案目录：

```text
skills/procedural-game-art/
```

它可以作为 Agent 工作流说明：什么时候生成 recipe，什么时候写 extraction plan，什么时候调用本地脚本，什么时候打包 bundle。

### Recipe 示例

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

### 支持的素材类型

- `item_icon`：药水、金币、宝石、钥匙、卷轴、剑、盾、拾取物图标、魔法铁砧和锤子
- `tile`：草地、泥土、石头、水、熔岩、木板、雪、沙地、墙、地板
- `ui`：按钮、面板、边框、槽位、血条、蓝条、进度条
- `fx`：火焰、爆炸、魔法阵、闪光、斩击、冲击环
- 轻量 `character` 和 `texture` renderer

### 验收命令

```bash
pip install -e .[dev,mcp]
pytest
spriteforge --help
spriteforge batch examples/recipes/
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```


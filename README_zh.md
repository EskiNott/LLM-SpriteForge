# SoloLLM SpriteForge

[English README](README.md)

> **AI 生成声明**
>
> 本项目完全由 AI 生成，包括初始代码、示例、测试、文档和本 README。用于生产环境前，请自行审查、测试并按需调整。

SoloLLM SpriteForge 是一个给 LLM/Agent 使用的本地轻量工具链，最简单的流程是：

```text
用户说“请帮我画一个……” -> Agent 写 recipe -> SpriteForge 渲染 PNG + manifest。
```

用户不应该需要知道 recipe 是什么。在理想流程里，Agent 会把这部分藏在背后：把用户的自然语言需求转换成结构化 recipe，调用 SpriteForge，然后把生成的 PNG 返回给用户。SpriteForge 负责无聊但稳定的工程部分：校验路径和 schema、渲染 recipe-based PNG、检查 Agent-provided PNG、生成 manifest 和 preview sheet。

它 **不是** 自动图片拆分库，也 **不是** 自动看图工具。SpriteForge 不会自己看上传图片并判断要切什么；这是 LLM/Agent 的工作。

## 成品示例

下面这些 PNG 都是由本仓库里的示例 recipe 渲染出来的。

| 物品图标 | 药水 | Tile | UI | FX spritesheet |
|---|---|---|---|---|
| <img src="docs/assets/readme/magic_anvil_hammer.png" width="128" alt="魔法铁砧和锤子"> | <img src="docs/assets/readme/red_potion.png" width="96" alt="红色药水"> | <img src="docs/assets/readme/grass_tile.png" width="96" alt="草地 tile"> | <img src="docs/assets/readme/fantasy_button.png" width="160" alt="幻想按钮"> | <img src="docs/assets/readme/fire_fx.png" width="240" alt="火焰 FX spritesheet"> |

## 最简单粗暴的用法

在已经接入 SpriteForge 的 Agent 编辑器里，用户侧流程应该简单到只需要说：

```text
请帮我画一个 2D 像素风魔法铁砧，铁砧上放一把锤子。
```

然后 Agent 应该自动：

```text
1. 写 SpriteForge recipe。
2. 校验 recipe。
3. 调用 SpriteForge 渲染。
4. 返回 PNG 和 manifest。
```

如果你没有接入 Agent，只是手动使用项目，可以自己运行最后一步：

```bash
pip install -e .[dev,mcp]
spriteforge render examples/recipes/magic_anvil_hammer.yaml
```

## 项目用途

- 让用户直接用自然语言请求游戏素材。
- 让 LLM/Agent 在幕后把这些请求转换成可编辑 YAML/JSON recipe。
- 把这些 recipe 渲染成可复现的 2D PNG 游戏素材。
- 让 Agent 查看截图或参考图后输出 extraction plan。
- 把 recipe 渲染资产和 Agent 提供的 PNG 一起打包成游戏可用 bundle。
- 生成 manifest 和 preview sheet，方便检查或接入游戏项目。

## 本项目不做什么

- 不自动理解图片。
- 不自动拆分截图。
- 不自动移除文字、背景、阴影或 baked lighting。
- 不调用云端图像模型或 LLM API。
- 不替代美术判断或视觉 Agent。

## 安装

```bash
pip install -e .[dev,mcp]
```

如果 Windows 上 `spriteforge` 不在 PATH，可以使用完整脚本路径，或把 Python 的 `Scripts` 目录加入 PATH。

## 用法一：Agent 自然语言 -> PNG

这是最主要的使用方式。用户只需要说：

```text
请帮我画一个 64x64 像素风红色药水图标。
```

Agent 在内部使用 SpriteForge。如果你需要手动运行 Agent 生成的 recipe，可以用：

```bash
spriteforge validate examples/recipes/magic_anvil_hammer.yaml
spriteforge render examples/recipes/magic_anvil_hammer.yaml
```

批量渲染示例 recipes：

```bash
spriteforge batch examples/recipes/
```

对于上传图片，用户可以说：

```text
请把这张游戏截图整理成可复用的 UI 按钮、血条、图标，并生成预览 bundle。
```

Agent 负责看图和写 extraction plan。SpriteForge 负责确定性的校验、渲染和打包：

```bash
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

## 用法二：Python API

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

## 用法三：接入 Agent 编辑器的 MCP 工具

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
普通用户会说“请帮我画一个……”，Agent 需要在幕后生成 asset recipe、校验并渲染。
上传图片需求：Agent 自己做视觉理解，写 extraction plan，
再校验 plan、渲染 recipe-based assets、检查 Agent-provided PNG，并打包 bundle。
不要要求 SpriteForge 自动分割图片、OCR、去背景或分析像素语义。
```

## 用法四：ChatGPT/Codex Skill 草案

Skill 草案目录：

```text
skills/procedural-game-art/
```

它可以作为 Agent 工作流说明：什么时候生成 recipe，什么时候写 extraction plan，什么时候调用本地脚本，什么时候打包 bundle。

## Recipe 示例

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

## 支持的素材类型

- `item_icon`：药水、金币、宝石、钥匙、卷轴、剑、盾、拾取物图标、魔法铁砧和锤子
- `tile`：草地、泥土、石头、水、熔岩、木板、雪、沙地、墙、地板
- `ui`：按钮、面板、边框、槽位、血条、蓝条、进度条
- `fx`：火焰、爆炸、魔法阵、闪光、斩击、冲击环
- 轻量 `character` 和 `texture` renderer

## 验收命令

```bash
pip install -e .[dev,mcp]
pytest
spriteforge --help
spriteforge batch examples/recipes/
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

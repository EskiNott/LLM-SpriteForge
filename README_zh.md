# LLM SpriteForge

[English README](README.md)

> **AI 生成声明**
>
> 本项目完全由 AI 生成，包括初始代码、示例、测试、文档和 README。用于生产环境前，请自行审查和测试。

LLM SpriteForge 是一个给 AI Agent 使用的本地 PNG 游戏素材工具链。

理想的用户体验应该很简单：

```text
用户：“请帮我画一个 2D 像素风魔法铁砧，铁砧上放一把锤子。”
Agent：在幕后写 SpriteForge recipe，本地渲染，然后返回 PNG + manifest。
```

用户只需要自然语言描述。Agent 负责写 recipe。SpriteForge 负责校验和确定性渲染。

## 成品示例

下面这些图片都由本仓库中的 recipe 渲染生成。

| 魔法铁砧 | 药水 | 草地 tile | UI 按钮 | 火焰 FX |
|---|---|---|---|---|
| <img src="docs/assets/readme/magic_anvil_hammer.png" width="128" alt="魔法铁砧和锤子"> | <img src="docs/assets/readme/red_potion.png" width="96" alt="红色药水"> | <img src="docs/assets/readme/grass_tile.png" width="96" alt="草地 tile"> | <img src="docs/assets/readme/fantasy_button.png" width="160" alt="幻想按钮"> | <img src="docs/assets/readme/fire_fx.png" width="240" alt="火焰 FX spritesheet"> |

## 这个项目做什么

- 让 Agent 把自然语言美术需求转换成可编辑 YAML/JSON recipe。
- 根据 recipe 在本地渲染可复现 PNG 素材。
- 生成 manifest 和 preview sheet，方便接入游戏工作流。
- 校验路径、schema、素材类型和 Agent 写的 extraction plan。
- 把 recipe 渲染资产和 Agent 提供的 PNG 打包成 asset bundle。

SpriteForge 不是 AI 图像模型。它不调用云端 API，不自动拆分截图，不 OCR，不去背景，也不会自己理解上传图片。这些判断都由 Agent 负责。

## Getting Started / 用 Agent 生成第一张图

这一节只描述真实用户流程：你对 Agent 说要画什么，Agent 在幕后使用 SpriteForge。

### 1. 准备本地工具

```bash
git clone https://github.com/EskiNott/LLM-SpriteForge.git
cd LLM-SpriteForge
pip install -e .[dev,mcp]
```

需要 Python 3.11 或更新版本。

如果你的 shell 对 extras 解析有问题，可以改用带引号的写法：

```bash
pip install -e ".[dev,mcp]"
```

### 2. 把 SpriteForge 加进你的 Agent 编辑器

把下面的 MCP server 配置加入你的 Agent 编辑器：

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

把 `PATH_TO_YOUR/LLM-SpriteForge` 替换成你的本地项目路径。

Windows 示例：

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

修改 MCP 配置后，重启你的 Agent 编辑器。

### 3. 直接让 Agent 画图

使用普通自然语言即可：

```text
请帮我画一个 64x64 像素风红色药水图标。
```

或者：

```text
请帮我画一个 2D 像素风魔法铁砧，铁砧上放一把锤子。
```

你不需要要求它输出 YAML、recipe、manifest 或命令行。Agent 应该自己处理这些。

### 4. 拿到生成文件

Agent 应该直接把生成的 PNG 返回给你。默认情况下，渲染文件会写入：

```text
examples/generated/assets/
```

例如：

```text
examples/generated/assets/items/magic_anvil_hammer.png
examples/generated/assets/items/magic_anvil_hammer.json
```

`.png` 是图片素材，`.json` 是素材 manifest。

### 5. 如果是上传截图

你也可以让 Agent 从上传的游戏截图里规划可复用素材：

```text
请把这张游戏截图整理成可复用的 UI 按钮、血条、图标，并生成预览 bundle。
```

Agent 必须自己看图并判断要拆什么。SpriteForge 只负责校验、渲染、检查 PNG 文件和打包。

### 6. 如果暂时没有 Agent 编辑器

你仍然可以手动测试渲染器：

```bash
spriteforge render examples/recipes/magic_anvil_hammer.yaml
```

## 接入 Agent 编辑器

把 SpriteForge 配置成 MCP server：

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

可用 MCP 工具：

- `validate_recipe`
- `render_asset`
- `create_recipe_template`
- `validate_extraction_plan`
- `render_extraction_plan`
- `package_asset_bundle`

推荐 Agent 指令：

```text
当用户请求游戏素材时，在幕后创建 SpriteForge recipe，校验、渲染并返回 PNG。
不要要求用户自己写 recipe。
当用户上传图片时，Agent 自己做视觉理解并写 extraction plan。
SpriteForge 只负责校验、recipe 渲染、PNG 检查和 bundle 打包。
```

## 常见流程

### 1. 自然语言生成 PNG

用户说：

```text
请帮我画一个 64x64 像素风红色药水图标。
```

Agent 执行：

```text
创建 recipe -> validate_recipe -> render_asset -> 返回 PNG
```

手动等价命令：

```bash
spriteforge validate examples/recipes/red_potion.yaml
spriteforge render examples/recipes/red_potion.yaml
```

### 2. 批量渲染 recipes

```bash
spriteforge batch examples/recipes/
```

### 3. 上传图片生成素材 bundle

用户说：

```text
请把这张游戏截图整理成可复用的 UI 按钮、血条、图标，并生成预览 bundle。
```

Agent 执行：

```text
看图 -> 写 extraction_plan.json -> render-plan -> package-bundle
```

手动等价命令：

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

## 支持的素材类型

- `item_icon`：药水、金币、宝石、钥匙、卷轴、剑、盾、拾取物图标、魔法铁砧和锤子
- `tile`：草地、泥土、石头、水、熔岩、木板、雪、沙地、墙、地板
- `ui`：按钮、面板、边框、槽位、血条、蓝条、进度条
- `fx`：火焰、爆炸、魔法阵、闪光、斩击、冲击环
- 轻量 `character` 和 `texture` renderer

## 项目结构

```text
src/solollm_spriteforge/   Python 包
examples/recipes/          示例素材 recipes
examples/extraction_plans/ Agent extraction plan 示例
docs/                      文档
skills/procedural-game-art ChatGPT/Codex skill 草案
tests/                     Pytest 测试
```

## 开发

```bash
pip install -e .[dev,mcp]
pytest
python -m ruff check src tests
```

## 许可证

MIT。见 [LICENSE](LICENSE)。

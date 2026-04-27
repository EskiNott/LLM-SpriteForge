# LLM SpriteForge

[English README](README.md)

> **AI 生成声明**
>
> 本仓库完全由 AI 生成，包括代码、示例、测试、文档和 README。请把它当作 AI 生成的原型项目，正式使用前自行审查。

LLM SpriteForge 让你直接要求 Agent 画简单的 2D 游戏素材，并在本地得到 PNG 文件。

```text
你：“请帮我画一个 64x64 像素风红色药水图标。”
Agent：在本地使用 SpriteForge，然后返回 PNG。
```

正常使用时，你不需要写 YAML、recipe、manifest 或命令行。这些都应该是 Agent 在幕后处理的细节。

## 效果预览

| 魔法铁砧 | 药水 | 草地 tile | UI 按钮 | 火焰 FX |
|---|---|---|---|---|
| <img src="docs/assets/readme/magic_anvil_hammer.png" width="128" alt="魔法铁砧和锤子"> | <img src="docs/assets/readme/red_potion.png" width="96" alt="红色药水"> | <img src="docs/assets/readme/grass_tile.png" width="96" alt="草地 tile"> | <img src="docs/assets/readme/fantasy_button.png" width="160" alt="幻想按钮"> | <img src="docs/assets/readme/fire_fx.png" width="240" alt="火焰 FX spritesheet"> |

## 这是什么

LLM SpriteForge 是给 AI Agent 使用的本地工具。Agent 把你的自然语言需求转换成结构化素材描述，然后 SpriteForge 把这个描述渲染成 PNG 素材。

它适合生成小型、可复现的游戏素材，例如：

- 物品图标
- tile
- UI 按钮和状态条
- 简单特效
- 小角色或纹理
- 预览图和素材 bundle manifest

SpriteForge 不是 AI 图像模型。它不会自己理解上传图片，不会自动拆截图，不会 OCR，不会去背景，也不会调用云端图像 API。这些判断都由 Agent 负责。

## Getting Started / 从 0 生成第一张图

下面是真实用户流程。

### 1. 安装本地工具

克隆仓库并以 editable 方式安装：

```bash
git clone https://github.com/EskiNott/LLM-SpriteForge.git
cd LLM-SpriteForge
pip install -e .[dev,mcp]
```

需要 Python 3.11 或更新版本。

如果你的 shell 对 extras 解析有问题，可以加引号：

```bash
pip install -e ".[dev,mcp]"
```

### 2. 把 SpriteForge 加进 Agent 编辑器

在你的 Agent 编辑器里添加 MCP server：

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

把 `PATH_TO_YOUR/LLM-SpriteForge` 替换成本仓库在你电脑上的路径。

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

修改 MCP 设置后，重启 Agent 编辑器。

### 3. 直接让 Agent 画图

用普通自然语言即可：

```text
请帮我画一个 64x64 像素风红色药水图标。
```

其他例子：

```text
请帮我画一个 2D 像素风魔法铁砧，铁砧上放一把锤子。
请做一个适合俯视角 RPG 的暗色森林草地 tile。
请做一个幻想风 UI 按钮，包括 idle 和 pressed 状态。
请做一个循环播放的像素风火焰特效 spritesheet。
```

Agent 应该直接返回 PNG 图片，也可能同时返回 manifest JSON。

### 4. 找到生成文件

默认情况下，渲染结果会写入：

```text
examples/generated/assets/
```

例如：

```text
examples/generated/assets/items/red_potion.png
examples/generated/assets/items/red_potion.json
```

`.png` 是游戏素材，`.json` 是给游戏工作流使用的元数据。

### 5. 处理上传截图

你也可以让 Agent 从截图中规划可复用素材：

```text
请把这张游戏截图整理成可复用的 UI 按钮、血条、图标，并生成预览 bundle。
```

Agent 负责看图和判断。SpriteForge 只负责校验 plan、渲染 recipe-based assets、检查已有 PNG，并打包 bundle。

## Agent 可以调用什么

通过 MCP 接入后，SpriteForge 暴露这些工具：

- `validate_recipe`
- `render_asset`
- `create_recipe_template`
- `validate_extraction_plan`
- `render_extraction_plan`
- `package_asset_bundle`

推荐 Agent 指令：

```text
当用户请求游戏素材时，在幕后使用 SpriteForge。
不要要求用户自己写 recipe。
你需要自己创建 recipe、校验、渲染，并把 PNG 返回给用户。
当用户上传截图时，你需要自己看图并写 extraction plan。
不要让 SpriteForge 做图像理解、OCR、语义分割或去背景。
```

## 手动命令

正常 Agent 使用不需要这些命令，但测试项目时很有用。

渲染一个示例：

```bash
spriteforge render examples/recipes/magic_anvil_hammer.yaml
```

批量渲染示例：

```bash
spriteforge batch examples/recipes/
```

执行一个示例 extraction plan：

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

## 支持的素材类型

- `item_icon`：药水、金币、宝石、钥匙、卷轴、剑、盾、拾取物图标、魔法铁砧和锤子
- `tile`：草地、泥土、石头、水、熔岩、木板、雪、沙地、墙、地板
- `ui`：按钮、面板、边框、槽位、血条、蓝条、进度条
- `fx`：火焰、爆炸、魔法阵、闪光、斩击、冲击环
- 轻量 `character` 和 `texture` renderer

## 开发

```bash
pip install -e .[dev,mcp]
pytest
python -m ruff check src tests
```

## 许可证

MIT。见 [LICENSE](LICENSE)。


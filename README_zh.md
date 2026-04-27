# LLM SpriteForge

[English README](README.md)

> **AI 生成声明**
>
> 本仓库完全由 AI 生成，包括代码、示例、测试、文档和 README。请把它当作 AI 生成的原型项目，正式使用前自行审查。

LLM SpriteForge 让你直接要求 Agent 创建小型、独立的 2D 游戏素材，并在本地得到 PNG 文件。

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

LLM SpriteForge 是给 AI Agent 使用的本地渲染工具。正确流程是：

1. 用户描述想要的素材。
2. Agent 编写结构化 SpriteForge recipe。
3. SpriteForge 校验 recipe，并从 recipe 渲染出干净的 PNG 素材。

最重要的一点：SpriteForge 用来创建新的、独立的素材，不是截图拆图工具。

它适合生成小型、可复现的游戏素材，例如：

- 物品图标
- tile
- UI 按钮和状态条
- 简单特效
- 小角色或纹理
- 预览图和素材 bundle manifest

## 重要限制

SpriteForge 不是 AI 图像模型，也不是自动素材提取器。

它不能：

- 把完整截图自动变成干净、可直接进游戏的 sprite
- 给角色或道具自动去背景
- 擦掉按钮上的文字
- 从成品场景里语义分割出分层对象
- 自己 OCR 或理解上传图片
- 调用云端图像 API

如果用户上传截图，这张图只能作为参考。Agent 可以看图、判断哪些设计元素值得复刻，然后用 recipe 重新生成干净素材。直接从截图矩形裁切出来的图片只是参考裁切，不是可直接用于游戏项目的素材。

裁剪、抠图、擦除背景、inpaint 修补也不等于重绘。这些最多只能用于标注或临时参考，不能包装成“已经重建好的游戏素材”。高还原截图拆分需要真正的重绘步骤：由美术、专门的图像生成模型，或其他外部美术管线完成。SpriteForge 可以校验和打包这些已经干净的 PNG，但它自己不能完成这种级别的重绘。

如果当前没有外部美术管线，Agent 应走 best-effort redraw 流程：根据参考图重新画独立素材，不复用原图像素，生成重组预览、原图对比和素材总览，并在返回前修掉明显的形状/布局错误。见 [重绘工作流程](docs/redraw-workflow_zh.md)。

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

## Agent 可以调用什么

通过 MCP 接入后，SpriteForge 暴露这些工具：

- `validate_recipe`
- `render_asset`
- `create_recipe_template`
- `validate_extraction_plan`
- `render_extraction_plan`
- `package_asset_bundle`
- `get_redraw_workflow`
- `validate_redraw_bundle`

推荐 Agent 指令：

```text
当用户请求游戏素材时，在幕后使用 SpriteForge。
不要要求用户自己写 recipe。
你需要自己创建 recipe、校验、渲染，并把 PNG 返回给用户。
当用户上传截图时，只把截图当作参考。
不要把截图矩形裁切结果当成可直接进游戏的素材返回。
如果用户想从截图中得到素材，需要用 recipe 重新生成干净版本；或者明确说明真实提取需要人工清理、语义分割或专门的图像编辑流程。
不要把裁剪、mask、擦除或 inpaint 结果称为重绘。
如果用户要求高还原重绘，需要先使用真正的重绘/图像生成/美术管线，再让 SpriteForge 校验和打包干净 PNG。
如果没有外部美术管线，而用户仍然想要可用素材，创建 best-effort redraw bundle，并在 manifest 中使用 mode: best_effort_redraw_no_source_pixels。
bundle 必须包含重绘 PNG、manifest、重组预览、原图对比图和 contact sheet。
回答前必须检查对比图，修掉明显的轮廓、比例、布局、运行时文字和背景黑洞问题。
返回 best-effort redraw bundle 前必须调用 `validate_redraw_bundle`。
不要让 SpriteForge 做图像理解、OCR、语义分割、去背景、inpaint 或截图拆图。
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

查看和校验截图重绘流程：

```bash
spriteforge redraw-workflow
spriteforge validate-redraw-bundle path/to/best_effort_redraw_bundle/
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

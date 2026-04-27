# Architecture

SoloLLM SpriteForge keeps visual reasoning outside the Python toolchain. An Agent writes recipes or extraction plans, then local deterministic code validates, renders, checks, and packages assets.

```text
Agent -> recipe / extraction plan -> validators -> renderers / asset checker -> manifests / preview sheet
```

The renderers are intentionally simple and lightweight. They use Pillow primitives and seeded randomness so generated PNGs are reproducible.


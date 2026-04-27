# Architecture

SoloLLM SpriteForge keeps visual reasoning outside the Python toolchain. An Agent writes recipes or packaging plans, then local deterministic code validates, renders, checks, and packages assets.

```text
User request -> Agent-written recipe -> validators -> renderers -> PNG / manifest / preview sheet
```

The renderers are intentionally simple and lightweight. They use Pillow primitives and seeded randomness so generated PNGs are reproducible.

Uploaded screenshots are reference material only. SpriteForge does not turn a composed screenshot into separated, game-ready sprites; those assets must be recreated from recipes or supplied as already-clean PNG files.

Do not describe crop, mask, erase, or inpaint outputs as redraws. True redraw assets must come from a real art pipeline before SpriteForge packages them.

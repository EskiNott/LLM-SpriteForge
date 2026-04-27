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


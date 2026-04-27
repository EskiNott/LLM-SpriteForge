# Redraw Workflow

SpriteForge cannot redraw a flattened screenshot by itself.

Use this distinction when building Agent flows:

- **Reference decomposition**: identify objects, UI pieces, layers, and runtime text from an uploaded image.
- **Crop/mask/inpaint cleanup**: produce temporary reference material from source pixels. This is not redraw.
- **Redraw**: create new independent artwork without reusing source pixels as the final asset.
- **Packaging**: validate PNGs, write manifests, and build preview sheets.

## Correct Flow For Screenshot Assets

```text
User screenshot
-> Agent identifies asset list and style notes
-> Artist / image model / art pipeline redraws each asset as clean PNG
-> SpriteForge validates and packages those PNGs
-> Game renders runtime text, numbers, and state
```

## What Must Not Be Called Redraw

- rectangular crops
- masked crops
- background erasing
- inpainted screenshots
- source-pixel cutouts
- UI images with baked text or numbers

These files can be included only as references, not as production-ready rebuilt game assets.

## Runtime Text Rule

Do not bake these into art:

- HP numbers
- enemy names
- button labels
- card names
- dice values
- status counts
- message text

Render them in the game UI at runtime.

## Best-Effort Redraw Mode

Use this mode when the user asks to split assets from a screenshot, still wants usable game assets, and no dedicated image model or artist pipeline is available.

The goal is not perfect high-fidelity reproduction. The goal is a usable redrawn approximation with the correct silhouette, proportions, layer structure, and runtime-text separation.

### Required Output

A best-effort redraw task must produce a bundle directory such as:

```text
examples/agent_outputs/<scene_name>_best_effort_redraw/
```

The bundle must include:

- independent PNG assets under `assets/redrawn/`
- a manifest named like `<scene_name>_best_effort_redraw_manifest.json`
- a recomposed preview scene
- a source-vs-redraw comparison image
- a contact sheet showing every output asset

The manifest must clearly mark:

```json
{
  "mode": "best_effort_redraw_no_source_pixels"
}
```

### Mandatory Steps

1. Inspect the screenshot and list visual targets: background, characters/enemies, props, FX, HUD, icons, panels, bars, buttons, overlays.
2. Identify runtime text and numbers. These must not be baked into the redrawn art.
3. Redraw the assets as new images. Do not use source pixels as final asset pixels.
4. Preserve shape before polish:
   - enemy pose and silhouette
   - wing/arm/leg proportions
   - prop shapes
   - UI panel sizes and placement
   - card and icon arrangement
   - background perspective
5. Split backgrounds from overlays. A background backplate must be complete; dark holes, glows, shadows, and vignettes should be separate overlays when possible.
6. Compose a preview scene from the redrawn layers.
7. Create a source-vs-redraw comparison image.
8. Create a contact sheet for all assets.
9. Run PNG validation/package generation.
10. Run `spriteforge validate-redraw-bundle <bundle>`.
11. Inspect the comparison and fix obvious misses before returning.

### Quality Gate

Before finishing, check these items:

- **No source-pixel reuse**: final redrawn assets must not be crop/mask/inpaint outputs.
- **Recognizable silhouette**: the main subject must match the reference pose and rough outline.
- **Correct layer ownership**: background, enemy, props, UI, FX, overlays, and icons are separate files.
- **No baked runtime text**: HP values, labels, counts, names, button text, and messages are absent from reusable art.
- **No background holes**: background backplates are complete. Doorways/shadows are optional overlay assets.
- **Detail parity**: foreground and midground focal assets, especially enemies, props, and floors, must not look less finished than the background. Add form shading, surface texture, cracks, chips, highlights, and silhouette detail before returning.
- **Preview parity**: the recomposed preview should place objects close to the source layout.
- **Contact sheet review**: every asset appears in the contact sheet and is named clearly.

If any of these fail, revise the assets instead of returning the first draft.

## Agent Instruction Template

Use this instruction when connecting an Agent to SpriteForge:

```text
When the user uploads a screenshot and asks to split game assets:
1. Treat the screenshot as reference only.
2. Never return rectangular crops, masked crops, erased backgrounds, or inpainted source pixels as final game assets.
3. If the user wants usable assets and no external art model is available, create a best-effort redraw bundle.
4. Use mode best_effort_redraw_no_source_pixels in the manifest.
5. Preserve reference silhouettes, proportions, UI layout, and perspective before adding polish.
6. Keep runtime text and numbers out of the art.
7. Keep the background backplate complete; put holes, shadows, glows, and vignettes in overlay files.
8. Always return a recomposed preview, a source-vs-redraw comparison, a contact sheet, and a manifest.
9. Inspect the comparison and fix obvious shape errors before responding.
10. Call `validate_redraw_bundle` before returning.
```

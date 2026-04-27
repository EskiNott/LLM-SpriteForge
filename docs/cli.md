# CLI

```bash
spriteforge validate examples/recipes/red_potion.yaml
spriteforge render examples/recipes/red_potion.yaml
spriteforge batch examples/recipes/
spriteforge preview examples/recipes/red_potion.yaml
spriteforge init-recipe item_icon test_potion
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
spriteforge preview-bundle examples/agent_outputs/mock_scene/manifests/asset_bundle_manifest.json
spriteforge redraw-workflow
spriteforge validate-redraw-bundle examples/agent_outputs/gate_warden_best_effort_redraw/
```

The extraction-plan commands validate, render recipe outputs, check provided PNGs, and package a bundle. They do not perform screenshot segmentation, background removal, OCR, or cleanup.

The redraw workflow commands expose and validate the Agent contract for screenshot reference redraws.

# Acceptance

```bash
pip install -e .[dev,mcp]
pytest
spriteforge --help
spriteforge batch examples/recipes/
spriteforge validate-extraction-plan examples/extraction_plans/mock_scene.plan.json
spriteforge render-plan examples/extraction_plans/mock_scene.plan.json
spriteforge package-bundle examples/agent_outputs/mock_scene/
```

These commands should produce recipe-rendered PNG examples, asset manifests, an extraction report, an asset bundle manifest, and a preview contact sheet. They do not prove that arbitrary screenshots can be split into game-ready assets.

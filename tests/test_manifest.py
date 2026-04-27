from __future__ import annotations

import json

from solollm_spriteforge.renderers.registry import render_recipe


def test_manifest_output() -> None:
    result = render_recipe("examples/recipes/fire_fx.yaml")
    assert result.manifest_path is not None
    manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
    assert manifest["schema_version"] == "0.1"
    assert manifest["frames"] == 8


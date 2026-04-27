from __future__ import annotations

import json

from solollm_spriteforge.bundles.package import package_bundle
from solollm_spriteforge.plans.runner import render_plan


def test_bundle_manifest_records_recipe_and_agent_assets() -> None:
    render_plan("examples/extraction_plans/mock_scene.plan.json")
    result = package_bundle("examples/agent_outputs/mock_scene")
    manifest = json.loads(result.bundle_manifest_path.read_text(encoding="utf-8"))
    kinds = {asset["kind"] for asset in manifest["assets"]}
    assert {"recipe_rendered_asset", "agent_provided_asset"} <= kinds
    assert result.preview_sheet_path.exists()


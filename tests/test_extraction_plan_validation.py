from __future__ import annotations

from solollm_spriteforge.plans.loader import validate_extraction_plan


def test_example_extraction_plan_validates() -> None:
    plan = validate_extraction_plan("examples/extraction_plans/mock_scene.plan.json")
    assert plan.image_type == "mixed_scene"
    assert len(plan.elements) == 2


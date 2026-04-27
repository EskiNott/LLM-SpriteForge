from __future__ import annotations

import json
from pathlib import Path

from pydantic import ValidationError

from solollm_spriteforge.core.errors import ExtractionPlanValidationError

from .models import ExtractionPlan


def _format_validation_error(error: ValidationError) -> str:
    lines: list[str] = []
    for item in error.errors():
        loc = ".".join(str(part) for part in item.get("loc", ()))
        lines.append(f"- {loc}: {item.get('msg')}")
    return "\n".join(lines)


def load_extraction_plan(path: str | Path) -> ExtractionPlan:
    plan_path = Path(path)
    try:
        data = json.loads(plan_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ExtractionPlanValidationError(f"could not read extraction plan: {plan_path}") from exc
    try:
        return ExtractionPlan.model_validate(data)
    except ValidationError as exc:
        detail = _format_validation_error(exc)
        raise ExtractionPlanValidationError(
            f"extraction plan validation failed: {plan_path}\n{detail}"
        ) from exc


def validate_extraction_plan(path: str | Path) -> ExtractionPlan:
    return load_extraction_plan(path)


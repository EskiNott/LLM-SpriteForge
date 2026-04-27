from __future__ import annotations

from pathlib import Path
from typing import Any

from solollm_spriteforge.core.paths import ensure_parent_dir

import json


def build_extraction_report(
    *,
    source_plan: str,
    image_type: str,
    elements: list[dict[str, Any]],
    warnings: list[str],
) -> dict[str, Any]:
    return {
        "schema_version": "0.1",
        "source_plan": source_plan,
        "image_type": image_type,
        "elements": elements,
        "warnings": warnings,
    }


def write_report(path: str | Path, report: dict[str, Any]) -> Path:
    target = Path(path)
    ensure_parent_dir(target)
    target.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target


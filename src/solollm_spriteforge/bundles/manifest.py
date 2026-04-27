from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from solollm_spriteforge.core.paths import ensure_parent_dir


def build_bundle_manifest(
    *,
    bundle_name: str,
    source_plan: str | None,
    assets: list[dict[str, Any]],
    previews: list[str],
    warnings: list[str],
) -> dict[str, Any]:
    return {
        "schema_version": "0.1",
        "bundle_name": bundle_name,
        "source_plan": source_plan,
        "assets": assets,
        "previews": previews,
        "warnings": warnings,
    }


def write_bundle_manifest(path: str | Path, manifest: dict[str, Any]) -> Path:
    target = Path(path)
    ensure_parent_dir(target)
    target.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target


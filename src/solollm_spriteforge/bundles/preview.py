from __future__ import annotations

from pathlib import Path
from typing import Any

from solollm_spriteforge.exporters.preview_sheet import create_preview_sheet


def create_bundle_preview(
    assets: list[dict[str, Any]],
    *,
    output_path: str | Path,
    project_root: str | Path = ".",
) -> Path:
    return create_preview_sheet(assets, output_path=output_path, project_root=project_root)


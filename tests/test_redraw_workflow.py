from __future__ import annotations

import json
from pathlib import Path

import pytest
from PIL import Image

from solollm_spriteforge.core.errors import BundleError
from solollm_spriteforge.workflows.redraw import get_redraw_workflow, validate_redraw_bundle


def _write_png(path: Path, *, transparent: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGBA", (16, 16), (20, 20, 30, 0 if transparent else 255))
    image.save(path)


def _write_manifest(root: Path, *, mode: str = "best_effort_redraw_no_source_pixels") -> Path:
    for path in [
        root / "bundle/assets/redrawn/backgrounds/bg.png",
        root / "bundle/assets/redrawn/enemies/enemy.png",
        root / "bundle/assets/redrawn/ui/icons/icon.png",
        root / "bundle/previews/recomposed_preview.png",
        root / "bundle/previews/source_vs_redraw.png",
        root / "bundle/previews/contact_sheet.png",
    ]:
        _write_png(path, transparent=path.name != "bg.png")
    manifest = {
        "schema_version": "0.1",
        "bundle_name": "bundle",
        "mode": mode,
        "assets": [
            {
                "id": "bg",
                "kind": "background",
                "path": "bundle/assets/redrawn/backgrounds/bg.png",
            },
            {
                "id": "enemy",
                "kind": "enemy_sprite",
                "path": "bundle/assets/redrawn/enemies/enemy.png",
            },
            {
                "id": "icon",
                "kind": "ui_icon",
                "path": "bundle/assets/redrawn/ui/icons/icon.png",
            },
        ],
        "previews": [
            "bundle/previews/recomposed_preview.png",
            "bundle/previews/source_vs_redraw.png",
            "bundle/previews/contact_sheet.png",
        ],
    }
    manifest_path = root / "bundle/manifests/best_effort_redraw_manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    return manifest_path


def test_get_redraw_workflow_contract() -> None:
    workflow = get_redraw_workflow()
    assert workflow["manifest_mode"] == "best_effort_redraw_no_source_pixels"
    assert "source-vs-redraw comparison" in workflow["required_outputs"]


def test_validate_redraw_bundle_accepts_expected_shape(tmp_path: Path) -> None:
    _write_manifest(tmp_path)
    result = validate_redraw_bundle("bundle", project_root=tmp_path)
    assert result["ok"] is True
    assert result["asset_count"] == 3
    assert result["preview_count"] == 3


def test_validate_redraw_bundle_rejects_wrong_mode(tmp_path: Path) -> None:
    _write_manifest(tmp_path, mode="source_pixel_cutout")
    with pytest.raises(BundleError, match="redraw manifest mode"):
        validate_redraw_bundle("bundle", project_root=tmp_path)

from __future__ import annotations

from PIL import Image

from solollm_spriteforge.exporters.preview_sheet import create_preview_sheet


def test_preview_sheet_generation(tmp_path) -> None:
    asset = tmp_path / "asset.png"
    Image.new("RGBA", (16, 16), (255, 0, 0, 255)).save(asset)
    output = tmp_path / "preview.png"
    create_preview_sheet(
        [{"path": "asset.png", "absolute_path": asset, "name": "asset", "category": "item_icon"}],
        output_path=output,
        project_root=tmp_path,
    )
    assert output.exists()


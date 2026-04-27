from __future__ import annotations

import pytest

from solollm_spriteforge.core.errors import UnsafePathError
from solollm_spriteforge.core.paths import assert_safe_relative_path, resolve_inside


def test_safe_relative_path() -> None:
    assert assert_safe_relative_path("assets/items/potion.png") == "assets/items/potion.png"


@pytest.mark.parametrize("path", ["../x.png", "/tmp/x.png", "C:/tmp/x.png", "assets/../x.png"])
def test_unsafe_paths_rejected(path: str) -> None:
    with pytest.raises(UnsafePathError):
        assert_safe_relative_path(path)


def test_resolve_inside(tmp_path) -> None:
    resolved = resolve_inside(tmp_path, "assets/a.png")
    assert resolved == tmp_path / "assets" / "a.png"


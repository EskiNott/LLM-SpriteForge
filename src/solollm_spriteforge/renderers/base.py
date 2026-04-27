from __future__ import annotations

from abc import ABC, abstractmethod

from PIL import Image

from solollm_spriteforge.recipes.models import AssetRecipe


class Renderer(ABC):
    @abstractmethod
    def render(self, recipe: AssetRecipe) -> Image.Image:
        """Render a validated recipe to an RGBA image."""


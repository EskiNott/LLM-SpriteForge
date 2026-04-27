from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from solollm_spriteforge.core.colors import validate_palette
from solollm_spriteforge.core.errors import RecipeValidationError, UnsafePathError
from solollm_spriteforge.core.limits import (
    ALLOWED_RECIPE_EXTENSIONS,
    MAX_FRAMES,
    MAX_HEIGHT,
    MAX_WIDTH,
    MIN_SIZE,
)
from solollm_spriteforge.core.paths import assert_safe_relative_path, is_safe_name

AssetType = Literal["item_icon", "tile", "ui", "fx", "character", "texture"]
SizeValue = int | tuple[int, int]


class AssetBlock(BaseModel):
    type: AssetType
    name: str
    size: SizeValue = 64
    style: str = "pixel_fantasy"
    transparent: bool = True
    seed: int = 0

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not is_safe_name(value):
            raise ValueError("asset.name must be a safe filename-style identifier")
        return value

    @field_validator("size")
    @classmethod
    def validate_size(cls, value: SizeValue) -> SizeValue:
        if isinstance(value, int):
            width = height = value
        else:
            width, height = int(value[0]), int(value[1])
        if width < MIN_SIZE or height < MIN_SIZE or width > MAX_WIDTH or height > MAX_HEIGHT:
            raise ValueError(f"asset.size must be between {MIN_SIZE} and {MAX_WIDTH}x{MAX_HEIGHT}")
        return value


class SourceBlock(BaseModel):
    inferred_from: str = "text"
    source_plan: str | None = None
    source_element_id: str | None = None


class LayerBlock(BaseModel):
    kind: str

    model_config = ConfigDict(extra="allow")

    def option(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, self.model_extra.get(key, default))


class AnimationBlock(BaseModel):
    frames: int = Field(default=1, ge=1, le=MAX_FRAMES)
    fps: int = Field(default=12, ge=1, le=240)
    loop: bool = True


class ExportBlock(BaseModel):
    path: str
    scale: int = Field(default=1, ge=1, le=16)
    format: Literal["png"] = "png"
    manifest: bool = True

    @field_validator("path")
    @classmethod
    def validate_path(cls, value: str) -> str:
        try:
            return assert_safe_relative_path(value, allowed_extensions={".png"})
        except UnsafePathError as exc:
            raise ValueError(str(exc)) from exc


class AssetRecipe(BaseModel):
    asset: AssetBlock
    source: SourceBlock | None = None
    palette: dict[str, str] = Field(default_factory=dict)
    layers: list[LayerBlock] = Field(default_factory=list)
    animation: AnimationBlock | None = None
    export: ExportBlock

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_recipe(self) -> "AssetRecipe":
        try:
            validate_palette(self.palette)
        except RecipeValidationError as exc:
            raise ValueError(str(exc)) from exc
        return self

    @property
    def size(self) -> tuple[int, int]:
        value = self.asset.size
        if isinstance(value, int):
            return value, value
        return int(value[0]), int(value[1])

    @property
    def frames(self) -> int:
        return self.animation.frames if self.animation else 1

    @property
    def fps(self) -> int:
        return self.animation.fps if self.animation else 1

    @property
    def loop(self) -> bool:
        return self.animation.loop if self.animation else False

    @classmethod
    def recipe_path_is_safe(cls, path: str) -> str:
        return assert_safe_relative_path(path, allowed_extensions=ALLOWED_RECIPE_EXTENSIONS)

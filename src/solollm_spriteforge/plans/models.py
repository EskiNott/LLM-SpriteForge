from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from solollm_spriteforge.core.errors import UnsafePathError
from solollm_spriteforge.core.limits import ALLOWED_RECIPE_EXTENSIONS
from solollm_spriteforge.core.paths import assert_safe_relative_path, is_safe_name

ElementCategory = Literal[
    "background",
    "tile",
    "tileset_candidate",
    "enemy",
    "character",
    "prop",
    "pickup",
    "ui_button",
    "ui_panel",
    "ui_bar",
    "ui_icon",
    "fx",
    "decoration",
    "texture",
    "unknown",
]
OutputKind = Literal["recipe_rendered_asset", "agent_provided_asset", "external_reference"]


class SourceImage(BaseModel):
    id: str
    path: str
    role: str = "reference"

    @field_validator("path")
    @classmethod
    def validate_path(cls, value: str) -> str:
        try:
            return assert_safe_relative_path(value, allowed_extensions={".png", ".jpg", ".jpeg", ".webp"})
        except UnsafePathError as exc:
            raise ValueError(str(exc)) from exc


class SourceReference(BaseModel):
    image_id: str
    bbox: tuple[int, int, int, int] | None = None
    bbox_is_advisory: bool = True


class PlanOutput(BaseModel):
    kind: OutputKind
    path: str | None = None
    recipe: str | None = None
    format: Literal["png"] | None = "png"
    transparent: bool | None = None
    required: bool = True
    state: str | None = None

    model_config = ConfigDict(extra="allow")

    @field_validator("path")
    @classmethod
    def validate_path(cls, value: str | None) -> str | None:
        if value is None:
            return value
        try:
            return assert_safe_relative_path(value, allowed_extensions={".png", ".json"})
        except UnsafePathError as exc:
            raise ValueError(str(exc)) from exc

    @field_validator("recipe")
    @classmethod
    def validate_recipe_path(cls, value: str | None) -> str | None:
        if value is None:
            return value
        try:
            return assert_safe_relative_path(value, allowed_extensions=ALLOWED_RECIPE_EXTENSIONS)
        except UnsafePathError as exc:
            raise ValueError(str(exc)) from exc

    @model_validator(mode="after")
    def validate_required_fields(self) -> "PlanOutput":
        if self.kind in {"recipe_rendered_asset", "agent_provided_asset"} and not self.path:
            raise ValueError(f"{self.kind} outputs must include path")
        if self.kind == "recipe_rendered_asset" and not self.recipe:
            raise ValueError("recipe_rendered_asset outputs must include recipe")
        return self


class Element(BaseModel):
    id: str
    category: ElementCategory
    name: str
    source_reference: SourceReference | None = None
    requirements: list[str] = Field(default_factory=list)
    outputs: list[PlanOutput] = Field(min_length=1)

    @field_validator("id", "name")
    @classmethod
    def validate_safe_identifier(cls, value: str) -> str:
        if not is_safe_name(value):
            raise ValueError("element id/name must be a safe filename-style identifier")
        return value


class BundleOutputs(BaseModel):
    extraction_report: str = "manifests/extraction_report.json"
    asset_bundle_manifest: str = "manifests/asset_bundle_manifest.json"
    preview_sheet: str = "previews/extracted_contact_sheet.png"

    @field_validator("extraction_report", "asset_bundle_manifest")
    @classmethod
    def validate_json_path(cls, value: str) -> str:
        try:
            return assert_safe_relative_path(value, allowed_extensions={".json"})
        except UnsafePathError as exc:
            raise ValueError(str(exc)) from exc

    @field_validator("preview_sheet")
    @classmethod
    def validate_png_path(cls, value: str) -> str:
        try:
            return assert_safe_relative_path(value, allowed_extensions={".png"})
        except UnsafePathError as exc:
            raise ValueError(str(exc)) from exc


class ExtractionPlan(BaseModel):
    version: str = "0.1"
    image_type: str
    source_images: list[SourceImage] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    elements: list[Element] = Field(min_length=1)
    bundle_outputs: BundleOutputs = Field(default_factory=BundleOutputs)

    model_config = ConfigDict(extra="forbid")


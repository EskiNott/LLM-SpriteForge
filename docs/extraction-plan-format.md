# Extraction Plan Format

Extraction plans are JSON files authored by an Agent after visual inspection.

SpriteForge validates the plan and handles three output kinds:

- `recipe_rendered_asset`: rendered locally from a recipe path.
- `agent_provided_asset`: checked locally as an existing readable PNG.
- `external_reference`: recorded but not rendered or copied.

The Python code does not analyze images, segment objects, OCR text, remove backgrounds, or inpaint.


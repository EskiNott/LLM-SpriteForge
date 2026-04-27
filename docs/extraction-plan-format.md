# Extraction Plan Format

Extraction plans are JSON files authored by an Agent after visual inspection. They are packaging and bookkeeping plans, not automatic screenshot extraction instructions.

SpriteForge validates the plan and handles three output kinds:

- `recipe_rendered_asset`: rendered locally from a recipe path.
- `agent_provided_asset`: checked locally as an existing readable PNG.
- `external_reference`: recorded but not rendered or copied.

The Python code does not analyze images, segment objects, OCR text, remove backgrounds, or inpaint.

For screenshots or finished mockups, use the image only as reference. A production-ready asset should be recreated as a recipe-rendered asset or supplied as an already-clean PNG. Rectangular crops from screenshots are not considered game-ready assets unless the user explicitly asks for reference crops only.

Cropping, masking, erasing, and inpainting are not redraw operations. If a plan includes assets derived that way, label them as reference or cleanup outputs, not as rebuilt game assets. A high-fidelity redraw must be produced outside SpriteForge by an artist, image-generation model, or dedicated art pipeline before it is packaged here.

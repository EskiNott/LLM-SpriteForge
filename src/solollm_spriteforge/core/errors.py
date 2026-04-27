class SpriteForgeError(Exception):
    """Base exception for all SpriteForge failures."""


class RecipeValidationError(SpriteForgeError):
    pass


class ExtractionPlanValidationError(SpriteForgeError):
    pass


class UnsafePathError(SpriteForgeError):
    pass


class UnsupportedAssetTypeError(SpriteForgeError):
    pass


class RenderError(SpriteForgeError):
    pass


class AssetCheckError(SpriteForgeError):
    pass


class BundleError(SpriteForgeError):
    pass


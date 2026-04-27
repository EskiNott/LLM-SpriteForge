# Recipe Format

Recipes are YAML or JSON files with `asset`, `palette`, `layers`, optional `animation`, and `export` blocks.

Required constraints:

- `asset.type` is one of `item_icon`, `tile`, `ui`, `fx`, `character`, or `texture`.
- `asset.name` must be a safe filename-style identifier.
- `asset.size` must fit within the project limits.
- `palette` colors are `#RRGGBB` or `#RRGGBBAA`.
- `export.path` is a safe project-relative PNG path.
- `item_icon` recipes must declare a supported visual kind such as `potion`, `coin`, `gem`, `key`, `scroll`, `sword_icon`, `shield_icon`, `pickup_icon`, or `anvil_hammer`; unsupported item kinds fail instead of silently rendering as another asset.

See `examples/recipes/red_potion.yaml`.

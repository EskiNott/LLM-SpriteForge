from __future__ import annotations

import argparse

from solollm_spriteforge import validate_recipe


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("recipe")
    args = parser.parse_args()
    recipe = validate_recipe(args.recipe)
    print(f"OK {recipe.asset.type}:{recipe.asset.name}")


if __name__ == "__main__":
    main()


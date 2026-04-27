from __future__ import annotations

import argparse

from solollm_spriteforge import render_recipe


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("recipe")
    parser.add_argument("--project-root", default=".")
    args = parser.parse_args()
    result = render_recipe(args.recipe, project_root=args.project_root)
    print(result.output_path)


if __name__ == "__main__":
    main()


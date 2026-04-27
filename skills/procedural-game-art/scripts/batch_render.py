from __future__ import annotations

import argparse
from pathlib import Path

from solollm_spriteforge import render_recipe


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("recipes_dir")
    parser.add_argument("--project-root", default=".")
    args = parser.parse_args()
    for path in sorted(Path(args.recipes_dir).glob("*.yaml")):
        print(render_recipe(path, project_root=args.project_root).output_path)


if __name__ == "__main__":
    main()


from __future__ import annotations

import argparse

from solollm_spriteforge.plans import render_plan


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("plan")
    parser.add_argument("--project-root", default=".")
    args = parser.parse_args()
    result = render_plan(args.plan, project_root=args.project_root)
    print(result.report_path)


if __name__ == "__main__":
    main()


from __future__ import annotations

import argparse

from solollm_spriteforge.plans import validate_extraction_plan


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("plan")
    args = parser.parse_args()
    plan = validate_extraction_plan(args.plan)
    print(f"OK {len(plan.elements)} elements")


if __name__ == "__main__":
    main()


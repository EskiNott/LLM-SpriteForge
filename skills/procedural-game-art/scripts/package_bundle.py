from __future__ import annotations

import argparse

from solollm_spriteforge.bundles import package_bundle


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle_root")
    parser.add_argument("--project-root", default=".")
    args = parser.parse_args()
    result = package_bundle(args.bundle_root, project_root=args.project_root)
    print(result.bundle_manifest_path)


if __name__ == "__main__":
    main()


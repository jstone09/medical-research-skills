#!/usr/bin/env python3
"""Write the medical research skill catalog used by the Grok agent."""

from __future__ import annotations

import argparse
from pathlib import Path

from skill_catalog import repo_root, write_catalog

DEFAULT_OUTPUT = Path("plugins/medical-research-agent/catalog/skills.json")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Catalog path. Defaults to plugins/medical-research-agent/catalog/skills.json",
    )
    args = parser.parse_args()
    root = repo_root()
    output = args.output or (root / DEFAULT_OUTPUT)
    if not output.is_absolute():
        output = root / output
    catalog = write_catalog(output, root)
    print(f"Wrote {catalog['skill_count']} skills to {output}")


if __name__ == "__main__":
    main()

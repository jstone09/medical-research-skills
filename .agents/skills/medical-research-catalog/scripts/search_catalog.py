#!/usr/bin/env python3
"""Search the medical research skill catalog."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()


def catalog_candidates() -> list[Path]:
    home = Path.home()
    candidates = [
        HERE.parents[3] / "catalog" / "skills.json",
        HERE.parents[1] / "catalog" / "skills.json",
        home / ".grok" / "medical-research-agent" / "skills.json",
        home / ".cursor" / "medical-research-agent" / "skills.json",
    ]
    for parent in HERE.parents:
        candidates.append(parent / "plugins" / "medical-research-agent" / "catalog" / "skills.json")
        candidates.append(parent / "catalog" / "skills.json")
    env_catalog = os.environ.get("MEDICAL_RESEARCH_CATALOG")
    if env_catalog:
        candidates.insert(0, Path(env_catalog))
    return candidates


def find_catalog(explicit: Path | None) -> Path:
    if explicit:
        return explicit
    for candidate in catalog_candidates():
        if candidate.is_file():
            return candidate
    raise SystemExit(
        "Skill catalog not found. Install the medical research agent or pass --catalog."
    )


def search_catalog(catalog: dict, query: str, limit: int = 8, category: str | None = None) -> list[dict]:
    terms = [term for term in re.split(r"\s+", query.strip().lower()) if term]
    scored: list[tuple[int, dict]] = []
    for skill in catalog.get("skills", []):
        if category and skill.get("category", "").lower() != category.lower():
            continue
        haystack = " ".join(
            [
                skill.get("id", ""),
                skill.get("name", ""),
                skill.get("folder", ""),
                skill.get("description", ""),
                skill.get("category", ""),
                skill.get("collection", ""),
            ]
        ).lower()
        if not terms:
            score = 1
        else:
            score = 0
            for term in terms:
                skill_id = skill.get("id", "").lower()
                folder = skill.get("folder", "").lower()
                if term == skill_id or term == folder:
                    score += 8
                elif term in skill_id:
                    score += 5
                elif term in haystack:
                    score += 2
            if score == 0:
                continue
        scored.append((score, skill))
    scored.sort(key=lambda item: (-item[0], item[1]["id"]))
    return [skill for _, skill in scored[: max(1, limit)]]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="", help="Words to match against skill names and descriptions")
    parser.add_argument("--catalog", type=Path, default=None)
    parser.add_argument("--category", default=None)
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    catalog = json.loads(find_catalog(args.catalog).read_text(encoding="utf-8"))
    matches = search_catalog(catalog, args.query, limit=args.limit, category=args.category)
    if args.json:
        json.dump(matches, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
        return
    if not matches:
        print("No matching skills.")
        return
    for skill in matches:
        print(f"{skill['id']}\t{skill['category']}\t{skill['path']}")
        print(f"  {skill['description']}")


if __name__ == "__main__":
    main()

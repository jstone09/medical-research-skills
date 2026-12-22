"""Build and search the medical research skill catalog."""

from __future__ import annotations

import json
import re
from pathlib import Path

COLLECTIONS = (
    ("awesome-med-research-skills", "awesome"),
    ("scientific-skills", "scientific"),
)

SKIP_DIR_NAMES = {"node_modules", ".git", ".venv", "venv", "__pycache__"}
SLUG_RE = re.compile(r"[^a-z0-9]+")
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.DOTALL)


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def slugify(value: str) -> str:
    slug = SLUG_RE.sub("-", value.strip().lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug[:64].strip("-") or "skill"


def parse_frontmatter(text: str) -> dict[str, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}
    fields: dict[str, str] = {}
    key = None
    chunks: list[str] = []
    for raw_line in match.group(1).splitlines():
        if key and (raw_line.startswith(" ") or raw_line.startswith("\t")):
            chunks.append(raw_line.strip())
            continue
        if key:
            fields[key] = " ".join(chunks).strip().strip("\"'")
            key = None
            chunks = []
        if ":" not in raw_line:
            continue
        name, value = raw_line.split(":", 1)
        key = name.strip()
        chunks = [value.strip()]
    if key:
        fields[key] = " ".join(chunks).strip().strip("\"'")
    return fields


def iter_skill_dirs(root: Path) -> list[tuple[str, str, Path]]:
    found: list[tuple[str, str, Path]] = []
    for collection_dir, collection in COLLECTIONS:
        base = root / collection_dir
        if not base.is_dir():
            continue
        for skill_md in sorted(base.rglob("SKILL.md")):
            if any(part in SKIP_DIR_NAMES for part in skill_md.parts):
                continue
            skill_dir = skill_md.parent
            try:
                relative = skill_dir.relative_to(base)
            except ValueError:
                continue
            if len(relative.parts) < 2:
                continue
            category = relative.parts[0]
            found.append((collection, category, skill_dir))
    auditor = root / "skill-auditor" / "SKILL.md"
    if auditor.is_file():
        found.append(("auditor", "Skill Audit", auditor.parent))
    return found


def _unique_id(base: str, used: set[str], collection: str) -> str:
    candidate = base
    if candidate in used:
        candidate = slugify(f"{collection}-{base}")
    suffix = 2
    while candidate in used:
        trimmed = base[: max(1, 60 - len(str(suffix)))]
        candidate = slugify(f"{collection}-{trimmed}-{suffix}")
        suffix += 1
    used.add(candidate)
    return candidate


def build_catalog(root: Path | None = None) -> dict:
    root = root or repo_root()
    used: set[str] = set()
    skills: list[dict] = []
    # Curated awesome skills win an unqualified id when folder names collide.
    ordered = sorted(
        iter_skill_dirs(root),
        key=lambda item: (0 if item[0] == "awesome" else 1, item[0], item[1], item[2].name),
    )
    for collection, category, skill_dir in ordered:
        text = (skill_dir / "SKILL.md").read_text(encoding="utf-8", errors="replace")
        meta = parse_frontmatter(text)
        folder = skill_dir.name
        declared = meta.get("name") or folder
        base_id = slugify(declared) or slugify(folder)
        skill_id = _unique_id(base_id, used, collection)
        description = meta.get("description") or ""
        relative = skill_dir.relative_to(root).as_posix()
        skills.append(
            {
                "id": skill_id,
                "name": declared,
                "folder": folder,
                "description": description,
                "category": category,
                "collection": collection,
                "path": relative,
                "skill_md": f"{relative}/SKILL.md",
            }
        )
    skills.sort(key=lambda item: (item["category"], item["id"]))
    categories = sorted({item["category"] for item in skills})
    return {
        "version": 1,
        "skill_count": len(skills),
        "categories": categories,
        "skills": skills,
    }


def write_catalog(destination: Path, root: Path | None = None) -> dict:
    catalog = build_catalog(root)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return catalog


def load_catalog(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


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
                if term == skill.get("id", "").lower() or term == skill.get("folder", "").lower():
                    score += 8
                elif term in skill.get("id", "").lower():
                    score += 5
                elif term in haystack:
                    score += 2
            if score == 0:
                continue
        scored.append((score, skill))
    scored.sort(key=lambda item: (-item[0], item[1]["id"]))
    return [skill for _, skill in scored[: max(1, limit)]]

#!/usr/bin/env python3
"""Install the medical research agent and skill library for Grok, Grok Bot, and Grok Build."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from skill_catalog import SKIP_DIR_NAMES, build_catalog, load_catalog, repo_root, write_catalog

PLUGIN_NAME = "medical-research-agent"
AGENT_FILE = "medical-research-agent.md"
LIBRARY_MARKER = ".medical-research-skills-install"


def log(message: str) -> None:
    print(message)


def copy_tree(source: Path, destination: Path, dry_run: bool) -> None:
    if dry_run:
        log(f"  [dry-run] copy {source} -> {destination}")
        return
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(
        source,
        destination,
        ignore=shutil.ignore_patterns(*SKIP_DIR_NAMES, "*.pyc"),
    )


def rewrite_skill_name(skill_md: Path, skill_id: str, dry_run: bool) -> None:
    if dry_run:
        return
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        return
    lines = text.splitlines()
    changed = False
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            break
        if line.startswith("name:"):
            lines[index] = f"name: {skill_id}"
            changed = True
            break
    if not changed or dry_run:
        return
    skill_md.write_text("\n".join(lines) + ("\n" if text.endswith("\n") else ""), encoding="utf-8")


def install_skills(root: Path, catalog: dict, destinations: list[Path], force: bool, dry_run: bool) -> tuple[int, int]:
    installed = 0
    skipped = 0
    for skill in catalog["skills"]:
        source = root / skill["path"]
        for destination_root in destinations:
            target = destination_root / skill["id"]
            if target.exists() and not force:
                skipped += 1
                continue
            if not dry_run:
                destination_root.mkdir(parents=True, exist_ok=True)
            copy_tree(source, target, dry_run)
            rewrite_skill_name(target / "SKILL.md", skill["id"], dry_run)
            installed += 1
    return installed, skipped


def install_plugin(root: Path, destinations: list[Path], dry_run: bool) -> None:
    source = root / "plugins" / PLUGIN_NAME
    for destination_root in destinations:
        target = destination_root / PLUGIN_NAME
        copy_tree(source, target, dry_run)
        log(f"  plugin: {target}")


def install_agent(root: Path, destinations: list[Path], dry_run: bool) -> None:
    source = root / "plugins" / PLUGIN_NAME / "agents" / AGENT_FILE
    for destination in destinations:
        target = destination / AGENT_FILE
        if dry_run:
            log(f"  [dry-run] agent {target}")
            continue
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        log(f"  agent: {target}")


def install_router_skills(root: Path, destinations: list[Path], dry_run: bool) -> None:
    skills_root = root / "plugins" / PLUGIN_NAME / "skills"
    for skill_dir in sorted(path for path in skills_root.iterdir() if (path / "SKILL.md").is_file()):
        for destination_root in destinations:
            copy_tree(skill_dir, destination_root / skill_dir.name, dry_run)


def write_runtime_files(home: Path, root: Path, catalog_path: Path, dry_run: bool) -> None:
    payload = {
        "library_root": str(root),
        "catalog": str(catalog_path),
    }
    for directory in (
        home / ".grok" / "medical-research-agent",
        home / ".cursor" / "medical-research-agent",
    ):
        if dry_run:
            log(f"  [dry-run] config {directory}")
            continue
        directory.mkdir(parents=True, exist_ok=True)
        shutil.copy2(catalog_path, directory / "skills.json")
        (directory / "config.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def library_destination_error(root: Path, destination: Path) -> str | None:
    source = root.resolve()
    target = destination.expanduser().resolve()
    if target == source:
        return None
    if _is_relative_to(target, source) or _is_relative_to(source, target):
        return f"Refusing to copy the library onto an overlapping path: {target}"
    if not target.exists():
        return None
    if not target.is_dir():
        return f"Refusing to replace a non-directory library destination: {target}"
    marker = target / LIBRARY_MARKER
    looks_like_library = (target / "scientific-skills").is_dir() and (target / "plugins" / PLUGIN_NAME).is_dir()
    if marker.is_file() or looks_like_library:
        return None
    return (
        f"Refusing to delete existing directory {target}. "
        "Choose an empty path, or a previous medical research skills install."
    )


def copy_library(root: Path, destination: Path, dry_run: bool, force: bool) -> None:
    problem = library_destination_error(root, destination)
    if problem:
        raise SystemExit(problem)
    source = root.resolve()
    target = destination.expanduser().resolve()
    if target == source:
        log(f"  library already at {target}")
        return
    if target.exists() and not force:
        log(f"  library already installed at {target}; pass --force to replace it")
        return
    if dry_run:
        log(f"  [dry-run] library {source} -> {target}")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(
        source,
        target,
        ignore=shutil.ignore_patterns(".git", *SKIP_DIR_NAMES, "*.pyc"),
    )
    (target / LIBRARY_MARKER).write_text("medical-research-skills\n", encoding="utf-8")
    log(f"  library: {target}")


def destinations_for(target: str, home: Path, project: Path | None) -> dict[str, list[Path]]:
    skill_dirs: list[Path] = []
    agent_dirs: list[Path] = []
    plugin_dirs: list[Path] = []
    if target in {"grok-build", "all"}:
        skill_dirs.extend(
            [
                home / ".grok" / "skills",
                home / ".agents" / "skills",
                home / ".cursor" / "skills",
            ]
        )
        agent_dirs.extend(
            [
                home / ".grok" / "agents",
                home / ".cursor" / "agents",
                home / ".claude" / "agents",
            ]
        )
        plugin_dirs.extend(
            [
                home / ".grok" / "plugins",
                home / ".cursor" / "plugins" / "local",
            ]
        )
        if project:
            skill_dirs.extend(
                [
                    project / ".grok" / "skills",
                    project / ".agents" / "skills",
                    project / ".cursor" / "skills",
                ]
            )
            agent_dirs.extend(
                [
                    project / ".grok" / "agents",
                    project / ".cursor" / "agents",
                ]
            )
    if target in {"grok-bot", "all"}:
        # Grok Bot shares a cloud computer. These paths are used when the installer
        # runs on that computer; the setup prompt covers the chat-only path.
        skill_dirs.append(home / ".grok" / "skills")
        agent_dirs.append(home / ".grok" / "agents")
    # Grok chat has no local skill directory. Its export is written separately.
    unique_skills = list(dict.fromkeys(skill_dirs))
    unique_agents = list(dict.fromkeys(agent_dirs))
    unique_plugins = list(dict.fromkeys(plugin_dirs))
    return {"skills": unique_skills, "agents": unique_agents, "plugins": unique_plugins}


def export_grok_chat(root: Path, destination: Path, dry_run: bool) -> None:
    source = root / "grok" / "chat"
    if dry_run:
        log(f"  [dry-run] export Grok chat files to {destination}")
        return
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination)
    log(f"  Grok chat export: {destination}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target",
        choices=("grok", "grok-bot", "grok-build", "all"),
        default="all",
        help="grok writes the chat export. grok-bot and grok-build install local agent files.",
    )
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--project", type=Path, default=None, help="Also install project-level Grok Build files")
    parser.add_argument("--library-dest", type=Path, default=None, help="Copy the skill library to this directory")
    parser.add_argument("--force", action="store_true", help="Replace skills that are already installed")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-library-skills", action="store_true", help="Install the agent and router only")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = repo_root()
    catalog_path = root / "plugins" / PLUGIN_NAME / "catalog" / "skills.json"
    if args.dry_run:
        catalog = load_catalog(catalog_path) if catalog_path.is_file() else build_catalog(root)
    else:
        catalog = write_catalog(catalog_path, root)
    home = args.home.expanduser()
    project = args.project.expanduser().resolve() if args.project else None
    target = "grok" if args.target == "grok" else args.target

    log(f"Medical research skills: {catalog['skill_count']}")
    if target == "grok":
        export_grok_chat(root, home / "medical-research-agent" / "grok-chat", args.dry_run)
        log("Paste grok/chat/AGENT.md into a Grok custom agent, then add the skill files.")
        return

    paths = destinations_for(target if target != "all" else "all", home, project)
    if args.library_dest:
        copy_library(root, args.library_dest.expanduser(), args.dry_run, args.force)

    if target in {"grok-bot", "all"}:
        bot_library = args.library_dest.expanduser() if args.library_dest else home / "medical-research-skills"
        if not args.library_dest:
            copy_library(root, bot_library, args.dry_run, args.force)
        setup = root / "grok" / "bot" / "SETUP.md"
        if not args.dry_run:
            out = home / "medical-research-agent"
            out.mkdir(parents=True, exist_ok=True)
            shutil.copy2(setup, out / "GROK_BOT_SETUP.md")
            log(f"  Grok Bot setup: {out / 'GROK_BOT_SETUP.md'}")

    if target in {"grok-build", "all"}:
        install_plugin(root, paths["plugins"], args.dry_run)
        install_agent(root, paths["agents"], args.dry_run)

    install_router_skills(root, paths["skills"], args.dry_run)
    if not args.skip_library_skills and target in {"grok-build", "grok-bot", "all"}:
        installed, skipped = install_skills(root, catalog, paths["skills"], args.force, args.dry_run)
        log(f"  library skill copies: {installed} written, {skipped} skipped")

    write_runtime_files(home, root, catalog_path, args.dry_run)

    if target in {"grok", "all"}:
        export_grok_chat(root, home / "medical-research-agent" / "grok-chat", args.dry_run)

    if target in {"grok-bot", "all"}:
        log("Done. Send grok/bot/SETUP.md to a new Grok Bot, and start a new Grok Build session if that target was installed.")
    else:
        log("Done. Start a new Grok Build session and ask for the medical research agent.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)

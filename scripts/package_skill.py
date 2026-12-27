#!/usr/bin/env python3
"""Install the skill into a new folder or build a reproducible ZIP archive."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

try:
    from .check_secrets import scan_file
except ImportError:
    from check_secrets import scan_file

ROOT = Path(__file__).resolve().parents[1]
NAME = "telegram-bot-builder"
PLUGIN_VERSION = "0.1.0"
PLUGIN_DESCRIPTION = "Plan, build, test, and deploy Telegram bot and client API projects."
PLUGIN_README = """# Telegram Bot Builder plugin

This plugin packages the Telegram Bot Builder skill for Codex and Claude Code. It helps an agent plan Bot API and client API projects, check current official documentation, route to the right references and starter, implement features, and report real test results. It does not include a bot token or require a plugin-host account credential.

The skill and its lazy-loaded references are under `skills/telegram-bot-builder/`. Invoke the skill from your installed plugin using your host's skill picker. For plain skill installation, use the canonical `SKILL.md` and package script in the repository. Bot tokens, provider keys, and client sessions belong in the generated project's local `.env` or the deployment host's secret store, never in the plugin or chat.
"""
MANIFEST = "scripts/skill-files.txt"
INCLUDE = ("SKILL.md", "README.md", "ARCHITECTURE.md", "LICENSE", "requirements-research.txt",
           "agents", "evals", "examples", "references", "scripts", "templates", "RESEARCH")


def tracked_files() -> list[str]:
    # Include new repository files whether or not a maintainer has staged them.
    # The include allowlist below still keeps local graph outputs and unrelated
    # workspace artifacts out of every generated package.
    result = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *INCLUDE], cwd=ROOT,
                            check=True, capture_output=True)
    return sorted(set(result.stdout.decode().strip("\0").split("\0")) | {MANIFEST})


def sources(prefix: str = "") -> dict[Path, Path]:
    """Use the same explicit allowlist for builds, installations and bot generation."""
    result = {}
    manifest = ROOT / MANIFEST
    if manifest.is_symlink() or not manifest.resolve().is_relative_to(ROOT):
        raise ValueError("Unsafe manifest path")
    for name in manifest.read_text(encoding="utf-8").splitlines():
        path = Path(name)
        if (not path.parts or path.parts[0] not in INCLUDE or ".." in path.parts
                or path.as_posix() != name or "\\" in name or ":" in name
                or any(part.startswith(".") and part not in {".env.example", ".gitignore", ".dockerignore"}
                       for part in path.parts)
                or path.suffix.lower() in {".session", ".sqlite3", ".db", ".pem", ".key", ".pyc"}):
            raise ValueError(f"Unsafe package entry {name!r}")
        if prefix and not name.startswith(prefix + "/"):
            continue
        src = ROOT
        for part in path.parts:
            src = src / part
            if src.is_symlink() or src.is_junction():
                raise ValueError(f"Refusing linked package entry {name}")
        if not src.is_file():
            raise ValueError(f"Missing package entry {name}")
        if scan_file(src):
            raise ValueError(f"Possible credential in {name}. Remove it before copying.")
        result[path.relative_to(prefix)] = src
    if not result:
        raise ValueError(f"No packaged files for {prefix!r}")
    return result


def copy_files(target: Path, files: dict[Path, Path]) -> None:
    target.mkdir(parents=True, exist_ok=False)
    try:
        for relative, src in files.items():
            dest = target / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
    except Exception:
        shutil.rmtree(target)
        raise


def archive(target: Path) -> None:
    files = sources()
    target.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(target, "x") as package:
        for relative, src in files.items():
            info = ZipInfo(f"{NAME}/{relative.as_posix()}")
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            package.writestr(info, src.read_bytes().replace(b"\r\n", b"\n"), compress_type=ZIP_DEFLATED)


def build_plugin(target: Path, kind: str) -> None:
    """Build a self-contained, current-format plugin around the canonical skill."""
    if kind not in {"codex", "claude"}:
        raise ValueError("Plugin kind must be codex or claude")
    target = target.expanduser().absolute()
    skill_dir = target / "skills" / NAME
    manifest = (
        {
            "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            "name": NAME,
            "version": PLUGIN_VERSION,
            "description": PLUGIN_DESCRIPTION,
            "repository": "https://github.com/Pyrexus/tg-bot-skills",
            "license": "GPL-3.0-only",
        }
        if kind == "codex"
        else {
            "name": NAME,
            "version": PLUGIN_VERSION,
            "description": PLUGIN_DESCRIPTION,
            "author": {"name": "Pyrexus", "url": "https://github.com/Pyrexus"},
            "homepage": "https://github.com/Pyrexus/tg-bot-skills",
            "repository": "https://github.com/Pyrexus/tg-bot-skills",
            "license": "GPL-3.0-only",
        }
    )
    manifest_path = target / ("plugin.json" if kind == "codex" else ".claude-plugin/plugin.json")
    target.mkdir(parents=True, exist_ok=False)
    try:
        copy_files(skill_dir, sources())
        (target / "README.md").write_text(PLUGIN_README, encoding="utf-8", newline="\n")
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    except Exception:
        shutil.rmtree(target)
        raise


def build_codex_marketplace(target: Path) -> None:
    """Build a local Codex marketplace that can be added with its CLI."""
    target = target.expanduser().absolute()
    target.mkdir(parents=True, exist_ok=False)
    try:
        build_plugin(target / "plugins" / NAME, "codex")
        marketplace = {
            "name": NAME,
            "plugins": [{
                "name": NAME,
                "source": {"source": "local", "path": f"./plugins/{NAME}"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Developer tools",
                "interface": {"displayName": "Telegram Bot Builder"},
            }],
        }
        catalog = target / ".agents" / "plugins" / "marketplace.json"
        catalog.parent.mkdir(parents=True, exist_ok=True)
        catalog.write_text(json.dumps(marketplace, indent=2) + "\n", encoding="utf-8", newline="\n")
    except Exception:
        shutil.rmtree(target)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--install", type=Path, help="parent skills directory")
    action.add_argument("--zip", type=Path, help="new ZIP path")
    action.add_argument("--codex-plugin", type=Path, help="new portable Codex plugin directory")
    action.add_argument("--codex-marketplace", type=Path, help="new local Codex marketplace directory")
    action.add_argument("--claude-plugin", type=Path, help="new Claude Code plugin directory")
    action.add_argument("--refresh", action="store_true", help="maintainers only, rebuild file list from Git index")
    args = parser.parse_args()
    try:
        if args.refresh:
            target = ROOT / MANIFEST
            target.write_text("\n".join(tracked_files()) + "\n", encoding="utf-8", newline="\n")
            sources()
        elif args.install:
            target = args.install.expanduser().resolve() / NAME
            copy_files(target, sources())
        elif args.codex_plugin:
            target = args.codex_plugin
            build_plugin(target, "codex")
        elif args.codex_marketplace:
            target = args.codex_marketplace
            build_codex_marketplace(target)
        elif args.claude_plugin:
            target = args.claude_plugin
            build_plugin(target, "claude")
        else:
            target = args.zip.expanduser().absolute()
            archive(target)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"Packaging failed. {exc}", file=sys.stderr)
        return 1
    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

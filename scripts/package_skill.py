#!/usr/bin/env python3
"""Install the skill into a new folder or build a reproducible ZIP archive."""

from __future__ import annotations

import argparse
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
MANIFEST = "scripts/skill-files.txt"
INCLUDE = ("SKILL.md", "ARCHITECTURE.md", "LICENSE", "requirements-research.txt",
           "agents", "evals", "examples", "references", "scripts", "templates", "RESEARCH")


def tracked_files() -> list[str]:
    result = subprocess.run(["git", "ls-files", "-z", "--", *INCLUDE], cwd=ROOT,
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--install", type=Path, help="parent skills directory")
    action.add_argument("--zip", type=Path, help="new ZIP path")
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

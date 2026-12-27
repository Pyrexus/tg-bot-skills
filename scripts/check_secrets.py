#!/usr/bin/env python3
"""Check text files for common hard-coded credentials before commit."""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", ".pytest_cache", ".venv", "venv", "node_modules", "__pycache__", "dist", "target", ".tgcloud"}
TEXT_SUFFIXES = {".py", ".js", ".ts", ".tsx", ".jsx", ".json", ".jsonc", ".toml", ".md", ".txt", ".yml", ".yaml", ".env"}
PATTERNS = (
    ("Telegram bot token", re.compile(r"\b\d{6,}:[A-Za-z0-9_-]{20,}\b")),
    ("GitHub personal access token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{36,}\b")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
)


def scan_file(path: Path) -> list[str]:
    try:
        content = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    findings: list[str] = []
    for line_number, line in enumerate(content.splitlines(), start=1):
        for label, pattern in PATTERNS:
            if pattern.search(line):
                findings.append(f"{path}:{line_number}: possible {label}")
    return findings


def scan_tree(root: Path) -> list[str]:
    findings: list[str] = []
    try:
        listing = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard"],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        listing = None
    paths = (
        [root / relative for relative in listing.stdout.splitlines()]
        if listing is not None and listing.returncode == 0
        else list(root.rglob("*"))
    )
    for path in paths:
        if not path.is_file() or any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {"Dockerfile", ".gitignore"}:
            continue
        findings.extend(scan_file(path))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args(argv)
    findings = scan_tree(args.root.resolve())
    if findings:
        print("Possible credentials found. Review these locations without printing secret values:")
        print("\n".join(findings))
        return 1
    print("No common hard-coded credentials found in scanned text files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

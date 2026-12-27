#!/usr/bin/env python3
"""Compare Telegram's latest Bot API changelog version with the checked-in snapshot."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CHANGELOG_URL = "https://core.telegram.org/bots/api-changelog.md"
SNAPSHOT = ROOT / "RESEARCH" / "bot_api_coverage.json"
VERSION_PATTERN = re.compile(r"\*\*Bot API\s+([0-9]+(?:\.[0-9]+)+)\.?\*\*")


def version_key(version: str) -> tuple[int, ...]:
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", version):
        raise ValueError(f"Invalid Bot API version {version!r}")
    return tuple(int(part) for part in version.split("."))


def newest_version(changelog: str) -> str:
    versions = VERSION_PATTERN.findall(changelog)
    if not versions:
        raise ValueError("No numbered Bot API releases were found in the official changelog")
    return max(versions, key=version_key)


def check_versions(current: str, snapshot: str) -> tuple[bool, str]:
    current_key, snapshot_key = version_key(current), version_key(snapshot)
    if current_key > snapshot_key:
        return False, f"Telegram Bot API {current} is newer than the checked-in {snapshot} snapshot. Refresh research and review affected starters."
    if current_key < snapshot_key:
        return False, f"Official changelog reports {current}, older than repository snapshot {snapshot}. Verify source parsing or the snapshot before release."
    return True, f"Telegram Bot API snapshot is current at {snapshot}."


def main() -> int:
    try:
        response = requests.get(CHANGELOG_URL, timeout=30)
        response.raise_for_status()
        latest = newest_version(response.text)
        recorded = json.loads(SNAPSHOT.read_text(encoding="utf-8"))["bot_api_version"]
        current, message = check_versions(latest, recorded)
    except (requests.RequestException, OSError, KeyError, ValueError, json.JSONDecodeError) as exc:
        print(f"Bot API version check failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(message)
    return 0 if current else 1


if __name__ == "__main__":
    raise SystemExit(main())

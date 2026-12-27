#!/usr/bin/env python3
"""Collect reproducible GitHub metadata for the library research matrix."""

from __future__ import annotations

import json
import os
import time
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import requests

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "telegram_libraries.txt"
OUT_JSON = ROOT / "RESEARCH" / "library_metadata.json"
API = "https://api.github.com"


def github_path(url: str) -> str | None:
    parsed = urlparse(url)
    if parsed.netloc.lower() not in {"github.com", "www.github.com"}:
        return None
    parts = [part for part in parsed.path.split("/") if part]
    return "/".join(parts[:2]) if len(parts) >= 2 else None


def get_json(url: str) -> tuple[dict | list | None, str | None]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "tg-bot-skills-research"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    response = requests.get(url, headers=headers, timeout=30)
    if response.status_code >= 400:
        return None, f"HTTP {response.status_code}: {response.text[:160]}"
    return response.json(), None


def main() -> None:
    entries: list[dict[str, str]] = []
    text = INPUT.read_text(encoding="utf-8")
    start = text.find("TELEGRAM BOT AND CLIENT LIBRARIES")
    stop = text.find("tg official link", start + 1)
    section = text[start:stop if stop >= 0 else None] if start >= 0 else text
    for line in section.splitlines():
        if "http" not in line:
            continue
        url = line[line.find("http"):].split()[0].rstrip(")")
        path = github_path(url)
        row: dict[str, str] = {"source_url": url}
        if not path:
            row.update({"provider": "non-GitHub", "status": "manual review required"})
            entries.append(row)
            continue
        repo, repo_error = get_json(f"{API}/repos/{path}")
        row["provider"] = "GitHub"
        row["repo"] = path
        if repo_error:
            row["api_error"] = repo_error
            row.update({"latest_release": "unverified", "last_commit": "unverified", "license": "unverified"})
            entries.append(row)
            continue
        if isinstance(repo, dict):
            row.update({
                "name": repo.get("full_name", path),
                "stars": str(repo.get("stargazers_count", "")),
                "last_push": repo.get("pushed_at", ""),
                "license": (repo.get("license") or {}).get("spdx_id", "unverified"),
                "archived": str(repo.get("archived", False)),
            })
        release, _ = get_json(f"{API}/repos/{path}/releases/latest")
        if isinstance(release, dict):
            row.update({"latest_release": release.get("tag_name", ""), "release_date": release.get("published_at", "")})
        else:
            row.update({"latest_release": "no GitHub release tag", "release_date": ""})
        commits, _ = get_json(f"{API}/repos/{path}/commits?per_page=1")
        if isinstance(commits, list) and commits:
            row["last_commit"] = commits[0].get("sha", "")[:12]
            row["last_commit_date"] = commits[0].get("commit", {}).get("author", {}).get("date", "")
        else:
            row["last_commit"] = "unverified"
        entries.append(row)
        time.sleep(0.15)

    payload = {"collected_on": str(date.today()), "source": API, "entries": entries}
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"collected {len(entries)} library entries")


if __name__ == "__main__":
    main()

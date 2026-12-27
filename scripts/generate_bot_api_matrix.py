#!/usr/bin/env python3
"""Refresh the Bot API method/type/update inventory from Telegram's docs.

The script intentionally uses the official Markdown indexes and changelog.
It does not infer a version for an item that the changelog does not mention.
"""

from __future__ import annotations

import json
import re
import csv
from datetime import date
from pathlib import Path
from urllib.parse import urljoin

import requests

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "RESEARCH" / "bot_api_coverage.json"
OUT_MD = ROOT / "RESEARCH" / "bot_api_coverage.md"
OUT_CSV = ROOT / "RESEARCH" / "bot_api_library_support.csv"
SUPPORT_JSON = ROOT / "RESEARCH" / "library_support_evidence.json"
BASE = "https://core.telegram.org"
API_INDEX = f"{BASE}/bots/api.md"
TYPES_INDEX = f"{BASE}/bots/api/types.md"
CHANGELOG = f"{BASE}/bots/api-changelog.md"
UPDATE_PAGE = f"{BASE}/bots/api/types/update.md"


def fetch(url: str) -> str:
    response = requests.get(url, timeout=45)
    response.raise_for_status()
    return response.text


def ordered_unique(items: list[tuple[str, str]]) -> list[tuple[str, str]]:
    seen: set[str] = set()
    result: list[tuple[str, str]] = []
    for name, slug in items:
        if slug not in seen:
            seen.add(slug)
            result.append((name, slug))
    return result


def linked_items(markdown: str, kind: str) -> list[tuple[str, str]]:
    pattern = rf"\[([^\]]+)\]\(/bots/api/{kind}/([^/#)]+)\.md\)"
    pairs = [(re.sub(r"\s+", " ", name).strip(), slug) for name, slug in re.findall(pattern, markdown)]
    return ordered_unique(pairs)


def changelog_versions(markdown: str) -> dict[str, str]:
    """Map linked method/type slugs to the Bot API release that mentions them."""
    version_re = re.compile(r"\*\*Bot API\s+([0-9]+(?:\.[0-9]+)*)\*\*")
    version_matches = list(version_re.finditer(markdown))
    result: dict[str, str] = {}
    for index, match in enumerate(version_matches):
        start = match.end()
        end = version_matches[index + 1].start() if index + 1 < len(version_matches) else len(markdown)
        section = markdown[start:end]
        for kind, slug in re.findall(r"/bots/api/(methods|types)/([^/#)]+)\.md", section):
            result[f"{kind}:{slug}"] = match.group(1)
    return result


def update_fields(markdown: str) -> list[tuple[str, str]]:
    """Extract current Update fields from the official table."""
    fields: list[tuple[str, str]] = []
    in_table = False
    for line in markdown.splitlines():
        if line.startswith("|Field|"):
            in_table = True
            continue
        if in_table and line.startswith("|---"):
            continue
        if in_table and not line.startswith("|"):
            if fields:
                break
            continue
        if in_table:
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) >= 2 and cells[0] and cells[0] != "Field":
                fields.append((cells[0], cells[1]))
    return fields


def update_field_versions(markdown: str) -> dict[str, str]:
    """Extract directly documented introduction versions for Update fields."""
    result: dict[str, str] = {}
    version_re = re.compile(r"\*\*Bot API\s+([0-9]+(?:\.[0-9]+)*)\*\*")
    version_matches = list(version_re.finditer(markdown))
    for index, match in enumerate(version_matches):
        start = match.end()
        end = version_matches[index + 1].start() if index + 1 < len(version_matches) else len(markdown)
        section = markdown[start:end]
        for field in re.findall(r"Added the field \*([^*]+)\* to the class \[Update\]", section, re.IGNORECASE):
            result[field] = match.group(1)
    return result


def main() -> None:
    api = fetch(API_INDEX)
    types = fetch(TYPES_INDEX)
    changelog = fetch(CHANGELOG)
    update = fetch(UPDATE_PAGE)
    versions = changelog_versions(changelog)
    update_versions = update_field_versions(changelog)

    methods = linked_items(api, "methods")
    all_types = ordered_unique(linked_items(api, "types") + linked_items(types, "types"))
    rows: list[dict[str, str]] = []
    for name, slug in methods:
        rows.append({
            "category": "method",
            "name": name,
            "slug": slug,
            "introduced_version": versions.get(f"methods:{slug}", "unresolved from changelog"),
            "source": f"{BASE}/bots/api/methods/{slug}.md",
        })
    for name, slug in all_types:
        rows.append({
            "category": "type",
            "name": name,
            "slug": slug,
            "introduced_version": versions.get(f"types:{slug}", "unresolved from changelog"),
            "source": f"{BASE}/bots/api/types/{slug}.md",
        })
    for field, field_type in update_fields(update):
        rows.append({
            "category": "update_field",
            "name": field,
            "slug": field,
            "introduced_version": "unresolved from changelog",
            "source": f"{BASE}/bots/api/types/update.md",
            "field_type": field_type,
            "introduced_version": update_versions.get(field, "unresolved from changelog"),
        })

    support_evidence = json.loads(SUPPORT_JSON.read_text(encoding="utf-8"))
    library_support: dict[str, dict[str, str]] = {}
    for library in support_evidence["libraries"]:
        library_support[library["id"]] = library

    for row in rows:
        support: dict[str, str] = {}
        for library_id, evidence in library_support.items():
            if evidence["mode"] == "MTProto/client":
                status = "not applicable"
            elif evidence.get("bot_api_version") == "unverified":
                status = "unverified"
            elif row["introduced_version"] == "unresolved from changelog":
                status = "item version unresolved"
            else:
                current = tuple(int(part) for part in evidence["bot_api_version"].split("."))
                introduced = tuple(int(part) for part in row["introduced_version"].split("."))
                status = "within upstream version claim" if introduced <= current else "outside upstream version claim"
            support[library_id] = status
        row["library_support"] = support

    payload = {
        "generated_on": str(date.today()),
        "bot_api_source": API_INDEX,
        "types_source": TYPES_INDEX,
        "changelog_source": CHANGELOG,
        "support_source": "RESEARCH/library_support_evidence.json",
        "counts": {
            "methods": len(methods),
            "types": len(all_types),
            "update_fields": len(update_fields(update)),
        },
        "rows": rows,
        "notes": [
            "Version is assigned only when the official changelog links the item in a Bot API release section.",
            "Unresolved items predate the changelog evidence or are fields whose introduction is described without a direct link.",
            "Library support is maintained separately in library_matrix.md and must be evidenced per release.",
        ],
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        "# Bot API coverage snapshot",
        "",
        f"Generated on **{payload['generated_on']}** from the official Markdown pages.",
        "",
        f"Counts: **{len(methods)} methods**, **{len(all_types)} types**, **{len(update_fields(update))} update fields**.",
        "",
        "The generator records every current item in the official indexes. `unresolved from changelog` is deliberate and means the release introduction could not be proved from a directly linked changelog entry.",
        "",
        "| Category | Name | Introduced Bot API | Source |",
        "|---|---|---|---|",
    ]
    for row in rows:
        lines.append(f"| {row['category']} | `{row['name']}` | {row['introduced_version']} | [{row['slug']}]({row['source']}) |")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as handle:
        fieldnames = ["category", "name", "introduced_version"] + list(library_support)
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "category": row["category"],
                "name": row["name"],
                "introduced_version": row["introduced_version"],
                **row["library_support"],
            })
    print(json.dumps(payload["counts"]))


if __name__ == "__main__":
    main()

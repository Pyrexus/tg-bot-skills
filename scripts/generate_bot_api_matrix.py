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

import requests

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "RESEARCH" / "bot_api_coverage.json"
OUT_MD = ROOT / "RESEARCH" / "bot_api_coverage.md"
OUT_CSV = ROOT / "RESEARCH" / "bot_api_library_support.csv"
SUPPORT_JSON = ROOT / "RESEARCH" / "library_support_evidence.json"
BASE = "https://core.telegram.org"
API_INDEX = f"{BASE}/bots/api.md"
TYPES_INDEX = f"{BASE}/bots/api/types.md"
RICH_INDEX = f"{BASE}/bots/api/rich-messages.md"
HTML_SPEC = f"{BASE}/bots/api"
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
    """Use identifier links only. The first mention is often prose like 'webhooks'."""
    pattern = rf"\[([^\]]+)\]\(/bots/api/{kind}/([^/#)]+)\.md\)"
    links = re.findall(pattern, markdown)
    names = {}
    for name, slug in links:
        name = name.strip("*\x60 ")
        if name.lower() == slug and name[0].isupper() == (kind == "types"):
            names[slug] = name
    missing = {slug for _, slug in links} - names.keys()
    if missing:
        raise ValueError(f"No canonical label for {kind}: {sorted(missing)}")
    return ordered_unique([(names[slug], slug) for _, slug in links])


def verify_inventory(html: str, methods: list[tuple[str, str]], types: list[tuple[str, str]]) -> None:
    """Fail closed on index drift, including a missing supplemental Markdown index."""
    headings = set(re.findall(r"<h4>.*?</a>([A-Za-z][A-Za-z0-9]+)</h4>", html))
    inventory = {name for name, _ in methods + types}
    if not headings or not methods or not types or headings != inventory:
        raise ValueError(f"Official indexes differ: HTML only {sorted(headings - inventory)}, "
                         f"Markdown only {sorted(inventory - headings)}")


def releases(markdown: str):
    """Respect dated headings so unnumbered updates never inherit an adjacent release."""
    for dated in re.split(r"(?m)^####\s+", markdown):
        for match in re.finditer(r"\*\*Bot API\s+(\d+(?:\.\d+)+)\.?\*\*(.*?)(?=\*\*Bot API\s+|\Z)", dated, re.S):
            yield match.group(1), match.group(2)


def changelog_versions(markdown: str) -> dict[str, str]:
    """Match new identifiers, excluding incidental references and changed parameters."""
    link = r"\[([A-Za-z0-9]+)\]\(/bots/api/(methods|types)/([a-z0-9]+)\.md\)"
    # Restrict the match to the introduced list. Later links on the same line
    # usually describe pre-existing return types or affected methods.
    item = r"\[[A-Za-z0-9]+\]\(/bots/api(?:/(?:methods|types)/[a-z0-9]+\.md|\.md#[a-z0-9]+)\)"
    group = rf"{item}(?:(?:, (?:and )?| and | or ){item})*"
    addition = re.compile(
        r"(?:\b(?:added (?:a |the )?(?:new )?|new |split out the )(?:methods?|class(?:es)?|types?|objects?|errors)"
        r"(?: for [\w ]+)?:?,?|renamed the (?:method|class) \S+ to|"
        r"added updates [^\n]*?represented by the (?:class(?:es)?|object))\s+"
        rf"({group}(?:(?:, | and )the (?:methods?|classes) {group})?)", re.I)
    reversed_order = re.compile(rf"\b(?:Added (?:the |a |new )?|the new )({group}) (?:methods?|class|object)\b", re.I)
    separated = re.compile(rf"({item}) moved out of {item} to get a whole separate method")
    result: dict[str, str] = {}
    for version, section in releases(markdown):
        section = re.sub(r" +", " ", section)
        for entries in addition.findall(section) + reversed_order.findall(section) + separated.findall(section):
            for name, kind, slug in re.findall(link, entries):
                if name.lower() == slug:
                    result[f"{kind}:{slug}"] = version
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
    field = r"\*[a-z_]+\*"
    names = rf"({field}(?: and {field})*)"
    target = (r"(?:in|to) (?:the )?(?:class )?"
              r"(?:\[Message\]\([^)]+\) and )?\[Update\]")
    for version, section in releases(markdown):
        for line in section.splitlines():
            if not re.search(r"\b(?:Added|New fields)", line, re.I):
                continue
            matches = re.findall(rf"\bfields?:? {names} {target}", line, re.I)
            matches += re.findall(rf"Added new kinds of \[updates\]\([^)]+\), {names}", line)
            for group in matches:
                for name in re.findall(r"\*([a-z_]+)\*", group):
                    result[name] = version
    return result


def version_gaps(rows: list[dict], changelog: str) -> dict[str, int]:
    """Make each unresolved introduction auditable without inventing version numbers."""
    numbered = "\n".join(section for _, section in releases(changelog))
    counts: dict[str, int] = {}
    for row in rows:
        if row["introduced_version"] != "unresolved from changelog":
            continue
        needle = (f"*{row['name']}*" if row["category"] == "update_field"
                  else row["source"].removeprefix(BASE))
        if needle in numbered:
            reason = "No explicit addition matched in numbered mentions"
        elif needle in changelog:
            reason = "Only unnumbered mentions found"
        else:
            reason = "No direct changelog link or field match"
        row["version_gap"] = reason
        counts[reason] = counts.get(reason, 0) + 1
    return counts


def main() -> None:
    api = fetch(API_INDEX)
    types = fetch(TYPES_INDEX)
    rich = fetch(RICH_INDEX)
    changelog = fetch(CHANGELOG)
    update = fetch(UPDATE_PAGE)
    versions = changelog_versions(changelog)
    update_versions = update_field_versions(changelog)

    indexes = "\n".join([api, types, rich])
    methods = linked_items(indexes, "methods")
    all_types = linked_items(indexes, "types")
    verify_inventory(fetch(HTML_SPEC), methods, all_types)
    fields = update_fields(update)
    if not fields or fields[0][0] != "update_id" or len(dict(fields)) != len(fields):
        raise ValueError("Incomplete or duplicated Update table")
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
    for field, field_type in fields:
        rows.append({
            "category": "update_field",
            "name": field,
            "slug": field,
            "source": f"{BASE}/bots/api/types/update.md",
            "field_type": field_type,
            "introduced_version": update_versions.get(field, "unresolved from changelog"),
        })

    gaps = version_gaps(rows, changelog)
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
        "rich_source": RICH_INDEX,
        "update_source": UPDATE_PAGE,
        "cross_check_source": HTML_SPEC,
        "bot_api_version": next(releases(changelog))[0],
        "changelog_source": CHANGELOG,
        "support_source": "RESEARCH/library_support_evidence.json",
        "counts": {
            "methods": len(methods),
            "types": len(all_types),
            "update_fields": len(fields),
        },
        "rows": rows,
        "version_gaps": gaps,
        "notes": [
            "Versions require a numbered addition or rename of the current identifier.",
            "Unresolved items lack a matching explicit introduction in a numbered section.",
            "A library version claim is not a per-method test or a guarantee of wrapper support.",
        ],
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        "# Bot API coverage snapshot",
        "",
        f"Generated on **{payload['generated_on']}** for Bot API **{payload['bot_api_version']}**.",
        "",
        f"Counts: **{len(methods)} methods**, **{len(all_types)} types**, **{len(fields)} update fields**.",
        "",
        f"The [method]({API_INDEX}), [type]({TYPES_INDEX}) and [rich message]({RICH_INDEX}) indexes agree with "
        f"the identifier headings in the [full specification]({HTML_SPEC}). Fields come from the [Update table]({UPDATE_PAGE}).",
        "",
        f"An introduction requires a numbered addition or rename in the [changelog]({CHANGELOG}). "
        "Older unnumbered releases, changes to existing items and ambiguous wording leave the version unresolved. "
        "Library comparisons use upstream release claims and do not establish per-item support.",
        "",
        f"**{len(rows) - sum(gaps.values())}** identifiers have a numbered introduction. "
        f"**{sum(gaps.values())}** remain unresolved. The JSON includes the reason beside each affected row.",
        "",
        *(f"- {reason} ({count})" for reason, count in sorted(gaps.items())),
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

#!/usr/bin/env python3
"""Find relevant skill resources from feature or plain-language search terms."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "references" / "feature-index.json"
API_COVERAGE = ROOT / "RESEARCH" / "bot_api_coverage.json"
STOP_WORDS = {"a", "an", "and", "api", "bot", "code", "feature", "features", "for", "from",
              "make", "need", "of", "project", "request", "support", "telegram", "the", "to", "use"}


def normalize(value: str) -> str:
    camel_split = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", value)
    return " ".join(re.findall(r"[a-z0-9_]+", camel_split.lower()))


def lookup(query: str) -> list[dict[str, object]]:
    """Return features ranked by matched query terms, with deduplicated paths."""
    words = [word for word in normalize(query).split() if word not in STOP_WORDS]
    if not words:
        return []
    data = json.loads(INDEX.read_text(encoding="utf-8"))
    results = []
    for name, entry in data["features"].items():
        terms = [normalize(term) for term in entry["terms"]]
        matches = [word for word in words if any(word == term or word in term.split() for term in terms)]
        if matches:
            files = list(dict.fromkeys(entry["files"]))
            missing = [path for path in files if not (ROOT / path).exists()]
            if missing:
                raise ValueError(f"Index points to missing files for {name}: {', '.join(missing)}")
            results.append({"feature": name, "score": len(matches), "matched_terms": matches, "files": files})
    api = json.loads(API_COVERAGE.read_text(encoding="utf-8"))
    for row in api.get("rows", []):
        identifier = normalize(row.get("name", ""))
        if identifier and (identifier in " ".join(words) or all(word in identifier.split() for word in words)):
            results.append({
                "feature": f"Bot API {row.get('category', 'entry')}: {row.get('name', '')}",
                "score": len(words),
                "matched_terms": words,
                "files": ["RESEARCH/bot_api_coverage.json"],
                "source": row.get("source"),
                "introduced_version": row.get("introduced_version"),
            })
    return sorted(results, key=lambda item: (-int(item["score"]), str(item["feature"])))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terms", nargs="+", help="feature names, API methods, or plain-language request terms")
    parser.add_argument("--json", action="store_true", help="print machine-readable results")
    args = parser.parse_args(argv)
    try:
        results = lookup(" ".join(args.terms))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Lookup failed: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    elif not results:
        print("No indexed feature matched. Use the universal fallback in SKILL.md.")
    else:
        for row in results:
            print(f"{row['feature']} (matched {', '.join(row['matched_terms'])})")
            for path in row["files"]:
                print(f"  {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

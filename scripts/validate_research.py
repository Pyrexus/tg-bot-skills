#!/usr/bin/env python3
"""Validate that generated research artifacts are internally consistent."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
coverage = json.loads((ROOT / "RESEARCH" / "bot_api_coverage.json").read_text(encoding="utf-8"))
support = json.loads((ROOT / "RESEARCH" / "library_support_evidence.json").read_text(encoding="utf-8"))

expected = coverage["counts"]["methods"] + coverage["counts"]["types"] + coverage["counts"]["update_fields"]
actual = len(coverage["rows"])
assert expected == actual, (expected, actual)
counts = {
    "methods": sum(row["category"] == "method" for row in coverage["rows"]),
    "types": sum(row["category"] == "type" for row in coverage["rows"]),
    "update_fields": sum(row["category"] == "update_field" for row in coverage["rows"]),
}
assert counts == coverage["counts"], (counts, coverage["counts"])
keys = [(row["category"], row["name"]) for row in coverage["rows"]]
assert len(keys) == len(set(keys)), "duplicate API coverage identifiers"
for row in coverage["rows"]:
    if row["introduced_version"] == "unresolved from changelog":
        assert row.get("version_gap"), f"unexplained introduction-version gap for {row['name']}"
    else:
        assert "version_gap" not in row, f"resolved version still marked as a gap for {row['name']}"
        assert row["introduced_version"].count(".") >= 1, row["introduced_version"]
    assert row.get("source", "").startswith("https://core.telegram.org/bots/api/"), row.get("source")
assert len(support["libraries"]) >= 25
expected_libraries = {library["id"] for library in support["libraries"]}
for row in coverage["rows"]:
    assert set(row.get("library_support", {})) == expected_libraries, row["name"]
assert Path(ROOT / "RESEARCH" / "bot_api_library_support.csv").exists()
assert Path(ROOT / "RESEARCH" / "library_matrix.md").exists()
print(f"research artifacts valid: {actual} coverage rows, {len(support['libraries'])} library evidence rows")

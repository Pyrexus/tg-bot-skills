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
assert len(support["libraries"]) >= 25
assert Path(ROOT / "RESEARCH" / "bot_api_library_support.csv").exists()
assert Path(ROOT / "RESEARCH" / "library_matrix.md").exists()
print(f"research artifacts valid: {actual} coverage rows, {len(support['libraries'])} library evidence rows")

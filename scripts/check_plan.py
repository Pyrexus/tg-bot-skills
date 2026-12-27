#!/usr/bin/env python3
"""Check a planner JSON result against capability and hosting rules."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "references" / "capability_catalog.json").read_text(encoding="utf-8"))


def validate_plan(plan: dict) -> list[str]:
    errors: list[str] = []
    library = CATALOG["libraries"].get(plan.get("library"))
    if not library:
        errors.append(f"No capability record exists for selected library: {plan.get('library')}")
    elif library["mode"] != plan.get("api_type"):
        errors.append(f"Selected library mode {library['mode']} does not match API type {plan.get('api_type')}")

    for feature in plan.get("features", []):
        rule = CATALOG["feature_rules"].get(feature)
        if not rule:
            continue
        if plan.get("deploy_target") in rule.get("disallowed_deploy_targets", []):
            errors.append(f"Feature {feature} is incompatible with {plan.get('deploy_target')}")
        if rule.get("requires_api_type") and plan.get("api_type") != rule["requires_api_type"]:
            errors.append(f"Feature {feature} requires API type {rule['requires_api_type']}")
        if rule.get("requires_runtime") and plan.get("runtime") not in rule["requires_runtime"]:
            errors.append(f"Feature {feature} requires runtime {rule['requires_runtime']}")

    if "rich_messages" in plan.get("features", []) and plan.get("formatting") not in {"rich", "hybrid", "classic"}:
        errors.append("Formatting must be rich, classic, or hybrid")
    if plan.get("blockers") and not plan.get("references"):
        errors.append("A blocked plan must still include references for the recovery path")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", nargs="?", help="JSON plan file, or use stdin")
    parser.add_argument("--strict", action="store_true", help="return nonzero when the plan has blockers")
    args = parser.parse_args(argv)
    raw = Path(args.plan).read_text(encoding="utf-8") if args.plan else sys.stdin.read()
    plan = json.loads(raw)
    errors = validate_plan(plan)
    result = {"valid": not errors, "errors": errors}
    print(json.dumps(result, indent=2))
    if errors or (args.strict and plan.get("blockers")):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

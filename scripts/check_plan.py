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
    template_path = plan.get("template_path")
    if template_path is not None:
        relative_template = Path(template_path)
        if relative_template.is_absolute() or ".." in relative_template.parts:
            errors.append("Template path must be a repository-relative path")
        elif not (ROOT / relative_template).is_dir():
            errors.append(f"Selected starter template does not exist: {template_path}")
    elif not plan.get("blockers"):
        errors.append("A buildable plan must select an existing starter template")

    database_decision = plan.get("database_decision")
    if not isinstance(database_decision, dict):
        errors.append("Plan must include a database_decision with the selected provider and trade-offs")
    elif database_decision.get("provider") != plan.get("storage"):
        errors.append("Database decision provider must match selected storage")
    elif not database_decision.get("why") or not database_decision.get("migration") or not database_decision.get("backup"):
        errors.append("Database decision must explain rationale, migration, and backup/restore")

    library = CATALOG["libraries"].get(plan.get("library"))
    if not library:
        errors.append(f"No capability record exists for selected library: {plan.get('library')}")
    elif library["mode"] != plan.get("api_type"):
        errors.append(f"Selected library mode {library['mode']} does not match API type {plan.get('api_type')}")

    allowed_storage = CATALOG.get("storage", {}).get(plan.get("deploy_target"))
    if allowed_storage is not None and plan.get("storage") not in allowed_storage:
        errors.append(f"Storage {plan.get('storage')} is not supported for {plan.get('deploy_target')}")

    for feature in plan.get("features", []):
        rule = CATALOG["feature_rules"].get(feature)
        if not rule:
            errors.append(f"No capability rule exists for selected feature: {feature}")
            continue
        if plan.get("deploy_target") in rule.get("disallowed_deploy_targets", []):
            errors.append(f"Feature {feature} is incompatible with {plan.get('deploy_target')}")
        if rule.get("requires_api_type") and plan.get("api_type") != rule["requires_api_type"]:
            errors.append(f"Feature {feature} requires API type {rule['requires_api_type']}")
        if rule.get("requires_runtime") and plan.get("runtime") not in rule["requires_runtime"]:
            errors.append(f"Feature {feature} requires runtime {rule['requires_runtime']}")
        for requirement in rule.get("requires_validation", []):
            if requirement not in plan.get("validation_requirements", []):
                errors.append(f"Feature {feature} requires validation {requirement}")
        if rule.get("requires_storage") and plan.get("storage") == "none":
            expiry_requirement = rule.get("state_expiry_validation")
            has_expiry = expiry_requirement in plan.get("validation_requirements", [])
            if not has_expiry:
                errors.append(f"Feature {feature} requires persistent or explicitly expiring state")

    if "rich_messages" in plan.get("features", []) and plan.get("formatting") not in {"rich", "hybrid", "classic"}:
        errors.append("Formatting must be rich, classic, or hybrid")
    if plan.get("blockers") and not plan.get("references"):
        errors.append("A blocked plan must still include references for the recovery path")
    return errors


def plan_is_valid(plan: dict) -> bool:
    """A blocked plan is not buildable even when its structure is coherent."""
    return not validate_plan(plan) and not plan.get("blockers")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", nargs="?", help="JSON plan file, or use stdin")
    args = parser.parse_args(argv)
    raw = Path(args.plan).read_text(encoding="utf-8") if args.plan else sys.stdin.read()
    plan = json.loads(raw)
    errors = validate_plan(plan)
    result = {"valid": plan_is_valid(plan), "errors": errors, "blockers": plan.get("blockers", [])}
    print(json.dumps(result, indent=2))
    if errors or not result["valid"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

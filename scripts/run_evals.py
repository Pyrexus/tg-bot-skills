#!/usr/bin/env python3
"""Run planner and capability-checker evaluations from evals/cases.json."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, fields
from pathlib import Path

from check_plan import plan_is_valid, validate_plan
from plan_bot import Answers, build_plan

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASES = ROOT / "evals" / "cases.json"


def evaluate_case(case: dict) -> list[str]:
    errors: list[str] = []
    case_id = case.get("id", "<missing id>")
    request = case.get("request")
    if not isinstance(request, str) or not request.strip():
        return [f"{case_id}: request must be a non-empty string"]

    raw_answers = case.get("answers", {})
    if not isinstance(raw_answers, dict):
        return [f"{case_id}: answers must be an object"]
    accepted_answers = {field.name for field in fields(Answers)}
    unknown_answers = sorted(set(raw_answers) - accepted_answers)
    if unknown_answers:
        errors.append(f"{case_id}: unknown answer fields {unknown_answers}")

    answer_values = {key: value for key, value in raw_answers.items() if key in accepted_answers}
    plan = build_plan(request, Answers(**answer_values))
    plan_data = asdict(plan)
    expected = case.get("expected", {})
    if not isinstance(expected, dict):
        return errors + [f"{case_id}: expected must be an object"]

    for key, wanted in expected.items():
        if key == "project_checks":
            errors.extend(evaluate_project_checks(case_id, wanted))
            continue
        if key == "has_blocker":
            actual = bool(plan.blockers)
        elif key == "has_questions":
            actual = bool(plan.questions)
        elif key == "features_include":
            actual = wanted in plan.features
        elif key == "features_exclude":
            actual = wanted not in plan.features
        elif key == "capability_valid":
            actual = plan_is_valid(plan_data)
        elif key in plan_data:
            actual = plan_data[key]
        else:
            errors.append(f"{case_id}: unsupported expectation {key!r}")
            continue
        expected_value = True if key in {"features_include", "features_exclude"} else wanted
        if actual != expected_value:
            errors.append(f"{case_id}: expected {key}={wanted!r}, received {actual!r}")

    if "capability_valid" not in expected:
        capability_errors = validate_plan(plan_data)
        should_be_blocked = bool(expected.get("has_blocker"))
        if capability_errors and not should_be_blocked:
            errors.append(f"{case_id}: unexpected capability errors {capability_errors}")
        if should_be_blocked and not capability_errors:
            errors.append(f"{case_id}: expected a capability incompatibility but got none")
    return errors


def evaluate_project_checks(case_id: str, checks: object) -> list[str]:
    """Inspect generated-project starter files for declared quality invariants."""
    if not isinstance(checks, list):
        return [f"{case_id}: project_checks must be a list"]
    errors: list[str] = []
    for index, check in enumerate(checks):
        prefix = f"{case_id}: project check {index + 1}"
        if not isinstance(check, dict) or not isinstance(check.get("file"), str):
            errors.append(f"{prefix} must be an object with a file path")
            continue
        relative = Path(check["file"])
        target = (ROOT / relative).resolve()
        try:
            target.relative_to(ROOT.resolve())
        except ValueError:
            errors.append(f"{prefix} path must stay inside the repository")
            continue
        if not target.is_file():
            errors.append(f"{prefix} file does not exist: {relative.as_posix()}")
            continue
        try:
            content = target.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            errors.append(f"{prefix} file is not readable UTF-8 text: {relative.as_posix()}")
            continue
        required = check.get("contains", [])
        forbidden = check.get("excludes", [])
        if not isinstance(required, list) or not all(isinstance(item, str) for item in required):
            errors.append(f"{prefix} contains must be a list of strings")
            continue
        if not isinstance(forbidden, list) or not all(isinstance(item, str) for item in forbidden):
            errors.append(f"{prefix} excludes must be a list of strings")
            continue
        for needle in required:
            if needle not in content:
                errors.append(f"{prefix} {relative.as_posix()} is missing required evidence {needle!r}")
        for needle in forbidden:
            if needle in content:
                errors.append(f"{prefix} {relative.as_posix()} contains forbidden evidence {needle!r}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--json", action="store_true", help="print per-case results as JSON")
    args = parser.parse_args(argv)

    try:
        cases = json.loads(args.cases.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Could not load eval cases: {exc}", file=sys.stderr)
        return 2
    if not isinstance(cases, list):
        print("Eval file must contain a list of cases.", file=sys.stderr)
        return 2

    results = []
    for case in cases:
        case_id = case.get("id", "<missing id>") if isinstance(case, dict) else "<invalid case>"
        case_errors = evaluate_case(case) if isinstance(case, dict) else ["case must be an object"]
        results.append({"id": case_id, "passed": not case_errors, "errors": case_errors})

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for result in results:
            status = "PASS" if result["passed"] else "FAIL"
            print(f"{status} {result['id']}")
            for error in result["errors"]:
                print(f"  {error}")
        passed = sum(result["passed"] for result in results)
        print(f"{passed}/{len(results)} eval cases passed")

    return 0 if all(result["passed"] for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())

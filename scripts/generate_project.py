#!/usr/bin/env python3
"""Copy a validated Telegram starter and write the request-specific build brief."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

try:
    from .check_plan import plan_is_valid, validate_plan
    from .plan_bot import Answers, build_plan
    from .package_skill import copy_files, sources
    from .check_secrets import PATTERNS
except ImportError:
    from check_plan import plan_is_valid, validate_plan
    from plan_bot import Answers, build_plan
    from package_skill import copy_files, sources
    from check_secrets import PATTERNS

ROOT = Path(__file__).resolve().parents[1]


def render_brief(plan: dict) -> str:
    assumptions = "\n".join(f"- {item}" for item in plan["assumptions"]) or "- None recorded."
    questions = "\n".join(f"- {item}" for item in plan["questions"]) or "- None."
    decision = plan["database_decision"]
    return f"""# Bot build brief

This project was initialized from `{plan['template_path']}` for the request below.

## Request

{plan['intent']}

## Selected architecture

- API: {plan['api_type']}
- Runtime: {plan['runtime']}
- Language: {plan['language']}
- Library or API client: {plan['library']}
- Hosting: {plan['deploy_target']}
- Storage: {plan['storage']} ({decision['type']})
- Formatting: {plan['formatting']}
- Interface language: {plan['ui_language']}

## Database decision

{decision['why']}

Trade-offs: {'; '.join(decision['tradeoffs']) or 'No durable database selected.'}

Migration plan: {decision['migration']}

Backup plan: {decision['backup']}

Upgrade trigger: {decision['upgrade']}

## Assumptions

{assumptions}

## Questions for feature completion

{questions}

## Template scope

This generator copies a tested starter and records the requested product behavior here. It does not automatically implement every feature named in the request. Review this brief, adapt the handlers and data model, then run the starter's documented tests before deployment. Features that require a different template or an unimplemented provider must be resolved before production use.
"""


def generate(request: str, destination: Path, answers: Answers | None = None) -> tuple[dict, list[str]]:
    if not request.strip():
        return {}, ["Describe the bot before generating a project."]
    fields = asdict(answers or Answers())
    if any(v is not None and not isinstance(v, str) for v in fields.values()):
        return {}, ["Answer values must be strings or null."]
    if any(pattern.search(value) for _, pattern in PATTERNS for value in [request, *fields.values()] if value):
        return {}, ["Remove credentials from the request and answers. Configure them privately after generation."]
    plan = asdict(build_plan(request, answers))
    errors = validate_plan(plan)
    if errors or not plan_is_valid(plan):
        reasons = errors + [str(item) for item in plan["blockers"]]
        return plan, reasons

    template = (ROOT / plan["template_path"]).resolve()
    destination = destination.expanduser()
    if destination.is_symlink() or destination.is_junction():
        return plan, ["Choose a new directory instead of a link."]
    target = destination.resolve()
    if target == ROOT or ROOT in target.parents:
        return plan, ["Choose an output directory outside the skill repository."]
    if target.exists():
        return plan, [f"Output path already exists: {target}"]
    if not template.is_dir():
        return plan, [f"Starter directory is missing: {plan['template_path']}"]

    try:
        copy_files(target, sources(plan["template_path"]))
    except (OSError, ValueError) as exc:
        return plan, [f"Cannot copy starter. {exc}"]
    if "marketplace" in plan["features"] and plan["template_path"] == "templates/python":
        env_example = target / ".env.example"
        env_text = env_example.read_text(encoding="utf-8")
        env_example.write_text(env_text.replace("BOT_MODE=demo", "BOT_MODE=marketplace"), encoding="utf-8")
    (target / "BOT_SPEC.md").write_text(render_brief(plan), encoding="utf-8")
    (target / "SKILL_PLAN.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return plan, []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", help="plain-language bot request")
    parser.add_argument("destination", type=Path, help="new project directory, outside this repository")
    parser.add_argument("--answers", type=Path, help="optional JSON object using Answers field names")
    args = parser.parse_args(argv)
    try:
        answers_data = json.loads(args.answers.read_text(encoding="utf-8-sig")) if args.answers else {}
        if not isinstance(answers_data, dict):
            raise ValueError("Answers must be a JSON object.")
        accepted = set(Answers.__dataclass_fields__)
        unknown = sorted(set(answers_data) - accepted)
        if unknown:
            raise ValueError(f"Unknown answer fields: {unknown}")
        answers = Answers(**answers_data)
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(f"Cannot read answers: {exc}", file=sys.stderr)
        return 2

    plan, errors = generate(args.request, args.destination, answers)
    if errors:
        print(json.dumps({"generated": False, "errors": errors, "plan": plan}, indent=2, ensure_ascii=False))
        return 1
    print(json.dumps({"generated": True, "destination": str(args.destination.resolve()), "template": plan["template_path"], "plan": plan}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Copy a validated Telegram starter and write the request-specific build brief."""

from __future__ import annotations

import argparse
import json
import re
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


def project_profile(plan: dict) -> dict:
    """Select a workflow only when the starter and requested product agree."""
    template = plan["template_path"]
    features = set(plan["features"])
    mode = "starter"
    steps = ["Implement the requested behavior and remove unrelated example commands."]
    pending = features - {"long_polling", "mtproto_session", "rich_messages"}
    if ("pdf" in features and template == "templates/python" and
            not features & {"marketplace", "moderation", "ai_chat"}):
        mode = "pdf"
        pending.discard("pdf")
        steps = ["Use /pdf with Western European text or /invoice with USD line items in a private chat.",
                 "Confirm fonts, branding, invoice numbering and local requirements. Invoices are previews only."]
    if ("ai_chat" in features and template == "templates/python" and not features & {"marketplace", "moderation"}
            and not re.search(r"\b(?:openai|anthropic|gemini|claude|gpt)\b", plan["intent"], re.I)):
        mode = "ai"
        pending.difference_update({"ai_chat", "streaming"})
        steps = ["This mode is private to OWNER_ID and passes individual messages to local Ollama.",
                 "Set OWNER_ID and OLLAMA_MODEL. Check local model capacity and availability.",
                 "Test a private prompt and the stop button. No conversation history is retained."]
    if "moderation" in features and "marketplace" not in features and template == "templates/python":
        mode = "moderation"
        pending.discard("moderation")
        steps = ["Grant the bot delete permission in a test group.",
                 "Reply to an ordinary member with /warn, /warnings, /clearwarnings or /delete.",
                 "This workflow requires live moderator permissions and does not issue bans or automatic sanctions."]
    if "quiz" in features and template == "templates/telegram-serverless":
        mode = "quiz"
        pending.discard("quiz")
        steps = ["Review the questions and answers in tgcloud/lib/quiz-config.js.",
                 "Run npm ci and npm test. After login, deploy and apply the quiz_progress migration.",
                 "Try /quiz, /resume and /score in a private chat. A new /quiz resets the current score."]
    if ("marketplace" in features and template in {"templates/python", "templates/typescript-cloudflare"}
            and re.search(r"\b(?:fruits?|apples?|bananas?|oranges?)\b", plan["intent"], re.I)):
        mode = "marketplace"
        pending.discard("marketplace")
        steps = ["Review sample USD prices and arrange the pickup location.",
                 "Configure OWNER_ID with the owner's numeric Telegram user ID.",
                 "Test /fruits, buyer confirmation, cancellation and owner-only /orders in private chats.",
                 "This mode collects cash at pickup only. It never issues an invoice."]
    if plan["ui_language"] not in {"language of request", "english", "en"}:
        pending.add("localize interface to " + plan["ui_language"])
    if plan["premium_owner"] in {"yes", "true"}:
        pending.add("verify custom emoji eligibility and configure IDs")
    if mode != "starter" and plan["formatting"] != "classic":
        pending.add("adapt rich output and verify fallback")
    return {"mode": mode, "steps": steps, "needs_implementation": sorted(pending)}


def render_brief(plan: dict) -> str:
    assumptions = "\n".join(f"- {item}" for item in plan["assumptions"]) or "- None recorded."
    questions = "\n".join(f"- {item}" for item in plan["questions"]) or "- None."
    decision = plan["database_decision"]
    profile = plan["project"]
    steps = "\n".join(f"- {item}" for item in profile["steps"])
    pending = "\n".join(f"- {item}" for item in profile["needs_implementation"]) or "- Check additional requirements against the request."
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

## Generated workflow · {profile['mode']}

{steps}

## Work to review before launch

{pending}

Compare the implementation with the original request, including the UI language and formatting. Follow README.md for setup and tests. Generation alone does not verify any live credentials, deployment, or product behavior.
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
    plan["project"] = project_profile(plan)
    if plan["project"]["mode"] == "quiz":
        config = target / "tgcloud/lib/quiz-config.js"
        content = config.read_text(encoding="utf-8").replace('const mode = "demo"', 'const mode = "quiz"')
        config.write_text(content, encoding="utf-8")
    elif plan["project"]["mode"] == "marketplace" and plan["template_path"] == "templates/typescript-cloudflare":
        config = target / "wrangler.jsonc"
        worker = json.loads(config.read_text(encoding="utf-8"))
        worker["vars"]["BOT_MODE"] = "marketplace"
        config.write_text(json.dumps(worker, indent=2) + "\n", encoding="utf-8")
    elif plan["project"]["mode"] in {"marketplace", "moderation", "ai", "pdf"}:
        env_example = target / ".env.example"
        env_text = env_example.read_text(encoding="utf-8")
        env_example.write_text(env_text.replace("BOT_MODE=demo", "BOT_MODE=" + plan["project"]["mode"]), encoding="utf-8")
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

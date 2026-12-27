#!/usr/bin/env python3
"""Plan a Telegram bot project from a plain-language request.

This planner is intentionally deterministic. It is a safe first layer for an
agent, not a replacement for the agent's explanation or final code review.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field


HEAVY_FEATURES = {"pdf", "media_processing", "scheduled_jobs", "long_polling", "mtproto_session", "queue_worker"}
CLIENT_TERMS = ("user account", "user-account", "mtproto", "telethon", "gramjs", "dialogs", "client api", "personal account")
FEATURE_TERMS = {
    "pdf": ("pdf", "document generation", "invoice"),
    "media_processing": ("process video", "process audio", "transcod", "image processing", "thumbnail generation", "media processing"),
    "scheduled_jobs": ("schedule", "scheduled", "cron", "reminder", "daily", "weekly"),
    "moderation": ("moderation", "moderate", "ban", "kick", "group admin", "anti-spam"),
    "marketplace": ("marketplace", "shop", "store", "sell", "buy", "catalog", "fruit"),
    "payments": ("payment", "pay", "stars", "checkout", "subscription"),
    "ai_chat": ("ai chat", "chatbot", "llm", "streaming", "openai", "assistant"),
    "rich_messages": ("rich text", "rich message", "rich block", "formatted", "table", "quotation"),
    "streaming": ("stream", "streaming", "draft response"),
    "quiz": ("quiz", "trivia", "question game"),
    "client_read_dialogs": ("read dialogs", "read my dialogs", "read conversations", "conversation history", "chat history", "personal account dialogs"),
    "long_polling": ("long polling", "polling"),
    "queue_worker": ("queue", "worker", "background job"),
}


@dataclass
class Answers:
    hosting: str | None = None
    api_type: str | None = None
    language: str | None = None
    formatting: str | None = None
    premium_owner: str | None = None
    database: str | None = None
    payments: str | None = None
    ui_language: str | None = None
    admin_features: str | None = None


@dataclass
class Plan:
    intent: str
    features: list[str]
    api_type: str
    runtime: str
    language: str
    library: str
    storage: str
    deploy_target: str
    formatting: str
    ui_language: str
    admin_features: str
    validation_requirements: list[str] = field(default_factory=list)
    questions: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)
    references: list[str] = field(default_factory=list)


def normalize(value: str | None) -> str | None:
    return re.sub(r"\s+", " ", value.strip().lower()) if value else None


def normalize_api_type(value: str | None) -> str | None:
    value = normalize(value)
    if not value:
        return None
    if any(term in value for term in ("client", "user account", "user-account", "mtproto", "personal account")):
        return "client_api"
    if any(term in value for term in ("bot api", "normal bot", "bot token")):
        return "bot_api"
    return value


def normalize_hosting(value: str | None) -> str | None:
    value = normalize(value)
    if not value:
        return None
    if any(term in value for term in ("without vps", "no vps", "don't have a vps", "do not have a vps", "no server")):
        return "no_vps"
    if "cloudflare" in value or value in {"workers", "worker"}:
        return "cloudflare_workers"
    if "telegram serverless" in value or "tg serverless" in value:
        return "telegram_serverless"
    if value == "serverless":
        return "serverless_unspecified"
    if any(term in value for term in ("vps", "container", "docker", "server")):
        return "vps_or_container"
    return value


def normalize_formatting(value: str | None) -> str:
    value = normalize(value) or "hybrid"
    if value.startswith("rich"):
        return "rich"
    if value.startswith("classic") or value in {"html", "markdown", "markdownv2"}:
        return "classic"
    if value.startswith("hybrid"):
        return "hybrid"
    return value


def normalize_storage(value: str | None) -> str | None:
    value = normalize(value)
    if not value:
        return None
    aliases = {
        "local sqlite": "sqlite",
        "sqlite3": "sqlite",
        "postgres": "managed_sql",
        "postgresql": "managed_sql",
        "mysql": "managed_sql",
        "mariadb": "managed_sql",
        "remote sql": "managed_sql",
        "postgres database": "managed_sql",
        "cloudflare d1": "d1",
        "d1 database": "d1",
        "cloudflare kv": "kv",
        "durable object": "durable_objects",
        "durable objects": "durable_objects",
        "telegram serverless database": "telegram_serverless_db",
        "serverless database": "telegram_serverless_db",
        "telegram serverless kv": "telegram_serverless_kv",
    }
    return aliases.get(value, value)


def infer_features(request: str) -> list[str]:
    text = request.lower()
    found: list[str] = []
    for feature, terms in FEATURE_TERMS.items():
        if any(term in text for term in terms):
            found.append(feature)
    if "rich_messages" not in found:
        found.append("rich_messages")
    return found


def choose_client_library(language: str) -> str:
    return {
        "python": "Kurigram (MTProto)",
        "typescript": "mtcute",
        "javascript": "mtcute",
        "go": "gotd/td",
        "rust": "grammers",
        "c++": "TDLib",
        "java": "TDLib bindings",
        "kotlin": "TDLib bindings",
        "c#": "WTelegramClient",
        "php": "MadelineProto",
    }.get(language, "TDLib")


def choose_bot_library(language: str, deploy_target: str, features: set[str]) -> str:
    if deploy_target == "cloudflare_workers":
        return "grammY"
    if deploy_target == "telegram_serverless":
        return "plain JavaScript with the Telegram Serverless SDK"
    return {
        "python": "pyTelegramBotAPI with raw Bot API fallback",
        "typescript": "grammY with raw Bot API fallback",
        "javascript": "node-telegram-bot-api with raw Bot API fallback",
        "go": "go-telegram/bot",
        "rust": "frankenstein",
        "c++": "tgbot-cpp with raw Bot API fallback",
        "java": "TelegramBots with raw Bot API fallback",
        "kotlin": "TelegramBotAPI",
        "c#": "Telegram.Bot",
        "php": "php-telegram-bot with raw Bot API fallback",
        "ruby": "telegram-bot-ruby with raw Bot API fallback",
    }.get(language, "grammY with raw Bot API fallback")


def build_plan(request: str, answers: Answers | None = None) -> Plan:
    answers = answers or Answers()
    text = request.strip()
    features = infer_features(text)
    feature_set = set(features)

    selected_api = normalize_api_type(answers.api_type)
    explicit_client = selected_api == "client_api"
    api_type = "client_api" if explicit_client or any(term in text.lower() for term in CLIENT_TERMS) else "bot_api"
    if "mtproto_session" not in feature_set and api_type == "client_api":
        features.append("mtproto_session")
        feature_set.add("mtproto_session")

    runtime = "long_running" if feature_set & HEAVY_FEATURES or api_type == "client_api" else "event_driven"
    hosting = normalize_hosting(answers.hosting)
    no_vps = hosting in {"no_vps", "serverless_unspecified", "cloudflare_workers", "telegram_serverless"}
    if hosting == "cloudflare_workers":
        deploy_target = "cloudflare_workers"
    elif hosting == "telegram_serverless":
        deploy_target = "telegram_serverless"
    elif hosting == "serverless_unspecified":
        deploy_target = "telegram_serverless" if (normalize(answers.language) or "") in {"javascript", "js", "node"} else "cloudflare_workers"
    elif hosting == "vps_or_container":
        deploy_target = "vps_or_container"
    elif no_vps and runtime == "long_running":
        deploy_target = "cloudflare_workers"
    elif runtime == "long_running":
        deploy_target = "vps_or_container"
    else:
        deploy_target = "cloudflare_workers"

    language = normalize(answers.language) or ("javascript" if deploy_target == "telegram_serverless" else "typescript" if deploy_target == "cloudflare_workers" else "python")
    language_aliases = {"ts": "typescript", "js": "javascript", "node": "javascript", "csharp": "c#", ".net": "c#", "cpp": "c++"}
    language = language_aliases.get(language, language)

    blockers: list[str] = []
    assumptions: list[str] = []
    questions: list[str] = []
    if runtime == "long_running" and no_vps and deploy_target in {"cloudflare_workers", "telegram_serverless"}:
        blockers.append("This request needs long-running or heavy work, but the selected no-VPS target cannot safely run it. Use a VPS/container or remove the heavy feature.")
    if api_type == "client_api" and deploy_target in {"cloudflare_workers", "telegram_serverless"}:
        blockers.append("MTProto sessions need a long-running runtime and durable secret storage. Use a VPS/container.")
    if deploy_target == "cloudflare_workers" and language not in {"typescript", "javascript"}:
        blockers.append("Cloudflare Workers requires a JavaScript or TypeScript project. Choose TypeScript/JavaScript or use a VPS/container for the selected language.")
    if deploy_target == "telegram_serverless" and language != "javascript":
        blockers.append("Telegram Serverless uses plain JavaScript in its documented runtime. Choose JavaScript or select another host for the selected language.")
    supported_bot_languages = {"python", "typescript", "javascript", "go", "rust", "c++", "java", "kotlin", "c#", "php", "ruby"}
    supported_client_languages = {"python", "typescript", "javascript", "go", "rust", "c++", "java", "kotlin", "c#", "php"}
    if api_type == "bot_api" and language not in supported_bot_languages:
        blockers.append(f"No maintained Bot API template route is recorded for {language}. Choose one of the supported languages or request a reviewed community template.")
    if api_type == "client_api" and language not in supported_client_languages:
        blockers.append(f"No client API template route is recorded for {language}. Choose a supported MTProto or TDLib language before generation.")
    if api_type == "client_api" and "client_read_dialogs" in feature_set:
        questions.append("Which dialogs may be read, and are they within your own account or otherwise explicitly authorized? Recommended default: read only a user-selected scope from the account owner; never scrape other users' private data.")
    if not answers.hosting:
        questions.append("Do you have a VPS or container host? Recommended default: use a VPS/container for heavy work and Cloudflare Workers for a light webhook bot.")
    if not answers.api_type and not any(term in text.lower() for term in CLIENT_TERMS):
        questions.append("Should this use a normal Bot API bot or your personal Telegram account? Recommended default: Bot API bot.")
    if not answers.formatting:
        questions.append("Do you want rich, classic, or hybrid formatting? Recommended default: hybrid with rich output and a classic fallback.")
    if answers.premium_owner is None:
        questions.append("Does the bot owner have Telegram Premium? Recommended default: no custom emoji, with normal emoji fallbacks.")
    if "marketplace" in feature_set and answers.payments is None:
        questions.append("Should users pay inside the bot? Recommended default: ask your payment provider for physical goods. Stars are for digital goods sold in Telegram.")
    if "marketplace" in feature_set and normalize(answers.payments) and normalize(answers.payments) not in {"stars", "telegram stars"}:
        assumptions.append("The selected external payment method must be verified and implemented according to the provider's API and Telegram's current rules for the goods being sold.")
    if feature_set & {"marketplace", "payments", "moderation"} and answers.database is None:
        questions.append("Do you already have a database? Recommended default: SQLite for one small bot instance.")
    if feature_set & {"marketplace", "moderation"} and answers.admin_features is None:
        questions.append("What should admins be able to manage? Recommended default: basic owner-only controls.")
    if answers.ui_language is None:
        questions.append("What language should the bot use? Recommended default: the language of your request.")

    formatting = normalize_formatting(answers.formatting)
    stateful_features = feature_set & {"marketplace", "moderation", "payments", "quiz", "client_read_dialogs", "ai_chat"}
    requested_storage = normalize_storage(answers.database)
    if deploy_target == "cloudflare_workers" and stateful_features:
        if requested_storage in {None, "sqlite", "local sqlite"}:
            storage = "d1"
            assumptions.append("Cloudflare D1 is selected because local SQLite files do not persist in Workers. Add a D1 binding and migrations to the generated project.")
        else:
            storage = requested_storage
    elif deploy_target == "telegram_serverless" and stateful_features:
        if requested_storage in {None, "sqlite", "local sqlite"}:
            storage = "telegram_serverless_db"
            assumptions.append("Telegram Serverless's built-in database is selected. Add schema declarations and apply migrations with the platform CLI when needed.")
        else:
            storage = requested_storage
    elif requested_storage:
        storage = requested_storage
    elif stateful_features:
        storage = "sqlite"
        assumptions.append("SQLite is the default for a small first deployment. Use managed SQL when multiple instances or higher concurrency are needed.")
    else:
        storage = "none"
    if api_type == "client_api":
        library = choose_client_library(language)
    else:
        library = choose_bot_library(language, deploy_target, feature_set)
    if "payments" in feature_set:
        assumptions.append("Payment type must match the goods and Telegram's rules. Stars are used for Telegram digital goods. Payment payloads must be verified server-side.")
    if "rich_messages" in feature_set:
        assumptions.append("Rich output is enabled with classic fallback. Custom emoji IDs will come from configuration and include normal emoji fallbacks.")
    if answers.ui_language is None:
        assumptions.append("The bot UI language follows the user's request language unless changed.")
    if api_type == "client_api":
        assumptions.append("User-account automation is opt-in and will reject spam, scraping private data, mass adding, and account abuse.")

    validation_requirements: list[str] = []
    if "payments" in feature_set:
        validation_requirements.append("payment_payloads_server_verified")
    if "moderation" in feature_set:
        validation_requirements.append("admin_rights_checked")
    if "marketplace" in feature_set:
        validation_requirements.append("catalog_changes_authorized")
    if "rich_messages" in feature_set:
        validation_requirements.append("classic_fallback_defined")
    if "streaming" in feature_set:
        validation_requirements.extend(["streaming_update_rate_bounded", "streaming_output_length_bounded"])
    if "ai_chat" in feature_set:
        validation_requirements.extend(["model_provider_configured_as_secret", "conversation_state_bounded_or_persisted"])
    if "client_read_dialogs" in feature_set:
        validation_requirements.extend(["dialog_scope_explicitly_authorized", "private_data_scraping_prohibited"])
    if "quiz" in feature_set:
        validation_requirements.append("quiz_state_persisted_or_expiry_defined")

    references = ["references/decision-engine.md", "references/safety-and-quality.md", "RESEARCH/official_telegram.md"]
    if "rich_messages" in feature_set:
        references.append("references/rich-messages.md")
    if api_type == "client_api":
        references.append("RESEARCH/client_api.md")
    if deploy_target in {"cloudflare_workers", "telegram_serverless"}:
        references.append("RESEARCH/hosting.md")
    references.append("RESEARCH/library_matrix.md")

    return Plan(
        intent=text,
        features=features,
        api_type=api_type,
        runtime=runtime,
        language=language,
        library=library,
        storage=storage,
        deploy_target=deploy_target,
        formatting=formatting,
        ui_language=normalize(answers.ui_language) or "language of request",
        admin_features=normalize(answers.admin_features) or ("basic owner-only controls" if feature_set & {"marketplace", "moderation"} else "none requested"),
        validation_requirements=validation_requirements,
        questions=questions,
        assumptions=assumptions,
        blockers=blockers,
        references=references,
    )


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", nargs="?", help="plain-language bot request")
    parser.add_argument("--request", dest="request_flag", help="plain-language bot request")
    parser.add_argument("--hosting")
    parser.add_argument("--api-type")
    parser.add_argument("--language")
    parser.add_argument("--formatting")
    parser.add_argument("--premium-owner")
    parser.add_argument("--database")
    parser.add_argument("--payments")
    parser.add_argument("--ui-language")
    parser.add_argument("--admin-features")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    request = args.request_flag or args.request or sys.stdin.read().strip()
    if not request:
        print("Provide a bot request as an argument or stdin.", file=sys.stderr)
        return 2
    answers = Answers(
        hosting=args.hosting,
        api_type=args.api_type,
        language=args.language,
        formatting=args.formatting,
        premium_owner=args.premium_owner,
        database=args.database,
        payments=args.payments,
        ui_language=args.ui_language,
        admin_features=args.admin_features,
    )
    plan = asdict(build_plan(request, answers))
    if args.json:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
    else:
        for key, value in plan.items():
            print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

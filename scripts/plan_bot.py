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


HEAVY_FEATURES = {"pdf", "media_processing", "long_polling", "mtproto_session", "queue_worker"}
CLIENT_TERMS = ("user account", "user-account", "mtproto", "telethon", "gramjs", "dialogs", "client api", "personal account")
UI_LANGUAGE_NAMES = (
    "arabic", "bengali", "chinese", "english", "french", "german", "gujarati", "hindi",
    "indonesian", "italian", "japanese", "korean", "marathi", "persian", "portuguese",
    "russian", "spanish", "swahili", "tamil", "telugu", "thai", "turkish", "ukrainian",
    "urdu", "vietnamese",
)
FEATURE_TERMS = {
    "pdf": ("pdf", "document generation"),
    "media_processing": ("process video", "process audio", "transcode", "transcoding", "image processing", "thumbnail generation", "media processing"),
    # Keep customer appointments separate from recurring/background jobs.
    "scheduled_jobs": ("scheduled job", "scheduled message", "scheduled post", "schedule a message", "schedule a post", "background schedule", "cron job", "cron", "recurring task", "recurring reminder", "reminder bot", "scheduled reminder", "daily reminder", "weekly reminder", "daily report", "weekly summary", "weekly message", "every day", "every week", "every morning"),
    "moderation": ("moderation", "moderate", "ban", "kick", "group admin", "anti-spam"),
    "marketplace": ("marketplace", "shop", "store", "sell", "buy", "catalog", "fruit"),
    "payments": ("payment", "pay", "stars", "checkout", "subscription", "deposit", "down payment", "prepayment"),
    "booking": ("appointment", "booking", "book a slot", "reserve a time", "availability", "service reservation"),
    "localized_ui": ("bilingual", "multilingual", "translations", "translation", "localization", "localized interface", "multiple languages"),
    "ai_chat": ("ai chat", "chatbot", "llm", "streaming", "openai", "assistant"),
    "rich_messages": ("rich text", "rich message", "rich block", "formatted", "table", "quotation"),
    "streaming": ("stream", "streaming", "draft response"),
    "quiz": ("quiz", "trivia", "question game"),
    "client_read_dialogs": ("read dialogs", "read my dialogs", "read conversations", "conversation history", "chat history", "personal account dialogs"),
    "long_polling": ("long polling", "polling"),
    "queue_worker": ("queue", "background worker", "background job"),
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
    template_path: str | None
    formatting: str
    ui_language: str
    admin_features: str
    payments: str
    premium_owner: str
    database_decision: dict[str, object] = field(default_factory=dict)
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
    if "cloudflare" in value or value in {"workers", "worker"}:
        return "cloudflare_workers"
    if "telegram serverless" in value or "tg serverless" in value or value == "telegram_serverless":
        return "telegram_serverless"
    if value == "no_vps" or re.search(r"\b(?:without|no|don['’]t have|do not have|haven['’]t got) (?:a |my own )?(?:vps|server)\b", value):
        return "no_vps"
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
        "sql lite": "sqlite",
        "postgres sql": "postgresql",
        "mongo db": "mongodb_atlas",
        "cf kv": "cloudflare_kv",
        "tg database": "telegram_serverless_db",
        "sqlite3": "sqlite",
        "postgres": "postgresql",
        "postgresql": "postgresql",
        "managed sql": "postgresql",
        "managed postgres": "postgresql",
        "postgres database": "postgresql",
        "remote sql": "postgresql",
        "mysql": "mysql",
        "mariadb": "mysql",
        "mongo": "mongodb_atlas",
        "mongodb": "mongodb_atlas",
        "mongodb atlas": "mongodb_atlas",
        "supabase": "supabase_postgresql",
        "supabase postgres": "supabase_postgresql",
        "neon": "neon_postgresql",
        "neon postgres": "neon_postgresql",
        "turso": "turso_libsql",
        "libsql": "turso_libsql",
        "turso libsql": "turso_libsql",
        "cloudflare d1": "d1",
        "d1 database": "d1",
        "cloudflare kv": "cloudflare_kv",
        "kv": "cloudflare_kv",
        "durable object": "durable_objects",
        "durable objects": "durable_objects",
        "hyperdrive": "postgresql",
        "telegram serverless database": "telegram_serverless_db",
        "serverless database": "telegram_serverless_db",
        "telegram serverless kv": "telegram_serverless_kv",
        "telegram serverless cache": "telegram_serverless_cache",
        "cache": "cache",
        "redis": "redis",
        "r2": "object_store",
        "object storage": "object_store",
        "object store": "object_store",
    }
    return aliases.get(value, value)


def choose_database(
    deploy_target: str,
    stateful: bool,
    requested: str | None,
) -> tuple[str, dict[str, object]]:
    """Choose storage and explain the decision without asking the user to pick."""
    if requested:
        provider = requested
        source = "user-selected"
    elif not stateful:
        provider = "none"
        source = "automatic"
    elif deploy_target == "cloudflare_workers":
        provider = "d1"
        source = "automatic"
    elif deploy_target == "telegram_serverless":
        provider = "telegram_serverless_db"
        source = "automatic"
    else:
        provider = "sqlite"
        source = "automatic"

    defaults = {
        "none": {
            "type": "none", "role": "no durable state",
            "why": "No durable state was inferred, so a database would add unnecessary setup.",
            "tradeoffs": ["State will not survive process restarts unless added later."],
            "migration": "No schema migrations are needed.", "backup": "No database backup is needed.",
            "upgrade": "Add storage when the bot must retain users, orders, settings, or conversation state.",
            "template_status": "supported",
        },
        "sqlite": {
            "type": "embedded relational SQL", "role": "system of record for a single bot instance",
            "why": "SQLite is simple to operate for a small bot running as one persistent process.",
            "tradeoffs": ["Keep the database file on persistent storage.", "SQLite allows one writer at a time, so sustained concurrent writes or multiple replicas are an upgrade signal."],
            "migration": "Use ordered, versioned SQLite migrations and test them on a copy of production data.",
            "backup": "Back up the database file consistently and test restore before relying on it.",
            "upgrade": "Move to managed PostgreSQL before running multiple bot replicas or requiring sustained concurrent writes.",
            "template_status": "supported by the selected long-running starter",
        },
        "d1": {
            "type": "managed relational SQL", "role": "Worker system of record",
            "why": "D1 is the native relational database binding for a light Cloudflare Worker bot.",
            "tradeoffs": ["Use prepared statements and D1 batch operations.", "Check current database-size, request, and retention limits for the selected Cloudflare plan."],
            "migration": "Keep SQL migration files under version control and apply local migrations in tests before remote deploy.",
            "backup": "Choose and verify an export/restore and retention plan for the Cloudflare account.",
            "upgrade": "Use a managed PostgreSQL service through a tested Worker-compatible driver when data or concurrency needs exceed the D1 plan.",
            "template_status": "supported by templates/typescript-cloudflare",
        },
        "telegram_serverless_db": {
            "type": "platform-managed relational SQL", "role": "Serverless bot system of record",
            "why": "The built-in SQL database fits durable records without adding an external service to this constrained runtime.",
            "tradeoffs": ["The documented database does not support foreign keys.", "Stay within current platform limits and use the platform SDK."],
            "migration": "Deploy schema changes and run the separate platform migration command.",
            "backup": "Confirm the current platform export and retention options before storing irreplaceable business records.",
            "upgrade": "Move to an external managed SQL system or a VPS/container when platform database limits or workload guarantees require it.",
            "template_status": "supported by templates/telegram-serverless",
        },
        "telegram_serverless_kv": {
            "type": "platform key-value store", "role": "small keyed persistent state",
            "why": "The request explicitly selected the Serverless key-value store for simple keyed values.",
            "tradeoffs": ["Values are limited to 64 KB and TTL to 30 days.", "Consistent reads are rate-limited.", "Do not store relational orders or payment ledgers here."],
            "migration": "Version the value shape and keep a compatibility reader during key migrations.",
            "backup": "Use the platform's supported export or maintain a separate durable copy for data that cannot be recreated.",
            "upgrade": "Use the built-in SQL database when records need relational queries, durable history, or atomic updates.",
            "template_status": "supported by templates/telegram-serverless",
        },
        "cloudflare_kv": {
            "type": "distributed key-value store", "role": "globally cached keyed values",
            "why": "KV is designed for globally cached values that tolerate brief cross-location staleness.",
            "tradeoffs": ["Reads may be briefly stale in other locations after a write.", "KV does not provide relational transactions."],
            "migration": "Use versioned keys or a dual-read transition for key-shape changes.",
            "backup": "Export important keys where required and keep a durable source for business records.",
            "upgrade": "Use D1 or PostgreSQL for consistent relational updates and commerce state.",
            "template_status": "documented, no KV starter adapter",
        },
        "durable_objects": {
            "type": "stateful actor with SQLite-backed storage", "role": "serialized per-entity coordination",
            "why": "Durable Objects fit a single chat, room, user, or workflow that needs ordered state changes.",
            "tradeoffs": ["This is an actor model with per-object coordination, not a general SQL service for all bot data."],
            "migration": "Version Durable Object storage and include compatibility for deployed object instances.",
            "backup": "Use the documented Cloudflare recovery options and keep reconstructable data where practical.",
            "upgrade": "Add D1 or PostgreSQL when the bot needs cross-entity relational queries.",
            "template_status": "documented, no Durable Object starter adapter",
        },
        "postgresql": {
            "type": "managed relational SQL", "role": "portable transactional system of record",
            "why": "PostgreSQL fits concurrent orders, inventory, payments, and multiple bot instances.",
            "tradeoffs": ["A database service, credentials, backups, and a runtime-compatible driver must be configured."],
            "migration": "Use versioned SQL migrations and validate them against the selected provider before deployment.",
            "backup": "Enable provider backups and test a restore into a separate database.",
            "upgrade": "This is already the recommended upgrade for multiple replicas or sustained concurrent writes.",
            "template_status": "documented, adapter not present in current starters",
        },
        "supabase_postgresql": {
            "type": "managed PostgreSQL", "role": "transactional system of record with optional Supabase services",
            "why": "Supabase provides PostgreSQL plus optional auth, storage, and realtime features.",
            "tradeoffs": ["Choose the correct pooler mode and connection path for serverless or edge execution."],
            "migration": "Use PostgreSQL migrations and Supabase's supported deployment workflow.",
            "backup": "Set a provider retention/export policy and test restore.",
            "upgrade": "Use a pooler or dedicated plan when connection or capacity limits are reached.",
            "template_status": "documented, adapter not present in current starters",
        },
        "neon_postgresql": {
            "type": "managed serverless PostgreSQL", "role": "transactional system of record",
            "why": "Neon supplies PostgreSQL with serverless and edge-compatible access options.",
            "tradeoffs": ["Select a documented driver/pooler for the target runtime and account for plan-specific scaling behavior."],
            "migration": "Use PostgreSQL migrations and validate the selected driver against the target runtime.",
            "backup": "Configure retention and restore testing for the chosen plan.",
            "upgrade": "Choose a suitable compute/connection plan when cold starts or throughput no longer fit.",
            "template_status": "documented, adapter not present in current starters",
        },
        "turso_libsql": {
            "type": "SQLite-compatible remote SQL", "role": "edge-oriented relational database",
            "why": "Turso/libSQL fits teams that want SQLite-compatible SQL with a remote or edge deployment.",
            "tradeoffs": ["Use an HTTP-compatible client where TCP is unavailable and define embedded-replica synchronization explicitly."],
            "migration": "Keep SQLite-compatible migrations and test them against the selected libSQL service.",
            "backup": "Verify provider export, retention, and replica recovery behavior.",
            "upgrade": "Move to a centralized PostgreSQL service if replica synchronization or SQL compatibility becomes limiting.",
            "template_status": "documented, adapter not present in current starters",
        },
        "mongodb_atlas": {
            "type": "managed document database", "role": "document system of record",
            "why": "MongoDB fits data whose natural model and queries are nested documents.",
            "tradeoffs": ["Choose it for document access patterns, not solely because Telegram sends JSON.", "Review indexes, transaction needs, backups, and the selected client API."],
            "migration": "Version document schema changes and deploy compatible readers/writers.",
            "backup": "Configure Atlas backup/retention and verify restore procedures.",
            "upgrade": "Reconsider a relational database when joins, constraints, or multi-row commerce transactions dominate.",
            "template_status": "documented, adapter not present in current starters",
        },
        "mysql": {
            "type": "managed relational SQL", "role": "transactional system of record",
            "why": "MySQL/MariaDB fits an existing operational standard or required integration.",
            "tradeoffs": ["Confirm SQL dialect, driver support, transaction semantics, and backup policy for the chosen service."],
            "migration": "Use versioned provider-compatible SQL migrations.",
            "backup": "Configure automated backup and test restore.",
            "upgrade": "Choose a managed plan when one process cannot provide the needed availability or concurrency.",
            "template_status": "documented, adapter not present in current starters",
        },
        "redis": {
            "type": "in-memory key-value/data-structure service", "role": "cache, rate limits, or short-lived coordination",
            "why": "Redis is useful for expiring counters, cache entries, and coordination state.",
            "tradeoffs": ["Persistence and eviction depend on the selected service and configuration.", "Keep durable orders and payments in a system of record."],
            "migration": "Redis key formats need an explicit version and expiry plan.",
            "backup": "Do not rely on Redis backup as the only copy of business records.",
            "upgrade": "Add SQL when durable relational history or transactional constraints are required.",
            "template_status": "documented, adapter not present in current starters",
        },
        "object_store": {
            "type": "object storage", "role": "binary files and exports",
            "why": "Object storage is appropriate for media and generated files, with metadata in SQL.",
            "tradeoffs": ["Do not use it for relational records or expose public objects without an access policy."],
            "migration": "Version object key formats and maintain checksums and ownership metadata.",
            "backup": "Use lifecycle and replication settings appropriate to retention and recovery needs.",
            "upgrade": "Add SQL metadata when the bot needs searchable ownership, payment, or lifecycle records.",
            "template_status": "documented, adapter not present in current starters",
        },
    }
    decision = defaults.get(provider)
    if decision is None:
        decision = {
            "type": "unrecognized", "role": "unknown", "why": "The requested database name has no reviewed decision record.",
            "tradeoffs": [], "migration": "Do not generate migrations until the provider and driver are reviewed.",
            "backup": "Confirm backups before deployment.", "upgrade": "Choose a supported database from references/database-selection.md.",
            "template_status": "unsupported",
        }
    decision = {**decision, "provider": provider, "selection": source}

    target_support = {
        "vps_or_container": {"none", "sqlite"},
        "cloudflare_workers": {"none", "d1"},
        "telegram_serverless": {"none", "telegram_serverless_db", "telegram_serverless_kv"},
    }
    if provider not in target_support.get(deploy_target, {"none"}):
        decision["template_status"] = "provider-specific adapter required"
        decision["runtime_note"] = f"The current {deploy_target} starter does not contain a tested {provider} adapter. Keep this plan blocked until one is implemented and tested, or select its native default."
    return provider, decision


def infer_answers(request: str, explicit: Answers) -> Answers:
    """Recognize explicit preferences in prose. Structured answers take priority."""
    text = normalize(request) or ""
    inferred = Answers(**vars(explicit))
    if not inferred.hosting and re.search(r"\b(?:vps|docker|containers?|cloudflare|serverless|no server|without a server)\b", text):
        inferred.hosting = normalize_hosting(text) if "serverless" not in text or re.search(r"(?:telegram|tg) serverless|cloudflare", text) else "serverless"
    if not inferred.language:
        match = re.search(r"(?<!\w)(python|typescript|javascript|rust|golang|java|kotlin|csharp|cpp|c\+\+|c#|\.net|php|ruby)(?!\w)", text)
        if match:
            inferred.language = match[1]
        elif re.search(r"\b(?:using|in|with) go\b|\bgo bot\b", text):
            inferred.language = "go"
    if not inferred.api_type and re.search(r"\b(?:bot api|normal bot|bot token)\b", text):
        inferred.api_type = "bot_api"
    if not inferred.formatting:
        match = re.search(r"\b(hybrid|classic|rich text|rich messages?|html|markdownv2)\b", text)
        if match:
            inferred.formatting = match[1]
    if not inferred.database:
        match = re.search(r"\b(telegram serverless (?:database|kv|cache)|tg database|cloudflare kv|cf kv|d1|supabase|neon|turso|libsql|postgres(?:ql| sql)?|sqlite3?|sql lite|mongo(?:db| db)?(?: atlas)?|mysql|mariadb|redis)\b", text)
        if match:
            inferred.database = match[1]
    if not inferred.ui_language:
        matches = [(text.find(language), language.title()) for language in UI_LANGUAGE_NAMES if re.search(r"(?<!\w)" + re.escape(language) + r"(?!\w)", text)]
        distinct = sorted({position: language for position, language in matches if position >= 0}.items())
        if len(distinct) > 1:
            inferred.ui_language = ", ".join(language for _, language in distinct)
    if not inferred.payments:
        if re.search(r"\b(?:no|without|skip) (?:in[- ]bot |online )?payments?\b|\b(?:pay|cash) (?:at|on) pickup\b", text):
            inferred.payments = "no"
        elif re.search(r"\btelegram stars\b", text):
            inferred.payments = "stars"
    return inferred


def infer_features(request: str) -> list[str]:
    text = request.lower()
    found: list[str] = []
    for feature, terms in FEATURE_TERMS.items():
        if any(re.search(r"(?<!\w)" + re.escape(term) + r"(?:s|es|ing|ed)?(?!\w)", text) for term in terms):
            found.append(feature)
    mentioned_languages = sum(
        bool(re.search(r"(?<!\w)" + re.escape(language) + r"(?!\w)", text))
        for language in UI_LANGUAGE_NAMES
    )
    if mentioned_languages > 1 and "localized_ui" not in found:
        found.append("localized_ui")
    if "rich_messages" not in found:
        found.append("rich_messages")
    return found


def choose_client_library(language: str) -> str:
    return {
        "python": "Telethon",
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
        "python": "Direct Bot API with Python requests",
        "typescript": "grammY",
        "javascript": "Direct Bot API with Node.js fetch",
        "go": "go-telegram/bot",
        "rust": "teloxide",
        "c++": "Direct Bot API with C++ libcurl",
        "java": "Direct Bot API with Java HttpClient",
        "kotlin": "Direct Bot API with Kotlin/JVM HttpClient",
        "c#": "Direct Bot API with .NET HttpClient",
        "php": "Direct Bot API with PHP cURL",
        "ruby": "Direct Bot API with Ruby Net::HTTP",
    }.get(language, "grammY with raw Bot API fallback")


def build_plan(request: str, answers: Answers | None = None) -> Plan:
    text = request.strip()
    answers = infer_answers(text, answers or Answers())
    features = infer_features(text)
    payment_answer = normalize(answers.payments)
    if payment_answer in {"no", "none", "no payments", "skip", "cash", "cash at pickup", "cash on pickup"}:
        features = [feature for feature in features if feature != "payments"]
        payment_answer = "none"
    elif payment_answer and "payments" not in features:
        features.append("payments")
    feature_set = set(features)

    selected_api = normalize_api_type(answers.api_type)
    api_type = selected_api or ("client_api" if any(term in text.lower() for term in CLIENT_TERMS) else "bot_api")
    if "mtproto_session" not in feature_set and api_type == "client_api":
        features.append("mtproto_session")
        feature_set.add("mtproto_session")

    hosting = normalize_hosting(answers.hosting)
    if hosting is None and normalize(answers.language) in {"python", "rust", "go", "golang", "c++", "cpp", "c#", ".net", "csharp", "ruby", "php", "java", "kotlin"}:
        hosting = "vps_or_container"
    runtime = "long_running" if feature_set & HEAVY_FEATURES or api_type == "client_api" or hosting == "vps_or_container" else "event_driven"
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
    language_aliases = {"ts": "typescript", "js": "javascript", "node": "javascript", "csharp": "c#", ".net": "c#", "cpp": "c++", "golang": "go"}
    language = language_aliases.get(language, language)

    route_key = f"{api_type}:{deploy_target}:{language}"
    template_path = {
        "client_api:vps_or_container:python": "templates/python-client",
        "bot_api:vps_or_container:python": "templates/python",
        "bot_api:vps_or_container:go": "templates/go",
        "bot_api:vps_or_container:rust": "templates/rust",
        "bot_api:vps_or_container:java": "templates/java",
        "bot_api:vps_or_container:kotlin": "templates/kotlin",
        "bot_api:vps_or_container:c#": "templates/csharp",
        "bot_api:vps_or_container:c++": "templates/cpp",
        "bot_api:vps_or_container:php": "templates/php",
        "bot_api:vps_or_container:ruby": "templates/ruby",
        "bot_api:cloudflare_workers:typescript": "templates/typescript-cloudflare",
        "bot_api:cloudflare_workers:javascript": "templates/typescript-cloudflare",
        "bot_api:telegram_serverless:javascript": "templates/telegram-serverless",
    }.get(route_key)

    blockers: list[str] = []
    assumptions: list[str] = []
    questions: list[str] = []
    if hosting not in {None, "vps_or_container", "no_vps", "cloudflare_workers", "telegram_serverless", "serverless_unspecified"}:
        blockers.append("Unknown hosting preference. Choose a VPS/container, Cloudflare Workers or Telegram Serverless.")
    if re.search(r"\bmini apps?\b", text, re.I):
        blockers.append("Telegram Mini Apps are outside v1. Select a chat-based bot workflow.")
    if api_type == "client_api" and re.search(r"\b(?:mass[- ](?:add|invite|dm)|spam|scrape private|bulk unsolicited)\w*", text, re.I):
        blockers.append("Account abuse and private data scraping are unsupported. Limit automation to your own authorized data.")
    if payment_answer in {"stars", "telegram stars"} and re.search(r"\b(?:fruits?|physical goods|repair|salon|clinic|in[- ]person|on[- ]site|real[- ]world service)\b", text, re.I):
        blockers.append("Telegram Stars are for digital goods and services. A real-world good or service deposit needs a compatible external payment provider, verified server-side.")
    if runtime == "long_running" and no_vps and deploy_target in {"cloudflare_workers", "telegram_serverless"}:
        blockers.append("This request needs long-running or heavy work, but the selected no-VPS target cannot safely run it. Use a VPS/container or remove the heavy feature.")
    if api_type == "client_api" and deploy_target in {"cloudflare_workers", "telegram_serverless"}:
        blockers.append("MTProto sessions need a long-running runtime and durable secret storage. Use a VPS/container.")
    if deploy_target == "cloudflare_workers" and language not in {"typescript", "javascript"}:
        blockers.append("Cloudflare Workers requires a JavaScript or TypeScript project. Choose TypeScript/JavaScript or use a VPS/container for the selected language.")
    if deploy_target == "telegram_serverless" and language != "javascript":
        blockers.append("Telegram Serverless uses plain JavaScript in its documented runtime. Choose JavaScript or select another host for the selected language.")
    supported_bot_languages = {"python", "typescript", "javascript", "go", "rust", "c++", "java", "kotlin", "c#", "php", "ruby"}
    supported_client_languages = {"python"}
    if api_type == "bot_api" and language not in supported_bot_languages:
        blockers.append(f"No maintained Bot API template route is recorded for {language}. Choose one of the supported languages or request a reviewed community template.")
    if api_type == "client_api" and language not in supported_client_languages:
        blockers.append(f"No client API template route is recorded for {language}. Choose a supported MTProto or TDLib language before generation.")
    if template_path is None:
        blockers.append(f"No runnable starter template exists for {api_type}, {language}, on {deploy_target}. Choose a supported route before generation.")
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
    if "booking" in feature_set:
        questions.append("What services, slot durations, opening hours, booking window, and business timezone should the bot use? The bot must recheck availability when confirming a slot.")
    if "scheduled_jobs" in feature_set:
        questions.append("What timezone should recurring work use, and how should missed runs be recovered? Recommended default: UTC scheduling with an idempotent database scan for overdue work.")
    if "localized_ui" in feature_set and answers.ui_language is None:
        questions.append("Which locales should the bot support? Recommended default: the request language plus the additional language you name.")
    if "booking" in feature_set and "payments" in feature_set and answers.payments is None:
        questions.append("Which payment provider, country, and currency should handle the deposit? A deposit for a real-world service needs a compatible external provider and server-side payment verification.")
    if feature_set & {"marketplace", "booking"} and payment_answer and payment_answer not in {"stars", "telegram stars", "none"}:
        assumptions.append("The selected external payment method must be verified and implemented according to the provider's API and Telegram's current rules for the requested goods or services.")
    if feature_set & {"marketplace", "moderation", "booking"} and answers.admin_features is None:
        questions.append("What should admins be able to manage? Recommended default: basic owner-only controls.")
    if answers.ui_language is None and "localized_ui" not in feature_set:
        questions.append("What language should the bot use? Recommended default: the language of your request.")

    formatting = normalize_formatting(answers.formatting)
    stateful_features = feature_set & {"marketplace", "moderation", "payments", "quiz", "booking", "client_read_dialogs", "ai_chat"}
    requested_storage = normalize_storage(answers.database)
    storage, database_decision = choose_database(deploy_target, bool(stateful_features), requested_storage)
    if database_decision.get("runtime_note"):
        blockers.append(str(database_decision["runtime_note"]))
    if storage == "telegram_serverless_kv" and feature_set & {"marketplace", "payments", "quiz", "booking"}:
        blockers.append("Use Telegram Serverless SQL for conditional quiz progress, orders, payment records, or booking reservations. KV cannot replace these transactions.")
    if requested_storage is None and stateful_features:
        assumptions.append(f"Database choice: {database_decision['provider']}. {database_decision['why']}")
    if storage == "d1":
        assumptions.append("Cloudflare D1 uses a persistent relational binding with SQL migrations. Local SQLite files do not persist in Workers.")
    if storage == "telegram_serverless_db":
        assumptions.append("Telegram Serverless's built-in SQL database is selected. Deploy the schema and run platform migrations when it changes.")
    if storage == "sqlite":
        assumptions.append("SQLite is selected for one small persistent bot process. Use PostgreSQL before multiple replicas or sustained concurrent writes.")
    if api_type == "client_api":
        library = choose_client_library(language)
    else:
        library = choose_bot_library(language, deploy_target, feature_set)
    if "payments" in feature_set:
        assumptions.append("Payment type must match the goods and Telegram's rules. Stars are used for Telegram digital goods. Payment payloads must be verified server-side.")
    if "booking" in feature_set:
        assumptions.append("A booking is not confirmed until durable state and a transaction-safe availability check prevent overlapping reservations. Persist timezone-aware slot instants, not display strings.")
    if "scheduled_jobs" in feature_set:
        assumptions.append("Keep scheduled handlers bounded and idempotent, and define timezone, missed-run recovery, and duplicate-run behavior for the selected host.")
    if formatting == "classic":
        assumptions.append("Use classic formatting and escape all dynamic values.")
    elif "rich_messages" in feature_set:
        assumptions.append("Rich output is enabled with classic fallback. Custom emoji IDs will come from configuration and include normal emoji fallbacks.")
    if answers.ui_language is None:
        assumptions.append("The bot UI language follows the user's request language unless changed.")
    if api_type == "client_api":
        assumptions.append("User-account automation is opt-in and will reject spam, scraping private data, mass adding, and account abuse.")

    validation_requirements: list[str] = []
    if "payments" in feature_set:
        validation_requirements.extend(["payment_payloads_server_verified", "payment_state_persisted"])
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
    if "booking" in feature_set:
        validation_requirements.extend([
            "booking_state_persisted",
            "availability_checked_at_confirmation",
            "overlapping_bookings_prevented_transactionally",
            "business_timezone_defined",
        ])
    if "scheduled_jobs" in feature_set:
        validation_requirements.extend([
            "scheduled_handler_bounded",
            "scheduled_work_idempotent",
            "schedule_timezone_defined",
            "missed_run_policy_defined",
        ])
    if "localized_ui" in feature_set:
        validation_requirements.append("translation_catalog_tested_for_requested_locales")

    references = ["references/decision-engine.md", "references/safety-and-quality.md", "RESEARCH/official_telegram.md"]
    if "rich_messages" in feature_set:
        references.append("references/rich-messages.md")
    if "booking" in feature_set:
        references.append("references/booking.md")
    if api_type == "client_api":
        references.append("RESEARCH/client_api.md")
    if deploy_target in {"cloudflare_workers", "telegram_serverless"}:
        references.append("RESEARCH/hosting.md")
    references.append("RESEARCH/library_matrix.md")
    if stateful_features or answers.database:
        references.append("references/database-selection.md")

    return Plan(
        intent=text,
        features=features,
        api_type=api_type,
        runtime=runtime,
        language=language,
        library=library,
        storage=storage,
        deploy_target=deploy_target,
        template_path=template_path,
        formatting=formatting,
        payments=payment_answer or "unspecified",
        premium_owner=normalize(answers.premium_owner) or "unknown",
        ui_language=normalize(answers.ui_language) or "language of request",
        admin_features=normalize(answers.admin_features) or ("basic owner-only controls" if feature_set & {"marketplace", "moderation"} else "none requested"),
        database_decision=database_decision,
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

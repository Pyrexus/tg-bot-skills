#!/usr/bin/env python3
"""Render the evidence-backed library matrix from collected metadata."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
metadata = json.loads((ROOT / "RESEARCH" / "library_metadata.json").read_text(encoding="utf-8"))
by_repo = {row.get("repo"): row for row in metadata["entries"] if row.get("repo")}

EVIDENCE = {
    "aiogram/aiogram": ("Python", "Bot API", "unverified", "rich blocks unverified", "Release date matches 10.5, but a release date alone is not proof. Keep raw HTTP fallback."),
    "python-telegram-bot/python-telegram-bot": ("Python", "Bot API", "unverified", "unverified", "Current package metadata was collected, but 10.5 coverage was not proven by the inspected upstream evidence."),
    "eternnoir/pyTelegramBotAPI": ("Python", "Bot API", "verified 10.5 badge", "entity formatting, rich blocks unverified", "README evidence supports 10.5. Verify rich block constructors before generation."),
    "kurigram-org/kurigram": ("Python", "MTProto/client", "not applicable", "client API, rich Bot API n/a", "Active Pyrogram fork. Record the generated MTProto layer separately."),
    "yagop/node-telegram-bot-api": ("TypeScript/JavaScript", "Bot API", "verified 10.5 badge", "wire coverage, rich detail unverified", "Raw one-to-one API mapping is available. Prefer raw requests for unsupported types."),
    "telegraf/telegraf": ("TypeScript/JavaScript", "Bot API", "lagging evidence, README says 7.1", "unverified", "Do not use for 10.5-only features without raw API fallback."),
    "grammyjs/grammY": ("TypeScript/JavaScript", "Bot API", "verified 10.5 badge", "rich detail unverified", "Use generated types and test rich/ephemeral paths before shipping."),
    "mtcute/mtcute": ("TypeScript/JavaScript", "MTProto/client", "layer unverified", "client API", "Maintained client. Compare generated schema against the current official layer."),
    "gram-js/gramjs": ("TypeScript/JavaScript", "MTProto/client", "layer unverified, release stale", "client API", "Last tagged release is old. Treat as maintenance risk and offer mtcute instead."),
    "tucnak/telebot": ("Go", "Bot API", "unverified", "unverified", "Evidence does not prove 10.5. Use raw API fallback for newer methods."),
    "gotd/td": ("Go", "MTProto/client", "layer unverified", "client API", "Generated MTProto API access. Record the schema layer in the generated project."),
    "go-telegram/bot": ("Go", "Bot API", "verified 10.5", "rich block models present, ephemeral detail to verify", "Strong current candidate for Go Bot API projects."),
    "mymmrac/telego": ("Go", "Bot API", "verified 10.5 badge", "generated 1:1 API, rich detail unverified", "Use for standard Bot API generation after CI tests."),
    "teloxide/teloxide": ("Rust", "Bot API", "unverified", "unverified", "Do not claim 10.5 support without generated-type verification."),
    "ayrat555/frankenstein": ("Rust", "Bot API", "verified 10.5 README claim", "one-to-one structures, rich detail unverified", "Suitable for Rust Bot API generation after a compile/test check."),
    "reo7sp/tgbot-cpp": ("C++", "Bot API", "unverified", "unverified", "Use raw HTTPS or TDLib when current API coverage is required."),
    "tdlib/td": ("C++", "MTProto/client", "layer unverified", "client API", "Official client library. Native build and persistent local database are required."),
    "rubenlagus/TelegramBots": ("Java", "Bot API", "unverified", "unverified", "Framework release number is not a Bot API version."),
    "pengrad/java-telegram-bot-api": ("Java", "Bot API", "lagging, README says 10.4", "unverified", "Use raw API fallback for 10.5 features."),
    "InsanusMokrassar/TelegramBotAPI": ("Kotlin", "Bot API", "verified 10.5 badge", "rich detail unverified", "Candidate for Kotlin generation after CI validation."),
    "vendelieu/telegram-bot": ("Kotlin", "Bot API", "unverified", "unverified", "Keep as optional template until current coverage is proven."),
    "TelegramBots/Telegram.Bot": ("C#/.NET", "Bot API", "verified 10.5 badge", "rich detail unverified", "Candidate for .NET generation after CI validation."),
    "wiz0u/WTelegramClient": ("C#/.NET", "MTProto/client", "layer unverified", "client API", "Client API library, not a Bot API wrapper."),
    "php-telegram-bot/core": ("PHP", "Bot API", "unverified", "unverified", "Use raw HTTPS fallback for unsupported methods."),
    "danog/MadelineProto": ("PHP", "MTProto/client", "layer unverified", "client API", "AGPL-3.0. Warn about user-account safety and session secrets."),
    "irazasyed/telegram-bot-sdk": ("PHP", "Bot API", "unverified", "unverified", "Verify support per generated API surface."),
    "SergiX44/Nutgram": ("PHP", "Bot API", "lagging, README says 10.4", "unverified", "Use raw API fallback for 10.5-only features."),
    "atipugin/telegram-bot-ruby": ("Ruby", "Bot API", "unverified", "unverified", "GitHub metadata was available, but Bot API support evidence remains unverified."),
}

lines = [
    "# Library matrix",
    "",
    f"Metadata collected on **{metadata['collected_on']}**. GitHub release and commit fields come from the official GitHub API. Bot API and MTProto support claims are a separate evidence judgment.",
    "",
    "`verified` means an upstream README, release note, or generated API statement explicitly supported the claim. `unverified` means the builder must test or use raw requests. MTProto libraries are never assigned a Bot API version.",
    "",
    "| Language | Repository | Mode | Latest release | Last push | HEAD commit | License | Bot API 10.5 / layer | Rich support | Decision note |",
    "|---|---|---|---|---|---|---|---|---|---|",
]

for repo, row in by_repo.items():
    if repo not in EVIDENCE:
        continue
    language, mode, support, rich, note = EVIDENCE[repo]
    lines.append(
        f"| {language} | [{repo}](https://github.com/{repo}) | {mode} | {row.get('latest_release', 'unverified')} ({row.get('release_date', '')[:10] or 'n/a'}) | {row.get('last_push', '')[:10] or 'n/a'} | `{row.get('last_commit', 'unverified')}` | {row.get('license', 'unverified')} | {support} | {rich} | {note} |"
    )

for language, url, mode, support, rich, note in [
    ("Python", "https://codeberg.org/Lonami/Telethon", "MTProto/client", "layer unverified", "client API", "Codeberg upstream. Record the generated schema layer and session behavior."),
    ("Rust", "https://codeberg.org/Lonami/grammers", "MTProto/client", "layer unverified", "client API", "Codeberg upstream. Record the generated schema layer and session behavior."),
]:
    lines.append(f"| {language} | [{url}]({url}) | {mode} | unverified (n/a) | n/a | `unverified` | unverified | {support} | {rich} | {note} |")

(ROOT / "RESEARCH" / "library_matrix.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"rendered {len(lines) - 8} evidence rows")

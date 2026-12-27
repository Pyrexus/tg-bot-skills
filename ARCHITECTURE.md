# Telegram Bot Builder architecture

Status: Phase 1 research baseline plus the first implementation skeleton. Reviewed on **2026-12-27**.

## Product boundary

The skill receives a plain-language bot request and produces a tested project with source code, configuration, documentation, tests, and deployment files. Version 1 covers Bot API bots and user-account/client API projects. Mini Apps are designed as a future extension and are outside v1.

The skill must be honest about evidence. It may generate code only after checking the selected library's support for the required feature, running the generated project's checks, and stating what was not run.

## Lazy-loading skill layout

`SKILL.md` stays short and routes the agent to focused references only when they are needed.

```text
SKILL.md
ARCHITECTURE.md
ROADMAP.md
HANDOFF.md
RESEARCH/
references/
  decision-engine.md
  safety-and-quality.md
  rich-messages.md
  hosting.md
  libraries/
templates/<language>/
scripts/
examples/
evals/
```

The agent should load only the reference for the current decision. For example, a light webhook bot does not need MTProto session guidance.

## Decision engine

The engine follows this order.

1. **Intent**. Extract the bot's purpose, audience, commands, events, content, integrations, language, and success criteria from the first message.
2. **Features**. Normalize the request into capabilities such as keyboards, rich blocks, media, payments, moderation, scheduled work, PDF generation, AI streaming, storage, admin roles, and user-account actions.
3. **API type**. Select Bot API by default. Select a client API only when the request requires a user account, dialogs, client-only updates, or MTProto behavior.
4. **Runtime**. Classify the work as light event-driven, long-running, CPU-heavy, media-heavy, scheduled, or session-based.
5. **Language**. Respect an explicit preference. Otherwise choose the language with the strongest support for the feature set and deployment target.
6. **Library**. Select the best maintained library whose evidence covers the required API features. Use the raw HTTPS Bot API when a library lags or cannot represent a current type. Never silently downgrade a required feature.
7. **Storage**. Choose no storage, SQLite, a managed SQL database, a key-value store, or an object store based on durability, concurrency, and host limits.
8. **Deploy target**. Select VPS/container, Cloudflare Workers, Telegram Serverless, managed functions, or another target only when the runtime can satisfy the bot's work. Heavy work without a suitable host becomes a visible blocker with options.
9. **Project plan**. Emit the file tree, pinned dependencies, environment variables, deployment files, tests, migration files, README, and troubleshooting notes.
10. **Verification**. Install, build, lint, run tests, run static secret checks, and execute safe API-independent smoke tests. Use live Telegram requests only with user-provided credentials and explicit authorization.

## Intake behavior

The first reply extracts all possible requirements and asks one short round of questions only for choices that change the build. The recommended defaults are a Bot API bot, hybrid formatting, a VPS/container for heavy work, SQLite for a small single-instance bot, and a managed SQL database for concurrent production use. The agent states assumptions in plain language and replies in the user's language.

The questions are hosting, Bot API versus user account, rich/classic/hybrid formatting, whether the bot owner has Premium for custom emoji, database needs, payments, admin features, and UI language. A user-account request also gets the safety warning before generation.

## Runtime routing

| Workload | Preferred route |
|---|---|
| Light Bot API events without a server | TypeScript with grammY on Cloudflare Workers using webhooks, or plain JavaScript on Telegram Serverless when the restrictions fit |
| Bounded Telegram-native reminders and scheduled maintenance | Telegram Serverless tasks/schedules are available, though the planner conservatively routes scheduled jobs to VPS/container per the product brief |
| Standard bot with durable state | Python, TypeScript, Go, Rust, Java, Kotlin, C#, PHP, or Ruby on a container or VPS |
| PDF, media processing, long-running jobs, queue workers | VPS or container with a long-running process |
| MTProto session or user-account automation | VPS/container and a maintained client library |
| API feature newer than the selected wrapper | Raw HTTPS Bot API request with explicit type validation |

## Formatting and interaction

Rich messages are the default where the selected client and library support them. Classic HTML, MarkdownV2, and explicit entities remain available. Hybrid mode sends rich blocks when possible and a safe classic fallback otherwise. The generator validates UTF-8 length, block count, nesting, media attachments, table dimensions, and any feature-specific limit before sending.

Generated projects may use inline keyboards, reply keyboards, and rich-message buttons. Rich button styles are `primary`, `success`, `danger`, and `link`. `link` is used only where Telegram permits it. Button color follows meaning, with success for confirm or buy actions and danger for delete or cancel actions.

Premium custom emoji IDs are configuration values. The generator requires a normal emoji fallback and degrades without errors when Premium or chat rules do not permit the custom emoji.

## Generated project contract

Every generated project contains an entry point, handlers, services, a database layer, migrations, pinned dependencies, `.env.example`, `.gitignore`, a README, deployment files, error handling, retry-after handling, structured logging, tests, and a secrets checklist. The README includes BotFather steps, local setup, deploy, rollback, troubleshooting, and the exact test commands that were run.

## Security and refusal rules

Tokens, API IDs, API hashes, session strings, and private keys never appear in source or commits. Webhook secrets, callback data, admin rights, payment payloads, and Mini App or login data are validated. User-account requests for spam, mass adding, private-data scraping, fake engagement, or account abuse are refused.

## Test and update plan

Each template has install, build, lint, unit, and static secret checks in CI. Evals cover the fruit marketplace with and without a VPS, a PDF bot, group moderation, AI streaming, Telegram Serverless quiz, user-account automation, and a vague one-line request.

The update workflow fetches the official Bot API Markdown index, types index, changelog, schema, and hosting documentation. It regenerates the coverage matrix, compares library evidence, runs template CI, and records any new unsupported feature. A new Telegram API version blocks a release when a required feature has no safe representation or raw fallback.

# Telegram Bot Builder architecture

Status: planner, database guidance, starter routes, and a starter-copying generator are implemented. Reviewed on **2026-12-27**.

## Product boundary

The skill agent receives a plain-language request, selects a validated starter, then adapts and tests that project. `scripts/generate_project.py` copies the starter and writes the request, plan, assumptions, and database decision. The copier does not write arbitrary feature handlers. Version 1 covers Bot API bots and a self-only Python Telethon starter. Mini Apps are designed as a future extension and are outside v1.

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
  booking.md
  safety-and-quality.md
  rich-messages.md
  hosting.md
  libraries/
templates/<language-or-runtime>/
scripts/
examples/
evals/
```

The agent should load only the reference for the current decision. For example, a light webhook bot does not need MTProto session guidance.

Before building, the agent searches `references/feature-index.json` through `scripts/lookup.py`, checks current official Telegram docs online starting with `https://core.telegram.org/llms.txt`, and opens only the references for requested features. If no index entry matches, it follows the universal source order in `SKILL.md` and continues with a tested fallback.

## Decision engine

The engine follows this order.

1. **Intent**. Extract the bot's purpose, audience, commands, events, content, integrations, language, and success criteria from the first message.
2. **Features**. Normalize the request into capabilities such as keyboards, rich blocks, media, payments, appointment booking, localization, moderation, scheduled work, PDF generation, AI streaming, storage, admin roles, and user-account actions. Keep customer slot selection separate from recurring background jobs.
3. **API type**. Select Bot API by default. Select a client API only when the request requires a user account, dialogs, client-only updates, or MTProto behavior.
4. **Runtime**. Classify the work as light event-driven, long-running, CPU-heavy, media-heavy, scheduled, or session-based.
5. **Language**. Respect an explicit preference. Otherwise choose the language with the strongest support for the feature set and deployment target.
6. **Library**. Select the best maintained library whose evidence covers the required API features. Use the raw HTTPS Bot API when a library lags or cannot represent a current type. Never silently downgrade a required feature.
7. **Storage**. Choose no storage, SQLite, PostgreSQL, a document database, a key-value store, a cache, or object storage based on data shape, durability, concurrency, and host limits. Use `references/database-selection.md` and explain the choice, migrations, backup/restore, portability, cost/limits, and upgrade trigger. Do not ask users to pick a database unless their existing provider or a compliance/cost constraint changes the implementation.
8. **Deploy target**. Select VPS/container, Cloudflare Workers, Telegram Serverless, managed functions, or another target only when the runtime can satisfy the bot's work. Heavy work without a suitable host becomes a visible blocker with options.
9. **Project plan**. Copy the selected starter, then implement request-specific handlers and domain files. Keep pinned dependencies, environment variables, deployment files, migrations, README, and troubleshooting notes consistent with the chosen route. Bounded recurring work may use a platform-native scheduler when its timezone, delivery, retry, overlap, and missed-run semantics fit the request. Per-user schedules need durable state and recovery rules.
10. **Verification**. Install, build, lint, run tests, run static secret checks, and execute safe API-independent smoke tests. Use live Telegram requests only with user-provided credentials and explicit authorization.

Label a route **supported** for a request only when the selected language/runtime and requested behavior have been exercised by tests. Otherwise label the feature or route **experimental**, keep the test boundary explicit, and do not infer broad API parity from a passing starter smoke test.

## Intake behavior

The first reply extracts all possible requirements and asks one short round of questions only for choices that change the build. The recommended defaults are a Bot API bot, hybrid formatting, a VPS/container for heavy work, SQLite for a small single-instance bot, and PostgreSQL for concurrent production use. The agent selects database storage automatically and states assumptions in plain language and replies in the user's language.

The questions are hosting, Bot API versus user account, rich/classic/hybrid formatting, whether the bot owner has Premium for custom emoji, payments, admin features, and UI language. A booking request also needs the service rules, business timezone, availability constraints, and deposit-provider choice when applicable. Ask about a database only for an existing-provider, region, compliance, or material cost constraint. A user-account request also gets the safety warning before generation.

## Runtime routing

| Workload | Preferred route |
|---|---|
| Light Bot API events without a server | TypeScript with grammY on Cloudflare Workers using webhooks, or plain JavaScript on Telegram Serverless when the restrictions fit |
| Bounded Telegram-native reminders and scheduled maintenance | Telegram Serverless tasks/schedules or Cloudflare Cron Triggers, with idempotency and missed-run behavior defined |
| Standard bot with durable state | Python, TypeScript, Go, Rust, Java, Kotlin, C#, PHP, or Ruby on a container or VPS |
| PDF, media processing, long-running jobs, queue workers | VPS or container with a long-running process |
| MTProto session or user-account automation | VPS/container and a maintained client library |
| API feature newer than the selected wrapper | Raw HTTPS Bot API request with explicit type validation |

## Formatting and interaction

Rich messages are the default where the selected client and library support them. Classic HTML, MarkdownV2, and explicit entities remain available. Hybrid mode sends rich blocks when possible and a safe classic fallback otherwise. Python, Cloudflare, and Serverless starters include rich-message examples and shape checks. Other starters need feature-specific adaptation before such support can be claimed.

Generated projects may use inline keyboards, reply keyboards, and rich-message buttons. Rich button styles are `primary`, `success`, `danger`, and `link`. `link` is used only where Telegram permits it. Button color follows meaning, with success for confirm or buy actions and danger for delete or cancel actions.

Premium custom emoji IDs are configuration values. Generated projects need a normal emoji fallback and must degrade without errors when Premium or chat rules do not permit the custom emoji.

## Generated project contract

Each starter supplies an entry point, environment example, README, deployment setup, and a baseline test suite. Storage, migrations, error handling, retry behavior, logging, and feature coverage vary by starter. The skill agent checks and adds the pieces needed by the request before calling its output deploy-ready. The generated `BOT_SPEC.md` records assumptions and unanswered questions. The exact test commands and results must be reported.

Before implementation, show a short setup checklist limited to the bot's needs. Document every generated environment variable, ignore `.env`, explain where credentials come from, and validate configuration at startup. For Bot API projects, use `getMe` to validate the token when network access is available and keep the check mocked in offline tests. Do not request secrets in chat.

## Security and refusal rules

Tokens, API IDs, API hashes, session strings, and private keys never appear in source or commits. Webhook secrets, callback data, admin rights, payment payloads, and Mini App or login data are validated. User-account requests for spam, mass adding, private-data scraping, fake engagement, or account abuse are refused.

## Test and update plan

CI has a workflow for each listed starter family. Evals check the main routing scenarios and selected safety invariants. They do not build every generated bot or establish live deployment behavior. Fresh-agent validation is still required before a release.

The update workflow fetches the official Bot API Markdown index, types index, changelog, schema, and hosting documentation. It regenerates the coverage matrix, compares library evidence, runs template CI, and records any new unsupported feature. A new Telegram API version blocks a release when a required feature has no safe representation or raw fallback.

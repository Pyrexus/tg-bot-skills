# Project handoff

Updated **2026-12-27** for `Pyrexus/tg-bot-skills`, branch `main`.

## Current state

- The Bot API 10.5 snapshot inventories 194 methods, 426 types, and 30 update fields. The 650 entries are cross-checked against Telegram's full specification. 479 introduction versions have numbered changelog evidence. 171 remain unresolved with per-entry reasons.
- `scripts/plan_bot.py` selects an API type, runtime, language, library, storage, deploy target, and existing starter. `scripts/check_plan.py` checks those choices against the capability catalog.
- The planner recognizes appointment booking, deposits, multiple locales, and scheduled reminders. Booking checks require durable state, an atomic availability recheck, overlap prevention, and a business timezone. This is planning guidance. No starter implements the complete booking or production deposit flow.
- Bounded recurring tasks can use a native scheduler only when its timing, retry, overlap, and missed-run behavior fit. Long polling, heavy work, and client sessions still need a suitable long-running route.
- `scripts/generate_project.py` copies a starter and writes the plan and `BOT_SPEC.md`. It does not implement arbitrary request-specific business logic. The skill agent must complete and test that work before claiming deploy readiness.
- Runnable Bot API starter directories exist for Python, Go, Rust, Java, Kotlin, C#, C++, PHP, Ruby, Cloudflare Workers, and Telegram Serverless. The Python Telethon starter is the only client-account route and is restricted to self-only examples.
- Database selection is automatic. Runnable adapters cover SQLite, D1, and Telegram Serverless SQL/KV/cache. Other database choices are documented and blocked unless an adapter exists for the requested runtime.
- The Python Bot API starter has an opt-in fruit pickup example with no payment calls. Three Bot API starters record demo Telegram Stars receipts idempotently, but do not implement production payment lifecycle operations.
- The package builder produces plain-skill installs, ZIPs, Codex plugins/marketplaces, and Claude Code plugins from the same allowlist.

## Checks completed

- `python -m unittest discover -s tests -v` — **79 passed**.
- `python scripts/run_evals.py` — **11/11 passed**.
- `python scripts/validate_research.py` — **650 coverage rows and 30 library evidence records**.
- `python scripts/check_api_version.py` — snapshot current at 10.5.
- `python scripts/check_secrets.py` — passed.
- Python Bot API starter — **70 passed**. Python Telethon starter — **8 passed**.
- Cloudflare — TypeScript typecheck and **17 tests passed**.
- Telegram Serverless — **19 tests passed**.
- Rust — format check and locked offline tests passed, including 2 integration tests.
- Go, Java, Kotlin, C#, PHP, and Ruby commands passed in agent-reported environments. Their toolchains were not independently rerun in the root shell.
- Fresh-install forward test exercised a quiz request and an uncovered repair appointment with deposit. It found weak booking, deposit, and bilingual detection. Planner and eval coverage now includes these cases. The target starter still requires a real booking and payment implementation.
- Codex marketplace add/install passed in an isolated `CODEX_HOME`. Claude Code plugin validation passed with a non-blocking missing-icon warning. Neither plugin was invoked in a full interactive session.
- Skill Creator quick validation, working-tree and staged whitespace checks, and the secret scan passed.

All checks were offline. No bot token, live Telegram request, deployed webhook, remote database, payment, refund, or product fulfillment was tested.

## Remaining work

1. Run the current hosted CI matrix. C++, container image builds, and Linux checks are unconfirmed for this working tree.
2. Exercise interactive skill discovery in Codex and Claude Code.
3. Improve the generator so it can implement arbitrary request-specific handlers and provider integrations instead of only selecting and copying a starter.
4. Complete feature-specific parity checks across the 12 starters. Command, rich-message, payment, moderation, and streaming support differs by route.
5. Implement production payment lifecycle work, including provider selection, `/paysupport`, fulfillment, refunds, and reconciliation.
6. Keep current API/provider evidence fresh. 171 historical introduction versions remain unresolved because the changelog has no matching numbered introduction.

## Safety and scope decisions

- Keep Mini App construction deferred while still documenting available Bot API button types and existing-app launch buttons.
- Never claim an adapter, provider, library, runtime, API method, or feature works beyond its actual tests.
- Keep tokens, API IDs, API hashes, session strings, and payment credentials out of source, chat, logs, and commits.
- Treat callback payloads, administrator rights, webhook secrets, payment data, and user-account actions as untrusted until validated.
- Preserve automatic database selection unless the user supplies an existing provider, compliance, region, or material cost requirement.

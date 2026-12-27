# Project handoff

Updated **2026-12-27** for `Pyrexus/tg-bot-skills`, branch `main`.

## Current tree

- The Bot API 10.5 snapshot inventories 194 methods, 426 types, and 30 update fields. The 650 entries are cross-checked against the official full specification. 479 introduction versions have numbered changelog evidence. 171 remain unresolved with per-entry reasons.
- `scripts/plan_bot.py` selects an API type, runtime, language, library, storage, deploy target, and an existing starter path. `scripts/check_plan.py` validates the route and selected provider.
- `scripts/generate_project.py` copies a selected starter into a new folder and writes a plan and `BOT_SPEC.md`. It does not implement arbitrary request-specific business logic. The skill agent must complete and test that work before claiming deploy readiness.
- Runnable Bot API starter directories exist for Python, Go, Rust, Java, Kotlin, C#, C++, PHP, Ruby, Cloudflare Workers, and Telegram Serverless. The Python Telethon starter is the only runnable client-account path and is restricted to self-only examples.
- Database selection is automatic. Runnable adapters cover SQLite, D1, and Telegram Serverless SQL/KV/cache. Other database choices are documented and are blocked unless an adapter exists for the requested runtime.
- The Python Bot API starter has an opt-in fruit pickup order example with no payment calls. Three Bot API starters record demo Telegram Stars receipts idempotently. They do not implement production payment lifecycle operations.
- The reference comparison records upstream commits `83158d89a133291c768d3ff262212235b914fdbb` and `bd9135c57fe6d1e7130375eb1f453af188dfd1bc`, verified on 2026-12-27.

## Checks completed in the root workspace

- `python -m unittest discover -s tests -v` — 50 passed.
- `python scripts/run_evals.py` — 9/9 passed.
- `python scripts/validate_research.py` — 650 coverage rows and 30 library evidence records.
- `python scripts/check_secrets.py` — passed.
- Python Bot API and Telethon tests — 48 passed combined; compile checks passed.
- Cloudflare: `npm run typecheck` and 17 unit tests passed.
- Telegram Serverless: 19 tests passed.
- Rust: `cargo fmt --check` and `cargo test --locked --offline` passed with 2 integration tests.
- Go, Java, Kotlin, C#, PHP, and Ruby commands passed in agent-reported environments. The toolchains are not installed in the current root shell.
- Current-tree hosted CI and C++ builds are not yet confirmed.

Checks are offline and do not verify Telegram credentials, deployment, webhook delivery, remote database behavior, payment processing, refunds, or product fulfillment.

## First remaining actions

1. Review `git status` and `git diff --check`, then stage and commit the completed features in meaningful changes.
2. Push to `origin/main`, which the user previously authorized, and wait for all newly triggered GitHub Actions runs.
3. Fix failures and rerun the affected jobs. Record exact CI results.
4. Forward-test installation and project generation with a fresh agent in an isolated directory.
5. Continue the full project generator and feature parity work. Do not represent starter copying as complete business-bot generation.
6. Keep the final report clear about production payments, unresolved historical introduction dates, and all offline-only checks.

## Decisions

- Preserve automatic database selection unless the user gives an existing-provider, compliance, region, or material cost requirement.
- Never claim that an adapter, provider, library, runtime, API method, or feature works without evidence appropriate to that claim.
- Route polling, heavyweight work, and client-account sessions to a suitable long-running host.
- Keep credentials and MTProto session files out of source control and logs.
- Treat callback payloads, administrator rights, webhook secrets, payment data, and user-account actions as untrusted until checked.
- Mini Apps remain out of scope for v1.

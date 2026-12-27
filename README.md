# TG Bot Skills

An open-source agent skill that turns a plain-language Telegram bot request into a tested, deploy-ready project.

## Implementation status

The repository includes a deterministic request planner, a safe starter copier, and 11 Bot API starter directories plus one Python Telethon client-account starter. The planner selects only routes with a matching starter, selects storage automatically, and reports database rationale, trade-offs, migrations, backup guidance, and upgrade triggers. The Python Bot API starter includes an opt-in fruit pickup order flow. Python, grammY/Cloudflare, and Telegram Serverless also contain Stars demo checkout validation and receipt ledgers. The other language starters are smaller polling foundations with uneven feature coverage.

The project copier creates a new folder from a starter and writes `BOT_SPEC.md` and `SKILL_PLAN.json`. It does not implement every business feature from the request by itself. The agent using this skill must adapt the copied project, run its checks, and report what still needs provider credentials or live verification. In particular, production card payments, fulfillment integrations, and broad feature parity across all languages remain unfinished. Mini Apps are deferred from v1.

## Start here

- [`HANDOFF.md`](HANDOFF.md) summarizes checked behavior, test results, and remaining release work.
- [`ARCHITECTURE.md`](ARCHITECTURE.md) defines the decision engine and lazy-loading layout.
- [`references/feature-index.json`](references/feature-index.json) maps bot features to references, templates, and scripts. Search it with `python scripts/lookup.py "media album"`.
- [`references/onboarding.md`](references/onboarding.md) gives a beginner setup checklist and token/session safety guidance.
- [`references/media.md`](references/media.md) routes plain-language media requests and records current Bot API transport limits.
- [`RESEARCH/hosting.md`](RESEARCH/hosting.md) documents Cloudflare Cron Triggers and Telegram Serverless background tasks, including their timing and missed-run limits.
- [`references/bot-playbooks.md`](references/bot-playbooks.md) covers shops, AI, games/RPGs, moderation, file transfer, and button-driven bots.
- [`references/booking.md`](references/booking.md) covers durable appointment reservations, slot concurrency, deposits, timezones, and the tests needed before claiming a booking flow works.
- [`references/ai-providers.md`](references/ai-providers.md) records AI provider boundaries and tested versus experimental routes.
- [`RESEARCH/pattern-projects.md`](RESEARCH/pattern-projects.md) records reviewed, licensed project examples, their useful patterns, and what they do not prove.
- [`references/database-selection.md`](references/database-selection.md) explains database choices, provider fit, migrations, backups, portability, and upgrade triggers.
- [`templates/README.md`](templates/README.md) lists every runnable route, its language/runtime, API approach, and storage example.
- [`ROADMAP.md`](ROADMAP.md) lists ordered build tasks.
- [`RESEARCH/`](RESEARCH/) contains dated sources, API notes, hosting research, library metadata, and the generated Bot API coverage snapshot.
- [`scripts/generate_bot_api_matrix.py`](scripts/generate_bot_api_matrix.py) refreshes the method, type, and update inventory from Telegram's official Markdown pages.
- [`templates/python/`](templates/python/) contains the long-polling Python VPS/container starter.
- [`templates/python-client/`](templates/python-client/) contains a self-only Telethon client-account starter with protected session storage guidance.
- [`templates/typescript-cloudflare/`](templates/typescript-cloudflare/) contains the light-work webhook starter.
- [`templates/telegram-serverless/`](templates/telegram-serverless/) contains the plain JavaScript starter for Telegram's managed runtime.
- [`scripts/run_evals.py`](scripts/run_evals.py) checks planner and hosting decisions plus starter-project safety and quality evidence.
- [`scripts/generate_project.py`](scripts/generate_project.py) copies the selected starter into a new directory and records the plan and request as a build brief.
- [`scripts/check_secrets.py`](scripts/check_secrets.py) scans repository text files for common hard-coded credentials.
- [`scripts/check_api_version.py`](scripts/check_api_version.py) compares the official changelog with the checked-in Bot API version. A weekly GitHub Actions workflow runs this check.

## Install and use

Install the plain skill into a new agent skills directory:

```powershell
python scripts/package_skill.py --install "$HOME/.codex/skills"
```

Claude Code users can install the same plain skill folder under `$HOME/.claude/skills`. The root `SKILL.md` remains the canonical plain-skill entry point.

Build current self-contained plugin packages from the curated repository file list:

```powershell
python scripts/package_skill.py --codex-marketplace .\dist\codex-marketplace
codex plugin marketplace add .\dist\codex-marketplace
codex plugin add telegram-bot-builder@telegram-bot-builder

python scripts/package_skill.py --claude-plugin .\dist\telegram-bot-builder-claude
claude --plugin-dir .\dist\telegram-bot-builder-claude
```

The Codex marketplace and both plugin package structures are generated from the same file list, so references stay synchronized with the plain skill. Local package structure and resource lookup are tested. A real Codex or Claude Code plugin session still needs its respective CLI to verify host discovery.

To copy a starter locally, use Python 3.12 or later and run:

```powershell
python scripts/plan_bot.py --request "Build a quiz bot" --hosting "Telegram Serverless" --language javascript --json
python scripts/generate_project.py "Build a quiz bot" "D:\Bots\my-quiz-bot"
```

Optional answers JSON uses the planner fields `hosting`, `api_type`, `language`, `formatting`, `premium_owner`, `database`, `payments`, `ui_language`, and `admin_features`. The destination must be new and outside this repository. Review `BOT_SPEC.md`, complete the requested handlers, then follow that starter's README and run its tests.

## Research snapshot

The snapshot was collected on **2026-12-27**. Telegram's official changelog lists Bot API **10.5**, released on **2026-11-22**. The generated inventory has **194 methods, 426 types, and 30 update fields**. Introduction dates are populated only where supported by changelog evidence. Remaining dates are explicitly unresolved. Library support evidence is separate and does not mean every method is implemented in each template. A weekly workflow flags a newer official version so maintainers can refresh and review the inventory.

## Scope

V1 covers Bot API planning, one self-only Python client-account starter, rich and classic formatting guidance, inline/reply/rich-message buttons, media routing, booking requirements, storage decisions, and payment safety guidance. Twelve runtime/language starter paths have offline tests or CI definitions, although their feature depth varies. The planner recognizes appointment, multilingual UI, and deposit requirements, while no starter provides a complete booking or production deposit-payment implementation. Three Bot API starters demonstrate Telegram Stars receipt validation and idempotent recording, but do not fulfill products, process refunds, or provide production commerce workflows. Generated-project feature implementation still requires the skill agent and must be checked before deployment. The skill refuses unsafe user-account automation and does not generate Mini Apps.

## Current limits

The library matrix has 30 researched entries across Python, TypeScript/JavaScript, Go, Rust, C++, Java, Kotlin, C#/.NET, PHP, and Ruby. Starter directories cover those Bot API languages and platforms, plus a Python Telethon client route. PostgreSQL, Supabase, Neon, Turso/libSQL, MongoDB Atlas, Redis, and object-storage choices have decision guidance. Runnable database adapters currently cover SQLite, Cloudflare D1, and Telegram Serverless SQL/KV/cache. Provider choices without a tested adapter are blocked by the planner.

The local suites do not contact Telegram. Bot deployment, live webhook behavior, payment checkout, remote database migrations, and payment fulfillment have not been verified with real credentials.

## License

The project is licensed under GPLv3. See [`LICENSE`](LICENSE).

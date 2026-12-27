# TG Bot Skills

An open-source agent skill that turns a plain-language Telegram bot request into a tested, deploy-ready project.

## Implementation status

The repository includes a deterministic request planner, a safe starter copier, and 11 Bot API starter directories plus one Python Telethon client-account starter. The planner selects only routes with a matching starter, selects storage automatically, and reports database rationale, trade-offs, migrations, backup guidance, and upgrade triggers. The Python Bot API starter includes an opt-in fruit pickup order flow. Python, grammY/Cloudflare, and Telegram Serverless also contain Stars demo checkout validation and receipt ledgers. The other language starters are smaller polling foundations with uneven feature coverage.

The project copier creates a new folder from a starter and writes `BOT_SPEC.md` and `SKILL_PLAN.json`. It does not implement every business feature from the request by itself. The agent using this skill must adapt the copied project, run its checks, and report what still needs provider credentials or live verification. In particular, production card payments, fulfillment integrations, and broad feature parity across all languages remain unfinished. Mini Apps are deferred from v1.

## Start here

- [`HANDOFF.md`](HANDOFF.md) gives the exact first step for Phase 2.
- [`ARCHITECTURE.md`](ARCHITECTURE.md) defines the decision engine and lazy-loading layout.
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

## Install and use

Install the repository as a skill by placing or linking this folder under your agent's skills directory, then invoke `telegram-bot-builder`. Codex users can use `$telegram-bot-builder` after installing the folder under `~/.codex/skills/telegram-bot-builder`. Other agents can load the root `SKILL.md` from their supported skill directory. This repository does not yet publish separate agent-specific packages.

To copy a starter locally, use Python 3.12 or later and run:

```powershell
python scripts/plan_bot.py --request "Build a quiz bot" --hosting "Telegram Serverless" --language javascript --json
python scripts/generate_project.py "Build a quiz bot" "D:\Bots\my-quiz-bot"
```

Optional answers JSON uses the planner fields `hosting`, `api_type`, `language`, `formatting`, `premium_owner`, `database`, `payments`, `ui_language`, and `admin_features`. The destination must be new and outside this repository. Review `BOT_SPEC.md`, complete the requested handlers, then follow that starter's README and run its tests.

## Research snapshot

The snapshot was collected on **2026-12-27**. Telegram's official changelog lists Bot API **10.5**, released on **2026-11-22**. The generated inventory has **194 methods, 426 types, and 30 update fields**. Introduction dates are populated only where supported by changelog evidence. Remaining dates are explicitly unresolved. Library support evidence is separate and does not mean every method is implemented in each template.

## Scope

V1 covers Bot API planning, one self-only Python client-account starter, rich and classic formatting guidance, inline/reply/rich-message buttons, ephemeral replies, storage decisions, and payment safety guidance. Twelve runtime/language starter paths have offline tests or CI definitions, although their feature depth varies. Three Bot API starters demonstrate Telegram Stars receipt validation and idempotent recording, but do not fulfill products, process refunds, or provide production commerce workflows. Generated-project feature implementation still requires the skill agent and must be checked before deployment. The skill refuses unsafe user-account automation and does not generate Mini Apps.

## Current limits

The library matrix has 30 researched entries across Python, TypeScript/JavaScript, Go, Rust, C++, Java, Kotlin, C#/.NET, PHP, and Ruby. Starter directories cover those Bot API languages and platforms, plus a Python Telethon client route. PostgreSQL, Supabase, Neon, Turso/libSQL, MongoDB Atlas, Redis, and object-storage choices have decision guidance. Runnable database adapters currently cover SQLite, Cloudflare D1, and Telegram Serverless SQL/KV/cache. Provider choices without a tested adapter are blocked by the planner.

The local suites do not contact Telegram. Bot deployment, live webhook behavior, payment checkout, remote database migrations, and payment fulfillment have not been verified with real credentials.

## License

The project is licensed under GPLv3. See [`LICENSE`](LICENSE).

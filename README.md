# TG Bot Skills

An open-source agent skill that turns a plain-language Telegram bot request into a tested, deploy-ready project.

## Implementation status

The repository includes a deterministic request planner, capability and hosting checks, a Python VPS/container starter, a grammY Cloudflare Worker starter, and a plain JavaScript Telegram Serverless starter. All three starters demonstrate inline callbacks, reply keyboards, rich-message buttons, conservative rich-payload checks, and callback-linked ephemeral responses. Research, planner, and template checks are wired into CI. This remains an early implementation and is not yet a complete multi-language bot builder. Mini Apps are intentionally deferred from v1.

## Start here

- [`HANDOFF.md`](HANDOFF.md) gives the exact first step for Phase 2.
- [`ARCHITECTURE.md`](ARCHITECTURE.md) defines the decision engine and lazy-loading layout.
- [`ROADMAP.md`](ROADMAP.md) lists ordered build tasks.
- [`RESEARCH/`](RESEARCH/) contains dated sources, API notes, hosting research, library metadata, and the generated Bot API coverage snapshot.
- [`scripts/generate_bot_api_matrix.py`](scripts/generate_bot_api_matrix.py) refreshes the method, type, and update inventory from Telegram's official Markdown pages.
- [`templates/python/`](templates/python/) contains the long-polling Python VPS/container starter.
- [`templates/typescript-cloudflare/`](templates/typescript-cloudflare/) contains the light-work webhook starter.
- [`templates/telegram-serverless/`](templates/telegram-serverless/) contains the plain JavaScript starter for Telegram's managed runtime.
- [`scripts/run_evals.py`](scripts/run_evals.py) checks planner and hosting decisions plus starter-project safety and quality evidence.
- [`scripts/check_secrets.py`](scripts/check_secrets.py) scans repository text files for common hard-coded credentials.

## Research snapshot

The snapshot was collected on **2026-12-27**. Telegram's official changelog lists Bot API **10.5**, released on **2026-11-22**. The repository records evidence per library and uses `unverified` where a release or README did not prove support. It never treats a framework's package version as a Bot API version.

## Scope

The v1 builder will cover Bot API bots, user-account/client API projects, rich and classic formatting, inline/reply/rich-message buttons, ephemeral replies, streaming drafts, payments, moderation, storage, testing, and common deployment targets. It will refuse unsafe user-account automation and will not generate Mini Apps until v2.

## License

The project is licensed under GPLv3. See [`LICENSE`](LICENSE).

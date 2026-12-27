# Roadmap and release status

Updated **2026-12-27**. This report records completed checks and remaining release work.

## Implemented

1. Telegram Bot API **10.5** research inventory with 194 methods, 426 types, and 30 update fields. The generator cross-checks the Markdown method/type/rich-message indexes against the full HTML specification. It records introduction versions only when changelog evidence matches and gives a reason for unresolved dates.
2. A dated comparison of the two requested skill repositories, pinned to their reviewed default-branch commits and licenses.
3. A deterministic planner and capability checker for Bot API, hosting, language, library, database, and starter selection. Unsupported provider/runtime pairs and routes without templates are blocked.
4. Automatic database guidance for SQLite, PostgreSQL, MySQL, Supabase, Neon, Turso/libSQL, MongoDB Atlas, Cloudflare D1/KV/Durable Objects/Hyperdrive/R2, Telegram Serverless SQL/KV/cache, Redis, and object storage. Runnable adapters exist for SQLite, D1, and Telegram Serverless storage APIs.
5. A safe starter-copying CLI that writes `BOT_SPEC.md` and `SKILL_PLAN.json` into a new project. A matching starter is not an implementation of all requested business logic. The skill agent still has to adapt and test the project.
6. Eleven Bot API starters: Python, Go, Rust, Java, Kotlin, C#, C++, PHP, Ruby, TypeScript/Cloudflare, and native Telegram Serverless JavaScript.
7. One self-only Python Telethon client-account starter with protected session-file guidance, SQLite deduplication, bounded flood-wait behavior, and no outreach commands.
8. An opt-in Python fruit pickup order demo with SQLite orders, buyer confirmation/cancellation, and owner-only listing/fulfillment. It does not charge a payment method.
9. Stars demo invoice validation and idempotent receipt recording in the Python, Cloudflare, and Serverless starters. These are payment examples, not complete production commerce systems.
10. Planner/evaluation coverage for the required routing scenarios, generator safety, selected starter invariants, and repository secret scanning.
11. Feature-to-file index and lookup command, with focused onboarding, media, AI-provider, booking, scheduled-work, edit/debug, button, and common bot-type playbooks.
12. Weekly official Bot API changelog check and self-contained package generation for Codex and Claude Code plugin layouts, alongside plain-skill installation.

## Local verification on this workspace

- Root unit suite: **79 passed**.
- Planner evaluations: **11/11 passed**.
- Research artifact check: **650 rows**, covering 194 methods, 426 types, and 30 update fields, with 30 library evidence rows.
- Secret scan: passed.
- Python Bot API starter: **70 passed**. Python Telethon client starter: **8 passed**.
- Cloudflare Worker: TypeScript typecheck passed; **17 tests passed**.
- Telegram Serverless: **19 tests passed**.
- Rust: `cargo fmt --check` passed; `cargo test --locked --offline` passed, including 2 integration tests.
- Go, Java, Kotlin, C#, PHP, Ruby: prior agents reported their local tests/build commands passed. Those toolchains are not installed in the current root shell, so these results were not independently rerun here.
- C++ build, container image builds, and hosted CI: not yet confirmed for this working tree.
- Codex marketplace add and plugin install passed in an isolated `CODEX_HOME`. Claude Code plugin validation passed with a non-blocking missing-icon warning. Interactive skill invocation was not exercised.
- Skill Creator quick validation, `git diff --check`, cached whitespace checks, and repository secret scan passed.
- A fresh-install forward test exercised a quiz request and an uncovered repair appointment with a deposit. It found weak appointment, deposit, and bilingual feature extraction. Planner and eval tests now cover those requirements. The generated starter still does not implement the complete reservation or payment flow.

All checks are offline. No bot token, live Telegram request, deployed webhook, remote database, payment, refund, or product fulfillment was tested.

## Remaining release work

1. Run current hosted CI for the full starter matrix. C++, container image builds, and Linux checks remain unconfirmed for this working tree.
2. Exercise interactive skill discovery in Codex and Claude Code. The Codex marketplace install and Claude manifest validation passed, while host invocation was not tested.
3. Improve the starter copier into a complete request-to-project generator. It selects and copies a starter and records a build brief, but does not generate arbitrary handlers or provider integrations.
4. Complete feature-specific parity checks across the 12 starters. Command, rich-message, payment, moderation, and streaming coverage differs materially.
5. Implement production payment lifecycle work for supported goods, including a real chosen provider where needed, `/paysupport`, fulfillment, refunds, and reconciliation. Provider accounts and credentials were not used.
6. All 650 current schema/index entries are inventoried, while 171 historical introduction versions remain unresolved because the changelog has no matching numbered introduction. Do not guess these dates.
7. Keep media, button, payment, runtime, and provider rules current. Streaming examples use finite fixed text and do not implement provider cancellation.

## Overall status

The repository has a current research snapshot, a feature router, planner, starter generator, test coverage, and 12 starter paths. End-to-end implementation of arbitrary business behavior, production provider integrations, host-side invocation, hosted CI, and broad feature parity remain unfinished.

## Outside v1

Telegram Mini Apps remain deferred to v2.

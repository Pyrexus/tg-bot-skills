# Roadmap and release status

Updated **2026-12-27**. The estimates below measure deliverables, not time spent.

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

## Local verification on this workspace

- Root unit suite: **50 passed**.
- Planner evaluations: **9/9 passed**.
- Research artifact check: **650 rows**, covering 194 methods, 426 types, and 30 update fields, with 30 library evidence rows.
- Secret scan: passed.
- Python Bot API and Telethon starter suites: **48 passed** combined; Python compile checks passed.
- Cloudflare Worker: TypeScript typecheck passed; **17 tests passed**.
- Telegram Serverless: **19 tests passed**.
- Rust: `cargo fmt --check` passed; `cargo test --locked --offline` passed, including 2 integration tests.
- Go, Java, Kotlin, C#, PHP, Ruby: prior agents reported their local tests/build commands passed. Those toolchains are not installed in the current root shell, so these results were not independently rerun here.
- C++ build, container image builds, and hosted CI: not yet confirmed for this working tree.

All checks are offline. No bot token, live Telegram request, deployed webhook, remote database, payment, refund, or product fulfillment was tested.

## Remaining release work

1. Commit the reviewed work in meaningful units and push it to `origin/main`. The remote began this batch with 12 commits. Count only non-cosmetic commits.
2. Wait for the new GitHub Actions runs for all starter families, repair failures, and record the final run IDs and status.
3. Run Linux C++, Docker, PHP, Ruby, Go, Java/Kotlin, and .NET checks on CI because the current Windows root shell lacks those toolchains.
4. Have a fresh agent use only the packaged skill to fulfill a realistic request into an isolated output folder. Record missed questions, files, and commands, then fix the concrete failures.
5. Improve the starter copier into a complete request-to-project generator. Today it selects and copies a starter and records a build brief. It does not generate arbitrary requested handlers or provider integrations.
6. Complete feature-specific parity checks across the 12 starters. Their current command, rich-message, payment, moderation, and streaming coverage differs materially.
7. Implement production payment lifecycle work for supported goods, including a real chosen provider where needed, `/paysupport`, fulfillment, refunds, and reconciliation. Physical-goods card-provider choice and credentials are not configured.
8. Improve Bot API version-gap handling. All 650 current schema/index entries are inventoried, while 171 introduction versions remain unresolved with explicit reasons because the changelog has no matching numbered introduction. Do not guess these dates.
9. Review current rich-message, streaming cancellation, Premium emoji, and runtime-provider rules against the official docs before release. Current streaming examples are finite fixed-text demos without provider cancellation.
10. Package and validate installation through common agent skill formats. Root docs describe manual skill-folder installation, but separate tested packages are not published.

## Status estimate

- Research and architecture: about **92%**. The current inventory and reference review are improved, although historical introduction dates and the client API/library evidence need further primary-source verification.
- Broad v1: about **70%**. The project now has a starter copier and 12 runnable paths, but its central promise of turning arbitrary requests into complete tested projects remains unfinished. Hosted CI and fresh-agent validation are also open.

## Outside v1

Telegram Mini Apps remain deferred to v2.

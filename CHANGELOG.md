# Changelog

## 2026-12-27

- Added an opt-in Python fruit pickup order example with buyer confirmation/cancellation and owner-only fulfillment. It does not charge users.
- Added tested long-polling Bot API starters for Go, Rust, Java, Kotlin, C#, C++, PHP, and Ruby, plus a self-only Python Telethon starter.
- Expanded database selection across local SQL, managed PostgreSQL, serverless SQL, KV, cache, document stores, and object storage. Runnable adapters remain limited to SQLite, D1, and Telegram Serverless.
- Added a project-copying CLI that selects an existing starter and writes a request-specific build brief and machine-readable plan.
- Expanded the API inventory to all official method/type/rich-message indexes and added reasons for introduction versions that remain unresolved.
- Refreshed the review of both reference skill repositories with their checked revisions, licenses, claims, and gaps.
- Added rich-message examples, reply keyboards, callback actions, callback-linked ephemeral replies, and common payload validation to the Cloudflare Worker and Telegram Serverless starters. The Python starter now demonstrates ephemeral callback replies too.
- Expanded starter-project quality evals to check rich-message and keyboard evidence across all three templates.
- Excluded locally saved Codex conversation exports from Git and repository secret scans.
- Added missing capability records for two planner-selected library routes and regression coverage for all Bot API and client-API language routes.
- Added an idempotent versioned migration runner to the Python SQLite starter.

## Unreleased

- Tightened planner and capability gates for marketplace state, feature-specific validation, storage compatibility, unsupported languages, scheduled work, and long polling.
- Added regression coverage for user-account dialog authorization and the checker’s blocked-plan exit behavior.
- Added SQL storage aliases and routed stateful Cloudflare plans to D1 instead of local SQLite.
- Added the Phase 1 research and architecture package.
- Added Python-template reply keyboards, rich-message transport and styled buttons, structural limit checks, and an explicit HTML fallback path.
- Added an official-source Bot API coverage generator for methods, types, and update fields.
- Added current library metadata and evidence-backed support notes.
- Added the short `SKILL.md` router and decision-engine references.
- Added the deterministic `scripts/plan_bot.py` planner with routing tests.

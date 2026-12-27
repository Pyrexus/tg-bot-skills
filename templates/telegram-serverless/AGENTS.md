# Telegram Serverless project notes

- Runtime code is plain JavaScript under `tgcloud/` and can import only Telegram's `sdk` modules or project-local modules.
- Relative imports inside `tgcloud/` must include the `.js` extension.
- Do not add runtime npm dependencies, filesystem access, timers, or direct network clients. Use the documented platform SDK.
- Keep Bot API tokens and the separate Telegram Serverless CLI token out of source control.
- Schema changes require both `tgcloud push` and the separate `tgcloud migrate` command.
- Use `sdk` SQL tables as the durable source of truth for business records. KV is for small key-addressed state, while cache is disposable and must be rebuildable. KV/cache values are JSON-only and at most 64 KB; keys are 1–128 permitted characters; TTL is at most 30 days. KV reads can be briefly stale unless requested consistently, and consistent reads are rate-limited. The database has no foreign-key constraints.
- Do not put payment/order truth only in KV or cache. Database schema and code deployments are separate, so deploy schema changes and review/apply migrations deliberately.
- Telegram Serverless tasks run at most once and are not automatically retried. Do not use a task as guaranteed job delivery without an explicit idempotent retry design.
- Run `npm test` before committing. `tgcloud run` exercises real Telegram platform services and requires explicit credentials.

# Hosting research

Reviewed **2026-12-27** from official platform documentation and Telegram's serverless page.

## Decision table

| Target | Good fit | Avoid when | Ingress | State and heavy work |
|---|---|---|---|---|
| VPS or container | Long polling, webhooks, PDFs, media, schedulers, queues, MTProto sessions | User explicitly cannot run a server | Polling or webhook | Local disk, managed DB, queues, workers |
| Cloudflare Workers | Light event-driven Bot API bot with a webhook | PDF/media processing, long polling, native binaries, long-lived sessions | Webhook only | Durable Objects/KV/D1 or external DB, short request path |
| Telegram Serverless | Plain-JavaScript Bot API handlers, built-in SQL/KV/cache, outbound HTTP, and bounded background tasks/schedules | npm dependencies at runtime, filesystem access, MTProto sessions, native binaries, or work exceeding platform behavior/quotas | Telegram-managed handlers | Built-in database, KV/cache, tasks, and platform SDK |
| Managed functions | Small webhook bots with external storage | Work exceeding invocation limits | Webhook | External DB/queue |
| Static host | Documentation only | Any bot execution | None | None |

## Cloudflare rule

The free-plan 10 ms figure is CPU time, not total wall-clock request time. Paid limits differ. The builder still keeps Workers handlers short and moves heavy work to queues, Durable Objects, a container, or a VPS. It never ships long polling to Workers.

## Telegram Serverless rule

Verified against the official page on **2026-12-27**. The current project layout uses `tgcloud/` modules and the `@tgcloud/cli` 0.3.0 workflow. Runtime modules are plain JavaScript and can import only `sdk` modules or project-local `.js` modules. There is no runtime filesystem or third-party npm package support. Outbound HTTP is available through `fetch` from the platform SDK, with response-size limits documented by Telegram.

Telegram added background tasks and cron schedules on **2026-12-08**, along with `cache` and `kv`. Tasks can be enqueued immediately or up to 24 hours ahead. Each task runs at most once with no automatic retry. Schedules use five-field cron in UTC, start within a minute of the scheduled time, skip overlapping or missed ticks, and should stay short. These facilities support bounded reminders and housekeeping without a VPS. The user's product brief still routes scheduled jobs to a long-running host, so the planner conservatively follows that policy unless the product policy is deliberately revised. PDF/media-heavy processing, MTProto sessions, native dependencies, or workloads with requirements beyond the official task model stay on a VPS/container.

Projects must enable Serverless in BotFather and use the separate CLI access token. `npx tgcloud run` executes code against real platform services, so local automated tests should isolate pure JavaScript helpers and must not use it without explicit credentials and authorization. Deployment uses `npx tgcloud push`, with migrations applied separately through `npx tgcloud migrate` when the schema changes.

## Deployment artifacts

The Phase 2 generator will emit target-specific files, including Docker and compose files for containers, systemd units for VPS polling, webhook setup scripts, `wrangler.toml` for Workers, and a Telegram Serverless project layout. Every target will include a health check, secrets checklist, rollback notes, and a tested one-command deploy path where the platform allows it.

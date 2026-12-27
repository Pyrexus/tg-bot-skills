# Hosting research

Reviewed **2026-12-27** from official platform documentation and Telegram's serverless page.

## Decision table

| Target | Good fit | Avoid when | Ingress | State and heavy work |
|---|---|---|---|---|
| VPS or container | Long polling, webhooks, PDFs, media, schedulers, queues, MTProto sessions | User explicitly cannot run a server | Polling or webhook | Local disk, managed DB, queues, workers |
| Cloudflare Workers | Light event-driven Bot API bot with a webhook | PDF/media processing, long polling, native binaries, long-lived sessions | Webhook only | Durable Objects/KV/D1 or external DB, short request path |
| Telegram Serverless | Small plain-JavaScript Bot API handlers that fit the sandbox | npm dependencies, filesystem, arbitrary network, long-running work | Telegram-triggered handler | Built-in platform storage and SDK only |
| Managed functions | Small webhook bots with external storage | Work exceeding invocation limits | Webhook | External DB/queue |
| Static host | Documentation only | Any bot execution | None | None |

## Cloudflare rule

The free-plan 10 ms figure is CPU time, not total wall-clock request time. Paid limits differ. The builder still keeps Workers handlers short and moves heavy work to queues, Durable Objects, a container, or a VPS. It never ships long polling to Workers.

## Telegram Serverless rule

Telegram Serverless runs plain JavaScript in a V8 sandbox with platform SDK modules. The official page documents no npm packages, no filesystem, no arbitrary network access outside the SDK, and no timers. The page also documents newer tasks, schedules, cache, key-value storage, and CLI support. Generated Serverless projects use only supported modules and declare every restriction in their README.

## Deployment artifacts

The Phase 2 generator will emit target-specific files, including Docker and compose files for containers, systemd units for VPS polling, webhook setup scripts, `wrangler.toml` for Workers, and a Telegram Serverless project layout. Every target will include a health check, secrets checklist, rollback notes, and a tested one-command deploy path where the platform allows it.

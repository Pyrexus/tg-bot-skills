# Telegram Serverless JavaScript template

A plain-JavaScript Telegram Bot API starter for Telegram's managed Serverless runtime. It uses Telegram's built-in SDK and CLI. It has no third-party runtime package and no local server entry point.

## Included

- `/start`, `/help`, `/menu`, and `/rich` examples with safe text handling
- `/state` and `/done` examples for reading and clearing expiring conversation state
- `/buy` Stars invoice and `pre_checkout_query` validation example for a demo digital item
- `/stream` capped draft preview for private chats, followed by a persisted final message
- Inline callbacks, reply keyboards, all four rich-message button styles, and callback-linked ephemeral responses
- Common rich-message payload and size validation before sending
- Small pure helper module with offline Node.js tests
- SQLite-backed built-in SQL database with `tgcloud/schema.js` and reviewed schema migrations
- KV example for seven-day dialog state and cache example for rebuildable catalog data
- Idempotent SQL payment ledger keyed by Telegram's charge ID
- Telegram's current `tgcloud/` module layout
- CLI token ignore rules and deployment commands

## Requirements and setup

1. Install Node.js 24 or newer and npm for the offline SQLite tests.
2. Create a bot with `@BotFather`, then turn on Serverless for that bot in `@BotFather`.
3. Copy the separate CLI access token from `@BotFather` → your bot → Serverless → CLI Access.
4. Install the local CLI and run the offline tests.

```sh
npm ci
npm test
npm run login
```

`npm run login` stores the CLI credential under `.tgcloud/`, which is ignored by Git. The CLI credential is separate from the normal Bot API token. Do not commit either credential.

For automation, provide the CLI access token as the `TGCLOUD_TOKEN` process environment variable. The CLI does not automatically load `.env` files.

## Private quiz mode

Set `mode` to `"quiz"` in `tgcloud/lib/quiz-config.js`. A generated Serverless quiz already selects this mode. Edit the sample questions there. Use 1–50 questions with 2–6 distinct options each. The first option has index 0. Increase `version` when changing questions so old buttons expire. Run `npm test` after editing.

After deployment and migration, send `/quiz` or `/start` in a private chat. Each tap advances one question. Use `/resume` or `/score` to recover the current question or see the final result. Starting again replaces the last round. The SQL table `quiz_progress` keeps one row per player. Conditional updates prevent duplicate answers from increasing the score. Demo commands and checkout are disabled in this mode.

## Deploy

```sh
npm run status
npm run deploy
npm run migrate
```

Telegram manages the webhook. You do not set a webhook URL yourself. The project declares a `counters` SQL table in `tgcloud/schema.js`. `npm run deploy` uploads code and schema, while `npm run migrate` separately reviews and applies the pending database changes. For later schema changes, deploy the changed schema, review the CLI migration plan, and apply the migration before relying on the new columns or tables. Destructive changes require separate review in the CLI.

## Choosing storage

This host already provides a persistent SQLite-backed relational database, plus two key-value stores. Start with the built-in database for durable records that need filtering, ordering, counts, or transactional updates, including orders, users, payment status, and quiz results. Foreign-key constraints are not supported by this platform, so validate relations in application code and use unique constraints or transactions where available.

- **SQL database** is the source of truth in this example. `counters` demonstrates an atomic upsert and persistent state. Declare tables in `tgcloud/schema.js`, deploy that file, then use `npm run migrate`.
- **KV** stores small values addressed by a known key, such as short-lived per-chat dialog state. The sample expires state after seven days. KV persists until deletion when no TTL is set, but storage can fill and a read can briefly lag a recent write. Use a consistent read only when required because those reads are rate-limited.
- **Cache** stores data that can be fetched or rebuilt, such as the sample catalog. Entries may be evicted and are retained for at most 30 days without a TTL. Do not make cache the only record of an order or payment.
- **Large files** belong in an object-storage service, with only metadata and object keys stored in SQL.

KV/cache keys are limited to 128 characters, JSON values to 64 KB, and TTL to 30 days. The separate data structures are intentional. Use SQL when you need to query across records or preserve business state. This managed platform database is for this bot's built-in SQL interface. Choose an external managed PostgreSQL or MongoDB service only when the project needs that system, portability, or an existing data estate, and first verify the platform's outbound SDK/network support and provider authentication path. This starter does not include an external database driver.

## Demo Stars payment

**Invoices are disabled by default.** The Stars example can charge real funds without delivering a product. Keep `ENABLE_DEMO_STARS` set to `false` in `tgcloud/lib/payments.js`. Only enable it for controlled testing in a suitable test environment.

`/buy` creates a Telegram Stars (`XTR`) invoice for a fictional digital item. The `pre_checkout_query` handler accepts only the configured invoice payload, currency, and exact amount, and answers promptly. A successful payment receipt is validated and written to the SQL ledger with Telegram's charge ID as the unique key, making duplicate delivery idempotent.

This is a payment-flow example only. It does not deliver a product, issue refunds, or implement a real store. Digital goods sold in Telegram must use Stars. For physical goods, use a supported external payment provider and implement its shipping, tax, refund, and reconciliation requirements. Never treat a callback or client-provided amount as proof of payment. Keep the pre-checkout path fast and verify every receipt before fulfillment.

## Runtime limits

- Telegram executes only plain JavaScript modules from `tgcloud/` with the platform `sdk` and project-local `.js` imports.
- Runtime npm packages and filesystem access are unavailable. Use `sdk` for Telegram API, storage, and outbound HTTP.
- Background tasks can be scheduled for later (up to 24 hours) and cron schedules are supported. A task runs at most once and has no automatic retry, so use idempotency and implement an explicit durable retry workflow when delivery must be guaranteed. Schedules use UTC cron and skip overlapping or missed ticks.
- This runtime is suitable for bounded update handlers and Telegram-native storage/tasks. PDF rendering, media transcoding, long-running computation, and MTProto sessions still need a VPS/container or a separate worker service.
- This template has no Mini App. Mini Apps remain out of scope for v1.

## Testing and troubleshooting

`/stream` sends three bounded `sendMessageDraft` previews in a private chat and then sends the complete text with `sendMessage`, because drafts are temporary. This is a finite demonstration, not a bridge to an AI provider. Keep actual generation bounded and within the request's lifetime. The Serverless sample does not offer a stop button in this flow.

`npm test` uses Node's built-in test runner against pure JavaScript helpers and static runtime contracts. It does not contact Telegram and does not validate the live platform deployment. It checks the rich-message payload validator, keyboard builders, callback response selection, payment validation, durable idempotency contract, and bounded draft sequence locally. `tgcloud run` runs against real Telegram Serverless services, so use it only with a bot and test chat you control.

- If `npm run login` fails, confirm Serverless is enabled in `@BotFather` and use the CLI access token, not the normal bot token.
- If changes are not active, run `npm run status`, then `npm run deploy`.
- If you changed the schema, run `npm run migrate` after deploying it.
- If an update is ignored, make sure a non-empty handler exists at the correct flat path under `tgcloud/handlers/`.

The official Serverless documentation was checked on **2026-12-27**. The offline tests do not contact Telegram or exercise the remote database, KV, cache, or migration service. This template has not been deployed or run against a live bot.

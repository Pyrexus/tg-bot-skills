# TypeScript grammY on Cloudflare Workers

A webhook-only starter for light, event-driven Telegram Bot API bots. This template uses grammY **1.48.1**, the official grammY `cloudflare-mod` webhook adapter, and Cloudflare Worker secrets. The dependency versions are pinned in `package.json` and `package-lock.json`.

## Requirements

**Invoices are disabled by default.** The Stars example can charge real funds without delivering a product. Keep `ENABLE_DEMO_STARS` set to `"no"` in `wrangler.jsonc`. Only use `"yes"` in demo mode in a controlled Telegram test environment.

- Node.js 24 or newer
- npm
- A Cloudflare account
- A Telegram bot token from `@BotFather`

## Local setup

For a fruit pickup shop set `BOT_MODE` to `marketplace` in `wrangler.jsonc`. Set `OWNER_ID` in local `.dev.vars` and run `npx wrangler secret put OWNER_ID` for deployment. Supply the owner's numeric Telegram user ID. A missing or invalid owner stops the shop from starting. Apply all three migrations. Review the sample USD prices in `migrations/0003_pickup_orders.sql` before the first migration. Use a new numbered migration for later catalog changes.

In a private chat use `/fruits`, select a product, check the current amount and confirm or cancel. The owner can use `/orders` to see the oldest ten confirmed orders, mark them ready and notify the buyers. Each order is for one unit. Arrange the pickup location with customers separately. This mode accepts cash at pickup and disables the demo commands and online checkout. D1 records the state change before notifying the buyer. A failed notification needs manual follow-up.

```sh
npm ci
npm run db:create
# Copy the database_id printed by Wrangler into wrangler.jsonc.
npm run db:migrate:local
cp .env.example .dev.vars
```

Edit `.dev.vars` locally and set `BOT_TOKEN` and `TELEGRAM_WEBHOOK_SECRET`. Keep `.dev.vars` private. Then run:

```sh
npm run typecheck
npm test
npm run dev
```

The local `/healthz` endpoint returns a simple health response. Telegram will not reach a local Worker unless you provide a public HTTPS endpoint.

## Deploy

```sh
npm ci
npx wrangler login
npm run db:migrate:remote
npx wrangler secret put BOT_TOKEN
npx wrangler secret put TELEGRAM_WEBHOOK_SECRET
npm run typecheck
npm test
npm run deploy
```

Set a webhook after deployment. Use the bot token in a private terminal environment. Do not put it in source control, chat, screenshots, or public shell history.

```sh
curl --fail-with-body --request POST \
  "https://api.telegram.org/bot${BOT_TOKEN}/setWebhook" \
  --data-urlencode "url=${WORKER_URL}/telegram/webhook" \
  --data-urlencode "secret_token=${TELEGRAM_WEBHOOK_SECRET}"
```

The D1 database ID is account-specific. Create the database once, replace the
`database_id` placeholder in `wrangler.jsonc`, and commit that non-secret ID.
Schema changes go in the next numbered SQL file under `migrations/`. Apply
them locally first with `npm run db:migrate:local`, then to production with
`npm run db:migrate:remote` after reviewing the SQL. Wrangler records applied
migrations in D1, so rerunning the command does not reapply completed files.

Check webhook status with `getWebhookInfo`. For a bot token that has already been exposed, revoke it through `@BotFather` before deploying.

## Runtime limits

This Worker is webhook-only. It does not run `getUpdates` long polling. Keep each webhook handler short. The Cloudflare Free plan's **10 ms limit is CPU time**, not total wall-clock time. Paid plans allow higher CPU budgets. Network waiting does not count as CPU time, though it still affects request latency.

Do not put PDF rendering, media transcoding, native binaries, long-running jobs, durable MTProto sessions, or blocking schedulers in this template. Move heavy work to a queue consumer, container, or VPS. Use a Worker only to validate the webhook and enqueue short work when appropriate.

This starter uses D1 for durable relational bot state. D1 processes queries
serially within each database, so keep queries short, indexed, and batched
where appropriate. The account-plan limits differ. Current official limits
are 500 MB per database on Free and 10 GB on Workers Paid, with Time Travel
retention of 7 and 30 days respectively. Review Cloudflare's live [D1 limits]
and [D1 pricing] before choosing it for a high-write or growing workload.
Cloudflare KV is better for globally cached, infrequently changed key/value
data. Durable Objects fit coordination or strongly ordered per-entity state.
For a large existing Postgres/MySQL database, use Hyperdrive where the Worker
runtime and driver support are verified. The `users` table in this template
is an example, not a complete commerce schema.

## Security and testing

- The grammY webhook adapter validates `X-Telegram-Bot-Api-Secret-Token` against `TELEGRAM_WEBHOOK_SECRET`.
- `BOT_TOKEN` and the webhook secret are never stored in Wrangler configuration.
- The sample logs error names only and avoids logging API request URLs.
- Commands run by this template are `npm run typecheck`, `npm test`, `npm run dev`, and `npm run deploy`.
- Unit tests verify health routing, path rejection, and method rejection. They do not make live Telegram requests.

## Troubleshooting

- **Webhook receives 401 or 403**. Ensure the `setWebhook` secret token exactly matches the Worker secret.
- **Telegram reports a webhook error**. Check `getWebhookInfo`, `npm run tail`, and the Worker logs. Avoid logging the bot token.
- **The bot does not receive updates**. Confirm `getWebhookInfo` points to the deployed `/telegram/webhook` URL and remove any previous long-polling process.
- **Heavy work times out**. Keep the handler short and offload work. This template cannot safely run heavy work synchronously.

## API coverage note

The support matrix records grammY's upstream Bot API 10.5 claim. This sample checks the installed package's rich-message method and uses it for the `/rich` example. Before adding another newer method or rich block, check `RESEARCH/bot_api_coverage.md`, test the actual package types, and use a validated raw Bot API request if the wrapper lacks support.

## Included UI examples

- `/start` shows an inline callback button.
- `/menu` shows a reply keyboard. Choose **Hide keyboard** to remove it.
- `/rich` sends a structured rich message using all four documented button styles with callback actions.
- `/stream` sends at most three growing draft updates with a 2,000-character cap, then sends a normal persisted message. Keep generated model output and webhook work bounded for the selected Worker plan.
- `/buy` sends a Telegram Stars invoice for a demo digital item. The Worker validates payload, currency, and amount in `pre_checkout_query`, answers promptly, and records confirmed charges idempotently in D1.
- Callback responses use Telegram's callback-linked ephemeral path after acknowledging the callback query. Keep important outcomes in durable state.
- `src/ui.ts` checks common rich-message shape and size limits before calling Telegram. Telegram remains authoritative for the full schema and chat-specific validation.

The Stars example uses `XTR` and the required empty provider token for Telegram Stars. It records the confirmed payment only. It does not implement product fulfillment, refunds, or a production order lifecycle. Add the next numbered D1 migration, apply it locally, then to production before deploying code that queries the new table. These examples are covered by the local typecheck and unit tests. They have not been deployed or tested against a live Telegram bot.

[D1 migrations]: https://developers.cloudflare.com/d1/reference/migrations/
[D1 limits]: https://developers.cloudflare.com/d1/platform/limits/
[D1 pricing]: https://developers.cloudflare.com/d1/platform/pricing/

# TypeScript grammY on Cloudflare Workers

A webhook-only starter for light, event-driven Telegram Bot API bots. This template uses grammY **1.48.1**, the official grammY `cloudflare-mod` webhook adapter, and Cloudflare Worker secrets. The dependency versions are pinned in `package.json` and `package-lock.json`.

## Requirements

- Node.js 24 or newer
- npm
- A Cloudflare account
- A Telegram bot token from `@BotFather`

## Local setup

```sh
npm ci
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

Check webhook status with `getWebhookInfo`. For a bot token that has already been exposed, revoke it through `@BotFather` before deploying.

## Runtime limits

This Worker is webhook-only. It does not run `getUpdates` long polling. Keep each webhook handler short. The Cloudflare Free plan's **10 ms limit is CPU time**, not total wall-clock time. Paid plans allow higher CPU budgets. Network waiting does not count as CPU time, though it still affects request latency.

Do not put PDF rendering, media transcoding, native binaries, long-running jobs, durable MTProto sessions, or blocking schedulers in this template. Move heavy work to a queue consumer, container, or VPS. Use a Worker only to validate the webhook and enqueue short work when appropriate.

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
- Callback responses use Telegram's callback-linked ephemeral path after acknowledging the callback query. Keep important outcomes in durable state.
- `src/ui.ts` checks common rich-message shape and size limits before calling Telegram. Telegram remains authoritative for the full schema and chat-specific validation.

These examples are covered by the local typecheck and unit tests. They have not been deployed or tested against a live Telegram bot.

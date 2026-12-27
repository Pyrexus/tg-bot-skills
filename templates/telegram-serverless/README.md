# Telegram Serverless JavaScript template

A plain-JavaScript Telegram Bot API starter for Telegram's managed Serverless runtime. It uses Telegram's built-in SDK and CLI. It has no third-party runtime package and no local server entry point.

## Included

- `/start`, `/help`, `/menu`, and `/rich` examples with safe text handling
- Inline callbacks, reply keyboards, all four rich-message button styles, and callback-linked ephemeral responses
- Common rich-message payload and size validation before sending
- Small pure helper module with offline Node.js tests
- Telegram's current `tgcloud/` module layout
- CLI token ignore rules and deployment commands

## Requirements and setup

1. Install Node.js 18 or newer and npm.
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

## Deploy

```sh
npm run status
npm run deploy
```

Telegram manages the webhook. You do not set a webhook URL yourself. No database schema is included in this minimal example. If you add or change `tgcloud/schema.js`, deploy the code and then run `npm run migrate` to apply the schema change.

## Runtime limits

- Telegram executes only plain JavaScript modules from `tgcloud/` with the platform `sdk` and project-local `.js` imports.
- Runtime npm packages and filesystem access are unavailable. Use `sdk` for Telegram API, storage, and outbound HTTP.
- Background tasks can run now or up to 24 hours later. Tasks run at most once and do not retry automatically. Schedules use UTC cron and skip overlapping or missed ticks.
- The project planner still sends scheduled jobs, long-running work, PDFs, media processing, and MTProto sessions to a VPS/container, following the requested product rules.
- This template has no Mini App. Mini Apps remain out of scope for v1.

## Testing and troubleshooting

`npm test` uses Node's built-in test runner against pure JavaScript helpers. It does not contact Telegram and does not validate the live platform deployment. It checks the rich-message payload validator, keyboard builders, and callback response selection locally. `tgcloud run` runs against real Telegram Serverless services, so use it only with a bot and test chat you control.

- If `npm run login` fails, confirm Serverless is enabled in `@BotFather` and use the CLI access token, not the normal bot token.
- If changes are not active, run `npm run status`, then `npm run deploy`.
- If you changed the schema, run `npm run migrate` after deploying it.
- If an update is ignored, make sure a non-empty handler exists at the correct flat path under `tgcloud/handlers/`.

The official Serverless documentation was checked on **2026-12-27**. This template has not been deployed or run against a live bot.

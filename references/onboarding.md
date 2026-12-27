# Beginner onboarding and secret handling

Use this guide before implementation when the user is new to Telegram bots. Show only the checklist items the selected features need. Let the user skip steps they already know. Do not request a password, token, API key, session, or payment credential in chat.

## Checklist by requirement

| Item | Needed when | Where it comes from |
|---|---|---|
| Bot token | Every Bot API bot | `@BotFather` after creating the bot |
| Provider API key | The user chose a hosted AI, maps, mail, or other paid/credentialed service | That provider's official developer console |
| Database URL or secret | A selected remote database needs credentials | The user's existing database console or newly chosen provider |
| Hosting account and secrets access | The user wants a deployed bot | The chosen VPS or host's account and secret store |
| Payment provider account | Physical goods or real-world services use external checkout | The chosen provider, configured through BotFather and verified by the bot server |
| Telegram API ID and API hash | Only a user-account/client API project | `my.telegram.org` application settings |

Choose storage from the feature and runtime. Do not ask a beginner to choose a database unless an existing provider, region, compliance rule, or material cost decision changes the design. Telegram digital goods use Telegram Stars and do not need a third-party checkout account. External gateways are for physical goods or real-world services.

## Create a Bot API bot

1. Open Telegram and start a chat with the verified `@BotFather` account.
2. Send `/newbot`, choose a display name, then choose a username ending in `bot`.
3. BotFather returns the bot token. Copy it directly into the new project's ignored `.env` file or the hosting provider's secret store. Do not paste it into the agent chat, issue tracker, README, or source code.
4. Set only the capabilities the bot uses. Depending on the current BotFather interface, configure group privacy, inline mode, command menu, group access, and payment settings there. Bot API 10.5 also added `setMySettings`, which can change supported inline, privacy, group, forum-topic, and callback-query settings for the bot itself. Verify the current method and permissions before choosing BotFather configuration or an API call. For provider-backed payments, use BotFather's payment setup. For Telegram Stars digital goods, follow the current Stars documentation and do not configure a card gateway.
5. Keep a token only in the environment. The generated README must say which setting is required, where it is stored, and how to start the bot.

Avoid changing BotFather settings the bot does not need. Group privacy and admin permissions should match the bot's actual group features.

## User-account projects

Use this path only when the user explicitly needs client-only behavior that the Bot API cannot provide. Explain the account and ban risk before login. The user obtains `api_id` and `api_hash` from the application page at `my.telegram.org`, signs in with their own account, and handles any phone code or two-step verification locally. Keep the session file or session string in protected persistent storage. Never put it in chat or source control. Refuse spam, unsolicited outreach, mass adding, private-data scraping, fake engagement, and ban evasion.

## Environment variables and startup validation

Every generated project needs a `.env.example` and README table with the exact variable name, whether it is required, what the application uses it for, and where to obtain its value. Include only variables needed by selected features. Common entries are `BOT_TOKEN` (required for Bot API), `DATABASE_URL` (required only for a remote database), provider-specific keys (required only for that provider), and `OWNER_ID` (required for owner-only controls). Client projects instead document `TELEGRAM_API_ID`, `TELEGRAM_API_HASH`, and the session-storage path.

Add `.env` to the generated project's `.gitignore`, preserve `.env.example`, and use the host's secret store in deployment. Validate missing values before starting handlers. When networking is available, call Telegram `getMe` once at startup and give a clear error for an invalid token or unreachable service. Do not print a request URL that contains the token. Local tests should mock this call.

If a token is exposed, open `@BotFather`, use `/token`, select the affected bot, and generate a new token. Update the local or hosted secret before restarting. Revoke provider keys in their provider console. For a client-account session leak, log out the affected session in Telegram's devices/sessions settings, remove the session file from deployment storage, then sign in again only if still needed. Rotate database credentials if exposed.

## Deploy and verify

After local checks pass, guide the user through the selected host's secret configuration, build/deploy command, process or webhook setup, database migration, and persistent-volume setup. Verify startup logs without revealing credentials. With the user's test bot token and permission for a live check, confirm `getMe`, start the bot, send `/start` in a private chat, and report exactly what succeeded. Never claim a live reply from unit tests alone.

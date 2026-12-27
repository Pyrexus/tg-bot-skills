# Kotlin Telegram Bot API starter

Kotlin/JVM 17 starter using direct HTTPS Bot API requests, long polling, SQLite, and Gradle. It includes `/start` with an inline button, `/menu` with a reply keyboard, `/help`, text echo, token validation, bounded network retries, and `retry_after` handling.

## Setup

Create a bot with `@BotFather`, copy `.env.example` to `.env`, and set `BOT_TOKEN`. Export variables in the shell before running Gradle. The app does not load `.env` itself.

```sh
export BOT_TOKEN='your-token'
export DATABASE_PATH='./data/bot.sqlite3'
gradle test installDist
build/install/telegram-kotlin-bot/bin/telegram-kotlin-bot
```

SQLite migrations run idempotently at startup. Keep `./data` on persistent storage and back it up. Use one bot process. Move to managed PostgreSQL with a tested adapter before multiple replicas or sustained concurrent writes.

## Docker

```sh
gradle installDist
docker build -t telegram-kotlin-bot .
docker run --rm -e BOT_TOKEN -v "$PWD/data:/data" telegram-kotlin-bot
```

`gradle test` runs offline unit tests. Request errors omit URLs and token values. This starter has not been tested against a live Telegram bot.

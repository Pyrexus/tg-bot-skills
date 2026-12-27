# Java Telegram Bot API starter

Java 17 starter using direct HTTPS Bot API requests, long polling, SQLite, and Gradle. It demonstrates `/start` with an inline button, `/menu` with a reply keyboard, `/help`, safe text echo, token validation, bounded network retries, and Telegram `retry_after` handling.

## Setup

Create a bot with `@BotFather`, copy `.env.example` to `.env`, and set `BOT_TOKEN`. Keep `.env`, database files, and backups private. Export variables in the shell before running Gradle because the starter does not read `.env` automatically.

```sh
export BOT_TOKEN='your-token'
export DATABASE_PATH='./data/bot.sqlite3'
gradle test installDist
build/install/telegram-java-bot/bin/telegram-java-bot
```

The database applies an idempotent version 1 migration at startup. Keep `./data` on a persistent volume and back it up. SQLite is intended for one bot process. Use managed PostgreSQL and a tested JDBC adapter before running multiple replicas or sustained concurrent writes.

## Docker

```sh
gradle installDist
docker build -t telegram-java-bot .
docker run --rm -e BOT_TOKEN -v "$PWD/data:/data" telegram-java-bot
```

The container uses a persistent `/data` volume. Configure restart policy and logs in the target host's deployment system.

## Safety and testing

The token is read from the environment and request failures do not include request URLs. Polling advances the update offset before handling each update. `gradle test` runs offline unit tests. No live Telegram request or deployment is included in this result.

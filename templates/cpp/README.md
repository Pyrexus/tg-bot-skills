# C++ Telegram Bot API starter

Small C++20 long-polling bot using the official HTTPS Bot API directly, libcurl, nlohmann/json, and SQLite. It demonstrates `/start`, `/help`, safe HTML escaping, callback acknowledgement, and durable user IDs.

## Build and test

Install CMake, a C++20 compiler, libcurl development files, SQLite development files, and nlohmann-json 3.11 or newer. Then run:

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

## Run

Create a bot with `@BotFather`, set `BOT_TOKEN` in the process environment, and run `build/telegram_bot`. The database is stored at `data/bot.sqlite3`. Keep `data/` on a persistent volume.

```sh
export BOT_TOKEN='replace-with-botfather-token'
./build/telegram_bot
```

## Docker deployment

Send `/newbot` to `@BotFather`. Copy `.env.example` to `.env` and replace the placeholder with your token. Run `docker compose up --build -d` from this folder. The named volume stores the database across restarts. Stop the bot before backing up the volume.

Try `/start` and tap Help. If polling fails, check `docker compose logs bot`, the token, any previously configured webhook, and whether another instance is polling this bot.

Polling retries network errors. Outgoing messages retry only after an explicit Telegram rate limit to avoid duplicate sends. Logs omit request URLs and token-bearing errors. Stop a local foreground process with Ctrl-C. This starter has not been run against a live Telegram bot.

# PHP Telegram Bot API starter

PHP 8.2+ long-polling starter using cURL, PDO SQLite, and direct HTTPS Bot API calls. It includes safe HTML escaping, persistent user IDs, callback acknowledgement, transient retries, and Telegram `retry_after` handling.

## Run and test

Install PHP with `curl` and `pdo_sqlite` extensions. Run `php tests/run.php`, then set `BOT_TOKEN` in the process environment and run `php src/main.php`. The database is created at `data/bot.sqlite3` and migrations are versioned.

```sh
export BOT_TOKEN='replace-with-botfather-token'
php src/main.php
```

## Docker deployment

Send `/newbot` to `@BotFather`. Copy `.env.example` to `.env` and replace the placeholder with your token. Run `docker compose up --build -d` from this folder. The named volume stores the database across restarts. Stop the bot before backing up the volume.

Try `/start` and tap Help. If polling fails, check `docker compose logs bot`, the token, any previously configured webhook, and whether another instance is polling this bot. Polling retries network errors. Outgoing messages retry only after an explicit Telegram rate limit to avoid duplicate sends.

Create the bot through `@BotFather`. Never commit the token or database. The client hides token-bearing URLs and Telegram response details from logs. Stop polling with Ctrl-C. The starter has not made a live Telegram request.

# Ruby Telegram Bot API starter

Ruby 3.2+ long-polling starter using the standard library HTTP client, direct HTTPS Bot API requests, and SQLite via the pinned `sqlite3` gem. It includes safe HTML escaping, user persistence, callback acknowledgement, transient retries, and Telegram `retry_after` handling.

## Run and test

Install Ruby, Bundler, and SQLite development headers, then run `bundle install`, `bundle exec ruby -Itest test/test_bot.rb`, and `BOT_TOKEN=... bundle exec ruby main.rb`. The database is stored at `data/bot.sqlite3` with versioned schema migrations.

## Docker deployment

Send `/newbot` to `@BotFather`. Copy `.env.example` to `.env` and replace the placeholder with your token. Run `docker compose up --build -d` from this folder. The named volume stores the database across restarts. Stop the bot before backing up the volume.

Try `/start` and tap Help. If polling fails, check `docker compose logs bot`, the token, any previously configured webhook, and whether another instance is polling this bot. Polling retries network errors. Outgoing messages retry only after an explicit Telegram rate limit to avoid duplicate sends.

Request errors omit URLs that contain the bot token. This starter has not made a live Telegram request.

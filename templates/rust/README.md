# Rust Telegram Bot API starter

This long-polling starter uses `teloxide` and SQLite through `rusqlite` with bundled SQLite. Cargo dependencies are pinned in `Cargo.toml` and `Cargo.lock`.

## Requirements and run

- Rust 1.89 or newer. CI and Docker use Rust 1.100.1.
- A bot token from `@BotFather`

```sh
cargo test --locked
# Set BOT_TOKEN in the process environment before running.
cargo run --release --locked
```

The program reads `BOT_TOKEN` and optional `DATABASE_PATH` from the process environment. It does not parse `.env` automatically. Keep credentials in a local environment or secret manager. The demo supports `/start`, `/help`, and `/count`. Teloxide's polling listener uses backoff for polling failures and handles Ctrl+C shutdown.

## Database

The starter initializes `schema_migrations` and `users` using idempotent SQL. SQLite works well for a single process on a persistent volume. It serializes writes. Move to managed PostgreSQL before running multiple replicas or when sustained concurrent writes require it. Back up the database consistently and test restore.

## Docker

```sh
docker build -t telegram-bot-rust .
docker run --rm -e BOT_TOKEN -v telegram-bot-data:/data telegram-bot-rust
```

## Verification

`cargo test --locked` runs offline SQLite tests and does not contact Telegram. The bot has not been live-tested. Teloxide provides long polling and webhook support. Check the pinned crate's current Bot API coverage before using methods added after the pinned release.

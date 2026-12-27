# Go Telegram Bot API starter

This long-polling starter uses `go-telegram/bot` with SQLite through the CGo-free `modernc.org/sqlite` driver. The module records dependency versions and checksums. Docker and CI use Go 1.27.5.

## Requirements and run

- Go 1.24 or newer
- A bot token from `@BotFather`

```sh
go test ./...
go vet ./...
# Set BOT_TOKEN in the process environment before running.
go run ./cmd/telegram-bot
```

The process reads `BOT_TOKEN` and optional `DATABASE_PATH` from its environment. It does not load `.env` itself. Never commit `.env`, tokens, or real user data. `/start`, `/help`, and `/count` are included. Long polling automatically resumes through the maintained library. Transient polling errors use library backoff. Handler errors are logged without request URLs or token values.

## Database

The starter creates `schema_migrations` and `users` idempotently. SQLite is a good fit for one process on persistent storage. Mount a persistent volume at `/data` in Docker. Use a managed PostgreSQL adapter before deploying multiple replicas or accepting sustained concurrent writes. Back up the SQLite file consistently and test restore.

## Docker

```sh
docker build -t telegram-bot-go .
docker run --rm -e BOT_TOKEN -v telegram-bot-data:/data telegram-bot-go
```

For local development, copy `.env.example` to `.env`, then export the value in your shell or use a local environment loader. The application never prints the token.

## Verification

`go test ./...` uses a temporary local SQLite database and does not contact Telegram. The bot has not been live-tested. Verify each newly introduced Bot API method against the pinned library before relying on it.

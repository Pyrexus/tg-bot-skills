# C# Telegram Bot API starter

.NET 10 starter using direct HTTPS Bot API requests, long polling, SQLite, and `HttpClient`. It demonstrates `/start` with an inline button, `/menu` with a reply keyboard, `/help`, safe text echo, token validation, bounded network retry, Telegram `retry_after` handling, and graceful Ctrl+C shutdown.

## Setup

Create a bot with `@BotFather`, copy `.env.example` to `.env`, and set `BOT_TOKEN`. Export the values before launching because the app does not load `.env` automatically.

```powershell
$env:BOT_TOKEN = 'your-token'
$env:DATABASE_PATH = './data/bot.sqlite3'
dotnet test TelegramBot.Tests/TelegramBot.Tests.csproj
dotnet run --project TelegramBot.csproj
```

SQLite migrations run idempotently at startup. Keep `./data` on persistent storage and back it up. Use one process. Move to managed PostgreSQL with a tested adapter before multiple replicas or sustained concurrent writes.

## Docker

```sh
docker build -t telegram-csharp-bot .
docker run --rm -e BOT_TOKEN -v "$PWD/data:/data" telegram-csharp-bot
```

`dotnet test` runs offline unit tests. API failures omit request URLs and token values. This starter has not been tested against a live Telegram bot.

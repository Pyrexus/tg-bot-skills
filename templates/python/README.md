# Telegram Bot API Python template

This starter uses the official HTTPS Bot API directly. That keeps newer methods available through a small raw-request boundary and avoids silently relying on a wrapper that may lag the current API.

## Included

- Long polling with duplicate-update protection
- `/start` and text-message handlers
- Inline and reply keyboard examples with callback-query acknowledgement and callback-linked ephemeral responses
- Rich-message block and button helpers demonstrating all four documented styles with callback actions
- HTML-safe classic fallback and rich-message size checks
- SQLite persistence boundary with versioned, idempotent schema migrations
- `retry_after` and transient network retry handling
- `.env.example`, Dockerfile, tests, and structured logging

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env
# edit .env and set BOT_TOKEN
telegram-bot
```

On PowerShell use `Copy-Item .env.example .env` and `.\.venv\Scripts\Activate.ps1`.

## BotFather setup

1. Open `@BotFather` and run `/newbot`.
2. Copy the token into `.env`.
3. Keep the token out of source control.

## Docker

```bash
docker build -t telegram-bot .
docker run --rm --env-file .env -v "$PWD/data:/app/data" telegram-bot
```

## Extension points

- Add feature handlers in `src/telegram_bot/handlers.py`.
- Put durable state behind `Database` in `src/telegram_bot/db.py`.
- Add new schema steps as increasing versions in `Database._migrations()`. Initialization applies each version once inside a SQLite transaction.
- Add new Bot API methods through `BotClient.call` in `src/telegram_bot/api.py`.
- Validate callback payloads and admin rights before adding privileged actions.
- `send_hybrid_message` uses its explicit `rich_supported` capability flag. This sample does not detect the recipient's Telegram client capabilities automatically.

The template has not performed a live Telegram request. Local tests validate payload shape and limit checks, not Telegram's full server schema or recipient-client rendering. Run the local tests first, then test with a disposable bot token in a private chat.

# Telegram Bot API Python template

This starter uses the official HTTPS Bot API directly. That keeps newer methods available through a small raw-request boundary and avoids silently relying on a wrapper that may lag the current API.

## Included

**Invoices are disabled by default.** The optional Stars demo can charge real funds without delivering a product. Keep `ENABLE_DEMO_STARS=no`. Only set it to `yes` in demo mode in a controlled Telegram test environment.

- Long polling with duplicate-update protection
- `/start` and text-message handlers
- Inline and reply keyboard examples with callback-query acknowledgement and callback-linked ephemeral responses
- Rich-message block and button helpers demonstrating all four documented styles with callback actions
- A demo Telegram Stars invoice for digital goods, with invoice checks at checkout and again before storing each receipt once
- A bounded `/stream` example that sends throttled draft previews in private chats. Other chats receive only the final message.
- HTML-safe classic fallback and rich-message size checks
- SQLite persistence boundary with versioned, idempotent schema migrations
- `retry_after` and transient network retry handling
- `.env.example`, Dockerfile, tests, and structured logging
- An opt-in physical fruit pickup marketplace mode with SQLite orders, buyer confirm/cancel, and owner-only order listing/fulfillment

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

1. Open the verified `@BotFather` account and run `/newbot`.
2. Choose a display name and a username ending in `bot`.
3. Copy the token directly into the ignored `.env` file or the host's secret store. Never paste it in chat or commit it.
4. Set privacy with `/setprivacy` only if the bot needs ordinary group messages. Use `/setinline` only for inline query features, `/setcommands` for the command menu, and `/setjoingroups` to control group access.
5. For payment features, follow the current `references/onboarding.md` checklist and Telegram's payment setup. Digital goods must use Telegram Stars.

## Configuration

| Variable | Required | Purpose and source |
|---|---|---|
| `BOT_TOKEN` | Always | Token from `@BotFather`. Keep it in `.env` or a host secret store. |
| `POLL_TIMEOUT_SECONDS` | Optional | Long-poll wait duration. Defaults to 30 seconds. |
| `RETRY_ATTEMPTS` | Optional | Bounded API retry count. Defaults to 3. |
| `DATABASE_PATH` | Optional | Persistent SQLite file path. Defaults to `./data/bot.sqlite3`. |
| `LOG_LEVEL` | Optional | Python logging level. Defaults to `INFO`. |
| `BOT_MODE` | Optional | `demo`, `marketplace`, `moderation`, `ai`, or `pdf`. Defaults to `demo`. |
| `ENABLE_DEMO_STARS` | Optional | Set to `yes` only to enable the non-fulfilling Stars demo. Keep `no` by default. |
| `OWNER_ID` | Marketplace and AI modes | Numeric Telegram user ID for owner-only actions. Do not use a username. |
| `OLLAMA_MODEL` | AI mode | Name of a model already installed in the local Ollama service. |
| `OLLAMA_URL` | Optional for AI mode | Private local Ollama endpoint. Defaults to `http://127.0.0.1:11434`. |

At startup the template calls `getMe` and stops with a clear message if Telegram rejects the token or the response is invalid. It does not print the token-bearing request URL. If the token leaks, use `@BotFather` `/token` to generate a new one, replace `.env` or the host secret, and restart.

## Docker

```bash
docker build -t telegram-bot .
docker run --rm --env-file .env -v "$PWD/data:/app/data" telegram-bot
```

## Extension points

### PDF notes and invoice previews

Set `BOT_MODE=pdf` and send `/pdf My notes` in a private chat. The bot wraps up to 3,500 characters across five A4 pages, using the built-in Western European font. It keeps the PDF in memory until upload. To preview an invoice, send the following as one message.

```text
/invoice
Apples | 2 | 2.50
Oranges | 1 | 3.25
```

Use up to 24 items with a name, positive whole quantity and USD unit price. The preview shows a subtotal only. It omits taxes, invoice numbers and payment processing. Add business details and review applicable requirements before issuing invoices.

### Local AI chat

Set `BOT_MODE=ai`, `OWNER_ID` and `OLLAMA_MODEL`. Run a local Ollama service with that model already installed. By default the bot uses `http://127.0.0.1:11434/api/chat`. For Docker Desktop use `OLLAMA_URL=http://host.docker.internal:11434` when the service is reachable privately from the container. Keep the model endpoint private. This mode does not use a hosted provider or require a paid API key.

The bot accepts one prompt at a time from the owner in private chats. Additional prompts during a generation are ignored. Prompts are sent to the local model and no history is written to SQLite. A 2,000-character input limit, 800 generated tokens, 3,200 output characters, 90-second generation deadline and at most 12 previews bound the workload. Each preview shows a Stop control. Stop or `/stop` cancels the matching stream and discards partial text. A Telegram request already in flight may still arrive. Completed text is sent once without markup. Tests simulate Ollama and Telegram, including closing a stalled connection.

### Group moderation

Set `BOT_MODE=moderation` to enable group commands. Give the bot administrator status with permission to delete messages in a test group. As the group owner or an administrator with delete permission, reply to an ordinary member's message with `/warn`, `/warnings`, `/clearwarnings` or `/delete`. Check permissions again after changing roles. The bot ignores commands addressed to another bot, rejects anonymous senders, and never bans anyone. Telegram may reject a deletion based on the message type or age.

The SQLite ledger keeps the group, command message ID, target user ID and action for each warning or reset. Clearing the count retains prior entries for deduplication. Decide on retention and backups before using this mode with real users. Demo commands are disabled.

### Other modes

- Add feature handlers in `src/telegram_bot/handlers.py`.
- Put durable state behind `Database` in `src/telegram_bot/db.py`.
- Add new schema steps as increasing versions in `Database._migrations()`. Initialization applies each version once inside a SQLite transaction.
- Add new Bot API methods through `BotClient.call` in `src/telegram_bot/api.py`.
- Validate callback payloads and admin rights before adding privileged actions.
- `/buy` is a digital-goods Stars demonstration. It validates the exact invoice payload, XTR currency, and amount before approval, then records each Telegram charge once. It does not deliver a product or implement refunds. Physical goods need an external provider integration and its own verified webhook flow.
- `/stream` is a fixed demonstration with a 3,200-character output ceiling and at most four draft updates, spaced by 500 ms. Draft previews are temporary. The final `sendMessage` call creates the persistent chat message. A real AI provider needs its own timeout, cancellation, rate, and cost controls.
- Set `BOT_MODE=marketplace` and a numeric `OWNER_ID` to enable the physical fruit pickup example. Customers use `/fruits`, select a product, and confirm or cancel an order. Orders persist in SQLite and are marked fulfilled only by the configured owner through `/orders` or `/fulfill ORDER_ID`. This example records a cash amount for pickup and never charges money or calls a payment API. Marketplace mode routes all updates through the marketplace handlers and does not expose the demo invoice, rich-message, or streaming commands.
- `send_hybrid_message` uses its explicit `rich_supported` capability flag. This sample does not detect the recipient's Telegram client capabilities automatically.

The template has not performed a live Telegram request. Local tests validate payload shape and limit checks, not Telegram's full server schema or recipient-client rendering. Run the local tests first, then test with a disposable bot token in a private chat.

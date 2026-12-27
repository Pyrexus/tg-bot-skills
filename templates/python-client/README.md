# Telethon client account starter

This starter uses Telethon 1.46.0 for a Telegram user account. It handles only your own outgoing messages in private chats and provides `/self`, `/help`, and `/save <text>` for Saved Messages. It does not implement bulk outreach, scraping, contact importing, unsolicited messaging, or group automation.

Telethon's session is an account credential with the same practical risk as a password. These client-account projects can access user chats and account actions that Bot API projects cannot. Only enable this route when the account owner explicitly requests a client API bot.

## Setup

Create an API ID and API hash through Telegram's developer tools. Copy `.env.example` to `.env`, fill in the values, and run:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python -m pip install --no-deps -e .
telegram-client
```

On Windows PowerShell activate the environment with `.\.venv\Scripts\Activate.ps1`. Use a dedicated private directory for session storage. New directories are created before the client opens its file. The starter leaves existing directory permissions unchanged.

The first run asks for the login code and, when enabled, the 2FA password. Telethon's `TELEGRAM_SESSION_PATH.session` file contains reusable account authorization and is not encrypted by Telethon. Treat it like a password. The starter applies owner-only file permissions where the operating system supports them. Keep it outside source control and mount it on private storage with full-disk or volume encryption. Do not copy it into logs, tickets, or chat.

`processed_messages` in SQLite deduplicates outgoing Saved Messages handling. The default flood wait threshold is 20 seconds. The starter handles no flood wait automatically. A `/save` operation retries one wait of up to 20 seconds. Longer waits stop the operation so a deployment does not sleep indefinitely.

## Docker Compose

```sh
docker compose run --rm client
```

The compose file mounts `./data` for the session and SQLite database. Use a private host, restrictive file permissions, and an encrypted backup policy. This template has no live Telegram test and never asks for credentials in CI.

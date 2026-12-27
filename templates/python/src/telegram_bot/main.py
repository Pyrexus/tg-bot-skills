from __future__ import annotations

import asyncio
import logging
import signal
import time
from typing import Any

from .api import BotClient, TelegramApiError
from .config import Settings
from .db import Database
from .handlers import dispatch_update


def validate_bot_token(client: BotClient) -> dict[str, Any]:
    try:
        identity = client.call("getMe")
    except TelegramApiError as exc:
        if exc.error_code == 401:
            raise SystemExit("Telegram rejected BOT_TOKEN. Check the value in .env or the host secret store, then restart.") from None
        raise SystemExit(f"Telegram token check failed ({exc.error_code or 'network error'}). Check connectivity and BOT_TOKEN.") from None
    if not isinstance(identity, dict) or type(identity.get("id")) is not int or not identity.get("is_bot"):
        raise SystemExit("Telegram getMe returned an unexpected bot identity. Check BOT_TOKEN and API compatibility.")
    return identity


def run() -> None:
    settings = Settings.from_env()
    logging.basicConfig(level=getattr(logging, settings.log_level, logging.INFO), format="%(asctime)s %(levelname)s %(message)s")
    logger = logging.getLogger("telegram_bot")
    client = BotClient(settings.bot_token, settings.retry_attempts)
    identity = validate_bot_token(client)
    logger.info("Telegram token validated for @%s", identity.get("username", "bot"))
    if settings.bot_mode == "ai":
        from .ai import poll_ai
        asyncio.run(poll_ai(client, settings))
        return
    database = Database(settings.database_path)
    database.initialize()
    stopped = False

    def stop(_signum: int, _frame: Any) -> None:
        nonlocal stopped
        stopped = True
        logger.info("shutdown requested")

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    offset: int | None = None
    logger.info("bot started with long polling")
    while not stopped:
        try:
            updates = client.get_updates(offset, settings.poll_timeout_seconds)
        except TelegramApiError as exc:
            logger.warning("Polling failed (code %s)", exc.error_code)
            if exc.error_code in {401, 404, 409}:
                raise SystemExit("Check the bot token and ensure only one poller is running.") from None
            time.sleep(max(1, exc.retry_after or 5))
            continue
        for update in updates:
            offset = int(update["update_id"]) + 1
            try:
                dispatch_update(client, database, update, mode=settings.bot_mode,
                                owner_id=settings.owner_id, demo_stars=settings.demo_stars)
            except Exception as exc:
                logger.error("Update %s failed (%s)", update.get("update_id"), type(exc).__name__)
    logger.info("bot stopped")

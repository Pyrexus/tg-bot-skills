from __future__ import annotations

import logging
import signal
from typing import Any

from .api import BotClient
from .config import Settings
from .db import Database
from .handlers import dispatch_update


def run() -> None:
    settings = Settings.from_env()
    logging.basicConfig(level=getattr(logging, settings.log_level, logging.INFO), format="%(asctime)s %(levelname)s %(message)s")
    logger = logging.getLogger("telegram_bot")
    client = BotClient(settings.bot_token, settings.retry_attempts)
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
        for update in client.get_updates(offset, settings.poll_timeout_seconds):
            offset = int(update["update_id"]) + 1
            try:
                dispatch_update(client, database, update, mode=settings.bot_mode, owner_id=settings.owner_id)
            except Exception:
                logger.exception("update handling failed", extra={"update_id": update.get("update_id")})
    logger.info("bot stopped")

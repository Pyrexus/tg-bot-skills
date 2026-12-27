from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    bot_token: str
    poll_timeout_seconds: int = 30
    retry_attempts: int = 3
    database_path: str = "./data/bot.sqlite3"
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv(override=False)
        token = os.getenv("BOT_TOKEN", "").strip()
        if not token or token == "replace-with-botfather-token":
            raise RuntimeError("BOT_TOKEN is required. Copy .env.example to .env and set it.")
        return cls(
            bot_token=token,
            poll_timeout_seconds=max(1, int(os.getenv("POLL_TIMEOUT_SECONDS", "30"))),
            retry_attempts=max(1, int(os.getenv("RETRY_ATTEMPTS", "3"))),
            database_path=os.getenv("DATABASE_PATH", "./data/bot.sqlite3"),
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        )

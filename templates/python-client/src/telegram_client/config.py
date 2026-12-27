from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    api_id: int
    api_hash: str
    phone: str
    session_path: str
    database_path: str
    flood_sleep_threshold: int = 20

    @classmethod
    def from_env(cls) -> "Settings":
        try:
            api_id = int(os.environ["TELEGRAM_API_ID"])
        except (KeyError, ValueError) as error:
            raise RuntimeError("TELEGRAM_API_ID must be a numeric value") from error
        api_hash = os.environ.get("TELEGRAM_API_HASH", "")
        if not api_hash or api_hash == "replace-with-api-hash":
            raise RuntimeError("TELEGRAM_API_HASH is required")
        phone = os.environ.get("TELEGRAM_PHONE", "")
        if not phone:
            raise RuntimeError("TELEGRAM_PHONE is required")
        threshold = int(os.environ.get("FLOOD_SLEEP_THRESHOLD_SECONDS", "20"))
        if not 0 <= threshold <= 120:
            raise RuntimeError("FLOOD_SLEEP_THRESHOLD_SECONDS must be between 0 and 120")
        return cls(
            api_id=api_id,
            api_hash=api_hash,
            phone=phone,
            session_path=os.environ.get("TELEGRAM_SESSION_PATH", "./data/telegram-client"),
            database_path=os.environ.get("DATABASE_PATH", "./data/client.sqlite3"),
            flood_sleep_threshold=threshold,
        )

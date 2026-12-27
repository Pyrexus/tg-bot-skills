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
    bot_mode: str = "demo"
    owner_id: int | None = None
    demo_stars: bool = False
    ollama_model: str = ""
    ollama_url: str = "http://127.0.0.1:11434"

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv(override=False)
        token = os.getenv("BOT_TOKEN", "").strip()
        if not token or token == "replace-with-botfather-token":
            raise RuntimeError("BOT_TOKEN is required. Copy .env.example to .env and set it.")
        bot_mode = os.getenv("BOT_MODE", "demo").strip().lower()
        if bot_mode not in {"demo", "marketplace", "moderation", "ai", "pdf"}:
            raise RuntimeError("BOT_MODE must be demo, marketplace, moderation, ai or pdf")
        owner_value = os.getenv("OWNER_ID", "").strip()
        try:
            owner_id = int(owner_value) if owner_value else None
        except ValueError as exc:
            raise RuntimeError("OWNER_ID must be a numeric Telegram user ID") from exc
        if owner_id is not None and owner_id <= 0:
            raise RuntimeError("OWNER_ID must be a positive Telegram user ID")
        if bot_mode in {"marketplace", "ai"} and owner_id is None:
            raise RuntimeError(f"OWNER_ID is required when BOT_MODE={bot_mode}")
        model = os.getenv("OLLAMA_MODEL", "").strip()
        url = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").strip().rstrip("/")
        if bot_mode == "ai":
            if not model:
                raise RuntimeError("OLLAMA_MODEL must name a locally installed model")
            if url not in {"http://127.0.0.1:11434", "http://localhost:11434", "http://host.docker.internal:11434"}:
                raise RuntimeError("Use a local OLLAMA_URL on port 11434")
        return cls(
            bot_token=token,
            poll_timeout_seconds=max(1, int(os.getenv("POLL_TIMEOUT_SECONDS", "30"))),
            retry_attempts=max(1, int(os.getenv("RETRY_ATTEMPTS", "3"))),
            database_path=os.getenv("DATABASE_PATH", "./data/bot.sqlite3"),
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
            bot_mode=bot_mode,
            owner_id=owner_id,
            demo_stars=os.getenv("ENABLE_DEMO_STARS") == "yes",
            ollama_model=model,
            ollama_url=url,
        )

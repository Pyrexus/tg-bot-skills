from __future__ import annotations

import time
from typing import Any

import requests


class TelegramApiError(RuntimeError):
    def __init__(self, description: str, error_code: int | None = None, retry_after: int | None = None) -> None:
        super().__init__(description)
        self.description = description
        self.error_code = error_code
        self.retry_after = retry_after


class BotClient:
    def __init__(self, token: str, retry_attempts: int = 3, session: requests.Session | None = None) -> None:
        self.base_url = f"https://api.telegram.org/bot{token}"
        self.retry_attempts = retry_attempts
        self.session = session or requests.Session()

    def call(self, method: str, payload: dict[str, Any] | None = None) -> Any:
        payload = payload or {}
        for attempt in range(self.retry_attempts):
            try:
                response = self.session.post(f"{self.base_url}/{method}", json=payload, timeout=60)
                data = response.json()
            except (requests.RequestException, ValueError) as exc:
                if attempt + 1 == self.retry_attempts:
                    # Request-library exception messages can include the full URL,
                    # which contains the bot token. Keep diagnostics secret-safe.
                    raise TelegramApiError(
                        f"Telegram request failed ({type(exc).__name__})"
                    ) from exc
                time.sleep(min(2**attempt, 8))
                continue
            if data.get("ok"):
                return data.get("result")
            parameters = data.get("parameters") or {}
            retry_after = parameters.get("retry_after")
            if retry_after is not None and attempt + 1 < self.retry_attempts:
                time.sleep(min(int(retry_after), 60))
                continue
            raise TelegramApiError(data.get("description", "Telegram API error"), data.get("error_code"), retry_after)
        raise TelegramApiError("Telegram request exhausted retry attempts")

    def get_updates(self, offset: int | None, timeout: int) -> list[dict[str, Any]]:
        payload: dict[str, Any] = {"timeout": timeout, "allowed_updates": ["message", "callback_query"]}
        if offset is not None:
            payload["offset"] = offset
        return self.call("getUpdates", payload)

    def send_message(self, chat_id: int | str, text: str, reply_markup: dict[str, Any] | None = None) -> Any:
        payload: dict[str, Any] = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
        if reply_markup:
            payload["reply_markup"] = reply_markup
        return self.call("sendMessage", payload)

    def answer_callback_query(self, callback_query_id: str, text: str | None = None) -> Any:
        payload: dict[str, Any] = {"callback_query_id": callback_query_id}
        if text:
            payload["text"] = text
        return self.call("answerCallbackQuery", payload)

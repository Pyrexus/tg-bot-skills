from __future__ import annotations

import time
from typing import Any

import requests

from .rich_messages import validate_input_rich_message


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

    def call(self, method: str, payload: dict[str, Any] | None = None, *, files: dict | None = None) -> Any:
        payload = payload or {}
        for attempt in range(self.retry_attempts):
            try:
                body = {"data": payload, "files": files} if files else {"json": payload}
                response = self.session.post(f"{self.base_url}/{method}", **body, timeout=60)
                data = response.json()
            except (requests.RequestException, ValueError) as exc:
                if files or attempt + 1 == self.retry_attempts:
                    # Request-library exception messages can include the full URL,
                    # which contains the bot token. Keep diagnostics secret-safe.
                    raise TelegramApiError(
                        f"Telegram request failed ({type(exc).__name__})"
                    ) from None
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

    def send_pdf(self, chat_id: int, data: bytes, *, invoice: bool) -> Any:
        name = "invoice-preview.pdf" if invoice else "notes.pdf"
        return self.call("sendDocument", {"chat_id": chat_id}, files={"document": (name, data, "application/pdf")})

    def get_updates(self, offset: int | None, timeout: int) -> list[dict[str, Any]]:
        payload: dict[str, Any] = {
            "timeout": timeout,
            "allowed_updates": ["message", "callback_query", "pre_checkout_query", "stopped_message_generation"],
        }
        if offset is not None:
            payload["offset"] = offset
        return self.call("getUpdates", payload)

    def send_message(self, chat_id: int | str, text: str, reply_markup: dict[str, Any] | None = None) -> Any:
        payload: dict[str, Any] = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
        if reply_markup:
            payload["reply_markup"] = reply_markup
        return self.call("sendMessage", payload)

    def send_message_draft(self, chat_id: int | str, draft_id: int, text: str) -> Any:
        if not 1 <= draft_id <= 2_147_483_647:
            raise ValueError("Draft ID must be between 1 and 2147483647")
        if not text or len(text) > 4096:
            raise ValueError("Draft text must contain 1 to 4096 characters")
        return self.call("sendMessageDraft", {
            "chat_id": chat_id,
            "draft_id": draft_id,
            "text": text,
        })

    def stream_text(self, chat_id: int | str, draft_id: int, text: str) -> Any:
        max_output_chars = 3200
        max_draft_chars = 800
        min_update_interval_seconds = 0.5
        if not text or len(text) > max_output_chars:
            raise ValueError(f"Stream output must contain 1 to {max_output_chars} characters")
        if not 1 <= draft_id <= 2_147_483_647:
            raise ValueError("Draft ID must be between 1 and 2147483647")

        chunks = [text[index:index + max_draft_chars] for index in range(0, len(text), max_draft_chars)]
        preview = ""
        for index, chunk in enumerate(chunks):
            preview += chunk
            if index:
                time.sleep(min_update_interval_seconds)
            self.send_message_draft(chat_id, draft_id, preview)
        return self.send_message(chat_id, text)

    def send_reply_keyboard(
        self,
        chat_id: int | str,
        text: str,
        rows: list[list[str]],
        *,
        resize: bool = True,
        one_time: bool = False,
    ) -> Any:
        if not rows or any(not row for row in rows):
            raise ValueError("Reply keyboard must contain non-empty rows")
        if any(not isinstance(label, str) or not label.strip() for row in rows for label in row):
            raise ValueError("Reply keyboard labels must be non-empty strings")
        markup = {
            "keyboard": [[{"text": label} for label in row] for row in rows],
            "resize_keyboard": resize,
            "one_time_keyboard": one_time,
        }
        return self.send_message(chat_id, text, markup)

    def send_rich_message(
        self,
        chat_id: int | str,
        rich_message: dict[str, Any],
        reply_markup: dict[str, Any] | None = None,
    ) -> Any:
        validate_input_rich_message(rich_message)
        payload: dict[str, Any] = {"chat_id": chat_id, "rich_message": rich_message}
        if reply_markup:
            payload["reply_markup"] = reply_markup
        return self.call("sendRichMessage", payload)

    def send_hybrid_message(
        self,
        chat_id: int | str,
        rich_message: dict[str, Any],
        fallback_html: str,
        *,
        rich_supported: bool,
    ) -> Any:
        """Select rich output only when the caller has confirmed support."""
        if rich_supported:
            return self.send_rich_message(chat_id, rich_message)
        return self.send_message(chat_id, fallback_html)

    def answer_callback_query(self, callback_query_id: str, text: str | None = None) -> Any:
        payload: dict[str, Any] = {"callback_query_id": callback_query_id}
        if text:
            payload["text"] = text
        return self.call("answerCallbackQuery", payload)

    def send_ephemeral_callback(self, callback_query_id: str, text: str) -> Any:
        if not callback_query_id.strip() or not text.strip():
            raise ValueError("Callback ID and ephemeral reply text are required")
        return self.call("sendMessage", {
            "text": text,
            "ephemeral_message_parameters": {"callback_query_id": callback_query_id},
        })

    def send_stars_invoice(self, chat_id: int | str, payload: str, title: str, description: str, amount: int) -> Any:
        if not payload or len(payload.encode("utf-8")) > 128:
            raise ValueError("Invoice payload must contain 1 to 128 UTF-8 bytes")
        if amount < 1:
            raise ValueError("Invoice amount must be positive")
        return self.call("sendInvoice", {
            "chat_id": chat_id,
            "title": title,
            "description": description,
            "payload": payload,
            "provider_token": "",
            "currency": "XTR",
            "prices": [{"label": title, "amount": amount}],
        })

    def answer_pre_checkout_query(self, query_id: str, ok: bool, error_message: str | None = None) -> Any:
        payload: dict[str, Any] = {"pre_checkout_query_id": query_id, "ok": ok}
        if error_message and not ok:
            payload["error_message"] = error_message
        return self.call("answerPreCheckoutQuery", payload)

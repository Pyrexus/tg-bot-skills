from __future__ import annotations

from html import escape
from typing import Any

from .api import BotClient
from .db import Database


def dispatch_update(client: BotClient, database: Database, update: dict[str, Any]) -> None:
    callback = update.get("callback_query")
    if callback:
        data = callback.get("data")
        if data != "hello":
            client.answer_callback_query(callback["id"], "This button is no longer available.")
            return
        client.answer_callback_query(callback["id"], "Received")
        message = callback.get("message") or {}
        chat = message.get("chat") or {}
        if chat.get("id") is not None:
            client.send_message(chat["id"], "You pressed the button.")
        return

    message = update.get("message") or {}
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    if chat_id is None:
        return
    user = message.get("from") or {}
    if user.get("id") is not None:
        database.remember_user(int(user["id"]))
    text = str(message.get("text") or "").strip()
    if text.startswith("/start"):
        client.send_message(
            chat_id,
            "<b>Welcome</b>\nTell me what you need.",
            {"inline_keyboard": [[{"text": "Say hello", "callback_data": "hello"}]]},
        )
    elif text:
        client.send_message(chat_id, f"You said: <code>{escape(text)}</code>")

from __future__ import annotations

from html import escape
from typing import Any

from .api import BotClient
from .db import Database


def dispatch_update(client: BotClient, database: Database, update: dict[str, Any]) -> None:
    callback = update.get("callback_query")
    if callback:
        data = callback.get("data")
        callback_replies = {
            "hello": "You pressed the inline button.",
            "details": "This is a safe demo product.",
            "buy:1": "Purchase selected. Verify the order server-side before fulfillment.",
            "cancel": "Cancelled.",
            "more": "More details are available in the product description.",
        }
        if data not in callback_replies:
            client.answer_callback_query(callback["id"], "This button is no longer available.")
            return
        client.answer_callback_query(callback["id"], "Received")
        client.send_ephemeral_callback(callback["id"], callback_replies[data])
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
    elif text == "/menu":
        client.send_reply_keyboard(chat_id, "Choose an option.", [["Catalog", "Help"], ["Hide keyboard"]])
    elif text == "/rich":
        rich_message = {
            "blocks": [
                {"type": "heading", "size": 2, "text": "Shop"},
                {"type": "paragraph", "text": "Rich message buttons support semantic styles."},
                {"type": "buttons", "buttons": [
                    {"text": "Details", "style": "primary", "callback_data": "details"},
                    {"text": "Buy", "style": "success", "callback_data": "buy:1"},
                    {"text": "Cancel", "style": "danger", "callback_data": "cancel"},
                    {"text": "More", "style": "link", "callback_data": "more"},
                ]},
            ]
        }
        # This sample opts into Bot API rich output. Callers with a known
        # classic-only target should set rich_supported=False for HTML fallback.
        client.send_hybrid_message(
            chat_id,
            rich_message,
            "<b>Shop</b>\nBuy or cancel.",
            rich_supported=True,
        )
    elif text == "Hide keyboard":
        client.send_message(chat_id, "Keyboard closed.", {"remove_keyboard": True})
    elif text == "Help":
        client.send_message(chat_id, "Use /start, /menu, or /rich.")
    elif text:
        client.send_message(chat_id, f"You said: <code>{escape(text)}</code>")

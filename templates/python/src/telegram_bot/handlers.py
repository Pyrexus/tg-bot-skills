from __future__ import annotations

from html import escape
from typing import Any

from .api import BotClient
from .db import Database

STARS_INVOICE_PAYLOAD = "demo-digital-item-v1"
STARS_INVOICE_AMOUNT = 100


def matches_demo_invoice(invoice: dict[str, Any]) -> bool:
    return (
        invoice.get("invoice_payload") == STARS_INVOICE_PAYLOAD
        and invoice.get("currency") == "XTR"
        and type(invoice.get("total_amount")) is int
        and invoice["total_amount"] == STARS_INVOICE_AMOUNT
    )


def dispatch_update(client: BotClient, database: Database, update: dict[str, Any], *, mode: str = "demo",
                    owner_id: int | None = None, demo_stars: bool = False) -> None:
    pre_checkout = update.get("pre_checkout_query")
    if pre_checkout:
        valid = mode == "demo" and demo_stars and matches_demo_invoice(pre_checkout)
        client.answer_pre_checkout_query(
            str(pre_checkout["id"]), valid, None if valid else "This invoice is no longer valid.",
        )
        return
    if mode == "pdf":
        from .pdf_tool import handle_pdf
        if update.get("message"):
            handle_pdf(client, update["message"])
        return
    if mode == "moderation":
        from .moderation import moderate
        moderate(client, database, update)
        return
    if mode == "marketplace":
        if owner_id is None:
            raise RuntimeError("OWNER_ID is required in marketplace mode")
        from .marketplace import dispatch_marketplace_update
        dispatch_marketplace_update(client, database, update, owner_id)
        return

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
    successful_payment = message.get("successful_payment")
    payer_id = (message.get("from") or {}).get("id")
    if successful_payment is not None:
        if not isinstance(successful_payment, dict) or not matches_demo_invoice(successful_payment):
            return
        charge_id = successful_payment.get("telegram_payment_charge_id")
        if payer_id is None or not isinstance(charge_id, str) or not charge_id.strip():
            return
        is_new = database.record_star_payment(int(payer_id), successful_payment)
        if is_new:
            client.send_message(payer_id, "Payment received. The demo recorded it once. No product is fulfilled by this sample.")
        return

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
    elif text == "/buy" and demo_stars:
        client.send_stars_invoice(
            chat_id,
            STARS_INVOICE_PAYLOAD,
            "Demo digital item",
            "A test example for Telegram Stars digital goods.",
            STARS_INVOICE_AMOUNT,
        )
    elif text == "/stream":
        output = (
            "This is a small streaming example. Draft updates are temporary, throttled, and bounded. "
            "The final complete text is sent as a normal message so it remains in chat history."
        )
        if chat.get("type") == "private":
            draft_id = (int(message.get("message_id", 0)) & 2_147_483_647) or 1
            client.stream_text(chat_id, draft_id, output)
        else:
            client.send_message(chat_id, output)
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
        client.send_message(chat_id, "Use /start, /menu, /rich or /stream.")
    elif text:
        client.send_message(chat_id, f"You said: <code>{escape(text)}</code>")

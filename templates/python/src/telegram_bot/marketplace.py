from __future__ import annotations

import re
from html import escape
from typing import Any

from .api import BotClient
from .db import Database


def money(cents: int) -> str:
    dollars, remainder = divmod(cents, 100)
    return f"${dollars}.{remainder:02d}"


def _is_owner(user_id: int | None, owner_id: int | None) -> bool:
    return user_id is not None and owner_id is not None and user_id == owner_id


def dispatch_marketplace_update(client: BotClient, database: Database, update: dict[str, Any], owner_id: int) -> None:
    callback = update.get("callback_query")
    if callback:
        callback_id = str(callback.get("id", ""))
        raw_user_id = (callback.get("from") or {}).get("id")
        if type(raw_user_id) is not int or raw_user_id <= 0 or not callback_id:
            client.answer_callback_query(callback_id, "This action is unavailable")
            return
        user_id = int(raw_user_id)
        message = callback.get("message") or {}
        callback_chat = message.get("chat") or {}
        chat_id = callback_chat.get("id")
        if callback_chat.get("type") != "private":
            client.answer_callback_query(callback_id, "Use the marketplace in a private chat")
            return
        data = str(callback.get("data") or "")
        if chat_id != user_id or not re.fullmatch(r"market:(?:item|order|confirm|cancel|fulfill):[1-9][0-9]{0,14}", data):
            client.answer_callback_query(callback_id, "Unknown marketplace action")
            return
        if data.startswith("market:item:"):
            fruit = database.get_fruit(int(data.rsplit(":", 1)[1]))
            if fruit and chat_id is not None:
                client.answer_callback_query(callback_id, "Product selected")
                client.send_message(chat_id, f"<b>{escape(str(fruit['name']))}</b>\n{escape(str(fruit['description']))}\nPrice: {money(int(fruit['price_cents']))} per {escape(str(fruit['unit']))}", {"inline_keyboard": [[{"text": "Order for pickup", "callback_data": f"market:order:{fruit['fruit_id']}"}]]})
            else:
                client.answer_callback_query(callback_id, "Product unavailable")
            return
        if data.startswith("market:order:") and chat_id is not None:
            order_id = database.create_order(user_id, int(chat_id), int(data.rsplit(":", 1)[1]), f"callback:{callback_id}")
            if order_id is None:
                client.answer_callback_query(callback_id, "Product unavailable")
                return
            order = database.get_order(order_id)
            client.answer_callback_query(callback_id, "Order created")
            client.send_message(chat_id, f"Order #{order_id} for {escape(str(order['fruit_name']))} is ready.\nCash due at pickup: {money(int(order['unit_price_cents']) * int(order['quantity']))}", {"inline_keyboard": [[{"text": "Confirm order", "callback_data": f"market:confirm:{order_id}"}, {"text": "Cancel", "callback_data": f"market:cancel:{order_id}"}]]})
            return
        if data.startswith("market:confirm:") or data.startswith("market:cancel:"):
            action, raw_id = data.rsplit(":", 1)
            status = "confirmed" if action.endswith("confirm") else "cancelled"
            changed = database.set_order_status(int(raw_id), status, actor_user_id=user_id, owner_id=owner_id)
            client.answer_callback_query(callback_id, "Updated" if changed else "Order cannot be updated")
            if changed and chat_id is not None:
                client.send_message(chat_id, f"Order #{raw_id} {status}." if status == "confirmed" else f"Order #{raw_id} cancelled.")
            return
        if data.startswith("market:fulfill:"):
            raw_id = data.rsplit(":", 1)[1]
            changed = _is_owner(user_id, owner_id) and database.set_order_status(int(raw_id), "fulfilled", actor_user_id=user_id, owner_id=owner_id)
            client.answer_callback_query(callback_id, "Fulfilled" if changed else "Order cannot be fulfilled")
            if changed:
                order = database.get_order(int(raw_id))
                client.send_message(int(order["chat_id"]), f"Your order #{raw_id} is ready for pickup. Please pay cash at pickup.")
            return
        client.answer_callback_query(callback_id, "Unknown marketplace action")
        return

    message = update.get("message") or {}
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    user_id = (message.get("from") or {}).get("id")
    if chat_id is None or user_id is None:
        return
    if chat.get("type") != "private":
        return
    database.remember_user(int(user_id))
    text = str(message.get("text") or "").strip()
    if text in {"/start", "/fruits", "Catalog"}:
        fruits = database.list_fruits()
        lines = ["<b>Fruit pickup market</b>", "Choose a fruit. Payment is cash at pickup."]
        buttons = []
        for fruit in fruits:
            lines.append(f"{escape(str(fruit['name']))} - {money(int(fruit['price_cents']))}/{escape(str(fruit['unit']))}")
            buttons.append({"text": str(fruit["name"]), "callback_data": f"market:item:{fruit['fruit_id']}"})
        client.send_message(chat_id, "\n".join(lines), {"inline_keyboard": [buttons]})
    elif text == "/orders":
        if not _is_owner(int(user_id), owner_id):
            client.send_message(chat_id, "Owner access is required.")
            return
        orders = database.list_orders(statuses=("confirmed",))
        if not orders:
            client.send_message(chat_id, "No confirmed orders.")
            return
        lines = ["<b>Confirmed pickup orders</b>"]
        buttons = []
        for order in orders:
            total = int(order["unit_price_cents"]) * int(order["quantity"])
            lines.append(f"Order #{order['order_id']} - {escape(str(order['fruit_name']))} x{order['quantity']} - {money(total)}")
            buttons.append([{"text": f"Fulfill #{order['order_id']}", "style": "success", "callback_data": f"market:fulfill:{order['order_id']}"}])
        client.send_message(chat_id, "\n".join(lines), {"inline_keyboard": buttons})
    elif text.startswith("/fulfill "):
        if not _is_owner(int(user_id), owner_id):
            client.send_message(chat_id, "Owner access is required.")
            return
        if not re.fullmatch(r"/fulfill\s+[1-9][0-9]{0,14}", text):
            client.send_message(chat_id, "Usage: /fulfill ORDER_ID")
            return
        order_id = int(text.split(maxsplit=1)[1])
        order = database.get_order(order_id)
        if order and database.set_order_status(order_id, "fulfilled", actor_user_id=int(user_id), owner_id=owner_id):
            client.send_message(chat_id, f"Order #{order_id} fulfilled.")
            client.send_message(int(order["chat_id"]), f"Your order #{order_id} is ready for pickup. Please pay cash at pickup.")
        else:
            client.send_message(chat_id, "Order cannot be fulfilled.")
    elif text in {"/help", "Help"}:
        client.send_message(chat_id, "Use /fruits to browse, then confirm or cancel a cash-on-pickup order. The owner uses /orders and /fulfill ORDER_ID.")
    elif text:
        client.send_message(chat_id, "Use /fruits to browse the catalog.")

"""Explicit, reply-only moderation for groups. No automatic bans or account actions."""

from __future__ import annotations

from typing import Any

from .api import BotClient, TelegramApiError
from .db import Database

COMMANDS = {"/warn", "/warnings", "/clearwarnings", "/delete"}
HELP = ("Reply to a group member's message with /warn, /warnings, /clearwarnings or /delete. "
        "Both the bot and the moderator need permission to delete messages.")


def can_moderate(member: dict[str, Any]) -> bool:
    return member.get("status") == "creator" or (
        member.get("status") == "administrator" and member.get("can_delete_messages") is True
    )


def moderate(client: BotClient, database: Database, update: dict[str, Any]) -> None:
    message = update.get("message") or {}
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    text = (message.get("text") or "").strip()
    if not text.startswith("/") or type(chat_id) is not int:
        return
    command, _, mention = text.split()[0].lower().partition("@")
    if command not in COMMANDS | {"/start", "/help"}:
        return
    me = client.call("getMe")
    usernames = [me.get("username") or "", *me.get("active_usernames", [])]
    if mention and mention not in {name.lower() for name in usernames}:
        return
    if command in {"/start", "/help"} or chat.get("type") not in {"group", "supergroup"}:
        client.send_message(chat_id, HELP)
        return
    reply = message.get("reply_to_message") or {}
    actor, target = message.get("from") or {}, reply.get("from") or {}
    if (message.get("sender_chat") or reply.get("sender_chat") or actor.get("is_bot") or target.get("is_bot")
            or actor.get("id") == target.get("id") or (reply.get("chat") or {}).get("id") != chat_id
            or any(type(value) is not int or value <= 0 for value in
                   (actor.get("id"), target.get("id"), reply.get("message_id"), message.get("message_id")))):
        client.send_message(chat_id, "Reply to another member's message using your own account.")
        return

    def member(user_id: int) -> dict[str, Any]:
        return client.call("getChatMember", {"chat_id": chat_id, "user_id": user_id})

    try:
        if not can_moderate(member(me["id"])) or not can_moderate(member(actor["id"])):
            client.send_message(chat_id, "Both the bot and the moderator need delete permission.")
            return
        if member(target["id"]).get("status") not in {"member", "restricted"}:
            client.send_message(chat_id, "Only ordinary group members can be moderated.")
            return
        if command == "/delete":
            client.call("deleteMessage", {"chat_id": chat_id, "message_id": reply["message_id"]})
            return
    except TelegramApiError:
        client.send_message(chat_id, "Telegram could not verify permissions or complete this action.")
        return
    count = database.warning_count(chat_id, target["id"], command, message["message_id"])
    client.send_message(chat_id, f"Warnings for user {target['id']} in this group: {count}.")

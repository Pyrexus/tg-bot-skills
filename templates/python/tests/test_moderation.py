from unittest.mock import Mock, call

import pytest

from telegram_bot.api import TelegramApiError
from telegram_bot.db import Database
from telegram_bot.handlers import dispatch_update


def group_command(command, message_id=10, chat_id=-100):
    chat = {"type": "supergroup", "id": chat_id}
    return {"message": {"message_id": message_id, "text": command, "from": {"id": 2}, "chat": chat,
                        "reply_to_message": {"message_id": 5, "from": {"id": 3}, "chat": chat}}}


@pytest.fixture
def group(tmp_path):
    client = Mock()
    database = Database(str(tmp_path / "test.sqlite3"))
    database.initialize()
    roles = {1: {"status": "administrator", "can_delete_messages": True},
             2: {"status": "creator"}, 3: {"status": "member"}}

    def respond(method, args=None):
        if method == "getMe":
            return {"id": 1, "username": "my_bot"}
        if method == "getChatMember":
            return roles[args["user_id"]]
        return True

    client.call.side_effect = respond
    return client, database, roles


def test_warnings_are_group_local_idempotent_and_clearable(group):
    client, db, _ = group
    for update in [group_command("/warn"), group_command("/warn"), group_command("/warnings", 11, -200),
                   group_command("/clearwarnings", 12), group_command("/warn", 11), group_command("/warn", 13)]:
        dispatch_update(client, db, update, mode="moderation")
    assert [c.args[1][-2:] for c in client.send_message.call_args_list] == ["1.", "1.", "0.", "0.", "0.", "1."]


@pytest.mark.parametrize("user,role", [(1, "member"), (2, "administrator"), (3, "creator"), (3, "administrator")])
def test_no_privilege_bypass(group, user, role):
    client, db, roles = group
    roles[user] = {"status": role}
    for action in ["/warn", "/delete"]:
        dispatch_update(client, db, group_command(action), mode="moderation")
    assert db.warning_count(-100, 3, "/warnings", 11) == 0
    assert "deleteMessage" not in [c.args[0] for c in client.call.call_args_list]


def test_deletion_uses_only_the_replied_message_and_current_chat(group):
    client, db, _ = group
    dispatch_update(client, db, group_command("/delete@My_Bot"), mode="moderation")
    assert client.call.call_args_list[-1] == call("deleteMessage", {"chat_id": -100, "message_id": 5})
    for update in [group_command("/delete@Other_Bot"), group_command("/delete"), group_command("/delete")]:
        if update["message"]["text"] == "/delete":
            update["message"]["sender_chat"] = {"id": -100}
        dispatch_update(client, db, update, mode="moderation")
    assert [c.args[0] for c in client.call.call_args_list].count("deleteMessage") == 1


def test_permissions_failure_and_private_chats_have_no_effect(group):
    client, db, _ = group
    private = group_command("/warn")
    private["message"]["chat"]["type"] = "private"
    dispatch_update(client, db, private, mode="moderation")
    client.call.side_effect = [{"id": 1}, TelegramApiError("unavailable")]
    dispatch_update(client, db, group_command("/warn"), mode="moderation")
    assert db.warning_count(-100, 3, "/warnings", 11) == 0

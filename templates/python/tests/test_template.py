import sqlite3
from pathlib import Path
from unittest.mock import Mock
import requests

from telegram_bot.api import TelegramApiError
from telegram_bot.api import BotClient
from telegram_bot.config import Settings
from telegram_bot.db import Database
from telegram_bot.handlers import dispatch_update
from telegram_bot.rich_messages import validate_input_rich_message


def test_start_handler_sends_welcome(tmp_path: Path) -> None:
    client = Mock()
    database = Database(str(tmp_path / "bot.sqlite3"))
    database.initialize()
    dispatch_update(client, database, {"update_id": 1, "message": {"chat": {"id": 42}, "from": {"id": 7}, "text": "/start"}})
    client.send_message.assert_called_once()
    assert "Welcome" in client.send_message.call_args.args[1]


def test_database_migrations_are_versioned_and_idempotent(tmp_path: Path) -> None:
    database_path = tmp_path / "data" / "bot.sqlite3"
    database = Database(str(database_path))
    database.initialize()
    database.initialize()

    with sqlite3.connect(database_path) as connection:
        assert connection.execute("SELECT version FROM schema_migrations").fetchall() == [(1,)]
        assert connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'users'"
        ).fetchone() == ("users",)


def test_database_migration_adopts_existing_users_table(tmp_path: Path) -> None:
    database_path = tmp_path / "legacy.sqlite3"
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            "CREATE TABLE users (user_id INTEGER PRIMARY KEY, first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
    Database(str(database_path)).initialize()
    with sqlite3.connect(database_path) as connection:
        assert connection.execute("SELECT version FROM schema_migrations").fetchall() == [(1,)]


def test_text_is_html_escaped(tmp_path: Path) -> None:
    client = Mock()
    database = Database(str(tmp_path / "bot.sqlite3"))
    database.initialize()
    dispatch_update(client, database, {"update_id": 1, "message": {"chat": {"id": 42}, "from": {"id": 7}, "text": "<script>"}})
    assert "&lt;script&gt;" in client.send_message.call_args.args[1]


def test_callback_is_acknowledged(tmp_path: Path) -> None:
    client = Mock()
    database = Database(str(tmp_path / "bot.sqlite3"))
    database.initialize()
    dispatch_update(client, database, {"update_id": 1, "callback_query": {"id": "abc", "data": "hello", "message": {"chat": {"id": 42}}}})
    client.answer_callback_query.assert_called_once_with("abc", "Received")
    client.send_ephemeral_callback.assert_called_once_with("abc", "You pressed the inline button.")


def test_menu_handler_uses_reply_keyboard(tmp_path: Path) -> None:
    client = Mock()
    database = Database(str(tmp_path / "bot.sqlite3"))
    database.initialize()
    dispatch_update(client, database, {"update_id": 1, "message": {"chat": {"id": 42}, "text": "/menu"}})
    client.send_reply_keyboard.assert_called_once_with(42, "Choose an option.", [["Catalog", "Help"], ["Hide keyboard"]])


def test_rich_handler_uses_bounded_rich_button_payload(tmp_path: Path) -> None:
    client = Mock()
    database = Database(str(tmp_path / "bot.sqlite3"))
    database.initialize()
    dispatch_update(client, database, {"update_id": 1, "message": {"chat": {"id": 42}, "text": "/rich"}})
    call = client.send_hybrid_message.call_args
    assert call.kwargs["rich_supported"] is True
    buttons = call.args[1]["blocks"][2]["buttons"]
    assert [button["style"] for button in buttons] == ["primary", "success", "danger", "link"]
    assert all("callback_data" in button for button in buttons)


def test_api_error_keeps_retry_after() -> None:
    error = TelegramApiError("slow down", 429, 3)
    assert error.retry_after == 3


def test_request_errors_do_not_leak_bot_token() -> None:
    session = Mock()
    session.post.side_effect = requests.Timeout("request to /bot123456:secret-token/sendMessage timed out")
    client = BotClient("123456:secret-token", retry_attempts=1, session=session)
    try:
        client.call("sendMessage", {"chat_id": 42, "text": "hello"})
    except TelegramApiError as error:
        assert "secret-token" not in str(error)
        assert "Timeout" in str(error)
    else:
        raise AssertionError("request error should be raised")


def test_unknown_callback_is_rejected(tmp_path: Path) -> None:
    client = Mock()
    database = Database(str(tmp_path / "bot.sqlite3"))
    database.initialize()
    dispatch_update(client, database, {"update_id": 1, "callback_query": {"id": "abc", "data": "admin:delete", "message": {"chat": {"id": 42}}}})
    client.answer_callback_query.assert_called_once_with("abc", "This button is no longer available.")
    client.send_message.assert_not_called()


def test_settings_require_a_non_placeholder_token(monkeypatch) -> None:
    monkeypatch.setenv("BOT_TOKEN", "replace-with-botfather-token")
    try:
        Settings.from_env()
    except RuntimeError as error:
        assert "BOT_TOKEN is required" in str(error)
    else:
        raise AssertionError("placeholder token must not be accepted")


def test_reply_keyboard_builds_valid_reply_markup() -> None:
    session = Mock()
    response = Mock()
    response.json.return_value = {"ok": True, "result": {"message_id": 1}}
    session.post.return_value = response
    client = BotClient("token", retry_attempts=1, session=session)
    client.send_reply_keyboard(42, "Choose", [["Catalog", "Help"]], one_time=True)
    payload = session.post.call_args.kwargs["json"]
    assert payload["reply_markup"] == {
        "keyboard": [[{"text": "Catalog"}, {"text": "Help"}]],
        "resize_keyboard": True,
        "one_time_keyboard": True,
    }


def test_rich_message_uses_raw_bot_api_parameter() -> None:
    session = Mock()
    response = Mock()
    response.json.return_value = {"ok": True, "result": {"message_id": 1}}
    session.post.return_value = response
    client = BotClient("token", retry_attempts=1, session=session)
    rich_message = {"blocks": [{"type": "paragraph", "text": "Welcome"}]}
    client.send_rich_message(42, rich_message)
    assert session.post.call_args.args[0].endswith("/sendRichMessage")
    assert session.post.call_args.kwargs["json"] == {"chat_id": 42, "rich_message": rich_message}


def test_ephemeral_callback_message_uses_callback_query_parameter() -> None:
    session = Mock()
    response = Mock()
    response.json.return_value = {"ok": True, "result": {"message_id": 1}}
    session.post.return_value = response
    client = BotClient("token", retry_attempts=1, session=session)
    client.send_ephemeral_callback("callback-1", "Saved privately")
    assert session.post.call_args.args[0].endswith("/sendMessage")
    assert session.post.call_args.kwargs["json"] == {
        "text": "Saved privately",
        "ephemeral_message_parameters": {"callback_query_id": "callback-1"},
    }


def test_hybrid_message_uses_classic_fallback_when_rich_is_unavailable() -> None:
    session = Mock()
    response = Mock()
    response.json.return_value = {"ok": True, "result": {"message_id": 1}}
    session.post.return_value = response
    client = BotClient("token", retry_attempts=1, session=session)
    rich_message = {"blocks": [{"type": "paragraph", "text": "Rich"}]}
    client.send_hybrid_message(42, rich_message, "<b>Classic</b>", rich_supported=False)
    assert session.post.call_args.args[0].endswith("/sendMessage")
    assert session.post.call_args.kwargs["json"]["text"] == "<b>Classic</b>"


def test_rich_message_validator_checks_structure_buttons_and_limits() -> None:
    validate_input_rich_message({"blocks": [
        {"type": "heading", "size": 2, "text": "Shop"},
        {"type": "buttons", "buttons": [
            {"text": "Buy", "style": "success", "callback_data": "buy:1"},
            {"text": "Cancel", "style": "danger", "callback_data": "cancel"},
        ]},
    ]})
    invalid = [
        {"html": "one", "markdown": "two"},
        {"blocks": [{"type": "buttons", "buttons": [{"text": "Open", "style": "link", "url": "https://example.com"}]}]},
        {"html": "x" * 32_769},
        {"blocks": [{"type": "table", "cells": [["x"] * 21]}]},
        {"media": ["file"] * 51, "html": "photo"},
        {"blocks": [{"type": "paragraph", "text": "x"}] * 501},
    ]
    nested = {"type": "paragraph", "text": "x"}
    for _ in range(16):
        nested = {"type": "details", "summary": "More", "blocks": [nested]}
    invalid.append({"blocks": [nested]})
    for message in invalid:
        try:
            validate_input_rich_message(message)
        except ValueError:
            continue
        raise AssertionError(f"invalid rich message was accepted: {message!r}")

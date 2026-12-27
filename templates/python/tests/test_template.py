from pathlib import Path
from unittest.mock import Mock
import requests

from telegram_bot.api import TelegramApiError
from telegram_bot.api import BotClient
from telegram_bot.config import Settings
from telegram_bot.db import Database
from telegram_bot.handlers import dispatch_update


def test_start_handler_sends_welcome(tmp_path: Path) -> None:
    client = Mock()
    database = Database(str(tmp_path / "bot.sqlite3"))
    database.initialize()
    dispatch_update(client, database, {"update_id": 1, "message": {"chat": {"id": 42}, "from": {"id": 7}, "text": "/start"}})
    client.send_message.assert_called_once()
    assert "Welcome" in client.send_message.call_args.args[1]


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

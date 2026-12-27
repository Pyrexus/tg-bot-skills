from __future__ import annotations

import asyncio
import sqlite3
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest
from telethon.errors import FloodWaitError

from telegram_client.client import SafeClient
from telegram_client.config import Settings
from telegram_client.db import Database


def settings(tmp_path: Path, threshold: int = 20) -> Settings:
    return Settings(123, "hash", "+10000000000", str(tmp_path / "client"), str(tmp_path / "client.sqlite3"), threshold)


def test_cold_start_creates_private_directory_before_constructor(tmp_path, monkeypatch):
    directory = tmp_path / "new" / "data"

    def constructor(path, *args, **kwargs):
        assert Path(path).parent.is_dir()
        return Mock()

    monkeypatch.setattr("telegram_client.client.TelegramClient", constructor)
    SafeClient(settings(directory), Database(str(directory / "client.sqlite3")))
    assert directory.is_dir()


def test_database_message_dedup_is_idempotent(tmp_path: Path) -> None:
    database = Database(str(tmp_path / "client.sqlite3"))
    database.initialize()
    assert database.remember_message(10, 42) is True
    assert database.remember_message(10, 42) is False
    with sqlite3.connect(database.path) as connection:
        assert connection.execute("SELECT COUNT(*) FROM processed_messages").fetchone() == (1,)


def test_handler_ignores_incoming_and_non_private_messages(tmp_path: Path) -> None:
    client = Mock()
    safe = SafeClient(settings(tmp_path), Database(str(tmp_path / "client.sqlite3")), client)
    handled = AsyncMock()
    safe.me_id = 42
    safe.on_private_self_message(handled)
    guarded = client.add_event_handler.call_args.args[0]
    for event in [
        Mock(is_private=True, out=False),
        Mock(is_private=False, out=True),
        Mock(is_private=True, out=True, chat_id=99),
    ]:
        asyncio.run(guarded(event))
    handled.assert_not_awaited()
    assert client.add_event_handler.call_args.args[1].chats == "me"


def test_saved_message_retries_short_flood_wait(tmp_path: Path) -> None:
    client = Mock()
    client.send_message = AsyncMock(side_effect=[FloodWaitError(request=Mock(), capture=3), True])
    safe = SafeClient(settings(tmp_path, 5), Database(str(tmp_path / "client.sqlite3")), client)
    asyncio.run(safe.send_saved_message("hello"))
    assert client.send_message.await_count == 2


def test_saved_message_rejects_long_flood_wait(tmp_path: Path) -> None:
    client = Mock()
    client.send_message = AsyncMock(side_effect=FloodWaitError(request=Mock(), capture=30))
    safe = SafeClient(settings(tmp_path, 5), Database(str(tmp_path / "client.sqlite3")), client)
    with pytest.raises(RuntimeError, match="30s wait"):
        asyncio.run(safe.send_saved_message("hello"))
    assert client.send_message.await_count == 1


def test_saved_message_bounds_text(tmp_path: Path) -> None:
    client = Mock()
    safe = SafeClient(settings(tmp_path), Database(str(tmp_path / "client.sqlite3")), client)
    client.send_message = AsyncMock()
    with pytest.raises(ValueError):
        asyncio.run(safe.send_saved_message("x" * 4097))
    client.send_message.assert_not_awaited()


def test_saved_message_rejects_command_content(tmp_path: Path) -> None:
    client = Mock()
    safe = SafeClient(settings(tmp_path), Database(str(tmp_path / "client.sqlite3")), client)
    client.send_message = AsyncMock()
    with pytest.raises(ValueError, match="command"):
        asyncio.run(safe.send_saved_message("/save recurse"))
    client.send_message.assert_not_awaited()


def test_database_rejects_future_schema(tmp_path: Path) -> None:
    path = tmp_path / "client.sqlite3"
    database = Database(str(path))
    database.initialize()
    with sqlite3.connect(path) as connection:
        connection.execute("INSERT INTO schema_migrations(version) VALUES (2)")
    with pytest.raises(RuntimeError, match="newer"):
        database.initialize()

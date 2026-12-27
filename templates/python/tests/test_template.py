import sqlite3
from pathlib import Path
from unittest.mock import Mock
from unittest.mock import patch
import requests
import pytest

from telegram_bot.api import TelegramApiError
from telegram_bot.api import BotClient
from telegram_bot.config import Settings
from telegram_bot.db import Database
from telegram_bot.handlers import dispatch_update
from telegram_bot.marketplace import dispatch_marketplace_update
from telegram_bot.rich_messages import validate_input_rich_message
from telegram_bot.main import validate_bot_token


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
        assert connection.execute("SELECT version FROM schema_migrations ORDER BY version").fetchall() == [(1,), (2,), (3,), (4,), (5,), (6,), (7,)]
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
        assert connection.execute("SELECT version FROM schema_migrations").fetchall() == [(1,), (2,), (3,), (4,), (5,), (6,), (7,)]


def test_stars_payment_migration_is_versioned_and_idempotent(tmp_path: Path) -> None:
    database_path = tmp_path / "payments.sqlite3"
    database = Database(str(database_path))
    database.initialize()
    database.initialize()
    with sqlite3.connect(database_path) as connection:
        assert connection.execute("SELECT version FROM schema_migrations ORDER BY version").fetchall() == [(1,), (2,), (3,), (4,), (5,), (6,), (7,)]
        assert connection.execute("PRAGMA table_info(star_payments)").fetchall()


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


def test_startup_token_validation_accepts_get_me_bot_identity() -> None:
    client = Mock()
    client.call.return_value = {"id": 42, "is_bot": True, "username": "sample_bot"}
    assert validate_bot_token(client)["username"] == "sample_bot"
    client.call.assert_called_once_with("getMe")


@pytest.mark.parametrize("error", [TelegramApiError("Unauthorized", 401), TelegramApiError("offline")])
def test_startup_token_validation_reports_errors_without_request_url(error) -> None:
    client = Mock()
    client.call.side_effect = error
    with pytest.raises(SystemExit) as caught:
        validate_bot_token(client)
    assert "BOT_TOKEN" in str(caught.value)
    assert "secret-token" not in str(caught.value)


def test_startup_token_validation_rejects_non_bot_identity() -> None:
    client = Mock()
    client.call.return_value = {"id": 42, "is_bot": False}
    with pytest.raises(SystemExit, match="unexpected bot identity"):
        validate_bot_token(client)


def make_marketplace(tmp_path: Path) -> Database:
    database = Database(str(tmp_path / "marketplace.sqlite3"))
    database.initialize()
    return database


def private_message(user_id: int, text: str) -> dict:
    return {"message": {"from": {"id": user_id}, "chat": {"id": user_id, "type": "private"}, "text": text}}


def test_marketplace_mode_keeps_demo_commands_out(tmp_path: Path) -> None:
    client, database = Mock(), make_marketplace(tmp_path)
    dispatch_update(client, database, private_message(7, "/buy"), mode="marketplace", owner_id=99)
    dispatch_update(client, database, private_message(7, "/stream"), mode="marketplace", owner_id=99)
    dispatch_update(client, database, private_message(7, "/rich"), mode="marketplace", owner_id=99)
    client.send_stars_invoice.assert_not_called()
    client.stream_text.assert_not_called()
    client.send_hybrid_message.assert_not_called()
    assert all("Catalog" in call.args[1] or "fruits" in call.args[1].lower() for call in client.send_message.call_args_list)


def test_marketplace_order_flow_is_persistent_idempotent_and_cash_only(tmp_path: Path) -> None:
    client, database = Mock(), make_marketplace(tmp_path)
    dispatch_marketplace_update(client, database, private_message(7, "/fruits"), owner_id=99)
    assert "cash" in client.send_message.call_args.args[1].lower()
    assert "Apples" in str(client.send_message.call_args)

    item_client = Mock()
    dispatch_marketplace_update(item_client, database, {"callback_query": {
        "id": "item-1", "from": {"id": 7}, "data": "market:item:1",
        "message": {"chat": {"id": 7, "type": "private"}},
    }}, owner_id=99)
    item_client.answer_callback_query.assert_called_once()
    assert "Order for pickup" in str(item_client.send_message.call_args)

    first = database.create_order(7, 7, 1, "callback:order-1")
    second = database.create_order(7, 7, 1, "callback:order-1")
    assert first == second
    order = database.get_order(first)
    assert order["status"] == "pending"
    assert database.set_order_status(first, "confirmed", actor_user_id=7, owner_id=99)
    assert database.get_order(first)["status"] == "confirmed"
    assert database.set_order_status(first, "fulfilled", actor_user_id=99, owner_id=99)
    assert database.get_order(first)["status"] == "fulfilled"


def test_marketplace_rejects_foreign_cancel_and_non_owner_fulfillment(tmp_path: Path) -> None:
    database = make_marketplace(tmp_path)
    order_id = database.create_order(7, 7, 1, "callback:order-2")
    assert not database.set_order_status(order_id, "cancelled", actor_user_id=8, owner_id=99)
    assert not database.set_order_status(order_id, "fulfilled", actor_user_id=7, owner_id=99)
    assert database.get_order(order_id)["status"] == "pending"


def test_marketplace_order_cancel_is_idempotent_and_terminal(tmp_path: Path) -> None:
    database = make_marketplace(tmp_path)
    order_id = database.create_order(7, 7, 2, "callback:order-3", quantity=2)
    assert database.set_order_status(order_id, "cancelled", actor_user_id=7, owner_id=99)
    assert not database.set_order_status(order_id, "cancelled", actor_user_id=7, owner_id=99)
    assert not database.set_order_status(order_id, "confirmed", actor_user_id=7, owner_id=99)
    assert database.get_order(order_id)["status"] == "cancelled"


def test_marketplace_owner_only_lists_and_fulfills(tmp_path: Path) -> None:
    database = make_marketplace(tmp_path)
    order_id = database.create_order(7, 7, 1, "callback:order-4")
    client = Mock()
    dispatch_marketplace_update(client, database, private_message(7, "/orders"), owner_id=99)
    client.send_message.assert_called_once_with(7, "Owner access is required.")
    owner_client = Mock()
    dispatch_marketplace_update(owner_client, database, private_message(99, "/orders"), owner_id=99)
    owner_client.send_message.assert_called_once_with(99, "No confirmed orders.")
    assert database.set_order_status(order_id, "confirmed", actor_user_id=7)
    assert not database.set_order_status(order_id, "fulfilled")
    dispatch_marketplace_update(owner_client, database, private_message(99, "/orders"), owner_id=99)
    assert f"Fulfill" in str(owner_client.send_message.call_args)
    callback = {"callback_query": {
        "id": "cb", "from": {"id": 99}, "data": f"market:fulfill:{order_id}",
        "message": {"chat": {"id": 99, "type": "private"}},
    }}
    for _ in range(2):
        dispatch_marketplace_update(owner_client, database, callback, owner_id=99)
    assert database.get_order(order_id)["status"] == "fulfilled"
    assert [call.args[0] for call in owner_client.send_message.call_args_list] == [99, 99, 7]


@pytest.mark.parametrize("data", ["market:confirm:-1", "market:order:1:2", "market:item:1x", "market:fulfill:" + "1" * 50])
def test_malformed_marketplace_actions_fail_closed(tmp_path: Path, data: str) -> None:
    client, database = Mock(), make_marketplace(tmp_path)
    dispatch_marketplace_update(client, database, {"callback_query": {
        "id": "cb", "from": {"id": 7}, "data": data, "message": {"chat": {"id": 7, "type": "private"}},
    }}, owner_id=99)
    client.answer_callback_query.assert_called_once_with("cb", "Unknown marketplace action")
    assert not database.list_orders()


def test_marketplace_ignores_group_orders(tmp_path: Path) -> None:
    client, database = Mock(), make_marketplace(tmp_path)
    dispatch_marketplace_update(client, database, {"message": {
        "from": {"id": 7}, "chat": {"id": -7, "type": "group"}, "text": "/fruits",
    }}, owner_id=99)
    client.send_message.assert_not_called()
    assert database.list_orders() == []


def test_marketplace_ignores_group_callbacks(tmp_path: Path) -> None:
    client, database = Mock(), make_marketplace(tmp_path)
    dispatch_marketplace_update(client, database, {"callback_query": {
        "id": "group-order", "from": {"id": 7}, "data": "market:order:1",
        "message": {"chat": {"id": -7, "type": "group"}},
    }}, owner_id=99)
    client.answer_callback_query.assert_called_once_with("group-order", "Use the marketplace in a private chat")
    client.send_message.assert_not_called()
    assert database.list_orders() == []


def test_marketplace_settings_require_owner_and_validate_mode(monkeypatch) -> None:
    monkeypatch.setenv("BOT_TOKEN", "token")
    monkeypatch.setenv("BOT_MODE", "marketplace")
    monkeypatch.delenv("OWNER_ID", raising=False)
    with pytest.raises(RuntimeError, match="OWNER_ID is required"):
        Settings.from_env()
    monkeypatch.setenv("BOT_MODE", "unknown")
    with pytest.raises(RuntimeError, match="BOT_MODE must be"):
        Settings.from_env()
    monkeypatch.setenv("BOT_MODE", "marketplace")
    monkeypatch.setenv("OWNER_ID", "not-a-number")
    with pytest.raises(RuntimeError, match="OWNER_ID must be a numeric"):
        Settings.from_env()


def test_pre_checkout_accepts_only_expected_stars_invoice(tmp_path: Path) -> None:
    client = Mock()
    database = Database(str(tmp_path / "bot.sqlite3"))
    database.initialize()
    dispatch_update(client, database, {"pre_checkout_query": {
        "id": "checkout-1", "invoice_payload": "demo-digital-item-v1", "currency": "XTR", "total_amount": 100,
    }}, demo_stars=True)
    client.answer_pre_checkout_query.assert_called_once_with("checkout-1", True, None)


def test_pre_checkout_rejects_tampered_amount(tmp_path: Path) -> None:
    client = Mock()
    database = Database(str(tmp_path / "bot.sqlite3"))
    database.initialize()
    dispatch_update(client, database, {"pre_checkout_query": {
        "id": "checkout-2", "invoice_payload": "demo-digital-item-v1", "currency": "XTR", "total_amount": 1,
    }}, demo_stars=True)
    client.answer_pre_checkout_query.assert_called_once_with("checkout-2", False, "This invoice is no longer valid.")


def test_invoice_and_checkout_require_explicit_opt_in():
    client, database = Mock(), Mock()
    dispatch_update(client, database, private_message(7, "/buy"))
    client.send_stars_invoice.assert_not_called()
    dispatch_update(client, database, {"pre_checkout_query": {
        "id": "x", "invoice_payload": "demo-digital-item-v1", "currency": "XTR", "total_amount": 100,
    }})
    assert client.answer_pre_checkout_query.call_args.args[1] is False
    dispatch_update(client, database, private_message(7, "/buy"), demo_stars=True)
    client.send_stars_invoice.assert_called_once()


def test_stars_success_is_persisted_once(tmp_path: Path) -> None:
    client = Mock()
    database = Database(str(tmp_path / "bot.sqlite3"))
    database.initialize()
    update = {"message": {"from": {"id": 7}, "successful_payment": {
        "telegram_payment_charge_id": "charge-1", "invoice_payload": "demo-digital-item-v1",
        "total_amount": 100, "currency": "XTR",
    }}}
    dispatch_update(client, database, update)
    dispatch_update(client, database, update)
    with sqlite3.connect(database.path) as connection:
        assert connection.execute("SELECT COUNT(*) FROM star_payments").fetchone() == (1,)
    client.send_message.assert_called_once()


@pytest.mark.parametrize("change", [
    {"invoice_payload": "different-item"},
    {"currency": "USD"},
    {"total_amount": 1},
    {"total_amount": 100.0},
    {"telegram_payment_charge_id": " "},
])
def test_invalid_receipts_are_never_persisted(change: dict) -> None:
    client, database = Mock(), Mock()
    receipt = {
        "telegram_payment_charge_id": "charge-1", "invoice_payload": "demo-digital-item-v1",
        "total_amount": 100, "currency": "XTR", **change,
    }
    dispatch_update(client, database, {"message": {"from": {"id": 7}, "successful_payment": receipt}})
    database.record_star_payment.assert_not_called()
    client.send_message.assert_not_called()


def test_stars_invoice_uses_xtr_without_provider_token() -> None:
    session = Mock()
    response = Mock()
    response.json.return_value = {"ok": True, "result": {"message_id": 1}}
    session.post.return_value = response
    client = BotClient("token", retry_attempts=1, session=session)
    client.send_stars_invoice(42, "demo-digital-item-v1", "Demo", "Digital", 100)
    assert session.post.call_args.args[0].endswith("/sendInvoice")
    assert session.post.call_args.kwargs["json"]["currency"] == "XTR"
    assert session.post.call_args.kwargs["json"]["provider_token"] == ""


@pytest.mark.parametrize("chat_type", ["group", "supergroup", "channel", None])
def test_stream_sends_only_final_message_outside_private_chat(chat_type: str | None) -> None:
    client = Mock()
    dispatch_update(client, Mock(), {"message": {"chat": {"id": -42, "type": chat_type}, "text": "/stream"}})
    client.stream_text.assert_not_called()
    client.send_message.assert_called_once()
    assert client.send_message.call_args.args[0] == -42


def test_stream_uses_message_id_for_private_drafts() -> None:
    client = Mock()
    dispatch_update(client, Mock(), {"message": {
        "message_id": 88, "chat": {"id": 42, "type": "private"}, "text": "/stream",
    }})
    client.stream_text.assert_called_once()
    assert client.stream_text.call_args.args[:2] == (42, 88)


def test_stream_sends_bounded_drafts_then_persists_final_message() -> None:
    session = Mock()
    response = Mock()
    response.json.return_value = {"ok": True, "result": True}
    session.post.return_value = response
    client = BotClient("token", retry_attempts=1, session=session)
    text = "x" * 1700
    with patch("telegram_bot.api.time.sleep") as sleep:
        client.stream_text(42, 99, text)

    calls = session.post.call_args_list
    assert [call.args[0].rsplit("/", 1)[-1] for call in calls] == [
        "sendMessageDraft", "sendMessageDraft", "sendMessageDraft", "sendMessage",
    ]
    assert [len(call.kwargs["json"]["text"]) for call in calls[:3]] == [800, 1600, 1700]
    assert calls[-1].kwargs["json"]["text"] == text
    assert sleep.call_count == 2


def test_stream_rejects_oversize_output_without_sending() -> None:
    session = Mock()
    client = BotClient("token", retry_attempts=1, session=session)
    try:
        client.stream_text(42, 99, "x" * 3201)
    except ValueError as error:
        assert "3200 characters" in str(error)
    else:
        raise AssertionError("oversize output must be rejected")
    session.post.assert_not_called()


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

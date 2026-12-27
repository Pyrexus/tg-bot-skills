from unittest.mock import Mock

import pytest
import requests

from telegram_bot.api import BotClient, TelegramApiError
from telegram_bot.handlers import dispatch_update
from telegram_bot.pdf_tool import invoice_items, money, render_pdf


def test_pdf_uses_integer_cents_and_multipart_upload():
    items = "Apples | 2 | 2.50\nOranges | 1 | 3.25"
    assert money(sum(q * price for _, q, price in invoice_items(items))) == "$8.25"
    session = Mock()
    session.post.return_value.json.return_value = {"ok": True, "result": {}}
    client = BotClient("placeholder", session=session)
    update = {"message": {"text": "/invoice\n" + items, "chat": {"type": "private", "id": 7}, "from": {"id": 7}}}
    dispatch_update(client, Mock(), update, mode="pdf")
    assert session.post.call_args.args[0].endswith("/sendDocument")
    assert session.post.call_args.kwargs["data"] == {"chat_id": 7}
    name, pdf, content_type = session.post.call_args.kwargs["files"]["document"]
    assert name == "invoice-preview.pdf" and content_type == "application/pdf"
    assert pdf.startswith(b"%PDF-") and pdf.rstrip().endswith(b"%%EOF")


@pytest.mark.parametrize("payload", ["X|1|0.00", "X|0|1", "X|3|5.001", "A|-1|2", "X|1|nan", "A|1|3\n" * 25])
def test_bad_line_items_fail(payload):
    with pytest.raises(ValueError):
        render_pdf(payload, True)


def test_notes_are_bounded_and_private():
    assert render_pdf("text\n" * 41, False).count(b"/Type /Page\n") == 2
    with pytest.raises(ValueError):
        render_pdf("x" * 3501, False)
    client = Mock()
    dispatch_update(client, Mock(), {"message": {"chat": {"type": "group", "id": -7},
                    "from": {"id": 7}, "text": "/pdf test"}}, mode="pdf")
    client.send_pdf.assert_not_called()


def test_ambiguous_upload_failure_is_not_retried():
    session = Mock()
    session.post.side_effect = requests.Timeout("timeout")
    with pytest.raises(TelegramApiError):
        BotClient("placeholder", session=session).send_pdf(7, b"bytes", invoice=False)
    session.post.assert_called_once()

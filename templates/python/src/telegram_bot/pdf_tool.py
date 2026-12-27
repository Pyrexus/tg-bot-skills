"""Bounded private notes and itemized invoice previews rendered in memory."""

import re
from io import BytesIO
from textwrap import wrap

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas

from .api import BotClient

HELP = ("Use /pdf followed by up to 3500 characters, or /invoice followed by one item per line. "
        "Example\n<code>/invoice\nApples | 2 | 2.50\nOranges | 1 | 3.25</code>\n"
        "The invoice is a USD preview. It does not charge anyone.")


def money(cents: int) -> str:
    return "$" + f"{cents // 100:,}.{cents % 100:02d}"


def invoice_items(body: str) -> list[tuple[str, int, int]]:
    lines = body.splitlines()
    if not 1 <= len(lines) <= 24:
        raise ValueError("Use 1 to 24 invoice items.")
    items = []
    for line in lines:
        fields = [field.strip() for field in line.split("|")]
        if (len(fields) != 3 or not 1 <= len(fields[0]) <= 32 or not re.fullmatch(r"[1-9][0-9]{0,2}", fields[1])
                or not re.fullmatch(r"[0-9]{1,5}(?:\.[0-9]{1,2})?", fields[2])):
            raise ValueError("Use one line per item, for example Apples | 2 | 2.50")
        whole, _, fraction = fields[2].partition(".")
        cents = int(whole) * 100 + int(fraction.ljust(2, "0"))
        if cents == 0:
            raise ValueError("Unit prices must be positive.")
        items.append((fields[0], int(fields[1]), cents))
    return items


def render_pdf(body: str, invoice: bool) -> bytes:
    if not body.strip() or len(body) > 3500:
        raise ValueError("Use 1 to 3500 characters.")
    if not re.fullmatch(r"[\x20-\x7e\n\r\t\xa0-\xff]+", body):
        raise ValueError("This font supports Western European text. Remove unsupported symbols.")
    output = BytesIO()
    page = Canvas(output, pagesize=A4, pageCompression=1)
    title = "Invoice preview" if invoice else "Notes"
    page.setTitle(title)
    page.setAuthor("Telegram PDF tool")

    def header(number: int) -> None:
        page.setFillColor(HexColor("#11675c"))
        page.rect(48, 773, 32, 5, fill=1, stroke=0)
        page.setFont("Helvetica-Bold", 24)
        page.drawString(48, 735, title)
        page.setFont("Helvetica", 10)
        page.drawRightString(545, 42, f"Page {number}")
        page.setFillColor(HexColor("#17293f"))

    if invoice:
        items = invoice_items(body)
        header(1)
        page.setFont("Helvetica-Bold", 10)
        page.drawString(48, 688, "Item")
        for x, label in [(323, "Units"), (418, "Unit price"), (545, "Amount (USD)")]:
            page.drawRightString(x, 688, label)
        total = 0
        y = 658
        for name, qty, cents in items:
            page.setFont("Courier", 10)
            page.drawString(48, y, name)
            page.drawRightString(323, y, str(qty))
            page.drawRightString(418, y, money(cents))
            page.drawRightString(545, y, money(qty * cents))
            total += qty * cents
            y -= 20
        page.setStrokeColor(HexColor("#11675c"))
        page.line(48, y, 545, y)
        page.setFont("Helvetica-Bold", 14)
        page.drawRightString(545, y - 26, "Subtotal    " + money(total))
        page.setFont("Helvetica", 10)
        page.drawString(48, 75, "Preview only. Taxes, shipping and payment processing are excluded.")
        page.showPage()
    else:
        lines = [line for paragraph in body.splitlines() for line in (wrap(paragraph, 78) or [""])]
        if len(lines) > 200:
            raise ValueError("Use at most 200 lines including wrapping.")
        for start in range(0, len(lines), 40):
            header(start // 40 + 1)
            page.setFont("Courier", 10)
            for index, line in enumerate(lines[start:start + 40]):
                page.drawString(48, 693 - index * 15, line)
            page.showPage()
    page.save()
    return output.getvalue()


def handle_pdf(client: BotClient, message: dict) -> None:
    chat = message.get("chat") or {}
    user = (message.get("from") or {}).get("id")
    if not user or chat.get("type") != "private" or chat.get("id") != user:
        return
    parts = (message.get("text") or "").split(maxsplit=1)
    if len(parts) != 2 or parts[0] not in {"/pdf", "/invoice"}:
        client.send_message(user, HELP)
        return
    invoice = parts[0] == "/invoice"
    try:
        data = render_pdf(parts[1], invoice)
    except ValueError as exc:
        client.send_message(user, str(exc))
        return
    client.send_pdf(user, data, invoice=invoice)

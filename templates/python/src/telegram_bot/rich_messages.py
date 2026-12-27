"""Small, conservative validators for Bot API rich-message payloads."""

from __future__ import annotations

from typing import Any

MAX_TEXT_BYTES = 32_768
MAX_BLOCKS = 500
MAX_DEPTH = 16
MAX_MEDIA = 50
MAX_TABLE_COLUMNS = 20
TEXT_FIELDS = {"text", "caption", "summary", "label", "expression", "formula"}
RICH_BLOCK_TYPES = {
    "paragraph", "heading", "pre", "footer", "divider", "mathematical_expression",
    "anchor", "list", "blockquote", "expandable_blockquote", "pullquote",
    "collage", "slideshow", "table", "details", "map", "buttons", "animation",
    "audio", "document", "photo", "video", "voice_note", "thinking",
}
MEDIA_BLOCK_TYPES = {"animation", "audio", "document", "photo", "video", "voice_note"}
BUTTON_STYLES = {"primary", "success", "danger", "link"}


def _visible_text_bytes(value: Any, content: bool = False) -> int:
    if isinstance(value, str):
        return len(value.encode("utf-8")) if content else 0
    if isinstance(value, list):
        return sum(_visible_text_bytes(child, content) for child in value)
    if isinstance(value, dict):
        return sum(_visible_text_bytes(child, content or key in TEXT_FIELDS) for key, child in value.items())
    return 0


def _block_metrics(blocks: list[Any]) -> tuple[int, int, int, list[list[Any]]]:
    count = 0
    deepest = 0
    media_count = 0
    tables: list[list[Any]] = []

    def visit_block(block: Any, depth: int) -> None:
        nonlocal count, deepest, media_count
        if not isinstance(block, dict):
            return
        block_type = block.get("type")
        if block_type not in RICH_BLOCK_TYPES:
            return
        count += 1
        deepest = max(deepest, depth)
        if block_type in MEDIA_BLOCK_TYPES:
            media_count += 1
        if block_type == "table":
            rows = block.get("cells", [])
            if isinstance(rows, list):
                tables.append(rows)
                count += len(rows)
                deepest = max(deepest, depth + 1 if rows else depth)
        if block_type == "list":
            items = block.get("items", [])
            if isinstance(items, list):
                count += len(items)
                deepest = max(deepest, depth + 1 if items else depth)
                for item in items:
                    if isinstance(item, dict):
                        children = item.get("blocks", [])
                        if isinstance(children, list):
                            for child in children:
                                visit_block(child, depth + 2)
        children = block.get("blocks", [])
        if isinstance(children, list):
            for child in children:
                visit_block(child, depth + 1)

    for block in blocks:
        visit_block(block, 1)
    return count, deepest, media_count, tables


def _validate_rich_buttons(blocks: list[Any]) -> list[str]:
    errors: list[str] = []

    def visit(block: Any) -> None:
        if not isinstance(block, dict):
            return
        if block.get("type") == "buttons":
            buttons = block.get("buttons")
            if not isinstance(buttons, list) or not 1 <= len(buttons) <= 8:
                errors.append("Each rich button row must contain 1 to 8 buttons")
            else:
                for button in buttons:
                    if not isinstance(button, dict) or not isinstance(button.get("text"), (str, dict, list)):
                        errors.append("Each rich button must include text")
                        continue
                    style = button.get("style", "primary")
                    if style not in BUTTON_STYLES:
                        errors.append(f"Unsupported rich button style: {style}")
                    destinations = [key for key in ("callback_data", "url", "web_app", "login_url", "switch_inline_query", "switch_inline_query_current_chat", "switch_inline_query_chosen_chat", "copy_text", "disabled") if key in button]
                    if len(destinations) != 1:
                        errors.append("Each rich button must have exactly one action")
                    if style == "link" and "callback_data" not in button:
                        errors.append("The link style is only allowed for callback buttons")
                    callback_data = button.get("callback_data")
                    if callback_data is not None and (not isinstance(callback_data, str) or not 1 <= len(callback_data.encode("utf-8")) <= 64):
                        errors.append("Callback data must contain 1 to 64 UTF-8 bytes")
        children = block.get("blocks", [])
        if isinstance(children, list):
            for child in children:
                visit(child)
        items = block.get("items", [])
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict):
                    for child in item.get("blocks", []) if isinstance(item.get("blocks", []), list) else []:
                        visit(child)

    for block in blocks:
        visit(block)
    return errors


def validate_input_rich_message(message: dict[str, Any]) -> None:
    """Raise ValueError for malformed or over-limit rich-message payloads.

    This checks common structure and documented size limits. Telegram remains
    authoritative for full schema validation and method-specific restrictions.
    """
    if not isinstance(message, dict):
        raise ValueError("Rich message must be an object")
    content_fields = [key for key in ("html", "markdown", "blocks") if key in message]
    if len(content_fields) != 1:
        raise ValueError("Rich message must contain exactly one of html, markdown, or blocks")

    field = content_fields[0]
    if field in {"html", "markdown"}:
        if not isinstance(message[field], str):
            raise ValueError(f"Rich message {field} must be a string")
        text_bytes = len(message[field].encode("utf-8"))
        blocks: list[Any] = []
    else:
        blocks = message[field]
        if not isinstance(blocks, list):
            raise ValueError("Rich message blocks must be a list")
        text_bytes = sum(_visible_text_bytes(block) for block in blocks)

    if text_bytes > MAX_TEXT_BYTES:
        raise ValueError(f"Rich message text exceeds {MAX_TEXT_BYTES} UTF-8 bytes")
    block_count, depth, media_blocks, tables = _block_metrics(blocks)
    media = message.get("media", [])
    if not isinstance(media, list):
        raise ValueError("Rich message media must be a list")
    if block_count > MAX_BLOCKS:
        raise ValueError(f"Rich message exceeds {MAX_BLOCKS} blocks")
    if depth > MAX_DEPTH:
        raise ValueError(f"Rich message exceeds {MAX_DEPTH} nesting levels")
    if media_blocks + len(media) > MAX_MEDIA:
        raise ValueError(f"Rich message exceeds {MAX_MEDIA} media attachments")
    for rows in tables:
        for row in rows:
            if isinstance(row, list) and len(row) > MAX_TABLE_COLUMNS:
                raise ValueError(f"Rich message tables cannot exceed {MAX_TABLE_COLUMNS} columns")
    button_errors = _validate_rich_buttons(blocks)
    if button_errors:
        raise ValueError(button_errors[0])

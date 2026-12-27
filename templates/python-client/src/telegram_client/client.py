from __future__ import annotations

import asyncio
import getpass
import logging
import os
from pathlib import Path
from collections.abc import Awaitable, Callable

from telethon import TelegramClient, events
from telethon.errors import FloodWaitError

from .config import Settings
from .db import Database

LOGGER = logging.getLogger(__name__)
Handler = Callable[[events.NewMessage.Event], Awaitable[None]]


class SafeClient:
    """A deliberately narrow, self-only Telethon client wrapper."""

    def __init__(self, settings: Settings, database: Database, client: TelegramClient | None = None) -> None:
        self.settings = settings
        self.database = database
        self.me_id: int | None = None
        # Telethon opens the SQLite file in its constructor, before start().
        session_path = Path(settings.session_path)
        session_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.client = client or TelegramClient(
            settings.session_path,
            settings.api_id,
            settings.api_hash,
            flood_sleep_threshold=0,
        )
        session_file = session_path if session_path.suffix == ".session" else Path(f"{session_path}.session")
        if client is None and os.name == "posix" and session_file.is_file():
            session_file.chmod(0o600)

    async def start(self) -> None:
        self.database.initialize()
        await self.client.start(
            phone=lambda: self.settings.phone,
            code_callback=lambda: asyncio.to_thread(input, "Telegram login code: "),
            password=lambda: asyncio.to_thread(getpass.getpass, "Telegram 2FA password: "),
        )
        me = await self.client.get_me()
        self.me_id = int(me.id)

    async def stop(self) -> None:
        await self.client.disconnect()

    def on_private_self_message(self, handler: Handler) -> None:
        async def guarded(event: events.NewMessage.Event) -> None:
            if not event.is_private or not event.out or self.me_id is None or event.chat_id != self.me_id:
                return
            message_id = event.message.id
            peer_id = int(event.chat_id or 0)
            if not self.database.remember_message(message_id, peer_id):
                return
            await handler(event)

        self.client.add_event_handler(guarded, events.NewMessage(chats="me", incoming=False, outgoing=True))

    async def send_saved_message(self, text: str) -> None:
        if not text or len(text) > 4096:
            raise ValueError("Saved Messages text must contain 1 to 4096 characters")
        if text.lstrip().startswith("/"):
            raise ValueError("Saved Messages content cannot start with a command")
        try:
            await self.client.send_message("me", text)
        except FloodWaitError as error:
            if error.seconds <= self.settings.flood_sleep_threshold:
                await asyncio.sleep(error.seconds)
                await self.client.send_message("me", text)
            else:
                raise RuntimeError(f"Telegram requested a {error.seconds}s wait") from error


async def run_client(settings: Settings) -> None:
    database = Database(settings.database_path)
    safe = SafeClient(settings, database)
    try:
        await safe.start()

        async def handler(event: events.NewMessage.Event) -> None:
            text = event.raw_text.strip()
            if text == "/self":
                await event.respond("This client only handles your own private outgoing messages.")
            elif text.startswith("/save "):
                await safe.send_saved_message(text[6:].strip())
                await event.respond("Saved to Saved Messages.")
            elif text == "/help":
                await event.respond("Use /self or /save <text>. No bulk messaging is implemented.")

        safe.on_private_self_message(handler)
        LOGGER.info("Client is running. Session file must remain private.")
        await safe.client.run_until_disconnected()
    finally:
        await safe.stop()


def run() -> None:
    import asyncio
    from dotenv import load_dotenv

    load_dotenv()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    asyncio.run(run_client(Settings.from_env()))

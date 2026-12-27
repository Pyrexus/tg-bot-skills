"""Single-owner, single-turn local model streaming with interruptible HTTP reads."""

from __future__ import annotations

import asyncio
import json
import logging
import signal
import time
from typing import Any

import httpx

from .api import BotClient, TelegramApiError
from .config import Settings

LOG = logging.getLogger(__name__)
MAX_TEXT = 3200
MAX_DRAFTS = 12


class PrivateChat:
    def __init__(self, telegram: BotClient, model: httpx.AsyncClient, settings: Settings):
        self.telegram = telegram
        self.model = model
        self.settings = settings
        self.active: asyncio.Task | None = None
        self.key: tuple[int, int | None, int] | None = None

    async def close(self) -> None:
        if self.active and not self.active.done():
            self.active.cancel()
            await asyncio.gather(self.active, return_exceptions=True)
        self.key = None

    async def handle(self, update: dict[str, Any]) -> None:
        stop = update.get("stopped_message_generation")
        if stop:
            if self.key == (stop["chat"]["id"], stop.get("message_thread_id"), stop["draft_id"]):
                await self.close()
            return
        message = update.get("message") or {}
        chat = message.get("chat") or {}
        user = self.settings.owner_id
        text = (message.get("text") or "").strip()
        if (not user or not text or chat.get("type") != "private" or chat.get("id") != user
                or (message.get("from") or {}).get("id") != user):
            return
        thread = message.get("message_thread_id")
        if text == "/stop":
            if self.key and self.key[:2] == (user, thread):
                await self.close()
            return
        draft = message.get("message_id")
        if type(draft) is not int or draft <= 0 or (self.active and not self.active.done()):
            return
        self.key = (user, thread, draft)
        self.active = asyncio.create_task(self.respond(user, thread, draft, text))

    async def respond(self, user: int, thread: int | None, draft: int, prompt: str) -> None:
        common = {"chat_id": user}
        if thread is not None:
            common["message_thread_id"] = thread

        async def send(method: str, text: str, **extra: Any) -> None:
            # The polling connection has its own BotClient and requests session.
            await asyncio.to_thread(self.telegram.call, method, {**common, "text": text, **extra})

        try:
            if prompt.startswith("/") or len(prompt) > 2000:
                await send("sendMessage", "Send one prompt up to 2000 characters. Use Stop or /stop to cancel.")
                return
            output, drafts, next_draft = "", 0, 0.0
            done = False
            payload = {"model": self.settings.ollama_model, "stream": True, "options": {"num_predict": 800},
                       "messages": [{"role": "user", "content": prompt}]}
            async with asyncio.timeout(90):
                async with self.model.stream("POST", "/api/chat", json=payload) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if not line.strip():
                            continue
                        chunk = json.loads(line)
                        if "error" in chunk:
                            raise ValueError("Model rejected prompt")
                        output += chunk.get("message", {}).get("content", "")[:MAX_TEXT - len(output)]
                        done = chunk.get("done") is True or len(output) == MAX_TEXT
                        if done:
                            break
                        if output.strip() and drafts < MAX_DRAFTS and time.monotonic() >= next_draft:
                            await send("sendMessageDraft", output, draft_id=draft, can_stop=True, keep_on_stop=False)
                            drafts += 1
                            next_draft = time.monotonic() + 1.0
            if not done or not output.strip():
                raise ValueError("Incomplete model response")
            await send("sendMessage", output)
        except TelegramApiError as exc:
            LOG.warning("Telegram delivery failed (code %s)", exc.error_code)
        except (TimeoutError, httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError) as exc:
            LOG.warning("Model response failed (%s)", type(exc).__name__)
            try:
                await send("sendMessage", "The local model did not complete a response. Try again later.")
            except TelegramApiError:
                LOG.warning("Could not deliver failure notice")
        finally:
            self.key = None


async def poll_ai(poller: BotClient, settings: Settings) -> None:
    stopping = asyncio.Event()
    signal.signal(signal.SIGTERM, lambda *_: stopping.set())
    offset = None
    async with httpx.AsyncClient(base_url=settings.ollama_url, timeout=45, trust_env=False) as model:
        chat = PrivateChat(BotClient(settings.bot_token, retry_attempts=1), model, settings)
        try:
            while not stopping.is_set():
                try:
                    updates = await asyncio.to_thread(poller.get_updates, offset, min(10, settings.poll_timeout_seconds))
                except TelegramApiError as exc:
                    if exc.error_code in {401, 404, 409}:
                        raise SystemExit("Check token and polling configuration") from None
                    await asyncio.sleep(max(1, exc.retry_after or 5))
                    continue
                for update in updates:
                    offset = update["update_id"] + 1
                    await chat.handle(update)
                await asyncio.sleep(0)
        finally:
            await chat.close()

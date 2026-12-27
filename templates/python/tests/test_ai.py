import asyncio
import json
from unittest.mock import Mock

import httpx
import pytest

from telegram_bot.ai import MAX_TEXT, PrivateChat
from telegram_bot.api import BotClient
from telegram_bot.config import Settings

SETTINGS = Settings("placeholder", bot_mode="ai", owner_id=7, ollama_model="test-local")


def message(text="Hello", user=7):
    return {"message": {"from": {"id": user}, "chat": {"type": "private", "id": user},
                        "message_id": 11, "message_thread_id": 9, "text": text}}


def test_uses_bounded_plain_text_drafts_and_persists_once():
    def provider(request):
        assert request.url.path == "/api/chat"
        body = json.loads(request.content)
        assert body["messages"] == [{"role": "user", "content": "Hello"}]
        assert body["stream"] is True
        lines = [{"message": {"content": "<hi>"}}, {"message": {"content": "x" * 5000}, "done": True}]
        return httpx.Response(200, text="\n".join(map(json.dumps, lines)))

    async def run():
        telegram = Mock()
        async with httpx.AsyncClient(base_url=SETTINGS.ollama_url, transport=httpx.MockTransport(provider)) as model:
            chat = PrivateChat(telegram, model, SETTINGS)
            await chat.handle(message(user=8))
            assert not chat.active
            await chat.handle(message())
            await chat.active
            assert chat.key is None
            first, final = telegram.call.call_args_list
            assert first.args == ("sendMessageDraft", {"chat_id": 7, "message_thread_id": 9, "text": "<hi>",
                                                       "draft_id": 11, "can_stop": True, "keep_on_stop": False})
            assert final.args[0] == "sendMessage"
            assert len(final.args[1]["text"]) == MAX_TEXT
            assert "parse_mode" not in final.args[1]
    asyncio.run(run())


def test_stop_is_scoped_and_closes_the_model_stream_without_persisting():
    async def run():
        waiting, closed = asyncio.Event(), asyncio.Event()

        class Paused(httpx.AsyncByteStream):
            async def __aiter__(self):
                yield b'{"message":{"content":"preview"}}\n'
                waiting.set()
                await asyncio.Event().wait()

            async def aclose(self):
                closed.set()

        telegram = Mock()
        transport = httpx.MockTransport(lambda _: httpx.Response(200, stream=Paused()))
        async with httpx.AsyncClient(base_url=SETTINGS.ollama_url, transport=transport) as model:
            chat = PrivateChat(telegram, model, SETTINGS)
            await chat.handle(message())
            await asyncio.wait_for(waiting.wait(), 3)
            for user, thread, draft in [(8, 9, 11), (7, 10, 11), (7, 9, 12), (7, 9, 11)]:
                assert not closed.is_set()
                await chat.handle({"stopped_message_generation": {
                    "chat": {"id": user}, "draft_id": draft, "message_thread_id": thread,
                }})
            assert closed.is_set()
            assert chat.active.cancelled()
            assert [call.args[0] for call in telegram.call.call_args_list] == ["sendMessageDraft"]
    asyncio.run(run())


def test_incomplete_provider_does_not_publish_partial_answer():
    async def run():
        telegram = Mock()
        transport = httpx.MockTransport(lambda _: httpx.Response(200, text="bad line"))
        async with httpx.AsyncClient(base_url=SETTINGS.ollama_url, transport=transport) as model:
            chat = PrivateChat(telegram, model, SETTINGS)
            await chat.handle(message())
            await chat.active
            assert "did not complete" in telegram.call.call_args.args[1]["text"]
    asyncio.run(run())


def test_ai_configuration_and_nonzero_draft_id(monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", "placeholder")
    monkeypatch.setenv("BOT_MODE", "ai")
    monkeypatch.setenv("OWNER_ID", "7")
    monkeypatch.setenv("OLLAMA_MODEL", "test-local")
    monkeypatch.setenv("OLLAMA_URL", "http://127.0.0.1:11434")
    assert Settings.from_env().ollama_model == "test-local"
    monkeypatch.setenv("OLLAMA_URL", "https://example.test")
    with pytest.raises(RuntimeError, match="OLLAMA_URL"):
        Settings.from_env()
    with pytest.raises(ValueError):
        BotClient("placeholder").send_message_draft(7, 0, "Test")

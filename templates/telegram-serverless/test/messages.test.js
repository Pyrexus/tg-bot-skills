import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import { buildCallbackReply, buildMessageReply } from "../tgcloud/lib/messages.js";

test("/start returns welcome text and a callback keyboard", () => {
  const reply = buildMessageReply({ chat: { id: 42 }, text: "/start@sample_bot" });
  assert.equal(reply.chatId, 42);
  assert.match(reply.text, /Welcome/);
  assert.equal(reply.replyMarkup.inline_keyboard[0][0].callback_data, "show_help");
});

test("/help returns plain text", () => {
  assert.equal(
    buildMessageReply({ chat: { id: 42 }, text: "/help" }).text,
    "Send a text message and I will echo it back.",
  );
});

test("ordinary user text is echoed as plain text", () => {
  assert.equal(
    buildMessageReply({ chat: { id: 42 }, text: "<b>hi</b>" }).text,
    "You said: <b>hi</b>",
  );
});

test("non-text messages and unknown commands are ignored", () => {
  assert.equal(buildMessageReply({ chat: { id: 42 }, photo: [] }), null);
  assert.equal(buildMessageReply({ chat: { id: 42 }, text: "/unknown" }), null);
});

test("oversized messages receive a bounded response", () => {
  const reply = buildMessageReply({ chat: { id: 42 }, text: "x".repeat(5000) });
  assert.ok(reply.text.length < 100);
});

test("only the expected callback is accepted", () => {
  assert.equal(buildCallbackReply({ id: "q1", data: "other" }).text, undefined);
  assert.equal(
    buildCallbackReply({ id: "q2", data: "show_help", message: { chat: { id: 7 } } }).chatId,
    7,
  );
});

test("platform runtime modules do not import third-party packages", async () => {
  const handler = await readFile(new URL("../tgcloud/handlers/message.js", import.meta.url), "utf8");
  assert.match(handler, /from "sdk"/);
  assert.match(handler, /\.\.\/lib\/messages\.js/);
  assert.doesNotMatch(handler, /from "(?:grammy|telegraf|node-telegram-bot-api|axios|node-fetch)"/);
});

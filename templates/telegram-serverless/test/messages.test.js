import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import {
  buildCallbackReply,
  buildMessageReply,
  replyKeyboardMarkup,
  shopRichMessage,
  validateRichMessage,
} from "../tgcloud/lib/messages.js";

test("/start returns welcome text and an inline callback keyboard", () => {
  const reply = buildMessageReply({ chat: { id: 42 }, text: "/start@sample_bot" });
  assert.equal(reply.chatId, 42);
  assert.match(reply.text, /Welcome/);
  assert.equal(reply.replyMarkup.inline_keyboard[0][0].callback_data, "hello");
});

test("/menu provides reply keyboard options and removes the keyboard on request", () => {
  const menu = buildMessageReply({ chat: { id: 42 }, text: "/menu" });
  assert.deepEqual(menu.replyMarkup, replyKeyboardMarkup());
  assert.deepEqual(buildMessageReply({ chat: { id: 42 }, text: "Hide keyboard" }).replyMarkup, { remove_keyboard: true });
});

test("/rich returns a validated rich-message payload with semantic buttons", () => {
  const reply = buildMessageReply({ chat: { id: 42 }, text: "/rich" });
  assert.deepEqual(validateRichMessage(reply.richMessage), []);
  const buttons = shopRichMessage().blocks[2].buttons;
  assert.deepEqual(buttons.map((button) => button.style), ["primary", "success", "danger", "link"]);
  assert.ok(buttons.every((button) => button.callback_data));
});

test("rich-message validation enforces the common structure and documented bounds", () => {
  const invalid = [
    { html: "one", markdown: "two" },
    { blocks: [{ type: "buttons", buttons: [{ text: "Open", style: "link", url: "https://example.test" }] }] },
    { html: "é".repeat(16_385) },
    { blocks: [{ type: "table", cells: [[...Array(21).keys()]] }] },
    { media: Array.from({ length: 51 }, () => "file"), html: "photo" },
    { blocks: Array.from({ length: 501 }, () => ({ type: "paragraph", text: "x" })) },
    { blocks: [{ type: "buttons", buttons: [{ text: "Bad", style: "neon", callback_data: "x" }] }] },
  ];
  for (const message of invalid) assert.ok(validateRichMessage(message).length > 0, JSON.stringify(message));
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

test("callbacks are acknowledged and only the expected actions are accepted", () => {
  assert.equal(buildCallbackReply({ id: "q1", data: "other" }).text, undefined);
  assert.match(buildCallbackReply({ id: "q1", data: "buy:1", message: { chat: { id: 7 } } }).text, /Verify the order/);
  assert.equal(
    buildCallbackReply({ id: "q2", data: "hello", message: { chat: { id: 7 } } }).text,
    "You pressed the inline button.",
  );
  const callback = buildCallbackReply({ id: "q3", data: "hello" });
  assert.equal(callback.queryId, "q3");
  assert.equal(callback.text, "You pressed the inline button.");
});

test("platform runtime modules do not import third-party packages", async () => {
  const handler = await readFile(new URL("../tgcloud/handlers/message.js", import.meta.url), "utf8");
  assert.match(handler, /from "sdk"/);
  assert.match(handler, /\.\.\/lib\/messages\.js/);
  assert.match(handler, /api\.sendRichMessage/);
  const callbackHandler = await readFile(new URL("../tgcloud/handlers/callback_query.js", import.meta.url), "utf8");
  assert.match(callbackHandler, /ephemeral_message_parameters/);
  assert.doesNotMatch(handler, /from "(?:grammy|telegraf|node-telegram-bot-api|axios|node-fetch)"/);
});

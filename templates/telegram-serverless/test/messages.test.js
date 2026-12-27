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
import { getCatalog, readConversationStep, saveConversationStep } from "../tgcloud/lib/storage.js";
import { DEMO_INVOICE_PAYLOAD, DEMO_STARS_PRICE, ENABLE_DEMO_STARS, paymentLedgerEntry, validateDemoPreCheckout } from "../tgcloud/lib/payments.js";
import { sendDemoDraftStream } from "../tgcloud/lib/streaming.js";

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

test("/state and /done commands expose the persisted conversation-state example", () => {
  assert.equal(buildMessageReply({ chat: { id: 42 }, text: "/state" }).chatId, 42);
  assert.equal(buildMessageReply({ chat: { id: 42 }, text: "/done" }).text, "Conversation state cleared.");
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

test("conversation state is scoped by chat and expires after seven days", async () => {
  const values = new Map();
  const kv = {
    async set(key, value, options) { values.set(key, value); this.options = options; },
    async get(key, options) { this.readOptions = options; return values.get(key) ?? null; },
  };
  await saveConversationStep(kv, 42, "awaiting_choice");
  assert.deepEqual(values.get("flow:42"), { step: "awaiting_choice" });
  assert.equal(kv.options.ttl, 604800);
  assert.equal(await readConversationStep(kv, 42), "awaiting_choice");
  assert.deepEqual(kv.readOptions, { consistent: true });
  assert.equal(await readConversationStep(kv, 99), "idle");
  await assert.rejects(saveConversationStep(kv, 42, "unsafe"), /Unsupported conversation step/);
});

test("catalog cache is treated as disposable and avoids repeated source reads", async () => {
  const values = new Map();
  const cache = {
    async get(key) { return values.get(key) ?? null; },
    async set(key, value, options) { values.set(key, value); this.options = options; },
  };
  let reads = 0;
  const load = async () => { reads += 1; return [{ id: "one", name: "Fruit" }]; };
  assert.deepEqual(await getCatalog(cache, load), [{ id: "one", name: "Fruit" }]);
  assert.deepEqual(await getCatalog(cache, load), [{ id: "one", name: "Fruit" }]);
  assert.equal(reads, 1);
  assert.equal(cache.options.ttl, 300);
});

test("the deployment schema and message handler use built-in SQL and KV/cache adapters", async () => {
  const handler = await readFile(new URL("../tgcloud/handlers/message.js", import.meta.url), "utf8");
  const schema = await readFile(new URL("../tgcloud/schema.js", import.meta.url), "utf8");
  const storage = await readFile(new URL("../tgcloud/lib/storage.js", import.meta.url), "utf8");
  assert.match(handler, /import \{ api, cache, db, kv \} from "sdk"/);
  assert.match(handler, /onConflictDoUpdate/);
  assert.match(handler, /result\.rows\[0\]\.seen/);
  assert.match(schema, /table\("counters"/);
  assert.match(storage, /kvStore\.set/);
  assert.match(storage, /cacheStore\.get/);
  assert.doesNotMatch(handler, /from "(?:better-sqlite3|sqlite3|pg|mongodb|redis)"/);
});

test("Stars pre-checkout validation requires the exact demo payload, currency, and amount", () => {
  const valid = {
    id: "pre-1",
    invoice_payload: DEMO_INVOICE_PAYLOAD,
    currency: "XTR",
    total_amount: DEMO_STARS_PRICE,
  };
  assert.equal(validateDemoPreCheckout(valid), true);
  assert.equal(validateDemoPreCheckout({ ...valid, invoice_payload: "other" }), false);
  assert.equal(validateDemoPreCheckout({ ...valid, currency: "USD" }), false);
  assert.equal(validateDemoPreCheckout({ ...valid, total_amount: DEMO_STARS_PRICE + 1 }), false);
});

test("successful Stars payment is recorded only after exact receipt validation", () => {
  const message = {
    from: { id: 7 },
    chat: { id: 42 },
    successful_payment: {
      telegram_payment_charge_id: "charge-1",
      invoice_payload: DEMO_INVOICE_PAYLOAD,
      currency: "XTR",
      total_amount: DEMO_STARS_PRICE,
    },
  };
  assert.deepEqual(paymentLedgerEntry(message), {
    telegramChargeId: "charge-1",
    userId: 7,
    chatId: 42,
    invoicePayload: DEMO_INVOICE_PAYLOAD,
    currency: "XTR",
    totalAmount: DEMO_STARS_PRICE,
  });
  assert.equal(paymentLedgerEntry({ ...message, successful_payment: { ...message.successful_payment, currency: "USD" } }), null);
  assert.equal(paymentLedgerEntry({ ...message, successful_payment: { ...message.successful_payment, total_amount: 1 } }), null);
});

test("payment handler files document an idempotent durable ledger and prompt checkout answer", async () => {
  assert.equal(ENABLE_DEMO_STARS, false);
  const message = await readFile(new URL("../tgcloud/handlers/message.js", import.meta.url), "utf8");
  const checkout = await readFile(new URL("../tgcloud/handlers/pre_checkout_query.js", import.meta.url), "utf8");
  const schema = await readFile(new URL("../tgcloud/schema.js", import.meta.url), "utf8");
  assert.match(message, /api\.sendInvoice/);
  assert.match(message, /onConflictDoUpdate/);
  assert.match(message, /telegramChargeId/);
  assert.match(checkout, /api\.answerPreCheckoutQuery/);
  assert.match(checkout, /validateDemoPreCheckout/);
  assert.match(schema, /text\("telegram_charge_id"\)\.primaryKey\(\)/);
});

test("draft stream has bounded updates and sends a persisted final message", async () => {
  const calls = [];
  const api = {
    async sendMessageDraft(payload) { calls.push(["draft", payload]); },
    async sendMessage(payload) { calls.push(["message", payload]); },
  };
  const result = await sendDemoDraftStream(api, 42, 101);
  assert.equal(result.drafts, 3);
  assert.equal(calls.length, 4);
  assert.deepEqual(calls.slice(0, 3).map(([kind]) => kind), ["draft", "draft", "draft"]);
  assert.equal(calls[0][1].draft_id, 101);
  assert.equal(calls[2][1].text, result.text);
  assert.deepEqual(calls[3], ["message", { chat_id: 42, text: result.text }]);
  await assert.rejects(sendDemoDraftStream(api, 42, 0), /positive safe integer/);
});

test("message handler keeps the draft streaming demo private and finite", async () => {
  const handler = await readFile(new URL("../tgcloud/handlers/message.js", import.meta.url), "utf8");
  const streaming = await readFile(new URL("../tgcloud/lib/streaming.js", import.meta.url), "utf8");
  assert.match(handler, /message\.chat\.type !== "private"/);
  assert.match(handler, /sendDemoDraftStream\(api, message\.chat\.id, message\.message_id\)/);
  assert.match(streaming, /MAX_DRAFTS = 3/);
  assert.match(streaming, /api\.sendMessage\(\{ chat_id: chatId, text: finalText \}\)/);
});

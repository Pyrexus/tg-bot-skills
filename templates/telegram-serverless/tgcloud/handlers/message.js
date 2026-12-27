import { api, cache, db, kv } from "sdk";
import { mode } from "../lib/quiz-config.js";
import { quizMessage } from "../lib/quiz.js";
import { sql } from "sdk/db";
import { buildMessageReply, validateRichMessage } from "../lib/messages.js";
import { counters, starPayments } from "../schema.js";
import { DEMO_INVOICE_PAYLOAD, DEMO_STARS_PRICE, ENABLE_DEMO_STARS, paymentLedgerEntry } from "../lib/payments.js";
import { getCatalog, readConversationStep, saveConversationStep } from "../lib/storage.js";
import { sendDemoDraftStream } from "../lib/streaming.js";

const DEMO_CATALOG = [
  { id: "fruit-1", name: "Seasonal fruit box", priceMinor: 1299, currency: "USD" },
];

async function recordChatMessage(chatId) {
  const result = await db.insert(counters)
    .values({ chatId, seen: 1 })
    .onConflictDoUpdate({ target: counters.chatId, set: { seen: sql`${counters.seen} + 1` } })
    .returning({ seen: counters.seen })
    .run();
  return result.rows[0].seen;
}

export default async function (message) {
  if (mode === "quiz") return quizMessage(api, db, message);
  if (mode !== "demo") throw new Error("Unknown bot mode");
  if (message.text?.trim().match(/^\/stream(?:@[a-z0-9_]+)?(?:\s|$)/i)) {
    if (message.chat.type !== "private") {
      await api.sendMessage({ chat_id: message.chat.id, text: "Draft streaming is available in a private chat." });
      return;
    }
    await sendDemoDraftStream(api, message.chat.id, message.message_id);
    return;
  }

  if (message.successful_payment) {
    const payment = paymentLedgerEntry(message);
    if (!payment) {
      await api.sendMessage({ chat_id: message.chat.id, text: "The payment receipt did not match the configured demo product." });
      return;
    }

    await db.insert(starPayments)
      .values(payment)
      .onConflictDoUpdate({
        target: starPayments.telegramChargeId,
        set: { telegramChargeId: payment.telegramChargeId },
      })
      .run();
    await api.sendMessage({
      chat_id: message.chat.id,
      text: "Demo Stars payment recorded. This starter does not fulfill or deliver a product.",
    });
    return;
  }

  if (ENABLE_DEMO_STARS && message.text?.trim().match(/^\/buy(?:@[a-z0-9_]+)?(?:\s|$)/i)) {
    await api.sendInvoice({
      chat_id: message.chat.id,
      title: "Demo digital item",
      description: "A test digital item for the payment flow example.",
      payload: DEMO_INVOICE_PAYLOAD,
      provider_token: "",
      currency: "XTR",
      prices: [{ label: "Demo digital item", amount: DEMO_STARS_PRICE }],
    });
    return;
  }

  const reply = buildMessageReply(message);
  if (!reply) return;

  const seen = await recordChatMessage(reply.chatId);

  if (message.text?.trim().match(/^\/start(?:@[a-z0-9_]+)?(?:\s|$)/i)) {
    await saveConversationStep(kv, reply.chatId, "awaiting_choice");
  } else if (message.text?.trim().match(/^\/done(?:@[a-z0-9_]+)?(?:\s|$)/i)) {
    await saveConversationStep(kv, reply.chatId, "idle");
  }

  if (message.text?.trim().match(/^\/state(?:@[a-z0-9_]+)?(?:\s|$)/i)) {
    const step = await readConversationStep(kv, reply.chatId);
    await api.sendMessage({ chat_id: reply.chatId, text: `Saved conversation step: ${step}.` });
    return;
  }

  if (message.text === "Catalog") {
    const catalog = await getCatalog(cache, async () => DEMO_CATALOG);
    await api.sendMessage({
      chat_id: reply.chatId,
      text: `Catalog: ${catalog.map((item) => `${item.name} (${item.priceMinor} ${item.currency} minor units)`).join(", ")}`,
    });
    return;
  }

  if (reply.richMessage) {
    const errors = validateRichMessage(reply.richMessage);
    if (errors.length) throw new Error(`Invalid rich-message payload: ${errors.join("; ")}`);
    await api.sendRichMessage({ chat_id: reply.chatId, rich_message: reply.richMessage });
    return;
  }

  await api.sendMessage({
    chat_id: reply.chatId,
    text: `${reply.text}\n\nMessages seen from this chat: ${seen}`,
    ...(reply.replyMarkup ? { reply_markup: reply.replyMarkup } : {}),
  });
}

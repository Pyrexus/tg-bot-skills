import { Bot, webhookCallback } from "grammy";
import { marketplace, shopOwner } from "./marketplace.js";
import { recordSuccessfulPayment, rememberUser } from "./db.js";
import {
  DEMO_CURRENCY,
  DEMO_INVOICE_PAYLOAD,
  DEMO_PRICE,
  validateDemoPreCheckout,
  validateDemoSuccessfulPayment,
} from "./payments.js";
import { sendBoundedDrafts } from "./streaming.js";
import { replyKeyboardMarkup, sendEphemeralCallback, shopRichMessage, validateRichMessage } from "./ui.js";

const WEBHOOK_PATH = "/telegram/webhook";

export function createBot(env: Env): Bot {
  const database = env.BOT_DB;
  const bot = new Bot(env.BOT_TOKEN);
  if (env.BOT_MODE === "marketplace") {
    const owner = shopOwner(env.OWNER_ID);
    bot.use(async (ctx) => { await marketplace(ctx, database, owner); });
    return bot;
  }
  if (env.BOT_MODE && env.BOT_MODE !== "demo") throw new Error("Unknown BOT_MODE");

  bot.command("start", async (ctx) => {
    if (ctx.from) await rememberUser(database, ctx.from.id, ctx.from.username ?? null);
    await ctx.reply("Welcome! Use /menu or /rich.", {
      reply_markup: { inline_keyboard: [[{ text: "Say hello", callback_data: "hello" }]] },
    });
  });

  bot.command("menu", async (ctx) => {
    await ctx.reply("Choose an option.", { reply_markup: replyKeyboardMarkup() });
  });

  bot.command("rich", async (ctx) => {
    const richMessage = shopRichMessage();
    const errors = validateRichMessage(richMessage);
    if (errors.length) throw new Error(`Invalid rich-message payload: ${errors.join("; ")}`);
    await ctx.replyWithRichMessage(richMessage);
  });

  bot.command("stream", async (ctx) => {
    if (ctx.chat.type !== "private") {
      await ctx.reply("Draft streaming is available in a private chat.");
      return;
    }
    const finalText = await sendBoundedDrafts(
      ["This response is arriving", " in a few short", " draft updates."],
      (text) => ctx.replyWithDraft(text),
    );
    await ctx.reply(finalText);
  });

  bot.command("buy", async (ctx) => {
    if (env.ENABLE_DEMO_STARS !== "yes") return ctx.reply("Payments are disabled.");
    await ctx.replyWithInvoice(
      "Demo digital item",
      "A payment flow example. No product is delivered by this starter.",
      DEMO_INVOICE_PAYLOAD,
      DEMO_CURRENCY,
      [{ label: "Demo digital item", amount: DEMO_PRICE }],
      { provider_token: "" },
    );
  });

  bot.on("pre_checkout_query", async (ctx) => {
    const valid = env.ENABLE_DEMO_STARS === "yes" && validateDemoPreCheckout(ctx.preCheckoutQuery);
    await ctx.answerPreCheckoutQuery(valid, valid ? undefined : "This invoice is invalid or expired.");
  });

  bot.on("message:successful_payment", async (ctx) => {
    const payment = ctx.message.successful_payment;
    if (!payment.telegram_payment_charge_id?.trim() || !validateDemoSuccessfulPayment(payment)) {
      await ctx.reply("The payment receipt did not match the configured demo product.");
      return;
    }
    await recordSuccessfulPayment(database, {
      telegramPaymentChargeId: payment.telegram_payment_charge_id,
      providerPaymentChargeId: payment.provider_payment_charge_id,
      userId: ctx.from.id,
      invoicePayload: payment.invoice_payload,
      currency: payment.currency,
      totalAmount: payment.total_amount,
    });
    await ctx.reply("Payment recorded. This demo does not deliver a product.");
  });

  bot.on("callback_query:data", async (ctx) => {
    const replies: Record<string, string> = {
      hello: "You pressed the inline button.",
      details: "This is a safe demo product.",
      "buy:1": "Purchase selected. Verify the order server-side before fulfillment.",
      cancel: "Cancelled.",
      more: "More details are available in the product description.",
    };
    const reply = Object.hasOwn(replies, ctx.callbackQuery.data) ? replies[ctx.callbackQuery.data] : undefined;
    if (!reply) {
      await ctx.answerCallbackQuery({ text: "This button is no longer available." });
      return;
    }
    await ctx.answerCallbackQuery({ text: "Received" });
    await sendEphemeralCallback(ctx.api, ctx.callbackQuery.id, reply);
  });

  bot.hears("Hide keyboard", async (ctx) => {
    await ctx.reply("Keyboard closed.", { reply_markup: { remove_keyboard: true } });
  });

  bot.on("message:text", async (ctx) => {
    if (ctx.message.text.startsWith("/")) return;
    await ctx.reply(`You said: ${ctx.message.text}`);
  });

  bot.catch(({ error }) => {
    // Avoid logging request URLs or Bot API error text because they may contain secrets.
    console.error("Telegram update handler failed", {
      errorName: error instanceof Error ? error.name : "UnknownError",
    });
  });

  return bot;
}

export function createWorker(env: Env) {
  const bot = createBot(env);
  const handleUpdate = webhookCallback(bot, "cloudflare-mod", {
    secretToken: env.TELEGRAM_WEBHOOK_SECRET,
  });

  return {
    async fetch(request: Request): Promise<Response> {
      const url = new URL(request.url);
      if (url.pathname === "/healthz" && request.method === "GET") {
        return Response.json({ ok: true });
      }
      if (url.pathname !== WEBHOOK_PATH) {
        return new Response("Not found", { status: 404 });
      }
      if (request.method !== "POST") {
        return new Response("Method not allowed", {
          status: 405,
          headers: { allow: "POST" },
        });
      }
      if (
        !env.TELEGRAM_WEBHOOK_SECRET || env.TELEGRAM_WEBHOOK_SECRET.startsWith("replace-") ||
        request.headers.get("X-Telegram-Bot-Api-Secret-Token") !==
        env.TELEGRAM_WEBHOOK_SECRET
      ) {
        return new Response("Unauthorized", { status: 401 });
      }

      try {
        return await handleUpdate(request);
      } catch (error) {
        console.error("Telegram webhook request failed", {
          errorName: error instanceof Error ? error.name : "UnknownError",
        });
        return new Response("Webhook processing failed", { status: 500 });
      }
    },
  };
}

export default {
  fetch(request: Request, env: Env): Promise<Response> {
    return createWorker(env).fetch(request);
  },
};

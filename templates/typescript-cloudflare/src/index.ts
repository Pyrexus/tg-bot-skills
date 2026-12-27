import { Bot, webhookCallback } from "grammy";
import { replyKeyboardMarkup, sendEphemeralCallback, shopRichMessage, validateRichMessage } from "./ui.js";

const WEBHOOK_PATH = "/telegram/webhook";

function createBot(token: string): Bot {
  const bot = new Bot(token);

  bot.command("start", async (ctx) => {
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

  bot.on("callback_query:data", async (ctx) => {
    const replies: Record<string, string> = {
      hello: "You pressed the inline button.",
      details: "This is a safe demo product.",
      "buy:1": "Purchase selected. Verify the order server-side before fulfillment.",
      cancel: "Cancelled.",
      more: "More details are available in the product description.",
    };
    const reply = replies[ctx.callbackQuery.data];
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
  const bot = createBot(env.BOT_TOKEN);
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

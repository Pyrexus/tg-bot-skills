import { Bot, webhookCallback } from "grammy";

const WEBHOOK_PATH = "/telegram/webhook";

function createBot(token: string): Bot {
  const bot = new Bot(token);

  bot.command("start", async (ctx) => {
    await ctx.reply("Welcome! Send me a message and I'll reply.");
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

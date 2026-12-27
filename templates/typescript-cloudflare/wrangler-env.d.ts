/// <reference types="@cloudflare/workers-types" />

interface Env {
  BOT_TOKEN: string;
  TELEGRAM_WEBHOOK_SECRET: string;
  BOT_DB: D1Database;
}

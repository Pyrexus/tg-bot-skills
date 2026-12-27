/// <reference types="@cloudflare/workers-types" />

interface Env {
  BOT_MODE?: "demo" | "marketplace";
  OWNER_ID?: string;
  ENABLE_DEMO_STARS?: string;
  BOT_TOKEN: string;
  TELEGRAM_WEBHOOK_SECRET: string;
  BOT_DB: D1Database;
}

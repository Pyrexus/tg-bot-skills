/// <reference types="node" />
import { readFileSync, readdirSync } from "node:fs";
import { DatabaseSync } from "node:sqlite";
import type { Context } from "grammy";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createBot } from "../src/index.js";
import { marketplace } from "../src/marketplace.js";

// Execute the actual migrations and parameterized Worker SQL on SQLite.
let sql: DatabaseSync;
const db = {
  prepare(statement: string) {
    const query = sql.prepare(statement);
    return {
      all: () => ({ results: query.all() }),
      bind: (...values: (string | number)[]) => ({ first: () => query.get(...values) ?? null }),
    };
  },
} as unknown as D1Database;

beforeEach(() => {
  sql = new DatabaseSync(":memory:");
  const migrations = new URL("../migrations/", import.meta.url);
  for (const file of readdirSync(migrations).filter(name => name.endsWith(".sql")).sort()) {
    sql.exec(readFileSync(new URL(file, migrations), "utf8"));
  }
});
afterEach(() => sql.close());

async function update(user: number, text: string, key = "q1", type = "private") {
  const ctx = {
    from: { id: user }, chat: { type, id: user },
    ...(text.startsWith("/") ? { message: { text } } : { callbackQuery: { data: text, id: key } }),
    reply: vi.fn(), answerCallbackQuery: vi.fn(), api: { sendMessage: vi.fn() },
  };
  await marketplace(ctx as unknown as Context, db, 99);
  return ctx;
}

function orders() {
  return sql.prepare("SELECT * FROM pickup_orders ORDER BY id").all();
}

describe("cash pickup shop", () => {
  it("snapshots the price and completes each order once", async () => {
    expect(JSON.stringify((await update(7, "/start")).reply.mock.calls)).toContain("Apples");
    const first = await update(7, "shop:order:1");
    expect(first.reply.mock.calls[0][0]).toContain("$2.50");
    sql.exec("UPDATE products SET cents = 500 WHERE id = 1");
    await update(7, "shop:order:1");
    expect(orders()).toHaveLength(1);
    expect(orders()[0].cents).toBe(250);
    await update(7, "shop:confirm:1");
    await update(7, "shop:cancel:1");
    expect(orders()[0].status).toBe("confirmed");
    expect(JSON.stringify((await update(99, "/orders")).reply.mock.calls)).toContain("shop:ready:1");
    const ready = await update(99, "shop:ready:1");
    expect(ready.api.sendMessage).toHaveBeenCalledWith(7, expect.stringContaining("$2.50"));
    expect((await update(99, "shop:ready:1")).api.sendMessage).not.toHaveBeenCalled();
    expect(orders()[0].status).toBe("fulfilled");
  });

  it("rejects foreign, stale, group and malformed actions", async () => {
    for (const data of ["shop:order:5", "shop:order:-1", "shop:order:1junk", "shop:order:1:1", "toString"]) {
      expect((await update(7, data)).answerCallbackQuery).toHaveBeenCalledOnce();
    }
    await update(7, "shop:order:1", "group", "group");
    expect(orders()).toHaveLength(0);
    await update(7, "shop:order:2");
    await update(8, "shop:confirm:1");
    await update(8, "shop:cancel:1");
    await update(99, "shop:ready:1");
    expect(orders()[0].status).toBe("pending");
    await update(7, "shop:cancel:1");
    await update(7, "shop:confirm:1");
    expect(orders()[0].status).toBe("cancelled");
    await update(7, "shop:order:2", "second");
    await update(7, "shop:confirm:2");
    await update(7, "shop:ready:2");
    expect(orders()[1].status).toBe("confirmed");
    expect((await update(7, "/orders")).reply).toHaveBeenCalledWith("Owner access is required.");
  });

  it.each(["marketplace", "demo"] as const)("leaves invoices disabled in %s mode", async (mode) => {
    const env = { BOT_DB: db, BOT_MODE: "marketplace" as const, BOT_TOKEN: "test", TELEGRAM_WEBHOOK_SECRET: "test" };
    for (const OWNER_ID of [undefined, "0", "-1", "2.2", "bad"]) {
      expect(() => createBot({ ...env, OWNER_ID })).toThrow("OWNER_ID");
    }
    const bot = createBot({ ...env, BOT_MODE: mode, OWNER_ID: "99" });
    bot.botInfo = { id: 88, is_bot: true, first_name: "Test", username: "test_bot" } as typeof bot.botInfo;
    const calls: string[] = [];
    bot.api.config.use(async (_prev, method) => {
      calls.push(method);
      return { ok: true, result: true } as never;
    });
    await bot.handleUpdate({ update_id: 1, message: { message_id: 5, date: 1, text: "/buy",
      from: { id: 7, first_name: "Ada", is_bot: false }, chat: { type: "private", id: 7, first_name: "Ada" },
      entities: [{ type: "bot_command", offset: 0, length: 4 }] } });
    expect(calls).toEqual(["sendMessage"]);
  });
});

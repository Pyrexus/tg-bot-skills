import { describe, expect, it } from "vitest";
import { createWorker } from "../src/index.js";

const env = {
  BOT_TOKEN: "123456:unit-test-placeholder",
  TELEGRAM_WEBHOOK_SECRET: "unit-test-secret-value-which-is-long-enough",
};

describe("Cloudflare webhook worker", () => {
  it("returns a local health response", async () => {
    const response = await createWorker(env).fetch(new Request("https://example.test/healthz"));
    expect(response.status).toBe(200);
    await expect(response.json()).resolves.toEqual({ ok: true });
  });

  it("does not expose arbitrary paths", async () => {
    const response = await createWorker(env).fetch(new Request("https://example.test/"));
    expect(response.status).toBe(404);
  });

  it("rejects non-POST webhook requests", async () => {
    const response = await createWorker(env).fetch(new Request("https://example.test/telegram/webhook"));
    expect(response.status).toBe(405);
    expect(response.headers.get("allow")).toBe("POST");
  });

  it("rejects webhook updates without Telegram's secret header", async () => {
    const response = await createWorker(env).fetch(
      new Request("https://example.test/telegram/webhook", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ update_id: 1 }),
      }),
    );
    expect(response.status).toBe(401);
  });
});

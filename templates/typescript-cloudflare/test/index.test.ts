import { describe, expect, it } from "vitest";
import { createWorker } from "../src/index.js";
import { MAX_DRAFT_UPDATES, MAX_STREAMED_TEXT_LENGTH, sendBoundedDrafts } from "../src/streaming.js";

const env = {
  BOT_TOKEN: "123456:test-placeholder",
  TELEGRAM_WEBHOOK_SECRET: "unit-test-secret-value-which-is-long-enough",
  BOT_DB: {} as D1Database,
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

describe("bounded message drafts", () => {
  it("sends a small number of growing drafts and returns final text", async () => {
    const drafts: string[] = [];
    const finalText = await sendBoundedDrafts(
      ["This", " is", " streamed."],
      async (text) => { drafts.push(text); },
    );
    expect(drafts).toEqual(["This", "This is", "This is streamed."]);
    expect(finalText).toBe("This is streamed.");
    expect(drafts.length).toBeLessThanOrEqual(MAX_DRAFT_UPDATES);
  });

  it("caps output length and draft update count", async () => {
    const drafts: string[] = [];
    const finalText = await sendBoundedDrafts(
      ["a".repeat(MAX_STREAMED_TEXT_LENGTH + 1), "ignored", "ignored"],
      async (text) => { drafts.push(text); },
    );
    expect(finalText).toHaveLength(MAX_STREAMED_TEXT_LENGTH);
    expect(drafts).toHaveLength(1);
  });

  it("stops after the update budget", async () => {
    const drafts: string[] = [];
    await sendBoundedDrafts(["one", " two", " three", " four"], async (text) => { drafts.push(text); });
    expect(drafts).toHaveLength(MAX_DRAFT_UPDATES);
  });
});

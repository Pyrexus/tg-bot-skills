import { describe, expect, it, vi } from "vitest";
import { recordSuccessfulPayment, rememberUser } from "../src/db.js";

describe("D1 user persistence", () => {
  it("uses bound parameters and upserts the Telegram user", async () => {
    const run = vi.fn().mockResolvedValue({ success: true });
    const bind = vi.fn().mockReturnValue({ run });
    const prepare = vi.fn().mockReturnValue({ bind });
    const database = { prepare } as unknown as D1Database;

    await rememberUser(database, 42, "sample_user");

    expect(prepare).toHaveBeenCalledWith(expect.stringContaining("INSERT INTO users"));
    expect(bind).toHaveBeenCalledWith(42, "sample_user");
    expect(run).toHaveBeenCalledOnce();
  });

  it("supports Telegram accounts without a public username", async () => {
    const run = vi.fn().mockResolvedValue({ success: true });
    const bind = vi.fn().mockReturnValue({ run });
    const database = { prepare: () => ({ bind }) } as unknown as D1Database;

    await rememberUser(database, 42, null);

    expect(bind).toHaveBeenCalledWith(42, null);
  });

  it("records a confirmed Stars charge idempotently by Telegram charge id", async () => {
    const run = vi.fn().mockResolvedValue({ success: true });
    const bind = vi.fn().mockReturnValue({ run });
    const prepare = vi.fn().mockReturnValue({ bind });
    const database = { prepare } as unknown as D1Database;

    await recordSuccessfulPayment(database, {
      telegramPaymentChargeId: "charge-1",
      providerPaymentChargeId: "",
      userId: 42,
      invoicePayload: "demo-digital-good-v1",
      currency: "XTR",
      totalAmount: 100,
    });

    expect(prepare).toHaveBeenCalledWith(expect.stringContaining("INSERT OR IGNORE INTO payments"));
    expect(bind).toHaveBeenCalledWith("charge-1", "", 42, "demo-digital-good-v1", "XTR", 100);
    expect(run).toHaveBeenCalledOnce();
  });
});

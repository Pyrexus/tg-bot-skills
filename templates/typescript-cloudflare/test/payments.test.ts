import { describe, expect, it } from "vitest";
import type { PreCheckoutQuery } from "grammy/types";
import {
  DEMO_CURRENCY,
  DEMO_INVOICE_PAYLOAD,
  DEMO_PRICE,
  validateDemoPreCheckout,
  validateDemoSuccessfulPayment,
} from "../src/payments.js";

function query(overrides: Partial<PreCheckoutQuery> = {}): PreCheckoutQuery {
  return {
    id: "query-1",
    from: { id: 42, is_bot: false, first_name: "Example" },
    currency: DEMO_CURRENCY,
    total_amount: DEMO_PRICE,
    invoice_payload: DEMO_INVOICE_PAYLOAD,
    ...overrides,
  };
}

describe("Stars demo checkout validation", () => {
  it("accepts only the expected payload, currency, and amount", () => {
    expect(validateDemoPreCheckout(query())).toBe(true);
    expect(validateDemoPreCheckout(query({ invoice_payload: "other" }))).toBe(false);
    expect(validateDemoPreCheckout(query({ currency: "USD" }))).toBe(false);
    expect(validateDemoPreCheckout(query({ total_amount: 101 }))).toBe(false);
  });
});

describe("Stars successful-payment validation", () => {
  it("accepts only the configured demo receipt", () => {
    const payment = {
      invoice_payload: DEMO_INVOICE_PAYLOAD,
      currency: DEMO_CURRENCY,
      total_amount: DEMO_PRICE,
    };
    expect(validateDemoSuccessfulPayment(payment)).toBe(true);
    expect(validateDemoSuccessfulPayment({ ...payment, invoice_payload: "other" })).toBe(false);
    expect(validateDemoSuccessfulPayment({ ...payment, currency: "USD" })).toBe(false);
    expect(validateDemoSuccessfulPayment({ ...payment, total_amount: DEMO_PRICE + 1 })).toBe(false);
  });
});

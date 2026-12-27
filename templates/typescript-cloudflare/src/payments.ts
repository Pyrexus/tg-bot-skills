import type { PreCheckoutQuery } from "grammy/types";

export const DEMO_INVOICE_PAYLOAD = "demo-digital-good-v1";
export const DEMO_CURRENCY = "XTR";
export const DEMO_PRICE = 100;

export function validateDemoPreCheckout(query: PreCheckoutQuery): boolean {
  return query.invoice_payload === DEMO_INVOICE_PAYLOAD
    && query.currency === DEMO_CURRENCY
    && query.total_amount === DEMO_PRICE;
}

export function validateDemoSuccessfulPayment(payment: {
  invoice_payload: string;
  currency: string;
  total_amount: number;
}): boolean {
  return payment.invoice_payload === DEMO_INVOICE_PAYLOAD
    && payment.currency === DEMO_CURRENCY
    && payment.total_amount === DEMO_PRICE;
}

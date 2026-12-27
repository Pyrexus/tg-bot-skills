export const ENABLE_DEMO_STARS = false;
export const DEMO_INVOICE_PAYLOAD = "demo-digital-item-v1";
export const DEMO_STARS_PRICE = 25;

export function validateDemoPreCheckout(query) {
  return Boolean(
    query &&
    query.invoice_payload === DEMO_INVOICE_PAYLOAD &&
    query.currency === "XTR" &&
    query.total_amount === DEMO_STARS_PRICE,
  );
}

export function paymentLedgerEntry(message) {
  const payment = message?.successful_payment;
  const chargeId = payment?.telegram_payment_charge_id;
  const userId = message?.from?.id;
  const chatId = message?.chat?.id;
  if (!payment || typeof chargeId !== "string" || chargeId.length === 0) return null;
  if (!Number.isSafeInteger(userId) || !Number.isSafeInteger(chatId)) return null;
  if (payment.invoice_payload !== DEMO_INVOICE_PAYLOAD || payment.currency !== "XTR") return null;
  if (payment.total_amount !== DEMO_STARS_PRICE) return null;
  return {
    telegramChargeId: chargeId,
    userId,
    chatId,
    invoicePayload: payment.invoice_payload,
    currency: payment.currency,
    totalAmount: payment.total_amount,
  };
}

/** Durable relational state for the Worker, backed by Cloudflare D1. */
export async function rememberUser(
  database: D1Database,
  userId: number,
  username: string | null,
): Promise<void> {
  await database
    .prepare(
      "INSERT INTO users (telegram_user_id, username) VALUES (?, ?) " +
        "ON CONFLICT (telegram_user_id) DO UPDATE SET " +
        "username = excluded.username, updated_at = CURRENT_TIMESTAMP",
    )
    .bind(userId, username)
    .run();
}

export async function recordSuccessfulPayment(
  database: D1Database,
  payment: {
    telegramPaymentChargeId: string;
    providerPaymentChargeId: string;
    userId: number;
    invoicePayload: string;
    currency: string;
    totalAmount: number;
  },
): Promise<void> {
  await database
    .prepare(
      "INSERT OR IGNORE INTO payments " +
        "(telegram_payment_charge_id, provider_payment_charge_id, telegram_user_id, invoice_payload, currency, total_amount) " +
        "VALUES (?, ?, ?, ?, ?, ?)",
    )
    .bind(
      payment.telegramPaymentChargeId,
      payment.providerPaymentChargeId,
      payment.userId,
      payment.invoicePayload,
      payment.currency,
      payment.totalAmount,
    )
    .run();
}

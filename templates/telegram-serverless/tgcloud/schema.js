import { integer, table, text } from "sdk/db";

// Durable relational state belongs in the built-in SQLite-backed database.
export const counters = table("counters", {
  chatId: integer("chat_id").primaryKey(),
  seen: integer("seen").notNull().default(0),
});

export const starPayments = table("star_payments", {
  telegramChargeId: text("telegram_charge_id").primaryKey(),
  userId: integer("user_id").notNull(),
  chatId: integer("chat_id").notNull(),
  invoicePayload: text("invoice_payload").notNull(),
  currency: text("currency").notNull(),
  totalAmount: integer("total_amount").notNull(),
});

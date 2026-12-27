import { integer, table, text } from "sdk/db";

export const quizProgress = table("quiz_progress", {
  userId: integer("user_id").primaryKey(),
  revision: integer("revision").notNull(),
  round: integer("round").notNull(),
  step: integer("step").notNull(),
  score: integer("score").notNull(),
});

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

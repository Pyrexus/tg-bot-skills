import type { Context } from "grammy";

interface Product { id: number; name: string; cents: number; unit: string }
interface Order extends Product { buyer: number; status: string }

function summary(item: Product) {
  return item.name + " · 1 " + item.unit + " · $" + (item.cents / 100).toFixed(2);
}

export function shopOwner(value: string | undefined): number {
  if (!value || !/^[1-9][0-9]*$/.test(value) || !Number.isSafeInteger(Number(value))) {
    throw new Error("Set OWNER_ID to the shop owner's numeric Telegram user ID");
  }
  return Number(value);
}

export async function marketplace(ctx: Context, db: D1Database, owner: number) {
  const user = ctx.from?.id;
  const query = ctx.callbackQuery;
  if (ctx.preCheckoutQuery) {
    await ctx.answerPreCheckoutQuery(false, "Pay cash at pickup.");
    return;
  }
  if (!user || ctx.chat?.type !== "private" || ctx.chat.id !== user) {
    if (query) await ctx.answerCallbackQuery({ text: "Use the shop in a private chat." });
    return;
  }
  const command = ctx.message?.text?.trim().split("@")[0];
  if (!query) {
    if (command === "/orders") {
      if (user !== owner) return ctx.reply("Owner access is required.");
      const { results } = await db.prepare(
        "SELECT * FROM pickup_orders WHERE status = 'confirmed' ORDER BY id LIMIT 10",
      ).all<Order>();
      if (!results.length) return ctx.reply("No confirmed orders.");
      return ctx.reply("Pickup queue · oldest first\n" + results.map(o => "#" + o.id + " " + summary(o)).join("\n"), {
        reply_markup: { inline_keyboard: results.map(o => [{
          text: "Mark #" + o.id + " ready", style: "success", callback_data: "shop:ready:" + o.id,
        }]) },
      });
    }
    if (!command) return;
    if (!["/start", "/fruits", "Catalog"].includes(command)) {
      return ctx.reply("Open /fruits to order one unit for pickup. Pay cash when you collect it.");
    }
    const { results } = await db.prepare("SELECT * FROM products WHERE available = 1 ORDER BY id LIMIT 20").all<Product>();
    if (!results.length) return ctx.reply("The shop is sold out today.");
    return ctx.reply("Fruit market · Choose a product. Pay cash at pickup.", {
      reply_markup: { inline_keyboard: results.map(item => [{
        text: summary(item), callback_data: "shop:order:" + item.id, style: "primary",
      }]) },
    });
  }
  const parsed = /^shop:(order|confirm|cancel|ready):([1-9][0-9]{0,14})$/.exec(query.data ?? "");
  const unavailable = () => ctx.answerCallbackQuery({ text: "This action is no longer available." });
  if (!parsed || !query.id) return unavailable();
  const [, action, id] = parsed;
  if (action === "order") {
    // Snapshot the current price. A redelivered callback cannot create a second order.
    const order = await db.prepare(
      "INSERT INTO pickup_orders (request_id, buyer, product_id, name, unit, cents) " +
      "SELECT ?, ?, id, name, unit, cents FROM products WHERE id = ? AND available = 1 " +
      "ON CONFLICT(request_id) DO UPDATE SET request_id = excluded.request_id " +
      "WHERE buyer = excluded.buyer AND product_id = excluded.product_id AND status = 'pending' RETURNING *",
    ).bind(query.id, user, Number(id)).first<Order>();
    if (!order) return unavailable();
    await ctx.answerCallbackQuery({ text: "Review your order" });
    return ctx.reply("Order #" + order.id + " · " + summary(order) + "\nPay cash at pickup.", {
      reply_markup: { inline_keyboard: [[
        { text: "Confirm", style: "success", callback_data: "shop:confirm:" + order.id },
        { text: "Cancel", style: "danger", callback_data: "shop:cancel:" + order.id },
      ]] },
    });
  }
  const ready = action === "ready";
  if (ready && owner !== user) return unavailable();
  const status = ready ? "fulfilled" : action === "confirm" ? "confirmed" : "cancelled";
  const changed = await db.prepare(
    "UPDATE pickup_orders SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND " +
    (ready ? "status = 'confirmed'" : "status = 'pending' AND buyer = ?") + " RETURNING *",
  ).bind(status, Number(id), ...(ready ? [] : [user])).first<Order>();
  if (!changed) return unavailable();
  await ctx.answerCallbackQuery({ text: "Order " + status });
  if (ready) {
    return ctx.api.sendMessage(changed.buyer, "Order #" + id + " is ready for pickup. " + summary(changed));
  }
  return ctx.reply("Order #" + id + " " + status + ".");
}

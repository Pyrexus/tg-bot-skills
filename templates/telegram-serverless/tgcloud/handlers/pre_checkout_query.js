import { api } from "sdk";
import { mode } from "../lib/quiz-config.js";
import { DEMO_INVOICE_PAYLOAD, DEMO_STARS_PRICE, ENABLE_DEMO_STARS, validateDemoPreCheckout } from "../lib/payments.js";

export default async function (query) {
  const valid = mode === "demo" && ENABLE_DEMO_STARS && validateDemoPreCheckout(query);

  // Keep this path short because Telegram expects an answer within 10 seconds.
  await api.answerPreCheckoutQuery({
    pre_checkout_query_id: query.id,
    ok: valid,
    ...(valid ? {} : { error_message: "This demo invoice is invalid or no longer available." }),
  });
}

export { DEMO_INVOICE_PAYLOAD, DEMO_STARS_PRICE };

import { api } from "sdk";
import { buildCallbackReply } from "../lib/messages.js";

export default async function (callbackQuery) {
  const reply = buildCallbackReply(callbackQuery);
  if (!reply) return;

  await api.answerCallbackQuery({
    callback_query_id: reply.queryId,
    text: reply.notice,
  });

  if (reply.text) {
    await api.sendMessage({
      text: reply.text,
      ephemeral_message_parameters: { callback_query_id: reply.queryId },
    });
  }
}

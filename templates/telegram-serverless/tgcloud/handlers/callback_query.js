import { api } from "sdk";
import { buildCallbackReply } from "../lib/messages.js";

export default async function (callbackQuery) {
  const reply = buildCallbackReply(callbackQuery);
  if (!reply) return;

  await api.answerCallbackQuery({
    callback_query_id: reply.queryId,
    text: reply.notice,
  });

  if (reply.text && reply.chatId !== undefined && reply.chatId !== null) {
    await api.sendMessage({ chat_id: reply.chatId, text: reply.text });
  }
}

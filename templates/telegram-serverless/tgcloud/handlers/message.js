import { api } from "sdk";
import { buildMessageReply } from "../lib/messages.js";

export default async function (message) {
  const reply = buildMessageReply(message);
  if (!reply) return;

  await api.sendMessage({
    chat_id: reply.chatId,
    text: reply.text,
    ...(reply.replyMarkup ? { reply_markup: reply.replyMarkup } : {}),
  });
}

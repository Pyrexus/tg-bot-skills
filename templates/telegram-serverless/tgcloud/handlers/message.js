import { api } from "sdk";
import { buildMessageReply, validateRichMessage } from "../lib/messages.js";

export default async function (message) {
  const reply = buildMessageReply(message);
  if (!reply) return;

  if (reply.richMessage) {
    const errors = validateRichMessage(reply.richMessage);
    if (errors.length) throw new Error(`Invalid rich-message payload: ${errors.join("; ")}`);
    await api.sendRichMessage({ chat_id: reply.chatId, rich_message: reply.richMessage });
    return;
  }

  await api.sendMessage({
    chat_id: reply.chatId,
    text: reply.text,
    ...(reply.replyMarkup ? { reply_markup: reply.replyMarkup } : {}),
  });
}

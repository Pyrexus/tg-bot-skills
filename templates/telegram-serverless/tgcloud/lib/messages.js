export const MAX_TEXT_LENGTH = 4096;

export function buildMessageReply(message) {
  const chatId = message?.chat?.id;
  if (chatId === undefined || chatId === null) return null;

  const text = typeof message.text === "string" ? message.text : "";
  const command = text.trim().match(/^\/([a-z0-9_]+)(?:@[a-z0-9_]+)?(?:\s|$)/i)?.[1]?.toLowerCase();

  if (command === "start") {
    return {
      chatId,
      text: "Welcome! Send me a message, or choose Help below.",
      replyMarkup: {
        inline_keyboard: [[{ text: "Help", callback_data: "show_help" }]],
      },
    };
  }

  if (command === "help") {
    return { chatId, text: "Send a text message and I will echo it back." };
  }

  if (!text || command) return null;
  if (text.length > MAX_TEXT_LENGTH - 32) {
    return { chatId, text: "That message is too long to echo. Please split it into shorter messages." };
  }
  return { chatId, text: `You said: ${text}` };
}

export function buildCallbackReply(callbackQuery) {
  const queryId = callbackQuery?.id;
  if (typeof queryId !== "string" || !queryId) return null;
  if (callbackQuery.data !== "show_help") {
    return { queryId, notice: "This button is no longer available." };
  }
  return {
    queryId,
    chatId: callbackQuery.message?.chat?.id,
    notice: "Help opened.",
    text: "Send a text message and I will echo it back.",
  };
}

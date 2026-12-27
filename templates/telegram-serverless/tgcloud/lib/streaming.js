const DEMO_CHUNKS = [
  "This preview is streamed as a temporary draft. ",
  "The number of updates and total text are capped. ",
  "A normal message is sent at the end to keep the answer.",
];

const MAX_DRAFTS = 3;
const MAX_TEXT_LENGTH = 512;

export async function sendDemoDraftStream(api, chatId, draftId) {
  if (!Number.isSafeInteger(chatId)) throw new TypeError("chatId must be a safe integer");
  if (!Number.isSafeInteger(draftId) || draftId <= 0) throw new TypeError("draftId must be a positive safe integer");

  const chunks = DEMO_CHUNKS.slice(0, MAX_DRAFTS);
  const finalText = chunks.join("");
  if (chunks.length > MAX_DRAFTS || finalText.length > MAX_TEXT_LENGTH) {
    throw new Error("Demo draft stream exceeded its configured bound");
  }

  let text = "";
  for (const chunk of chunks) {
    text += chunk;
    await api.sendMessageDraft({ chat_id: chatId, draft_id: draftId, text });
  }
  await api.sendMessage({ chat_id: chatId, text: finalText });
  return { drafts: chunks.length, text: finalText };
}

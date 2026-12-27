import { api, db } from "sdk";
import { mode } from "../lib/quiz-config.js";
import { quizAnswer } from "../lib/quiz.js";
import { buildCallbackReply } from "../lib/messages.js";

export default async function (callbackQuery) {
  if (mode === "quiz") return quizAnswer(api, db, callbackQuery);
  if (mode !== "demo") throw new Error("Unknown bot mode");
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

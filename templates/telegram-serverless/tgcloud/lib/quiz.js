import { questions, version } from "./quiz-config.js";

export function validateQuiz(items, revision) {
  const label = (s, max) => typeof s === "string" && s.trim() && s.length <= max;
  if (!Number.isInteger(revision) || revision < 1 || revision > 999999 ||
      !Array.isArray(items) || items.length < 1 || items.length > 50 ||
      items.some(q => !label(q?.prompt, 500) || !Array.isArray(q.options) ||
        q.options.length < 2 || q.options.length > 6 || q.options.some(o => !label(o, 55)) ||
        new Set(q.options).size !== q.options.length || !Number.isInteger(q.correct) ||
        q.correct < 0 || q.correct >= q.options.length)) {
    throw new Error("Check the quiz version, prompts, options and zero-based correct indices.");
  }
}

function privateUser(message, user) {
  return Number.isSafeInteger(user) && user > 0 && message?.chat?.type === "private" && message.chat.id === user;
}

async function show(api, user, state) {
  if (!state || state.revision !== version) {
    return api.sendMessage({ chat_id: user, text: "Start a new round with /quiz." });
  }
  const { step, score, round } = state;
  if (step >= questions.length) {
    return api.sendMessage({ chat_id: user, text: "Final score " + score + "/" + questions.length + ". Play again with /quiz." });
  }
  const item = questions[step];
  return api.sendMessage({
    chat_id: user,
    text: "Question " + (step + 1) + "/" + questions.length + " · Score " + score + "\n" + item.prompt,
    reply_markup: { inline_keyboard: item.options.map((text, index) => [{
      text, callback_data: ["quiz", version, round, step, index].join(":"),
    }]) },
  });
}

export async function quizMessage(api, db, message) {
  const user = message.from?.id;
  if (!privateUser(message, user) || !message.text) return;
  validateQuiz(questions, version);
  const command = message.text.trim().split(/[\s@]/)[0].toLowerCase();
  if (command === "/score" || command === "/resume") {
    return show(api, user, await db.get("SELECT * FROM quiz_progress WHERE user_id = :user", { ":user": user }));
  }
  if (!["/quiz", "/start"].includes(command)) {
    return api.sendMessage({ chat_id: user, text: "Use /quiz for a new round or /resume to continue." });
  }
  const round = message.message_id;
  if (!Number.isSafeInteger(round) || round <= 0) return;
  // An older or redelivered start message cannot reset the active round.
  const result = await db.run(
    "INSERT INTO quiz_progress (user_id, revision, round, step, score) VALUES (:user, :revision, :round, 0, 0) " +
    "ON CONFLICT(user_id) DO UPDATE SET revision = excluded.revision, round = excluded.round, step = 0, score = 0 " +
    "WHERE excluded.round > quiz_progress.round RETURNING *",
    { ":user": user, ":revision": version, ":round": round },
  );
  if (result.rows.length) return show(api, user, result.rows[0]);
}

export async function quizAnswer(api, db, query) {
  if (!query?.id) return;
  const user = query.from?.id;
  const ack = text => api.answerCallbackQuery({ callback_query_id: query.id, text });
  const parsed = /^quiz:([1-9][0-9]{0,5}):([1-9][0-9]{0,14}):(0|[1-9][0-9]?):([0-5])$/.exec(query.data ?? "");
  if (!privateUser(query.message, user) || !parsed || Number(parsed[1]) !== version) return ack("Start a new round with /quiz.");
  const [, , round, step, selected] = parsed.map(Number);
  const item = questions[step];
  if (!item || selected >= item.options.length) return ack("Invalid choice.");
  const correct = selected === item.correct;
  // Only one competing answer can advance this particular user, round and question.
  const result = await db.run(
    "UPDATE quiz_progress SET step = step + 1, score = score + :point " +
    "WHERE user_id = :user AND revision = :revision AND round = :round AND step = :step RETURNING *",
    { ":point": correct ? 1 : 0, ":user": user, ":revision": version, ":round": round, ":step": step },
  );
  if (!result.rows.length) return ack("This question has closed. Use /resume.");
  await ack(correct ? "Correct!" : "Answer: " + item.options[item.correct]);
  return show(api, user, result.rows[0]);
}

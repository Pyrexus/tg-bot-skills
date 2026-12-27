import test from "node:test";
import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite";
import { questions, version } from "../tgcloud/lib/quiz-config.js";
import { quizAnswer, quizMessage, validateQuiz } from "../tgcloud/lib/quiz.js";

function game(t) {
  const sql = new DatabaseSync(":memory:");
  t.after(() => sql.close());
  sql.exec("CREATE TABLE quiz_progress (user_id INTEGER PRIMARY KEY, revision INTEGER, round INTEGER, step INTEGER, score INTEGER)");
  const db = {
    run: (statement, params) => ({ rows: sql.prepare(statement).all(params) }),
    get: (statement, params) => sql.prepare(statement).get(params),
  };
  const sent = [], acks = [];
  const api = { sendMessage: msg => sent.push(msg), answerCallbackQuery: q => acks.push(q) };
  const chat = { type: "private", id: 7 };
  const from = { id: 7 };
  return {
    sent, acks,
    start: (text = "/quiz", message_id = 10) => quizMessage(api, db, { text, message_id, chat, from }),
    answer: (data, overrides = {}) => quizAnswer(api, db, { id: "q", data, from, message: { chat }, ...overrides }),
    state: () => sql.prepare("SELECT * FROM quiz_progress WHERE user_id = 7").get(),
    button: i => sent.at(-1).reply_markup.inline_keyboard[i][0].callback_data,
  };
}

test("a quiz round persists its score and only accepts one response per question", async t => {
  const g = game(t);
  await g.start("/start");
  for (const [i, item] of questions.entries()) {
    const data = g.button(i === 0 ? (item.correct + 1) % item.options.length : item.correct);
    assert.ok(data.length <= 64);
    await Promise.all([g.answer(data), g.answer(data)]);
    assert.equal(g.state().step, i + 1);
    assert.equal(g.state().score, i);
  }
  assert.match(g.sent.at(-1).text, /Final score/);
  await g.start("/score");
  assert.match(g.sent.at(-1).text, /Final score/);
  await g.start("/quiz", 11);
  assert.equal(g.state().score, 0);
  assert.equal(g.state().step, 0);
});

test("wrong chat, user, revision, round, choice and duplicate starts cannot change progress", async t => {
  const g = game(t);
  await g.start();
  const old = g.button(0);
  await g.start("/quiz", 20);
  const valid = g.button(0);
  await g.answer(old);
  await g.answer(valid, { from: { id: 8 } });
  await g.answer(valid, { message: { chat: { type: "group", id: 7 } } });
  await g.answer(valid, { message: undefined });
  for (const data of ["", "quiz:1:-1:0:1", "quiz:1:20:99:1", valid + "1", "quiz:0:20:0:0"]) await g.answer(data);
  assert.equal(g.state().step, 0);
  assert.equal(g.sent.length, 2);
  await g.answer(valid);
  await g.start("/quiz", 20);
  await g.start("/quiz", 10);
  await g.start("/resume");
  assert.equal(g.state().step, 1);
  assert.equal(g.state().round, 20);
  assert.equal(g.sent.at(-1).text, g.sent.at(-2).text);
});

test("quiz content is bounded and validated before play", () => {
  validateQuiz(questions, version);
  assert.throws(() => validateQuiz([], 1));
  assert.throws(() => validateQuiz(questions, 0));
  assert.throws(() => validateQuiz([{ prompt: "?", options: ["X", "X"], correct: 1 }], 1));
  assert.throws(() => validateQuiz([{ prompt: "?", options: ["A", "B"], correct: 2 }], 1));
});

#include "bot.hpp"
#include <filesystem>
#include <stdexcept>
#include <vector>

void check(bool success) {
  if (!success) throw std::runtime_error("Starter test failed");
}

int main() {
  using telegram_bot::Bot;
  using telegram_bot::Json;
  check(Bot::escape_html("<&\"'") == "&lt;&amp;&quot;&#39;");
  bool rejected = false;
  try { Bot bot(""); } catch (...) { rejected = true; }
  check(rejected);
  std::vector<std::pair<std::string, Json>> calls;
  auto record = [&](const std::string& method, const Json& payload) -> Json {
    calls.emplace_back(method, payload);
    return true;
  };
  const std::string path = "test-bot.sqlite3";
  check(!std::filesystem::exists(path));
  for (const auto& text : {"/start", "<markup>"}) {
    Bot bot("test-token", path, record);
    bot.dispatch({{"message", {{"chat", {{"id", 123}}}, {"from", {{"id", 9876543210LL}}}, {"text", text}}}});
  }
  check(calls.at(0).second.at("reply_markup").at("inline_keyboard").at(0).at(0).at("callback_data") == "help");
  check(calls.at(1).second.at("text") == "You said: &lt;markup&gt;");
  {
    Bot bot("test-token", path, record);
    for (const auto& data : {"help", "delete"}) {
      bot.dispatch({{"callback_query", {{"id", "query"}, {"data", data}}}});
    }
  }
  check(calls.size() == 4 && calls.back().first == "answerCallbackQuery");
  check(calls.back().second.at("text") == "Unknown button.");
  sqlite3* db = nullptr;
  sqlite3_stmt* statement = nullptr;
  check(sqlite3_open(path.c_str(), &db) == SQLITE_OK);
  check(sqlite3_prepare_v2(db, "SELECT user_id, version FROM users CROSS JOIN schema_migrations", -1, &statement, nullptr) == SQLITE_OK);
  check(sqlite3_step(statement) == SQLITE_ROW);
  check(sqlite3_column_int64(statement, 0) == 9876543210LL && sqlite3_column_int(statement, 1) == 1);
  check(sqlite3_step(statement) == SQLITE_DONE);
  sqlite3_finalize(statement);
  sqlite3_close(db);
  std::filesystem::remove(path);
}

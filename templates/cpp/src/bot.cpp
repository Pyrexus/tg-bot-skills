#include "bot.hpp"
#include <curl/curl.h>
#include <sqlite3.h>
#include <algorithm>
#include <chrono>
#include <cstdlib>
#include <stdexcept>
#include <thread>
#include <utility>
#include <iostream>

namespace telegram_bot {
namespace {
size_t append_body(char* data, size_t size, size_t count, void* target) {
  static_cast<std::string*>(target)->append(data, size * count);
  return size * count;
}
std::string encode(const Json& value) { return value.dump(); }
}

Bot::Bot(std::string token, std::string database_path, Transport transport)
    : base_url_("https://api.telegram.org/bot" + token), transport_(std::move(transport)) {
  if (token.empty() || token == "replace-with-botfather-token") throw std::runtime_error("BOT_TOKEN is required");
  if (curl_global_init(CURL_GLOBAL_DEFAULT) != CURLE_OK) throw std::runtime_error("Could not initialize HTTP client");
  const char* schema =
      "BEGIN;"
      "CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);"
      "CREATE TABLE IF NOT EXISTS users(user_id INTEGER PRIMARY KEY, first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);"
      "INSERT OR IGNORE INTO schema_migrations(version) VALUES(1);"
      "COMMIT;";
  if (sqlite3_open(database_path.c_str(), &database_) != SQLITE_OK ||
      sqlite3_exec(database_, schema, nullptr, nullptr, nullptr) != SQLITE_OK) {
    sqlite3_close(database_);
    curl_global_cleanup();
    throw std::runtime_error("Could not initialize SQLite database");
  }
}
Bot::~Bot() {
  sqlite3_close(database_);
  curl_global_cleanup();
}

Json Bot::call(const std::string& method, const Json& payload) {
  if (transport_) return transport_(method, payload);
  const std::string body = encode(payload);
  for (int attempt = 0; attempt < 4; ++attempt) {
    CURL* handle = curl_easy_init();
    if (!handle) throw std::runtime_error("Could not initialize HTTP client");
    std::string response_body;
    const std::string url = base_url_ + "/" + method;
    struct curl_slist* headers = nullptr;
    headers = curl_slist_append(headers, "Content-Type: application/json");
    curl_easy_setopt(handle, CURLOPT_URL, url.c_str());
    curl_easy_setopt(handle, CURLOPT_HTTPHEADER, headers);
    curl_easy_setopt(handle, CURLOPT_POSTFIELDS, body.c_str());
    curl_easy_setopt(handle, CURLOPT_WRITEFUNCTION, append_body);
    curl_easy_setopt(handle, CURLOPT_WRITEDATA, &response_body);
    curl_easy_setopt(handle, CURLOPT_TIMEOUT, 70L);
    const CURLcode result = curl_easy_perform(handle);
    long status = 0;
    curl_easy_getinfo(handle, CURLINFO_RESPONSE_CODE, &status);
    curl_slist_free_all(headers);
    curl_easy_cleanup(handle);
    if (result != CURLE_OK) {
      if (method != "getUpdates" || attempt == 3) throw std::runtime_error("Telegram request failed");
      std::this_thread::sleep_for(std::chrono::seconds(1 << attempt));
      continue;
    }
    Json parsed;
    try { parsed = Json::parse(response_body); }
    catch (...) { throw std::runtime_error("Telegram returned invalid JSON"); }
    if (parsed.value("ok", false)) return parsed.value("result", Json());
    const int retry_after = parsed.value("parameters", Json::object()).value("retry_after", 0);
    if (status == 429 && retry_after > 0) {
      std::this_thread::sleep_for(std::chrono::seconds(retry_after));
      if (attempt < 3) continue;
    }
    throw std::runtime_error("Telegram API rejected the request");
  }
  throw std::runtime_error("Telegram request exhausted retry attempts");
}
Json Bot::get_updates(long long offset, int timeout) {
  return call("getUpdates", {{"offset", offset}, {"timeout", timeout}, {"allowed_updates", {"message", "callback_query"}}});
}
void Bot::remember_user(long long user_id) {
  sqlite3_stmt* stmt = nullptr;
  if (sqlite3_prepare_v2(database_, "INSERT OR IGNORE INTO users(user_id) VALUES(?1)", -1, &stmt, nullptr) != SQLITE_OK) throw std::runtime_error("Could not prepare user insert");
  sqlite3_bind_int64(stmt, 1, user_id);
  const int result = sqlite3_step(stmt);
  sqlite3_finalize(stmt);
  if (result != SQLITE_DONE) throw std::runtime_error("Could not store user");
}
std::string Bot::escape_html(const std::string& text) {
  std::string out;
  for (char ch : text) {
    if (ch == '&') out += "&amp;";
    else if (ch == '<') out += "&lt;";
    else if (ch == '>') out += "&gt;";
    else if (ch == '"') out += "&quot;";
    else if (ch == '\'') out += "&#39;";
    else out += ch;
  }
  return out;
}
void Bot::dispatch(const Json& update) {
  if (update.contains("callback_query")) {
    const auto& query = update["callback_query"];
    if (query.value("id", "").empty()) return;
    const bool valid = query.value("data", "") == "help";
    call("answerCallbackQuery", {{"callback_query_id", query.at("id")}, {"text", valid ? "Send a message and I will reply." : "Unknown button."}});
    return;
  }
  if (!update.contains("message")) return;
  const auto& message = update["message"];
  if (!message.contains("chat") || !message["chat"].contains("id")) return;
  const auto chat_id = message["chat"]["id"];
  if (message.contains("from") && message["from"].contains("id")) remember_user(message["from"]["id"].get<long long>());
  const std::string text = message.value("text", "");
  if (text.empty()) return;
  std::string reply = "You said: " + escape_html(text);
  if (text.rfind("/start", 0) == 0) reply = "<b>Welcome!</b> Your bot is running.";
  else if (text == "/help") reply = "Send a message and I will reply.";
  Json payload = {{"chat_id", chat_id}, {"text", reply}, {"parse_mode", "HTML"}};
  if (text.rfind("/start", 0) == 0) {
    Json button = {{"text", "Help"}, {"callback_data", "help"}};
    payload["reply_markup"]["inline_keyboard"] = Json::array({Json::array({button})});
  }
  call("sendMessage", payload);
}
void Bot::poll() {
  long long offset = 0;
  while (true) {
    try {
      for (const auto& update : get_updates(offset, 30)) {
        offset = update.value("update_id", offset) + 1;
        try { dispatch(update); } catch (const std::exception&) { std::cerr << "Update processing failed.\n"; }
      }
    } catch (const std::exception&) {
      std::cerr << "Polling failed. Check BOT_TOKEN and webhook settings.\n";
      std::this_thread::sleep_for(std::chrono::seconds(2));
    }
  }
}
}

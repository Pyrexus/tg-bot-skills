#pragma once
#include <nlohmann/json.hpp>
#include <string>
#include <functional>
#include <sqlite3.h>

namespace telegram_bot {
using Json = nlohmann::json;
class Bot {
 public:
  using Transport = std::function<Json(const std::string&, const Json&)>;
  explicit Bot(std::string token, std::string database_path = "data/bot.sqlite3", Transport transport = {});
  ~Bot();
  Bot(const Bot&) = delete;
  Bot& operator=(const Bot&) = delete;
  Json call(const std::string& method, const Json& payload = Json::object());
  Json get_updates(long long offset, int timeout);
  void dispatch(const Json& update);
  void poll();
  static std::string escape_html(const std::string& text);
 private:
  std::string base_url_;
  Transport transport_;
  sqlite3* database_{};
  void remember_user(long long user_id);
};
}

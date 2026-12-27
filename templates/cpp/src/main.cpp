#include "bot.hpp"
#include <cstdlib>
#include <filesystem>
#include <iostream>
int main() {
  const char* token = std::getenv("BOT_TOKEN");
  if (!token || !*token) { std::cerr << "Set BOT_TOKEN in the environment.\n"; return 2; }
  try {
    std::filesystem::create_directories("data");
    telegram_bot::Bot(token).poll();
  }
  catch (const std::exception&) { std::cerr << "Bot startup failed. Check configuration and database permissions.\n"; return 1; }
}

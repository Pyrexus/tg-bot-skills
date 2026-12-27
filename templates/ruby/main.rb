require_relative "telegram_bot"
require "fileutils"

token = ENV.fetch("BOT_TOKEN", "")
begin
  bot = TelegramBot.new(token)
  bot.poll
rescue StandardError
  warn "Bot startup failed. Check BOT_TOKEN, SQLite support, and database permissions."
  exit 1
end

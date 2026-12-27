require "json"
require "fileutils"
require "net/http"
require "sqlite3"
require "socket"
require "timeout"
require "uri"

class TelegramApiError < StandardError; end

class TelegramBot
  def initialize(token, database_path = File.join(__dir__, "data", "bot.sqlite3"), http: Net::HTTP)
    raise ArgumentError, "BOT_TOKEN is required." if token.nil? || token.empty? || token == "replace-with-botfather-token"

    @token = token
    @http = http
    FileUtils.mkdir_p(File.dirname(database_path))
    @database = SQLite3::Database.new(database_path)
    @database.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
    apply_initial_migration
  end

  def self.escape_html(text)
    text.to_s.gsub("&", "&amp;").gsub("<", "&lt;").gsub(">", "&gt;").gsub('"', "&quot;").gsub("'", "&#39;")
  end

  def call(method, payload = {})
    4.times do |attempt|
      begin
        uri = URI("https://api.telegram.org/bot#{@token}/#{method}")
        request = Net::HTTP::Post.new(uri, { "Content-Type" => "application/json" })
        request.body = JSON.generate(payload)
        response = @http.start(uri.hostname, uri.port, use_ssl: true, open_timeout: 10, read_timeout: 70) { |client| client.request(request) }
        data = JSON.parse(response.body)
        return data["result"] if data["ok"]

        retry_after = data.dig("parameters", "retry_after").to_i
        if response.code.to_i == 429 && retry_after.positive?
          sleep(retry_after)
          next if attempt < 3
        end
        raise TelegramApiError, "Telegram API rejected the request."
      rescue JSON::ParserError, IOError, SystemCallError, Timeout::Error, SocketError
        raise TelegramApiError, "Telegram request failed.", cause: nil if method != "getUpdates" || attempt == 3
        sleep(2**attempt)
      end
    end
    raise TelegramApiError, "Telegram request exhausted retry attempts."
  end

  def dispatch(update)
    if (query = update["callback_query"])
      return if query["id"].to_s.empty?
      reply = query["data"] == "help" ? "Send a message and I will reply." : "Unknown button."
      call("answerCallbackQuery", { "callback_query_id" => query["id"], "text" => reply })
      return
    end
    message = update["message"]
    return unless message.is_a?(Hash) && message.dig("chat", "id")

    remember_user(message.dig("from", "id")) if message.dig("from", "id")
    text = message.fetch("text", "").strip
    return if text.empty?
    reply = text.start_with?("/start") ? "<b>Welcome!</b> Your bot is running." : "You said: #{self.class.escape_html(text)}"
    reply = "Send a message and I will reply." if text == "/help"
    payload = { "chat_id" => message.dig("chat", "id"), "text" => reply, "parse_mode" => "HTML" }
    if text.start_with?("/start")
      payload["reply_markup"] = { "inline_keyboard" => [[{ "text" => "Help", "callback_data" => "help" }]] }
    end
    call("sendMessage", payload)
  end

  def poll
    offset = 0
    loop do
      begin
        updates = call("getUpdates", { "offset" => offset, "timeout" => 30, "allowed_updates" => ["message", "callback_query"] })
        updates.each do |update|
          offset = update.fetch("update_id") + 1
          begin
            dispatch(update)
          rescue StandardError
            warn "Update processing failed."
          end
        end
      rescue StandardError
        warn "Telegram polling request failed."
        sleep 2
      end
    end
  end

  def close
    @database.close
  end

  private

  def apply_initial_migration
    applied = @database.get_first_value("SELECT version FROM schema_migrations WHERE version = 1")
    return if applied

    @database.transaction do
      @database.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
      @database.execute("INSERT INTO schema_migrations(version) VALUES (1)")
    end
  end

  def remember_user(user_id)
    @database.execute("INSERT OR IGNORE INTO users(user_id) VALUES (?)", [Integer(user_id)])
  end
end

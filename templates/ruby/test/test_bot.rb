require "minitest/autorun"
require "tmpdir"
require "fileutils"
require_relative "../telegram_bot"

class TelegramBotTest < Minitest::Test
  def test_html_is_escaped
    assert_equal "&lt;&amp;&gt;&quot;&#39;", TelegramBot.escape_html("<&>\"'")
  end

  def test_empty_token_is_rejected
    assert_raises(ArgumentError) { TelegramBot.new("") }
  end

  def test_database_migration_is_idempotent
    Dir.mktmpdir("tg-bot-ruby") do |directory|
      path = File.join(directory, "data", "bot.sqlite3")
      bot = TelegramBot.new("test-token", path)
      bot.close
      bot = TelegramBot.new("test-token", path)
      calls = []
      bot.define_singleton_method(:call) { |method, payload| calls << [method, payload] }
      ["/start", "<markup>"].each do |text|
        bot.dispatch("message" => { "chat" => { "id" => 123 }, "from" => { "id" => 9876543210 }, "text" => text })
      end
      assert_equal "help", calls.first.last.dig("reply_markup", "inline_keyboard", 0, 0, "callback_data")
      assert_equal "You said: &lt;markup&gt;", calls.last.last["text"]
      ["help", "delete"].each do |data|
        bot.dispatch("callback_query" => { "id" => "query", "data" => data, "message" => { "chat" => { "id" => 123 } } })
      end
      assert_equal 4, calls.length
      assert_equal "answerCallbackQuery", calls.last.first
      assert_equal "Unknown button.", calls.last.last["text"]
      bot.close
      db = SQLite3::Database.new(path)
      assert_equal [[9876543210]], db.execute("SELECT user_id FROM users")
      assert_equal [[1]], db.execute("SELECT version FROM schema_migrations")
      db.close
    end
  end
end

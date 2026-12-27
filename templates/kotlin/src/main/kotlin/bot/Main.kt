package bot

import com.fasterxml.jackson.databind.JsonNode
import com.fasterxml.jackson.module.kotlin.jacksonObjectMapper
import java.net.URI
import java.net.http.HttpClient
import java.net.http.HttpRequest
import java.net.http.HttpResponse
import java.nio.file.Files
import java.nio.file.Path
import java.sql.DriverManager
import java.time.Duration

class BotClient(private val token: String, private val attempts: Int) {
    private val http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build()
    private val json = jacksonObjectMapper()

    init {
        require(token.matches(Regex("[0-9]+:[A-Za-z0-9_-]+"))) { "BOT_TOKEN is required" }
    }

    fun call(method: String, payload: Map<String, Any?>): JsonNode {
        repeat(attempts.coerceAtLeast(1)) { index ->
            val request = HttpRequest.newBuilder(URI.create("https://api.telegram.org/bot$token/$method"))
                .timeout(Duration.ofSeconds(65))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(json.writeValueAsString(payload)))
                .build()
            val response = try {
                http.send(request, HttpResponse.BodyHandlers.ofString())
            } catch (error: java.io.IOException) {
                if (method != "getUpdates" || index == attempts.coerceAtLeast(1) - 1) throw IllegalStateException("Telegram request failed: ${error.javaClass.simpleName}")
                Thread.sleep((index + 1L) * 1000L)
                return@repeat
            }
            val body = json.readTree(response.body())
            if (response.statusCode() == 429 && index < attempts.coerceAtLeast(1) - 1) {
                Thread.sleep(body.path("parameters").path("retry_after").asLong(1).coerceAtLeast(1) * 1000L)
                return@repeat
            }
            check(response.statusCode() in 200..299 && body.path("ok").asBoolean(false)) {
                "Telegram API request failed with status ${response.statusCode()}"
            }
            return body.path("result")
        }
        error("Telegram request attempts exhausted")
    }

    fun getUpdates(offset: Long, timeout: Int) = call("getUpdates", mapOf(
        "offset" to offset, "timeout" to timeout, "allowed_updates" to listOf("message", "callback_query")
    ))

    fun sendMessage(chatId: Long, text: String) {
        call("sendMessage", mapOf("chat_id" to chatId, "text" to text))
    }

    fun sendMessage(chatId: Long, text: String, replyMarkup: Map<String, Any>) {
        call("sendMessage", mapOf("chat_id" to chatId, "text" to text, "reply_markup" to replyMarkup))
    }

    fun answerCallbackQuery(queryId: String, text: String) {
        call("answerCallbackQuery", mapOf("callback_query_id" to queryId, "text" to text))
    }
}

class Database(path: String) {
    private val url: String

    init {
        val file = Path.of(path).toAbsolutePath()
        Files.createDirectories(file.parent)
        url = "jdbc:sqlite:$file"
        DriverManager.getConnection(url).use { connection ->
            connection.autoCommit = false
            try {
                connection.createStatement().use { statement ->
                    statement.execute("CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
                    val version = statement.executeQuery("SELECT COALESCE(MAX(version), 0) FROM schema_migrations").use {
                        it.next()
                        it.getInt(1)
                    }
                    check(version <= 1) { "Database schema is newer than this bot" }
                    if (version == 0) {
                        statement.execute("CREATE TABLE users(user_id INTEGER PRIMARY KEY, first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
                        statement.execute("INSERT INTO schema_migrations(version) VALUES (1)")
                    }
                }
                connection.commit()
            } catch (error: Exception) {
                connection.rollback()
                throw error
            }
        }
    }

    fun rememberUser(userId: Long) {
        DriverManager.getConnection(url).use { connection ->
            connection.prepareStatement("INSERT OR IGNORE INTO users(user_id) VALUES (?)").use { statement ->
                statement.setLong(1, userId)
                statement.executeUpdate()
            }
        }
    }
}

fun requiredEnv(name: String): String = System.getenv(name)?.takeIf {
    it.isNotBlank() && it != "replace-with-botfather-token"
} ?: error("$name is required")

fun main() {
    val client = BotClient(requiredEnv("BOT_TOKEN"), System.getenv("RETRY_ATTEMPTS")?.toIntOrNull() ?: 3)
    val database = Database(System.getenv("DATABASE_PATH") ?: "./data/bot.sqlite3")
    val timeout = (System.getenv("POLL_TIMEOUT_SECONDS")?.toIntOrNull() ?: 30).coerceIn(1, 50)
    var offset = 0L
    while (!Thread.currentThread().isInterrupted) {
        for (update in client.getUpdates(offset, timeout)) {
            offset = update.path("update_id").asLong() + 1
            val callback = update.path("callback_query")
            if (!callback.isMissingNode) {
                val callbackId = callback.path("id").asText("")
                val callbackMessage = callback.path("message")
                if (callbackId.isNotBlank() && !callbackMessage.isMissingNode) {
                    client.answerCallbackQuery(callbackId, "Received")
                    client.sendMessage(callbackMessage.path("chat").path("id").asLong(), "You pressed the demo button.")
                }
                continue
            }
            val message = update.path("message")
            if (message.isMissingNode) continue
            val chatId = message.path("chat").path("id").asLong()
            val userId = message.path("from").path("id").asLong(0)
            val text = message.path("text").asText("")
            if (userId != 0L) database.rememberUser(userId)
            when {
                text.startsWith("/start") -> client.sendMessage(chatId, "Welcome! Use /menu, /help, or the button.", mapOf("inline_keyboard" to listOf(listOf(mapOf("text" to "Say hello", "callback_data" to "hello")))))
                text.startsWith("/menu") -> client.sendMessage(chatId, "Choose an option.", mapOf("keyboard" to listOf(listOf(mapOf("text" to "Catalog"), mapOf("text" to "Help"))), "resize_keyboard" to true, "one_time_keyboard" to false))
                text.startsWith("/help") -> client.sendMessage(chatId, "This starter uses polling and SQLite. Keep the bot token private.")
                text.isNotBlank() && !text.startsWith("/") -> client.sendMessage(chatId, "You said: ${text.take(4000)}")
            }
        }
    }
}

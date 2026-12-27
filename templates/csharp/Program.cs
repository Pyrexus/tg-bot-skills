using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Microsoft.Data.Sqlite;

namespace TelegramBot;

public sealed class TelegramApiException(string message) : Exception(message) { }

public sealed class BotClient : IDisposable
{
    private readonly string _token;
    private readonly int _attempts;
    private readonly HttpClient _http = new() { Timeout = TimeSpan.FromSeconds(65) };
    private readonly JsonSerializerOptions _json = new(JsonSerializerDefaults.Web);

    public BotClient(string token, int attempts = 3)
    {
        if (string.IsNullOrWhiteSpace(token) || !System.Text.RegularExpressions.Regex.IsMatch(token, @"\A[0-9]+:[A-Za-z0-9_-]+\z"))
            throw new ArgumentException("BOT_TOKEN is required", nameof(token));
        _token = token;
        _attempts = Math.Max(1, attempts);
    }

    public async Task<JsonElement> CallAsync(string method, object payload, CancellationToken cancellationToken)
    {
        for (var attempt = 1; attempt <= _attempts; attempt++)
        {
            using var request = new HttpRequestMessage(HttpMethod.Post, $"https://api.telegram.org/bot{_token}/{method}")
            {
                Content = JsonContent.Create(payload, options: _json)
            };
            HttpResponseMessage response;
            try
            {
                response = await _http.SendAsync(request, cancellationToken);
            }
            catch (Exception error) when ((error is HttpRequestException or TaskCanceledException) && !cancellationToken.IsCancellationRequested)
            {
                if (method != "getUpdates" || attempt == _attempts) throw new TelegramApiException("Telegram request failed");
                await Task.Delay(TimeSpan.FromSeconds(Math.Min(attempt, 5)), cancellationToken);
                continue;
            }
            using (response)
            {
                var body = await response.Content.ReadFromJsonAsync<JsonElement>(_json, cancellationToken);
                if (response.StatusCode == (HttpStatusCode)429 && attempt < _attempts)
                {
                    var seconds = body.TryGetProperty("parameters", out var parameters) && parameters.TryGetProperty("retry_after", out var retry)
                        ? Math.Max(retry.GetInt32(), 1) : 1;
                    await Task.Delay(TimeSpan.FromSeconds(seconds), cancellationToken);
                    continue;
                }
                if (!response.IsSuccessStatusCode || !body.TryGetProperty("ok", out var ok) || !ok.GetBoolean())
                    throw new TelegramApiException($"Telegram API request failed with HTTP {(int)response.StatusCode}");
                return body.GetProperty("result").Clone();
            }
        }
        throw new TelegramApiException("Telegram request attempts exhausted");
    }

    public Task<JsonElement> GetUpdatesAsync(long offset, int timeout, CancellationToken cancellationToken) =>
        CallAsync("getUpdates", new { offset, timeout, allowed_updates = new[] { "message", "callback_query" } }, cancellationToken);

    public Task<JsonElement> SendMessageAsync(long chatId, string text, CancellationToken cancellationToken) =>
        CallAsync("sendMessage", new { chat_id = chatId, text }, cancellationToken);

    public Task<JsonElement> SendMessageAsync(long chatId, string text, object replyMarkup, CancellationToken cancellationToken) =>
        CallAsync("sendMessage", new { chat_id = chatId, text, reply_markup = replyMarkup }, cancellationToken);

    public Task<JsonElement> AnswerCallbackQueryAsync(string queryId, string text, CancellationToken cancellationToken) =>
        CallAsync("answerCallbackQuery", new { callback_query_id = queryId, text }, cancellationToken);

    public void Dispose() => _http.Dispose();
}

public sealed class Database
{
    private readonly string _connectionString;

    public Database(string path)
    {
        var fullPath = Path.GetFullPath(path);
        Directory.CreateDirectory(Path.GetDirectoryName(fullPath)!);
        _connectionString = new SqliteConnectionStringBuilder { DataSource = fullPath, Pooling = false }.ToString();
        Migrate();
    }

    private void Migrate()
    {
        using var connection = new SqliteConnection(_connectionString);
        connection.Open();
        using var transaction = connection.BeginTransaction();
        using var command = connection.CreateCommand();
        command.Transaction = transaction;
        command.CommandText = "CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)";
        command.ExecuteNonQuery();
        command.CommandText = "SELECT COALESCE(MAX(version), 0) FROM schema_migrations";
        var version = Convert.ToInt64(command.ExecuteScalar());
        if (version > 1) throw new InvalidOperationException("Database schema is newer than this bot");
        if (version == 0)
        {
            command.CommandText = """
                CREATE TABLE users(user_id INTEGER PRIMARY KEY, first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
                INSERT INTO schema_migrations(version) VALUES (1);
                """;
            command.ExecuteNonQuery();
        }
        transaction.Commit();
    }

    public void RememberUser(long userId)
    {
        using var connection = new SqliteConnection(_connectionString);
        connection.Open();
        using var command = connection.CreateCommand();
        command.CommandText = "INSERT OR IGNORE INTO users(user_id) VALUES ($userId)";
        command.Parameters.AddWithValue("$userId", userId);
        command.ExecuteNonQuery();
    }
}

public static class Program
{
    public static string RequiredEnv(string name) =>
        Environment.GetEnvironmentVariable(name) is { Length: > 0 } value && value != "replace-with-botfather-token"
            ? value : throw new InvalidOperationException($"{name} is required");

    public static async Task Main()
    {
        using var shutdown = new CancellationTokenSource();
        Console.CancelKeyPress += (_, eventArgs) => { eventArgs.Cancel = true; shutdown.Cancel(); };
        var client = new BotClient(RequiredEnv("BOT_TOKEN"), int.TryParse(Environment.GetEnvironmentVariable("RETRY_ATTEMPTS"), out var retries) ? retries : 3);
        var database = new Database(Environment.GetEnvironmentVariable("DATABASE_PATH") ?? "./data/bot.sqlite3");
        var timeout = int.TryParse(Environment.GetEnvironmentVariable("POLL_TIMEOUT_SECONDS"), out var configuredTimeout) ? Math.Clamp(configuredTimeout, 1, 50) : 30;
        long offset = 0;
        try
        {
            while (!shutdown.IsCancellationRequested)
            {
                var updates = await client.GetUpdatesAsync(offset, timeout, shutdown.Token);
                foreach (var update in updates.EnumerateArray())
                {
                    offset = update.GetProperty("update_id").GetInt64() + 1;
                    if (update.TryGetProperty("callback_query", out var callback))
                    {
                        var callbackId = callback.GetProperty("id").GetString() ?? "";
                        if (callback.TryGetProperty("message", out var callbackMessage) && !string.IsNullOrWhiteSpace(callbackId))
                        {
                            await client.AnswerCallbackQueryAsync(callbackId, "Received", shutdown.Token);
                            var callbackChatId = callbackMessage.GetProperty("chat").GetProperty("id").GetInt64();
                            await client.SendMessageAsync(callbackChatId, "You pressed the demo button.", shutdown.Token);
                        }
                        continue;
                    }
                    if (!update.TryGetProperty("message", out var message)) continue;
                    var chatId = message.GetProperty("chat").GetProperty("id").GetInt64();
                    var userId = message.TryGetProperty("from", out var from) ? from.GetProperty("id").GetInt64() : 0;
                    var text = message.TryGetProperty("text", out var textNode) ? textNode.GetString() ?? "" : "";
                    if (userId != 0) database.RememberUser(userId);
                    if (text.StartsWith("/start", StringComparison.Ordinal)) await client.SendMessageAsync(chatId, "Welcome! Use /menu, /help, or the button.", new { inline_keyboard = new[] { new[] { new { text = "Say hello", callback_data = "hello" } } } }, shutdown.Token);
                    else if (text.StartsWith("/menu", StringComparison.Ordinal)) await client.SendMessageAsync(chatId, "Choose an option.", new { keyboard = new[] { new[] { new { text = "Catalog" }, new { text = "Help" } } }, resize_keyboard = true, one_time_keyboard = false }, shutdown.Token);
                    else if (text.StartsWith("/help", StringComparison.Ordinal)) await client.SendMessageAsync(chatId, "This starter uses polling and SQLite. Keep the bot token private.", shutdown.Token);
                    else if (!string.IsNullOrWhiteSpace(text) && !text.StartsWith('/')) await client.SendMessageAsync(chatId, $"You said: {text[..Math.Min(text.Length, 4000)]}", shutdown.Token);
                }
            }
        }
        catch (OperationCanceledException) when (shutdown.IsCancellationRequested) { }
        finally { client.Dispose(); }
    }
}

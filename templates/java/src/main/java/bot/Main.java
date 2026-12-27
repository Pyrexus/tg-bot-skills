package bot;

import com.fasterxml.jackson.databind.JsonNode;

public final class Main {
    public static void main(String[] args) throws Exception {
        String token = requiredEnv("BOT_TOKEN");
        int timeout = Math.max(1, Math.min(50, Integer.parseInt(System.getenv().getOrDefault("POLL_TIMEOUT_SECONDS", "30"))));
        int attempts = Integer.parseInt(System.getenv().getOrDefault("RETRY_ATTEMPTS", "3"));
        Database database = new Database(System.getenv().getOrDefault("DATABASE_PATH", "./data/bot.sqlite3"));
        BotClient client = new BotClient(token, attempts);
        long offset = 0;
        Runtime.getRuntime().addShutdownHook(new Thread(() -> System.out.println("Shutdown requested")));
        while (!Thread.currentThread().isInterrupted()) {
            JsonNode updates = client.getUpdates(offset, timeout);
            for (JsonNode update : updates) {
                offset = update.path("update_id").asLong() + 1;
                JsonNode callback = update.path("callback_query");
                if (!callback.isMissingNode()) {
                    String callbackId = callback.path("id").asText("");
                    JsonNode callbackMessage = callback.path("message");
                    if (!callbackId.isBlank() && !callbackMessage.isMissingNode()) {
                        client.answerCallbackQuery(callbackId, "Received");
                        client.sendMessage(callbackMessage.path("chat").path("id").asLong(), "You pressed the demo button.");
                    }
                    continue;
                }
                JsonNode message = update.path("message");
                if (message.isMissingNode()) continue;
                long chatId = message.path("chat").path("id").asLong();
                long userId = message.path("from").path("id").asLong(0);
                String text = message.path("text").asText("");
                if (userId != 0) database.rememberUser(userId);
                if (text.startsWith("/start")) {
                    client.sendMessage(chatId, "Welcome! Use /menu, /help, or the button.", client.inlineKeyboard("Say hello", "hello"));
                } else if (text.startsWith("/menu")) {
                    client.sendMessage(chatId, "Choose an option.", client.replyKeyboard());
                } else if (text.startsWith("/help")) {
                    client.sendMessage(chatId, "This starter uses polling and SQLite. Keep the bot token private.");
                } else if (!text.isBlank() && !text.startsWith("/")) {
                    client.sendMessage(chatId, "You said: " + text.substring(0, Math.min(text.length(), 4000)));
                }
            }
        }
    }

    static String requiredEnv(String name) {
        String value = System.getenv(name);
        if (value == null || value.isBlank() || value.equals("replace-with-botfather-token")) {
            throw new IllegalStateException(name + " is required");
        }
        return value;
    }
}

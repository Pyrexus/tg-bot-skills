package bot;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

public final class BotClient {
    private final String token;
    private final int attempts;
    private final HttpClient http;
    private final ObjectMapper json;

    public BotClient(String token, int attempts) {
        if (token == null || !token.matches("[0-9]+:[A-Za-z0-9_-]+")) {
            throw new IllegalArgumentException("BOT_TOKEN is required");
        }
        this.token = token;
        this.attempts = Math.max(1, attempts);
        this.http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
        this.json = new ObjectMapper();
    }

    public JsonNode call(String method, ObjectNode payload) throws IOException, InterruptedException {
        for (int attempt = 1; ; attempt++) {
            HttpRequest request = HttpRequest.newBuilder(URI.create("https://api.telegram.org/bot" + token + "/" + method))
                .timeout(Duration.ofSeconds(65))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(json.writeValueAsString(payload)))
                .build();
            HttpResponse<String> response;
            try {
                response = http.send(request, HttpResponse.BodyHandlers.ofString());
            } catch (IOException error) {
                if (!method.equals("getUpdates") || attempt >= attempts) throw new IOException("Telegram request failed: " + error.getClass().getSimpleName());
                Thread.sleep(Math.min(1000L * attempt, 5000L));
                continue;
            }
            JsonNode body = json.readTree(response.body());
            if (response.statusCode() == 429 && attempt < attempts) {
                long delay = body.path("parameters").path("retry_after").asLong(1);
                Thread.sleep(Math.max(delay, 1) * 1000L);
                continue;
            }
            if (response.statusCode() < 200 || response.statusCode() >= 300 || !body.path("ok").asBoolean(false)) {
                throw new IOException("Telegram API request failed with status " + response.statusCode());
            }
            return body.path("result");
        }
    }

    public JsonNode getUpdates(long offset, int timeoutSeconds) throws IOException, InterruptedException {
        ObjectNode payload = json.createObjectNode();
        payload.put("offset", offset);
        payload.put("timeout", timeoutSeconds);
        payload.putArray("allowed_updates").add("message").add("callback_query");
        return call("getUpdates", payload);
    }

    public void sendMessage(long chatId, String text) throws IOException, InterruptedException {
        ObjectNode payload = json.createObjectNode().put("chat_id", chatId).put("text", text);
        call("sendMessage", payload);
    }

    public void sendMessage(long chatId, String text, ObjectNode replyMarkup) throws IOException, InterruptedException {
        ObjectNode payload = json.createObjectNode().put("chat_id", chatId).put("text", text);
        payload.set("reply_markup", replyMarkup);
        call("sendMessage", payload);
    }

    public void answerCallbackQuery(String queryId, String text) throws IOException, InterruptedException {
        call("answerCallbackQuery", json.createObjectNode().put("callback_query_id", queryId).put("text", text));
    }

    public ObjectNode inlineKeyboard(String label, String data) {
        ObjectNode button = json.createObjectNode().put("text", label).put("callback_data", data);
        ObjectNode markup = json.createObjectNode();
        markup.putArray("inline_keyboard").addArray().add(button);
        return markup;
    }

    public ObjectNode replyKeyboard() {
        var keyboard = json.createObjectNode().putArray("keyboard");
        keyboard.addArray().addObject().put("text", "Catalog");
        keyboard.addArray().addObject().put("text", "Help");
        ObjectNode markup = json.createObjectNode();
        markup.set("keyboard", keyboard);
        markup.put("resize_keyboard", true);
        markup.put("one_time_keyboard", false);
        return markup;
    }

    ObjectMapper mapper() { return json; }
}

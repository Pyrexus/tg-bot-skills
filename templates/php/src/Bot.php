<?php
declare(strict_types=1);

final class TelegramApiError extends RuntimeException {}

final class Bot
{
    private string $baseUrl;
    private PDO $database;

    public function __construct(string $token, string $databasePath = __DIR__ . '/../data/bot.sqlite3', private ?Closure $transport = null)
    {
        if ($token === '' || $token === 'replace-with-botfather-token') {
            throw new InvalidArgumentException('BOT_TOKEN is required.');
        }
        $this->baseUrl = 'https://api.telegram.org/bot' . $token;
        $directory = dirname($databasePath);
        if (!is_dir($directory) && !mkdir($directory, 0700, true) && !is_dir($directory)) {
            throw new RuntimeException('Could not create database directory.');
        }
        $this->database = new PDO('sqlite:' . $databasePath, options: [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
        $this->database->exec('CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)');
        $applied = $this->database->query('SELECT version FROM schema_migrations')->fetchAll(PDO::FETCH_COLUMN);
        if (!in_array(1, array_map('intval', $applied), true)) {
            $this->database->beginTransaction();
            $this->database->exec('CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)');
            $this->database->exec('INSERT INTO schema_migrations(version) VALUES (1)');
            $this->database->commit();
        }
    }

    public static function escapeHtml(string $text): string
    {
        return htmlspecialchars($text, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
    }

    public function call(string $method, array $payload = []): mixed
    {
        if ($this->transport !== null) return ($this->transport)($method, $payload);
        for ($attempt = 0; $attempt < 4; $attempt++) {
            $handle = curl_init($this->baseUrl . '/' . $method);
            if ($handle === false) throw new TelegramApiError('Could not initialize HTTP client.');
            curl_setopt_array($handle, [
                CURLOPT_POST => true,
                CURLOPT_POSTFIELDS => json_encode($payload, JSON_THROW_ON_ERROR),
                CURLOPT_HTTPHEADER => ['Content-Type: application/json'],
                CURLOPT_RETURNTRANSFER => true,
                CURLOPT_CONNECTTIMEOUT => 10,
                CURLOPT_TIMEOUT => 70,
            ]);
            $body = curl_exec($handle);
            $status = curl_getinfo($handle, CURLINFO_RESPONSE_CODE);
            $error = curl_errno($handle);
            curl_close($handle);
            if ($body === false || $error !== CURLE_OK) {
                if ($method !== 'getUpdates' || $attempt === 3) throw new TelegramApiError('Telegram request failed.');
                sleep(1 << $attempt);
                continue;
            }
            try { $result = json_decode($body, true, flags: JSON_THROW_ON_ERROR); }
            catch (JsonException) {
                throw new TelegramApiError('Telegram returned invalid JSON.');
            }
            if (($result['ok'] ?? false) === true) return $result['result'] ?? null;
            $retryAfter = (int)($result['parameters']['retry_after'] ?? 0);
            if ($status === 429 && $retryAfter > 0) {
                sleep($retryAfter);
                if ($attempt < 3) continue;
            }
            throw new TelegramApiError('Telegram API rejected the request.');
        }
        throw new TelegramApiError('Telegram request exhausted retry attempts.');
    }

    public function dispatch(array $update): void
    {
        if (isset($update['callback_query'])) {
            $query = $update['callback_query'];
            if (!is_string($query['id'] ?? null) || $query['id'] === '') return;
            $valid = ($query['data'] ?? null) === 'help';
            $this->call('answerCallbackQuery', [
                'callback_query_id' => $query['id'],
                'text' => $valid ? 'Send a message and I will reply.' : 'Unknown button.',
            ]);
            return;
        }
        $message = $update['message'] ?? null;
        if (!is_array($message) || !isset($message['chat']['id'])) return;
        if (isset($message['from']['id'])) {
            $statement = $this->database->prepare('INSERT OR IGNORE INTO users(user_id) VALUES (:user_id)');
            $statement->execute(['user_id' => (int)$message['from']['id']]);
        }
        $text = trim((string)($message['text'] ?? ''));
        if ($text === '') return;
        $reply = str_starts_with($text, '/start') ? '<b>Welcome!</b> Your bot is running.' : 'You said: ' . self::escapeHtml($text);
        if ($text === '/help') $reply = 'Send a message and I will reply.';
        $payload = ['chat_id' => $message['chat']['id'], 'text' => $reply, 'parse_mode' => 'HTML'];
        if (str_starts_with($text, '/start')) {
            $payload['reply_markup'] = ['inline_keyboard' => [[['text' => 'Help', 'callback_data' => 'help']]]];
        }
        $this->call('sendMessage', $payload);
    }

    public function poll(): never
    {
        $offset = 0;
        while (true) {
            try {
                $updates = $this->call('getUpdates', ['offset' => $offset, 'timeout' => 30, 'allowed_updates' => ['message', 'callback_query']]);
                foreach ($updates as $update) {
                    $offset = (int)$update['update_id'] + 1;
                    try { $this->dispatch($update); } catch (Throwable) { error_log('Update processing failed.'); }
                }
            } catch (Throwable) {
                error_log('Telegram polling request failed.');
                sleep(2);
            }
        }
    }
}

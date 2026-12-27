<?php
declare(strict_types=1);
require __DIR__ . '/../src/Bot.php';

function check(bool $condition, string $message): void
{
    if (!$condition) throw new RuntimeException($message);
}

check(Bot::escapeHtml('<>&"\'') === '&lt;&gt;&amp;&quot;&#039;', 'HTML escaping must encode markup characters.');
$directory = sys_get_temp_dir() . '/telegram-bot-php-' . bin2hex(random_bytes(6));
try {
    new Bot('', $directory . '/bot.sqlite3');
    throw new RuntimeException('Empty token was accepted.');
} catch (InvalidArgumentException) {
}
$path = $directory . '/bot.sqlite3';
$calls = [];
$transport = function ($method, $payload) use (&$calls) {
    $calls[] = [$method, $payload];
};
foreach (['/start', '<markup>'] as $text) {
    $bot = new Bot('test-token', $path, $transport);
    $bot->dispatch(['message' => ['chat' => ['id' => 1122], 'from' => ['id' => 9876543210], 'text' => $text]]);
}
check($calls[0][1]['reply_markup']['inline_keyboard'][0][0]['callback_data'] === 'help', 'Start should display a Help button.');
check($calls[1][1]['text'] === 'You said: &lt;markup&gt;', 'Echo should escape HTML.');
foreach (['help', 'delete'] as $data) {
    $bot->dispatch(['callback_query' => ['id' => 'query', 'data' => $data, 'message' => ['chat' => ['id' => 1122]]]]);
}
check(count($calls) === 4 && $calls[2][0] === 'answerCallbackQuery', 'Callbacks should only be acknowledged.');
check($calls[3][1]['text'] === 'Unknown button.', 'Unexpected callback data should be rejected.');
$db = new PDO('sqlite:' . $path);
check($db->query('SELECT user_id FROM users')->fetchAll(PDO::FETCH_COLUMN) === [9876543210], 'Repeat users should be stored once.');
check($db->query('SELECT version FROM schema_migrations')->fetchAll(PDO::FETCH_COLUMN) === [1], 'Migration should run once.');
unset($bot, $db);
unlink($path);
rmdir($directory);
echo "PHP starter tests passed.\n";

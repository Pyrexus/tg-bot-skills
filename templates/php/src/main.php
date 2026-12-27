<?php
declare(strict_types=1);
require __DIR__ . '/Bot.php';
$token = getenv('BOT_TOKEN') ?: '';
try {
    (new Bot($token))->poll();
} catch (Throwable) {
    fwrite(STDERR, "Bot startup failed. Check BOT_TOKEN, PHP extensions, and database permissions.\n");
    exit(1);
}

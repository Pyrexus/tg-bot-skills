# Starter templates

The planner can select only the routes listed below. Check each folder's README for its exact feature scope and local test commands. Starter directories share safe foundations, but they do not have feature parity.

| Route | Runtime and deployment | API approach | Storage example |
|---|---|---|---|
| `python/` | Python 3.12+, VPS/container, long polling | Direct Bot API over HTTPS | SQLite; optional fruit pickup example |
| `python-client/` | Python 3.12+, VPS/container, MTProto session | Telethon 1.46.0 | SQLite |
| `go/` | Go 1.24+, VPS/container, long polling | `go-telegram/bot` | SQLite |
| `rust/` | Rust 1.89+, VPS/container, long polling | `teloxide` | SQLite |
| `java/` | Java 17+, VPS/container, long polling | Java `HttpClient` and direct Bot API | SQLite |
| `kotlin/` | Kotlin/JVM 17+, VPS/container, long polling | JVM `HttpClient` and direct Bot API | SQLite |
| `csharp/` | .NET 10, VPS/container, long polling | .NET `HttpClient` and direct Bot API | SQLite |
| `cpp/` | C++20, VPS/container, long polling | libcurl and direct Bot API | SQLite |
| `php/` | PHP 8.2+, VPS/container, long polling | cURL and direct Bot API | SQLite |
| `ruby/` | Ruby 3.2+, VPS/container, long polling | `Net::HTTP` and direct Bot API | SQLite |
| `typescript-cloudflare/` | TypeScript, Cloudflare Worker webhook | grammY | D1 |
| `telegram-serverless/` | Native JavaScript in Telegram Serverless | Platform SDK and direct Bot API methods | Platform SQL, KV, cache |

GitHub workflow definitions cover the listed starter families. A workflow definition is not evidence that the latest hosted run passed. Local offline results and current hosted results are recorded in `ROADMAP.md` and the final release report. Do not make live Telegram claims from unit-test results.

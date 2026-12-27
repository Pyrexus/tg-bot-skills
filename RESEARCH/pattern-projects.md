# Maintained project patterns

Reviewed **2026-12-27**. Use these repositories as architecture and API-learning references. Check their default branch, recent releases or commits, documented Bot API level, and license again when a specific feature is requested. Read source only as needed and write a fresh implementation against current official Telegram and provider documentation.

## Cross-type reference set

| Repository | Useful examples | License evidence | Limits |
|---|---|---|---|
| [grammY examples](https://github.com/grammyjs/examples) | Nested menus, menu conversations, sessions, media menus, scaling and webhook setups. Useful for button-driven bots, simple game menus, onboarding flows, and runtime structure. | Repository marks MIT. | In-memory session examples are illustrative and are not durable production storage. No production shop, payment, moderation, or RPG is provided. |
| [python-telegram-bot examples](https://github.com/python-telegram-bot/python-telegram-bot/tree/master/examples) | Conversations, inline queries, keyboards, media, and payment API usage. The repository says its example code is public domain. | Examples carry CC0 notices. Check the library license separately before depending on or redistributing library code. | Payment examples demonstrate API usage. They do not establish a complete fulfillment, refund, or reconciliation system. |
| [Telegram.Bot examples](https://github.com/TelegramBots/Telegram.Bot.Examples) | Inline queries, webhook hosting, serverless examples, an @DurgerKingBot clone, and a community spam-protection bot. | Repository marks MIT. | The README says examples use .NET 6 or 8 and labels some projects legacy or unsupported. Check each project's runtime support before reuse. |

Coverage across these repositories is uneven, and this review did not qualify a maintained, clearly licensed reference set for complete commerce fulfillment, AI provider policy, RPG/game state, secure file transfer, moderation operations, or click-fraud-resistant engagement. The following mappings start the search for relevant examples. They do not establish that a feature is already supported.

| Request type | Start with these patterns | Additional evidence required before implementation |
|---|---|---|
| Shop or marketplace | PTB payment examples, Telegram.Bot DurgerKing clone, grammY nested menus | Telegram Stars rules for digital goods; current payment-provider docs for physical goods; order idempotency, verified payment, fulfillment, refund and reconciliation behavior |
| AI chatbot | grammY conversations and sessions for UI/state boundaries | Current official provider API and data-retention docs, rate/cost controls, cancellation, and a provider-specific tested adapter |
| Game or RPG | grammY menu and callback examples; PTB conversation examples | Durable authoritative state, concurrency and turn idempotency, user authorization, restart behavior, and auditable randomness where required |
| Moderation and administration | Telegram.Bot's linked spam-protection sample and PTB handler patterns | Current permissions, privacy mode, anonymous-admin behavior, rate limits, audit trail, and appeal/undo policy |
| File transfer | grammY media menu and Bot API method examples | Current media limits, file-type validation, storage and retention, path safety, malware-scanning capability, and authorization |
| Button or click-driven bot | grammY nested menus and menu conversations; PTB callback-query examples | Current callback payload limits, server-side state validation, idempotency, and a prohibition on fake engagement or click fraud |

## Per-request research procedure

1. Search for two or three maintained projects that implement the requested logic, not merely the same language wrapper. Prefer official examples, projects with current commits or releases, and a clear license.
2. Inspect the relevant files, tests, release notes, and license. Record what was actually examined and its date in the generated project's README or research notes when it materially informed the design.
3. Separate reusable design observations from copied source. Do not copy code, distinctive presentation, secrets, or stale Bot API calls. Preserve required attribution and license notices if any source is reused.
4. If no suitable references exist, record that limitation. Use official Telegram and provider docs, the selected library's source and releases, and local tests instead of presenting an unverified repository as a model.

## Sources checked

- Telegram's [official Bot API samples](https://core.telegram.org/bots/samples), feature documentation, and current Bot API reference remain authoritative for Telegram behavior.
- The current repository pages and their license/readme contents were checked on the review date above. Repository activity and support can change, so recheck before relying on them.

# Client API research

Reviewed **2026-12-27** from Telegram's MTProto, schema, API-ID, and TDLib documentation.

## MTProto

MTProto is Telegram's client protocol. The schema is versioned by numbered TL layers, so client projects must record the layer from their generated schema or release rather than borrowing the Bot API version. The refresh workflow stores the official schema URL and the observed layer in the client matrix.

Client projects need an `api_id` and `api_hash` obtained for the application. Login may require phone number, code, two-step verification, and a durable session. Session strings are secrets and are never committed.

The builder treats flood waits, migration errors, auth-key errors, DC changes, and reconnects as first-class error paths. It refuses spam, mass-adding, scraping private data, fake engagement, and other account-abuse requests. Telegram monitors unofficial clients and can permanently ban accounts for flooding or abuse.

## TDLib

TDLib is Telegram's official cross-platform asynchronous client library. It handles networking, encryption, local storage, and ordered updates. It exposes C/C++ APIs with bindings for other languages. A generated client project must still document native build requirements and persistent database/session locations.

## Selection rules

- Bot API request, commands, keyboards, payments, and webhook events use a Bot API library or the raw HTTPS API.
- User-account automation, dialogs, MTProto updates, and client-only features use a client library such as Telethon/Kurigram, GramJS/mtcute, gotd/td, grammers, TDLib, WTelegramClient, or MadelineProto.
- A user-account project that requires long-running sessions or media processing must use a VPS or container.
- A bot request that can be expressed through Bot API should not be upgraded to a user account merely to gain convenience.

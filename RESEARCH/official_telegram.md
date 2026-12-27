# Official Telegram Bot API research

Reviewed **2026-12-27** from Telegram's primary documentation.

## Current version

The official changelog lists **Bot API 10.5**, released **November 22, 2026**. The 10.5 changes include `setMySettings`, new callback-query modes, private-topic sidebar settings, `BotFullInfo` as the `getMe` result, bot invitation support, and the breaking replacement of `text` with `blocks` in expandable rich quotations.

Bot API 10.4, released **November 9, 2026**, adds HTML widgets and widget query updates. Production widgets are restricted to private chats and protected content according to the official changelog.

## Transport and updates

- Requests use HTTPS at `https://api.telegram.org/bot<token>/METHOD_NAME`.
- JSON, URL-encoded, and multipart requests are supported. File uploads use multipart.
- `getUpdates` and webhooks are mutually exclusive. Telegram retains updates for no longer than 24 hours.
- Webhook handlers must validate the secret token, return quickly, and enqueue heavy work outside the request where the target runtime requires it.
- The local Bot API server is an optional deployment for large files, local paths, larger uploads, and expanded webhook settings.

## Media transport limits

For current method-specific details, check the [Bot API](https://core.telegram.org/bots/api) before each build. The cloud Bot API allows `getFile` downloads up to 20 MB. Multipart uploads allow photos up to 10 MB and other files up to 50 MB. Sending by URL allows photos up to 5 MB and other files up to 20 MB. Reusing a Telegram `file_id` has no file-size limit. A local Bot API server allows unlimited downloads and uploads up to 2000 MB, accepts local paths, and enables additional webhook settings. `sendMediaGroup` accepts 2–10 items. Audio and document album items must each be grouped with the same media type. `sendVideoNote` supports notes up to one minute and does not support URL-based sending.

These limits apply to the methods and transport described by the current docs. They do not guarantee that a recipient client can display every media format or size. See [`references/media.md`](../references/media.md) for send-method inference and fallback choices.

## Rich messages and formatting

Rich messages are structured blocks sent with `sendRichMessage`. Current limits are 32,768 UTF-8 characters, 500 blocks including nested items, 16 nesting levels, 50 media attachments, and 20 table columns. The documented block families include text, headings, lists, tables, quotations, collapsible sections, footnotes, formulas, media, and button rows. The builder must preserve a fallback path using HTML, MarkdownV2, or explicit `MessageEntity` objects. Generated code validates limits before sending and downgrades unsupported blocks per client/library capability.

Button styles are `primary`, `success`, `danger`, and `link`. The `link` style applies only to callback buttons. The builder uses semantic colors consistently. Confirmation and purchase actions use success, destructive actions use danger, and neutral actions use primary.

The builder supports three UI modes selected during intake.

1. Classic formatting with HTML, MarkdownV2, or entities.
2. Rich blocks and rich-message buttons where the selected client and library support them.
3. Hybrid output with rich blocks first and a safe classic fallback.

## Ephemeral replies and streaming

Ephemeral replies can target `receiver_user_id` or a callback-query action. A callback-linked ephemeral response has a short eligibility window and is scoped to the client application. Delivery is not guaranteed when the recipient is offline. A bot must still answer callback queries. The builder therefore treats ephemeral delivery as best-effort and supplies a normal fallback for important state.

The current API also documents streaming drafts and the `stopped_message_generation` update. A streamed draft is a temporary preview, while the final complete message must be sent with `sendRichMessage` to persist it. Streaming is selected only when the runtime can keep the request alive or use a queue and draft loop safely.

## Premium custom emoji

Premium custom emoji IDs are configuration data. The builder never invents IDs. The Bot API changelog documents custom emoji in direct messages to private chats, groups, and supergroups when the bot owner has Telegram Premium. It also documents custom emoji button icons for bots that purchased additional usernames on Fragment, with the direct-chat/group/supergroup Premium condition applying as an alternative. The generator stores each configured ID next to a normal Unicode fallback and checks the applicable context before use. When a custom emoji cannot render, the fallback is sent without failing the handler.

## Payments and safety

Digital goods use Telegram Stars according to the current Bot API payment documentation. Generated bots validate callback data, webhook secrets, admin privileges, and payment payloads. Tokens, API IDs, API hashes, session strings, and private keys stay in environment variables or a secret manager.

## Refresh model

`scripts/generate_bot_api_matrix.py` follows the official Markdown index and changelog. It records methods, types, update fields, source URLs, and version evidence. Fields whose introduction cannot be resolved from changelog links are marked explicitly rather than guessed.

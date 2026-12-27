# Rich messages reference

Use the official rich-message specification and `RESEARCH/official_telegram.md` as the source of truth. Rich output is preferred when supported by the selected library. Classic HTML, MarkdownV2, and entities remain the fallback.

Support inline keyboards, reply keyboards, and rich-message buttons. Use the documented rich button styles `primary`, `success`, `danger`, and `link`. `link` is reserved for the callback-button cases Telegram permits.

Store custom emoji IDs in configuration and always pair them with ordinary Unicode fallbacks. Never invent an ID. Degrade when the owner's Premium status or chat rules do not permit custom emoji.

Before sending rich content, validate UTF-8 length, block count, nesting depth, media attachment count, table dimensions, and any method-specific limit. If the library cannot encode a block, use the classic fallback or a raw Bot API request. Important state must not exist only in an ephemeral reply.

Callback-linked ephemeral replies are a short-lived interaction path. Answer the callback query as required, send the ephemeral follow-up with its callback query ID, and keep important outcomes in a normal durable message or application state. Treat delivery as best-effort and keep handlers short enough to stay inside the API eligibility window.

For generated streaming, treat `sendMessageDraft` updates as temporary previews and send the completed response with a normal message method so it persists. Bot API 10.5 reports an explicit stop request with `Update.stopped_message_generation`. Include that update type in `allowed_updates` when specifying the list. Connect it to a cancellation token for the matching active generation, stop provider work promptly, and define whether the latest partial text should remain or be discarded. Keep cancellation state scoped by chat and draft. The starter `/stream` commands use fixed finite demo text and do not claim to implement provider cancellation.

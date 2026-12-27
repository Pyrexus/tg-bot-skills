# Rich messages reference

Use the official rich-message specification and `RESEARCH/official_telegram.md` as the source of truth. Rich output is preferred when supported by the selected library. Classic HTML, MarkdownV2, and entities remain the fallback.

## Button selection

Choose a keyboard from the action the user needs. Inline keyboards stay attached to a message and callback actions do not send the button label as a user message. Reply keyboards provide persistent input shortcuts or request Telegram-managed user data. Rich-message buttons are embedded in rich blocks. Verify the selected wrapper's support, and use a raw Bot API call when it lacks a needed current type.

| Surface | Button types and use |
|---|---|
| Inline keyboard | `url` opens an HTTP or `tg://` link; `callback_data` sends 1–64 bytes to a callback query; `web_app` opens a Mini App in eligible private chats; `login_url` starts Telegram Login; `switch_inline_query`, `switch_inline_query_current_chat`, and `switch_inline_query_chosen_chat` insert an inline query; `copy_text` copies up to 256 characters; `callback_game` launches a game; `pay` starts invoice payment; `disabled` is inert. Use exactly one type field per button. `callback_game` must be first in the first row. `pay` must be first in the first row of an invoice message. |
| Reply keyboard | A text button sends its label; `request_contact`, `request_location`, and `request_poll` request user input; `request_users` and `request_chat` open a chooser and return a service update; `request_managed_bot` creates and shares a managed bot when the feature is enabled; `web_app` launches an app in an eligible private chat. Many request buttons are private-chat-only. `request_managed_bot` requires bot-management capability. |
| Rich message | Use `url`, `callback_data`, `web_app`, `login_url`, the three inline-query variants, `copy_text`, or `disabled` where supported by the current rich-message specification. Building a Mini App remains outside v1 even though its launch button is covered. |

For Bot API keyboard buttons, current visual styles are `primary` (blue), `success` (green), and `danger` (red). When omitted, Telegram clients choose a style. Rich-message callback buttons may also use `link` where Telegram permits it. The `style` field does not select a button action type. Custom emoji icons are separate from both style and action type.

Reply keyboard controls also include persistent, resize, one-time, selective, and input placeholder settings. `ReplyKeyboardRemove` removes the keyboard. `ForceReply` requests a reply. These controls are not buttons. Chat menu buttons and buttons attached to inline-query results are separate API surfaces. Look them up only when the request needs them.

Never assume a requested button type is supported by every client, chat, message context, API wrapper, or ephemeral reply. Check the current official method/type constraints and test a valid payload for the selected route. Keep callback data opaque and compact, validate it against server-side state, check actor permissions, and acknowledge every callback.

Store custom emoji IDs in configuration and always pair them with ordinary Unicode fallbacks. Never invent an ID. Degrade when the owner's Premium status or chat rules do not permit custom emoji.

Before sending rich content, validate UTF-8 length, block count, nesting depth, media attachment count, table dimensions, and any method-specific limit. If the library cannot encode a block, use the classic fallback or a raw Bot API request. Important state must not exist only in an ephemeral reply.

Callback-linked ephemeral replies are a short-lived interaction path. Answer the callback query as required, send the ephemeral follow-up with its callback query ID, and keep important outcomes in a normal durable message or application state. Treat delivery as best-effort and keep handlers short enough to stay inside the API eligibility window.

For generated streaming, treat `sendMessageDraft` updates as temporary previews and send the completed response with a normal message method so it persists. Bot API 10.5 reports an explicit stop request with `Update.stopped_message_generation`. Include that update type in `allowed_updates` when specifying the list. Connect it to a cancellation token for the matching active generation, stop provider work promptly, and define whether the latest partial text should remain or be discarded. Keep cancellation state scoped by chat and draft. The starter `/stream` commands use fixed finite demo text and do not claim to implement provider cancellation.

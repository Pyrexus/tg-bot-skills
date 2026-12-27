# Decision engine reference

## Intake record

Normalize the user's request into this record before generating code.

```json
{
  "intent": "",
  "audience": "",
  "api_type": "bot_api | client_api | unresolved",
  "features": [],
  "hosting": "vps | container | cloudflare_workers | telegram_serverless | managed_function | unresolved",
  "language_preference": "",
  "formatting": "rich | classic | hybrid",
  "premium_owner": "yes | no | unknown",
  "database": "none | sqlite | managed_sql | kv | object_store | unknown",
  "payments": "none | stars | external | unknown",
  "admin_features": [],
  "ui_language": "",
  "assumptions": [],
  "blockers": []
}
```

## Routing rules

- Choose Bot API unless the user explicitly needs a user account, client-only data, dialog history, or MTProto behavior.
- Choose a long-running host for PDFs, media processing, scheduled jobs, queues, long polling, or client sessions.
- Choose grammY on Cloudflare Workers for light TypeScript webhook work when the user has no VPS and the feature set fits Workers.
- Choose plain JavaScript on Telegram Serverless only when the project uses the documented platform SDK and no unsupported npm, filesystem, timer, or arbitrary-network dependency.
- Prefer a maintained library with evidence for the required Bot API version. If the evidence is missing, select a raw-request implementation or clearly label the gap.
- Select SQLite for small single-instance bots, managed SQL for concurrent production state, KV for small ephemeral settings, and object storage for files.
- Use Stars for Telegram digital goods. Do not treat external payment details as trusted until verified server-side.

## Question policy

Ask about hosting, API type, formatting, Premium custom emoji, database, payments, admin features, and UI language only when the first message did not answer them. Put the recommended default first and keep the round short.

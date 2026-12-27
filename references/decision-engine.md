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
  "database": "none | sqlite | postgresql | d1 | telegram_serverless_db | key_value | object_store | document_db | unknown",
  "payments": "none | stars | external | unknown",
  "admin_features": [],
  "ui_language": "",
  "assumptions": [],
  "blockers": []
}
```

## Routing rules

- Choose Bot API unless the user explicitly needs a user account, client-only data, dialog history, or MTProto behavior.
- Choose a long-running host for PDFs, media processing, queues, long polling, or client sessions. A scheduled task can use Telegram Serverless only when its bounded runtime and at-most-once/no-automatic-retry behavior meet the request. Otherwise use a VPS/container or a retry-capable queue.
- Choose grammY on Cloudflare Workers for light TypeScript webhook work when the user has no VPS and the feature set fits Workers.
- Choose plain JavaScript on Telegram Serverless only when the project uses the documented platform SDK and no unsupported npm, filesystem, timer, or arbitrary-network dependency.
- Prefer a maintained library with evidence for the required Bot API version. If the evidence is missing, select a raw-request implementation or clearly label the gap.
- Select storage automatically from `references/database-selection.md`. Use SQLite for a small single-process deployment, PostgreSQL for concurrent production business state, D1 for relational state in a Cloudflare Worker, Telegram Serverless SQL for relational state in that runtime, KV for small keyed values, cache/Redis for disposable or expiring values, and object storage for files. Explain backups, migrations, concurrency, and upgrade triggers.
- Use Stars for Telegram digital goods. Do not treat external payment details as trusted until verified server-side.

## Question policy

Ask about hosting, API type, formatting, Premium custom emoji, payments, admin features, and UI language only when the first message did not answer them. Do not ask the user to choose a database by default. Ask about a database only when an existing provider, compliance/region requirement, or major cost/operations decision changes the build. Put the recommended default first and keep the round short.

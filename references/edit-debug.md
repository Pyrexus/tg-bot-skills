# Edit and debug an existing Telegram bot

Use this path when the user asks to add a feature, repair a stopped bot, upgrade an API/library, or deploy an existing project. Work in the user's current repository. Do not copy a starter over it or replace its package manager, framework, database, deployment, or working behavior without a concrete reason.

## Add or change a feature

1. Inspect the project tree, `README`, dependency manifest and lockfile, environment examples, deployment files, tests, and applicable `AGENTS.md` instructions.
2. Identify the request as a small change or a broader feature. Map its handlers, callbacks, storage, scheduled work, permissions, environment variables, and tests before editing.
3. Search the feature index, then check current official Telegram documentation and current upstream docs/releases for the project's existing library. Preserve pinned dependencies unless an upgrade is needed for the requested feature. If the wrapper lacks a method, prefer a tested raw Bot API boundary compatible with the project.
4. Add the smallest coherent change that preserves existing behavior. Add migrations rather than rewriting persisted state. Add `.env.example` entries and keep `.env` ignored. Never expose or copy credentials from local files into chat, logs, patches, or commits.
5. Run the narrow regression test first, then relevant broader test/build/lint and secret scan. Report any local configuration, database, provider account, or live Telegram step still needed.

For “add payments,” distinguish digital goods from physical goods and services. Digital goods use Stars. For external checkout, choose a provider only from user context or a necessary product question, verify provider notifications server-side, and implement idempotency and durable payment state. Never treat a button click or browser redirect as proof of payment.

## Debug a stopped or failing bot

Ask for the exact error, recent change, host, and relevant redacted logs only if those details are not available and would change the diagnosis. Warn the user to remove tokens, API keys, session strings, phone numbers, and private customer content before sharing logs.

Check, in this order when relevant:

- Whether the process or function is running, restarting, or failing its health check.
- The actual exception and traceback, with secrets redacted.
- Whether polling or webhook mode matches the configured host. `getUpdates` and a webhook cannot be active together, and duplicate pollers can conflict.
- Whether the BotFather token or webhook secret changed, the token passes `getMe`, and the host secret matches the deployed version.
- Recent dependency or Bot API changes, network/DNS/TLS access, storage permissions, disk space, migrations, and provider status.
- Telegram `retry_after`, webhook HTTP response, queue depth, update offset/deduplication, rate limits, and shutdown/restart handling.

Reproduce with an existing test or minimal mocked update where possible. Fix the cause, add a regression test, and rerun relevant checks. Use a live test token only when the user provides it and authorizes the check. Do not claim a fix from a speculative diagnosis or from a process merely starting.

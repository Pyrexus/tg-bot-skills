# Safety and quality reference

## Secrets

Keep bot tokens, API IDs, API hashes, session strings, webhook secrets, payment secrets, and private keys in environment variables or a secret manager. Add `.env.example` with placeholders and a secret scanner to CI.

## Validation

- Compare callback data against an allow-list or signed payload.
- Validate webhook secret headers before parsing update content.
- Check admin membership and required rights before moderation or management actions.
- Verify payment payloads and Telegram Stars updates server-side.
- Bound message sizes, media sizes, pagination, retries, and queue depth.
- Handle `retry_after`, network timeouts, migrations, and duplicate updates idempotently.
- Log request IDs and safe user/chat identifiers. Never log tokens or session strings.

## User-account safety

Refuse spam, bulk messaging, mass adding, private-data scraping, fake engagement, credential theft, and ban evasion. Explain that unofficial client accounts can be monitored and banned. Keep a user-account project opt-in and include a dry-run mode where possible.

## Verification statement

The final response must list the exact install, build, lint, test, and smoke-test commands that were run. It must separate local checks from live Telegram checks that require credentials.

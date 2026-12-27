# Existing skill review

Reviewed **2026-12-27**.

## `serejaris/telegram-skills`

MIT. Strong modular extraction of rich-message behavior, streaming, widgets, Stars, raw API fallback, and per-job loading. It tracks Bot API changes through 10.5 and is the best reference for decomposing rich-message guidance. Gaps for this project are the missing end-to-end multi-language generator, limited deployment templates and CI, incomplete user-account coverage, and Mini Apps in its scope. We reuse the decomposition pattern and credit the source. We do not copy files wholesale.

## `bisnuray/telegram-craft`

MIT. Strongest architecture reference. It includes `ARCHITECTURE.md`, API coverage, live-test planning, references, scripts, tests, evals, quality gates, security checks, and verification levels. Its snapshot predates the current 10.5 research, and it does not provide a complete Go/Rust/Java/Kotlin/C#/PHP/Ruby template set. Mini Apps are in scope there, while they are v2 here. We adopt the lazy references, refresh scripts, quality gates, and honest verification levels.

## `sazindux/Telegram-bot-API-agent-skill`

Useful for an exhaustive generated method/type matrix and an explicit decision matrix for hosted API, local Bot API, serverless, MTProto, and TDLib. The currentness and license require verification before any code reuse. We use the idea of a generated matrix, not copied prose.

## `sickn33/agentic-awesome-skills`

The Telegram bot builder is a concise, attributed Apache-2.0-derived instruction set. It gives good starter patterns for Telegraf, grammY, Python frameworks, keyboards, Stars, deployment, and basic security. It lacks current version evidence, rich blocks, ephemeral messages, button styles, generated coverage, client API depth, and CI/evals.

## AITMPL enterprise communication builder

This catalog entry mirrors the same high-level builder family and organizes references better than one large prompt. It remains generic, has no current API date, no MTProto decision path, and no testable matrix or update workflow.

## Additional references

`nyxandro/telegram-bot-development-skill` is useful for official-doc fetches and installed-library support detection. `hec-ovi/telegram-bot-skill` demonstrates native Node fetch and deterministic auth patterns. Both are references only and do not replace the multi-language architecture here.

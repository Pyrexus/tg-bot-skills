# Phase handoff

This file is the starting point for the next agent session. It is also kept current while implementation continues.

## Current state

- Repository: `https://github.com/Pyrexus/tg-bot-skills`
- Branch: `main`
- Snapshot date: **2026-12-27**
- Official Bot API snapshot: **10.5**, released **2026-11-22**
- Coverage snapshot: **192 methods, 340 types, 30 update fields**
- Phase 1 research and architecture: complete enough to begin implementation
- Phase 2 implementation: planner, capability checker, Python VPS/container starter, Cloudflare TypeScript starter, and Telegram Serverless JavaScript starter are present
- Current local checks: root suite 33 passed, Python template 16 passed, TypeScript Worker 9 passed, Serverless template 10 passed, research validator passed, secret scan passed, and all nine eval cases passed
- Eval harness includes eight planner cases and one starter-project quality/safety case with repository path containment. It checks Python, TypeScript Worker, and Serverless rich-message size/button validation and keyboard transport evidence.
- All three starters demonstrate inline callbacks, reply keyboards, a structured rich-message button example, and callback-linked ephemeral replies. Local tests cover payload bounds and supported actions. Ephemeral delivery has not been tested live.
- Every planner-selected Bot API and client-API language route now resolves to a capability record. Several library API and rich-block claims remain explicitly unverified, so route validation is not proof of template support.
- The Python SQLite starter has a versioned migration table with an idempotent initial migration, including adoption of an existing users table.
- Secret scan: common Telegram, GitHub, AWS, and private-key patterns with value-redacted findings
- CI covers the same checks, including Python package installation and compile check
- Mini Apps: deferred from v1

## Important decisions

1. The supplied repository name is accepted without another confirmation because the user provided the repository URL directly.
2. The skill uses lazy reference loading. `SKILL.md` is a router, not a full encyclopedia.
3. The Bot API version is verified from Telegram's official changelog. Package version numbers are never treated as Bot API versions.
4. Raw HTTPS Bot API requests are the compatibility escape hatch for lagging wrappers.
5. Heavy work, long polling, scheduled jobs, PDFs, media processing, and MTProto sessions require a long-running host.
6. Cloudflare Workers use webhook-only routing for light event-driven work. Telegram Serverless uses plain JavaScript and its documented sandbox only.
7. Rich messages are preferred where supported, with classic and hybrid fallbacks. Rich button styles are `primary`, `success`, `danger`, and `link`.
8. User-account automation is safety-gated and refuses spam, scraping of private data, mass adding, and abuse.

## Exact next step

Add streaming, payment-flow, persistence, and migration implementation where supported, then add generated-project checks for those features. The current eval suite checks planner decisions and selected starter-project evidence. It does not establish that the templates implement every promised feature, and none of the starters has been deployed against a live bot.

## Known open questions

- Which agent packaging formats should be released first after the core skill is stable.
- Which templates can claim direct 10.5 rich-block support after compile and runtime tests.
- Which live Telegram eval credentials and test chats will be available. No live credentials belong in this repository.
- Whether to ship all lower-priority languages in v1 or mark some as community templates after CI coverage.

## New-chat message

```text
Read HANDOFF.md, ARCHITECTURE.md, ROADMAP.md, SKILL.md, and RESEARCH/README.md in https://github.com/Pyrexus/tg-bot-skills. Continue Phase 2 by expanding the eval harness and validating planner routing across the required cases. Keep the evidence policy, safety rules, raw Bot API fallback, and current Bot API 10.5 snapshot. Commit each meaningful tested milestone and push it to main.
```

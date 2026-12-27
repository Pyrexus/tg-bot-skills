# Roadmap

The roadmap is ordered so each milestone leaves a usable, reviewable repository state.

## Completed work

1. Synchronize the local checkout with `origin/main`.
2. Record the user prompt and requested source links.
3. Review official Telegram Bot API, rich messages, ephemeral replies, streaming, Serverless, MTProto, and TDLib sources.
4. Review the supplied skills and additional references.
5. Add a refreshable Bot API coverage generator and generate the current snapshot.
6. Collect GitHub release, license, push, and commit metadata for the listed libraries.
7. Add architecture, research index, hosting notes, client notes, and the handoff.
8. Add the short `SKILL.md` router and lazy reference files.
9. Implement the deterministic planner, CLI, and hosting/capability validation.
10. Add an initial Python long-polling template for VPS/container deployments.
11. Add an initial grammY webhook template for Cloudflare Workers.
12. Add CI checks for research, planner, Python template install/tests/compile, and TypeScript template install/typecheck/tests.
13. Add focused tests for webhook-secret rejection and preventing request exceptions from exposing Python bot tokens.

## Remaining build milestones

14. Complete and validate library capability records and raw Bot API fallback helpers.
15. Add rich-message blocks, reply-keyboard and rich-button behavior, ephemeral responses, streaming, payment checks, migrations, and feature-specific validation.
16. Add the plain JavaScript Telegram Serverless template, then implement or explicitly defer the remaining language templates with maintenance evidence.
17. Add maintained MTProto and TDLib paths with safe session handling.
18. Add deployment templates for Telegram Serverless and other supported managed platforms.
19. Add an eval harness and run the fruit marketplace, PDF, moderation, streaming, serverless, user-account, and vague-request cases.
20. Run all template CI, test generated projects safely, document live-test prerequisites, and publish a release report.

## Current limits

- The two templates are starter projects. They do not yet implement every feature promised by the generated-project contract.
- There is no plain-JavaScript Telegram Serverless template or complete set of language/client templates yet.
- Rich-message coverage, payments, streaming, migrations, eval automation, fresh-agent testing, and a full release report remain incomplete.
- No template has made a live Telegram request because no bot credentials or test chat were supplied.

## Definition of done

- The coverage matrix has no unexplained gaps against the latest official Bot API snapshot.
- Every supported language has a working, CI-tested template or is explicitly deferred with evidence.
- All evals pass or have a documented external prerequisite.
- A non-coder can install the skill, describe a bot, and receive a deploy-ready project.
- The README names the verified API version and date.
- The final report lists incomplete or untested work.

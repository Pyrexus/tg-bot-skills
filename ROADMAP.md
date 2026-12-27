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
14. Add a plain-JavaScript Telegram Serverless starter with pinned CLI, runtime-boundary checks, offline tests, and CI.
15. Add a deterministic eval runner for the initial eight planner and capability cases.
16. Add tests for eval failure handling and a CI secret scan that never prints token values.
17. Extend evaluations to check starter-project safety, feature documentation, and truthful live-test status. Reject path escapes in project checks.
18. Add regression coverage for blocked plans, unsupported languages, persistent-storage routing, high-risk feature validations, personal-dialog authorization, and invalid CLI gate results.
19. Add tested Python-template support for reply keyboards, rich-message transport and buttons, conservative limit validation, and a capability-selected HTML fallback.

## Remaining build milestones

20. Complete and validate library capability records and raw Bot API fallback helpers.
21. [x] Extend rich-message buttons, reply-keyboard behavior, conservative payload validation, and callback-linked ephemeral replies to all three starters. Remaining feature work includes streaming, payment checks, and starter-specific persistence/migration coverage.
22. Implement or explicitly defer the remaining language templates with maintenance evidence.
23. Add maintained MTProto and TDLib paths with safe session handling.
24. Add deployment templates for other supported managed platforms.
25. Expand evals from starter-project evidence into generated-project quality and fresh-agent testing.
26. Run all template CI, test generated projects safely, document live-test prerequisites, and publish a release report.

## Current limits

- The three templates are starter projects. They do not yet implement every feature promised by the generated-project contract.
- The template set is incomplete. Lower-priority language and client-API templates remain unimplemented.
- Streaming, payment flows, migration coverage outside the Python SQLite starter, additional eval automation, fresh-agent testing, and a full release report remain incomplete. Rich-message examples and conservative validation now exist in all three starters, but exhaustive block-feature parity is not claimed. Ephemeral callback flows are unit-tested only and have not been verified live.
- No template has made a live Telegram request because no bot credentials or test chat were supplied.

## Definition of done

- The coverage matrix has no unexplained gaps against the latest official Bot API snapshot.
- Every supported language has a working, CI-tested template or is explicitly deferred with evidence.
- All evals pass or have a documented external prerequisite.
- A non-coder can install the skill, describe a bot, and receive a deploy-ready project.
- The README names the verified API version and date.
- The final report lists incomplete or untested work.

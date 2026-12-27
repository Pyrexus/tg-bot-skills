# Roadmap

The roadmap is ordered so each milestone leaves a usable, reviewable repository state.

## Completed in this baseline

1. Synchronize the local checkout with `origin/main`.
2. Record the user prompt and requested source links.
3. Review official Telegram Bot API, rich messages, ephemeral replies, streaming, Serverless, MTProto, and TDLib sources.
4. Review the supplied skills and additional references.
5. Add a refreshable Bot API coverage generator and generate the current snapshot.
6. Collect GitHub release, license, push, and commit metadata for the listed libraries.
7. Add architecture, research index, hosting notes, client notes, and the Phase 2 handoff.

## Build milestones

8. Add the short installable `SKILL.md` router and lazy reference documents.
9. Implement the decision engine schema and a deterministic command-line planner.
10. Add library capability records and raw Bot API fallback helpers.
11. Add the Python, TypeScript, JavaScript Serverless, Go, Rust, Java, Kotlin, C#, PHP, and Ruby templates in priority order.
12. Add client API templates for the maintained MTProto and TDLib paths.
13. Add deployment templates for VPS, Docker, Cloudflare Workers, Telegram Serverless, and managed functions.
14. Add shared rich-message, keyboard, ephemeral, streaming, payment, retry, logging, and secret-validation helpers.
15. Add CI for each template and the research refresh workflow.
16. Add eval fixtures and a fresh-agent evaluation harness.
17. Run all safe tests, document live-test prerequisites, and publish a release report.

## Definition of done

- The coverage matrix has no unexplained gaps against the latest official Bot API snapshot.
- Every supported language has a working, CI-tested template or is explicitly deferred with evidence.
- All evals pass or have a documented external prerequisite.
- A non-coder can install the skill, describe a bot, and receive a deploy-ready project.
- The README names the verified API version and date.
- The final report lists incomplete or untested work.

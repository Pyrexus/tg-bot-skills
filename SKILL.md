---
name: telegram-bot-builder
description: Build, test, and deploy Telegram Bot API or client API projects from plain-language requests with current API evidence, safe runtime routing, rich-message fallbacks, and honest verification.
---

# Telegram bot builder

Use this skill when a user asks to create, modify, debug, test, or deploy a Telegram bot or Telegram client-account project.

## Required workflow

1. Read `ARCHITECTURE.md` and `references/decision-engine.md`.
2. Extract requirements from the user's first message. Ask one short round only for choices that change the build. State recommended defaults and assumptions.
3. Select API type, runtime, language, library, storage, and deployment target using the decision engine. Choose a database automatically from the bot's data and runtime. Ask only about a database when the user requires an existing provider, region, compliance rule, or material cost choice. Load only the relevant reference files.
4. Check third-party library support against `RESEARCH/library_matrix.md` and `RESEARCH/bot_api_coverage.md`. For a direct HTTP starter, follow its README and tested API boundary. Use raw HTTPS Bot API requests when the wrapper lacks a required current feature.
5. Run `scripts/check_plan.py` against the planner result. Stop and explain any incompatibility before generating code. A matching directory is only a starter route, so inspect its README and feature coverage before using it.
6. Run `scripts/generate_project.py` to copy the selected starter to a new directory. Then implement the requested behavior in that project. The copier writes the plan and a bot brief. It does not implement arbitrary business features on its own.
7. Implement rich, classic, or hybrid formatting as requested. Include inline keyboards, reply keyboards, rich-message buttons, safe fallbacks, and configured custom emoji fallbacks where relevant.
8. Validate webhook secrets, callback data, admin rights, payment data, retry-after behavior, logging, and rate limits. Refuse account abuse.
9. Run the selected template's install, build, lint, tests, and static secret checks. Never claim a result was tested when it was not run. Confirm the selected template has the needed features and database adapter before saying the generated project is deploy-ready.
10. Report the chosen architecture, assumptions, files created, commands run, deployment steps, and remaining risks in the user's language.

## Reference routing

- Decision and intake: `references/decision-engine.md`
- Database and migration choices: `references/database-selection.md`
- Safety and verification: `references/safety-and-quality.md`
- Rich messages and buttons: `references/rich-messages.md`
- Hosting constraints: `RESEARCH/hosting.md`
- Official API evidence: `RESEARCH/official_telegram.md`
- Client API sessions: `RESEARCH/client_api.md`
- Library support: `RESEARCH/library_matrix.md`

Mini Apps are out of scope for v1. Do not silently generate one.

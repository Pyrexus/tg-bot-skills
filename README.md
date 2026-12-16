# TG Bot Skills

Reusable AI agent skills for building Telegram bots easily, with an installable plugin planned for distribution.

**Status:** Planning only. No bot-building skill or implementation has been created yet. These notes capture the starting point so development can continue later.

## How skills and plugins work

1. **A skill teaches an AI agent a workflow.** Our skill will guide agents through creating, improving, debugging, and running Telegram bots.
2. **A plugin packages capabilities for installation.** It can bundle one or more skills, templates, and optional integrations. Start with a working skill, then package it as a plugin.
3. **Agents discover and load skills when needed.** They identify a relevant available skill, read its instructions, load supporting resources, then write code or run permitted tools. Users can also invoke a skill explicitly, such as `$telegram-bot` in Codex. Installation does not grant extra permissions.
4. **`SKILL.md` is required.** It contains the skill's name and description in YAML front matter, followed by instructions describing when to use it, the workflow, and what a successful result includes.
5. **Supporting resources are optional.** Use `assets/` for working bot starters, `scripts/` for useful setup or validation helpers, and `references/` for focused Telegram and framework guidance. Add files only when they serve the workflow.
6. **The intended workflow:** understand the requested bot, generate the project, add commands and buttons, configure credentials, test it, and explain how to run or deploy it.
7. **The first version should have a focused scope.** Choose the target agent platforms, one language and framework, and a few core features such as commands, buttons, and conversation handling.
8. **Developers need their own bot credentials and runtime.** Obtain a Telegram bot token from `@BotFather`, configure it through local environment variables, and run the generated project on a computer or server. Never publish tokens in templates or commit them to Git. Installing the skill does not host the bot.
9. **An MCP server is optional.** Add one when custom tools or service integrations have a concrete purpose, such as managing deployments. Generating bot projects can use the agent's existing coding tools.
10. **Validate before sharing.** Test realistic bot requests and verify generated projects actually run. Then add plugin metadata, package the skill, and document installation for the chosen platforms.

## Decisions for the next session

- Target agents and platforms: to be decided.
- Language: Python or TypeScript; to be decided.
- Telegram bot framework: to be decided.
- Initial supported bot features and deployment target: to be decided.
- Skill and plugin names: to be decided.

The suggested first milestone is one useful skill, one working starter, clear setup and run instructions, and a realistic end-to-end check.

The intended developer experience is: **install → ask “build a Telegram reminder bot” → receive a working project with setup instructions.**

## References

- [Build skills](https://learn.chatgpt.com/docs/build-skills)
- [Plugin architecture](https://developers.openai.com/plugins/concepts/plugins)
- [Package a plugin](https://developers.openai.com/plugins/build/plugins)

## License

GNU General Public License v3.0. See [LICENSE](LICENSE) for the full text.

# Templates

The current templates are `python/` for long-running VPS/container bots and `typescript-cloudflare/` for light event-driven webhook bots. Both have install, compile/typecheck, and test commands in CI. Every template must document deployment constraints and pass these checks before it is listed as supported in the skill.

The next implementation target is plain JavaScript on Telegram Serverless. Additional languages follow the evidence and CI gates in `ROADMAP.md`.

# Templates

The current templates are `python/` for long-running VPS/container bots, `typescript-cloudflare/` for light event-driven webhook bots, and `telegram-serverless/` for Telegram's plain-JavaScript managed runtime. They have install and automated test commands in CI. The Python and Cloudflare projects also have compile/typecheck checks. Every template must document deployment constraints and pass these checks before it is listed as supported in the skill.

The next implementation targets are missing feature helpers and eval coverage, followed by additional languages. See `ROADMAP.md` for the current sequence.

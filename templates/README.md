# Templates

Language templates are added after the planner and capability records are stable. Every template must install, build, lint, test, and document its deployment target before it is listed as supported in the skill.

The first implementation targets are Python with a VPS/container, TypeScript with grammY on Cloudflare Workers, and plain JavaScript on Telegram Serverless. Additional languages follow the evidence and CI gates in `ROADMAP.md`.

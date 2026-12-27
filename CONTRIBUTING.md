# Contributing

Thanks for improving TG Bot Skills.

## Local setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-research.txt
python -m unittest discover -s tests -v
python scripts/validate_research.py
```

## Research changes

Use Telegram primary documentation for API claims. Run `scripts/refresh_research.ps1` when refreshing official snapshots. Keep access dates, source URLs, and unresolved evidence explicit. Do not infer Bot API support from a package version number.

## Skill changes

Keep `SKILL.md` short and route detailed guidance to `references/`. Add deterministic tests for routing decisions and never commit tokens, API IDs, hashes, session strings, or real user data.

## Commit and pull request expectations

Use a clear message describing one meaningful change. Include the commands you ran and identify any live Telegram checks that were not possible without credentials.

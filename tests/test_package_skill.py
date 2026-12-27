import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from scripts import package_skill as package
from scripts.generate_project import generate


class PackagingTests(unittest.TestCase):
    def test_installed_skill_generates_all_twelve_starters(self):
        prompts = {
            "python": "Sell fruit on a VPS",
            "python-client": "Use my personal account for Saved Messages on a VPS",
            "typescript-cloudflare": "Sell fruit without a VPS",
            "telegram-serverless": "Make a quiz on Telegram Serverless",
            **{folder: f"Build a bot in {language} on my VPS" for folder, language in [
                ("cpp", "C++"), ("csharp", "C#"), ("go", "Go"), ("rust", "Rust"),
                ("java", "Java"), ("kotlin", "Kotlin"), ("php", "PHP"), ("ruby", "Ruby"),
            ]},
        }
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            skill = base / package.NAME
            package.copy_files(skill, package.sources())
            for folder, prompt in prompts.items():
                with self.subTest(folder=folder):
                    output = base / folder
                    # Script imports must resolve from the installed skill, outside the source checkout.
                    command = [sys.executable, "-E", str(skill / "scripts/generate_project.py"), prompt, str(output)]
                    process = subprocess.run(command, cwd=base, capture_output=True, text=True)
                    self.assertEqual(process.returncode, 0, process.stderr + process.stdout)
                    result = json.loads(process.stdout)
                    self.assertEqual(result["template"], "templates/" + folder)
                    paths = {p.relative_to(output) for p in output.rglob("*") if p.is_file()}
                    self.assertEqual(paths, set(package.sources(result["template"])) |
                                     {Path("BOT_SPEC.md"), Path("SKILL_PLAN.json")})
                    for file in ("README.md", ".env.example", ".gitignore"):
                        self.assertIn(Path(file), paths)
                    if folder not in {"typescript-cloudflare", "telegram-serverless"}:
                        self.assertIn(Path("Dockerfile"), paths)

    def test_manifest_matches_the_index(self):
        if not (package.ROOT / ".git").exists():
            self.skipTest("A Git index is required for this maintainer check")
        self.assertEqual([p.as_posix() for p in package.sources()], package.tracked_files())

    def test_reproducible_zip_and_standalone_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            first, second = base / "first.zip", base / "second.zip"
            package.archive(first)
            package.archive(second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with self.assertRaises(FileExistsError):
                package.archive(first)
            with ZipFile(first) as skill:
                self.assertIsNone(skill.testzip())
                skill.extractall(base)
            root = base / package.NAME
            self.assertTrue((root / "SKILL.md").is_file())
            self.assertTrue((root / "references/booking.md").is_file())
            self.assertTrue((root / "references/edit-debug.md").is_file())
            self.assertFalse((root / "prompt.txt").exists())
            for name in [".env", ".dev.vars", "private.session", "bot.sqlite3", "debug.log"]:
                (root / "templates/python" / name).write_text("local data")
            parent = base / "agent skills"
            command = [sys.executable, str(root / "scripts/package_skill.py"), "--install", str(parent)]
            subprocess.run(command, check=True, cwd=tmp, capture_output=True)
            self.assertNotEqual(subprocess.run(command, cwd=tmp, capture_output=True).returncode, 0)
            installed = parent / package.NAME
            self.assertFalse((installed / "templates/python/private.session").exists())
            (installed / "templates/python/private.session").write_text("private")
            bot = base / "my bot"
            answers = base / "answers.json"
            answers.write_text(json.dumps({"hosting": "vps"}))
            subprocess.run([sys.executable, str(installed / "scripts/generate_project.py"),
                            "Sell fruits", str(bot), "--answers", str(answers)], cwd=base,
                           capture_output=True, check=True)
            self.assertTrue((bot / "src/telegram_bot/main.py").is_file())
            self.assertFalse((bot / "private.session").exists())
            self.assertIn("BOT_MODE=marketplace", (bot / ".env.example").read_text())

    def test_fresh_codex_and_claude_plugins_keep_skill_resources(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            codex = base / "codex-plugin"
            claude = base / "claude-plugin"
            marketplace = base / "marketplace"
            package.build_plugin(codex, "codex")
            package.build_plugin(claude, "claude")
            for root, manifest_path in [
                (codex, Path("plugin.json")),
                (claude, Path(".claude-plugin/plugin.json")),
            ]:
                with self.subTest(root=root.name):
                    manifest = json.loads((root / manifest_path).read_text(encoding="utf-8"))
                    self.assertEqual(manifest["name"], package.NAME)
                    self.assertIn("Codex and Claude Code", (root / "README.md").read_text(encoding="utf-8"))
                    skill = root / "skills" / package.NAME
                    self.assertTrue((skill / "SKILL.md").is_file())
                    self.assertTrue((skill / "references/media.md").is_file())
                    self.assertTrue((skill / "references/booking.md").is_file())
                    self.assertTrue((skill / "references/onboarding.md").is_file())
                    self.assertTrue((skill / "scripts/lookup.py").is_file())
                    run = subprocess.run(
                        [sys.executable, str(skill / "scripts/lookup.py"), "stars", "payment"],
                        cwd=base, capture_output=True, text=True,
                    )
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertIn("references/safety-and-quality.md", run.stdout)
            package.build_codex_marketplace(marketplace)
            catalog = json.loads((marketplace / ".agents/plugins/marketplace.json").read_text())
            entry = catalog["plugins"][0]
            self.assertEqual(entry["source"]["path"], "./plugins/telegram-bot-builder")
            self.assertTrue((marketplace / "plugins/telegram-bot-builder/plugin.json").is_file())

    def test_bad_manifest_entries_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(package, "ROOT", Path(tmp)):
            manifest = Path(tmp) / package.MANIFEST
            manifest.parent.mkdir()
            for name in ["templates/../prompt.txt", "templates/python/.env", "/outside", "templates/missing"]:
                manifest.write_text(name)
                with self.assertRaises(ValueError):
                    package.sources()

    def test_secrets_do_not_reach_output_or_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "bot"
            plan, errors = generate("Use " + "123456:" + "A" * 28, target)
            self.assertEqual(plan, {})
            self.assertTrue(errors)
            self.assertFalse(target.exists())

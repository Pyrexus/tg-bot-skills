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

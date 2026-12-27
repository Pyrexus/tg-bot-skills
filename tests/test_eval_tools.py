from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class EvalToolTests(unittest.TestCase):
    def test_private_ai_profile_respects_an_explicit_provider(self):
        from scripts.generate_project import generate

        with tempfile.TemporaryDirectory() as directory:
            for provider, expected in [("", "ai"), ("using OpenAI", "starter")]:
                bot = Path(directory) / expected
                plan, errors = generate("Build a streaming AI chat bot on my VPS " + provider, bot)
                self.assertFalse(errors)
                self.assertEqual(plan["project"]["mode"], expected)
                if expected == "ai":
                    self.assertIn("BOT_MODE=ai", (bot / ".env.example").read_text())
                else:
                    self.assertIn("ai_chat", plan["project"]["needs_implementation"])

    def test_generated_moderation_mode(self):
        from scripts.generate_project import generate

        with tempfile.TemporaryDirectory() as directory:
            bot = Path(directory) / "group"
            plan, errors = generate("Build a group moderation bot with a VPS", bot)
            self.assertFalse(errors)
            self.assertEqual(plan["project"]["mode"], "moderation")
            self.assertIn("BOT_MODE=moderation", (bot / ".env.example").read_text())
            self.assertTrue((bot / "src/telegram_bot/moderation.py").is_file())

    def test_quiz_request_activates_the_serverless_handlers(self):
        from scripts.generate_project import generate

        with tempfile.TemporaryDirectory() as directory:
            bot = Path(directory) / "quiz"
            plan, errors = generate("Build a trivia quiz on Telegram Serverless", bot)
            self.assertFalse(errors)
            self.assertEqual(plan["project"]["mode"], "quiz")
            self.assertIn('const mode = "quiz"', (bot / "tgcloud/lib/quiz-config.js").read_text(encoding="utf-8"))
            self.assertIn("quiz_progress", (bot / "tgcloud/schema.js").read_text(encoding="utf-8"))

    def test_generated_worker_activates_the_shop_and_reports_provider_gaps(self):
        from scripts.generate_project import generate

        with tempfile.TemporaryDirectory() as directory:
            worker = Path(directory) / "worker"
            plan, errors = generate("Sell fruit with online payments without a VPS", worker)
            self.assertFalse(errors)
            self.assertEqual(json.loads((worker / "wrangler.jsonc").read_text())["vars"]["BOT_MODE"], "marketplace")
            self.assertIn("payments", plan["project"]["needs_implementation"])
            self.assertTrue((worker / "migrations/0003_pickup_orders.sql").exists())
            self.assertIn("cash at pickup", (worker / "BOT_SPEC.md").read_text(encoding="utf-8"))
            unrelated = Path(directory) / "books"
            plan, errors = generate("Build a book shop on my VPS", unrelated)
            self.assertFalse(errors)
            self.assertEqual(plan["project"]["mode"], "starter")
            self.assertIn("marketplace", plan["project"]["needs_implementation"])

    def test_generator_copies_selected_template_and_writes_plan(self):
        from scripts.generate_project import generate
        from scripts.plan_bot import Answers

        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "generated-bot"
            plan, errors = generate("Build a fruit marketplace bot", destination, Answers(hosting="vps"))
            self.assertEqual(errors, [])
            self.assertTrue((destination / "BOT_SPEC.md").is_file())
            self.assertTrue((destination / "SKILL_PLAN.json").is_file())
            self.assertIn("BOT_MODE=marketplace", (destination / ".env.example").read_text(encoding="utf-8"))
            self.assertEqual(plan["template_path"], "templates/python")

    def test_generator_refuses_existing_output(self):
        from scripts.generate_project import generate
        from scripts.plan_bot import Answers

        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "existing"
            destination.mkdir()
            marker = destination / "keep.txt"
            marker.write_text("preserve", encoding="utf-8")
            _, errors = generate("Build a simple bot", destination, Answers(hosting="vps"))
            self.assertIn("Output path already exists", errors[0])
            self.assertEqual(marker.read_text(encoding="utf-8"), "preserve")

    def test_generator_refuses_destination_inside_skill_repository(self):
        from scripts.generate_project import generate
        from scripts.plan_bot import Answers

        destination = ROOT / "tests" / "must-not-generate-here"
        _, errors = generate("Build a simple bot", destination, Answers(hosting="vps"))
        self.assertIn("outside the skill repository", errors[0])

    def test_generator_cli_accepts_utf8_bom_answers_file(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            destination = base / "marketplace"
            answer_path = base / "answers.json"
            answer_path.write_text(
                json.dumps({"hosting": "vps", "language": "python", "api_type": "bot_api", "payments": "no"}),
                encoding="utf-8-sig",
            )
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "generate_project.py"),
                 "Build a fruit marketplace", str(destination), "--answers", str(answer_path)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("BOT_MODE=marketplace", (destination / ".env.example").read_text(encoding="utf-8"))

    def test_required_eval_cases_pass(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "run_evals.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertRegex(result.stdout, r"\d+/\d+ eval cases passed")
        self.assertIn("service-booking-with-deposit", result.stdout)
        self.assertIn("native-scheduled-reminder", result.stdout)

    def test_unknown_answers_fail_with_clear_message(self):
        case = [{"id": "invalid-answer", "request": "small bot", "answers": {"typo": "value"}, "expected": {}}]
        with tempfile.TemporaryDirectory() as directory:
            case_path = Path(directory) / "cases.json"
            case_path.write_text(json.dumps(case), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "run_evals.py"), "--cases", str(case_path)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("unknown answer fields", result.stdout)

    def test_project_quality_checks_report_missing_evidence(self):
        case = [{
            "id": "missing-quality-evidence",
            "request": "small bot",
            "answers": {},
            "expected": {"project_checks": [{"file": "SKILL.md", "contains": ["definitely absent invariant"]}]},
        }]
        with tempfile.TemporaryDirectory() as directory:
            case_path = Path(directory) / "cases.json"
            case_path.write_text(json.dumps(case), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "run_evals.py"), "--cases", str(case_path)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing required evidence", result.stdout)

    def test_project_quality_checks_reject_paths_outside_repository(self):
        case = [{
            "id": "path-escape",
            "request": "small bot",
            "answers": {},
            "expected": {"project_checks": [{"file": "../outside.txt", "contains": []}]},
        }]
        with tempfile.TemporaryDirectory() as directory:
            case_path = Path(directory) / "cases.json"
            case_path.write_text(json.dumps(case), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "run_evals.py"), "--cases", str(case_path)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("path must stay inside the repository", result.stdout)


class SecretScanTests(unittest.TestCase):
    def test_clean_tree_passes_and_synthetic_token_is_flagged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "clean.md").write_text("No credentials here.\n", encoding="utf-8")
            clean = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_secrets.py"), "--root", str(root)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)

            token = "123456" + ":" + ("A" * 24)
            (root / "clean.md").write_text(f"BOT_TOKEN={token}\n", encoding="utf-8")
            flagged = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_secrets.py"), "--root", str(root)],
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(flagged.returncode, 1)
        self.assertIn("possible Telegram bot token", flagged.stdout)
        self.assertNotIn(token, flagged.stdout)

    def test_local_codex_session_exports_are_excluded_from_scan(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", str(root)], capture_output=True, check=True)
            (root / ".gitignore").write_text("codex-session-*.md\n", encoding="utf-8")
            session = root / "codex-session-local.md"
            token = "123456" + ":" + ("A" * 24)
            session.write_text(f"Captured test output {token}\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_secrets.py"), "--root", str(root)],
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()

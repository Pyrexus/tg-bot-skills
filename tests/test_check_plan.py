import unittest
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from scripts.check_plan import plan_is_valid, validate_plan
from scripts.plan_bot import Answers, build_plan


class CapabilityCheckerTests(unittest.TestCase):
    def test_valid_vps_plan(self):
        plan = build_plan("Build a marketplace bot to sell fruit", Answers(hosting="vps"))
        self.assertEqual(validate_plan(plan.__dict__), [])

    def test_no_vps_pdf_reports_incompatibility(self):
        plan = build_plan("Create PDF invoices", Answers(hosting="no VPS"))
        errors = validate_plan(plan.__dict__)
        self.assertTrue(any("pdf" in item.lower() for item in errors))

    def test_client_library_mode_matches(self):
        plan = build_plan("Read my personal account dialogs", Answers(hosting="vps", language="python"))
        self.assertEqual(validate_plan(plan.__dict__), [])

    def test_all_recorded_language_library_routes_have_capability_records(self):
        bot_languages = ["python", "typescript", "javascript", "go", "rust", "c++", "java", "kotlin", "c#", "php", "ruby"]
        client_languages = ["python", "typescript", "javascript", "go", "rust", "c++", "java", "kotlin", "c#", "php"]
        for language in bot_languages:
            with self.subTest(api_type="bot_api", language=language):
                plan = build_plan("Build a Telegram bot", Answers(hosting="vps", language=language))
                self.assertEqual(validate_plan(plan.__dict__), [])
        for language in client_languages:
            with self.subTest(api_type="client_api", language=language):
                plan = build_plan(
                    "Automate my personal account to read dialogs",
                    Answers(hosting="vps", language=language, api_type="client_api"),
                )
                self.assertEqual(validate_plan(plan.__dict__), [])

    def test_blocked_plan_is_not_valid(self):
        plan = build_plan("Create PDF invoices", Answers(hosting="no VPS"))
        self.assertFalse(plan_is_valid(plan.__dict__))

    def test_checker_cli_returns_failure_for_blocked_plan(self):
        plan = build_plan("Create PDF invoices", Answers(hosting="no VPS"))
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.json"
            path.write_text(json.dumps(plan.__dict__), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(root / "scripts" / "check_plan.py"), str(path)],
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_worker_rejects_local_sqlite(self):
        plan = build_plan("Build a quiz bot", Answers(hosting="Cloudflare Workers", database="sqlite"))
        plan.storage = "sqlite"
        self.assertTrue(any("not supported" in item for item in validate_plan(plan.__dict__)))

    def test_worker_rust_and_serverless_typescript_are_blocked(self):
        worker = build_plan("Build a quiz bot", Answers(hosting="Cloudflare Workers", language="rust"))
        serverless = build_plan("Build a quiz bot", Answers(hosting="Telegram Serverless", language="typescript"))
        self.assertFalse(plan_is_valid(worker.__dict__))
        self.assertFalse(plan_is_valid(serverless.__dict__))

    def test_serverless_blocks_long_polling_and_scheduled_jobs(self):
        polling = build_plan("Build a long polling bot", Answers(hosting="Telegram Serverless", language="javascript"))
        scheduled = build_plan("Run scheduled jobs for a bot", Answers(hosting="Telegram Serverless", language="javascript"))
        self.assertFalse(plan_is_valid(polling.__dict__))
        self.assertFalse(plan_is_valid(scheduled.__dict__))

    def test_feature_validation_requirements_cannot_be_omitted(self):
        payments = build_plan("Sell subscriptions and accept payments", Answers(hosting="vps"))
        payments.validation_requirements.remove("payment_payloads_server_verified")
        moderation = build_plan("Create a group moderation bot", Answers(hosting="vps"))
        moderation.validation_requirements.remove("admin_rights_checked")
        rich = build_plan("Create a rich message bot", Answers(hosting="vps"))
        rich.validation_requirements.remove("classic_fallback_defined")
        self.assertTrue(validate_plan(payments.__dict__))
        self.assertTrue(validate_plan(moderation.__dict__))
        self.assertTrue(validate_plan(rich.__dict__))

    def test_checker_rejects_unknown_feature(self):
        plan = build_plan("Build a basic bot", Answers(hosting="vps"))
        plan.features.append("imaginary_feature")
        self.assertTrue(any("No capability rule" in item for item in validate_plan(plan.__dict__)))

    def test_quiz_state_can_be_explicitly_expiring(self):
        plan = build_plan("Create a quiz bot", Answers(hosting="vps"))
        plan.storage = "none"
        self.assertEqual(validate_plan(plan.__dict__), [])


if __name__ == "__main__":
    unittest.main()

import unittest

from scripts.plan_bot import Answers, build_plan


class PlannerTests(unittest.TestCase):
    def test_light_no_vps_uses_cloudflare(self):
        plan = build_plan("Build a quiz bot with buttons", Answers(hosting="no VPS"))
        self.assertEqual(plan.api_type, "bot_api")
        self.assertEqual(plan.runtime, "event_driven")
        self.assertEqual(plan.deploy_target, "cloudflare_workers")
        self.assertEqual(plan.language, "typescript")
        self.assertEqual(plan.library, "grammY")
        self.assertFalse(plan.blockers)

    def test_pdf_without_vps_is_blocked(self):
        plan = build_plan("Make a bot that creates PDF invoices", Answers(hosting="no VPS"))
        self.assertEqual(plan.runtime, "long_running")
        self.assertTrue(plan.blockers)
        self.assertIn("VPS/container", plan.blockers[0])

    def test_client_account_routes_to_mtproto(self):
        plan = build_plan("Automate my personal account to read dialogs", Answers(language="python", hosting="vps"))
        self.assertEqual(plan.api_type, "client_api")
        self.assertEqual(plan.library, "Kurigram (MTProto)")
        self.assertIn("mtproto_session", plan.features)

    def test_marketplace_defaults_to_storage_and_stars(self):
        plan = build_plan("Build a marketplace bot to sell my fruits and accept payments", Answers(hosting="vps"))
        self.assertEqual(plan.storage, "sqlite")
        self.assertIn("payments", plan.features)
        self.assertTrue(any("Stars" in item for item in plan.assumptions))

    def test_serverless_plain_js(self):
        plan = build_plan("Create a small quiz bot", Answers(hosting="telegram serverless", language="javascript"))
        self.assertEqual(plan.deploy_target, "telegram_serverless")
        self.assertIn("plain JavaScript", plan.library)


if __name__ == "__main__":
    unittest.main()

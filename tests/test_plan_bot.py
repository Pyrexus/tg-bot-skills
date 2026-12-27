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

    def test_serverless_alias_does_not_block_heavy_work_quietly(self):
        plan = build_plan("Create a bot that produces PDFs", Answers(hosting="serverless", language="javascript"))
        self.assertEqual(plan.runtime, "long_running")
        self.assertEqual(plan.deploy_target, "telegram_serverless")
        self.assertTrue(plan.blockers)

    def test_api_type_wording_understands_normal_bot(self):
        plan = build_plan("Build a reminder bot", Answers(api_type="normal bot", hosting="VPS"))
        self.assertEqual(plan.api_type, "bot_api")
        self.assertEqual(plan.deploy_target, "vps_or_container")

    def test_user_account_answer_works_with_natural_language(self):
        plan = build_plan("Automate Telegram messages", Answers(api_type="user account", hosting="VPS"))
        self.assertEqual(plan.api_type, "client_api")
        self.assertEqual(plan.runtime, "long_running")

    def test_cloudflare_rejects_non_javascript_language(self):
        plan = build_plan("Build a quiz bot", Answers(hosting="Cloudflare Workers", language="rust"))
        self.assertTrue(any("JavaScript or TypeScript" in item for item in plan.blockers))

    def test_rich_formatting_answer_is_normalized(self):
        plan = build_plan("Build a catalog bot", Answers(formatting="Rich text", hosting="VPS"))
        self.assertEqual(plan.formatting, "rich")

    def test_physical_goods_payment_does_not_assume_stars(self):
        plan = build_plan("Sell fruit with a checkout", Answers(payments="card", hosting="VPS"))
        self.assertIn("payments", plan.features)
        self.assertTrue(any("external payment" in item for item in plan.assumptions))

    def test_personal_dialog_request_prompts_for_authorized_scope(self):
        plan = build_plan("Read my personal account dialogs", Answers(hosting="VPS", language="python"))
        self.assertIn("client_read_dialogs", plan.features)
        self.assertTrue(any("explicitly authorized" in question for question in plan.questions))

    def test_stateful_cloudflare_plan_uses_d1(self):
        plan = build_plan("Create a quiz bot", Answers(hosting="Cloudflare Workers"))
        self.assertEqual(plan.storage, "d1")

    def test_sql_database_alias_is_normalized(self):
        plan = build_plan("Build a marketplace bot", Answers(hosting="VPS", database="PostgreSQL"))
        self.assertEqual(plan.storage, "managed_sql")

    def test_unsupported_language_is_blocked(self):
        plan = build_plan("Build a simple bot", Answers(hosting="VPS", language="elixir"))
        self.assertTrue(any("No maintained Bot API template route" in item for item in plan.blockers))


if __name__ == "__main__":
    unittest.main()

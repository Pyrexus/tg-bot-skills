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
        self.assertEqual(plan.library, "Telethon")
        self.assertEqual(plan.template_path, "templates/python-client")
        self.assertIn("mtproto_session", plan.features)

    def test_marketplace_defaults_to_storage_and_stars(self):
        plan = build_plan("Build a marketplace bot to sell my fruits and accept payments", Answers(hosting="vps"))
        self.assertEqual(plan.storage, "sqlite")
        self.assertEqual(plan.runtime, "long_running")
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

    def test_payment_answer_adds_payment_feature_to_short_request(self):
        plan = build_plan("Build a fruit catalog bot", Answers(payments="Telegram Stars", hosting="VPS"))
        self.assertIn("payments", plan.features)
        self.assertIn("payment_payloads_server_verified", plan.validation_requirements)

    def test_negative_payment_answer_does_not_add_payment_feature(self):
        plan = build_plan("Build a fruit catalog bot", Answers(payments="no", hosting="VPS"))
        self.assertNotIn("payments", plan.features)

    def test_personal_dialog_request_prompts_for_authorized_scope(self):
        plan = build_plan("Read my personal account dialogs", Answers(hosting="VPS", language="python"))
        self.assertIn("client_read_dialogs", plan.features)
        self.assertTrue(any("explicitly authorized" in question for question in plan.questions))

    def test_stateful_cloudflare_plan_uses_d1(self):
        plan = build_plan("Create a quiz bot", Answers(hosting="Cloudflare Workers"))
        self.assertEqual(plan.storage, "d1")

    def test_sql_database_alias_is_normalized(self):
        plan = build_plan("Build a marketplace bot", Answers(hosting="VPS", database="PostgreSQL"))
        self.assertEqual(plan.storage, "postgresql")
        self.assertTrue(any("does not contain a tested" in item for item in plan.blockers))

    def test_database_is_selected_without_asking_user_to_choose(self):
        plan = build_plan("Build a marketplace bot", Answers(hosting="VPS"))
        self.assertEqual(plan.storage, "sqlite")
        self.assertIn("database-selection.md", plan.references[-1])
        self.assertFalse(any("database" in question.lower() for question in plan.questions))
        self.assertIn("upgrade", plan.database_decision)

    def test_explicit_supabase_has_a_postgres_decision_and_clear_adapter_status(self):
        plan = build_plan("Build a payment bot", Answers(hosting="VPS", database="Supabase"))
        self.assertEqual(plan.storage, "supabase_postgresql")
        self.assertIn("PostgreSQL", plan.database_decision["type"])
        self.assertTrue(plan.blockers)

    def test_explicit_cloudflare_kv_is_not_silently_treated_as_sql(self):
        plan = build_plan("Build a marketplace bot", Answers(hosting="Cloudflare Workers", database="Cloudflare KV"))
        self.assertEqual(plan.storage, "cloudflare_kv")
        self.assertTrue(plan.blockers)

    def test_stateless_bot_does_not_add_storage(self):
        plan = build_plan("Reply hello when someone says hi", Answers(hosting="VPS"))
        self.assertEqual(plan.storage, "none")
        self.assertEqual(plan.database_decision["role"], "no durable state")

    def test_unsupported_language_is_blocked(self):
        plan = build_plan("Build a simple bot", Answers(hosting="VPS", language="elixir"))
        self.assertTrue(any("No maintained Bot API template route" in item for item in plan.blockers))


if __name__ == "__main__":
    unittest.main()

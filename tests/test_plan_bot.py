import unittest
from dataclasses import asdict

from scripts.check_plan import validate_plan
from scripts.plan_bot import Answers, build_plan


class PlannerTests(unittest.TestCase):
    def test_hosting_and_library_from_one_sentence(self):
        for prompt, template, library in [
            ("I want to sell fruits on my VPS", "python", "Direct Bot API with Python requests"),
            ("Sell fruits without a VPS", "typescript-cloudflare", "grammY"),
            ("Build a quiz on Telegram Serverless", "telegram-serverless", "plain JavaScript with the Telegram Serverless SDK"),
            ("Use Rust on Docker", "rust", "teloxide"),
            ("Deploy on Cloudflare Workers with D1", "typescript-cloudflare", "grammY"),
        ]:
            with self.subTest(prompt=prompt):
                plan = build_plan(prompt)
                self.assertFalse(plan.blockers)
                self.assertEqual(plan.template_path, "templates/" + template)
                self.assertEqual(plan.library, library)
                self.assertFalse(any("have a VPS" in q for q in plan.questions))

    def test_no_payment_and_keyword_boundaries(self):
        plan = build_plan("Sell bananas with cash at pickup on my VPS")
        self.assertNotIn("payments", plan.features)
        self.assertNotIn("moderation", plan.features)
        self.assertEqual(plan.payments, "none")
        self.assertFalse(any("pay inside" in q for q in plan.questions))
        self.assertNotIn("payments", build_plan("Sell fruit with checkout", Answers(payments="no")).features)
        self.assertNotIn("marketplace", build_plan("Restore my settings").features)
        self.assertNotIn("pdf", build_plan("Send a Stars invoice").features)

    def test_provider_and_language_preferences_are_preserved(self):
        self.assertEqual(build_plan("Create a quiz using Python").template_path, "templates/python")
        plan = build_plan("Use MongoDB Atlas on my VPS for a store")
        self.assertEqual(plan.storage, "mongodb_atlas")
        self.assertTrue(plan.blockers)
        plan = build_plan("Use Neon on Docker", Answers(hosting="no VPS", database="D1"))
        self.assertEqual(plan.storage, "d1")
        self.assertEqual(plan.deploy_target, "cloudflare_workers")

    def test_incompatible_routes_are_blocked(self):
        for request in ["Generate PDFs without a VPS", "Sell fruits for Telegram Stars",
                        "Write a Mini App", "Mass add users from a personal account",
                        "Create a Telegram Serverless KV payment bot"]:
            with self.subTest(request=request):
                self.assertTrue(build_plan(request).blockers)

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

    def test_booking_and_deposit_are_not_mistaken_for_background_scheduling(self):
        plan = build_plan(
            "Build a bilingual repair appointment bot that books slots and takes a deposit",
            Answers(hosting="VPS", ui_language="English and Hindi", payments="Stripe"),
        )
        self.assertIn("booking", plan.features)
        self.assertIn("payments", plan.features)
        self.assertIn("localized_ui", plan.features)
        self.assertNotIn("scheduled_jobs", plan.features)
        self.assertEqual(plan.storage, "sqlite")
        self.assertIn("availability_checked_at_confirmation", plan.validation_requirements)
        self.assertIn("overlapping_bookings_prevented_transactionally", plan.validation_requirements)
        self.assertIn("payment_payloads_server_verified", plan.validation_requirements)
        self.assertIn("references/booking.md", plan.references)
        self.assertFalse(plan.blockers)
        self.assertEqual(validate_plan(asdict(plan)), [])

    def test_explicit_language_pair_is_inferred_for_the_locale_checklist(self):
        plan = build_plan(
            "Build a repair appointment bot in English and Hindi with a deposit",
            Answers(hosting="VPS", payments="Stripe"),
        )
        self.assertIn("localized_ui", plan.features)
        self.assertEqual(plan.ui_language, "english, hindi")
        self.assertFalse(any("Which locales" in question for question in plan.questions))

        vague = build_plan("Build a bilingual appointment bot", Answers(hosting="VPS"))
        self.assertTrue(any("Which locales" in question for question in vague.questions))

    def test_booking_on_cloudflare_selects_durable_sql_and_required_checks(self):
        plan = build_plan("Let people book appointments", Answers(hosting="Cloudflare Workers"))
        self.assertEqual(plan.runtime, "event_driven")
        self.assertEqual(plan.storage, "d1")
        self.assertIn("booking_state_persisted", plan.validation_requirements)
        self.assertFalse(plan.blockers)

    def test_bounded_scheduled_work_can_use_native_serverless_hosts(self):
        cloudflare = build_plan("Send a daily reminder", Answers(hosting="Cloudflare Workers"))
        self.assertIn("scheduled_jobs", cloudflare.features)
        self.assertEqual(cloudflare.runtime, "event_driven")
        self.assertEqual(cloudflare.deploy_target, "cloudflare_workers")
        self.assertIn("scheduled_work_idempotent", cloudflare.validation_requirements)
        self.assertFalse(cloudflare.blockers)

        telegram = build_plan(
            "Run a scheduled reminder on Telegram Serverless",
            Answers(hosting="Telegram Serverless", language="JavaScript"),
        )
        self.assertEqual(telegram.deploy_target, "telegram_serverless")
        self.assertEqual(telegram.runtime, "event_driven")
        self.assertIn("missed_run_policy_defined", telegram.validation_requirements)
        self.assertFalse(telegram.blockers)

    def test_stars_are_blocked_for_explicit_real_world_deposits(self):
        plan = build_plan(
            "Book an in-person repair and pay the deposit with Telegram Stars",
            Answers(hosting="VPS", payments="Telegram Stars"),
        )
        self.assertTrue(any("real-world" in blocker for blocker in plan.blockers))


if __name__ == "__main__":
    unittest.main()

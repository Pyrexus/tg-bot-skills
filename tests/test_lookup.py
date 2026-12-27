import unittest

from scripts.lookup import lookup


class LookupTests(unittest.TestCase):
    def test_media_query_finds_current_media_reference(self):
        results = lookup("send a photo album in original quality")
        features = {item["feature"] for item in results}
        self.assertIn("media and files", features)
        media = next(item for item in results if item["feature"] == "media and files")
        self.assertIn("references/media.md", media["files"])

    def test_payment_query_finds_stars_and_safety_references(self):
        results = lookup("Telegram Stars digital goods payment")
        payment = next(item for item in results if item["feature"] == "shop marketplace and payments")
        self.assertIn("references/safety-and-quality.md", payment["files"])
        self.assertIn("templates/python/src/telegram_bot/handlers.py", payment["files"])

    def test_booking_query_finds_domain_and_validation_guidance(self):
        results = lookup("appointments booking deposits timezone")
        booking = next(item for item in results if item["feature"] == "appointments and reservations")
        self.assertIn("references/booking.md", booking["files"])
        self.assertIn("scripts/check_plan.py", booking["files"])

    def test_bot_api_method_name_is_searchable(self):
        results = lookup("sendPhoto")
        methods = [item for item in results if item["feature"] == "Bot API method: sendPhoto"]
        self.assertEqual(len(methods), 1)
        self.assertTrue(methods[0]["source"].endswith("/methods/sendphoto.md"))

    def test_unknown_query_has_no_index_result(self):
        self.assertEqual(lookup("mysterious future feature"), [])


if __name__ == "__main__":
    unittest.main()

import unittest

from scripts.check_plan import validate_plan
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


if __name__ == "__main__":
    unittest.main()

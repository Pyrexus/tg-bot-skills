import unittest

from scripts.check_api_version import check_versions, newest_version, version_key


class ApiVersionTests(unittest.TestCase):
    def test_latest_changelog_version_is_found(self):
        changelog = "**Bot API 10.5.** Latest\n**Bot API 10.4.** Previous"
        self.assertEqual(newest_version(changelog), "10.5")

    def test_newer_and_matching_snapshots_are_distinguished(self):
        self.assertFalse(check_versions("10.6", "10.5")[0])
        self.assertTrue(check_versions("10.5", "10.5")[0])

    def test_version_comparison_handles_more_segments(self):
        self.assertGreater(version_key("10.10"), version_key("10.9"))

    def test_unparseable_changelog_is_an_error(self):
        with self.assertRaises(ValueError):
            newest_version("No release headings here")


if __name__ == "__main__":
    unittest.main()

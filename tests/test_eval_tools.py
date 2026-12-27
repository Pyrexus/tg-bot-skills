from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class EvalToolTests(unittest.TestCase):
    def test_required_eval_cases_pass(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "run_evals.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("8/8 eval cases passed", result.stdout)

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


if __name__ == "__main__":
    unittest.main()

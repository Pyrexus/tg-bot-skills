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
        self.assertIn("9/9 eval cases passed", result.stdout)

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

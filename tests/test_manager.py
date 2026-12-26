import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPTS = Path(__file__).parents[1] / "skills" / "manager" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import status  # noqa: E402


class ManagerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = {**os.environ, "CLAUDE_CONFIG_DIR": str(self.root), "PYTHONUTF8": "1"}
        self.env.pop("CLAUDE_CODE_SESSION_ID", None)
        self.env.pop("MANAGER_DIR", None)

    def run_script(self, name, *args, ok=True):
        result = subprocess.run([sys.executable, str(SCRIPTS / name), *args], env=self.env,
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout + result.stderr

    def session(self, ident, title, text, minutes=5):
        when = (datetime.now(timezone.utc) - timedelta(minutes=minutes)).isoformat()
        path = self.root / "projects" / "shop" / f"{ident}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        records = [
            {"type": "custom-title", "customTitle": title},
            {"type": "last-prompt", "lastPrompt": "please continue"},
            {"type": "assistant", "timestamp": when, "cwd": "/work/shop",
             "message": {"content": [{"type": "text", "text": text}]}},
        ]
        path.write_text("\n".join(map(json.dumps, records)) + "\nbroken line", encoding="utf-8")
        return path

    def test_status_lists_sessions_and_leaves_transcripts_alone(self):
        path = self.session("aaaa1111", "Checkout bug", "Fixed and tested.")
        before = path.read_bytes()
        out = self.run_script("status.py")
        self.assertIn("Checkout bug [closed; last activity 5 min ago; shop]", out)
        self.assertIn("Fixed and tested.", out)
        self.assertEqual(before, path.read_bytes())

    def test_old_sessions_only_show_up_by_name(self):
        self.session("aaaa1111", "Old job", "Done.", minutes=60 * 24 * 9)
        self.assertIn("No matching session.", self.run_script("status.py"))
        self.assertIn("Old job", self.run_script("status.py", "old"))

    def test_waiting_shows_only_open_questions(self):
        self.session("aaaa1111", "Asks", "Both work.\n\nShall I deploy version B?")
        self.session("bbbb2222", "Finished", "All done.")
        out = self.run_script("status.py", "--waiting")
        self.assertIn("Shall I deploy version B?", out)
        self.assertNotIn("Finished", out)

    def test_skipped_question_stays_hidden_until_a_new_one(self):
        self.session("aaaa1111", "Asks", "Shall I deploy?")
        self.run_script("status.py", "--skip", "aaaa")
        self.assertIn("No session is waiting", self.run_script("status.py", "--waiting"))
        self.session("aaaa1111", "Asks", "Shall I delete the old one?")
        self.assertIn("delete the old one", self.run_script("status.py", "--waiting"))

    def test_question_mark_inside_code_is_not_a_question(self):
        self.assertIsNone(status.find_question("Done.\n\n```\na ? b : c\n```"))
        self.assertIsNone(status.find_question(None))

    def test_reminder_life_cycle(self):
        self.assertIn("No reminders.", self.run_script("reminders.py"))
        self.run_script("reminders.py", "add", "2020-01-01", "check çıktı")
        self.assertIn("1. [DUE] 2020-01-01 09:00: check çıktı", self.run_script("reminders.py"))
        self.assertIn("check çıktı", self.run_script("status.py"))
        self.run_script("reminders.py", "move", "1", "2999-01-01 10:00")
        self.assertIn("[later]", self.run_script("reminders.py"))
        self.run_script("reminders.py", "done", "1")
        self.assertIn("No reminders.", self.run_script("reminders.py"))

    def test_bad_reminder_input_is_rejected(self):
        self.assertIn("Invalid date", self.run_script("reminders.py", "add", "tomorrow", "x", ok=False))
        self.assertIn("no reminder number 7", self.run_script("reminders.py", "done", "7", ok=False))


if __name__ == "__main__":
    unittest.main()

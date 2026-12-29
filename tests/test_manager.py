import contextlib
import io
import itertools
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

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

    def test_question_mark_inside_a_link_or_inline_code_is_not_a_question(self):
        self.assertIsNone(status.find_question("Done.\n\nSee https://example.com/list?page=2"))
        self.assertIsNone(status.find_question("Done.\n\nThe filter is now `a ?? b`."))

    def test_question_followed_by_its_options_is_found_with_them(self):
        found = status.find_question("Ready.\n\nWhich version goes live?\n\n1. A, faster\n2. B, safer")
        self.assertIn("Which version goes live?", found)
        self.assertIn("2. B, safer", found)
        self.assertNotIn("Ready.", found)

    def test_question_before_a_closing_sentence_is_found(self):
        self.assertIn("Shall I deploy?", status.find_question("Shall I deploy?\n\nNothing is published yet."))
        long_ago = "Why did it fail?\n\n" + "\n\n".join(["The cache was stale.", "I cleared it.", "Tests pass.", "Done."])
        self.assertIsNone(status.find_question(long_ago))

    def test_line_separator_inside_a_message_does_not_hide_it(self):
        path = self.session("aaaa1111", "Asks", "x")
        text = path.read_text(encoding="utf-8").replace('"text": "x"', '"text": "One.\u2028Shall I ship?"')
        path.write_text(text, encoding="utf-8")
        self.assertIn("Shall I ship?", self.run_script("status.py", "--waiting"))

    def test_on_screen_question_can_be_skipped(self):
        self.session("aaaa1111", "Edits", "I will edit the file.")
        live = self.root / "sessions" / "1.json"
        live.parent.mkdir()
        live.write_text(json.dumps({"sessionId": "aaaa1111", "status": "waiting", "name": "Edits"}), encoding="utf-8")
        self.assertIn("Waiting on screen", self.run_script("status.py", "--waiting"))
        self.run_script("status.py", "--skip", "aaaa")
        self.assertIn("No session is waiting", self.run_script("status.py", "--waiting"))

    def test_skipping_one_approval_does_not_hide_the_next_one(self):
        path = self.session("aaaa1111", "Edits", "I will edit.")
        live = self.root / "sessions" / "1.json"
        live.parent.mkdir()
        live.write_text(json.dumps({"sessionId": "aaaa1111", "status": "waiting"}), encoding="utf-8")
        self.run_script("status.py", "--skip", "aaaa")
        tool = {"type": "assistant", "uuid": "next", "message": {"content": [{"type": "tool_use", "id": "t2"}]}}
        with path.open("a", encoding="utf-8") as file:
            file.write("\n" + json.dumps(tool))
        self.assertIn("Waiting on screen", self.run_script("status.py", "--waiting"))
        self.assertIn("Waits for you", self.run_script("status.py"))

    def test_the_question_at_the_end_of_a_long_paragraph_is_not_cut_off(self):
        self.session("aaaa1111", "Asks", "The table is old. " * 30 + "Shall I delete the old table?")
        for args in ((), ("--waiting",)):
            self.assertIn("Shall I delete the old table?", self.run_script("status.py", *args))

    def test_common_question_layouts_are_found(self):
        for text in (
            "Which one?\n\n**A)** fast\n\n**B)** safe",
            "Which one?\n\n**Option A:** fast\n\n**Option B:** safe",
            "Which one?\n\n### A\nfast\n\n### B\nsafe",
            "Two questions:\n\n1. Deploy now?\n2. Which one?\n\nNothing is live yet.",
            "Which one?\n\n1. A\n2. B\n\nI prefer A.\n\nNothing is live yet.",
            "1. Deploy now?\n2. Delete the old one?", "- Shall I deploy?", "Option A or option B?",
            "| A | B? |\n|---|---|", "Shall I ship ~~~ or wait?", "Onayını bekliyorum, başka sorun yok.",
            "Which one？", "Which one؟",
            "Please tell me which one you want.", "Reply with A or B.",
            "Onayınızı bekliyorum.", "Sizden cevap bekliyorum.",
        ):
            with self.subTest(text):
                self.assertIsNotNone(status.find_question(text))
        self.assertIn("Two questions:", status.find_question("Two questions:\n\n1. Deploy?\n2. Delete?\n\nWaiting."))

    def test_saying_that_nothing_is_needed_is_not_a_question(self):
        for text in ("Nothing is waiting for you.", "Senden beklenen bir şey yok.",
                     "I no longer need your approval; done.", "I do not need your answer.",
                     "The logs tell me what went wrong.",
                     "Done. See [list](/list?page=2)", "Done.\n\n~~~\na ? b : c\n~~~"):
            with self.subTest(text):
                self.assertIsNone(status.find_question(text))
        self.assertIsNotNone(status.find_question("I have not deployed, because I need your approval."))

    def test_any_mix_of_blocks_is_read_without_a_crash(self):
        blocks = ("Text.", "Which?", "Two:", "1. A?", "- b", "**Option A:** x", "### A", "| a? |", "```\n?\n```", "?")
        for size in range(1, 5):
            for parts in itertools.product(blocks, repeat=size):
                before, question = status.split_question("\n\n".join(parts))
                if question:
                    self.assertTrue(status.shorten_question(question))
        self.assertEqual(status.split_question("?")[0], "")

    def test_one_failing_session_does_not_stop_the_report(self):
        self.session("aaaa1111", "Broken", "Done.", minutes=1)
        self.session("bbbb2222", "Healthy", "Shall I ship?")
        real = status.last_messages

        def fail_once(path):
            if path.stem == "aaaa1111":
                raise IndexError("unexpected format")
            return real(path)

        out = io.StringIO()
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(status, "last_messages", fail_once):
            with contextlib.redirect_stdout(out):
                status.main([])
                status.main(["--waiting"])
        self.assertEqual(out.getvalue().count("Shall I ship?"), 3)  # twice in the status, once in --waiting
        self.assertEqual(out.getvalue().count("could not be read"), 2)

    def test_text_before_a_question_with_code_is_not_a_repeat(self):
        self.session("aaaa1111", "Asks", "Intro.\n\nWhich one?\n\n```\nx\n```\n\n1. A\n2. B")
        out = self.run_script("status.py", "--waiting")
        self.assertEqual(out.count("Which one?"), 1)
        self.assertIn("Before it: Intro.", out)

    def test_an_old_question_can_be_skipped(self):
        self.session("aaaa1111", "Asks", "Shall I ship?", minutes=60 * 100)
        self.run_script("status.py", "--skip", "aaaa")
        self.assertIn("No session is waiting", self.run_script("status.py", "--waiting", "--hours", "200"))

    def test_odd_records_do_not_hide_the_other_sessions(self):
        self.session("aaaa1111", "Healthy", "Shall I ship?")
        for number, odd in enumerate((
            {"type": "assistant", "message": {"content": [{"type": "text", "text": None}]}},
            {"type": "assistant", "message": "x"},
            {"type": "assistant", "timestamp": 5, "cwd": 5},
            {"type": "custom-title", "customTitle": 5},
            {"type": "last-prompt", "lastPrompt": ["x"]},
        )):
            self.session(f"bbbb{number}", "Odd", "Done.").write_text(json.dumps(odd), encoding="utf-8")
        live = self.root / "sessions" / "1.json"
        live.parent.mkdir()
        live.write_text(json.dumps({"sessionId": ["x"], "name": 5, "status": {}}), encoding="utf-8")
        for args in ((), ("--waiting",), ("healthy",)):
            self.assertIn("Shall I ship?", self.run_script("status.py", *args))

    def test_wrongly_shaped_reminders_are_named_too(self):
        self.session("aaaa1111", "Job", "Done.")
        store = self.root / "manager" / "reminders.json"
        store.parent.mkdir()
        for text in ("null", '{"a": 1}', "[1]", '[{"id": 1}]', '[{"id": 1, "when": "tomorrow", "task": "x"}]'):
            with self.subTest(text):
                store.write_text(text, encoding="utf-8")
                self.assertIn("is damaged", self.run_script("reminders.py", ok=False))
                out = self.run_script("status.py")
                self.assertIn("is damaged", out)
                self.assertIn("Job", out)

    def test_damaged_reminder_file_is_named_and_not_overwritten(self):
        self.session("aaaa1111", "Job", "Done.")
        store = self.root / "manager" / "reminders.json"
        store.parent.mkdir()
        store.write_text("{broken", encoding="utf-8")
        self.assertIn("reminders.json", self.run_script("reminders.py", "add", "2030-01-01", "x", ok=False))
        self.assertEqual("{broken", store.read_text(encoding="utf-8"))
        out = self.run_script("status.py")
        self.assertIn("reminders.json", out)
        self.assertIn("Job", out)

    def test_waiting_keeps_the_options_on_their_own_lines_and_does_not_repeat_the_question(self):
        self.session("aaaa1111", "Asks", "Which one?\n\n1. Red\n2. Blue")
        out = self.run_script("status.py", "--waiting")
        self.assertIn("\n1. Red\n2. Blue\n", out)
        self.assertEqual(out.count("Which one?"), 1)
        self.assertIn("/work/shop", out)

    def test_status_names_a_quiet_session_that_still_waits(self):
        self.session("aaaa1111", "Asks", "Shall I ship?", minutes=60 * 5)
        self.session("bbbb2222", "Quiet", "All done.", minutes=60 * 5)
        out = self.run_script("status.py")
        self.assertIn("Waits for you: Shall I ship?", out)
        self.assertNotIn("All done.", out)
        self.assertIn(datetime.now().strftime("%Y-%m-%d"), out)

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

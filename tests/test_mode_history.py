import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from insta_agent.history import save_history, load_history

class ModeHistoryTests(unittest.TestCase):
    def test_job_history_saves_mode_and_job_ids(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "history.json"
            save_history(path, [], "India tech jobs", "123", ["a", "b"], "jobs")
            result = load_history(path)
            self.assertEqual(result[0]["mode"], "jobs")
            self.assertEqual(result[0]["job_ids"], ["a", "b"])

    def test_existing_legacy_history_can_be_extended(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "history.json"
            original = [{"topic": "Redis fundamentals", "date": "2026-12-05", "media_id": "101"}]
            save_history(path, original, "India tech jobs", "102", ["a"], "jobs")
            self.assertEqual(len(load_history(path)), 2)

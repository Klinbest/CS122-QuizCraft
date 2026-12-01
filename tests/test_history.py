import json
import tempfile
import unittest
from pathlib import Path

from user_database import UserDatabase
from models import QuizResult


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "quizcraft.db"
        self.manager = UserDatabase(self.path)

    def test_new_and_returning_user(self):
        user = self.manager.create_user("Alice")
        reopened = UserDatabase(self.path)
        self.assertEqual(reopened.find_user(" alice "), user)
        self.assertIsNone(reopened.find_user("Missing"))

    def test_duplicate_and_invalid_usernames(self):
        self.manager.create_user("Alice")
        self.assertIsNone(self.manager.create_user("ALICE"))
        self.assertIsNone(self.manager.create_user("  "))
        self.assertIsNone(self.manager.create_user("a" * 41))

    def test_history_saved_per_user(self):
        alice = self.manager.create_user("Alice")
        bob = self.manager.create_user("Bob")
        self.manager.save(QuizResult(4, 5, "Alice"), alice["id"])
        self.manager.save(QuizResult(5, 5, "Alice"), alice["id"])
        self.manager.save(QuizResult(2, 5, "Bob"), bob["id"])
        reopened = UserDatabase(self.path)
        self.assertEqual([r.score for r in reopened.load(alice["id"])], [5, 4])
        self.assertEqual([r.score for r in reopened.load(bob["id"])], [2])

    def test_old_history_imported_once(self):
        old_path = Path(self.temp.name) / "quiz_history.json"
        old_path.write_text(json.dumps([QuizResult(3, 5, "Alice").to_dict()]), encoding="utf-8")
        new_path = Path(self.temp.name) / "migrated.db"
        first = UserDatabase(new_path, old_path)
        user = first.find_user("Alice")
        self.assertEqual(first.load(user["id"])[0].score, 3)
        reopened = UserDatabase(new_path, old_path)
        self.assertEqual(len(reopened.load(user["id"])), 1)
        self.assertTrue(old_path.exists())


if __name__ == "__main__":
    unittest.main()

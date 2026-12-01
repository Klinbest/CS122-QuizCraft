import tempfile
import unittest
from pathlib import Path

from app import FlaskApp
from models import Quiz


class UserTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        question_file = Path(__file__).resolve().parents[1] / "data" / "questions.json"
        history_file = Path(self.temp_dir.name) / "history.db"
        self.site = FlaskApp(question_file, history_file)
        self.site.app.testing = True
        self.client = self.site.app.test_client()
        self.client.post("/user", data={"username": "Tester", "action": "new"})

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_welcome_page(self):
        self.client.post("/logout")
        response = self.client.get("/")
        self.assertIn(b"New User", response.data)
        self.assertIn(b"Returning User", response.data)

    def test_returning_user_found(self):
        self.client.post("/logout")
        response = self.client.post("/user", data={"username": "tester", "action": "returning"},
                                    follow_redirects=True)
        self.assertIn(b"Welcome,", response.data)
        with self.client.session_transaction() as browser_session:
            self.assertEqual(browser_session["username"], "Tester")

    def test_unknown_user_rejected(self):
        self.client.post("/logout")
        response = self.client.post("/user", data={"username": "Missing", "action": "returning"},
                                    follow_redirects=True)
        self.assertIn(b"Username not found", response.data)
        with self.client.session_transaction() as browser_session:
            self.assertNotIn("user_id", browser_session)

    def test_duplicate_user_rejected(self):
        self.client.post("/logout")
        response = self.client.post("/user", data={"username": "TESTER", "action": "new"},
                                    follow_redirects=True)
        self.assertIn(b"already exists", response.data)
        with self.client.session_transaction() as browser_session:
            self.assertNotIn("user_id", browser_session)

    def test_history_is_separate_and_persistent(self):
        self.client.post("/start")
        for _ in range(5):
            with self.client.session_transaction() as browser_session:
                quiz = Quiz.from_dict(browser_session["quiz"], self.site.questions)
                question = quiz.get_question()
            self.client.post("/submit", data={"answers": question.correct_answers})
        self.client.post("/logout")
        self.client.post("/user", data={"username": "Other", "action": "new"})
        self.assertIn(b"No quiz results yet", self.client.get("/history").data)
        self.client.post("/logout")
        self.client.post("/user", data={"username": "Tester", "action": "returning"})
        self.assertIn(b"5/5", self.client.get("/history").data)

    def test_quiz_and_history_require_user(self):
        self.client.post("/logout")
        for path in ("/quiz", "/history", "/results"):
            self.assertEqual(self.client.get(path).status_code, 302)
        self.assertEqual(self.client.post("/start").status_code, 302)
        self.assertEqual(self.client.post("/submit").status_code, 302)


if __name__ == "__main__":
    unittest.main()

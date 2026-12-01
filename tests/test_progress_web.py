import tempfile
import unittest
from pathlib import Path

from app import FlaskApp
from models import Quiz


class ProgressWebTests(unittest.TestCase):
    def test_completed_quiz_updates_progress(self):
        with tempfile.TemporaryDirectory() as temp:
            site = FlaskApp(history_path=Path(temp) / "history.db")
            site.app.testing = True
            client = site.app.test_client()
            client.post("/user", data={"username": "Alice", "action": "new"})
            client.post("/start")
            for index in range(10):
                with client.session_transaction() as session:
                    if "quiz" not in session:
                        break
                    quiz = Quiz.from_dict(session["quiz"], site.questions)
                    question = quiz.get_question()
                if index == 0:
                    answers = [next(o for o in question.options if o not in question.correct_answers)]
                else:
                    answers = question.correct_answers
                client.post("/submit", data={"answers": answers})
            page = client.get("/history")
            self.assertEqual(page.status_code, 200)
            self.assertIn(b"data:image/png;base64,", page.data)
            self.assertIn(b"Weakest Topics", page.data)
            user = site.history_manager.find_user("Alice")
            self.assertTrue(any(t["missed"] > 0 for t in site.history_manager.topic_stats(user["id"])))
            client.post("/logout")
            client.post("/user", data={"username": "Bob", "action": "new"})
            self.assertIn(b"No quiz results yet", client.get("/history").data)


if __name__ == "__main__":
    unittest.main()

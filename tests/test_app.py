import tempfile
import unittest
from pathlib import Path

from app import FlaskApp
from models import Quiz


class FlaskTests(unittest.TestCase):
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

    def test_home(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Python Quiz Practice", response.data)

    def test_full_quiz_with_correct_answers(self):
        self.client.post("/start", data={"username": "Tester"})
        for _ in range(5):
            with self.client.session_transaction() as browser_session:
                quiz = Quiz.from_dict(browser_session["quiz"], self.site.questions)
                question = quiz.get_question()
            self.client.post("/submit", data={"answers": question.correct_answers})
        result = self.client.get("/results")
        self.assertEqual(result.status_code, 200)
        self.assertIn(b"5 / 5", result.data)

    def test_wrong_answers_add_practice(self):
        self.client.post("/start", data={"username": "Tester"})
        for _ in range(5):
            with self.client.session_transaction() as browser_session:
                quiz = Quiz.from_dict(browser_session["quiz"], self.site.questions)
                q = quiz.get_question()
            wrong = next(option for option in q.options if option not in q.correct_answers)
            self.client.post("/submit", data={"answers": wrong})
        with self.client.session_transaction() as browser_session:
            quiz = Quiz.from_dict(browser_session["quiz"], self.site.questions)
        self.assertGreater(quiz.total_question(), 5)
        self.assertLessEqual(quiz.total_question(), 10)
        self.assertEqual(len({q.id for q in quiz.questions}), len(quiz.questions))

    def test_home_shows_tags(self):
        response = self.client.get("/")
        for tag in self.site.tags:
            self.assertIn(('value="' + tag + '"').encode(), response.data)

    def test_selected_tags_filter_questions(self):
        chosen = self.site.tags[:2]
        self.client.post("/start", data={"username": "Tester", "tags": chosen})
        with self.client.session_transaction() as browser_session:
            quiz = Quiz.from_dict(browser_session["quiz"], self.site.questions)
        for question in quiz.questions:
            self.assertTrue(set(question.tags) & set(chosen))

    def test_practice_questions_stay_in_selected_tags(self):
        chosen = self.site.tags[:2]
        self.client.post("/start", data={"username": "Tester", "tags": chosen})
        for _ in range(5):
            with self.client.session_transaction() as browser_session:
                quiz = Quiz.from_dict(browser_session["quiz"], self.site.questions)
                q = quiz.get_question()
            wrong = next(option for option in q.options if option not in q.correct_answers)
            self.client.post("/submit", data={"answers": wrong})
        with self.client.session_transaction() as browser_session:
            if "quiz" in browser_session:
                quiz = Quiz.from_dict(browser_session["quiz"], self.site.questions)
                for question in quiz.questions:
                    self.assertTrue(set(question.tags) & set(chosen))

    def test_unknown_tag_is_ignored(self):
        response = self.client.post("/start", data={"tags": "not-a-real-tag"})
        self.assertEqual(response.status_code, 302)
        with self.client.session_transaction() as browser_session:
            self.assertIn("quiz", browser_session)
            self.assertEqual(browser_session["tags"], [])


if __name__ == "__main__":
    unittest.main()
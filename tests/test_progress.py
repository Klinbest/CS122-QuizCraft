import base64
import tempfile
import unittest
from pathlib import Path

from models import Question, Quiz, QuizResult
from progress import score_graph
from user_database import UserDatabase


class ProgressTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "quizcraft.db"
        self.db = UserDatabase(self.path)
        self.user = self.db.create_user("Alice")["id"]

    def save_quiz(self):
        q1 = Question(1, "Question one", ["yes", "no"], ["yes"], ["loops", "lists"])
        q2 = Question(2, "Question two", ["yes", "no"], ["yes"], ["lists"])
        q3 = Question(3, "Question three", ["yes", "no"], ["yes"], ["strings"])
        quiz = Quiz([q1, q2, q3], "Alice")
        quiz.grade(["no"])
        quiz.grade(["yes"])
        quiz.grade(["yes"])
        self.db.save(QuizResult(quiz.score, quiz.total_question(), "Alice"), self.user, quiz)

    def test_topic_accuracy_and_order(self):
        self.save_quiz()
        topics = self.db.topic_stats(self.user)
        self.assertEqual([t["tag"] for t in topics], ["loops", "lists", "strings"])
        self.assertEqual([t["accuracy"] for t in topics], [0, 50, 100])
        self.assertEqual([t["attempted"] for t in topics], [1, 2, 1])

    def test_topic_stats_persist_and_accumulate(self):
        self.save_quiz()
        self.save_quiz()
        topics = UserDatabase(self.path).topic_stats(self.user)
        self.assertEqual(topics[1]["attempted"], 4)
        self.assertEqual(topics[1]["missed"], 2)

    def test_topics_are_separate_per_user(self):
        self.save_quiz()
        bob = self.db.create_user("Bob")["id"]
        self.assertEqual(self.db.topic_stats(bob), [])

    def test_old_scores_still_work(self):
        self.db.save(QuizResult(4, 5, "Alice"), self.user)
        # Simulate an existing database without the new table.
        with self.db.connect() as db:
            db.execute("DROP TABLE topic_results")
        reopened = UserDatabase(self.path)
        self.assertEqual(reopened.load(self.user)[0].percentage(), 80)
        self.assertEqual(reopened.topic_stats(self.user), [])

    def test_empty_graph(self):
        self.assertIsNone(score_graph([]))

    def test_graph_png(self):
        image = score_graph([QuizResult(5, 5), QuizResult(2, 5)])
        self.assertTrue(base64.b64decode(image).startswith(b"\x89PNG\r\n\x1a\n"))


if __name__ == "__main__":
    unittest.main()

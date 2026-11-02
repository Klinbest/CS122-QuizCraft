import unittest

from models import Question, Quiz, InvalidQuestionError


class QuestionTests(unittest.TestCase):
    def setUp(self):
        self.a = Question(1, "What keyword starts a function?", ["def", "for", "class"], ["def"], ["functions"])
        self.b = Question(2, "What creates a list?", ["[]", "{}", "()"], ["[]"], ["collections"])
        self.c = Question(3, "What else uses def?", ["Function", "Loop", "File"], ["Function"], ["functions"])

    def test_correct_answer(self):
        self.assertTrue(self.a.is_correct(["def"]))
        self.assertFalse(self.a.is_correct(["for"]))

    def test_bad_question(self):
        with self.assertRaises(InvalidQuestionError):
            Question(5, "Test", ["a", "b"], ["not-an-option"], ["tag"])

    def test_quiz_score(self):
        quiz = Quiz([self.a, self.b])
        quiz.grade(["def"])
        quiz.grade(["{}"])
        self.assertEqual(quiz.score, 1)
        self.assertEqual(quiz.wrong_tags, {"collections": 1})

    def test_extra_question(self):
        quiz = Quiz([self.a])
        quiz.grade(["for"])
        quiz.add_practice_questions([self.a, self.b, self.c])
        self.assertEqual(quiz.total_question(), 2)
        self.assertEqual(quiz.get_question(1).id, 3)

    def test_save_quiz_state(self):
        bank = [self.a, self.b]
        quiz = Quiz(bank)
        quiz.grade(["def"])
        another = Quiz.from_dict(quiz.to_dict(), bank)
        self.assertEqual(another.current, 1)
        self.assertEqual(another.score, 1)


if __name__ == "__main__":
    unittest.main()

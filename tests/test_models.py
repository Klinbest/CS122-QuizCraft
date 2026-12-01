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

    def test_multiple_answers(self):
        question = Question(4, "Choose two numbers", ["1", "2", "a"],
                            ["1", "2"], ["types"])
        self.assertTrue(question.is_correct(["2", "1"]))
        self.assertFalse(question.is_correct(["1"]))
        self.assertFalse(question.is_correct(["1", "1", "2"]))
        self.assertFalse(question.is_correct(["1", "2", "a"]))

    def test_correct_answer_no_practice(self):
        quiz = Quiz([self.a])
        quiz.grade(["def"])
        quiz.add_practice_questions([self.a, self.c])
        self.assertEqual(quiz.total_question(), 1)
        self.assertTrue(quiz.is_finished())

    def test_practice_no_duplicates(self):
        quiz = Quiz([self.a])
        quiz.grade(["for"])
        quiz.add_practice_questions([self.a, self.b, self.c])
        quiz.add_practice_questions([self.a, self.b, self.c])
        ids = [q.id for q in quiz.questions]
        self.assertEqual(ids, [1, 3])

    def test_max_ten_questions(self):
        bank = []
        for i in range(15):
            tag = "topic" + str(i % 5)
            bank.append(Question(i + 1, "Question " + str(i + 1),
                                 ["Yes", "No"], ["Yes"], [tag]))
        quiz = Quiz(bank[:5])
        for i in range(5):
            quiz.grade(["No"])
        quiz.add_practice_questions(bank)
        ids = [q.id for q in quiz.questions]
        self.assertEqual(quiz.total_question(), 10)
        self.assertEqual(len(ids), len(set(ids)))
        while not quiz.is_finished():
            quiz.grade(["Yes"])
        self.assertEqual(quiz.score, 5)

    def test_practice_waits_until_starting_questions_finish(self):
        quiz = Quiz([self.a, self.b])
        bank = [self.a, self.b, self.c]
        quiz.grade(["for"])
        quiz.add_practice_questions(bank)
        self.assertEqual(quiz.total_question(), 2)
        quiz.grade(["[]"])
        quiz.add_practice_questions(bank)
        self.assertEqual(quiz.total_question(), 3)
        self.assertEqual(quiz.get_question().id, 3)

if __name__ == "__main__":
    unittest.main()

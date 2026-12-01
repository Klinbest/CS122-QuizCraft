from datetime import datetime
import random


class InvalidQuestionError(Exception):
    pass


class Question:
    def __init__(self, id, text, options, correct_answers, tags,
                 category="Python", hint="", explanation=""):
        self.id = id
        self.text = text
        self.options = options
        self.correct_answers = correct_answers
        self.tags = tags
        self.category = category
        self.hint = hint
        self.explanation = explanation

        if not self.text or len(self.options) < 2:
            raise InvalidQuestionError("Question or choices are missing")
        if not self.correct_answers or not all(
            answer in self.options for answer in self.correct_answers
        ):
            raise InvalidQuestionError("Correct answer is missing from choices")
        if not self.tags:
            raise InvalidQuestionError("Question needs at least one tag")

    def is_correct(self, answers):
        # Sets ignore the order of answers for select-all questions.
        return len(answers) == len(set(answers)) and set(answers) == set(self.correct_answers)

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["id"], data["text"], data["options"],
            data["correct_answers"], data["tags"],
            data.get("category", "Python"),
            data.get("hint", ""), data.get("explanation", "")
        )

    def to_dict(self):
        return {
            "id": self.id,
            "text": self.text,
            "options": self.options,
            "correct_answers": self.correct_answers,
            "tags": self.tags,
            "category": self.category,
            "hint": self.hint,
            "explanation": self.explanation,
        }


class Quiz:
    def __init__(self, questions, username="Student"):
        self.questions = list(questions)
        self.username = username
        self.current = 0
        self.score = 0
        self.wrong_tags = {}
        self.start_count = len(questions)
        self.extra_added = False

    def get_question(self, index=None):
        if index is None:
            index = self.current
        if 0 <= index < len(self.questions):
            return self.questions[index]
        return None

    def total_question(self):
        return len(self.questions)

    def add_question(self, question):
        used_ids = [q.id for q in self.questions]
        if question.id not in used_ids:
            self.questions.append(question)

    def grade(self, answers):
        question = self.get_question()
        if question is None:
            raise ValueError("There are no more questions")

        correct = question.is_correct(answers)
        if correct:
            self.score += 1
        else:
            for tag in question.tags:
                self.wrong_tags[tag] = self.wrong_tags.get(tag, 0) + 1

        self.current += 1
        return correct

    def add_practice_questions(self, question_bank):
        # After the first five questions, give more practice on missed topics.
        if self.extra_added or self.current < self.start_count:
            return
        self.extra_added = True

        # Topics with the most wrong answers come first.
        missed = sorted(self.wrong_tags, key=self.wrong_tags.get, reverse=True)
        for tag in missed:
            used_ids = [q.id for q in self.questions]
            choices = [q for q in question_bank
                       if tag in q.tags and q.id not in used_ids]
            random.shuffle(choices)

            for question in choices[:2]:
                if self.total_question() >= 10:
                    return
                self.add_question(question)

    def is_finished(self):
        return self.current >= len(self.questions)

    def to_dict(self):
        # Flask saves only the question IDs, not the whole dataset.
        return {
            "question_ids": [q.id for q in self.questions],
            "username": self.username,
            "current": self.current,
            "score": self.score,
            "wrong_tags": self.wrong_tags,
            "start_count": self.start_count,
            "extra_added": self.extra_added,
        }

    @classmethod
    def from_dict(cls, data, question_bank):
        question_lookup = {q.id: q for q in question_bank}
        questions = [question_lookup[id] for id in data["question_ids"]]
        quiz = cls(questions, data["username"])
        quiz.current = data["current"]
        quiz.score = data["score"]
        quiz.wrong_tags = data["wrong_tags"]
        quiz.start_count = data["start_count"]
        quiz.extra_added = data["extra_added"]
        return quiz


class QuizResult:
    def __init__(self, score, total, username="Student", category="Python", time=None):
        self.score = score
        self.total = total
        self.username = username
        self.category = category
        self.time = time or datetime.now().strftime("%Y-%m-%d %H:%M")

    def percentage(self):
        if self.total == 0:
            return 0
        return round(self.score / self.total * 100)

    def to_dict(self):
        return {
            "score": self.score,
            "total": self.total,
            "username": self.username,
            "category": self.category,
            "time": self.time,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["score"], data["total"], data["username"],
                   data["category"], data["time"])

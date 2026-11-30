"""Read quiz questions from a local JSON file."""

import json
from models import Question, InvalidQuestionError


class QuestionLoader:
    def __init__(self, source_path):
        self.source_path = source_path

    def load_questions(self):
        with open(self.source_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        questions = []
        used_ids = []
        tags = []
        tags = []
        for row in data:
            try:
                question = Question.from_dict(row)
            except (KeyError, TypeError, ValueError) as error:
                raise InvalidQuestionError("Invalid question in JSON file") from error
            for tag in question.tags:
                if tag not in tags:
                    tags.append(tag)
            for tag in question.tags:
                if tag not in tags:
                    tags.append(tag)

            if question.id in used_ids:
                raise InvalidQuestionError("The question ID is repeated")
            used_ids.append(question.id)
            questions.append(question)
        return (questions, tags)
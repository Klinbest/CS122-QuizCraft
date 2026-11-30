"""Flask website for our CS122 QuizCraft project."""

import os
import random
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, session, url_for

from models import Quiz, QuizResult
from question_loader import QuestionLoader
from history_manager import HistoryManager


class FlaskApp:
    def __init__(self, question_path=None, history_path=None):
        folder = Path(__file__).parent
        question_path = question_path or folder / "data" / "questions.json"
        history_path = history_path or folder / "data" / "quiz_history.json"

        self.app = Flask(__name__)
        self.app.secret_key = os.environ.get("QUIZ_SECRET_KEY", "local-quizcraft-demo")
        (self.questions, self.tags) = QuestionLoader(question_path).load_questions()
        (self.questions, self.tags) = QuestionLoader(question_path).load_questions()
        self.history_manager = HistoryManager(history_path)

        # Each web address is connected to a Python method below.
        self.app.add_url_rule("/", view_func=self.home)
        self.app.add_url_rule("/start", view_func=self.begin_quiz, methods=["POST"])
        self.app.add_url_rule("/quiz", view_func=self.quiz_page)
        self.app.add_url_rule("/submit", view_func=self.submit, methods=["POST"])
        self.app.add_url_rule("/results", view_func=self.results)
        self.app.add_url_rule("/history", view_func=self.history)

    def home(self):
        return render_template("index.html", tags=self.tags)

    def questions_for_tags(self, tags):
        # No tags chosen means every question can be used.
        if not tags:
            return self.questions
        return [q for q in self.questions if set(tags) & set(q.tags)]

    def begin_quiz(self):
        username = request.form.get("username", "Student").strip()[:40] or "Student"

        # Only keep tags that really exist in the question bank.
        tags = [tag for tag in request.form.getlist("tags") if tag in self.tags]
        filtered_questions = self.questions_for_tags(tags)
        if not filtered_questions:
            flash("No questions match those topics. Please choose different topics.")
            return redirect(url_for("home"))

        first_questions = random.sample(filtered_questions, min(5, len(filtered_questions)))
        quiz = Quiz(first_questions, username)
        session["quiz"] = quiz.to_dict()
        session["tags"] = tags
        session.pop("result", None)
        return redirect(url_for("quiz_page"))

    def quiz_page(self):
        if "quiz" not in session:
            return redirect(url_for("home"))

        quiz = Quiz.from_dict(session["quiz"], self.questions)
        question = quiz.get_question()
        if question is None:
            return redirect(url_for("results"))
        return render_template("quiz.html", quiz=quiz, question=question)

    def submit(self):
        if "quiz" not in session:
            return redirect(url_for("home"))

        quiz = Quiz.from_dict(session["quiz"], self.questions)
        question = quiz.get_question()
        if question is None:
            return redirect(url_for("results"))

        answers = request.form.getlist("answers")
        if not answers or any(answer not in question.options for answer in answers):
            flash("Please select a valid answer.")
            return redirect(url_for("quiz_page"))

        correct = quiz.grade(answers)
        if correct:
            flash("Correct! " + question.explanation)
        else:
            right_answers = ", ".join(question.correct_answers)
            flash("Not quite. Correct answer: " + right_answers + ". " + question.explanation)

        # Add follow-up questions once the first questions have been answered.
        # Practice questions stay inside the topics the student picked.
        if quiz.current == quiz.start_count:
            quiz.add_practice_questions(self.questions_for_tags(session.get("tags", [])))

        session["quiz"] = quiz.to_dict()
        if quiz.is_finished():
            result = QuizResult(quiz.score, quiz.total_question(), quiz.username)
            self.history_manager.save(result)
            session["result"] = result.to_dict()
            session.pop("quiz", None)
            session.pop("tags", None)
            return redirect(url_for("results"))
        return redirect(url_for("quiz_page"))

    def results(self):
        if "result" not in session:
            return redirect(url_for("home"))
        result = QuizResult.from_dict(session["result"])
        return render_template("results.html", result=result)

    def history(self):
        saved_results = self.history_manager.load()
        saved_results.reverse()
        return render_template("history.html", results=saved_results)


website = FlaskApp()
app = website.app

if __name__ == "__main__":
    app.run(debug=True)
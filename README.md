# CS122 QuizCraft - Simple Student Version

This Python quiz website follows our UML class diagram. The questions are stored in `data/questions.json`.

## Run it on a Mac (VS Code terminal)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## What the classes do

| File | Class | Job |
| --- | --- | --- |
| `models.py` | `Question` | Stores the question and checks the answer. |
| `models.py` | `Quiz` | Manages question order and score, and adds practice for missed tags. |
| `models.py` | `QuizResult` | Stores the final score and name. |
| `models.py` | `InvalidQuestionError` | Lets us show a clear error for bad question data. |
| `question_loader.py` | `QuestionLoader` | Reads questions from a JSON file. |
| `history_manager.py` | `HistoryManager` | Saves and loads quiz results in a JSON file. |
| `app.py` | `FlaskApp` | Connects website URLs to Python methods. |

## Quiz rules

* No topic-selection page. The quiz uses the Python question dataset.
* Start with five random questions.
* When a student gets a question wrong, record its tags.
* After five questions, add up to two unused questions for each missed tag.
* Stop after ten total questions at most. The program may stop sooner if it runs out of matching tags.
* Save the final score to `data/quiz_history.json`.

The original CSV files from the Python Q&A dataset are not used directly because they contain long written answers, not ready-made multiple-choice choices. Alexandra can work on reviewing or replacing the small JSON question bank later.

## How this relates to the diagram

The UML diagram says `correct_answer: str`; our project uses `correct_answers: list[str]` so four questions with multiple correct answers are supported. We also added `tags` and a practice-question rule. Everything else follows the same main class responsibilities.

## Team work

* Khant: `Question` and `Quiz` in `models.py`.
* Alexandra: `data/questions.json`.
* Yogi: website and Flask code in `app.py`, with HTML in `templates/`.
* Shared: project structure, question loading, and history storage.

This is a learning/demo project. For public deployment, use a secure secret key and production server instead of Flask debug mode.

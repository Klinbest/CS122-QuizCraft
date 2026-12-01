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

## Run it on Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

## What the classes do

| File | Class | Job |
| --- | --- | --- |
| `models.py` | `Question` | Stores the question and checks the answer. |
| `models.py` | `Quiz` | Manages question order and score, and adds practice for missed tags. |
| `models.py` | `QuizResult` | Stores the final score and name. |
| `models.py` | `InvalidQuestionError` | Lets us show a clear error for bad question data. |
| `question_loader.py` | `QuestionLoader` | Reads questions from a JSON file. |
| `user_database.py` | `UserDatabase` | Creates and finds users, and saves and loads their quiz results in SQLite. |
| `history_manager.py` | `HistoryManager` | Original JSON history implementation, retained for reference. |
| `app.py` | `FlaskApp` | Connects website URLs to Python methods. |

## User profiles and history

* Choose New User and enter a unique username, or choose Returning User and enter an existing username.
* Usernames are matched without regard to uppercase or lowercase letters.
* SQLite creates the local `data/quizcraft.db` file automatically. Python includes SQLite; Matplotlib is installed from `requirements.txt` for the progress graph.
* Each user sees their own completed quizzes, average score, and best score. Switch User returns to the welcome page.
* If `data/quiz_history.json` exists, its scores and usernames are imported once into a new database. The JSON file is not deleted.
* Returning users can take more quizzes. An unfinished quiz can be continued while the same browser session is active, but switching users clears that unfinished quiz.
* This is a classroom profile lookup, not secure authentication. Anyone who knows a username can open that profile. Do not expose it publicly without proper authentication.

## Progress analytics

* History displays a Matplotlib line graph of the latest 30 quiz scores in attempt order.
* The weakest topics table ranks up to five missed topics by lowest accuracy (correct answers divided by attempted questions for that tag).
* A question with multiple tags counts once for each tag. Starting and extra practice questions both count.
* Topic results are saved in SQLite when a quiz is completed. The new table is created automatically in existing databases; past scores remain intact.
* Older quiz results have no topic details and are included only in the score graph and score history.
* Each user sees only their own profile's score and topic data.

## Quiz rules

* Topic selection is optional. If no topics are selected, the quiz uses the full question dataset.
* Start with up to five random questions from the available question pool.
* When a student gets a question wrong, record its tags.
* After the starting questions, add up to two unused questions for each missed tag. Practice stays within the selected topics, if any.
* Stop after ten total questions at most. The program may stop sooner if it runs out of matching tags.
* Save the final score to the signed-in user in `data/quizcraft.db`.

The original CSV files from the Python Q&A dataset are not used directly because they contain long written answers, not ready-made multiple-choice choices. Alexandra can work on reviewing or replacing the small JSON question bank later.

## How this relates to the diagram

The UML diagram says `correct_answer: str`; our project uses `correct_answers: list[str]` so four questions with multiple correct answers are supported. We also added `tags` and a practice-question rule. Everything else follows the same main class responsibilities.

## Team work

* Khant: `Question` and `Quiz` in `models.py`.
* Alexandra: `data/questions.json`.
* Yogi: website and Flask code in `app.py`, with HTML in `templates/`.
* Shared: project structure, question loading, and history storage.

This is a learning/demo project. For public deployment, use a secure secret key and production server instead of Flask debug mode.

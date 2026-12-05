# CS122 Project: QuizCraft

This adaptive Python quiz website follows our UML class diagram. The questions are stored in `data/questions.json`.
## Requirements
* Python 3.10 or newer (the project was developed and tested with Python 3.13). Download it from python.org if it is not already installed. On Windows, check "Add Python to PATH" during installation.
* A web browser such as Chrome, Firefox, Edge, or Safari.
* Flask 3.x and Matplotlib 3.x, listed in the project's requirements.txt file. SQLite is built into Python, so no database software is needed.
## How to run it on a Mac (VS Code terminal)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

To stop the server, return to the terminal and press Ctrl+C. To leave the virtual environment, type
```bash
deactivate
```

Run the unit tests:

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
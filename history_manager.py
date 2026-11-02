import json
from pathlib import Path
from models import QuizResult


class HistoryManager:
    def __init__(self, history_path):
        self.history_path = Path(history_path)

    def save(self, result):
        old_results = self.load()
        old_results.append(result)
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.history_path, "w", encoding="utf-8") as file:
            json.dump([item.to_dict() for item in old_results], file, indent=2)

    def load(self):
        if not self.history_path.exists():
            return []
        with open(self.history_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        return [QuizResult.from_dict(row) for row in data]

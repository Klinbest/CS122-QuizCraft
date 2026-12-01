import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from models import QuizResult


class UserDatabase:
    def __init__(self, history_path, old_history_path=None):
        self.history_path = Path(history_path)
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                username_key TEXT NOT NULL UNIQUE
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS quiz_results (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                category TEXT NOT NULL,
                time TEXT NOT NULL
            )""")
            # Import the old JSON history only once, if it exists.
            if db.execute("PRAGMA user_version").fetchone()[0] == 0:
                if old_history_path and Path(old_history_path).exists():
                    with open(old_history_path, encoding="utf-8") as file:
                        rows = json.load(file)
                    for row in rows:
                        result = QuizResult.from_dict(row)
                        name = result.username.strip() or "Student"
                        db.execute("INSERT OR IGNORE INTO users (username, username_key) VALUES (?, ?)",
                                   (name, name.casefold()))
                        user_id = db.execute("SELECT id FROM users WHERE username_key = ?",
                                             (name.casefold(),)).fetchone()[0]
                        self.insert_result(db, user_id, result)
                db.execute("PRAGMA user_version = 1")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.history_path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def create_user(self, username):
        username = username.strip()
        if not username or len(username) > 40:
            return None
        with self.connect() as db:
            try:
                cursor = db.execute("INSERT INTO users (username, username_key) VALUES (?, ?)",
                                    (username, username.casefold()))
            except sqlite3.IntegrityError:
                return None
            return {"id": cursor.lastrowid, "username": username}

    def find_user(self, username):
        with self.connect() as db:
            row = db.execute("SELECT id, username FROM users WHERE username_key = ?",
                             (username.strip().casefold(),)).fetchone()
            return dict(row) if row else None

    def insert_result(self, db, user_id, result):
        db.execute("""INSERT INTO quiz_results (user_id, score, total, category, time)
                      VALUES (?, ?, ?, ?, ?)""",
                   (user_id, result.score, result.total, result.category, result.time))

    def save(self, result, user_id):
        with self.connect() as db:
            self.insert_result(db, user_id, result)

    def load(self, user_id):
        with self.connect() as db:
            rows = db.execute("""SELECT u.username, r.score, r.total, r.category, r.time
                FROM quiz_results r JOIN users u ON r.user_id = u.id
                WHERE r.user_id = ? ORDER BY r.id DESC""", (user_id,)).fetchall()
            return [QuizResult.from_dict(dict(row)) for row in rows]

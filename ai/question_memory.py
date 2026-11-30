
import sqlite3

from pathlib import Path
from contextlib import closing


class QuestionMemory:

    def __init__(self, db_path=None):

        if db_path is None:

            db_path = (
                Path(__file__).resolve().parent
                / "question_memory.db"
            )

        self.db_path = db_path

        self.create_database()

    def create_database(self):

        with closing(
            sqlite3.connect(self.db_path)
        ) as conn:

            with conn:

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS
                    generated_questions (

                        id INTEGER PRIMARY KEY AUTOINCREMENT,

                        level TEXT NOT NULL,

                        game TEXT NOT NULL,

                        topic TEXT NOT NULL,

                        question TEXT NOT NULL,

                        normalized_question TEXT NOT NULL UNIQUE,

                        created_at DATETIME
                        DEFAULT CURRENT_TIMESTAMP

                    )
                """)

    def normalize(self, text):

        return " ".join(
            text.casefold().split()
        ).rstrip(".!?")

    def save_question(
        self, level, game, topic, question
    ):

        with closing(
            sqlite3.connect(self.db_path)
        ) as conn:

            with conn:

                cursor = conn.execute("""
                    INSERT OR IGNORE INTO generated_questions
                    (
                        level,
                        game,
                        topic,
                        question,
                        normalized_question
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    level,
                    game,
                    topic,
                    question,
                    self.normalize(question)
                ))

                return cursor.rowcount == 1

    def was_asked(self, question):

        with closing(
            sqlite3.connect(self.db_path)
        ) as conn:

            result = conn.execute("""
                SELECT 1
                FROM generated_questions
                WHERE normalized_question = ?
            """, (
                self.normalize(question),
            )).fetchone()

            return result is not None

    def get_recent_questions(self, limit=20):

        with closing(
            sqlite3.connect(self.db_path)
        ) as conn:

            rows = conn.execute("""
                SELECT question
                FROM generated_questions
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

            return [row[0] for row in rows]

    def count_questions(self):

        with closing(
            sqlite3.connect(self.db_path)
        ) as conn:

            result = conn.execute("""
                SELECT COUNT(*)
                FROM generated_questions
            """).fetchone()

            return result[0]


import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import contextmanager


class StudentMemory:

    def __init__(self, db_path=None):

        if db_path is None:
            db_path = (
                Path(__file__).resolve().parent
                / "student_memory.db"
            )

        self.db_path = db_path
        self.create_database()

    @contextmanager
    def connect(self):

        conn = sqlite3.connect(self.db_path)

        try:
            yield conn
            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    def create_database(self):

        with self.connect() as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS learning_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student TEXT NOT NULL,
                    level TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    correct INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def save_answer(self, student, level, topic,
                    question, answer, correct):

        if not isinstance(correct, bool):
            raise ValueError("correct must be True or False")

        with self.connect() as conn:

            conn.execute("""
                INSERT INTO learning_history
                (student, level, topic, question, answer, correct)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                student,
                level,
                topic,
                question,
                answer,
                int(correct)
            ))

    def was_asked(self, student, question):

        with self.connect() as conn:

            result = conn.execute("""
                SELECT 1 FROM learning_history
                WHERE student = ? AND question = ?
                LIMIT 1
            """, (student, question)).fetchone()

        return result is not None

    def get_weak_topics(self, student):

        with self.connect() as conn:

            results = conn.execute("""
                SELECT topic, COUNT(*) AS mistakes
                FROM learning_history
                WHERE student = ? AND correct = 0
                GROUP BY topic
                ORDER BY mistakes DESC
            """, (student,)).fetchall()

        return results

    def get_progress(self, student):

        with self.connect() as conn:

            total, correct = conn.execute("""
                SELECT COUNT(*), COALESCE(SUM(correct), 0)
                FROM learning_history
                WHERE student = ?
            """, (student,)).fetchone()

        accuracy = (correct / total * 100) if total else 0

        return {
            "total_questions": total,
            "correct_answers": correct,
            "accuracy": round(accuracy, 2)
        }


# Test the memory system

if __name__ == "__main__":

    with TemporaryDirectory() as temp_dir:

        db_path = Path(temp_dir) / "test_memory.db"
        memory = StudentMemory(db_path)

        memory.save_answer(
            "TestStudent",
            "A2",
            "Dativ",
            "Ich helfe ... Mann.",
            "den",
            False
        )

        memory.save_answer(
            "TestStudent",
            "A2",
            "Dativ",
            "Wir helfen ... Frau.",
            "der",
            True
        )

        print("Already asked:")
        print(memory.was_asked(
            "TestStudent", "Ich helfe ... Mann."
        ))

        print("\nWeak topics:")
        print(memory.get_weak_topics("TestStudent"))

        print("\nStudent progress:")
        print(memory.get_progress("TestStudent"))

    print("\nMemory test completed successfully!")


import sqlite3
import secrets

from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing


class StudentProfile:

    VALID_LEVELS = ["A1", "A2", "B1", "B2", "C1"]

    def __init__(self, db_path=None):

        if db_path is None:
            db_path = (
                Path(__file__).resolve().parent
                / "student_memory.db"
            )

        self.db_path = db_path
        self.create_database()

    def create_database(self):

        with closing(sqlite3.connect(self.db_path)) as conn:

            with conn:

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS student_profiles (
                        student_id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        level TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)

    def generate_student_id(self):

        return str(100000 + secrets.randbelow(900000))

    def create_profile(self, name, level="B1"):

        name = name.strip()
        level = level.strip().upper()

        if not name:
            raise ValueError("Name darf nicht leer sein.")

        if level not in self.VALID_LEVELS:
            raise ValueError("Ungültiges Sprachniveau.")

        with closing(sqlite3.connect(self.db_path)) as conn:

            with conn:

                for _ in range(100):

                    student_id = self.generate_student_id()

                    result = conn.execute("""
                        INSERT INTO student_profiles
                        (student_id, name, level)
                        VALUES (?, ?, ?)
                        ON CONFLICT(student_id) DO NOTHING
                    """, (student_id, name, level))

                    if result.rowcount == 1:
                        break

                else:
                    raise RuntimeError(
                        "Keine freie Lern-ID konnte erstellt werden."
                    )

        return self.get_profile(student_id)

    def get_profile(self, student_id):

        with closing(sqlite3.connect(self.db_path)) as conn:

            conn.row_factory = sqlite3.Row

            result = conn.execute("""
                SELECT * FROM student_profiles
                WHERE student_id = ?
            """, (student_id,)).fetchone()

        if result is None:
            return None

        return dict(result)

    def update_level(self, student_id, new_level):

        new_level = new_level.strip().upper()

        if new_level not in self.VALID_LEVELS:
            raise ValueError("Ungültiges Sprachniveau.")

        with closing(sqlite3.connect(self.db_path)) as conn:

            with conn:

                result = conn.execute("""
                    UPDATE student_profiles
                    SET level = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE student_id = ?
                """, (new_level, student_id))

                if result.rowcount == 0:
                    raise ValueError("Profil nicht gefunden.")

        return self.get_profile(student_id)


# Test the student profile system

if __name__ == "__main__":

    with TemporaryDirectory() as temp_dir:

        db_path = Path(temp_dir) / "test_profiles.db"

        profiles = StudentProfile(db_path)

        # Create two different students

        student_a = profiles.create_profile(
            "Student A", "A2"
        )

        student_b = profiles.create_profile(
            "Student B", "B2"
        )

        print("Student A:")
        print("ID:", student_a["student_id"])
        print("Name:", student_a["name"])
        print("Level:", student_a["level"])

        print("\nStudent B:")
        print("ID:", student_b["student_id"])
        print("Name:", student_b["name"])
        print("Level:", student_b["level"])

        # Verify the numerical IDs

        assert len(student_a["student_id"]) == 6
        assert student_a["student_id"].isdigit()

        assert len(student_b["student_id"]) == 6
        assert student_b["student_id"].isdigit()

        assert student_a["student_id"] != student_b["student_id"]

        # Update Student A's level

        profiles.update_level(
            student_a["student_id"], "B1"
        )

        # Simulate restarting the program

        profiles = StudentProfile(db_path)

        returning_student = profiles.get_profile(
            student_a["student_id"]
        )

        other_student = profiles.get_profile(
            student_b["student_id"]
        )

        print("\nReturning student:")
        print(
            returning_student["name"],
            returning_student["level"]
        )

        print("\nOther student:")
        print(
            other_student["name"],
            other_student["level"]
        )

        assert returning_student["level"] == "B1"
        assert other_student["level"] == "B2"

    print("\nStudent profile test completed!")

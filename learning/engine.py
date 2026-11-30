
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from learning.question_selector import QuestionSelector
from learning.validator import QuestionValidator
from learning.memory import StudentMemory
from learning.profile import StudentProfile
from learning.adaptive import AdaptiveLearning


class LearningEngine:

    def __init__(self, memory=None, ai=None):

        self.selector = QuestionSelector(memory)
        self.validator = QuestionValidator()
        self.ai = ai

        self.profiles = StudentProfile(
            self.selector.memory.db_path
        )

        self.current_student = None

    def create_student(self, name, level="B1"):

        profile = self.profiles.create_profile(
            name, level
        )

        self.load_student(profile["student_id"])

        return profile

    def load_student(self, student_id):

        profile = self.profiles.get_profile(student_id)

        if profile is None:
            raise ValueError("Studentenprofil nicht gefunden.")

        self.current_student = student_id

        self.selector.adaptive = AdaptiveLearning(
            start_level=profile["level"]
        )

        return profile

    def normalize(self, text):

        text = text.lower().strip()
        text = re.sub(r"[^\w\s]", "", text)

        return " ".join(text.split())

    def get_question(self, student, level=None):

        if self.current_student is not None:
            if student != self.current_student:
                raise ValueError("Falsches Studentenprofil.")

        for _ in range(10):

            exercise = self.selector.get_question(
                student, level
            )

            valid, errors = self.validator.validate(
                exercise
            )

            if valid:
                return exercise

            print("Rejected question:", errors)

        raise RuntimeError(
            "Keine gültige Frage gefunden."
        )

    def evaluate_answer(self, exercise, answer):

        normalized_answer = self.normalize(answer)

        expected_answers = [
            self.normalize(item)
            for item in exercise["answers"]
        ]

        # Rule-based evaluation

        if normalized_answer in expected_answers:

            return {
                "correct": True,
                "feedback": "Sehr gut! Das ist richtig.",
                "source": "rule-based"
            }

        # AI evaluation

        if self.ai is not None:

            try:

                result = self.ai.evaluate_answer(
                    exercise["question"],
                    exercise["answers"][0],
                    answer
                )

                if (
                    isinstance(result, dict)
                    and isinstance(result.get("correct"), bool)
                    and isinstance(result.get("feedback"), str)
                ):

                    return {
                        "correct": result["correct"],
                        "feedback": result["feedback"],
                        "source": "AI"
                    }

            except Exception as error:

                print("AI evaluation error:", error)

        return {
            "correct": None,
            "feedback": (
                "Ich konnte deine Antwort nicht sicher bewerten. "
                "Eine mögliche richtige Antwort ist: "
                + exercise["answers"][0]
            ),
            "source": "fallback"
        }

    def process_answer(self, student, exercise, answer):

        if self.current_student is not None:
            if student != self.current_student:
                raise ValueError("Falsches Studentenprofil.")

        result = self.evaluate_answer(exercise, answer)

        if isinstance(result["correct"], bool):

            self.selector.record_answer(
                student,
                exercise,
                answer,
                result["correct"]
            )

            # Save the updated language level

            if self.current_student == student:

                self.profiles.update_level(
                    student,
                    self.get_level()
                )

        return result

    def get_progress(self, student):

        return self.selector.get_progress(student)

    def get_level(self):

        return self.selector.adaptive.get_level()


# Test the integrated learning engine

if __name__ == "__main__":

    with TemporaryDirectory() as temp_dir:

        db_path = Path(temp_dir) / "test_engine.db"

        memory = StudentMemory(db_path)
        engine = LearningEngine(memory=memory)

        # Create two student profiles

        student_a = engine.create_student(
            "Student A", "A2"
        )

        student_b = engine.create_student(
            "Student B", "B2"
        )

        # Load Student A

        engine.load_student(student_a["student_id"])

        print("Student A starting level:")
        print(engine.get_level())

        # Simulate three correct answers

        for i in range(3):

            exercise = engine.get_question(
                student_a["student_id"]
            )

            result = engine.process_answer(
                student_a["student_id"],
                exercise,
                exercise["answers"][0]
            )

            print(
                f"Question {i + 1}:",
                result["correct"],
                "| Level:",
                engine.get_level()
            )

        print("\nStudent A progress:")
        print(
            engine.get_progress(
                student_a["student_id"]
            )
        )

        # Simulate restarting the program

        engine = LearningEngine(
            memory=StudentMemory(db_path)
        )

        engine.load_student(student_a["student_id"])

        print("\nReturning Student A:")
        print("Saved level:", engine.get_level())

        assert engine.get_level() == "B1"

        # Check Student B

        engine.load_student(student_b["student_id"])

        print("\nStudent B:")
        print("Saved level:", engine.get_level())

        assert engine.get_level() == "B2"

    print("\nProfile integration test completed!")

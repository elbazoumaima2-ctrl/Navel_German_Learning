
import random

from learning.templates import QuestionTemplates
from learning.question_bank import QuestionBank
from learning.adaptive import AdaptiveLearning
from learning.memory import StudentMemory


class QuestionSelector:

    def __init__(self, memory=None):

        self.templates = QuestionTemplates()
        self.bank = QuestionBank()
        self.adaptive = AdaptiveLearning()

        self.memory = (
            memory if memory is not None
            else StudentMemory()
        )

    def get_question(self, student, level=None):

        if level is None:
            level = self.adaptive.get_level()

        # Identify the student's weaknesses

        weak_topics = self.memory.get_weak_topics(student)

        preferred_topic = (
            weak_topics[0][0] if weak_topics else None
        )

        candidates = []

        # Generate dynamic questions for every level

        for _ in range(100):

            exercise = self.templates.generate(level)

            candidates.append(exercise)

        # Add questions from the static question bank

        for question in self.bank.questions.get(level, []):

            exercise = question.copy()
            exercise["level"] = level

            candidates.append(exercise)

        # Remove duplicate questions

        unique_questions = {}

        for exercise in candidates:

            unique_questions[exercise["question"]] = exercise

        candidates = list(unique_questions.values())

        if not candidates:

            raise RuntimeError(
                "Keine Aufgaben verfügbar."
            )

        # Randomize the question order

        random.shuffle(candidates)

        # Prioritize previously unanswered questions

        new_questions = [
            exercise for exercise in candidates
            if not self.memory.was_asked(
                student, exercise["question"]
            )
        ]

        if new_questions:

            # Prioritize weak topics among new questions

            if preferred_topic:

                targeted_questions = [
                    exercise for exercise in new_questions
                    if exercise["topic"] == preferred_topic
                ]

                if targeted_questions:

                    return targeted_questions[0]

            return new_questions[0]

        # Revision when no new candidate is available

        if preferred_topic:

            targeted_questions = [
                exercise for exercise in candidates
                if exercise["topic"] == preferred_topic
            ]

            if targeted_questions:

                candidates = targeted_questions

        exercise = random.choice(candidates).copy()

        exercise["revision"] = True

        return exercise

    def record_answer(
        self, student, exercise, answer, correct
    ):

        if not isinstance(correct, bool):
            return

        self.memory.save_answer(
            student,
            exercise["level"],
            exercise["topic"],
            exercise["question"],
            answer,
            correct
        )

        self.adaptive.update(correct)

    def get_progress(self, student):

        return self.memory.get_progress(student)


# Test the intelligent question selector

if __name__ == "__main__":

    from pathlib import Path
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as temp_dir:

        db_path = Path(temp_dir) / "test_selector.db"

        memory = StudentMemory(db_path)

        selector = QuestionSelector(memory)

        for level in ["A1", "A2", "B1", "B2", "C1"]:

            print(f"\n--- Niveau {level} ---")

            student = f"test_student_{level}"

            previous_questions = set()

            for i in range(3):

                exercise = selector.get_question(
                    student, level
                )

                question = exercise["question"]

                print(f"\nQuestion {i + 1}:")
                print(question)

                assert exercise["level"] == level

                assert question not in previous_questions

                previous_questions.add(question)

                selector.record_answer(
                    student,
                    exercise,
                    exercise["answers"][0],
                    True
                )

            print(
                "\nProgress:",
                selector.get_progress(student)
            )

    print("\nIntelligent question selector test completed!")

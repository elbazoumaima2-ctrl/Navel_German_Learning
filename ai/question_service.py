
from ai.question_generator import AIQuestionGenerator
from ai.question_validator import AIQuestionValidator
from ai.question_memory import QuestionMemory


class AIQuestionService:

    def __init__(self):

        self.generator = AIQuestionGenerator()
        self.validator = AIQuestionValidator()
        self.memory = QuestionMemory()

        self.previous_questions = []
        self.max_attempts = 3

    def get_question(
        self,
        level="B1",
        game="grammar",
        topic="Alltag"
    ):

        rejected_questions = []

        for attempt in range(self.max_attempts):

            print(
                f"Generierungsversuch "
                f"{attempt + 1}/{self.max_attempts}"
            )

            history = self.memory.get_recent_questions()

            question = self.generator.generate(
                level=level,
                game=game,
                topic=topic,
                previous_questions=(
                    list(reversed(history))
                    + rejected_questions
                )
            )

            if question is None:
                continue

            if self.memory.was_asked(
                question["question"]
            ):

                print("Diese Frage existiert bereits.")

                rejected_questions.append(
                    question["question"]
                )

                continue

            if not self.validator.validate(question):

                print("Frage wurde abgelehnt.")

                rejected_questions.append(
                    question["question"]
                )

                continue

            saved = self.memory.save_question(
                level=level,
                game=game,
                topic=topic,
                question=question["question"]
            )

            if not saved:
                continue

            self.previous_questions.append(
                question["question"]
            )

            print("Neue Frage gespeichert.")

            return question

        print("Keine geeignete Frage gefunden.")

        return None

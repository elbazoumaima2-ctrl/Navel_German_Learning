
from ai.question_validator import AIQuestionValidator


validator = AIQuestionValidator()


correct_question = {
    "level": "A1",
    "topic": "Artikel",
    "question": "Welchen Artikel hat das Wort Tisch?",
    "answers": ["der"],
    "hint": "Das Wort ist maskulin."
}


incorrect_question = {
    "level": "A1",
    "topic": "Artikel",
    "question": "Welchen Artikel hat das Wort Tisch?",
    "answers": ["die"],
    "hint": "Das Wort ist feminin."
}


print("\nTEST 1: Correct question")

print(
    "Result:",
    validator.validate(correct_question)
)


print("\nTEST 2: Incorrect question")

print(
    "Result:",
    validator.validate(incorrect_question)
)

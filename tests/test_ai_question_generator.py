
from ai.question_generator import AIQuestionGenerator


generator = AIQuestionGenerator()

previous_questions = []

for i in range(3):

    question = generator.generate(
        level="B1",
        game="daily_mission",
        topic="Universität",
        previous_questions=previous_questions
    )

    print("\n" + "=" * 45)
    print(f"QUESTION {i + 1}")
    print("=" * 45)

    if question:

        print("Level:", question["level"])
        print("Topic:", question["topic"])
        print("Question:", question["question"])
        print("Answers:", question["answers"])
        print("Hint:", question["hint"])

        previous_questions.append(
            question["question"]
        )

    else:

        print("Question generation failed.")

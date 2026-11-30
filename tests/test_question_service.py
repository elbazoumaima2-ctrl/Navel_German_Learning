
from ai.question_service import AIQuestionService


service = AIQuestionService()


for i in range(3):

    print("\n" + "=" * 45)
    print(f"QUESTION {i + 1}")
    print("=" * 45)

    question = service.get_question(
        level="B1",
        game="daily_mission",
        topic="Universität"
    )

    if question:

        print("Level:", question["level"])
        print("Thema:", question["topic"])
        print("Frage:", question["question"])
        print("Antworten:", question["answers"])
        print("Hinweis:", question["hint"])

    else:

        print("Keine gültige Frage verfügbar.")


print("\nGespeicherte Fragen:")

for question in service.previous_questions:

    print("-", question)

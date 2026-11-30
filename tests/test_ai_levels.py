
from ai.question_generator import AIQuestionGenerator


generator = AIQuestionGenerator()

levels = ["A1", "A2", "B1", "B2", "C1"]

games = [
    ("grammar", "Grammatik"),
    ("escape_room", "Wortschatz"),
    ("daily_mission", "Alltag")
]

previous_questions = []

successful = 0
failed = 0

for level in levels:

    for game, topic in games:

        print("\n" + "=" * 50)
        print(f"Level: {level} | Game: {game}")
        print("=" * 50)

        question = generator.generate(
            level=level,
            game=game,
            topic=topic,
            previous_questions=previous_questions
        )

        if question is None:

            print("FAILED")
            failed += 1
            continue

        print("Frage:", question["question"])
        print("Antwort:", question["answers"])
        print("Hinweis:", question["hint"])

        previous_questions.append(
            question["question"]
        )

        successful += 1

print("\n" + "=" * 50)
print("TEST RESULTS")
print("=" * 50)

print("Successful:", successful)
print("Failed:", failed)
print("Total:", successful + failed)

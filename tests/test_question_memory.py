
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.question_memory import QuestionMemory


with TemporaryDirectory() as folder:

    db_path = Path(folder) / "test_memory.db"

    memory = QuestionMemory(db_path)

    question = "Welchen Artikel hat das Wort Tisch?"

    memory.save_question(
        level="A1",
        game="grammar",
        topic="Artikel",
        question=question
    )

    print("TEST 1: Question saved")
    print("Result:", memory.was_asked(question))

    # Simulate restarting the application

    memory = QuestionMemory(db_path)

    print("\nTEST 2: Memory after restart")
    print("Result:", memory.was_asked(question))

    # Try saving the same question again

    memory.save_question(
        level="A1",
        game="grammar",
        topic="Artikel",
        question=question
    )

    print("\nTEST 3: Duplicate prevention")
    print("Total questions:", memory.count_questions())

    print("\nTEST 4: Question history")
    print(memory.get_recent_questions())

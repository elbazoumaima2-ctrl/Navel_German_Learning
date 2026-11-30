
import re


class QuestionValidator:

    def __init__(self):

        self.valid_levels = ["A1", "A2", "B1", "B2", "C1"]

        self.dativ_articles = {
            "mann": "dem",
            "frau": "der",
            "kind": "dem",
            "lehrer": "dem",
            "studentin": "der",
            "professor": "dem",
            "nachbarin": "der",
            "freund": "dem",
            "kindern": "den",
            "lehrerin": "der"
        }

    def validate(self, exercise):

        errors = []

        # 1. Check the question structure

        if not isinstance(exercise, dict):
            return False, ["Invalid question format"]

        required_fields = [
            "level",
            "topic",
            "question",
            "answers",
            "hint"
        ]

        for field in required_fields:

            if field not in exercise:
                errors.append(f"Missing field: {field}")

        if errors:
            return False, errors

        # 2. Check the language level

        if exercise["level"] not in self.valid_levels:
            errors.append("Invalid language level")

        # 3. Check text fields

        for field in ["topic", "question", "hint"]:

            value = exercise[field]

            if not isinstance(value, str) or not value.strip():
                errors.append(f"Invalid field: {field}")

        # 4. Check answers

        answers = exercise["answers"]

        if not isinstance(answers, list) or not answers:

            errors.append("Missing or invalid answers")

        elif not all(
            isinstance(answer, str) and answer.strip()
            for answer in answers
        ):

            errors.append("Invalid answer content")

        if errors:
            return False, errors

        # 5. Check supported Dativ exercises

        if exercise["topic"] == "Dativ":

            question = exercise["question"].lower()

            match = re.search(
                r"\.\.\.\s+(\w+)\s*[.!?]?\s*$",
                question
            )

            if match:

                noun = match.group(1)

                expected = self.dativ_articles.get(noun)

                if expected:

                    actual = answers[0].strip().lower()

                    if actual != expected:

                        errors.append(
                            f"Incorrect Dativ article: "
                            f"expected '{expected}', "
                            f"received '{actual}'"
                        )

        return len(errors) == 0, errors


# Test the validation engine

if __name__ == "__main__":

    validator = QuestionValidator()

    valid_question = {
        "level": "A2",
        "topic": "Dativ",
        "question": "Ich helfe ... Mann.",
        "answers": ["dem"],
        "hint": "Das Verb helfen verlangt den Dativ."
    }

    invalid_question = {
        "level": "A2",
        "topic": "Dativ",
        "question": "Ich helfe ... Mann.",
        "answers": ["den"],
        "hint": "Das Verb helfen verlangt den Dativ."
    }

    incomplete_question = {
        "level": "A2",
        "question": "Ich helfe ... Mann."
    }

    print("Test 1: Correct question")
    print(validator.validate(valid_question))

    print("\nTest 2: Incorrect grammar")
    print(validator.validate(invalid_question))

    print("\nTest 3: Incomplete question")
    print(validator.validate(incomplete_question))

    print("\nValidation test completed!")

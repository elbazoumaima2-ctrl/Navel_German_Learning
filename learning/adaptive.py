
class AdaptiveLearning:

    LEVELS = ["A1", "A2", "B1", "B2", "C1"]

    def __init__(self, start_level="B1"):

        self.levels = self.LEVELS.copy()

        self.correct_streak = 0
        self.incorrect_streak = 0

        self.total_questions = 0
        self.correct_answers = 0

        self.set_level(start_level)

    def set_level(self, level):

        level = level.strip().upper()

        if level not in self.levels:
            raise ValueError("Ungültiges Sprachniveau.")

        self.level_index = self.levels.index(level)

        self.correct_streak = 0
        self.incorrect_streak = 0

    def get_level(self):

        return self.levels[self.level_index]

    def update(self, correct):

        if not isinstance(correct, bool):
            return self.get_level()

        self.total_questions += 1

        if correct:

            self.correct_answers += 1
            self.correct_streak += 1
            self.incorrect_streak = 0

            # Increase difficulty

            if self.correct_streak >= 3:

                if self.level_index < len(self.levels) - 1:
                    self.level_index += 1

                self.correct_streak = 0

        else:

            self.incorrect_streak += 1
            self.correct_streak = 0

            # Decrease difficulty

            if self.incorrect_streak >= 2:

                if self.level_index > 0:
                    self.level_index -= 1

                self.incorrect_streak = 0

        return self.get_level()

    def get_accuracy(self):

        if self.total_questions == 0:
            return 0.0

        return round(
            self.correct_answers
            / self.total_questions * 100,
            2
        )


# Test adaptive learning

if __name__ == "__main__":

    adaptive = AdaptiveLearning(start_level="A2")

    print("Starting level:", adaptive.get_level())

    answers = [True, True, True, False, False]

    for i, answer in enumerate(answers, start=1):

        level = adaptive.update(answer)

        print(
            f"Answer {i}: {answer} | Level: {level}"
        )

    print("\nAccuracy:", adaptive.get_accuracy(), "%")

    adaptive.set_level("C1")

    print("Loaded profile level:", adaptive.get_level())

    assert adaptive.get_level() == "C1"

    print("\nAdaptive learning test completed!")

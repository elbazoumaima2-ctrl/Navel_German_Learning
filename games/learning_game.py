
from learning.engine import LearningEngine
from ai.ai_engine import AIEngine


class LearningGame:

    def __init__(self, navel):

        self.navel = navel
        self.ai = AIEngine()
        self.engine = LearningEngine(ai=self.ai)

    def register_student(self):

        self.navel.speak(
            "Wie möchtest du genannt werden?"
        )

        name = self.navel.listen()

        if not name or not name.strip():
            name = "Gast"

        self.navel.speak(
            "Bitte wähle dein Sprachniveau "
            "zwischen A1 und C1."
        )

        print("\nVerfügbare Niveaus: A1, A2, B1, B2, C1")

        while True:

            level = input("Sprachniveau: ").strip().upper()

            if level in ["A1", "A2", "B1", "B2", "C1"]:
                break

            print("Bitte gib ein gültiges Niveau ein.")

        profile = self.engine.create_student(
            name.strip(), level
        )

        print("\n--- Dein Studentenprofil ---")
        print("Name:", profile["name"])
        print("Niveau:", profile["level"])
        print("Profil-ID:", profile["student_id"])
        print("Bitte speichere deine Profil-ID!")

        self.navel.speak(
            f"Dein Profil wurde erstellt, {name}. "
            "Bitte speichere deine Profil-ID "
            "für deinen nächsten Besuch.",
            emotion="happy"
        )

        return profile

    def login_student(self):

        self.navel.speak(
            "Bitte gib deine Profil-ID ein."
        )

        student_id = input(
            "Profil-ID: "
        ).strip().lower()

        try:

            profile = self.engine.load_student(
                student_id
            )

        except ValueError:

            self.navel.speak(
                "Ich konnte dein Profil nicht finden."
            )

            return None

        self.navel.speak(
            f"Willkommen zurück, {profile['name']}! "
            "Wir machen mit deinem gespeicherten "
            "Sprachniveau weiter.",
            emotion="happy"
        )

        progress = self.engine.get_progress(student_id)

        print("\n--- Gespeichertes Profil ---")
        print("Name:", profile["name"])
        print("Niveau:", profile["level"])
        print("Lernfortschritt:", progress)

        return profile

    def select_profile(self):

        self.navel.speak(
            "Hallo! Willkommen zum Deutschtraining!",
            emotion="happy"
        )

        while True:

            print("\n--- Willkommen bei Navel ---")
            print("1. Neues Profil erstellen")
            print("2. Bestehendes Profil öffnen")
            print("3. Beenden")

            choice = input("Auswahl: ").strip()

            if choice == "1":

                return self.register_student()

            elif choice == "2":

                profile = self.login_student()

                if profile is not None:
                    return profile

            elif choice == "3":

                return None

            else:

                print("Ungültige Auswahl.")

    def play(self):

        profile = self.select_profile()

        if profile is None:

            self.navel.speak("Bis zum nächsten Mal!")
            return

        student_id = profile["student_id"]
        name = profile["name"]

        self.navel.speak(
            f"Hallo {name}! "
            "Wir machen fünf Deutschübungen. "
            "Du kannst jederzeit Stopp sagen."
        )

        correct_answers = 0
        total_questions = 0

        for i in range(5):

            level = self.engine.get_level()

            exercise = self.engine.get_question(
                student_id
            )

            question = exercise["question"]

            if exercise["topic"] == "Dativ":

                question = question.replace(
                    "Ergänze den Artikel:",
                    "Ergänze den bestimmten Artikel:"
                )

            print(f"\n--- Übung {i + 1} ---")
            print("Niveau:", level)
            print("Thema:", exercise["topic"])

            self.navel.speak(
                f"Aufgabe Nummer {i + 1}."
            )

            self.navel.speak(question)

            answer = self.navel.listen()

            if not answer or not answer.strip():

                self.navel.speak(
                    "Ich habe dich leider nicht verstanden."
                )

                continue

            command = answer.strip().lower().rstrip(".!?")

            if command in [
                "stopp", "stop", "beenden", "ende"
            ]:

                self.navel.speak(
                    "Natürlich! Dein Fortschritt bleibt gespeichert."
                )

                break

            result = self.engine.process_answer(
                student_id,
                exercise,
                answer
            )

            print("Antwort:", answer)
            print("Ergebnis:", result["correct"])
            print("Bewertung:", result["source"])

            if result["correct"] is True:

                correct_answers += 1
                total_questions += 1

                self.navel.speak(
                    result["feedback"],
                    emotion="happy"
                )

            elif result["correct"] is False:

                total_questions += 1

                self.navel.speak(
                    result["feedback"]
                )

                self.navel.speak(
                    "Eine mögliche richtige Antwort ist: "
                    + exercise["answers"][0]
                )

            else:

                self.navel.speak(
                    result["feedback"]
                )

            new_level = self.engine.get_level()

            if new_level != level:

                print(
                    f"Niveau geändert: {level} -> {new_level}"
                )

                if (
                    self.engine.selector.adaptive.LEVELS.index(new_level)
                    > self.engine.selector.adaptive.LEVELS.index(level)
                ):

                    self.navel.speak(
                        "Sehr gut! Wir versuchen jetzt "
                        "etwas schwierigere Aufgaben.",
                        emotion="happy"
                    )

                else:

                    self.navel.speak(
                        "Wir üben jetzt mit etwas "
                        "einfacheren Aufgaben."
                    )

        # Session results

        progress = self.engine.get_progress(
            student_id
        )

        print("\n--- Lernfortschritt ---")
        print("Name:", name)
        print("Profil-ID:", student_id)
        print("Aktuelles Niveau:", self.engine.get_level())
        print("Gesamtfortschritt:", progress)

        self.navel.speak(
            f"Super, {name}! "
            f"Du hast {correct_answers} von "
            f"{total_questions} bewerteten Aufgaben "
            "richtig beantwortet.",
            emotion="happy"
        )

        weak_topics = (
            self.engine.selector.memory.get_weak_topics(
                student_id
            )
        )

        if weak_topics:

            topic = weak_topics[0][0]

            self.navel.speak(
                f"Beim nächsten Mal können wir "
                f"das Thema {topic} weiter üben."
            )

        self.navel.speak(
            "Dein Lernfortschritt wurde gespeichert. "
            "Bis zum nächsten Mal!",
            emotion="happy"
        )


if __name__ == "__main__":

    from robot.simulator import NavelSimulator

    navel = NavelSimulator()

    game = LearningGame(navel)

    game.play()

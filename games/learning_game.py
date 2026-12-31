from ai.intent_recognition import IntentRecognition
from learning.engine import LearningEngine
from learning.memory import StudentMemory
from ai.ai_engine import AIEngine


class LearningGame:

    def __init__(self, navel, session, physical=False):

        self.navel = navel
        self.session = session
        self.physical = physical

        self.ai = AIEngine()

        memory = StudentMemory(
            self.session.profiles.db_path
        )

        self.engine = LearningEngine(
            memory=memory,
            ai=self.ai
        )

    def listen(self):

        return self.navel.get_input(
            "Student (Antwort / Tipp / Wiederholen / Weiter / Stopp): "
        )

    def play(self):

        if not self.session.is_logged_in():

            self.navel.speak(
                "Bitte melde dich zuerst an."
            )

            return

        student_id = self.session.get_student_id()

        profile = self.engine.load_student(student_id)

        name = profile["name"]
        level = profile["level"]

        print("Eingabemodus:", self.navel.get_input_mode())

        self.navel.speak(
            f"Hallo {name}! "
            f"Dein aktuelles Deutschniveau ist {level}. "
            "Wir machen fünf Deutschübungen. "
            "Du kannst mich jederzeit um einen Tipp bitten. "
            "Ich kann eine Frage wiederholen. "
            "Du kannst auch eine Aufgabe überspringen "
            "oder das Training beenden.",
            emotion="happy"
        )

        correct_answers = 0
        total_questions = 0

        try:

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

                empty_attempts = 0

                while True:

                    answer = (self.listen() or "").strip()

                    # Handle silence without ending the exercise

                    if not answer:

                        empty_attempts += 1

                        if empty_attempts >= 3:

                            self.navel.speak(
                                "Du kannst es noch einmal versuchen, "
                                "Tastaturmodus oder Stopp sagen."
                            )

                            empty_attempts = 0

                        else:

                            self.navel.speak(
                                "Bitte noch einmal."
                            )

                        continue

                    empty_attempts = 0

                    # Change input mode without losing the exercise

                    command = IntentRecognition.normalize(
                        answer
                    )

                    if command in [
                        "tastatur",
                        "tastaturmodus"
                    ]:

                        self.navel.set_input_mode(
                            "keyboard"
                        )

                        self.navel.speak(
                            "Der Tastaturmodus ist aktiviert."
                        )

                        continue

                    if command in [
                        "sprachmodus"
                    ]:

                        self.navel.set_input_mode(
                            "voice"
                        )

                        self.navel.speak(
                            "Der Sprachmodus ist aktiviert."
                        )

                        continue

                    intent = IntentRecognition.recognize(
                        answer,
                        allowed=[
                            "stop",
                            "hint",
                            "repeat",
                            "continue"
                        ]
                    )

                    print("Erkannte Absicht:", intent)

                    # Ignore empty recognition results

                    if intent == "empty":

                        self.navel.speak(
                            "Bitte noch einmal."
                        )

                        continue

                    # Repeat only when requested

                    if intent == "repeat":

                        self.navel.speak(question)

                        continue

                    # Give a hint without changing the question

                    if intent == "hint":

                        self.navel.set_emotion("thinking")

                        try:

                            hint = self.ai.ask(
                                f"""
                                Du bist ein freundlicher Deutschlehrer.

                                Sprachniveau: {level}
                                Aufgabe: {question}
                                Thema: {exercise["topic"]}
                                Richtige Antwort: {exercise["answers"][0]}

                                Gib einen kurzen und hilfreichen Tipp.
                                Verrate nicht die richtige Lösung.
                                Antworte auf Deutsch.
                                Verwende maximal zwei einfache Sätze.
                                """
                            )

                            self.navel.speak(hint)

                        except Exception as error:

                            print("Hinweis-Fehler:", error)

                            self.navel.speak(
                                "Achte besonders auf das Thema: "
                                + exercise["topic"]
                            )

                        continue

                    break

                # End training only when requested

                if intent == "stop":

                    self.navel.speak(
                        "Dein Fortschritt bleibt gespeichert."
                    )

                    break

                # Skip without counting an incorrect answer

                if intent == "continue":

                    self.navel.speak(
                        "Kein Problem. "
                        "Wir machen mit der nächsten Aufgabe weiter."
                    )

                    continue

                # Evaluate only actual student answers

                self.navel.set_emotion("thinking")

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

                    levels = self.engine.selector.adaptive.LEVELS

                    if levels.index(new_level) > levels.index(level):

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
                f"Dein aktuelles Niveau ist {self.engine.get_level()}. "
                "Bis zum nächsten Mal!",
                emotion="happy"
            )

        finally:

            self.navel.set_emotion("neutral")
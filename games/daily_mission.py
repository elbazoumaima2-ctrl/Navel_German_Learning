import random

from ai.ai_engine import AIEngine
from ai.question_service import AIQuestionService
from ai.intent_recognition import IntentRecognition


class DailyMission:

    def __init__(self, navel, session, physical=False):

        self.navel = navel
        self.session = session
        self.physical = physical

        self.ai = AIEngine()
        self.service = AIQuestionService()

        self.score = 0
        self.level = None

        self.topics = [
            "Universität",
            "Supermarkt",
            "Bahnhof",
            "Bäckerei",
            "Bibliothek",
            "Wohnungssuche",
            "Arbeitsplatz",
            "Restaurant",
            "Apotheke",
            "Freizeit",
            "Bewerbungsgespräch",
            "Öffentliche Verkehrsmittel",
            "Bank",
            "Nachbarschaft",
            "Reisen"
        ]

        self.fallback_missions = [
            {
                "topic": "Bäckerei",
                "question": "Bestelle zwei Brötchen.",
                "answers": [
                    "Ich hätte gerne zwei Brötchen, bitte."
                ],
                "hint": "Verwende eine höfliche Formulierung."
            },
            {
                "topic": "Universität",
                "question": "Bitte deinen Professor um Hilfe.",
                "answers": [
                    "Könnten Sie mir bitte helfen?"
                ],
                "hint": "Benutze die Höflichkeitsform Sie."
            },
            {
                "topic": "Bahnhof",
                "question": (
                    "Frage nach dem nächsten Zug nach Hannover."
                ),
                "answers": [
                    "Wann fährt der nächste Zug nach Hannover?"
                ],
                "hint": "Beginne mit einem Fragewort."
            }
        ]

    def set_emotion(self, emotion):

        self.navel.set_emotion(emotion)

    def listen(self):

        return self.navel.get_input(
            "Student (Antwort / Tipp / Wiederholen / Weiter / Stopp): "
        )

    def generate_mission(self, topic):

        print("KI generiert eine neue Mission ...")

        try:

            return self.service.get_question(
                level=self.level,
                game="daily_mission",
                topic=topic
            )

        except Exception as error:

            print("Generierungsfehler:", error)

            return None

    def evaluate(self, mission, answer):

        normalized_answer = (
            answer.strip().casefold().rstrip(".!?")
        )

        for expected in mission["answers"]:

            normalized_expected = (
                expected.strip().casefold().rstrip(".!?")
            )

            if normalized_answer == normalized_expected:

                return {
                    "correct": True,
                    "feedback": "Sehr gut! Das ist richtig."
                }

        try:

            result = self.ai.evaluate_answer(
                mission["question"],
                mission["answers"][0],
                answer
            )

            if (
                isinstance(result, dict)
                and isinstance(result.get("correct"), bool)
                and isinstance(result.get("feedback"), str)
            ):

                return result

        except Exception as error:

            print("Bewertungsfehler:", error)

        return {
            "correct": None,
            "feedback": (
                "Deine Antwort konnte nicht "
                "bewertet werden."
            )
        }

    def play(self):

        if not self.session.is_logged_in():

            self.navel.speak(
                "Bitte melde dich zuerst an."
            )

            return

        name = self.session.get_name()
        self.level = self.session.get_level()

        self.score = 0
        completed = 0

        fallback = self.fallback_missions.copy()
        random.shuffle(fallback)

        print("Eingabemodus:", self.navel.get_input_mode())

        self.navel.speak(
            f"Willkommen bei Mission Alltag, {name}! "
            f"Dein aktuelles Deutschniveau ist {self.level}.",
            emotion="happy"
        )

        self.navel.speak(
            "Du bekommst fünf Alltagssituationen. "
            "Du kannst ganz natürlich mit mir sprechen. "
            "Du kannst mich um einen Tipp bitten, "
            "eine Aufgabe wiederholen lassen, "
            "eine Mission überspringen "
            "oder das Spiel beenden."
        )

        selected_topics = random.sample(
            self.topics, 5
        )

        try:

            for number, topic in enumerate(
                selected_topics, start=1
            ):

                self.set_emotion("thinking")

                mission = self.generate_mission(topic)

                if mission is None:

                    if not fallback:

                        self.navel.speak(
                            "Momentan sind keine weiteren "
                            "Missionen verfügbar."
                        )

                        break

                    mission = fallback.pop()

                    print("Ersatzmission wird verwendet.")

                print("\n" + "=" * 45)
                print(f"Mission {number}: {mission['topic']}")
                print("Niveau:", self.level)
                print("=" * 45)

                self.navel.speak(
                    f"Mission Nummer {number}."
                )

                self.navel.speak(
                    mission["question"]
                )

                empty_attempts = 0

                while True:

                    self.set_emotion("listening")

                    answer = (self.listen() or "").strip()

                    intent = IntentRecognition.recognize(
                        answer,
                        allowed=["hint", "repeat", "stop", "continue"]
                    )

                    if not answer or intent == "empty":
                        empty_attempts += 1

                        if empty_attempts >= 3:
                            self.navel.speak(
                                "Versuche es noch einmal. "
                                "Du kannst Tastaturmodus oder Stopp sagen."
                            )
                            empty_attempts = 0
                        else:
                            self.navel.speak("Bitte noch einmal.")

                        continue

                    empty_attempts = 0
                    normalized = IntentRecognition.normalize(answer)

                    # Preserve expected answers before handling commands.
                    expected_answers = [
                        IntentRecognition.normalize(expected)
                        for expected in mission["answers"]
                    ]

                    if normalized in expected_answers:
                        intent = "answer"
                    elif normalized in {"tastatur", "tastaturmodus"}:
                        self.navel.set_input_mode("keyboard")
                        self.navel.speak("Der Tastaturmodus ist aktiviert.")
                        continue
                    elif normalized == "sprachmodus":
                        self.navel.set_input_mode("voice")
                        self.navel.speak("Der Sprachmodus ist aktiviert.")
                        continue

                    print("Erkannte Absicht:", intent)

                    if intent == "hint":

                        self.navel.speak(
                            mission.get(
                                "hint",
                                "Versuche einen einfachen "
                                "und vollständigen Satz."
                            )
                        )

                        continue

                    if intent == "repeat":

                        self.navel.speak(
                            mission["question"]
                        )

                        continue

                    break

                if intent == "stop":

                    self.navel.speak(
                        "Wir beenden die Mission."
                    )

                    break

                if intent == "continue":

                    self.navel.speak(
                        "Kein Problem. "
                        "Wir machen mit der nächsten Mission weiter."
                    )

                    continue

                self.set_emotion("thinking")

                result = self.evaluate(
                    mission,
                    answer
                )

                if result["correct"] is True:

                    self.score += 10
                    completed += 1

                    self.navel.speak(
                        result["feedback"],
                        emotion="happy"
                    )

                elif result["correct"] is False:

                    self.navel.speak(
                        result["feedback"]
                    )

                    self.navel.speak(
                        "Eine mögliche Antwort ist: "
                        + mission["answers"][0]
                    )

                else:

                    self.navel.speak(
                        result["feedback"]
                    )

                print(f"Punktestand: {self.score}")

            self.navel.speak(
                f"Sehr gut, {name}! "
                f"Du hast {completed} Missionen erfolgreich "
                f"abgeschlossen und {self.score} Punkte gesammelt.",
                emotion="happy"
            )

            self.navel.speak(
                "Vielen Dank fürs Mitspielen!"
            )

        finally:

            self.set_emotion("neutral")
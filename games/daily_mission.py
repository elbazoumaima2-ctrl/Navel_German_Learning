
import random

from ai.ai_engine import AIEngine
from ai.question_service import AIQuestionService


class DailyMission:

    def __init__(self, navel):

        self.navel = navel
        self.ai = AIEngine()
        self.service = AIQuestionService()

        self.score = 0
        self.level = "B1"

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

        # Fallback questions

        self.fallback_missions = [
            {
                "topic": "Bäckerei",
                "question": (
                    "Bestelle zwei Brötchen."
                ),
                "answers": [
                    "Ich hätte gerne zwei Brötchen, bitte."
                ],
                "hint": "Verwende eine höfliche Formulierung."
            },
            {
                "topic": "Universität",
                "question": (
                    "Bitte deinen Professor um Hilfe."
                ),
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

    def select_level(self):

        levels = ["A1", "A2", "B1", "B2", "C1"]

        self.navel.speak(
            "Bitte wähle dein Sprachniveau."
        )

        print("A1 | A2 | B1 | B2 | C1")

        level = input("Sprachniveau: ").strip().upper()

        if level in levels:
            self.level = level
        else:
            self.level = "B1"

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

        normalized_answer = answer.strip().casefold()
        normalized_answer = normalized_answer.rstrip(".!?")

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

            return self.ai.evaluate_answer(
                mission["question"],
                mission["answers"][0],
                answer
            )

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

        self.score = 0
        completed = 0

        fallback = self.fallback_missions.copy()
        random.shuffle(fallback)

        self.navel.speak(
            "Willkommen bei Mission Alltag!",
            emotion="happy"
        )

        self.select_level()

        self.navel.speak(
            "Du bekommst fünf neue Alltagssituationen."
        )

        selected_topics = random.sample(
            self.topics, 5
        )

        for number, topic in enumerate(
            selected_topics, start=1
        ):

            if self.navel.face:
                self.navel.face.set_emotion("thinking")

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
            print("=" * 45)

            self.navel.speak(
                mission["question"]
            )

            while True:

                if self.navel.face:
                    self.navel.face.set_emotion("listening")

                answer = input(
                    "Student (Tipp / Stop): "
                ).strip()

                if answer.lower() == "tipp":

                    self.navel.speak(
                        mission["hint"]
                    )

                    continue

                if not answer:
                    continue

                break

            if answer.lower() in [
                "stop", "exit", "beenden"
            ]:
                break

            if self.navel.face:
                self.navel.face.set_emotion("thinking")

            result = self.evaluate(mission, answer)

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
                    "Deine Antwort konnte momentan "
                    "nicht bewertet werden."
                )

            print(f"Punktestand: {self.score}")

        self.navel.speak(
            f"Du hast {completed} Missionen erfolgreich "
            f"abgeschlossen und {self.score} Punkte gesammelt.",
            emotion="happy"
        )

        self.navel.speak(
            "Vielen Dank fürs Mitspielen!"
        )

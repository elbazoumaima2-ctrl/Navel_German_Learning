
from ai.ai_engine import AIEngine


class Conversation:

    def __init__(self, navel):

        self.navel = navel
        self.ai = AIEngine()

    def play(self):

        self.navel.speak(
            "Willkommen zum freien Gespräch!",
            emotion="happy"
        )

        print("A1 | A2 | B1 | B2 | C1")

        level = input(
            "Sprachniveau: "
        ).strip().upper()

        if level not in ["A1", "A2", "B1", "B2", "C1"]:
            level = "B1"

        print("\nEingabemodus:")
        print("1. Tastatur")
        print("2. Mikrofon")

        mode = input("Auswahl: ").strip()

        print("\nGesprächsthema:")
        print("1. Alltag")
        print("2. Universität")
        print("3. Arbeit")
        print("4. Reisen")
        print("5. Freizeit")
        print("6. Freies Thema")

        topics = {
            "1": "Alltag",
            "2": "Universität",
            "3": "Arbeit",
            "4": "Reisen",
            "5": "Freizeit"
        }

        choice = input("Thema: ").strip()

        if choice == "6":

            topic = input("Dein Thema: ").strip()

        else:

            topic = topics.get(choice, "Alltag")

        history = [
            {
                "role": "system",
                "content": f"""
                Du bist Navel, ein freundlicher
                Deutschlernroboter.

                Sprachniveau: {level}
                Gesprächsthema: {topic}

                Regeln:

                - Führe ein natürliches Gespräch.
                - Passe die Sprache dem Niveau an.
                - Stelle nur eine Frage gleichzeitig.
                - Korrigiere wichtige Grammatikfehler.
                - Verändere nicht die Bedeutung
                  der Aussage des Studenten.
                - Erkläre Fehler kurz.
                - Akzeptiere alternative richtige Antworten.
                - Vermeide wiederholte Fragen.
                - Merke dir den Gesprächskontext.
                - Antworte ausschließlich auf Deutsch.
                - Verwende maximal vier kurze Sätze.
                - Kein Markdown.
                """
            },
            {
                "role": "user",
                "content": "Beginne das Gespräch."
            }
        ]

        while True:

            if self.navel.face:
                self.navel.face.set_emotion("thinking")

            try:

                response = (
                    self.ai.client.chat.completions.create(
                        model=self.ai.model,
                        messages=history,
                        max_completion_tokens=2048
                    )
                )

                message = response.choices[0].message.content

                if not message:
                    raise ValueError("Leere KI-Antwort.")

            except Exception as error:

                print("KI-Fehler:", error)

                self.navel.speak(
                    "Die KI ist momentan nicht verfügbar."
                )

                return

            history.append({
                "role": "assistant",
                "content": message
            })

            self.navel.speak(message)

            if self.navel.face:
                self.navel.face.set_emotion("listening")

            if mode == "2":

                answer = self.navel.listen()

            else:

                answer = input(
                    "Student (Stop zum Beenden): "
                ).strip()

            if not answer:

                answer = input("Student: ").strip()

            if not answer:
                continue

            if answer.strip().lower().rstrip(".!?") in [
                "stop", "stopp", "exit", "beenden"
            ]:

                self.navel.speak(
                    "Vielen Dank für das Gespräch. "
                    "Bis zum nächsten Mal!",
                    emotion="happy"
                )

                return

            history.append({
                "role": "user",
                "content": answer
            })


if __name__ == "__main__":

    from robot.simulator import NavelSimulator

    navel = NavelSimulator()

    game = Conversation(navel)

    game.play()

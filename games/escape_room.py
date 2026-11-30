
from ai.ai_engine import AIEngine


class EscapeRoom:

    def __init__(self, navel):

        self.navel = navel
        self.ai = AIEngine()
        self.history = []

    def play(self):

        self.navel.speak(
            "Willkommen im KI Escape Room!",
            emotion="happy"
        )

        print("A1 | A2 | B1 | B2 | C1")

        level = input("Sprachniveau: ").strip().upper()

        if level not in ["A1", "A2", "B1", "B2", "C1"]:
            level = "B1"

        self.history = [
            {
                "role": "system",
                "content": f"""
                Du bist Navel, ein interaktiver
                Escape-Room-Spielleiter und Deutschlehrer.

                Sprachniveau: {level}

                Deine Aufgabe:

                - Erfinde eine spannende Geschichte.
                - Wähle einen kreativen Schauplatz.
                - Erstelle mindestens 10 verschiedene Rätsel.
                - Stelle immer nur eine Aufgabe gleichzeitig.
                - Warte auf die Antwort des Spielers.
                - Bewerte jede Antwort.
                - Akzeptiere alternative richtige Antworten.
                - Erkläre Fehler freundlich.
                - Vermeide wiederholte Aufgaben.
                - Variiere die Rätseltypen.
                - Gib Hinweise, wenn der Spieler Hilfe braucht.
                - Merke dir gesammelte Schlüssel und Hinweise.
                - Passe die Schwierigkeit an den Spieler an.
                - Verbinde alle Rätsel mit der Geschichte.

                Verwende verschiedene Aktivitäten:
                Wortspiele, Grammatik, Dialoge,
                Geheimnachrichten, Logik und Gedächtnis.

                Antworte ausschließlich auf Deutsch.
                Verwende kurze, natürliche Sätze.
                Verwende kein Markdown.

                Wenn das Abenteuer erfolgreich beendet ist,
                schreibe am Ende: SPIEL_ENDE
                """
            },
            {
                "role": "user",
                "content": "Starte ein neues Abenteuer."
            }
        ]

        while True:

            if self.navel.face:
                self.navel.face.set_emotion("thinking")

            try:

                response = self.ai.client.chat.completions.create(
                    model=self.ai.model,
                    messages=self.history,
                    max_completion_tokens=2048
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

            self.history.append({
                "role": "assistant",
                "content": message
            })

            finished = "SPIEL_ENDE" in message

            spoken_message = message.replace(
                "SPIEL_ENDE", ""
            ).strip()

            self.navel.speak(
                spoken_message,
                emotion="happy" if finished else "neutral"
            )

            if finished:
                break

            if self.navel.face:
                self.navel.face.set_emotion("listening")

            answer = input(
                "\nStudent (Tipp / Stop): "
            ).strip()

            while not answer:
                answer = input("Student: ").strip()

            if answer.lower() in [
                "stop", "exit", "beenden"
            ]:

                self.navel.speak(
                    "Bis zum nächsten Abenteuer!"
                )

                break

            self.history.append({
                "role": "user",
                "content": answer
            })


from ai.ai_engine import AIEngine


class EscapeRoom:

    def __init__(self, navel, session, physical=False):

        self.navel = navel
        self.session = session
        self.physical = physical
        self.ai = AIEngine()
        self.history = []

    def set_emotion(self, emotion):

        self.navel.set_emotion(emotion)

    def listen(self):

        return self.navel.get_input(
            "\nStudent (Tipp / Stop): "
        )

    def play(self):

        if not self.session.is_logged_in():

            self.navel.speak(
                "Bitte melde dich zuerst an."
            )

            return

        name = self.session.get_name()
        level = self.session.get_level()

        self.navel.speak(
            f"Willkommen im KI Escape Room, {name}! "
            f"Ich passe die Rätsel an dein Niveau {level} an.",
            emotion="happy"
        )

        print("Spieler:", name)
        print("Sprachniveau:", level)
        print("Eingabemodus:", self.navel.get_input_mode())

        self.navel.speak(
            "Wenn du Hilfe brauchst, sage Tipp. "
            "Wenn du das Spiel verlassen möchtest, sage Stopp."
        )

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
                - Berücksichtige das gespeicherte Sprachniveau.
                - Frage nicht erneut nach dem Sprachniveau.

                Verwende verschiedene Aktivitäten:
                Wortspiele, Grammatik, Dialoge,
                Geheimnachrichten, Logik und Gedächtnis.

                Der Spieler kann mündlich antworten.
                Berücksichtige mögliche Fehler der
                automatischen Spracherkennung.
                Formuliere Rätsel so, dass sie auch
                ohne Bildschirm verständlich sind.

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

            self.set_emotion("thinking")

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
                    "Die KI ist momentan nicht verfügbar.",
                    emotion="sad"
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

            if spoken_message:

                self.navel.speak(
                    spoken_message,
                    emotion="happy" if finished else "neutral"
                )

            if finished:
                break

            self.set_emotion("listening")

            answer = self.listen()

            while not answer:

                self.navel.speak(
                    "Kannst du das bitte wiederholen?"
                )

                answer = self.listen()

            if answer.lower().strip(" .!?") in [
                "stop", "stopp", "exit", "beenden"
            ]:

                self.navel.speak(
                    f"Bis zum nächsten Abenteuer, {name}!",
                    emotion="happy"
                )

                break

            self.history.append({
                "role": "user",
                "content": answer
            })

        self.set_emotion("neutral")


from ai.ai_engine import AIEngine


class Conversation:

    def __init__(self, navel, session, physical=False):

        self.navel = navel
        self.session = session
        self.physical = physical
        self.ai = AIEngine()

    def set_emotion(self, emotion):

        self.navel.set_emotion(emotion)

    def listen(self):

        return self.navel.get_input(
            "Student (Stop zum Beenden): "
        )

    def select_topic(self):

        topics = {
            "1": "Alltag",
            "2": "Universität",
            "3": "Arbeit",
            "4": "Reisen",
            "5": "Freizeit"
        }

        numbers = {
            "eins": "1",
            "zwei": "2",
            "drei": "3",
            "vier": "4",
            "fünf": "5",
            "sechs": "6"
        }

        print("\nGesprächsthema:")
        print("1. Alltag")
        print("2. Universität")
        print("3. Arbeit")
        print("4. Reisen")
        print("5. Freizeit")
        print("6. Freies Thema")

        self.navel.speak(
            "Worüber möchtest du sprechen?"
        )

        if self.navel.get_input_mode() == "voice":

            self.navel.speak(
                "Eins für Alltag, "
                "zwei für Universität, "
                "drei für Arbeit, "
                "vier für Reisen, "
                "fünf für Freizeit, "
                "sechs für ein freies Thema. "
                "Du kannst auch den Namen "
                "eines Themas sagen."
            )

        while True:

            choice = self.listen().lower().strip(" .!?")

            choice = numbers.get(choice, choice)

            if choice in [
                "stop", "stopp", "exit", "beenden"
            ]:

                return None

            if choice in [
                "6", "freies thema", "eigenes thema"
            ]:

                self.navel.speak(
                    "Welches Thema interessiert dich?"
                )

                while True:

                    topic = self.listen()

                    if topic.lower().strip(" .!?") in [
                        "stop", "stopp", "exit", "beenden"
                    ]:

                        return None

                    if topic:

                        return topic

                    self.navel.speak(
                        "Kannst du das bitte wiederholen?"
                    )

            if choice in topics:

                return topics[choice]

            for topic in topics.values():

                if choice == topic.lower():

                    return topic

            self.navel.speak(
                "Bitte wähle ein gültiges Thema."
            )

    def play(self):

        if not self.session.is_logged_in():

            self.navel.speak(
                "Bitte melde dich zuerst an."
            )

            return

        name = self.session.get_name()
        level = self.session.get_level()

        print("Eingabemodus:", self.navel.get_input_mode())

        self.navel.speak(
            f"Willkommen zum freien Gespräch, {name}! "
            f"Dein aktuelles Deutschniveau ist {level}.",
            emotion="happy"
        )

        topic = self.select_topic()

        if topic is None:

            self.navel.speak(
                "Bis zum nächsten Mal!",
                emotion="happy"
            )

            self.set_emotion("neutral")

            return

        self.navel.speak(
            f"Sehr schön! Wir sprechen über {topic}. "
            "Du kannst jederzeit Stopp sagen."
        )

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
                - Frage nicht erneut nach dem Sprachniveau.
                - Antworte ausschließlich auf Deutsch.
                - Verwende maximal vier kurze Sätze.
                - Kein Markdown.

                Der Student kann mündlich antworten.

                Berücksichtige mögliche Fehler der
                automatischen Spracherkennung.

                Wenn eine Aussage unverständlich ist,
                bitte den Studenten freundlich,
                seine Aussage zu wiederholen.

                Korrigiere keine Zeichensetzung oder
                Groß- und Kleinschreibung bei
                mündlichen Antworten.

                Gestalte das Gespräch natürlich,
                interaktiv und motivierend.

                """
            },
            {
                "role": "user",
                "content": "Beginne das Gespräch."
            }
        ]

        while True:

            self.set_emotion("thinking")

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
                    "Die KI ist momentan nicht verfügbar.",
                    emotion="sad"
                )

                self.set_emotion("neutral")

                return

            history.append({
                "role": "assistant",
                "content": message
            })

            self.navel.speak(message)

            self.set_emotion("listening")

            answer = self.listen()

            while not answer:

                self.navel.speak(
                    "Kannst du das bitte wiederholen?"
                )

                answer = self.listen()

            command = answer.lower().strip(" .!?")

            if command in [
                "stop", "stopp", "exit", "beenden"
            ]:

                self.navel.speak(
                    f"Vielen Dank für das Gespräch, {name}! "
                    "Bis zum nächsten Mal!",
                    emotion="happy"
                )

                self.set_emotion("neutral")

                return

            history.append({
                "role": "user",
                "content": answer
            })

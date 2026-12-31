from ai.intent_recognition import IntentRecognition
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
            "Student (Antwort / Wiederholen / Thema wechseln / Stopp): "
        )

    def recognize_intent(self, answer):

        intent = IntentRecognition.recognize(
            answer,
            allowed=["stop", "repeat", "hint"]
        )

        if intent != "answer":

            return intent

        normalized = IntentRecognition.normalize(answer)

        topic_commands = [
            "thema wechseln",
            "themenwechsel",
            "anderes thema",
            "neues thema",
            "ich möchte das thema wechseln",
            "ich möchte über etwas anderes sprechen",
            "lass uns über etwas anderes sprechen",
            "können wir das thema wechseln"
        ]

        stop_commands = [
            "ich möchte das gespräch beenden",
            "ich möchte nicht mehr sprechen",
            "lass uns das gespräch beenden",
            "gespräch beenden",
            "das reicht für heute"
        ]

        if normalized in topic_commands:

            return "topic"

        if normalized in stop_commands:

            return "stop"

        return "answer"

    def listen_with_retry(self):

        empty_attempts = 0

        while True:

            self.set_emotion("listening")
            answer = (self.listen() or "").strip()
            intent = self.recognize_intent(answer)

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
            command = IntentRecognition.normalize(answer)

            if command in ("tastatur", "tastaturmodus"):
                self.navel.set_input_mode("keyboard")
                self.navel.speak("Der Tastaturmodus ist aktiviert.")
                continue

            if command == "sprachmodus":
                self.navel.set_input_mode("voice")
                self.navel.speak("Der Sprachmodus ist aktiviert.")
                continue

            return answer, intent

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

            raw, intent = self.listen_with_retry()

            if intent == "stop":
                return None

            if intent == "repeat":
                self.navel.speak(
                    "Eins für Alltag, zwei für Universität, "
                    "drei für Arbeit, vier für Reisen, "
                    "fünf für Freizeit, sechs für ein freies Thema."
                )
                continue

            choice = IntentRecognition.normalize(raw)

            choice = numbers.get(choice, choice)

            if choice in topics:

                return topics[choice]

            if choice in [
                "6",
                "freies thema",
                "eigenes thema"
            ]:

                self.navel.speak(
                    "Welches Thema interessiert dich?"
                )

                while True:

                    topic, intent = self.listen_with_retry()

                    if intent == "stop":
                        return None

                    if intent == "answer":
                        return topic

                    self.navel.speak("Welches Thema interessiert dich?")

            # Recognize natural topic selection.

            matches = []

            for topic in topics.values():

                normalized_topic = (
                    IntentRecognition.normalize(topic)
                )

                expressions = [
                    normalized_topic,
                    f"ich möchte über {normalized_topic} sprechen",
                    f"lass uns über {normalized_topic} sprechen",
                    f"ich möchte über {normalized_topic} reden",
                    f"ich interessiere mich für {normalized_topic}"
                ]

                if choice in expressions:

                    matches.append(topic)

            if len(matches) == 1:

                return matches[0]

            self.navel.speak(
                "Bitte wähle ein Thema oder sage "
                "freies Thema."
            )

    def create_history(self, level, topic):

        return [
            {
                "role": "system",
                "content": f"""
                Du bist Navel, ein freundlicher
                Deutschlernroboter.

                Sprachniveau: {level}
                Gesprächsthema: {topic}

                Deine Aufgabe:

                - Führe ein natürliches Gespräch.
                - Passe die Sprache dem Niveau an.
                - Stelle nur eine Frage gleichzeitig.
                - Korrigiere wichtige Grammatikfehler.
                - Verändere nicht die Bedeutung
                  der Aussage des Studenten.
                - Erkläre Fehler kurz und freundlich.
                - Akzeptiere verschiedene richtige Antworten.
                - Vermeide wiederholte Fragen.
                - Merke dir den Gesprächskontext.
                - Frage nicht erneut nach dem Sprachniveau.
                - Antworte ausschließlich auf Deutsch.
                - Verwende maximal vier kurze Sätze.
                - Verwende kein Markdown.

                Der Student kann mündlich antworten.

                Berücksichtige mögliche Fehler der
                automatischen Spracherkennung.

                Wenn eine Aussage unverständlich ist,
                bitte den Studenten freundlich,
                seine Aussage zu wiederholen.

                Korrigiere keine Zeichensetzung oder
                Groß- und Kleinschreibung bei
                mündlichen Antworten.

                Wenn der Student Hilfe braucht:

                - Gib einen kurzen sprachlichen Hinweis.
                - Hilf ihm, eine Antwort zu formulieren.
                - Beantworte nicht die gesamte Frage
                  an seiner Stelle.
                - Bleibe beim aktuellen Gesprächsthema.

                Gestalte das Gespräch natürlich,
                interaktiv und motivierend.
                """
            },
            {
                "role": "user",
                "content": "Beginne das Gespräch."
            }
        ]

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

        try:

            topic = self.select_topic()

            if topic is None:

                self.navel.speak(
                    "Bis zum nächsten Mal!",
                    emotion="happy"
                )

                return

            self.navel.speak(
                f"Sehr schön! Wir sprechen über {topic}. "
                "Du kannst mich jederzeit um Hilfe bitten, "
                "eine Frage wiederholen lassen, "
                "das Thema wechseln oder "
                "das Gespräch beenden."
            )

            history = self.create_history(
                level,
                topic
            )

            while True:

                self.set_emotion("thinking")

                try:

                    message = self.ai.ask(history)

                    if not message or not message.strip():

                        raise ValueError("Leere KI-Antwort.")

                except Exception as error:

                    print("KI-Fehler:", error)

                    self.navel.speak(
                        "Die KI ist momentan nicht verfügbar.",
                        emotion="sad"
                    )

                    return

                history.append({
                    "role": "assistant",
                    "content": message
                })

                self.navel.speak(message)

                while True:

                    answer, intent = self.listen_with_retry()

                    print("Erkannte Absicht:", intent)

                    if intent == "stop":

                        self.navel.speak(
                            f"Vielen Dank für das Gespräch, {name}! "
                            "Bis zum nächsten Mal!",
                            emotion="happy"
                        )

                        return

                    if intent == "repeat":

                        self.navel.speak(message)

                        continue

                    if intent == "topic":

                        new_topic = self.select_topic()

                        if new_topic is None:

                            self.navel.speak(
                                "Bis zum nächsten Mal!",
                                emotion="happy"
                            )

                            return

                        topic = new_topic

                        self.navel.speak(
                            f"Natürlich! "
                            f"Jetzt sprechen wir über {topic}.",
                            emotion="happy"
                        )

                        history = self.create_history(
                            level,
                            topic
                        )

                        break

                    if intent == "hint":

                        user_message = (
                            "Hilf mir bitte, eine Antwort "
                            "auf deine aktuelle Frage "
                            "zu formulieren. "
                            "Gib mir nur einen kurzen Hinweis."
                        )

                    else:

                        user_message = answer

                    history.append({
                        "role": "user",
                        "content": user_message
                    })

                    break

        finally:

            self.set_emotion("neutral")
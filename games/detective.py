from ai.intent_recognition import IntentRecognition
from ai.ai_engine import AIEngine


class DetectiveGame:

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
            "Detektiv (Antwort / Tipp / Wiederholen / Hinweise / Stopp): "
        )

    def recognize_intent(self, answer):

        intent = IntentRecognition.recognize(
            answer,
            allowed=["stop", "hint", "repeat"]
        )

        if intent != "answer":

            return intent

        normalized = IntentRecognition.normalize(answer)

        summary_commands = [
            "hinweise",
            "alle hinweise",
            "zusammenfassung",
            "fasse alle hinweise zusammen",
            "kannst du alle hinweise zusammenfassen",
            "kannst du die hinweise zusammenfassen",
            "welche hinweise haben wir",
            "was wissen wir bisher",
            "ich möchte alle hinweise hören",
            "was haben wir bisher herausgefunden"
        ]

        stop_commands = [
            "zurück",
            "ich möchte den fall beenden",
            "ich möchte die ermittlung beenden",
            "lass uns die ermittlung beenden"
        ]

        if normalized in summary_commands:

            return "summary"

        if normalized in stop_commands:

            return "stop"

        return "answer"

    def play(self):

        if not self.session.is_logged_in():

            self.navel.speak(
                "Bitte melde dich zuerst an."
            )

            return

        name = self.session.get_name()
        level = self.session.get_level()

        print("Spieler:", name)
        print("Sprachniveau:", level)
        print("Eingabemodus:", self.navel.get_input_mode())

        self.navel.speak(
            f"Willkommen, Detektiv {name}! "
            "Heute müssen wir einen geheimnisvollen Fall lösen.",
            emotion="happy"
        )

        self.navel.speak(
            "Du kannst Verdächtige befragen, "
            "Hinweise sammeln und den Täter finden. "
            "Du kannst ganz natürlich mit mir sprechen. "
            "Bitte mich um einen Tipp, "
            "lass mich eine Aussage wiederholen "
            "oder alle Hinweise zusammenfassen. "
            "Du kannst das Spiel jederzeit beenden."
        )

        system_prompt = f"""
        Du bist Navel, ein interaktiver Deutschlernroboter.

        Du leitest ein spannendes Detektivspiel.

        Name des Spielers: {name}
        Deutschniveau: {level}

        SPIELREGELN:

        1. Erfinde einen harmlosen, spannenden Kriminalfall.
        2. Verwende drei unterschiedliche Verdächtige.
        3. Bestimme von Anfang an einen eindeutigen Täter,
           ein Motiv und eine konsistente Lösung.
        4. Ändere die Lösung während des Spiels nicht.
        5. Beschreibe zuerst den Fall und die Verdächtigen.
        6. Der Spieler darf die Verdächtigen befragen.
        7. Spiele die Rolle der befragten Person.
        8. Gib Hinweise schrittweise.
        9. Verrate die Lösung nicht vorzeitig.
        10. Der Spieler muss seine Vermutung begründen.
        11. Korrigiere wichtige sprachliche Fehler freundlich.
        12. Passe Wortschatz und Grammatik an {level} an.
        13. Stelle immer nur eine Frage gleichzeitig.
        14. Verwende kurze, natürliche deutsche Sätze.
        15. Verwende keine Markdown-Formatierung.
        16. Gib bei Bedarf einen hilfreichen Tipp.
        17. Wenn der Spieler den Fall richtig löst,
            gratuliere ihm und erkläre die Lösung.
        18. Beende das Spiel bei einer richtigen Lösung
            mit dem Marker SPIEL_ENDE.

        SPRACHINTERAKTION:

        - Der Spieler kann mündlich antworten.
        - Berücksichtige mögliche Fehler der Spracherkennung.
        - Verwende kurze und leicht verständliche Namen.
        - Sage deutlich, welcher Verdächtige gerade spricht.
        - Formuliere alle Aufgaben so, dass sie auch
          ohne Bildschirm verständlich sind.
        - Korrigiere bei mündlichen Antworten keine
          Zeichensetzung oder Groß- und Kleinschreibung.
        - Bitte bei unverständlichen Aussagen
          freundlich um eine Wiederholung.

        REGELN FÜR SPIELBEFEHLE:

        - Gib bei einem Tipp nur einen hilfreichen Hinweis.
        - Verrate nicht die richtige Lösung.
        - Fasse auf Anfrage alle bisher entdeckten
          Hinweise zusammen.
        - Erfinde bei einer Zusammenfassung
          keine neuen Hinweise.
        - Verändere den bisherigen Spielstand nicht.
        - Bewerte Spielbefehle nicht als falsche Antworten.
        - Bleibe beim aktuellen Detektivfall.
        - Beginne keinen neuen Fall während des Spiels.

        Vermeide Gewalt und ungeeignete Inhalte.
        Sprich ausschließlich Deutsch.
        """

        self.history = [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": "Starte einen neuen Detektivfall."
            }
        ]

        try:

            for turn in range(25):

                self.set_emotion("thinking")

                try:

                    response = self.ai.ask(
                        self.history
                    )

                    if (
                        not isinstance(response, str)
                        or not response.strip()
                    ):

                        raise ValueError(
                            "Leere KI-Antwort."
                        )

                except Exception as error:

                    print("Detektivspiel KI-Fehler:", error)

                    self.navel.speak(
                        "Der Fall konnte leider "
                        "nicht fortgesetzt werden.",
                        emotion="sad"
                    )

                    return

                self.history.append({
                    "role": "assistant",
                    "content": response
                })

                finished = (
                    "SPIEL_ENDE" in response
                )

                clean_response = response.replace(
                    "SPIEL_ENDE", ""
                ).strip()

                if clean_response:

                    self.navel.speak(
                        clean_response,
                        emotion="happy" if finished else "neutral"
                    )

                if finished:

                    self.navel.speak(
                        f"Sehr gut gemacht, {name}! "
                        "Du bist ein großartiger Detektiv!",
                        emotion="happy"
                    )

                    return

                empty_attempts = 0

                while True:

                    self.set_emotion("listening")

                    answer = (self.listen() or "").strip()

                    intent = self.recognize_intent(
                        answer
                    )

                    print("Erkannte Absicht:", intent)

                    # Handle silence without ending the game

                    if not answer or intent == "empty":

                        empty_attempts += 1

                        if empty_attempts >= 3:

                            self.navel.speak(
                                "Versuche es noch einmal. "
                                "Du kannst Tastaturmodus "
                                "oder Stopp sagen."
                            )

                            empty_attempts = 0

                        else:

                            self.navel.speak(
                                "Bitte noch einmal."
                            )

                        continue

                    empty_attempts = 0

                    # Change input mode without losing progress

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

                    if command == "sprachmodus":

                        self.navel.set_input_mode(
                            "voice"
                        )

                        self.navel.speak(
                            "Der Sprachmodus ist aktiviert."
                        )

                        continue

                    # Stop only when requested

                    if intent == "stop":

                        self.navel.speak(
                            f"Wir beenden den Fall, {name}. "
                            "Bis zum nächsten Abenteuer!",
                            emotion="happy"
                        )

                        return

                    # Repeat only when requested

                    if intent == "repeat":

                        self.navel.speak(
                            clean_response
                        )

                        continue

                    # Give a hint

                    if intent == "hint":

                        user_message = (
                            "Gib mir einen hilfreichen Hinweis "
                            "zum aktuellen Fall, ohne die "
                            "Lösung zu verraten."
                        )

                    # Summarize discovered clues

                    elif intent == "summary":

                        user_message = (
                            "Fasse alle bisher entdeckten "
                            "Hinweise kurz zusammen. "
                            "Erfinde keine neuen Hinweise "
                            "und verrate nicht die Lösung."
                        )

                    else:

                        user_message = answer

                    # Send only valid input to the AI

                    self.history.append({
                        "role": "user",
                        "content": user_message
                    })

                    break

            self.navel.speak(
                "Unsere Ermittlungszeit ist leider vorbei. "
                "Vielen Dank fürs Mitspielen. "
                "Beim nächsten Mal lösen wir einen neuen Fall!"
            )

        finally:

            self.set_emotion("neutral")
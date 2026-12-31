from ai.ai_engine import AIEngine
from ai.intent_recognition import IntentRecognition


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
            "\nStudent (Antwort / Tipp / Wiederholen / Stopp): "
        )

    def play(self):
        if not self.session.is_logged_in():
            self.navel.speak("Bitte melde dich zuerst an.")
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
            "Du kannst ganz natürlich mit mir sprechen. "
            "Wenn du Hilfe brauchst, kannst du mich um einen Tipp bitten. "
            "Ich kann auch eine Frage wiederholen. "
            "Du kannst das Spiel jederzeit beenden."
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

                Regeln für Spielbefehle:
                - Bei einem Tipp gib nur einen Hinweis.
                - Verrate nicht direkt die richtige Lösung.
                - Bleibe beim aktuellen Rätsel.
                - Bewerte einen Tipp-Wunsch nicht als Antwort.
                - Bei einer Wiederholung stelle dieselbe Aufgabe.
                - Erstelle dabei kein neues Rätsel.
                - Wenn der Spieler weitermachen möchte,
                  fahre mit dem aktuellen Spielstand fort.
                - Überspringe keine ungelösten Rätsel.

                Antworte ausschließlich auf Deutsch.
                Verwende kurze, natürliche Sätze.
                Verwende kein Markdown.
                Wenn das Abenteuer erfolgreich beendet ist,
                schreibe am Ende: SPIEL_ENDE
                """
            },
            {"role": "user", "content": "Starte ein neues Abenteuer."}
        ]

        try:
            while True:
                self.set_emotion("thinking")
                try:
                    message = self.ai.ask(self.history)
                    if not message or not message.strip():
                        raise ValueError("Leere KI-Antwort.")
                except Exception as error:
                    print("KI-Fehler:", error)
                    self.navel.speak(
                        "Die KI ist momentan nicht verfügbar.",
                        emotion="sad"
                    )
                    return

                self.history.append({"role": "assistant", "content": message})
                finished = "SPIEL_ENDE" in message
                spoken_message = message.replace("SPIEL_ENDE", "").strip()
                if spoken_message:
                    self.navel.speak(
                        spoken_message,
                        emotion="happy" if finished else "neutral"
                    )
                if finished:
                    break

                empty_attempts = 0
                while True:
                    self.set_emotion("listening")
                    answer = (self.listen() or "").strip()

                    # Silence is not an answer and never changes the puzzle.
                    if not answer:
                        if self.navel.get_input_mode() == "voice":
                            empty_attempts += 1
                            if empty_attempts >= 3:
                                self.navel.speak(
                                    "Versuche es noch einmal, "
                                    "sage Tastaturmodus oder Stopp."
                                )
                                empty_attempts = 0
                            else:
                                self.navel.speak("Bitte noch einmal.")
                        continue

                    empty_attempts = 0
                    command = IntentRecognition.normalize(answer)
                    if command in {"tastatur", "tastaturmodus"}:
                        self.navel.set_input_mode("keyboard")
                        self.navel.speak("Der Tastaturmodus ist aktiviert.")
                        continue
                    if command in {"sprachmodus"}:
                        self.navel.set_input_mode("voice")
                        self.navel.speak("Der Sprachmodus ist aktiviert.")
                        continue

                    intent = IntentRecognition.recognize(
                        answer, allowed=["stop", "hint", "repeat", "continue"]
                    )
                    print("Erkannte Absicht:", intent)
                    if intent == "empty":
                        self.navel.speak("Bitte noch einmal.")
                        continue
                    if intent == "stop":
                        self.navel.speak(
                            f"Bis zum nächsten Abenteuer, {name}!",
                            emotion="happy"
                        )
                        return
                    elif intent == "hint":
                        user_message = (
                            "Bitte gib mir einen kleinen Hinweis "
                            "zum aktuellen Rätsel, ohne die Lösung zu verraten."
                        )
                    elif intent == "repeat":
                        user_message = (
                            "Bitte wiederhole die aktuelle Aufgabe. "
                            "Stelle kein neues Rätsel."
                        )
                    elif intent == "continue":
                        user_message = (
                            "Ich möchte weitermachen. "
                            "Setze das Abenteuer beim aktuellen Spielstand fort."
                        )
                    else:
                        user_message = answer
                    self.history.append({"role": "user", "content": user_message})
                    break
        finally:
            self.set_emotion("neutral")

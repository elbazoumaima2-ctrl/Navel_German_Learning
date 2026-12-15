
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
            "Detektiv (Tipp / Stopp): "
        )

    def play(self):

        if not self.session.is_logged_in():

            self.navel.speak(
                "Bitte melde dich zuerst an."
            )

            return

        name = self.session.get_name()
        level = self.session.get_level()

        self.history = []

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
            "Sage Tipp, wenn du Hilfe brauchst. "
            "Sage Stopp, wenn du das Spiel beenden möchtest."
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
- Wiederhole wichtige Hinweise auf Anfrage.
- Formuliere alle Aufgaben so, dass sie auch
  ohne Bildschirm verständlich sind.
- Korrigiere bei mündlichen Antworten keine
  Zeichensetzung oder Groß- und Kleinschreibung.
- Bitte bei unverständlichen Aussagen
  freundlich um eine Wiederholung.

Vermeide Gewalt und ungeeignete Inhalte.
Sprich ausschließlich Deutsch.
"""

        self.history.append({
            "role": "system",
            "content": system_prompt
        })

        self.history.append({
            "role": "user",
            "content": "Starte einen neuen Detektivfall."
        })

        for turn in range(25):

            try:

                self.set_emotion("thinking")

                response = self.ai.ask(self.history)

                if (
                    not isinstance(response, str)
                    or not response.strip()
                ):

                    self.navel.speak(
                        "Der Fall konnte nicht geladen werden."
                    )

                    break

                self.history.append({
                    "role": "assistant",
                    "content": response
                })

                finished = "SPIEL_ENDE" in response

                clean_response = response.replace(
                    "SPIEL_ENDE", ""
                ).strip()

                self.set_emotion(
                    "happy" if finished else "neutral"
                )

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

                    break

                while True:

                    self.set_emotion("listening")

                    answer = self.listen()

                    if answer:

                        break

                    self.navel.speak(
                        "Kannst du das bitte wiederholen?"
                    )

                command = answer.lower().strip(" .!?")

                if command in [
                    "stopp",
                    "stop",
                    "beenden",
                    "exit",
                    "zurück"
                ]:

                    self.navel.speak(
                        "Wir beenden den Fall. "
                        "Bis zum nächsten Mal!"
                    )

                    break

                if command in [
                    "tipp",
                    "hilfe",
                    "tipp bitte",
                    "hilfe bitte",
                    "einen tipp"
                ]:

                    answer = (
                        "Gib mir einen hilfreichen Hinweis, "
                        "ohne die Lösung zu verraten."
                    )

                elif command in [
                    "wiederholen",
                    "noch einmal",
                    "bitte wiederholen"
                ]:

                    answer = (
                        "Wiederhole bitte deine letzte Aussage."
                    )

                elif command in [
                    "hinweise",
                    "alle hinweise",
                    "zusammenfassung"
                ]:

                    answer = (
                        "Fasse alle bisher entdeckten Hinweise "
                        "kurz zusammen, ohne neue Hinweise "
                        "oder die Lösung zu verraten."
                    )

                self.history.append({
                    "role": "user",
                    "content": answer
                })

            except Exception as error:

                print("Detektivspiel Fehler:", error)

                self.navel.speak(
                    "Ein technischer Fehler ist aufgetreten."
                )

                break

        else:

            self.navel.speak(
                "Unsere Ermittlungszeit ist vorbei. "
                "Wir können später einen neuen Fall lösen."
            )

        self.set_emotion("neutral")
